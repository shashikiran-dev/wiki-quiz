"""
LLM Service
Uses LangChain with Groq (Llama 3) to generate quizzes, extract entities,
and suggest related Wikipedia topics.
"""

import json
import re
import logging
from typing import Any

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from app.core.config import get_settings
from app.prompts.templates import (
    QUIZ_GENERATION_PROMPT,
    RELATED_TOPICS_PROMPT,
    KEY_ENTITIES_PROMPT,
)

logger = logging.getLogger(__name__)
settings = get_settings()


def _get_llm() -> ChatGroq:
    """Initialise and return the Groq LLM via LangChain."""
    return ChatGroq(
        model="llama-3.1-8b-instant",
        groq_api_key=settings.GROQ_API_KEY,
        temperature=0.4,
    )


def _call_llm(prompt_text: str) -> str:
    """Send a prompt to Groq and return the text response."""
    llm = _get_llm()
    response = llm.invoke([HumanMessage(content=prompt_text)])
    return response.content.strip()


def _parse_json_response(raw: str) -> Any:
    """
    Safely parse JSON from LLM output.
    Strips common LLM artifacts (```json fences, stray text) before parsing.
    """
    cleaned = re.sub(r"```(?:json)?", "", raw).replace("```", "").strip()

    start_bracket = min(
        (cleaned.find(c) for c in ("[", "{") if cleaned.find(c) != -1),
        default=0,
    )
    cleaned = cleaned[start_bracket:]

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error("JSON parse failed.\nRaw LLM output:\n%s\nError: %s", raw, e)
        raise ValueError(f"LLM returned invalid JSON: {e}") from e


def generate_quiz(title: str, content: str, num_questions: int = 7) -> list[dict]:
    """
    Generate quiz questions from article content.
    """
    prompt_text = QUIZ_GENERATION_PROMPT.format(
        num_questions=num_questions,
        title=title,
        content=content,
    )
    raw = _call_llm(prompt_text)
    questions = _parse_json_response(raw)

    if not isinstance(questions, list):
        raise ValueError("Expected a JSON array of questions from LLM.")

    validated = []
    for i, q in enumerate(questions):
        if not all(k in q for k in ("question", "options", "answer", "difficulty")):
            logger.warning("Skipping malformed question at index %d: %s", i, q)
            continue

        if q["answer"] not in q["options"]:
            for opt in q["options"]:
                if opt.strip().lower() == q["answer"].strip().lower():
                    q["answer"] = opt
                    break
            else:
                logger.warning("Answer '%s' not in options %s, defaulting.", q["answer"], q["options"])
                q["answer"] = q["options"][0]

        validated.append({
            "question": q["question"].strip(),
            "options": [o.strip() for o in q["options"]],
            "answer": q["answer"].strip(),
            "explanation": q.get("explanation", "").strip(),
            "difficulty": q.get("difficulty", "medium").lower(),
        })

    if not validated:
        raise ValueError("LLM returned no valid questions. Please try a different article.")

    return validated


def generate_related_topics(title: str, summary: str, num_topics: int = 6) -> list[str]:
    """Return a list of related Wikipedia topic strings."""
    prompt_text = RELATED_TOPICS_PROMPT.format(
        num_topics=num_topics,
        title=title,
        summary=summary,
    )
    raw = _call_llm(prompt_text)
    topics = _parse_json_response(raw)

    if not isinstance(topics, list):
        logger.warning("Related topics response was not a list, returning empty.")
        return []

    return [str(t).strip() for t in topics if t]


def extract_key_entities(title: str, content: str) -> dict:
    """
    Extract named entities: people, organizations, locations.
    """
    prompt_text = KEY_ENTITIES_PROMPT.format(
        title=title,
        content=content[:2000],
    )
    raw = _call_llm(prompt_text)

    try:
        entities = _parse_json_response(raw)
    except ValueError:
        logger.warning("Entity extraction failed, returning empty entities.")
        return {"people": [], "organizations": [], "locations": []}

    if not isinstance(entities, dict):
        return {"people": [], "organizations": [], "locations": []}

    return {
        "people": entities.get("people", []),
        "organizations": entities.get("organizations", []),
        "locations": entities.get("locations", []),
    }
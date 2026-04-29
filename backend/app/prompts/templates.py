"""
LangChain prompt templates used for:
1. Quiz generation (questions, options, answer, explanation, difficulty)
2. Related Wikipedia topics suggestion
3. Key entity extraction
"""

from langchain_core.prompts import PromptTemplate

# ──────────────────────────────────────────────────────────────────────────────
# QUIZ GENERATION PROMPT
# Instructs the LLM to return ONLY valid JSON — no markdown fences, no preamble.
# ──────────────────────────────────────────────────────────────────────────────
QUIZ_GENERATION_TEMPLATE = """You are an expert quiz creator. Based on the Wikipedia article content provided below, generate a quiz with exactly {num_questions} questions.

STRICT RULES:
- Questions MUST be grounded in the article content only. Do NOT hallucinate facts.
- Each question must have exactly 4 options labeled as a list (not A/B/C/D keys).
- The "answer" field must exactly match one of the strings in "options".
- Difficulty should be spread across easy, medium, and hard.
- The "explanation" must reference the article content specifically.
- Return ONLY a valid JSON array. No markdown, no code fences, no extra text.

ARTICLE TITLE: {title}

ARTICLE CONTENT:
{content}

Return this exact JSON structure:
[
  {{
    "question": "Question text here?",
    "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
    "answer": "Option 1",
    "explanation": "Brief explanation referencing the article.",
    "difficulty": "easy"
  }}
]
"""

QUIZ_GENERATION_PROMPT = PromptTemplate(
    input_variables=["num_questions", "title", "content"],
    template=QUIZ_GENERATION_TEMPLATE,
)


# ──────────────────────────────────────────────────────────────────────────────
# RELATED TOPICS PROMPT
# ──────────────────────────────────────────────────────────────────────────────
RELATED_TOPICS_TEMPLATE = """You are a Wikipedia knowledge expert. Based on the article below, suggest {num_topics} related Wikipedia topics that a reader would find useful for further learning.

STRICT RULES:
- Topics must be real Wikipedia article titles (things that actually exist on Wikipedia).
- Return ONLY a valid JSON array of strings. No markdown, no code fences, no explanation.
- Topics should be directly related to the article's main subject.

ARTICLE TITLE: {title}

ARTICLE SUMMARY:
{summary}

Return this exact JSON structure:
["Topic 1", "Topic 2", "Topic 3"]
"""

RELATED_TOPICS_PROMPT = PromptTemplate(
    input_variables=["num_topics", "title", "summary"],
    template=RELATED_TOPICS_TEMPLATE,
)


# ──────────────────────────────────────────────────────────────────────────────
# KEY ENTITY EXTRACTION PROMPT
# ──────────────────────────────────────────────────────────────────────────────
KEY_ENTITIES_TEMPLATE = """You are an expert in Named Entity Recognition. Extract key entities from the Wikipedia article excerpt below.

STRICT RULES:
- Only extract entities that are explicitly mentioned in the text.
- Return ONLY a valid JSON object. No markdown, no code fences, no extra text.

ARTICLE TITLE: {title}

ARTICLE CONTENT (first ~2000 chars):
{content}

Return this exact JSON structure:
{{
  "people": ["Name1", "Name2"],
  "organizations": ["Org1", "Org2"],
  "locations": ["Place1", "Place2"]
}}
"""

KEY_ENTITIES_PROMPT = PromptTemplate(
    input_variables=["title", "content"],
    template=KEY_ENTITIES_TEMPLATE,
)

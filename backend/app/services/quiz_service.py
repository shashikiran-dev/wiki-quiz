"""
Quiz Service
Orchestrates the end-to-end flow:
  1. Validate & scrape Wikipedia URL
  2. Call LLM for quiz, entities, related topics
  3. Persist to PostgreSQL
  4. Return structured response
"""

import logging
from sqlalchemy.orm import Session

from app.services.scraper import WikipediaScraper
from app.services import llm_service
from app.models.models import Article, QuizQuestion, DifficultyLevel

logger = logging.getLogger(__name__)
scraper = WikipediaScraper()


def _build_response(article: Article) -> dict:
    """Serialize an Article ORM object to the API response format."""
    return {
        "id": article.id,
        "url": article.url,
        "title": article.title,
        "summary": article.summary,
        "key_entities": article.key_entities,
        "sections": article.sections,
        "related_topics": article.related_topics,
        "quiz": [
            {
                "id": q.id,
                "question": q.question,
                "options": q.options,
                "answer": q.answer,
                "explanation": q.explanation,
                "difficulty": q.difficulty.value if q.difficulty else "medium",
            }
            for q in article.questions
        ],
        "created_at": article.created_at.isoformat(),
    }


def get_or_create_quiz(url: str, db: Session, force_regenerate: bool = False) -> dict:
    """
    Main service function called by the API route.

    - If the URL was already processed and force_regenerate=False, return cached result.
    - Otherwise: scrape → LLM → save → return.
    """
    # ── Caching: check if URL already exists in DB ────────────────────────────
    existing = db.query(Article).filter(Article.url == url).first()
    if existing and not force_regenerate:
        logger.info("Cache hit for URL: %s (article id=%d)", url, existing.id)
        return _build_response(existing)

    # ── Step 1: Scrape ────────────────────────────────────────────────────────
    logger.info("Scraping URL: %s", url)
    scraped = scraper.scrape(url)  # Raises ValueError / ConnectionError on failure

    # ── Step 2: LLM calls (run all three; partial failures are non-fatal) ─────
    logger.info("Calling LLM for quiz generation...")
    quiz_questions = llm_service.generate_quiz(
        title=scraped.title,
        content=scraped.full_text,
        num_questions=7,
    )

    logger.info("Calling LLM for key entity extraction...")
    try:
        key_entities = llm_service.extract_key_entities(
            title=scraped.title,
            content=scraped.full_text,
        )
    except Exception as e:
        logger.warning("Entity extraction failed (non-fatal): %s", e)
        key_entities = {"people": [], "organizations": [], "locations": []}

    logger.info("Calling LLM for related topics...")
    try:
        related_topics = llm_service.generate_related_topics(
            title=scraped.title,
            summary=scraped.summary,
        )
    except Exception as e:
        logger.warning("Related topics failed (non-fatal): %s", e)
        related_topics = []

    # ── Step 3: Persist to DB ─────────────────────────────────────────────────
    if existing and force_regenerate:
        # Delete old record — cascade will remove questions too
        db.delete(existing)
        db.flush()

    article = Article(
        url=scraped.url,
        title=scraped.title,
        summary=scraped.summary,
        key_entities=key_entities,
        sections=scraped.sections,
        related_topics=related_topics,
        raw_html=scraped.raw_html,
    )
    db.add(article)
    db.flush()  # Get article.id without committing yet

    for q in quiz_questions:
        difficulty = DifficultyLevel(q["difficulty"]) if q["difficulty"] in DifficultyLevel._value2member_map_ else DifficultyLevel.medium
        question = QuizQuestion(
            article_id=article.id,
            question=q["question"],
            options=q["options"],
            answer=q["answer"],
            explanation=q["explanation"],
            difficulty=difficulty,
        )
        db.add(question)

    db.commit()
    db.refresh(article)

    logger.info("Saved article id=%d with %d questions.", article.id, len(article.questions))
    return _build_response(article)


def get_all_articles(db: Session, skip: int = 0, limit: int = 50) -> list[dict]:
    """Return a paginated list of all processed articles (for Tab 2 history)."""
    articles = (
        db.query(Article)
        .order_by(Article.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [_build_response(a) for a in articles]


def get_article_by_id(article_id: int, db: Session) -> dict | None:
    """Fetch a single article by ID (for the Details modal)."""
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        return None
    return _build_response(article)

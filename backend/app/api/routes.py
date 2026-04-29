"""
Quiz API Router
Endpoints:
  POST /api/quiz/generate       → Scrape + generate quiz
  GET  /api/quiz/history        → All past quizzes (Tab 2)
  GET  /api/quiz/{id}           → Single quiz details
  GET  /api/quiz/preview        → URL preview before processing (bonus)
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.schemas import GenerateQuizRequest, PreviewResponse
from app.services import quiz_service
from app.services.scraper import WikipediaScraper

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/quiz", tags=["quiz"])
scraper = WikipediaScraper()


@router.post("/generate", summary="Generate a quiz from a Wikipedia URL")
def generate_quiz(body: GenerateQuizRequest, db: Session = Depends(get_db)):
    """
    Accepts a Wikipedia URL, scrapes the article, generates a quiz via LLM,
    stores everything in PostgreSQL, and returns the full structured response.

    If the URL was already processed, returns the cached result unless
    `force_regenerate` is true.
    """
    url = body.url.strip()

    # Basic URL validation before doing any network work
    if not scraper.validate_url(url):
        raise HTTPException(
            status_code=422,
            detail="Invalid Wikipedia URL. Must match: https://en.wikipedia.org/wiki/ARTICLE_NAME",
        )

    try:
        result = quiz_service.get_or_create_quiz(
            url=url,
            db=db,
            force_regenerate=body.force_regenerate,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception("Unexpected error during quiz generation")
        raise HTTPException(status_code=500, detail=f"Internal error: {e}")

    return result


@router.get("/history", summary="Get list of all previously generated quizzes")
def get_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Returns a paginated list of all processed Wikipedia articles.
    Used by Tab 2 (Past Quizzes).
    """
    items = quiz_service.get_all_articles(db=db, skip=skip, limit=limit)
    return {"total": len(items), "items": items}


@router.get("/preview", summary="Preview a Wikipedia URL before generating quiz (bonus)")
def preview_url(url: str = Query(..., description="Wikipedia URL to preview")):
    """
    Validates a URL and fetches the article title without running the full pipeline.
    Used for the bonus URL preview feature.
    """
    url = url.strip()

    if not scraper.validate_url(url):
        return PreviewResponse(
            title="",
            url=url,
            is_valid=False,
            message="Invalid Wikipedia URL format.",
        )

    try:
        html, final_url = scraper.fetch_page(url)
        article = scraper.parse(html, final_url)
        return PreviewResponse(
            title=article.title,
            url=final_url,
            is_valid=True,
            message=f"Article found: {article.title}",
        )
    except (ValueError, ConnectionError) as e:
        return PreviewResponse(
            title="",
            url=url,
            is_valid=False,
            message=str(e),
        )


@router.get("/{quiz_id}", summary="Get a single quiz by ID")
def get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    """
    Returns the full quiz details for a given article ID.
    Used by the Details modal in Tab 2.
    """
    result = quiz_service.get_article_by_id(article_id=quiz_id, db=db)
    if not result:
        raise HTTPException(status_code=404, detail=f"Quiz with id={quiz_id} not found.")
    return result

from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime


class GenerateQuizRequest(BaseModel):
    url: str = Field(..., description="Full Wikipedia article URL")
    force_regenerate: bool = Field(
        False,
        description="If true, re-scrape and re-generate even if URL is cached"
    )


class QuizQuestionSchema(BaseModel):
    id: int
    question: str
    options: list[str]
    answer: str
    explanation: Optional[str]
    difficulty: str


class KeyEntitiesSchema(BaseModel):
    people: list[str] = []
    organizations: list[str] = []
    locations: list[str] = []


class ArticleResponse(BaseModel):
    id: int
    url: str
    title: str
    summary: Optional[str]
    key_entities: Optional[dict]
    sections: Optional[list[str]]
    related_topics: Optional[list[str]]
    quiz: list[QuizQuestionSchema]
    created_at: str


class ArticleSummaryResponse(BaseModel):
    """Lighter response for the history list (Tab 2 table)."""
    id: int
    url: str
    title: str
    summary: Optional[str]
    created_at: str
    question_count: int


class HistoryResponse(BaseModel):
    total: int
    items: list[dict]


class PreviewResponse(BaseModel):
    """Used by the URL preview endpoint (bonus)."""
    title: str
    url: str
    is_valid: bool
    message: str

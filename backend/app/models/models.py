from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    ForeignKey, Enum as SAEnum, JSON
)
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class DifficultyLevel(str, enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class Article(Base):
    """
    Stores one row per unique Wikipedia URL that has been processed.
    """
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(2048), unique=True, nullable=False, index=True)
    title = Column(String(512), nullable=False)
    summary = Column(Text, nullable=True)

    # Stores lists/dicts as JSON: key_entities, sections, related_topics
    key_entities = Column(JSON, nullable=True)   # {people, organizations, locations}
    sections = Column(JSON, nullable=True)        # ["Early life", ...]
    related_topics = Column(JSON, nullable=True)  # ["Cryptography", ...]

    # Optional: raw HTML stored for reference (bonus requirement)
    raw_html = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # One article → many questions
    questions = relationship(
        "QuizQuestion",
        back_populates="article",
        cascade="all, delete-orphan",
        order_by="QuizQuestion.id",
    )

    def __repr__(self):
        return f"<Article id={self.id} title='{self.title}'>"


class QuizQuestion(Base):
    """
    Stores individual quiz questions tied to an Article.
    """
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False)

    question = Column(Text, nullable=False)

    # Store the four options as a JSON array: ["Option A", "Option B", ...]
    options = Column(JSON, nullable=False)

    answer = Column(String(512), nullable=False)
    explanation = Column(Text, nullable=True)
    difficulty = Column(
        SAEnum(DifficultyLevel, name="difficulty_level"),
        nullable=False,
        default=DifficultyLevel.medium,
    )

    # Back-reference to Article
    article = relationship("Article", back_populates="questions")

    def __repr__(self):
        return f"<QuizQuestion id={self.id} difficulty='{self.difficulty}'>"

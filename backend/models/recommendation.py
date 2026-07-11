from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class Recommendation(BaseModel):
    """System recommendations for SEO growth (e.g., prioritized feed)."""

    __tablename__ = "recommendations"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    page_id = Column(
        ForeignKey("pages.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    impact = Column(String(20), nullable=False)
    roi_score = Column(Integer, default=0, nullable=False, index=True)
    status = Column(String(20), default="PENDING", nullable=False, index=True)
    action_url = Column(String(512), nullable=True)

    # Relationships
    website = relationship("Website", back_populates="recommendations")
    page = relationship("Page", back_populates="recommendations")
    tasks = relationship(
        "Task", back_populates="recommendation", cascade="all, delete-orphan"
    )


class Task(BaseModel):
    """Actionable task workflow management tracking."""

    __tablename__ = "tasks"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recommendation_id = Column(
        ForeignKey("recommendations.id", ondelete="SET NULL"), nullable=True, index=True
    )
    assigned_to_id = Column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="TODO", nullable=False, index=True)
    priority = Column(String(20), default="MEDIUM", nullable=False, index=True)
    due_at = Column(DateTime, nullable=True)

    # Relationships
    website = relationship("Website", back_populates="tasks")
    recommendation = relationship("Recommendation", back_populates="tasks")
    assigned_to = relationship("User", back_populates="assigned_tasks")


class Article(BaseModel):
    """SEO Optimized content drafts and articles."""

    __tablename__ = "articles"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id = Column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    target_keyword_id = Column(
        ForeignKey("keywords.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)
    slug = Column(String(255), nullable=False, index=True)
    status = Column(String(50), default="DRAFT", nullable=False, index=True)
    published_at = Column(DateTime, nullable=True)

    # Relationships
    website = relationship("Website", back_populates="articles")
    author = relationship("User", back_populates="articles")
    target_keyword = relationship("Keyword", back_populates="articles")

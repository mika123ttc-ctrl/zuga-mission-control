from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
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
    category = Column(
        String(50), nullable=False, index=True
    )  # e.g. Content, Technical SEO, etc.
    impact = Column(String(20), nullable=False)  # Keep legacy field or default
    roi_score = Column(
        Integer, default=0, nullable=False, index=True
    )  # Used for Opportunity Score (0-100)
    status = Column(
        String(20), default="Todo", nullable=False, index=True
    )  # Todo, In Progress, Done
    action_url = Column(String(512), nullable=True)

    # Extended MVP fields
    priority = Column(Integer, nullable=True, default=50)  # 1-100
    estimated_impact = Column(Integer, nullable=True, default=50)  # 1-100
    difficulty = Column(
        String(20), nullable=True, default="Medium"
    )  # Easy, Medium, Hard
    confidence_score = Column(Float, nullable=True, default=0.8)  # 0.0 - 1.0
    reason = Column(Text, nullable=True)
    suggested_actions = Column(
        JSON().with_variant(JSONB(), "postgresql"), nullable=True
    )
    why_it_matters = Column(Text, nullable=True)
    expected_seo_outcome = Column(Text, nullable=True)
    expected_business_outcome = Column(Text, nullable=True)
    supporting_data = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=True)
    generator_type = Column(
        String(50), nullable=True, default="rule", index=True
    )  # supports 'rule', 'ai', 'hybrid'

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

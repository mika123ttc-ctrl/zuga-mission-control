from sqlalchemy import (
    JSON,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class GSCData(BaseModel):
    """Google Search Console daily performance metrics."""

    __tablename__ = "gsc_data"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=True, index=True
    )
    keyword_id = Column(
        ForeignKey("keywords.id", ondelete="CASCADE"), nullable=True, index=True
    )
    date = Column(Date, nullable=False, index=True)
    clicks = Column(Integer, default=0, nullable=False)
    impressions = Column(Integer, default=0, nullable=False)
    ctr = Column(Float, default=0.0, nullable=False)
    position = Column(Float, default=0.0, nullable=False)

    # Relationships
    website = relationship("Website", back_populates="gsc_data")
    page = relationship("Page", back_populates="gsc_data")
    keyword = relationship("Keyword", back_populates="gsc_data")


class GAData(BaseModel):
    """Google Analytics daily performance metrics."""

    __tablename__ = "ga_data"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=True, index=True
    )
    date = Column(Date, nullable=False, index=True)
    sessions = Column(Integer, default=0, nullable=False)
    pageviews = Column(Integer, default=0, nullable=False)
    bounce_rate = Column(Float, default=0.0, nullable=False)
    conversions = Column(Integer, default=0, nullable=False)
    revenue = Column(Numeric(12, 2), default=0.00, nullable=False)
    source = Column(String(100), nullable=True)
    medium = Column(String(100), nullable=True)

    # Relationships
    website = relationship("Website", back_populates="ga_data")
    page = relationship("Page", back_populates="ga_data")


class Report(BaseModel):
    """Executive / SEO analytics reports generated for workspaces."""

    __tablename__ = "reports"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by_id = Column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title = Column(String(255), nullable=False)
    report_type = Column(String(50), nullable=False, index=True)
    data = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)
    generated_at = Column(DateTime, nullable=False)

    # Relationships
    website = relationship("Website", back_populates="reports")
    created_by = relationship("User", back_populates="reports")

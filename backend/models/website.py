from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class Website(BaseModel):
    """Websites being tracked and analyzed."""

    __tablename__ = "websites"

    workspace_id = Column(
        ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    domain = Column(String(255), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    workspace = relationship("Workspace", back_populates="websites")
    pages = relationship("Page", back_populates="website", cascade="all, delete-orphan")
    competitors = relationship(
        "Competitor", back_populates="website", cascade="all, delete-orphan"
    )
    keyword_clusters = relationship(
        "KeywordCluster", back_populates="website", cascade="all, delete-orphan"
    )
    website_keywords = relationship(
        "WebsiteKeyword", back_populates="website", cascade="all, delete-orphan"
    )
    serp_rankings = relationship(
        "SERPRanking", back_populates="website", cascade="all, delete-orphan"
    )
    backlink_opportunities = relationship(
        "BacklinkOpportunity", back_populates="website", cascade="all, delete-orphan"
    )
    articles = relationship(
        "Article", back_populates="website", cascade="all, delete-orphan"
    )
    recommendations = relationship(
        "Recommendation", back_populates="website", cascade="all, delete-orphan"
    )
    tasks = relationship("Task", back_populates="website", cascade="all, delete-orphan")
    reports = relationship(
        "Report", back_populates="website", cascade="all, delete-orphan"
    )
    gsc_data = relationship(
        "GSCData", back_populates="website", cascade="all, delete-orphan"
    )
    ga_data = relationship(
        "GAData", back_populates="website", cascade="all, delete-orphan"
    )
    internal_links = relationship(
        "InternalLink", back_populates="website", cascade="all, delete-orphan"
    )


class Competitor(BaseModel):
    """Competitor domains to compare performance."""

    __tablename__ = "competitors"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    domain = Column(String(255), nullable=False, index=True)
    name = Column(String(100), nullable=True)

    # Relationships
    website = relationship("Website", back_populates="competitors")
    pages = relationship(
        "CompetitorPage", back_populates="competitor", cascade="all, delete-orphan"
    )


class CompetitorPage(BaseModel):
    """Specific competitor URLs monitored for SEO changes."""

    __tablename__ = "competitor_pages"

    competitor_id = Column(
        ForeignKey("competitors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url = Column(String(2048), nullable=False, index=True)
    meta_title = Column(String(512), nullable=True)
    meta_description = Column(String(1024), nullable=True)
    estimated_traffic = Column(Integer, default=0, nullable=False)
    last_scraped_at = Column(DateTime, nullable=True)

    # Relationships
    competitor = relationship("Competitor", back_populates="pages")

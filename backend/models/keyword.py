from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class Keyword(BaseModel):
    """Global unique keyword master table to avoid duplication."""

    __tablename__ = "keywords"

    keyword = Column(String(255), nullable=False, unique=True, index=True)
    search_volume = Column(Integer, default=0, nullable=False, index=True)
    difficulty = Column(Float, default=0.0, nullable=False, index=True)
    intent = Column(String(50), nullable=True, index=True)

    # Relationships
    website_keywords = relationship(
        "WebsiteKeyword", back_populates="keyword", cascade="all, delete-orphan"
    )
    serp_rankings = relationship(
        "SERPRanking", back_populates="keyword", cascade="all, delete-orphan"
    )
    gsc_data = relationship(
        "GSCData", back_populates="keyword", cascade="all, delete-orphan"
    )
    articles = relationship("Article", back_populates="target_keyword")


class KeywordCluster(BaseModel):
    """Semantic cluster of keywords mapped to a website."""

    __tablename__ = "keyword_clusters"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = Column(String(100), nullable=False)
    description = Column(String(512), nullable=True)

    # Relationships
    website = relationship("Website", back_populates="keyword_clusters")
    website_keywords = relationship("WebsiteKeyword", back_populates="cluster")


class WebsiteKeyword(BaseModel):
    """Tracked keywords for a specific website with stats."""

    __tablename__ = "website_keywords"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    keyword_id = Column(
        ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cluster_id = Column(
        ForeignKey("keyword_clusters.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    ranking = Column(Integer, nullable=True, index=True)
    clicks = Column(Integer, default=0, nullable=False)
    impressions = Column(Integer, default=0, nullable=False)
    ctr = Column(Float, default=0.0, nullable=False)

    # Relationships
    website = relationship("Website", back_populates="website_keywords")
    keyword = relationship("Keyword", back_populates="website_keywords")
    cluster = relationship("KeywordCluster", back_populates="website_keywords")


class SERPRanking(BaseModel):
    """Historical daily SERP rankings of website keywords."""

    __tablename__ = "serp_rankings"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    keyword_id = Column(
        ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False, index=True
    )
    rank = Column(Integer, nullable=False, index=True)
    url = Column(String(2048), nullable=True)
    search_engine = Column(String(50), default="google", nullable=False)
    recorded_at = Column(DateTime, nullable=False, index=True)

    # Relationships
    website = relationship("Website", back_populates="serp_rankings")
    keyword = relationship("Keyword", back_populates="serp_rankings")

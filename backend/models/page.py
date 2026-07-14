from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class Page(BaseModel):
    """Pages discovered or crawled for a website."""

    __tablename__ = "pages"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url = Column(String(2048), nullable=False, index=True)
    status_code = Column(Integer, nullable=True)
    meta_title = Column(String(512), nullable=True)
    meta_description = Column(String(1024), nullable=True)
    h1_header = Column(String(512), nullable=True)
    h2_headers = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=True)
    word_count = Column(Integer, default=0, nullable=False)
    is_indexable = Column(Boolean, default=True, nullable=False)
    last_crawled_at = Column(DateTime, nullable=True)
    canonical_url = Column(String(2048), nullable=True)
    inlinks_count = Column(Integer, default=0, nullable=False)
    outlinks_count = Column(Integer, default=0, nullable=False)
    response_time = Column(Float, nullable=True)
    last_modified = Column(String(255), nullable=True)

    # Relationships
    website = relationship("Website", back_populates="pages")
    schema_markups = relationship(
        "SchemaMarkup",
        back_populates="page",
        cascade="all, delete-orphan",
    )
    # Maintain legacy alias / attribute for backward compatibility
    @property
    def schema_markup(self):
        return self.schema_markups[0] if self.schema_markups else None

    backlinks = relationship(
        "Backlink", back_populates="page", cascade="all, delete-orphan"
    )
    backlink_opportunities = relationship(
        "BacklinkOpportunity",
        back_populates="target_page_suggestion",
        cascade="all, delete-orphan",
    )
    recommendations = relationship(
        "Recommendation", back_populates="page", cascade="all, delete-orphan"
    )
    gsc_data = relationship(
        "GSCData", back_populates="page", cascade="all, delete-orphan"
    )
    ga_data = relationship(
        "GAData", back_populates="page", cascade="all, delete-orphan"
    )

    # Source internal links (outgoing from this page)
    outgoing_internal_links = relationship(
        "InternalLink",
        foreign_keys="InternalLink.source_page_id",
        back_populates="source_page",
        cascade="all, delete-orphan",
    )
    # Target internal links (incoming to this page)
    incoming_internal_links = relationship(
        "InternalLink",
        foreign_keys="InternalLink.target_page_id",
        back_populates="target_page",
        cascade="all, delete-orphan",
    )

    # Images on this page
    images = relationship(
        "PageImage",
        back_populates="page",
        cascade="all, delete-orphan",
    )

    # External links on this page
    external_links = relationship(
        "PageExternalLink",
        back_populates="page",
        cascade="all, delete-orphan",
    )


class InternalLink(BaseModel):
    """Internal links mapping between pages on the same website."""

    __tablename__ = "internal_links"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    anchor_text = Column(String(512), nullable=True)
    is_nofollow = Column(Boolean, default=False, nullable=False)

    # Relationships
    website = relationship("Website", back_populates="internal_links")
    source_page = relationship(
        "Page", foreign_keys=[source_page_id], back_populates="outgoing_internal_links"
    )
    target_page = relationship(
        "Page", foreign_keys=[target_page_id], back_populates="incoming_internal_links"
    )


class SchemaMarkup(BaseModel):
    """Schema markup / structured JSON-LD data of a page."""

    __tablename__ = "schema_markups"

    page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    schema_type = Column(String(100), nullable=False, index=True)
    json_data = Column(JSON().with_variant(JSONB(), "postgresql"), nullable=False)

    # Relationships
    page = relationship("Page", back_populates="schema_markups")


class PageImage(BaseModel):
    """Images found on a specific page during crawling."""

    __tablename__ = "page_images"

    page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url = Column(String(2048), nullable=False, index=True)
    alt_text = Column(String(1024), nullable=True)

    page = relationship("Page", back_populates="images")


class PageExternalLink(BaseModel):
    """External links found on crawled pages."""

    __tablename__ = "page_external_links"

    page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url = Column(String(2048), nullable=False, index=True)
    anchor_text = Column(String(512), nullable=True)

    page = relationship("Page", back_populates="external_links")


class CrawlJob(BaseModel):
    """Tracks asynchronous crawl execution state and progress."""

    __tablename__ = "crawl_jobs"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status = Column(String(20), default="queued", nullable=False, index=True)  # queued, running, completed, failed, cancelled
    pages_crawled = Column(Integer, default=0, nullable=False)
    pages_remaining = Column(Integer, default=0, nullable=False)
    percentage = Column(Float, default=0.0, nullable=False)
    estimated_remaining_seconds = Column(Float, default=0.0, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    warning_message = Column(Text, nullable=True)

    # Relationship back to Website (not strictly required to change Website class, but we can access it)
    website = relationship("Website")

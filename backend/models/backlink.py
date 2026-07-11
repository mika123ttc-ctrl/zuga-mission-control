from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class Backlink(BaseModel):
    """External backlinks pointing to pages on our website."""

    __tablename__ = "backlinks"

    page_id = Column(
        ForeignKey("pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_url = Column(String(2048), nullable=False, index=True)
    source_domain = Column(String(255), nullable=False, index=True)
    anchor_text = Column(String(512), nullable=True)
    target_url = Column(String(2048), nullable=False)
    is_nofollow = Column(Boolean, default=False, nullable=False)
    domain_authority = Column(Integer, default=0, nullable=False, index=True)
    page_authority = Column(Integer, default=0, nullable=False)
    last_seen_at = Column(DateTime, nullable=True)

    # Relationships
    page = relationship("Page", back_populates="backlinks")


class BacklinkOpportunity(BaseModel):
    """AI-detected or scraped backlink outreach targets."""

    __tablename__ = "backlink_opportunities"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_url = Column(String(2048), nullable=False)
    source_domain = Column(String(255), nullable=False, index=True)
    anchor_text_suggestion = Column(String(512), nullable=True)
    target_page_suggestion_id = Column(
        ForeignKey("pages.id", ondelete="SET NULL"), nullable=True, index=True
    )
    domain_authority = Column(Integer, default=0, nullable=False, index=True)
    contact_email = Column(String(255), nullable=True)
    status = Column(String(50), default="OPPORTUNITY", nullable=False, index=True)
    notes = Column(Text, nullable=True)

    # Relationships
    website = relationship("Website", back_populates="backlink_opportunities")
    target_page_suggestion = relationship(
        "Page", back_populates="backlink_opportunities"
    )

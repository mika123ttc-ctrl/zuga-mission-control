from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from backend.models.base import BaseModel


class CrawlJob(BaseModel):
    """Crawl jobs tracking progression and status of website crawls."""

    __tablename__ = "crawl_jobs"

    website_id = Column(
        ForeignKey("websites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status = Column(
        String(50), default="queued", nullable=False
    )  # queued, running, completed, failed, cancelled
    total_pages = Column(Integer, default=0, nullable=False)
    remaining_pages = Column(Integer, default=0, nullable=False)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    # Relationships
    website = relationship("Website")

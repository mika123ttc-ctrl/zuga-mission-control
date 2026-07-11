from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from backend.database.session import Base


class BaseModel(Base):
    """Abstract Base Model with common audit timestamps."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class Recommendation(BaseModel):
    """System recommendations for SEO growth."""

    __tablename__ = "recommendations"

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    impact = Column(String(20), nullable=False)
    status = Column(String(20), default="PENDING", nullable=False, index=True)
    action_url = Column(String(512), nullable=True)

from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime

from backend.database.session import Base


class BaseModel(Base):
    """Abstract Base Model with common audit timestamps and BigInteger primary key."""

    __abstract__ = True

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

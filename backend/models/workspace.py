from sqlalchemy import Boolean, Column, ForeignKey, String, Table
from sqlalchemy.orm import relationship

from backend.database.session import Base
from backend.models.base import BaseModel

# Association table for User <-> Workspace (Many-to-Many)
workspace_users = Table(
    "workspace_users",
    Base.metadata,
    Column(
        "workspace_id",
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class User(BaseModel):
    """User accounts."""

    __tablename__ = "users"

    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)

    # Relationships
    workspaces = relationship(
        "Workspace", secondary=workspace_users, back_populates="users"
    )
    assigned_tasks = relationship("Task", back_populates="assigned_to")
    articles = relationship("Article", back_populates="author")
    reports = relationship("Report", back_populates="created_by")


class Workspace(BaseModel):
    """Workspaces for multi-tenancy SaaS grouping."""

    __tablename__ = "workspaces"

    name = Column(String(100), nullable=False)

    # Relationships
    users = relationship("User", secondary=workspace_users, back_populates="workspaces")
    websites = relationship(
        "Website", back_populates="workspace", cascade="all, delete-orphan"
    )

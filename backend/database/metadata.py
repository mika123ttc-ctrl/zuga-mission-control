# Alembic config for Zuga Mission Control

# Import all models to ensure they are discovered by Alembic's env.py
from backend.database.session import Base  # noqa: F401

# Import all models from our package to register them with metadata
from backend.models import (  # noqa: F401
    User,
    Workspace,
    workspace_users,
    Website,
    Competitor,
    CompetitorPage,
    Keyword,
    KeywordCluster,
    WebsiteKeyword,
    SERPRanking,
    Page,
    InternalLink,
    SchemaMarkup,
    Backlink,
    BacklinkOpportunity,
    Recommendation,
    Task,
    Article,
    GSCData,
    GAData,
    Report,
)

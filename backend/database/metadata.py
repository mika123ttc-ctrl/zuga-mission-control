# Alembic config for Zuga Mission Control

# Import all models to ensure they are discovered by Alembic's env.py
from backend.database.session import Base  # noqa: F401

# Import all models from our package to register them with metadata
from backend.models import (  # noqa: F401
    Article,
    Backlink,
    BacklinkOpportunity,
    Competitor,
    CompetitorPage,
    CrawlJob,
    GAData,
    GSCData,
    InternalLink,
    Keyword,
    KeywordCluster,
    Page,
    PageExternalLink,
    PageImage,
    Recommendation,
    Report,
    SchemaMarkup,
    SERPRanking,
    Task,
    User,
    Website,
    WebsiteKeyword,
    Workspace,
    workspace_users,
)

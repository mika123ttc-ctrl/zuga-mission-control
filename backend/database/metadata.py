# Alembic config for Zuga Mission Control

# Import all models to ensure they are discovered by Alembic's env.py
from backend.database.session import Base  # noqa: F401
from backend.models.base import Recommendation  # noqa: F401

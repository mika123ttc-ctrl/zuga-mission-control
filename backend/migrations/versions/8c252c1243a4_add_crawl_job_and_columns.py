"""add_crawl_job_and_columns

Revision ID: 8c252c1243a4
Revises: 7d54aa7212b5
Create Date: 2026-07-15 02:47:14.854841

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "8c252c1243a4"
down_revision: Union[str, None] = "7d54aa7212b5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create crawl_jobs table
    op.create_table(
        "crawl_jobs",
        sa.Column(
            "website_id",
            sa.Integer().with_variant(sa.BigInteger(), "postgresql"),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("total_pages", sa.Integer(), nullable=False),
        sa.Column("remaining_pages", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.Column(
            "id",
            sa.Integer().with_variant(sa.BigInteger(), "postgresql"),
            autoincrement=True,
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["website_id"], ["websites.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_crawl_jobs_website_id"), "crawl_jobs", ["website_id"], unique=False
    )

    # 2. Add h2s, external_links, and images_data JSON columns to pages
    op.add_column(
        "pages",
        sa.Column(
            "h2s",
            sa.JSON().with_variant(
                postgresql.JSONB(astext_type=sa.Text()), "postgresql"
            ),
            nullable=True,
        ),
    )
    op.add_column(
        "pages",
        sa.Column(
            "external_links",
            sa.JSON().with_variant(
                postgresql.JSONB(astext_type=sa.Text()), "postgresql"
            ),
            nullable=True,
        ),
    )
    op.add_column(
        "pages",
        sa.Column(
            "images_data",
            sa.JSON().with_variant(
                postgresql.JSONB(astext_type=sa.Text()), "postgresql"
            ),
            nullable=True,
        ),
    )


def downgrade() -> None:
    # 1. Drop JSON columns from pages
    op.drop_column("pages", "images_data")
    op.drop_column("pages", "external_links")
    op.drop_column("pages", "h2s")

    # 2. Drop crawl_jobs table
    op.drop_index(op.f("ix_crawl_jobs_website_id"), table_name="crawl_jobs")
    op.drop_table("crawl_jobs")

"""add_mvp_schema_fields

Revision ID: 7d54aa7212b5
Revises: 726d0e210a36
Create Date: 2026-07-13 13:09:58.425149

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "7d54aa7212b5"
down_revision: Union[str, None] = "726d0e210a36"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Pages fields
    op.add_column(
        "pages", sa.Column("canonical_url", sa.String(length=2048), nullable=True)
    )
    op.add_column(
        "pages",
        sa.Column("inlinks_count", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "pages",
        sa.Column("outlinks_count", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column("pages", sa.Column("response_time", sa.Float(), nullable=True))
    op.add_column(
        "pages", sa.Column("last_modified", sa.String(length=255), nullable=True)
    )

    # Recommendations fields
    op.add_column(
        "recommendations", sa.Column("why_it_matters", sa.Text(), nullable=True)
    )
    op.add_column(
        "recommendations", sa.Column("expected_seo_outcome", sa.Text(), nullable=True)
    )
    op.add_column(
        "recommendations",
        sa.Column("expected_business_outcome", sa.Text(), nullable=True),
    )
    op.add_column(
        "recommendations",
        sa.Column(
            "supporting_data",
            sa.JSON().with_variant(
                postgresql.JSONB(astext_type=sa.Text()), "postgresql"
            ),
            nullable=True,
        ),
    )
    op.add_column(
        "recommendations",
        sa.Column(
            "generator_type", sa.String(length=50), server_default="rule", nullable=True
        ),
    )
    op.create_index(
        "ix_recommendations_generator_type",
        "recommendations",
        ["generator_type"],
        unique=False,
    )


def downgrade() -> None:
    # Recommendations index and fields
    op.drop_index("ix_recommendations_generator_type", table_name="recommendations")
    op.drop_column("recommendations", "generator_type")
    op.drop_column("recommendations", "supporting_data")
    op.drop_column("recommendations", "expected_business_outcome")
    op.drop_column("recommendations", "expected_seo_outcome")
    op.drop_column("recommendations", "why_it_matters")

    # Pages fields
    op.drop_column("pages", "last_modified")
    op.drop_column("pages", "response_time")
    op.drop_column("pages", "outlinks_count")
    op.drop_column("pages", "inlinks_count")
    op.drop_column("pages", "canonical_url")

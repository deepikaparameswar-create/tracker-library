"""create tracker database tables

Revision ID: 47bca14329ae
Revises:
Create Date: 2026-12-26
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "47bca14329ae"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "records",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("description", sa.Text(), server_default=sa.text("''"), nullable=False),
        sa.Column("owner", sa.String(80), nullable=False),
        sa.Column("category", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), server_default=sa.text("'new'"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint(
            "char_length(btrim(title)) BETWEEN 3 AND 120",
            name="records_title_length",
        ),
        sa.CheckConstraint(
            "char_length(description) <= 2000",
            name="records_description_length",
        ),
        sa.CheckConstraint(
            "char_length(btrim(owner)) BETWEEN 1 AND 80",
            name="records_owner_length",
        ),
        sa.CheckConstraint(
            "category IN ('hardware', 'software', 'access', 'other')",
            name="records_category_allowed",
        ),
        sa.CheckConstraint(
            "status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')",
            name="records_status_allowed",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "idx_records_status_category_created_at",
        "records",
        ["status", "category", sa.text("created_at DESC")],
    )
    op.create_index(
        "idx_records_title_lower",
        "records",
        [sa.text("lower(title)")],
    )

    op.create_table(
        "status_events",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("record_id", sa.BigInteger(), nullable=False),
        sa.Column("old_status", sa.String(20), nullable=False),
        sa.Column("new_status", sa.String(20), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint(
            "old_status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')",
            name="status_events_old_status_allowed",
        ),
        sa.CheckConstraint(
            "new_status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')",
            name="status_events_new_status_allowed",
        ),
        sa.ForeignKeyConstraint(
            ["record_id"],
            ["records.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "idx_status_events_record_changed_at",
        "status_events",
        ["record_id", sa.text("changed_at DESC"), sa.text("id DESC")],
    )


def downgrade() -> None:
    op.drop_index(
        "idx_status_events_record_changed_at",
        table_name="status_events",
    )
    op.drop_table("status_events")

    op.drop_index("idx_records_title_lower", table_name="records")
    op.drop_index(
        "idx_records_status_category_created_at",
        table_name="records",
    )
    op.drop_table("records")
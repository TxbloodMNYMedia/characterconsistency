"""Initial schema: characters and their generations.

Revision ID: c0a1b2c3d4e5
Revises:
Create Date: 2025-12-14

"""

import sqlalchemy as sa
from alembic import op

revision: str = "c0a1b2c3d4e5"
down_revision: str | None = None
branch_labels: str | None = "characters"
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "character",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("notes", sa.String(length=4000), nullable=False, server_default=""),
        sa.Column("bible", sa.String(length=20000), nullable=False, server_default=""),
        sa.Column("reference_file_id", sa.String(length=200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "generation",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("character_id", sa.Uuid(), sa.ForeignKey("character.id"), nullable=False),
        sa.Column("style", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("scene", sa.String(length=2000), nullable=False, server_default=""),
        sa.Column("clothing", sa.String(length=1000), nullable=False, server_default=""),
        sa.Column("pose", sa.String(length=1000), nullable=False, server_default=""),
        sa.Column("mood", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("lighting", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("mode", sa.String(length=20), nullable=False, server_default="hybrid"),
        sa.Column("full_prompt", sa.String(length=20000), nullable=False, server_default=""),
        sa.Column("image_file_id", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("conversation_id", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_generation_character_id", "generation", ["character_id"])


def downgrade() -> None:
    op.drop_index("ix_generation_character_id", table_name="generation")
    op.drop_table("generation")
    op.drop_table("character")

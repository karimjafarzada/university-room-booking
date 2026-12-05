"""slots cədvəlini yarat

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-03
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "slots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("room_id", sa.Integer(), sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("start_time", sa.DateTime(timezone=True), nullable=False),
        # Bu unikal indeks həm təkrar slotun qarşısını alır, həm də room_id ilə axtarışı
        # sürətləndirir (indeks room_id ilə başlayır), ona görə ayrıca indeks lazım deyil.
        sa.UniqueConstraint("room_id", "start_time", name="uq_slots_room_id_start_time"),
    )


def downgrade() -> None:
    op.drop_table("slots")

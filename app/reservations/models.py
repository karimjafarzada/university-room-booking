from sqlalchemy import CheckConstraint, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

UNIQUE_ACTIVE_SLOT = "uq_reservations_active_slot_id"


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'cancelled')", name="ck_reservations_status"),
        # Şərtli (partial) unikal indeks: yalnız aktiv rezervlər arasında slot_id təkrarlana
        # bilməz. Ləğv edilmiş rezervlər tarixçədə istənilən sayda qala bilər.
        Index(
            UNIQUE_ACTIVE_SLOT,
            "slot_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slot_id: Mapped[int] = mapped_column(ForeignKey("slots.id"))
    status: Mapped[str] = mapped_column(String(20))

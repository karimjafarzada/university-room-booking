from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

UNIQUE_ROOM_START = "uq_slots_room_id_start_time"


class Slot(Base):
    __tablename__ = "slots"
    # Eyni otaqda eyni başlanğıc vaxtı ilə iki slot olmasın. Qaydanı baza özü qoruyur,
    # ona görə iki paralel sorğu da bu yoxlamadan yan keçə bilmir.
    __table_args__ = (UniqueConstraint("room_id", "start_time", name=UNIQUE_ROOM_START),)

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))

"""Slots modulunun açıq interfeysi. Reservations modulu slotu yalnız get_slot ilə tapır."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.rooms.service import room_exists
from app.slots.models import UNIQUE_ROOM_START, Slot
from app.slots.schemas import SlotCreate, SlotRead


class RoomNotFoundError(Exception):
    pass


class SlotAlreadyExistsError(Exception):
    pass


def get_slot(db: Session, slot_id: int) -> SlotRead | None:
    """slot_id ilə slotu qaytarır. Slot yoxdursa None qaytarır."""
    slot = db.get(Slot, slot_id)
    return SlotRead.model_validate(slot) if slot else None


def create_slot(db: Session, room_id: int, data: SlotCreate) -> SlotRead:
    if not room_exists(db, room_id):
        raise RoomNotFoundError

    slot = Slot(room_id=room_id, start_time=data.start_time)
    db.add(slot)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        # Yalnız bizim unikal məhdudiyyət pozulubsa 409-dur. Başqa xətanı gizlətmirik.
        if getattr(exc.orig.diag, "constraint_name", None) == UNIQUE_ROOM_START:
            raise SlotAlreadyExistsError from exc
        raise
    return SlotRead.model_validate(slot)


def list_slots(db: Session, room_id: int) -> list[SlotRead]:
    if not room_exists(db, room_id):
        raise RoomNotFoundError

    slots = db.scalars(select(Slot).where(Slot.room_id == room_id).order_by(Slot.start_time))
    return [SlotRead.model_validate(slot) for slot in slots]

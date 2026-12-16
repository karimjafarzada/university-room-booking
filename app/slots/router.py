from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app.db import DbSession
from app.reservations.schemas import MAX_ID
from app.reservations.service import get_active_slot_ids
from app.slots import service
from app.slots.schemas import SlotCreate, SlotRead, SlotWithAvailability

router = APIRouter(tags=["Slots"])

ROOM_NOT_FOUND = "Otaq tapılmadı"

# PostgreSQL integer həddindən böyük id bazada xəta (500) yaradardı, ona görə 422 qaytarırıq.
RoomId = Annotated[int, Path(ge=1, le=MAX_ID)]


def _with_availability(slot: SlotRead, is_available: bool) -> SlotWithAvailability:
    return SlotWithAvailability(
        id=slot.id, room_id=slot.room_id, start_time=slot.start_time, is_available=is_available
    )


@router.post(
    "/rooms/{room_id}/slots",
    response_model=SlotWithAvailability,
    status_code=status.HTTP_201_CREATED,
)
def create_slot(room_id: RoomId, data: SlotCreate, db: DbSession) -> SlotWithAvailability:
    try:
        slot = service.create_slot(db, room_id, data)
    except service.RoomNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, ROOM_NOT_FOUND) from None
    except service.SlotAlreadyExistsError:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Bu otaqda həmin başlanğıc vaxtı ilə slot artıq var"
        ) from None
    # Yeni yaradılmış slotun rezervi ola bilməz.
    return _with_availability(slot, is_available=True)


@router.get("/rooms/{room_id}/slots", response_model=list[SlotWithAvailability])
def list_slots(room_id: RoomId, db: DbSession) -> list[SlotWithAvailability]:
    try:
        slots = service.list_slots(db, room_id)
    except service.RoomNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, ROOM_NOT_FOUND) from None

    # Boş/dolu vəziyyətini Reservations modulu bilir, bir sorğu ilə hamısını soruşuruq.
    reserved = get_active_slot_ids(db, [slot.id for slot in slots])
    return [_with_availability(slot, is_available=slot.id not in reserved) for slot in slots]

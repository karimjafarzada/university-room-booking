from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app.db import DbSession
from app.reservations import service
from app.reservations.schemas import MAX_ID, ReservationCreate, ReservationRead

router = APIRouter(tags=["Reservations"])

RESERVATION_NOT_FOUND = "Rezerv tapılmadı"

ReservationId = Annotated[int, Path(ge=1, le=MAX_ID)]


@router.post("/reservations", response_model=ReservationRead, status_code=status.HTTP_201_CREATED)
def create_reservation(data: ReservationCreate, db: DbSession) -> ReservationRead:
    try:
        return service.create_reservation(db, data.slot_id)
    except service.SlotNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Slot tapılmadı") from None
    except service.SlotAlreadyReservedError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Bu slot artıq rezerv edilib") from None


@router.get("/reservations/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: ReservationId, db: DbSession) -> ReservationRead:
    try:
        return service.get_reservation(db, reservation_id)
    except service.ReservationNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, RESERVATION_NOT_FOUND) from None


@router.delete("/reservations/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_reservation(reservation_id: ReservationId, db: DbSession) -> None:
    try:
        service.cancel_reservation(db, reservation_id)
    except service.ReservationNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, RESERVATION_NOT_FOUND) from None

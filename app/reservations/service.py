"""Reservations modulunun açıq interfeysi. Bu modulun sahibi Üzv 2-dir (Fatimə)."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.reservations.models import UNIQUE_ACTIVE_SLOT, Reservation
from app.reservations.schemas import ReservationRead, ReservationStatus
from app.slots.service import get_slot


class SlotNotFoundError(Exception):
    pass


class SlotAlreadyReservedError(Exception):
    pass


class ReservationNotFoundError(Exception):
    pass


def create_reservation(db: Session, slot_id: int) -> ReservationRead:
    if get_slot(db, slot_id) is None:
        raise SlotNotFoundError

    # Əvvəlcədən "slot boşdurmu?" deyə yoxlamırıq: iki paralel sorğu ikisi də "boşdur"
    # görə bilər. Qaydanı INSERT anında bazadakı şərtli unikal indeks qoruyur.
    reservation = Reservation(slot_id=slot_id, status=ReservationStatus.ACTIVE.value)
    db.add(reservation)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        # Yalnız bizim indeks pozulubsa 409-dur. Başqa xətanı gizlətmirik.
        if getattr(exc.orig.diag, "constraint_name", None) == UNIQUE_ACTIVE_SLOT:
            raise SlotAlreadyReservedError from exc
        raise
    return ReservationRead.model_validate(reservation)


def get_reservation(db: Session, reservation_id: int) -> ReservationRead:
    return ReservationRead.model_validate(_find(db, reservation_id))


def cancel_reservation(db: Session, reservation_id: int) -> None:
    """Rezervi silmir, statusunu dəyişir. Təkrar ləğv heç nəyi dəyişmir."""
    reservation = _find(db, reservation_id)
    reservation.status = ReservationStatus.CANCELLED.value
    db.commit()


def get_active_slot_ids(db: Session, slot_ids: list[int]) -> set[int]:
    """Verilən slotlardan aktiv rezervi olanların id-lərini qaytarır."""
    query = select(Reservation.slot_id).where(
        Reservation.slot_id.in_(slot_ids),
        Reservation.status == ReservationStatus.ACTIVE.value,
    )
    return set(db.scalars(query))


def _find(db: Session, reservation_id: int) -> Reservation:
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise ReservationNotFoundError
    return reservation

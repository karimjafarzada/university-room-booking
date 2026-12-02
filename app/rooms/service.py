"""Rooms modulunun açıq interfeysi.

Digər modullar otaqlara yalnız bu funksiyalarla müraciət edir.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.rooms.models import Room
from app.rooms.schemas import RoomCreate, RoomRead


def create_room(db: Session, data: RoomCreate) -> RoomRead:
    room = Room(name=data.name, type=data.type.value)
    db.add(room)
    db.commit()
    return RoomRead.model_validate(room)


def list_rooms(db: Session) -> list[RoomRead]:
    rooms = db.scalars(select(Room).order_by(Room.id))
    return [RoomRead.model_validate(room) for room in rooms]


def room_exists(db: Session, room_id: int) -> bool:
    return db.get(Room, room_id) is not None

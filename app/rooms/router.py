from fastapi import APIRouter, status

from app.db import DbSession
from app.rooms import service
from app.rooms.schemas import RoomCreate, RoomRead

router = APIRouter(tags=["Rooms"])


@router.post("/rooms", response_model=RoomRead, status_code=status.HTTP_201_CREATED)
def create_room(data: RoomCreate, db: DbSession) -> RoomRead:
    return service.create_room(db, data)


@router.get("/rooms", response_model=list[RoomRead])
def list_rooms(db: DbSession) -> list[RoomRead]:
    return service.list_rooms(db)

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

# PostgreSQL integer tipinin yuxarı həddi. Daha böyük id bazada xəta (500) yaradardı.
MAX_ID = 2_147_483_647

DbId = Annotated[int, Field(ge=1, le=MAX_ID)]


class ReservationStatus(StrEnum):
    ACTIVE = "active"
    CANCELLED = "cancelled"


class ReservationCreate(BaseModel):
    slot_id: DbId


class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slot_id: int
    status: ReservationStatus

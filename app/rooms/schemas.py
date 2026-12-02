from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class RoomType(StrEnum):
    CLASSROOM = "classroom"
    LAB = "lab"


class RoomCreate(BaseModel):
    # strip_whitespace: "   " kimi ad boş sayılır və min_length=1 səbəbindən 422 qaytarır.
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    type: RoomType


class RoomRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: RoomType

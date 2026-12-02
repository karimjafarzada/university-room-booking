from datetime import datetime, timedelta

from pydantic import AwareDatetime, BaseModel, ConfigDict, computed_field, field_validator

SLOT_DURATION = timedelta(hours=1)


class SlotCreate(BaseModel):
    # AwareDatetime: saat qurşağı olmayan vaxt ("2026-12-10T09:00:00") 422 qaytarır.
    start_time: AwareDatetime

    @field_validator("start_time")
    @classmethod
    def must_start_on_the_hour(cls, value: datetime) -> datetime:
        if value.minute or value.second or value.microsecond:
            raise ValueError("slot tam saatda başlamalıdır, məsələn 09:00")
        return value


class SlotRead(BaseModel):
    """Slots modulunun digər modullara verdiyi slot məlumatı."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    start_time: datetime

    @computed_field
    @property
    def end_time(self) -> datetime:
        return self.start_time + SLOT_DURATION


class SlotWithAvailability(SlotRead):
    is_available: bool

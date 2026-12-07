from datetime import UTC, datetime, timedelta

from pydantic import AwareDatetime, BaseModel, ConfigDict, computed_field, field_validator

SLOT_DURATION = timedelta(hours=1)


class SlotCreate(BaseModel):
    # AwareDatetime: saat qurşağı olmayan vaxt ("2026-12-10T09:00:00") 422 qaytarır.
    start_time: AwareDatetime

    @field_validator("start_time", mode="before")
    @classmethod
    def parse_iso_start_time(cls, value: object) -> datetime:
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            return datetime.fromisoformat(value)
        raise ValueError("start_time ISO 8601 formatında mətn olmalıdır")

    @field_validator("start_time")
    @classmethod
    def must_start_on_the_hour_in_utc(cls, value: datetime) -> datetime:
        # Əvvəl UTC-yə çeviririk, sonra yoxlayırıq. Yoxsa 09:00+03:30 (UTC-də 05:30)
        # "tam saat" kimi qəbul olunur və 09:00+04:00 slotu ilə 30 dəqiqə üst-üstə düşür.
        try:
            value = value.astimezone(UTC)
        except OverflowError as exc:
            raise ValueError("slotun başlanğıcı UTC tarix aralığından kənardadır") from exc
        if value > datetime.max.replace(tzinfo=UTC) - SLOT_DURATION:
            raise ValueError("slotun bitmə vaxtı dəstəklənən tarix aralığından kənardadır")
        if value.minute or value.second or value.microsecond:
            raise ValueError("slot UTC-də tam saatda başlamalıdır, məsələn 09:00Z")
        return value


class SlotRead(BaseModel):
    """Slots modulunun digər modullara verdiyi slot məlumatı."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    start_time: datetime

    @field_validator("start_time")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        # Baza vaxtı bağlantının saat qurşağında qaytara bilər. API həmişə UTC ("Z") verir.
        return value.astimezone(UTC)

    @computed_field
    @property
    def end_time(self) -> datetime:
        return self.start_time + SLOT_DURATION


class SlotWithAvailability(SlotRead):
    is_available: bool

"""Bir saatlıq slot qaydasının unit testləri (bazasız)."""

from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.slots.schemas import SlotCreate, SlotRead

BAKU = timezone(timedelta(hours=4))


def test_whole_hour_with_timezone_is_accepted():
    slot = SlotCreate(start_time="2026-12-10T09:00:00+04:00")
    assert slot.start_time == datetime(2026, 12, 10, 9, tzinfo=BAKU)


@pytest.mark.parametrize(
    "start_time",
    [
        "2026-12-10T09:30:00+04:00",  # tam saat deyil
        "2026-12-10T09:00:15+04:00",  # saniyə var
        "2026-12-10T09:00:00",  # saat qurşağı yoxdur
        "10-12-2026 09:00",  # ISO 8601 deyil
        "",
    ],
)
def test_invalid_start_time_is_rejected(start_time):
    with pytest.raises(ValidationError):
        SlotCreate(start_time=start_time)


def test_end_time_is_one_hour_after_start():
    slot = SlotRead(id=1, room_id=1, start_time=datetime(2026, 12, 10, 9, tzinfo=BAKU))
    assert slot.end_time == datetime(2026, 12, 10, 10, tzinfo=BAKU)

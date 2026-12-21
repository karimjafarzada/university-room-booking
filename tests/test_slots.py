from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from app.slots.models import Slot
from app.slots.service import get_slot


def test_create_slot(client, room_id):
    response = client.post(f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00Z"})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "room_id": room_id,
        "start_time": "2026-12-10T09:00:00Z",
        "end_time": "2026-12-10T10:00:00Z",
        "is_available": True,
    }


def test_list_slots_sorted_by_start_time(client, room_id):
    for hour in ("11", "09", "10"):
        client.post(f"/rooms/{room_id}/slots", json={"start_time": f"2026-12-10T{hour}:00:00Z"})

    response = client.get(f"/rooms/{room_id}/slots")

    assert response.status_code == 200
    starts = [slot["start_time"] for slot in response.json()]
    assert starts == ["2026-12-10T09:00:00Z", "2026-12-10T10:00:00Z", "2026-12-10T11:00:00Z"]
    assert all(slot["is_available"] for slot in response.json())


def test_list_slots_shows_only_this_rooms_slots(client, room_id):
    other = client.post("/rooms", json={"name": "B-202", "type": "classroom"}).json()["id"]
    client.post(f"/rooms/{other}/slots", json={"start_time": "2026-12-10T09:00:00Z"})

    assert client.get(f"/rooms/{room_id}/slots").json() == []


def test_create_slot_for_unknown_room_returns_404(client):
    response = client.post("/rooms/999/slots", json={"start_time": "2026-12-10T09:00:00Z"})

    assert response.status_code == 404


def test_list_slots_for_unknown_room_returns_404(client):
    assert client.get("/rooms/999/slots").status_code == 404


@pytest.mark.parametrize("bad_room_id", [0, -1, 2_147_483_648, 99_999_999_999])
def test_out_of_range_room_id_returns_422(client, bad_room_id):
    # PostgreSQL integer həddindən kənar id bazaya çatmamalıdır, yoxsa 500 olardı.
    body = {"start_time": "2026-12-10T09:00:00Z"}
    assert client.get(f"/rooms/{bad_room_id}/slots").status_code == 422
    assert client.post(f"/rooms/{bad_room_id}/slots", json=body).status_code == 422


def test_create_slot_with_invalid_time_returns_422(client, room_id):
    for start_time in ("not-a-date", "2026-12-10T09:30:00Z", "2026-12-10T09:00:00"):
        response = client.post(f"/rooms/{room_id}/slots", json={"start_time": start_time})
        assert response.status_code == 422, start_time


@pytest.mark.parametrize(
    "start_time",
    [
        1796893200,
        "1796893200",
        "9999-12-31T23:00:00Z",
        "9999-12-31T23:00:00-01:00",
    ],
)
def test_invalid_slot_start_time_is_rejected_before_insert(client, db, room_id, start_time):
    response = client.post(f"/rooms/{room_id}/slots", json={"start_time": start_time})

    assert response.status_code == 422
    assert db.scalar(select(Slot.id).where(Slot.room_id == room_id)) is None


def test_duplicate_slot_returns_409(client, room_id):
    body = {"start_time": "2026-12-10T09:00:00Z"}
    assert client.post(f"/rooms/{room_id}/slots", json=body).status_code == 201

    response = client.post(f"/rooms/{room_id}/slots", json=body)

    assert response.status_code == 409
    assert len(client.get(f"/rooms/{room_id}/slots").json()) == 1


def test_same_moment_in_another_timezone_is_duplicate(client, room_id):
    # 13:00 Bakı vaxtı = 09:00 UTC, yəni eyni an. Baza vaxtı UTC-də müqayisə edir.
    client.post(f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00Z"})

    response = client.post(
        f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T13:00:00+04:00"}
    )

    assert response.status_code == 409


def test_non_whole_hour_in_utc_returns_422(client, room_id):
    # 09:00+04:00 = 05:00 UTC, 09:00+03:30 = 05:30 UTC: ikinci slot birincisi ilə üst-üstə düşərdi.
    first = client.post(f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00+04:00"})
    assert first.status_code == 201

    response = client.post(
        f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00+03:30"}
    )

    assert response.status_code == 422
    assert len(client.get(f"/rooms/{room_id}/slots").json()) == 1


def test_times_are_returned_in_utc(client, room_id):
    response = client.post(
        f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00+04:00"}
    )

    assert response.status_code == 201
    assert response.json()["start_time"] == "2026-12-10T05:00:00Z"
    assert response.json()["end_time"] == "2026-12-10T06:00:00Z"
    listed = client.get(f"/rooms/{room_id}/slots").json()[0]
    assert listed["start_time"] == "2026-12-10T05:00:00Z"
    assert listed["end_time"] == "2026-12-10T06:00:00Z"


def test_same_start_time_in_different_rooms_is_allowed(client, room_id):
    other = client.post("/rooms", json={"name": "B-202", "type": "classroom"}).json()["id"]
    body = {"start_time": "2026-12-10T09:00:00Z"}

    assert client.post(f"/rooms/{room_id}/slots", json=body).status_code == 201
    assert client.post(f"/rooms/{other}/slots", json=body).status_code == 201


def test_get_slot_public_interface(client, db, room_id):
    """Reservations modulunun istifadə edəcəyi funksiya."""
    created = client.post(f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00Z"})

    slot = get_slot(db, created.json()["id"])

    assert slot is not None
    assert slot.room_id == room_id
    assert slot.start_time == datetime(2026, 12, 10, 9, tzinfo=UTC)
    assert get_slot(db, 999) is None

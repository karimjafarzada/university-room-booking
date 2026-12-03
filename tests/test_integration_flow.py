from concurrent.futures import ThreadPoolExecutor

from app.reservations.models import Reservation
from sqlalchemy import select


def _create_room_and_slot(client, room_name: str, start_time: str) -> tuple[int, int]:
    """Test üçün otaq və vaxt slotu yaradır, (room_id, slot_id) qaytarır."""
    room_resp = client.post("/rooms", json={"name": room_name, "capacity": 20})
    assert room_resp.status_code in (200, 201)
    room_id = room_resp.json()["id"]

    slot_resp = client.post(
        f"/rooms/{room_id}/slots",
        json={"start_time": start_time},
    )
    assert slot_resp.status_code in (200, 201)
    slot_id = slot_resp.json()["id"]
    return room_id, slot_id


def _get_slot_availability(client, room_id: int, slot_id: int) -> bool:
    """Slotun is_available dəyərini qaytarır."""
    slots = client.get(f"/rooms/{room_id}/slots").json()
    slot = next(item for item in slots if item["id"] == slot_id)
    return slot["is_available"]


def test_full_end_to_end_reservation_flow(client):
    """Otaq yaratmaqdan ləğv edib yenidən rezerv etməyə qədər tam axın."""
    room_id, slot_id = _create_room_and_slot(
        client,
        room_name="Room A-101",
        start_time="2026-12-10T10:00:00Z",
    )
    assert _get_slot_availability(client, room_id, slot_id) is True

    create_resp = client.post(
        "/reservations",
        json={"slot_id": slot_id, "user_email": "student@university.edu"},
    )
    assert create_resp.status_code == 201
    reservation = create_resp.json()
    reservation_id = reservation["id"]
    assert reservation["status"] == "ACTIVE"
    assert _get_slot_availability(client, room_id, slot_id) is False

    get_resp = client.get(f"/reservations/{reservation_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == reservation_id

    cancel_resp = client.post(f"/reservations/{reservation_id}/cancel")
    assert cancel_resp.status_code in (200, 204)
    assert _get_slot_availability(client, room_id, slot_id) is True

    rebook_resp = client.post(
        "/reservations",
        json={"slot_id": slot_id, "user_email": "colleague@university.edu"},
    )
    assert rebook_resp.status_code == 201
    assert rebook_resp.json()["id"] != reservation_id
    assert _get_slot_availability(client, room_id, slot_id) is False


def test_parallel_reservation_requests_only_one_succeeds(client, db_session):
    """Eyni vaxt slotuna paralel sorğularda yalnız birinin 201, digərinin 409 qaytarması."""
    _, slot_id = _create_room_and_slot(
        client,
        room_name="Room B-202",
        start_time="2026-12-11T14:00:00Z",
    )

    def _attempt_booking(index: int):
        return client.post(
            "/reservations",
            json={"slot_id": slot_id, "user_email": f"user{index}@university.edu"},
        )

    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = list(executor.map(_attempt_booking, range(5)))

    status_codes = [resp.status_code for resp in responses]
    assert status_codes.count(201) == 1
    assert status_codes.count(409) == 4

    active_reservations = db_session.scalars(
        select(Reservation).where(
            Reservation.slot_id == slot_id,
            Reservation.status == "ACTIVE",
        )
    ).all()
    assert len(active_reservations) == 1


def test_reservation_for_nonexistent_slot_returns_404(client):
    """Mövcud olmayan slot üçün rezervasiya sorğusunun 404 qaytarması."""
    resp = client.post(
        "/reservations",
        json={"slot_id": 999999, "user_email": "student@university.edu"},
    )
    assert resp.status_code == 404

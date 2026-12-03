from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import select

from app.reservations.models import Reservation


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
        room_name="Lab-E2E-1",
        start_time="2026-12-20T09:00:00Z",
    )

    assert _get_slot_availability(client, room_id, slot_id) is True

    create_resp = client.post("/reservations", json={"slot_id": slot_id})
    assert create_resp.status_code == 201
    created = create_resp.json()
    reservation_id = created["id"]
    assert created["slot_id"] == slot_id
    assert created["status"] == "active"

    assert _get_slot_availability(client, room_id, slot_id) is False

    get_resp = client.get(f"/reservations/{reservation_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "active"

    conflict_resp = client.post("/reservations", json={"slot_id": slot_id})
    assert conflict_resp.status_code == 409

    delete_resp = client.delete(f"/reservations/{reservation_id}")
    assert delete_resp.status_code == 204

    get_after_cancel = client.get(f"/reservations/{reservation_id}")
    assert get_after_cancel.status_code == 200
    assert get_after_cancel.json()["status"] == "cancelled"

    assert _get_slot_availability(client, room_id, slot_id) is True

    rebook_resp = client.post("/reservations", json={"slot_id": slot_id})
    assert rebook_resp.status_code == 201
    rebooked = rebook_resp.json()
    assert rebooked["slot_id"] == slot_id
    assert rebooked["status"] == "active"
    assert rebooked["id"] != reservation_id


def test_parallel_reservations_one_201_one_409(client, db):
    """Eyni slota paralel iki sorğuda biri 201, biri 409 alır; bazada 1 aktiv rezerv qalır."""
    _, slot_id = _create_room_and_slot(
        client,
        room_name="Lab-Parallel-1",
        start_time="2026-12-20T11:00:00Z",
    )

    def send_reservation():
        return client.post("/reservations", json={"slot_id": slot_id})

    with ThreadPoolExecutor(max_workers=2) as executor:
        future_1 = executor.submit(send_reservation)
        future_2 = executor.submit(send_reservation)
        resp_1 = future_1.result()
        resp_2 = future_2.result()

    statuses = sorted([resp_1.status_code, resp_2.status_code])
    assert statuses == [201, 409]

    db.expire_all()
    active_reservations = db.scalars(
        select(Reservation).where(
            Reservation.slot_id == slot_id,
            Reservation.status == "active",
        )
    ).all()
    assert len(active_reservations) == 1


def test_nonexistent_slot_returns_404(client):
    """Mövcud olmayan slot_id ilə rezerv cəhdi 404 qaytarır."""
    resp = client.post("/reservations", json={"slot_id": 999999})
    assert resp.status_code == 404

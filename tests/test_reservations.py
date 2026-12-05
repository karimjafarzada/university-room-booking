import pytest
from sqlalchemy.exc import IntegrityError

from app.reservations.models import UNIQUE_ACTIVE_SLOT, Reservation


@pytest.fixture
def slot_id(client, room_id) -> int:
    response = client.post(f"/rooms/{room_id}/slots", json={"start_time": "2026-12-10T09:00:00Z"})
    return response.json()["id"]


def reserve(client, slot_id):
    return client.post("/reservations", json={"slot_id": slot_id})


def is_available(client, room_id) -> bool:
    return client.get(f"/rooms/{room_id}/slots").json()[0]["is_available"]


def test_reserve_free_slot(client, room_id, slot_id):
    response = reserve(client, slot_id)

    assert response.status_code == 201
    assert response.json() == {"id": 1, "slot_id": slot_id, "status": "active"}
    assert client.get("/reservations/1").json() == response.json()
    assert is_available(client, room_id) is False


def test_taken_slot_returns_409(client, slot_id):
    assert reserve(client, slot_id).status_code == 201

    assert reserve(client, slot_id).status_code == 409


def test_unknown_slot_returns_404(client):
    assert reserve(client, 999).status_code == 404


@pytest.mark.parametrize("body", [{}, {"slot_id": "abc"}, {"slot_id": 0}, {"slot_id": 2**31}])
def test_invalid_body_returns_422(client, body):
    assert client.post("/reservations", json=body).status_code == 422


def test_unknown_reservation_returns_404(client):
    assert client.get("/reservations/999").status_code == 404
    assert client.delete("/reservations/999").status_code == 404


def test_cancel_keeps_history_and_frees_slot(client, room_id, slot_id):
    first = reserve(client, slot_id).json()["id"]

    assert client.delete(f"/reservations/{first}").status_code == 204
    assert client.get(f"/reservations/{first}").json()["status"] == "cancelled"
    assert is_available(client, room_id) is True

    second = reserve(client, slot_id)
    assert second.status_code == 201
    assert second.json()["id"] != first


def test_second_cancel_does_not_affect_new_reservation(client, slot_id):
    first = reserve(client, slot_id).json()["id"]
    client.delete(f"/reservations/{first}")
    second = reserve(client, slot_id).json()["id"]

    assert client.delete(f"/reservations/{first}").status_code == 204
    assert client.get(f"/reservations/{second}").json()["status"] == "active"


def test_database_index_allows_only_one_active_reservation(db, slot_id):
    """API-dən yan keçib birbaşa PostgreSQL indeksini yoxlayır."""
    db.add(Reservation(slot_id=slot_id, status="cancelled"))
    db.add(Reservation(slot_id=slot_id, status="cancelled"))
    db.add(Reservation(slot_id=slot_id, status="active"))
    db.commit()

    db.add(Reservation(slot_id=slot_id, status="active"))
    with pytest.raises(IntegrityError) as error:
        db.commit()

    assert error.value.orig.diag.constraint_name == UNIQUE_ACTIVE_SLOT

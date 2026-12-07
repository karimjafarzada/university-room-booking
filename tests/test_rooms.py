import pytest


def test_create_room(client):
    response = client.post("/rooms", json={"name": "Lab-2", "type": "lab"})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Lab-2", "type": "lab"}


def test_list_rooms_returns_created_rooms(client):
    client.post("/rooms", json={"name": "A-101", "type": "classroom"})
    client.post("/rooms", json={"name": "Lab-2", "type": "lab"})

    response = client.get("/rooms")

    assert response.status_code == 200
    assert [room["name"] for room in response.json()] == ["A-101", "Lab-2"]


def test_list_rooms_is_empty_initially(client):
    assert client.get("/rooms").json() == []


@pytest.mark.parametrize(
    "body",
    [
        {"name": "A-101", "type": "office"},  # icazə verilməyən tip
        {"name": "   ", "type": "lab"},  # boş ad
        {"name": "x" * 101, "type": "lab"},  # çox uzun ad
        {"type": "lab"},  # ad yoxdur
        {},
    ],
)
def test_create_room_with_invalid_body_returns_422(client, body):
    assert client.post("/rooms", json=body).status_code == 422

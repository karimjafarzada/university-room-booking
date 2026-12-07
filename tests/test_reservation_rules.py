"""Rezervasiya qaydalarının unit testləri (bazasız)."""

from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import IntegrityError

from app.reservations import service
from app.reservations.models import UNIQUE_ACTIVE_SLOT


def integrity_error(constraint_name: str) -> IntegrityError:
    original = Exception()
    original.diag = MagicMock(constraint_name=constraint_name)
    return IntegrityError("INSERT", {}, original)


@pytest.fixture
def slot_exists(monkeypatch):
    monkeypatch.setattr(service, "get_slot", lambda db, slot_id: object())


def test_unknown_slot_is_rejected(monkeypatch):
    monkeypatch.setattr(service, "get_slot", lambda db, slot_id: None)
    db = MagicMock()

    with pytest.raises(service.SlotNotFoundError):
        service.create_reservation(db, 999)

    db.add.assert_not_called()


def test_taken_slot_rolls_back(slot_exists):
    db = MagicMock()
    db.commit.side_effect = integrity_error(UNIQUE_ACTIVE_SLOT)

    with pytest.raises(service.SlotAlreadyReservedError):
        service.create_reservation(db, 1)

    db.rollback.assert_called_once()


def test_other_integrity_error_is_not_hidden(slot_exists):
    db = MagicMock()
    db.commit.side_effect = integrity_error("some_other_constraint")

    with pytest.raises(IntegrityError):
        service.create_reservation(db, 1)

    db.rollback.assert_called_once()

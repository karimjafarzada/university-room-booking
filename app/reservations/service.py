"""Reservations modulunun açıq interfeysi. Bu modulun sahibi Üzv 2-dir (Fatimə)."""

from sqlalchemy.orm import Session


def get_active_slot_ids(db: Session, slot_ids: list[int]) -> set[int]:
    """Verilən slotlardan aktiv rezervi olanların id-lərini qaytarır.

    Hələlik müvəqqəti tətbiqdir: reservations cədvəli olmadığı üçün bütün slotlar boşdur.
    Fatimə reservations cədvəlini əlavə edəndə bu funksiyanın içini dəyişəcək, imzası
    eyni qalacaq (Issue #1-də razılaşdırılıb).
    """
    return set()

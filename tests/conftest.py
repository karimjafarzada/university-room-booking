import os

# Tətbiq import olunmazdan əvvəl test bazasını seçirik ki, app.db engine-i ona qoşulsun.
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://booking:booking@localhost:5432/booking_test"
)
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.db import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def migrated_db():
    """Sxemi Alembic miqrasiyaları ilə sıfırdan qurur, yəni miqrasiyalar da yoxlanılır."""
    config = Config("alembic.ini")
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    yield
    engine.dispose()


@pytest.fixture
def db(migrated_db):
    # Hər test təmiz cədvəllərlə başlayır.
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE reservations, slots, rooms RESTART IDENTITY CASCADE"))
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def client(db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def room_id(client) -> int:
    response = client.post("/rooms", json={"name": "A-101", "type": "classroom"})
    return response.json()["id"]

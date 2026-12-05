import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DEFAULT_DATABASE_URL = "postgresql+psycopg://booking:booking@localhost:5432/booking"


def get_database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


engine = create_engine(get_database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Bütün modulların ORM modelləri bu bazadan törəyir, Alembic metadata-nı buradan oxuyur."""


def get_db() -> Iterator[Session]:
    """FastAPI asılılığı: hər HTTP sorğusu üçün ayrıca sessiya açır və sonda bağlayır."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Endpoint-lərdə "db: DbSession" yazmaq kifayətdir, FastAPI sessiyanı özü verir.
DbSession = Annotated[Session, Depends(get_db)]

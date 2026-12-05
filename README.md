# University Room Booking System

Universitet daxilində otaqların və vaxt slotlarının rezervasiyasını idarə edən backend sistemi.

## Əsas xüsusiyyətlər və arxitektura
- **Backend:** FastAPI, SQLAlchemy, PostgreSQL
- **Paralel rezervasiyaların qorunması:** Eyni vaxt slotuna paralel sorğular zamanı yalnız bir aktiv rezervasiyanın yaranmasını təmin edən `status`-əsaslı unikal indeks (`201 Created` uğurlu sorğu üçün, `409 Conflict` eyni slot üzrə toqquşma üçün)
- **Keyfiyyət və yoxlanış:** `pytest` inteqrasiya/paralel testləri və `Ruff` lint/format yoxlanışları

## Layihənin lokal işə salınması
```bash
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload

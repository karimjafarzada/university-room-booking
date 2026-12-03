# University Room Booking System

Universitet daxilində otaqların və vaxt slotlarının rezervasiyasını idarə edən backend sistemi.

## Əsas xüsusiyyətlər və arxitektura
- **Backend:** FastAPI, SQLAlchemy, PostgreSQL
- **Paralel rezervasiyaların qorunması:** Eyni vaxt slotuna paralel sorğular zamanı yalnız bir aktiv rezervasiyanın yaranmasını təmin edən `status`-əsaslı unikal indeks (`201 Created` uğurlu sorğu üçün, `409 Conflict` eyni slot üzrə toqquşma üçün)
- **Keyfiyyət və yoxlanış:** `pytest` inteqrasiya/paralel testləri və `Ruff` lint/format yoxlanışları

## Layihənin bir əmrlə işə salınması
```bash
docker compose up --build
```

## Testlərin işə salınması
```bash
pytest
```

## Sənədləşdirmə (`docs/`)
- `docs/user_stories.md` — İstifadəçi ssenariləri və tələblər
- Memarlıq qərarları (ADR) və C4 diaqramları (`docs/` qovluğunda)

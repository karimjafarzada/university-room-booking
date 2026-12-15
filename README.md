# University Room Booking System

Universitet daxilində otaqların və vaxt slotlarının rezervasiyasını idarə edən backend sistemi.

## Əsas xüsusiyyətlər və arxitektura
- **Backend:** FastAPI, SQLAlchemy, PostgreSQL
- **Paralel rezervasiyaların qorunması:** Eyni vaxt slotuna paralel sorğular zamanı yalnız bir aktiv rezervasiyanın yaranmasını təmin edən `status`-əsaslı unikal indeks (`201 Created` uğurlu sorğu üçün, `409 Conflict` eyni slot üzrə toqquşma üçün)
- **Keyfiyyət və yoxlanış:** `pytest` inteqrasiya/paralel testləri və `Ruff` lint/format yoxlanışları

## İşə salma

Docker və Docker Compose quraşdırıldıqdan sonra repo qovluğunda işlədin:

```bash
docker compose up --build
```

Tətbiq başlamazdan əvvəl PostgreSQL hazır vəziyyətə gəlir və Alembic miqrasiyaları tətbiq olunur. API-ni [Swagger UI](http://localhost:8000/docs) üzərindən yoxlaya bilərsiniz.

Mühiti dayandırmaq üçün `docker compose down` işlədin. PostgreSQL məlumatları Docker volume-da saxlanılır.

## Veb interfeys

Tətbiq qalxandan sonra brauzerdə açın: <http://localhost:8000/ui/>

Səhifəni FastAPI özü `ui/` qovluğundan paylayır, ona görə səhifə ilə API eyni ünvandadır və CORS lazım deyil. İnterfeys bütün endpoint-ləri istifadə edir: otaqlar (US-1, US-2), slotlar (US-3, US-4), rezerv, baxış və ləğv (US-5, US-7, US-8).

- **API jurnalı** hər sorğunu, göndərilən JSON-u və cavab kodunu bir-bir göstərir.
- **Xəta ssenariləri** tabı `docs/user_stories.md`-dəki qəbul meyarlarını real API-yə qarşı işlədir. US-6 ssenarisi eyni slota iki sorğunu eyni anda göndərir: biri `201`, digəri `409` almalıdır.

Qeyd: bəzi ssenarilər seçilmiş otaqda slot və rezerv yaradır. Təmiz bazaya qayıtmaq üçün `docker compose down -v` işlədin.

## Testlərin işə salınması

Python 3.12 və ayrıca PostgreSQL 17 test bazası lazımdır. Repo qovluğunda test bazasını başladın:

```bash
docker run --rm -d --name booking-test-db -e POSTGRES_DB=booking_test -e POSTGRES_USER=booking -e POSTGRES_PASSWORD=booking -p 127.0.0.1:5433:5432 postgres:17
docker exec booking-test-db pg_isready -U booking -d booking_test
```

`pg_isready` **accepting connections** göstərdikdən sonra testləri işə salın. Testlər miqrasiya tətbiq edir və cədvəlləri təmizləyir. `TEST_DATABASE_URL` yalnız test bazasını göstərməlidir.

**Bash**

```bash
python -m pip install -e '.[dev]'
export TEST_DATABASE_URL='postgresql+psycopg://booking:booking@127.0.0.1:5433/booking_test'
python -m pytest
```

**PowerShell**

```powershell
py -3.12 -m pip install -e '.[dev]'
$env:TEST_DATABASE_URL = 'postgresql+psycopg://booking:booking@127.0.0.1:5433/booking_test'
py -3.12 -m pytest
```

Testdən sonra `docker stop booking-test-db` ilə test bazasını dayandırın.

## Demo

1. Swagger UI-də `POST /rooms` ilə `{"name":"Demo otağı","type":"classroom"}` göndərin və otaq ID-sini götürün.
2. `POST /rooms/{room_id}/slots` ilə məsələn `{"start_time":"2030-01-15T09:00:00+04:00"}` göndərin və slot ID-sini götürün.
3. `POST /reservations` üçün `{"slot_id": SLOT_ID}` göndərin. İlk sorğu `201`, eyni slota təkrar sorğu `409` qaytarır.
4. `DELETE /reservations/{reservation_id}` ilə rezervi ləğv edin. Sonra həmin slotu yenidən rezerv edin. Yeni sorğu `201` qaytarmalıdır.

Paralel sorğuların nəticəsini inteqrasiya testi ayrıca yoxlayır.

## Sənədlər

- [İstifadəçi hekayələri və qəbul meyarları](docs/user_stories.md)
- [Arxitektura qərarları](docs/adr/)
- [C4 kontekst və konteyner diaqramları](docs/c4/)

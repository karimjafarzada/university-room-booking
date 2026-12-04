# C4 kontekst diaqramı

C4 modelinin ən yuxarı səviyyəsi. Diaqram sistemi bir qutu kimi göstərir və bu suallara cavab verir:

- sistemdən kim istifadə edir?
- sistem hansı xarici sistemlərlə əlaqə saxlayır?

Daxili quruluşu (FastAPI tətbiqi, PostgreSQL) Üzv 3-ün hazırladığı [C4 konteyner diaqramı](konteyner.md) göstərir.

```mermaid
C4Context
    title Universitet otaq və laboratoriya rezervasiya sistemi — kontekst

    Person(staff, "Tədris hissəsi əməkdaşı", "Otaq və laboratoriyaları, onların vaxt slotlarını idarə edir")
    Person(member, "Müəllim və ya tələbə", "Boş slotu tapır, rezerv edir, lazım olsa ləğv edir")

    System(booking, "Rezervasiya sistemi", "Otaqları və bir saatlıq slotları saxlayır, hər slot üçün yalnız bir aktiv rezervə icazə verir")

    Rel(staff, booking, "Otaq və slot yaradır, siyahıya baxır", "HTTP/JSON")
    Rel(member, booking, "Slotlara baxır, rezerv edir, ləğv edir", "HTTP/JSON")

    %% Hər sırada 2 element: iki istifadəçi yuxarıda, sistem onların altında.
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
    %% Ox etiketlərini bir-birindən və sistem qutusundan aralayırıq.
    UpdateRelStyle(staff, booking, $offsetX="-150", $offsetY="-30")
    UpdateRelStyle(member, booking, $offsetX="20", $offsetY="-30")
```

## Elementlər

| Element | Növ | Təsvir |
|---|---|---|
| **Tədris hissəsi əməkdaşı** | Şəxs | Otaq və laboratoriya əlavə edir (`POST /rooms`), onlara bir saatlıq slotlar yaradır (`POST /rooms/{room_id}/slots`). |
| **Müəllim və ya tələbə** | Şəxs | Otağın slotlarını və onların boş və ya dolu olduğunu görür (`GET /rooms/{room_id}/slots`), slotu rezerv edir və ləğv edir. |
| **Rezervasiya sistemi** | Proqram sistemi | Bizim qurduğumuz sistem. HTTP API təqdim edir. Eyni slota paralel iki rezerv sorğusundan biri `201`, digəri `409` alır. |

## Əhatə dairəsinə daxil olmayanlar

- **Xarici sistem yoxdur.** E-poçt bildirişi, universitetin istifadəçi bazası (SSO) və təqvim inteqrasiyası bu versiyaya daxil deyil.
- **Veb interfeys yoxdur.** İstifadəçilər API ilə `/docs` (Swagger UI), `curl` və ya başqa HTTP müştərisi vasitəsilə işləyir.
- **Autentifikasiya yoxdur.** Hər iki rol eyni API-dən istifadə edir. Rollar diaqramda sistemi kimin və nə üçün istifadə etdiyini göstərmək üçün ayrılıb.

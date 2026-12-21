# ADR 0001: Modul monolit arxitekturası

- **Status:** Qəbul edilib
- **Tarix:** 2026-12-03
- **Müəllif:** Şahin Bədəlov (Üzv 1)
- **Əlaqəli:** Issue #1, [C4 kontekst diaqramı](../c4/kontekst.md)

## Kontekst

Universitet otaqları və laboratoriyaları üçün rezervasiya sistemi qururuq. Funksiyalar azdır: otaqlar, bir saatlıq vaxt slotları, rezerv və ləğv. Əsas texniki tələb budur: iki istifadəçi eyni slotu eyni anda rezerv etsə, biri `201 Created`, digəri `409 Conflict` almalıdır və bazada yalnız bir aktiv rezerv qalmalıdır.

Məhdudiyyətlər:

- Komanda 4 nəfərdir, müddət 7 həftədir.
- Hər üzv ayrı hissə üzərində paralel işləməlidir, bir-birinin koduna az toxunmalıdır.
- Tapşırıq ən azı üç modul və hər modul üçün açıq interfeys tələb edir.
- Sistem bir əmrlə (`docker compose up`) qalxmalıdır.

## Qərar

Tətbiqi **bir FastAPI prosesi və bir PostgreSQL bazası olan modul monolit** kimi qururuq. Kod üç modula bölünür: **Rooms**, **Slots** və **Reservations**.

### Modulların sərhədləri

| Modul | Məsuliyyəti | Sahib olduğu cədvəl | Açıq interfeysi (`service.py`) | Sahibi |
|---|---|---|---|---|
| **Rooms** | Otaq və laboratoriyaların yaradılması və siyahısı | `rooms` | `create_room`, `list_rooms`, `room_exists(db, room_id) -> bool` | Üzv 1 |
| **Slots** | Otağa bir saatlıq slot əlavə etmək, slotları göstərmək, təkrar slotun qarşısını almaq | `slots` | `create_slot`, `list_slots`, `get_slot(db, slot_id) -> SlotRead \| None` | Üzv 1 |
| **Reservations** | Rezerv yaratmaq, ləğv etmək, bir slotda yalnız bir aktiv rezervə icazə vermək | `reservations` | `get_active_slot_ids(db, slot_ids) -> set[int]` və rezerv funksiyaları | Üzv 2 |

### Qaydalar

1. **Hər modul yalnız öz cədvəlinə SQL sorğusu göndərir.** Başqa modulun məlumatı lazım olanda onun `service.py` faylındakı funksiyanı çağırır. Məsələn, Slots otağın mövcudluğunu `rooms` cədvəlini oxuyaraq yox, `room_exists()` funksiyası ilə yoxlayır.
2. **Hər modulun eyni daxili quruluşu var:**
   - `models.py`: ORM cədvəli
   - `schemas.py`: giriş və çıxış formatı
   - `service.py`: açıq interfeys və biznes qaydaları
   - `router.py`: HTTP endpoint-ləri
3. **Hər modul öz router-ini təqdim edir**, `app/main.py` isə onları birləşdirir. Yeni endpoint əlavə etmək üçün yalnız həmin modulun faylı dəyişir.
4. **Biznes qaydalarını mümkün olduqda baza qoruyur.**
   - Slots modulu təkrar slotun qarşısını `UNIQUE (room_id, start_time)` məhdudiyyəti ilə alır.
   - Reservations modulu aktiv rezervlər üçün şərtli unikal indeksdən istifadə edir.

### Asılılıqların istiqaməti

```mermaid
flowchart LR
    Reservations -- "get_slot()" --> Slots
    Slots -- "room_exists()" --> Rooms
    SlotsRouter["Slots router"] -. "get_active_slot_ids()" .-> Reservations
```

- **Əsas istiqamət** `Reservations → Slots → Rooms` istiqamətidir. Rezervi slot olmadan, slotu da otaq olmadan yaratmaq olmaz.
- **Tək istisna:** slot siyahısındakı `is_available` sahəsi üçün Slots-un **router** qatı Reservations-dan soruşur.
  - Bu çağırış yalnız oxumaq üçündür.
  - O, Slots-un `service.py` faylında yox, `router.py` faylındadır. Belə olduqda Python modulları arasında dövri import yaranmır.

## Səbəblər

- **Paralel rezervasiya qaydası tək bazada sadə və etibarlı həll olunur.**
  - Rezerv və onun unikal indeksi eyni PostgreSQL tranzaksiyasında yoxlanılır. İki sorğu eyni anda gəlsə belə, baza onlardan yalnız birinə icazə verir.
  - Mikroservislərdə slot və rezerv ayrı bazalarda olardı. Onda paylanmış kilid və ya saga kimi mürəkkəb mexanizm lazım olardı.
- **Komanda kiçikdir və müddət qısadır.**
  - Bir repozitoriya, bir Docker image, bir CI pipeline var.
  - Şəbəkə çağırışları, servis kəşfi və ayrı-ayrı deploy yoxdur.
- **Paralel iş mümkündür.**
  - Modullar ayrı qovluqlardadır və aralarındakı müqavilə Issue #1-də yazılıb.
  - Hər üzv öz modulunda işləyir və başqalarına mane olmur.
- **Gələcəkdə ayırmaq mümkündür.** Modullar bir-biri ilə yalnız açıq funksiyalar vasitəsilə danışdığı üçün lazım olsa modulu ayrıca servisə çıxarmaq olar. Bu halda funksiya çağırışı HTTP çağırışı ilə əvəz olunur.

## Nəzərdən keçirilən alternativlər

| Alternativ | Niyə seçilmədi |
|---|---|
| **Mikroservislər** (hər modul ayrı servis və baza) | Paralel rezerv qaydası paylanmış tranzaksiya tələb edərdi. 4 nəfər və 7 həftə üçün çox iş deməkdir: bir neçə Dockerfile, servislər arası şəbəkə və ayrıca monitorinq. Tapşırıq da mikroservisi tövsiyə etmir. |
| **Modulsuz, qatlı monolit** (bütün router-lər bir qovluqda, bütün modellər başqa qovluqda) | Hər funksiya bütün qatlara toxunardı və üzvlər eyni faylları dəyişərdi. Modul sərhədləri görünməzdi. Tapşırığın "üç modul, açıq interfeys" tələbinə cavab vermir. |

## Nəticələr

**Müsbət:**

- Sistem tək proses və tək bazadır, işə salmaq, test etmək və debug etmək asandır.
- Ən vacib qaydaları (təkrar slot, təkrar aktiv rezerv) PostgreSQL özü qoruyur. Paralel sorğular tətbiq kodundakı yoxlamadan yan keçə bilmir.
- Hər modulun sahibi və sərhədi bəllidir.

**Mənfi və risklər:**

- **Modul sərhədini Python məcburi etmir.**
  - Kimsə səhvən başqa modulun cədvəlini birbaşa oxuya bilər.
  - Bunu PR review-larında yoxlayırıq.
- **Hamısı eyni prosesdədir.**
  - Bir modulda ağır sorğu bütün tətbiqi yavaşlada bilər.
  - Bizim yükümüz üçün bu problem deyil.
- **`is_available` sahəsi üçün Slots Reservations-dan asılıdır.**
  - Bu çağırış yalnız oxumaq üçündür. Reservations modulu hazır olandan sonra `get_active_slot_ids()` bir sorğu ilə bütün slotların aktiv rezervlərini qaytarır (2026-12-16 yeniləməsi).

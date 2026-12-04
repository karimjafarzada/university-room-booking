# User Stories və Qəbul Meyarları

Layihə: **Universitet otaq və laboratoriya rezervasiya sistemi**

---

## US-1: Otaq və laboratoriya əlavə etmək
**User Story:**
Administrator kimi mən sistemə yeni otaq və ya laboratoriya əlavə etmək istəyirəm ki, tələbə və müəllimlər onları rezerv edə bilsinlər.

**Qəbul meyarları:**
- Müvafiq məlumatlarla otaq/laboratoriya yaradıldıqda API `201 Created` və yaradılmış otağın `id` məlumatını qaytarır.
- Yanlış və ya natamam məlumat göndərildikdə `422 Unprocessable Entity` qaytarılır.

---

## US-2: Otaq və laboratoriyaları siyahılamaq
**User Story:**
İstifadəçi kimi mən sistemdə mövcud olan bütün otaq və laboratoriyaların siyahısını görmək istəyirəm ki, uyğun məkanı seçə bilim.

**Qəbul meyarları:**
- Otaqların siyahısı sorğulandığında API `200 OK` cavabı ilə otaqları qaytarır.
- Sistemdə otaq yoxdursa, boş siyahı (`[]`) qaytarılır.

---

## US-3: Otağa 1 saatlıq vaxt slotu əlavə etmək
**User Story:**
Administrator kimi mən seçilmiş otağa 1 saatlıq vaxt slotu əlavə etmək istəyirəm ki, həmin saat aralığı rezervasiya üçün açıq olsun.

**Qəbul meyarları:**
- Mövcud otağa düzgün başlanğıc vaxtı ilə slot əlavə edildikdə `201 Created` və slotun `id` dəyəri qaytarılır.
- Eyni otaq üçün eyni başlanğıc vaxtı ilə ikinci slot yaradılmağa çalışıldıqda `409 Conflict` qaytarılır.
- Mövcud olmayan otağa slot əlavə edilməyə çalışıldıqda `404 Not Found` qaytarılır.
- Yanlış vaxt formatı göndərildikdə `422 Unprocessable Entity` qaytarılır.

---

## US-4: Otağın slotlarını və boş/dolu vəziyyətini görmək
**User Story:**
İstifadəçi kimi mən konkret otağın vaxt slotlarını və hər bir slotun boş (`is_available: true`) və ya dolu (`is_available: false`) olduğunu görmək istəyirəm.

**Qəbul meyarları:**
- `GET /rooms/{room_id}/slots` sorğusu `200 OK` qaytarır və slotların siyahısını göstərir.
- Aktiv rezervi olmayan slot üçün `is_available` dəyəri `true` olur.
- Aktiv rezervi olan slot üçün `is_available` dəyəri `false` olur.

---

## US-5: Boş slota rezervasiya yaratmaq
**User Story:**
İstifadəçi kimi mən boş olan bir vaxt slotunu rezerv etmək istəyirəm ki, otaqdan həmin saatda istifadə edə bilim.

**Qəbul meyarları:**
- Boş `slot_id` ilə `POST /reservations` sorğusu göndərildikdə `201 Created` qaytarılır.
- Cavabda `id`, `slot_id` və `status: "active"` sahələri yer alır.
- Mövcud olmayan `slot_id` göndərildikdə `404 Not Found` qaytarılır.
- Artıq aktiv rezervi olan `slot_id` göndərildikdə `409 Conflict` qaytarılır.

---

## US-6: Paralel rezervasiya zamanı toqquşmanın qarşısını almaq (Əsas ssenari)
**User Story:**
Sistem sahibi kimi mən eyni otağın eyni vaxt slotuna paralel iki rezervasiya sorğusu gəldikdə yalnız birinin uğurlu olmasını, digərinin rədd edilməsini istəyirəm ki, iki nəfər eyni otağı rezerv etməsin.

**Qəbul meyarları (Given-When-Then):**
- **Given:** Sistemdə bir otaq və həmin otağa aid aktiv rezervi olmayan boş bir vaxt slotu (`slot_id`) mövcuddur.
- **When:** İki istifadəçi eyni anda həmin `slot_id` üçün `POST /reservations` sorğusu göndərir.
- **Then:** Sorğulardan biri `201 Created` (`status: "active"`), digəri isə `409 Conflict` cavabı alır və verilənlər bazasında bu slot üzrə yalnız **1** aktiv rezerv qalır.

---

## US-7: Rezervasiyanın vəziyyətinə baxmaq
**User Story:**
İstifadəçi kimi mən yaratdığım rezervasiyanın cari vəziyyətini (`active` və ya `cancelled`) yoxlamaq istəyirəm.

**Qəbul meyarları:**
- Mövcud `reservation_id` ilə `GET /reservations/{reservation_id}` sorğusu göndərildikdə `200 OK` və rezervin məlumatları (`id`, `slot_id`, `status`) qaytarılır.
- Mövcud olmayan `reservation_id` üçün `404 Not Found` qaytarılır.

---

## US-8: Rezervasiyanı ləğv etmək və slotu yenidən rezerv etmək
**User Story:**
İstifadəçi kimi mən planım dəyişdikdə rezervasiyamı ləğv etmək, sistem sahibi kimi isə ləğv edilən rezervin tarixçədə qalmasını və həmin slotun başqa istifadəçi tərəfindən yenidən rezerv edilə bilməsini istəyirəm.

**Qəbul meyarları:**
- Aktiv rezerv üçün `DELETE /reservations/{reservation_id}` sorğusu göndərildikdə `204 No Content` qaytarılır.
- Ləğv edilmiş rezerv bazadan silinmir, `GET /reservations/{reservation_id}` sorğusunda `status: "cancelled"` olaraq görünür.
- Ləğvdən sonra slot yenidən boş (`is_available: true`) olur və yeni `POST /reservations` sorğusu `201 Created` ilə uğurla icra olunur.
- Mövcud olmayan `reservation_id` ləğv edilməyə çalışıldıqda `404 Not Found` qaytarılır.

---

## Əlavə Given-When-Then Ssenariləri

### Ssenari 1: Dolu slot
- **Given:** Slotun aktiv rezervasiyası var.
- **When:** Həmin slot üçün yeni `POST /reservations` sorğusu göndərilir.
- **Then:** `409 Conflict` qaytarılır və aktiv rezervasiyaların sayı 1 qalır.

### Ssenari 2: Ləğvdən sonra təkrar rezerv
- **Given:** Slot rezerv edilib və rezerv `DELETE` ilə ləğv olunub.
- **When:** Həmin slot üçün yenidən `POST /reservations` sorğusu göndərilir.
- **Then:** `201 Created` qaytarılır, köhnə rezerv `cancelled` statusunda qalır.

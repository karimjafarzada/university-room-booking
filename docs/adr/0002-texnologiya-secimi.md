\# ADR 0002 — Texnologiya seçimi



\- \*\*Status\*\* — Təklif olunur

\- \*\*Tarix\*\* — 2026-12-07

\- \*\*Əlaqəli sənəd\*\* — \[ADR 0001 — Modul monolit arxitekturası](0001-modul-monolit-arxitektura.md)



\## Kontekst



Universitet otaqlarının və laboratoriyalarının rezervasiyası üçün HTTP API hazırlayırıq. Layihədə üç əsas texniki ehtiyac var.



\- Otaq, slot və rezervasiya əməliyyatlarını REST API üzərindən təqdim etmək.

\- Eyni slota paralel sorğular gəldikdə bazada yalnız bir aktiv rezervin yaranmasını təmin etmək.

\- Tətbiqi və verilənlər bazasını komanda üzvlərinin kompüterlərində eyni əmrlə işə salmaq.



\## Qərar



| Sahə | Seçim | Seçimin səbəbi |

|---|---|---|

| HTTP API | Python 3.12 və FastAPI | Giriş məlumatlarını yoxlamağa və endpoint-ləri Swagger UI-də birbaşa sınaqdan keçirməyə imkan verir. |

| Verilənlər bazası | PostgreSQL 17 | Şərtli unikal indekslə eyni slot üçün yalnız bir `active` rezerv saxlanmasını baza səviyyəsində təmin edir. |

| Baza bağlantısı və miqrasiyalar | SQLAlchemy, psycopg və Alembic | SQLAlchemy və psycopg tətbiqin PostgreSQL ilə işləməsini təmin edir. Alembic cədvəl və indeks dəyişikliklərini ardıcıl tətbiq edir. |

| Lokal işə salma | Dockerfile və Docker Compose | FastAPI və PostgreSQL-i bir əmrlə qaldırmağa, tətbiqi başlamazdan əvvəl bazanın hazır olmasını gözləməyə imkan verir. |

| Test və kod yoxlaması | pytest, Ruff və GitHub Actions | pytest tətbiqin davranışını yoxlayır. Ruff lint və format yoxlamalarını aparır. GitHub Actions bu yoxlamaları PR-larda avtomatlaşdırmaq üçün istifadə olunur. |



\## Nəzərdən keçirilən alternativlər



| Alternativ | Niyə seçilmədi? |

|---|---|

| Flask | Layihə üçün FastAPI-nin giriş məlumatlarını yoxlaması və Swagger UI-ni avtomatik təqdim etməsi daha əlverişli idi. |

| SQLite | SQLite lokal prototip üçün sadə seçimdir. Biz paralel rezervasiya ssenarisini tətbiqin istifadə etdiyi eyni baza mühərrikində, PostgreSQL-də, test etmək istədik. |

| Python və PostgreSQL-i hər kompüterdə ayrıca quraşdırmaq | Bu halda versiyaları, baza bağlantısını və miqrasiyaları hər kəs ayrıca sazlamalı olacaqdı. Docker Compose həmin quraşdırmanı ortaq konfiqurasiyaya yığır. |



\## Nəticələr



\### Faydalar



\- FastAPI və Swagger UI ilə komanda endpoint-ləri brauzerdən sınaqdan keçirə bilir.

\- PostgreSQL-dəki şərtli unikal indeks paralel sorğularda eyni slot üçün yalnız bir aktiv rezervin saxlanmasını təmin edir.

\- Docker Compose eyni tətbiq və baza quruluşunu komanda üzvlərinin kompüterlərində təkrarlamağa imkan verir.



\### Əlavə iş və məhdudiyyətlər



\- Lokal Compose quruluşunu işlətmək üçün Docker mühərriki hazır olmalıdır.

\- Baza sxemi dəyişəndə uyğun Alembic miqrasiyası da hazırlanmalı və yoxlanmalıdır.

\- Paralel rezervasiya testləri üçün ayrıca PostgreSQL test bazası lazımdır. Bu testlərdən əvvəl test məlumatları sıfırlanır.


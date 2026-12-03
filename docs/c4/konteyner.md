\# C4 konteyner diaqramı



İstifadəçi rezervasiya sisteminə HTTP API vasitəsilə müraciət edir. FastAPI tətbiqi otaq, slot və rezervasiya əməliyyatlarını icra edir və məlumatları PostgreSQL-də saxlayır.



```mermaid

C4Container

&#x20;   title Universitet rezervasiya sistemi



&#x20;   Person(user, "İstifadəçi", "Tədris hissəsinin əməkdaşı, müəllim və ya tələbə")



&#x20;   Container\_Boundary(booking, "Rezervasiya sistemi") {

&#x20;       Container(api, "Rezervasiya API-si", "Python, FastAPI", "Otaq, slot və rezervasiya əməliyyatlarını icra edir")

&#x20;       ContainerDb(db, "Verilənlər bazası", "PostgreSQL", "Otaqları, slotları və rezervasiyaları saxlayır")

&#x20;   }



&#x20;   Rel(user, api, "Sorğu göndərir", "HTTP/JSON")

&#x20;   Rel(api, db, "Məlumatı oxuyur və yazır", "SQL")

```


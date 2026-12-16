# C4 konteyner diaqramı



İstifadəçi rezervasiya sisteminə HTTP API vasitəsilə müraciət edir. FastAPI tətbiqi otaq, slot və rezervasiya əməliyyatlarını icra edir və məlumatları PostgreSQL-də saxlayır.



```mermaid

C4Container

    title Universitet rezervasiya sistemi



    Person(user, "İstifadəçi", "Tədris hissəsinin əməkdaşı, müəllim və ya tələbə")



    Container_Boundary(booking, "Rezervasiya sistemi") {

        Container(api, "Rezervasiya API-si", "Python, FastAPI", "Otaq, slot və rezervasiya əməliyyatlarını icra edir, /ui/ veb interfeysini paylayır")

        ContainerDb(db, "Verilənlər bazası", "PostgreSQL", "Otaqları, slotları və rezervasiyaları saxlayır")

    }



    Rel(user, api, "Sorğu göndərir", "HTTP/JSON")

    Rel(api, db, "Məlumatı oxuyur və yazır", "SQL")

    UpdateRelStyle(user, api, $offsetY="-40")
    UpdateRelStyle(api, db, $offsetX="-55", $offsetY="-95")

```


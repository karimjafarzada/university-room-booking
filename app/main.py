from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.request_logging import log_request
from app.reservations.router import router as reservations_router
from app.rooms.router import router as rooms_router
from app.slots.router import router as slots_router

# ui/ qovluğu repo kökündədir: app/main.py-dan bir səviyyə yuxarı.
UI_DIR = Path(__file__).resolve().parent.parent / "ui"

app = FastAPI(
    title="University Room Booking",
    description="Universitet otaq və laboratoriyaları üçün vaxt slotu və rezervasiya sistemi.",
    version="0.1.0",
)

app.middleware("http")(log_request)
app.include_router(rooms_router)
app.include_router(slots_router)
app.include_router(reservations_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Veb interfeys. Səhifə ilə API eyni ünvanda olduğu üçün CORS lazım deyil.
# Router-lərdən sonra qoşulur ki, API yollarını kölgələməsin.
app.mount("/ui", StaticFiles(directory=UI_DIR, html=True), name="ui")

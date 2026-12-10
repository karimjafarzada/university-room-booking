from fastapi import FastAPI

from app.request_logging import log_request
from app.reservations.router import router as reservations_router
from app.rooms.router import router as rooms_router
from app.slots.router import router as slots_router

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

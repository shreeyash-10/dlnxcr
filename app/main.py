"""FastAPI application entrypoint."""

from fastapi import FastAPI

from app.api.routes.calls import router as calls_router
from app.api.routes.campaigns import router as campaigns_router
from app.api.routes.health import router as health_router
from app.api.routes.reports import router as reports_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.db.init_db import init_db

configure_logging()

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def startup_event() -> None:
    settings.ensure_directories()
    init_db()


app.include_router(health_router)
app.include_router(campaigns_router)
app.include_router(calls_router)
app.include_router(reports_router)

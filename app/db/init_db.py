"""Database initialization."""

from app.db.base import Base
from app.db.session import engine
from app.models import call, call_metrics, call_signals, call_stage_analysis, campaign, report_artifact, transcript  # noqa: F401


def init_db() -> None:
    Base.metadata.create_all(bind=engine)

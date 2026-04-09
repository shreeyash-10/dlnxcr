"""Recompute metrics for completed calls."""

from __future__ import annotations

from sqlalchemy import select

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.models import Call
from app.services.audio_analysis.service import AudioAnalysisService


def main() -> None:
    init_db()
    with SessionLocal() as db:
        service = AudioAnalysisService(db)
        calls = db.scalars(select(Call).where(Call.audio_path.is_not(None))).all()
        for call in calls:
            service.analyze_call(call)
        db.commit()
        print({"updated_calls": len(calls)})


if __name__ == "__main__":
    main()

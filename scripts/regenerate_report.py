"""Regenerate campaign reports."""

from __future__ import annotations

import argparse

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.reporting.service import ReportingService


def main() -> None:
    parser = argparse.ArgumentParser(description="Regenerate campaign reports.")
    parser.add_argument("--campaign-id", type=int, required=True)
    args = parser.parse_args()

    init_db()
    with SessionLocal() as db:
        artifacts = ReportingService(db).generate_campaign_reports(args.campaign_id)
        print([artifact.artifact_path for artifact in artifacts])


if __name__ == "__main__":
    main()

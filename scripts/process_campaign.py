"""Process all ready calls in a campaign."""

from __future__ import annotations

import argparse

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.pipeline import CallProcessingPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Process a campaign.")
    parser.add_argument("--campaign-id", type=int, required=True)
    parser.add_argument("--skip-reports", action="store_true")
    args = parser.parse_args()

    init_db()
    with SessionLocal() as db:
        response = CallProcessingPipeline(db).process_campaign(
            campaign_id=args.campaign_id,
            regenerate_reports=not args.skip_reports,
        )
        print(response.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

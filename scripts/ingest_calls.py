"""Import a CSV batch into a campaign."""

from __future__ import annotations

import argparse

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.ingestion.service import IngestionService


def main() -> None:
    parser = argparse.ArgumentParser(description="Import call metadata into a campaign.")
    parser.add_argument("--campaign-id", type=int, required=True)
    parser.add_argument("--csv-path", required=True)
    parser.add_argument("--audio-base-dir")
    args = parser.parse_args()

    init_db()
    with SessionLocal() as db:
        response = IngestionService(db).import_calls(
            campaign_id=args.campaign_id,
            csv_path=args.csv_path,
            audio_base_dir=args.audio_base_dir,
        )
        print(response.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

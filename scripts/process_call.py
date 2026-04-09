"""Process a single call by ID."""

from __future__ import annotations

import argparse

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.pipeline import CallProcessingPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Process a single call.")
    parser.add_argument("--call-id", type=int, required=True)
    args = parser.parse_args()

    init_db()
    with SessionLocal() as db:
        success = CallProcessingPipeline(db).process_call(args.call_id)
        print({"call_id": args.call_id, "processed": success})


if __name__ == "__main__":
    main()

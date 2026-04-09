"""Generate Groq prompt packages and optional Groq analyses for calls."""

from __future__ import annotations

import argparse

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.llm_analysis.service import GroqCallAnalysisService


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Groq prompt files and optional analyses for completed calls.")
    parser.add_argument("--campaign-id", type=int)
    parser.add_argument("--call-id", type=int)
    parser.add_argument("--run-llm", action="store_true")
    args = parser.parse_args()

    if not args.campaign_id and not args.call_id:
        parser.error("Provide either --campaign-id or --call-id.")

    init_db()
    with SessionLocal() as db:
        service = GroqCallAnalysisService(db)
        if args.call_id:
            result = service.generate_for_call(args.call_id, run_llm=args.run_llm)
        else:
            result = service.generate_for_campaign(args.campaign_id, run_llm=args.run_llm)
        print(result)


if __name__ == "__main__":
    main()

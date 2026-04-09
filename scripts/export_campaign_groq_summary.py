"""Export campaign-level call-wise CSV and aggregate Markdown from Groq analyses."""

from __future__ import annotations

import argparse

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.llm_analysis.aggregation import CampaignGroqAggregationService


def main() -> None:
    parser = argparse.ArgumentParser(description="Export a campaign-wide CSV and aggregate Markdown from Groq call analyses.")
    parser.add_argument("--campaign-id", type=int, required=True)
    args = parser.parse_args()

    init_db()
    with SessionLocal() as db:
        result = CampaignGroqAggregationService(db).export_campaign(args.campaign_id)
        print(result)


if __name__ == "__main__":
    main()

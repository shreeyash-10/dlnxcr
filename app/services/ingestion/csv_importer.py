"""CSV import helpers."""

from __future__ import annotations

import csv
from pathlib import Path

REQUIRED_COLUMNS = {"external_call_id", "audio_path"}
OPTIONAL_COLUMNS = {
    "agent_id",
    "customer_id",
    "call_timestamp",
    "duration_sec",
    "booking_outcome",
    "attendance_outcome",
    "crm_status",
    "source_url",
}


class CSVImportError(ValueError):
    """Raised when CSV import validation fails."""


class CSVImporter:
    def load_rows(self, csv_path: str) -> list[dict[str, str]]:
        path = Path(csv_path)
        if not path.exists():
            raise CSVImportError(f"CSV file not found: {csv_path}")
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            if missing:
                raise CSVImportError(f"CSV is missing required columns: {sorted(missing)}")
            return [{key: (value or "").strip() for key, value in row.items()} for row in reader]

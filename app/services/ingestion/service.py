"""Campaign ingestion service."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import PROCESSING_READY, PROCESSING_RESOLUTION_FAILED
from app.models import Call
from app.schemas.call import ImportCallsResponse
from app.services.ingestion.csv_importer import CSVImporter
from app.services.ingestion.resolvers import ResolverRouter

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.importer = CSVImporter()
        self.router = ResolverRouter()

    def import_calls(self, campaign_id: int, csv_path: str, audio_base_dir: Optional[str] = None) -> ImportCallsResponse:
        rows = self.importer.load_rows(csv_path)
        imported_count = 0
        ready_count = 0
        failed_count = 0
        errors: list[str] = []

        for row in rows:
            external_call_id = row["external_call_id"]
            audio_reference = row.get("audio_path") or row.get("source_url") or ""
            resolution = self.router.resolve(audio_reference, base_dir=audio_base_dir)
            call = self.db.scalar(
                select(Call).where(Call.campaign_id == campaign_id, Call.external_call_id == external_call_id)
            )
            if call is None:
                call = Call(campaign_id=campaign_id, external_call_id=external_call_id)
                self.db.add(call)

            call.agent_id = row.get("agent_id") or None
            call.customer_id = row.get("customer_id") or None
            call.audio_path = resolution.resolved_path
            call.source_type = resolution.source_type
            call.source_url = row.get("source_url") or resolution.normalized_source
            call.call_timestamp = self._parse_datetime(row.get("call_timestamp"))
            call.duration_sec = self._parse_float(row.get("duration_sec"))
            call.booking_outcome = row.get("booking_outcome") or None
            call.attendance_outcome = row.get("attendance_outcome") or None
            call.crm_status = row.get("crm_status") or None
            call.error_message = resolution.error_message
            call.processing_status = PROCESSING_READY if resolution.success else PROCESSING_RESOLUTION_FAILED

            imported_count += 1
            if resolution.success:
                ready_count += 1
            else:
                failed_count += 1
                errors.append(f"{external_call_id}: {resolution.error_message}")
                logger.warning(
                    "Asset resolution failed",
                    extra={"extra_data": {"external_call_id": external_call_id, "error": resolution.error_message}},
                )

        self.db.commit()
        return ImportCallsResponse(
            campaign_id=campaign_id,
            imported_count=imported_count,
            ready_count=ready_count,
            resolution_failed_count=failed_count,
            errors=errors,
        )

    @staticmethod
    def _parse_datetime(value: Optional[str]) -> Optional[datetime]:
        if not value:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None

    @staticmethod
    def _parse_float(value: Optional[str]) -> Optional[float]:
        if not value:
            return None
        try:
            return float(value)
        except ValueError:
            return None

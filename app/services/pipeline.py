"""End-to-end call processing orchestrator."""

from __future__ import annotations

import logging
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.constants import (
    PROCESSING_COMPLETED,
    PROCESSING_FAILED,
    PROCESSING_PROCESSING,
    PROCESSING_READY,
)
from app.models import Call
from app.schemas.call import ProcessCampaignResponse
from app.services.audio_analysis.service import AudioAnalysisService
from app.services.llm_analysis.service import GroqCallAnalysisService
from app.services.reporting.service import ReportingService
from app.services.scoring.service import ScoringService
from app.services.signal_extraction.service import SignalExtractionService
from app.services.stage_analysis.service import StageAnalysisService
from app.services.transcription.service import TranscriptionService
from app.utils.files import ensure_dir, write_json

logger = logging.getLogger(__name__)


class CallProcessingPipeline:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.transcription_service = TranscriptionService(db)
        self.audio_service = AudioAnalysisService(db)
        self.groq_analysis_service = GroqCallAnalysisService(db)
        self.signal_service = SignalExtractionService(db)
        self.stage_service = StageAnalysisService(db)
        self.scoring_service = ScoringService(db)
        self.reporting_service = ReportingService(db)

    def process_campaign(self, campaign_id: int, regenerate_reports: bool = True) -> ProcessCampaignResponse:
        calls = list(
            self.db.scalars(
                select(Call)
                .options(
                    selectinload(Call.transcript),
                    selectinload(Call.utterances),
                    selectinload(Call.metrics),
                    selectinload(Call.signals),
                    selectinload(Call.stage_analysis),
                )
                .where(Call.campaign_id == campaign_id)
                .order_by(Call.created_at.asc())
            ).all()
        )
        processed_count = 0
        failed_count = 0
        skipped_count = 0

        for call in calls:
            if call.processing_status != PROCESSING_READY:
                skipped_count += 1
                continue
            success = self.process_call(call.id)
            if success:
                processed_count += 1
            else:
                failed_count += 1

        report_paths: list[str] = []
        if regenerate_reports:
            artifacts = self.reporting_service.generate_campaign_reports(campaign_id)
            report_paths = [artifact.artifact_path for artifact in artifacts]
        return ProcessCampaignResponse(
            campaign_id=campaign_id,
            processed_count=processed_count,
            failed_count=failed_count,
            skipped_count=skipped_count,
            report_paths=report_paths,
        )

    def process_call(self, call_id: int) -> bool:
        call = self.db.get(Call, call_id)
        if not call:
            raise ValueError(f"Call {call_id} not found")
        call.processing_status = PROCESSING_PROCESSING
        call.error_message = None
        self.db.commit()

        try:
            self.transcription_service.transcribe_call(call)
            self.db.refresh(call)
            self.audio_service.analyze_call(call)
            self.signal_service.extract(call)
            self.stage_service.analyze(call)
            self.scoring_service.score(call)
            self._write_call_artifacts(call)
            self.groq_analysis_service.generate_for_call(call.id)
            self._write_summaries(call)
            call.processing_status = PROCESSING_COMPLETED
            self.db.commit()
            return True
        except Exception as exc:
            logger.exception("Call processing failed", extra={"extra_data": {"call_id": call.id}})
            call.processing_status = PROCESSING_FAILED
            call.error_message = str(exc)
            self.db.commit()
            return False

    def _write_call_artifacts(self, call: Call) -> None:
        base_dir = ensure_dir(Path(settings.reports_dir) / f"campaign_{call.campaign_id}" / "calls")
        write_json(base_dir / f"call_{call.id}_transcript.json", call.transcript.provider_payload_json if call.transcript else {})
        write_json(
            base_dir / f"call_{call.id}_utterances.json",
            [
                {
                    "speaker_label": utterance.speaker_label,
                    "start_sec": utterance.start_sec,
                    "end_sec": utterance.end_sec,
                    "text": utterance.text,
                    "sentiment_label": utterance.sentiment_label,
                    "sentiment_score": utterance.sentiment_score,
                    "confidence": utterance.confidence,
                }
                for utterance in call.utterances
            ],
        )
        write_json(
            base_dir / f"call_{call.id}_metrics.json",
            {column.name: getattr(call.metrics, column.name) for column in call.metrics.__table__.columns} if call.metrics else {},
        )
        write_json(
            base_dir / f"call_{call.id}_signals.json",
            {column.name: getattr(call.signals, column.name) for column in call.signals.__table__.columns} if call.signals else {},
        )

    @staticmethod
    def _write_summaries(call: Call) -> None:
        signals = call.signals
        metrics = call.metrics
        stage_analysis = call.stage_analysis
        call.summary_internal = (
            f"Commitment {signals.commitment_score}/100, attendance risk {signals.attendance_risk_score}/100, "
            f"top friction tags: {', '.join(signals.friction_tags_json or []) or 'none'}, "
            f"objections: {', '.join(signals.objection_tags_json or []) or 'none'}, "
            f"booking close: {stage_analysis.closing_summary or 'not available'}"
        )
        customer_talk_ratio = metrics.customer_talk_ratio if metrics and metrics.customer_talk_ratio is not None else 0.0
        call.summary_client = (
            f"Call quality score {signals.booking_quality_score}/100 with "
            f"{'clear' if signals.booking_clarity_score and signals.booking_clarity_score >= 60 else 'mixed'} booking communication, "
            f"customer talk ratio {customer_talk_ratio:.2f} and risk label {call.risk_label}."
        )

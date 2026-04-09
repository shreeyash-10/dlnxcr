"""Generate per-call Groq prompt packages and optional analyses."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import requests
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models import Call
from app.utils.files import ensure_dir, write_json

SYSTEM_PROMPT = """You are a senior call quality analyst for DialNexa / Crio.
Analyze the supplied call using transcript evidence, non-speech/audio metrics, and deterministic rule outputs.
Focus on what went wrong, why it likely went wrong, and what operational/script changes would improve future calls.
Do not invent facts not present in the package.
Return concise, evidence-based Markdown with these sections:
1. Overall Assessment
2. Primary Problems
3. Non-Speech / Acoustic Issues
4. Conversation / Funnel Issues
5. Evidence Table
6. Root Cause
7. Recommended Fixes
8. Final JSON Summary in a fenced json block with keys:
   call_id, risk_level, outcome_risk, primary_issue_tags, non_speech_issue_tags, confidence"""


class GroqCallAnalysisService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def generate_for_call(self, call_id: int, run_llm: bool | None = None) -> dict[str, str | None]:
        call = self.db.scalar(
            select(Call)
            .options(
                selectinload(Call.transcript),
                selectinload(Call.utterances),
                selectinload(Call.metrics),
                selectinload(Call.signals),
                selectinload(Call.stage_analysis),
            )
            .where(Call.id == call_id)
        )
        if not call:
            raise ValueError(f"Call {call_id} not found")

        base_dir = ensure_dir(Path(settings.reports_dir) / f"campaign_{call.campaign_id}" / "calls")
        prompt_path = base_dir / f"call_{call.id}_groq_prompt.md"
        prompt_markdown = self._build_prompt_markdown(call)
        prompt_path.write_text(prompt_markdown, encoding="utf-8")

        should_run_llm = settings.enable_groq_call_analysis if run_llm is None else run_llm
        analysis_md_path: Path | None = None
        analysis_json_path: Path | None = None

        if should_run_llm:
            response_payload = self._call_groq(prompt_markdown)
            content = response_payload["choices"][0]["message"]["content"]
            analysis_md_path = base_dir / f"call_{call.id}_groq_analysis.md"
            analysis_md_path.write_text(content, encoding="utf-8")
            analysis_json_path = write_json(base_dir / f"call_{call.id}_groq_analysis.json", response_payload)

        return {
            "prompt_path": str(prompt_path),
            "analysis_md_path": str(analysis_md_path) if analysis_md_path else None,
            "analysis_json_path": str(analysis_json_path) if analysis_json_path else None,
        }

    def generate_for_campaign(self, campaign_id: int, run_llm: bool | None = None) -> dict[str, Any]:
        call_ids = list(
            self.db.scalars(
                select(Call.id).where(Call.campaign_id == campaign_id, Call.processing_status == "completed").order_by(Call.id.asc())
            ).all()
        )
        outputs = [self.generate_for_call(call_id, run_llm=run_llm) for call_id in call_ids]
        return {"campaign_id": campaign_id, "call_count": len(call_ids), "artifacts": outputs}

    def _call_groq(self, prompt_markdown: str) -> dict[str, Any]:
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not configured.")
        response = requests.post(
            settings.groq_base_url,
            headers={
                "Authorization": f"Bearer {settings.groq_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.groq_model,
                "temperature": 0.2,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt_markdown},
                ],
            },
            timeout=settings.request_timeout_sec,
        )
        response.raise_for_status()
        return response.json()

    def _build_prompt_markdown(self, call: Call) -> str:
        transcript_text = call.transcript.raw_transcript if call.transcript else ""
        utterance_lines = [
            f"- `{utterance.start_sec:.2f}-{utterance.end_sec:.2f}s` {utterance.speaker_label}: {utterance.text}"
            for utterance in call.utterances
        ]
        metrics = self._model_columns(call.metrics)
        signals = self._model_columns(call.signals)
        stage_analysis = self._model_columns(call.stage_analysis)

        return f"""# Groq Call Analysis Package

## Call Metadata
- Call ID: {call.id}
- External Call ID: {call.external_call_id}
- Campaign ID: {call.campaign_id}
- Timestamp: {call.call_timestamp}
- Duration Seconds: {call.duration_sec}
- Booking Outcome: {call.booking_outcome}
- Attendance Outcome: {call.attendance_outcome}
- CRM Status: {call.crm_status}
- Processing Status: {call.processing_status}
- Existing Risk Label: {call.risk_label}

## Existing Summaries
- Internal Summary: {call.summary_internal or "N/A"}
- Client Summary: {call.summary_client or "N/A"}

## Transcript
{transcript_text or "No transcript available."}

## Utterance Timeline
{chr(10).join(utterance_lines) if utterance_lines else "No utterances available."}

## Acoustic And Librosa Metrics
```json
{json.dumps(metrics, indent=2, default=str)}
```

## Deterministic Signals
```json
{json.dumps(signals, indent=2, default=str)}
```

## Stage Analysis
```json
{json.dumps(stage_analysis, indent=2, default=str)}
```

## Task
Use the transcript, non-speech metrics, silence/talk-ratio/pause signals, and rule outputs to identify the real problems in this call.
Pay special attention to:
- whether the customer showed hesitation or weak commitment
- whether long pauses, silence, overlap, or imbalance suggest friction
- whether the agent missed opportunities to clarify, confirm, or close
- whether the booking outcome is at risk because of operational or communication issues

If the call quality looks good, say so explicitly and explain what worked.
"""

    @staticmethod
    def _model_columns(instance: Any) -> dict[str, Any]:
        if not instance:
            return {}
        return {column.name: getattr(instance, column.name) for column in instance.__table__.columns}

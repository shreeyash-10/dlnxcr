"""Aggregate per-call metrics and Groq analyses into campaign exports."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models import Call, Campaign
from app.utils.files import ensure_dir
from app.utils.time import compact_timestamp

JSON_BLOCK_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)
SECTION_RE = re.compile(r"^##\s+\d+\.\s+(.+?)\n(.*?)(?=^##\s+\d+\.\s+|\Z)", re.DOTALL | re.MULTILINE)
TOP_RISK_RE = re.compile(r"\*\*Overall Risk Label:\*\*\s*\*(.+?)\*", re.IGNORECASE)


class CampaignGroqAggregationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def export_campaign(self, campaign_id: int) -> dict[str, str]:
        campaign = self.db.scalar(
            select(Campaign)
            .options(
                selectinload(Campaign.calls).selectinload(Call.transcript),
                selectinload(Campaign.calls).selectinload(Call.metrics),
                selectinload(Campaign.calls).selectinload(Call.signals),
                selectinload(Campaign.calls).selectinload(Call.stage_analysis),
            )
            .where(Campaign.id == campaign_id)
        )
        if not campaign:
            raise ValueError(f"Campaign {campaign_id} not found")

        calls_dir = ensure_dir(Path(settings.reports_dir) / f"campaign_{campaign_id}" / "calls")
        campaign_dir = ensure_dir(Path(settings.reports_dir) / f"campaign_{campaign_id}")
        rows = [self._build_row(call, calls_dir) for call in sorted(campaign.calls, key=lambda item: item.id)]
        frame = pd.DataFrame(rows).sort_values(by=["call_id"], kind="stable")
        timestamp = compact_timestamp()

        csv_path = campaign_dir / f"campaign_{campaign_id}_call_metrics_groq_{timestamp}.csv"
        frame.to_csv(csv_path, index=False)

        summary = self._build_summary(campaign, frame)
        summary_md_path = campaign_dir / f"campaign_{campaign_id}_groq_summary_{timestamp}.md"
        summary_md_path.write_text(summary, encoding="utf-8")

        return {"csv_path": str(csv_path), "summary_md_path": str(summary_md_path)}

    def _build_row(self, call: Call, calls_dir: Path) -> dict[str, Any]:
        groq_md_path = calls_dir / f"call_{call.id}_groq_analysis.md"
        groq_json_path = calls_dir / f"call_{call.id}_groq_analysis.json"
        prompt_path = calls_dir / f"call_{call.id}_groq_prompt.md"
        groq_fields = self._parse_groq_analysis(groq_md_path, groq_json_path)

        row: dict[str, Any] = {
            "campaign_id": call.campaign_id,
            "call_id": call.id,
            "external_call_id": call.external_call_id,
            "call_timestamp": call.call_timestamp,
            "duration_sec": call.duration_sec,
            "booking_outcome": call.booking_outcome,
            "attendance_outcome": call.attendance_outcome,
            "crm_status": call.crm_status,
            "processing_status": call.processing_status,
            "risk_label": call.risk_label,
            "audio_path": call.audio_path,
            "transcript_provider": getattr(call.transcript, "provider", None),
            "transcript_language": getattr(call.transcript, "language", None),
            "transcript_confidence": getattr(call.transcript, "confidence", None),
            "transcript_char_count": len(call.transcript.raw_transcript) if call.transcript and call.transcript.raw_transcript else 0,
            "utterance_count": len(call.utterances),
            "summary_internal": call.summary_internal,
            "summary_client": call.summary_client,
            "groq_prompt_path": str(prompt_path) if prompt_path.exists() else None,
            "groq_analysis_md_path": str(groq_md_path) if groq_md_path.exists() else None,
            "groq_analysis_json_path": str(groq_json_path) if groq_json_path.exists() else None,
        }
        row.update(self._flatten_model(call.metrics, "metric"))
        row.update(self._flatten_model(call.signals, "signal"))
        row.update(self._flatten_model(call.stage_analysis, "stage"))
        row.update(groq_fields)
        return row

    def _parse_groq_analysis(self, groq_md_path: Path, groq_json_path: Path) -> dict[str, Any]:
        fields: dict[str, Any] = {
            "groq_overall_risk_label": None,
            "groq_outcome_risk": None,
            "groq_confidence": None,
            "groq_primary_issue_tags": None,
            "groq_non_speech_issue_tags": None,
            "groq_overall_assessment": None,
            "groq_primary_problems": None,
            "groq_non_speech_issues": None,
            "groq_conversation_funnel_issues": None,
            "groq_root_cause": None,
            "groq_recommended_fixes": None,
            "groq_completion_model": None,
            "groq_prompt_tokens": None,
            "groq_completion_tokens": None,
            "groq_total_tokens": None,
            "groq_reasoning_tokens": None,
        }
        if not groq_md_path.exists():
            return fields

        content = groq_md_path.read_text(encoding="utf-8")
        risk_match = TOP_RISK_RE.search(content)
        if risk_match:
            fields["groq_overall_risk_label"] = risk_match.group(1).strip()

        sections = {title.strip().lower(): body.strip() for title, body in SECTION_RE.findall(content)}
        fields["groq_overall_assessment"] = sections.get("overall assessment")
        fields["groq_primary_problems"] = sections.get("primary problems")
        fields["groq_non_speech_issues"] = sections.get("non‑speech / acoustic issues") or sections.get("non-speech / acoustic issues")
        fields["groq_conversation_funnel_issues"] = sections.get("conversation / funnel issues")
        fields["groq_root_cause"] = sections.get("root cause")
        fields["groq_recommended_fixes"] = sections.get("recommended fixes")

        json_match = JSON_BLOCK_RE.search(content)
        if json_match:
            try:
                payload = json.loads(json_match.group(1))
                fields["groq_overall_risk_label"] = fields["groq_overall_risk_label"] or payload.get("risk_level")
                fields["groq_outcome_risk"] = payload.get("outcome_risk")
                fields["groq_confidence"] = payload.get("confidence")
                fields["groq_primary_issue_tags"] = "|".join(payload.get("primary_issue_tags", []))
                fields["groq_non_speech_issue_tags"] = "|".join(payload.get("non_speech_issue_tags", []))
            except json.JSONDecodeError:
                pass

        if groq_json_path.exists():
            raw = json.loads(groq_json_path.read_text(encoding="utf-8"))
            usage = raw.get("usage", {})
            fields["groq_completion_model"] = raw.get("model")
            fields["groq_prompt_tokens"] = usage.get("prompt_tokens")
            fields["groq_completion_tokens"] = usage.get("completion_tokens")
            fields["groq_total_tokens"] = usage.get("total_tokens")
            fields["groq_reasoning_tokens"] = usage.get("completion_tokens_details", {}).get("reasoning_tokens")

        return fields

    def _build_summary(self, campaign: Campaign, frame: pd.DataFrame) -> str:
        completed = frame[frame["processing_status"] == "completed"].copy()
        risk_counter = Counter(completed["groq_overall_risk_label"].fillna("unknown"))
        outcome_counter = Counter(completed["groq_outcome_risk"].fillna("unknown"))
        primary_issue_counter = self._explode_pipe_counter(completed.get("groq_primary_issue_tags"))
        non_speech_counter = self._explode_pipe_counter(completed.get("groq_non_speech_issue_tags"))
        deterministic_risk_flags = self._explode_pipe_counter(completed.get("signal_risk_flags_json"))
        objection_tags = self._explode_pipe_counter(completed.get("signal_objection_tags_json"))
        friction_tags = self._explode_pipe_counter(completed.get("signal_friction_tags_json"))

        high_risk_calls = []
        sort_columns = ["signal_attendance_risk_score", "groq_confidence"]
        available_sort_columns = [column for column in sort_columns if column in completed.columns]
        if not completed.empty and available_sort_columns:
            for _, row in completed.sort_values(by=available_sort_columns, ascending=[False] * len(available_sort_columns)).head(5).iterrows():
                high_risk_calls.append(
                    f"- Call {int(row['call_id'])} / {row['external_call_id']}: risk `{row.get('groq_overall_risk_label')}`, "
                    f"attendance risk `{row.get('signal_attendance_risk_score')}`, "
                    f"issues `{row.get('groq_primary_issue_tags') or 'none'}`"
                )

        return f"""# Campaign {campaign.id} Groq Aggregate Summary

## Coverage
- Campaign: {campaign.name}
- Client: {campaign.client_name}
- Total calls in export: {len(frame)}
- Completed calls summarized: {len(completed)}

## Call-Wise Export
- CSV: `campaign_{campaign.id}_call_metrics_groq_*.csv`
- Included fields: call metadata, transcript stats, librosa metrics, deterministic scores/flags, stage summaries, Groq risk/tags, Groq token usage, and Groq section text.

## Groq Risk Overview
- Risk labels: {dict(risk_counter)}
- Outcome risk labels: {dict(outcome_counter)}
- Average Groq confidence: {round(float(completed['groq_confidence'].dropna().mean()), 3) if 'groq_confidence' in completed and completed['groq_confidence'].dropna().any() else 0.0}

## Most Common Groq Issue Tags
- Primary issue tags: {dict(primary_issue_counter.most_common(10))}
- Non-speech issue tags: {dict(non_speech_counter.most_common(10))}

## Most Common Deterministic Flags
- Risk flags: {dict(deterministic_risk_flags.most_common(10))}
- Friction tags: {dict(friction_tags.most_common(10))}
- Objection tags: {dict(objection_tags.most_common(10))}

## Audio / Call Pattern Averages
- Average silence ratio: {self._safe_mean(completed, 'metric_silence_ratio')}
- Average agent talk ratio: {self._safe_mean(completed, 'metric_agent_talk_ratio')}
- Average customer talk ratio: {self._safe_mean(completed, 'metric_customer_talk_ratio')}
- Average max pause: {self._safe_mean(completed, 'metric_max_pause_sec')}
- Average attendance risk score: {self._safe_mean(completed, 'signal_attendance_risk_score')}
- Average commitment score: {self._safe_mean(completed, 'signal_commitment_score')}
- Average booking quality score: {self._safe_mean(completed, 'signal_booking_quality_score')}

## Highest-Risk Calls
{chr(10).join(high_risk_calls) if high_risk_calls else '- No completed calls found.'}

## Recommended Focus Areas
- Prioritize the top recurring Groq issue tags when revising the booking script and QA rubric.
- Use the call-wise CSV to sort by silence ratio, talk-ratio imbalance, missing reminder confirmation, and Groq risk label.
- Review calls where deterministic tags and Groq tags disagree; those are useful for improving heuristics.
"""

    @staticmethod
    def _flatten_model(instance: Any, prefix: str) -> dict[str, Any]:
        if not instance:
            return {}
        flattened = {}
        for column in instance.__table__.columns:
            value = getattr(instance, column.name)
            if isinstance(value, list):
                flattened[f"{prefix}_{column.name}"] = "|".join(str(item) for item in value)
            elif isinstance(value, dict):
                flattened[f"{prefix}_{column.name}"] = json.dumps(value, sort_keys=True)
            else:
                flattened[f"{prefix}_{column.name}"] = value
        return flattened

    @staticmethod
    def _explode_pipe_counter(series: pd.Series | None) -> Counter[str]:
        counter: Counter[str] = Counter()
        if series is None:
            return counter
        for value in series.dropna():
            if isinstance(value, str):
                for part in value.split("|"):
                    cleaned = part.strip()
                    if cleaned:
                        counter[cleaned] += 1
        return counter

    @staticmethod
    def _safe_mean(frame: pd.DataFrame, column: str) -> float:
        if column not in frame or frame[column].dropna().empty:
            return 0.0
        return round(float(frame[column].dropna().mean()), 4)

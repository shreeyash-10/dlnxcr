"""Campaign report generation."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.constants import CLIENT_REPORT, INTERNAL_REPORT
from app.models import Call, Campaign, ReportArtifact
from app.utils.files import ensure_dir
from app.utils.time import compact_timestamp


class ReportingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        template_dir = Path(__file__).resolve().parent / "templates"
        self.env = Environment(loader=FileSystemLoader(template_dir), autoescape=select_autoescape(enabled_extensions=("html",)))

    def generate_campaign_reports(self, campaign_id: int) -> list[ReportArtifact]:
        campaign = self.db.scalar(
            select(Campaign)
            .options(
                selectinload(Campaign.calls).selectinload(Call.metrics),
                selectinload(Campaign.calls).selectinload(Call.signals),
                selectinload(Campaign.calls).selectinload(Call.stage_analysis),
            )
            .where(Campaign.id == campaign_id)
        )
        if not campaign:
            raise ValueError("Campaign not found")

        summary = self._build_summary(campaign)
        artifacts = []
        campaign_dir = ensure_dir(Path(settings.reports_dir) / f"campaign_{campaign.id}")
        timestamp = compact_timestamp()

        outputs = [
            (INTERNAL_REPORT, "md", self.env.get_template("internal_report.md.j2").render(campaign=campaign, summary=summary)),
            (CLIENT_REPORT, "md", self.env.get_template("client_report.md.j2").render(campaign=campaign, summary=summary)),
            (INTERNAL_REPORT, "html", self.env.get_template("internal_report.html.j2").render(campaign=campaign, summary=summary)),
            (CLIENT_REPORT, "html", self.env.get_template("client_report.html.j2").render(campaign=campaign, summary=summary)),
            ("campaign_summary", "json", json.dumps(summary, indent=2, default=str)),
        ]

        for report_type, extension, content in outputs:
            file_path = campaign_dir / f"{report_type}_{timestamp}.{extension}"
            file_path.write_text(content, encoding="utf-8")
            artifact = ReportArtifact(campaign_id=campaign.id, report_type=f"{report_type}_{extension}", artifact_path=str(file_path))
            self.db.add(artifact)
            artifacts.append(artifact)

        self.db.commit()
        for artifact in artifacts:
            self.db.refresh(artifact)
        return artifacts

    def _build_summary(self, campaign: Campaign) -> dict:
        rows = []
        friction_counter: Counter[str] = Counter()
        objection_counter: Counter[str] = Counter()

        for call in campaign.calls:
            signals = call.signals
            metrics = call.metrics
            if signals:
                friction_counter.update(signals.friction_tags_json or [])
                objection_counter.update(signals.objection_tags_json or [])
            rows.append(
                {
                    "call_id": call.id,
                    "external_call_id": call.external_call_id,
                    "booking_outcome": call.booking_outcome,
                    "attendance_outcome": call.attendance_outcome,
                    "processing_status": call.processing_status,
                    "risk_label": call.risk_label,
                    "commitment_score": getattr(signals, "commitment_score", None),
                    "attendance_risk_score": getattr(signals, "attendance_risk_score", None),
                    "booking_quality_score": getattr(signals, "booking_quality_score", None),
                    "confusion_score": getattr(signals, "confusion_score", None),
                    "objection_score": getattr(signals, "objection_score", None),
                    "agent_talk_ratio": getattr(metrics, "agent_talk_ratio", None),
                    "customer_talk_ratio": getattr(metrics, "customer_talk_ratio", None),
                    "avg_pause_sec": getattr(metrics, "avg_pause_sec", None),
                }
            )

        frame = pd.DataFrame(rows)
        if frame.empty:
            frame = pd.DataFrame([{"call_id": None}])

        completed_frame = frame[frame["processing_status"] == "completed"] if "processing_status" in frame else frame
        high_risk_examples = []
        if not completed_frame.empty and "attendance_risk_score" in completed_frame:
            high_risk_examples = (
                completed_frame.sort_values(by="attendance_risk_score", ascending=False)
                .head(3)
                [["external_call_id", "attendance_risk_score", "booking_outcome", "attendance_outcome"]]
                .fillna("")
                .to_dict(orient="records")
            )

        attendance_comparison = {}
        if "attendance_outcome" in completed_frame and completed_frame["attendance_outcome"].notna().any():
            grouped = completed_frame.groupby("attendance_outcome")[["commitment_score", "attendance_risk_score", "booking_quality_score"]].mean(numeric_only=True)
            attendance_comparison = grouped.round(2).fillna(0).to_dict(orient="index")

        return {
            "campaign_id": campaign.id,
            "campaign_name": campaign.name,
            "client_name": campaign.client_name,
            "total_calls": int(frame["call_id"].notna().sum()) if "call_id" in frame else 0,
            "processed_calls": int((frame["processing_status"] == "completed").sum()) if "processing_status" in frame else 0,
            "avg_commitment_score": round(float(completed_frame["commitment_score"].mean()), 2) if "commitment_score" in completed_frame and not completed_frame.empty else 0.0,
            "avg_attendance_risk_score": round(float(completed_frame["attendance_risk_score"].mean()), 2) if "attendance_risk_score" in completed_frame and not completed_frame.empty else 0.0,
            "avg_booking_quality_score": round(float(completed_frame["booking_quality_score"].mean()), 2) if "booking_quality_score" in completed_frame and not completed_frame.empty else 0.0,
            "processing_breakdown": frame["processing_status"].value_counts(dropna=False).to_dict() if "processing_status" in frame else {},
            "booking_outcomes": frame["booking_outcome"].fillna("unknown").value_counts().to_dict() if "booking_outcome" in frame else {},
            "attendance_outcomes": frame["attendance_outcome"].fillna("unknown").value_counts().to_dict() if "attendance_outcome" in frame else {},
            "risk_breakdown": frame["risk_label"].fillna("unknown").value_counts().to_dict() if "risk_label" in frame else {},
            "top_friction_tags": dict(friction_counter.most_common(5)),
            "top_objection_tags": dict(objection_counter.most_common(5)),
            "high_risk_examples": high_risk_examples,
            "attendance_comparison": attendance_comparison,
        }

"""Transparent scoring rules."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.constants import RISK_HIGH, RISK_LOW, RISK_MEDIUM
from app.models import Call, CallMetrics, CallSignals


class ScoringService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def score(self, call: Call) -> CallSignals:
        if not call.signals:
            raise ValueError("Call signals must exist before scoring.")
        metrics = call.metrics or CallMetrics(call_id=call.id)
        signals = call.signals
        reasons: list[str] = []

        commitment = 50.0
        risk = 30.0
        booking_quality = 50.0

        if signals.slot_repeated_back:
            commitment += 15
            booking_quality += 10
            risk -= 10
            reasons.append("Customer repeated back slot details.")
        else:
            risk += 12
            reasons.append("Customer did not repeat slot details.")

        if signals.reminder_confirmed:
            commitment += 10
            booking_quality += 12
            risk -= 12
            reasons.append("Reminder channel was confirmed.")
        else:
            risk += 15
            reasons.append("Reminder channel was not confirmed.")

        if signals.next_steps_explained:
            booking_quality += 12
            risk -= 5
            reasons.append("Next steps were clearly explained.")
        else:
            risk += 8
            reasons.append("Next steps were not clearly explained.")

        if signals.weak_commitment_flag:
            commitment -= 25
            risk += 20
            reasons.append("Weak commitment language was detected.")

        if (signals.confusion_score or 0.0) > 0:
            commitment -= min(10, (signals.confusion_score or 0.0) / 5)
            risk += min(15, (signals.confusion_score or 0.0) / 4)
            reasons.append("Confusion signals were detected in the conversation.")

        if (signals.objection_score or 0.0) > 0:
            booking_quality -= min(15, (signals.objection_score or 0.0) / 4)
            risk += min(15, (signals.objection_score or 0.0) / 4)
            reasons.append("Objections remained active during the call.")

        if (metrics.max_pause_sec or 0.0) > 3:
            risk += 6
            reasons.append("Long pauses suggest hesitation before agreement.")

        if (metrics.customer_talk_ratio or 0.0) < 0.28:
            risk += 6
            booking_quality -= 4
            reasons.append("Customer spoke very little relative to the agent.")

        commitment = self._clamp(commitment)
        risk = self._clamp(risk)
        booking_quality = self._clamp(booking_quality + (signals.booking_clarity_score or 0.0) * 0.2)

        signals.commitment_score = commitment
        signals.attendance_risk_score = risk
        signals.booking_quality_score = booking_quality
        signals.score_reasons_json = reasons

        call.risk_label = self._risk_label(risk)
        self.db.flush()
        return signals

    @staticmethod
    def _clamp(value: float) -> float:
        return round(max(0.0, min(100.0, value)), 2)

    @staticmethod
    def _risk_label(score: float) -> str:
        if score >= 65:
            return RISK_HIGH
        if score >= 40:
            return RISK_MEDIUM
        return RISK_LOW

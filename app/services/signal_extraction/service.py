"""Deterministic call signal extraction."""

from __future__ import annotations

import re

from sqlalchemy.orm import Session

from app.models import Call, CallSignals
from app.services.signal_extraction.rules import (
    AFFIRMATION_PHRASES,
    BOOKING_CONFIRMATION_PHRASES,
    CONFUSION_PHRASES,
    FRICTION_PATTERNS,
    NEXT_STEP_PHRASES,
    OBJECTION_PATTERNS,
    REMINDER_PHRASES,
    WEAK_COMMITMENT_PHRASES,
)
from app.utils.text import count_phrase_matches, find_matching_tags, normalize_text

TIME_PATTERN = re.compile(r"\b(?:\d{1,2}(?::\d{2})?\s?(?:am|pm)|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b")


class SignalExtractionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def extract(self, call: Call) -> CallSignals:
        utterances = sorted(call.utterances, key=lambda item: item.start_sec)
        full_text = " ".join(item.text for item in utterances)
        normalized_full_text = normalize_text(full_text)
        speaker_labels = list(dict.fromkeys(item.speaker_label for item in utterances))
        agent_label = speaker_labels[0] if speaker_labels else None
        customer_label = speaker_labels[1] if len(speaker_labels) > 1 else None
        customer_text = " ".join(item.text for item in utterances if item.speaker_label == customer_label)
        agent_text = " ".join(item.text for item in utterances if item.speaker_label == agent_label)

        reminder_confirmed = self._is_reminder_confirmed(agent_text, customer_text)
        slot_repeated_back = self._slot_repeated_back(customer_text)
        next_steps_explained = count_phrase_matches(agent_text, NEXT_STEP_PHRASES) > 0
        weak_commitment_flag = count_phrase_matches(customer_text, WEAK_COMMITMENT_PHRASES) > 0
        confusion_matches = count_phrase_matches(full_text, CONFUSION_PHRASES)
        objection_tags = find_matching_tags(full_text, OBJECTION_PATTERNS)
        friction_tags = find_matching_tags(full_text, FRICTION_PATTERNS)
        booking_confirmations = count_phrase_matches(full_text, BOOKING_CONFIRMATION_PHRASES)
        booking_clarity_score = min(
            100.0,
            25.0 * booking_confirmations
            + (20.0 if slot_repeated_back else 0.0)
            + (20.0 if next_steps_explained else 0.0)
            + (15.0 if reminder_confirmed else 0.0),
        )

        candidate_questions = sum(1 for item in utterances if item.speaker_label == customer_label and "?" in item.text)
        candidate_questions += sum(
            1
            for item in utterances
            if item.speaker_label == customer_label and normalize_text(item.text).startswith(("what", "when", "where", "how"))
        )

        risk_flags = []
        if weak_commitment_flag:
            risk_flags.append("weak_commitment")
        if confusion_matches:
            risk_flags.append("confusion_detected")
        if objection_tags:
            risk_flags.append("objections_present")
        if not reminder_confirmed:
            risk_flags.append("missing_reminder_confirmation")
        if not slot_repeated_back:
            risk_flags.append("missing_slot_repeat_back")

        payload = {
            "commitment_score": None,
            "attendance_risk_score": None,
            "booking_quality_score": None,
            "confusion_score": min(100.0, confusion_matches * 25.0),
            "objection_score": min(100.0, len(objection_tags) * 30.0),
            "booking_clarity_score": booking_clarity_score,
            "reminder_confirmed": reminder_confirmed,
            "slot_repeated_back": slot_repeated_back,
            "next_steps_explained": next_steps_explained,
            "candidate_questions_count": candidate_questions,
            "weak_commitment_flag": weak_commitment_flag,
            "friction_tags_json": friction_tags,
            "objection_tags_json": objection_tags,
            "risk_flags_json": risk_flags,
            "score_reasons_json": [],
        }
        if call.signals:
            for key, value in payload.items():
                setattr(call.signals, key, value)
            signals = call.signals
        else:
            signals = CallSignals(call=call, **payload)
            self.db.add(signals)
        self.db.flush()
        return signals

    @staticmethod
    def _slot_repeated_back(customer_text: str) -> bool:
        normalized = normalize_text(customer_text)
        return bool(TIME_PATTERN.search(normalized))

    @staticmethod
    def _is_reminder_confirmed(agent_text: str, customer_text: str) -> bool:
        normalized_agent = normalize_text(agent_text)
        normalized_customer = normalize_text(customer_text)
        if not any(phrase in normalized_agent for phrase in REMINDER_PHRASES):
            return False
        return any(phrase in normalized_customer for phrase in AFFIRMATION_PHRASES)

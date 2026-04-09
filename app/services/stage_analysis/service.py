"""Heuristic call stage segmentation."""

from __future__ import annotations

from collections import defaultdict

from sqlalchemy.orm import Session

from app.models import Call, CallStageAnalysis
from app.utils.text import normalize_text, safe_excerpt

STAGE_KEYWORDS = {
    "intro": ["hello", "good morning", "good afternoon", "am i speaking", "this is"],
    "context_setting": ["calling regarding", "about your inquiry", "campaign", "request you made"],
    "qualification": ["are you available", "which area", "looking for", "interested in", "preferred"],
    "booking_attempt": ["appointment", "slot", "schedule", "book", "confirm"],
    "objection_handling": ["issue", "problem", "not sure", "too expensive", "busy", "reschedule"],
    "closing": ["thank you", "see you", "take care", "have a nice day", "reminder"],
}

STAGE_ORDER = ["intro", "context_setting", "qualification", "booking_attempt", "objection_handling", "closing"]


class StageAnalysisService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def analyze(self, call: Call) -> CallStageAnalysis:
        utterances = sorted(call.utterances, key=lambda item: item.start_sec)
        stage_entries: list[dict] = []
        stage_texts: dict[str, list[str]] = defaultdict(list)
        current_stage = "intro"

        for utterance in utterances:
            inferred_stage = self._infer_stage(utterance.text, current_stage)
            current_stage = inferred_stage
            stage_entries.append(
                {
                    "stage": inferred_stage,
                    "speaker": utterance.speaker_label,
                    "start_sec": utterance.start_sec,
                    "end_sec": utterance.end_sec,
                    "text": utterance.text,
                }
            )
            stage_texts[inferred_stage].append(utterance.text)

        payload = {
            "intro_summary": safe_excerpt(stage_texts["intro"]),
            "qualification_summary": safe_excerpt(stage_texts["qualification"] or stage_texts["context_setting"]),
            "booking_attempt_summary": safe_excerpt(stage_texts["booking_attempt"]),
            "objection_handling_summary": safe_excerpt(stage_texts["objection_handling"]),
            "closing_summary": safe_excerpt(stage_texts["closing"]),
            "stage_json": stage_entries,
        }
        if call.stage_analysis:
            for key, value in payload.items():
                setattr(call.stage_analysis, key, value)
            stage_analysis = call.stage_analysis
        else:
            stage_analysis = CallStageAnalysis(call=call, **payload)
            self.db.add(stage_analysis)
        self.db.flush()
        return stage_analysis

    @staticmethod
    def _infer_stage(text: str, current_stage: str) -> str:
        normalized = normalize_text(text)
        start_index = STAGE_ORDER.index(current_stage)
        for stage in STAGE_ORDER[start_index:]:
            keywords = STAGE_KEYWORDS[stage]
            if any(keyword in normalized for keyword in keywords):
                return stage
        return current_stage

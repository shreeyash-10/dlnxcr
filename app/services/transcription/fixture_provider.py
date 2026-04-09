"""Fixture-based transcription provider for tests and demos."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.services.transcription.deepgram_client import DeepgramTranscriptionProvider


class FixtureTranscriptionProvider(DeepgramTranscriptionProvider):
    provider_name = "fixture"

    def transcribe(self, audio_path: str, external_call_id: Optional[str] = None):
        candidates = []
        audio_stem = Path(audio_path).stem
        if external_call_id:
            candidates.append(Path(settings.fixture_transcript_dir) / f"deepgram_response_{external_call_id}.json")
        candidates.append(Path(settings.fixture_transcript_dir) / f"deepgram_response_{audio_stem}.json")
        for candidate in candidates:
            if candidate.exists():
                payload = json.loads(candidate.read_text(encoding="utf-8"))
                return self._parse_payload(payload)
        raise FileNotFoundError(f"No fixture transcription found for {external_call_id or audio_stem}")

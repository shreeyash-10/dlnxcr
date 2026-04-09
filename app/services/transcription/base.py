"""Transcription provider interfaces."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Protocol


@dataclass
class TranscribedUtterance:
    speaker_label: str
    start_sec: float
    end_sec: float
    text: str
    confidence: Optional[float] = None
    sentiment_label: Optional[str] = None
    sentiment_score: Optional[float] = None


@dataclass
class TranscriptionResult:
    provider: str
    language: Optional[str]
    raw_transcript: str
    diarized_payload: Optional[Any]
    provider_payload: Optional[Any]
    confidence: Optional[float]
    utterances: list[TranscribedUtterance] = field(default_factory=list)


class TranscriptionProvider(Protocol):
    provider_name: str

    def transcribe(self, audio_path: str, external_call_id: Optional[str] = None) -> TranscriptionResult:
        ...

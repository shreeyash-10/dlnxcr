"""Persistence wrapper for transcription providers."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Call, Transcript, Utterance
from app.services.transcription.base import TranscriptionProvider
from app.services.transcription.deepgram_client import DeepgramTranscriptionProvider
from app.services.transcription.fixture_provider import FixtureTranscriptionProvider
from app.utils.text import simple_sentiment


class TranscriptionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.provider = self._build_provider()

    def _build_provider(self) -> TranscriptionProvider:
        if settings.transcription_provider == "fixture":
            return FixtureTranscriptionProvider()
        return DeepgramTranscriptionProvider()

    def transcribe_call(self, call: Call) -> Transcript:
        result = self.provider.transcribe(call.audio_path or "", external_call_id=call.external_call_id)

        if call.transcript:
            call.transcript.provider = result.provider
            call.transcript.language = result.language
            call.transcript.raw_transcript = result.raw_transcript
            call.transcript.diarized_json = result.diarized_payload
            call.transcript.provider_payload_json = result.provider_payload
            call.transcript.confidence = result.confidence
            transcript = call.transcript
        else:
            transcript = Transcript(
                call=call,
                provider=result.provider,
                language=result.language,
                raw_transcript=result.raw_transcript,
                diarized_json=result.diarized_payload,
                provider_payload_json=result.provider_payload,
                confidence=result.confidence,
            )
            self.db.add(transcript)

        for utterance in list(call.utterances):
            self.db.delete(utterance)
        self.db.flush()

        for item in result.utterances:
            sentiment_label, sentiment_score = simple_sentiment(item.text)
            self.db.add(
                Utterance(
                    call_id=call.id,
                    speaker_label=item.speaker_label,
                    start_sec=item.start_sec,
                    end_sec=item.end_sec,
                    text=item.text,
                    confidence=item.confidence,
                    sentiment_label=sentiment_label,
                    sentiment_score=sentiment_score,
                )
            )

        self.db.flush()
        return transcript

"""Deepgram transcription provider."""

from __future__ import annotations

import logging
import mimetypes
from typing import Optional

import requests

from app.core.config import settings
from app.services.transcription.base import TranscribedUtterance, TranscriptionResult

logger = logging.getLogger(__name__)


class DeepgramTranscriptionProvider:
    provider_name = "deepgram"

    def transcribe(self, audio_path: str, external_call_id: Optional[str] = None) -> TranscriptionResult:
        if not settings.deepgram_api_key:
            raise RuntimeError("DEEPGRAM_API_KEY is not configured.")

        with open(audio_path, "rb") as audio_file:
            content_type = mimetypes.guess_type(audio_path)[0] or "application/octet-stream"
            response = requests.post(
                "https://api.deepgram.com/v1/listen",
                params={
                    "model": settings.deepgram_model,
                    "diarize": "true",
                    "punctuate": "true",
                    "smart_format": "true",
                    "utterances": "true",
                },
                headers={
                    "Authorization": f"Token {settings.deepgram_api_key}",
                    "Content-Type": content_type,
                },
                data=audio_file.read(),
                timeout=settings.request_timeout_sec,
            )
        response.raise_for_status()
        payload = response.json()
        logger.info(
            "Deepgram transcription completed",
            extra={"extra_data": {"external_call_id": external_call_id, "audio_path": audio_path}},
        )
        return self._parse_payload(payload)

    def _parse_payload(self, payload: dict) -> TranscriptionResult:
        results = payload.get("results", {})
        channels = results.get("channels", [])
        alternative = (channels[0].get("alternatives") or [{}])[0] if channels else {}
        utterances_raw = alternative.get("utterances") or results.get("utterances") or []
        utterances = [
            TranscribedUtterance(
                speaker_label=f"speaker_{item.get('speaker', 0)}",
                start_sec=float(item.get("start", 0.0)),
                end_sec=float(item.get("end", 0.0)),
                text=item.get("transcript", "").strip(),
                confidence=item.get("confidence"),
            )
            for item in utterances_raw
            if item.get("transcript")
        ]
        return TranscriptionResult(
            provider=self.provider_name,
            language=results.get("languages", [None])[0] if isinstance(results.get("languages"), list) else None,
            raw_transcript=alternative.get("transcript", "").strip(),
            diarized_payload=utterances_raw,
            provider_payload=payload,
            confidence=alternative.get("confidence"),
            utterances=utterances,
        )

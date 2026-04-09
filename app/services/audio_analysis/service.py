"""Audio metric extraction."""

from __future__ import annotations

from collections import defaultdict
from math import isnan
from typing import Optional, Tuple

import librosa
import numpy as np
from sqlalchemy.orm import Session

from app.models import Call, CallMetrics, Utterance

FILLER_WORDS = {"um", "uh", "like", "actually", "basically", "you know"}


class AudioAnalysisService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def analyze_call(self, call: Call) -> CallMetrics:
        utterances = sorted(call.utterances, key=lambda item: item.start_sec)
        signal, sr = librosa.load(call.audio_path or "", sr=16000, mono=True)
        total_duration = round(len(signal) / sr, 3) if sr else 0.0

        rms = librosa.feature.rms(y=signal, frame_length=1024, hop_length=512)[0]
        frame_duration = 512 / sr if sr else 0.0
        threshold = max(float(np.percentile(rms, 60)) * 0.5, 0.02) if rms.size else 0.02
        speech_frames = rms > threshold
        total_speech = round(float(np.sum(speech_frames)) * frame_duration, 3)
        total_silence = round(max(total_duration - total_speech, 0.0), 3)

        speaker_durations: dict[str, float] = defaultdict(float)
        speaker_words: dict[str, int] = defaultdict(int)
        interruptions = 0
        overlap = 0.0
        pauses: list[float] = []
        previous: Optional[Utterance] = None

        for utterance in utterances:
            duration = max(0.0, utterance.end_sec - utterance.start_sec)
            speaker_durations[utterance.speaker_label] += duration
            speaker_words[utterance.speaker_label] += len(utterance.text.split())
            if previous:
                gap = utterance.start_sec - previous.end_sec
                if gap >= 0:
                    pauses.append(gap)
                if gap < 0 and utterance.speaker_label != previous.speaker_label:
                    interruptions += 1
                    overlap += abs(gap)
            previous = utterance

        ordered_speakers = list(speaker_durations.keys())
        agent_speaker = ordered_speakers[0] if ordered_speakers else None
        customer_speaker = ordered_speakers[1] if len(ordered_speakers) > 1 else None
        agent_speech = round(speaker_durations.get(agent_speaker, 0.0), 3)
        customer_speech = round(speaker_durations.get(customer_speaker, 0.0), 3)
        total_talk = max(agent_speech + customer_speech, 1e-6)
        sentiment_scores = [utterance.sentiment_score or 0.0 for utterance in utterances]

        metrics_payload = {
            "total_duration_sec": total_duration,
            "total_speech_sec": total_speech,
            "total_silence_sec": total_silence,
            "silence_ratio": round(total_silence / total_duration, 4) if total_duration else 0.0,
            "agent_speech_sec": agent_speech,
            "customer_speech_sec": customer_speech,
            "agent_talk_ratio": round(agent_speech / total_talk, 4),
            "customer_talk_ratio": round(customer_speech / total_talk, 4),
            "interruption_count": interruptions,
            "overlap_duration_sec": round(overlap, 3),
            "avg_pause_sec": round(sum(pauses) / len(pauses), 3) if pauses else 0.0,
            "max_pause_sec": round(max(pauses), 3) if pauses else 0.0,
            "speech_rate_agent": self._words_per_minute(speaker_words.get(agent_speaker, 0), agent_speech),
            "speech_rate_customer": self._words_per_minute(speaker_words.get(customer_speaker, 0), customer_speech),
            "filler_rate_customer": self._filler_rate(utterances, customer_speaker),
            "pitch_mean_agent": None,
            "pitch_var_agent": None,
            "pitch_mean_customer": None,
            "pitch_var_customer": None,
            "energy_mean": round(float(np.mean(rms)), 6) if rms.size else 0.0,
            "energy_var": round(float(np.var(rms)), 6) if rms.size else 0.0,
            "sentiment_avg": round(sum(sentiment_scores) / len(sentiment_scores), 4) if sentiment_scores else 0.0,
            "sentiment_final": utterances[-1].sentiment_label if utterances else "neutral",
        }

        agent_pitch = self._estimate_pitch(signal, sr, utterances, agent_speaker)
        customer_pitch = self._estimate_pitch(signal, sr, utterances, customer_speaker)
        metrics_payload["pitch_mean_agent"], metrics_payload["pitch_var_agent"] = agent_pitch
        metrics_payload["pitch_mean_customer"], metrics_payload["pitch_var_customer"] = customer_pitch

        if call.metrics:
            for key, value in metrics_payload.items():
                setattr(call.metrics, key, value)
            metrics = call.metrics
        else:
            metrics = CallMetrics(call=call, **metrics_payload)
            self.db.add(metrics)
        call.duration_sec = call.duration_sec or total_duration
        self.db.flush()
        return metrics

    @staticmethod
    def _words_per_minute(words: int, duration_sec: float) -> float:
        if duration_sec <= 0:
            return 0.0
        return round(words / (duration_sec / 60), 3)

    @staticmethod
    def _filler_rate(utterances: list[Utterance], speaker_label: Optional[str]) -> float:
        if not speaker_label:
            return 0.0
        speaker_utterances = [item for item in utterances if item.speaker_label == speaker_label]
        words = [word.strip(".,!?").lower() for item in speaker_utterances for word in item.text.split()]
        if not words:
            return 0.0
        fillers = sum(1 for word in words if word in FILLER_WORDS)
        return round(fillers / len(words), 4)

    @staticmethod
    def _estimate_pitch(
        signal: np.ndarray,
        sr: int,
        utterances: list[Utterance],
        speaker_label: Optional[str],
    ) -> Tuple[Optional[float], Optional[float]]:
        if not speaker_label:
            return None, None
        segments = []
        for utterance in utterances:
            if utterance.speaker_label != speaker_label:
                continue
            start = int(max(utterance.start_sec, 0.0) * sr)
            end = int(max(utterance.end_sec, utterance.start_sec) * sr)
            if end - start > 400:
                segments.append(signal[start:end])
        if not segments:
            return None, None
        merged = np.concatenate(segments)
        try:
            pitches = librosa.yin(merged, fmin=80, fmax=350, sr=sr)
            finite = np.array([item for item in pitches if np.isfinite(item) and not isnan(item)])
            if finite.size == 0:
                return None, None
            return round(float(np.mean(finite)), 3), round(float(np.var(finite)), 3)
        except Exception:
            return None, None

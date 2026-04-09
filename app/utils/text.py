"""Text utilities and lightweight lexical heuristics."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Optional

WORD_RE = re.compile(r"\b[\w']+\b")

POSITIVE_WORDS = {"yes", "great", "confirmed", "perfect", "thanks", "sure", "okay", "ok"}
NEGATIVE_WORDS = {"confused", "issue", "problem", "no", "can't", "cannot", "difficult", "maybe"}


def normalize_text(value: Optional[str]) -> str:
    return re.sub(r"\s+", " ", (value or "").strip()).lower()


def tokenize_words(value: Optional[str]) -> list[str]:
    return WORD_RE.findall(normalize_text(value))


def count_phrase_matches(text: str, phrases: Iterable[str]) -> int:
    normalized = normalize_text(text)
    return sum(1 for phrase in phrases if phrase in normalized)


def find_matching_tags(text: str, mapping: dict[str, list[str]]) -> list[str]:
    normalized = normalize_text(text)
    return [tag for tag, phrases in mapping.items() if any(phrase in normalized for phrase in phrases)]


def simple_sentiment(text: str) -> tuple[str, float]:
    words = tokenize_words(text)
    if not words:
        return "neutral", 0.0
    positive = sum(1 for word in words if word in POSITIVE_WORDS)
    negative = sum(1 for word in words if word in NEGATIVE_WORDS)
    score = (positive - negative) / max(len(words), 1)
    if score > 0.02:
        return "positive", round(score, 4)
    if score < -0.02:
        return "negative", round(score, 4)
    return "neutral", round(score, 4)


def safe_excerpt(texts: list[str], limit: int = 240) -> str:
    combined = " ".join(text.strip() for text in texts if text.strip())
    if len(combined) <= limit:
        return combined
    return combined[: limit - 3].rstrip() + "..."

"""Time helpers."""

from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def compact_timestamp() -> str:
    return utc_now().strftime("%Y%m%dT%H%M%SZ")

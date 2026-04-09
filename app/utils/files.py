"""Filesystem helpers."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Optional

GOOGLE_DRIVE_PATTERN = re.compile(r"^https?://(?:drive|docs)\.google\.com/", re.IGNORECASE)


def ensure_dir(path: str | Path) -> Path:
    path_obj = Path(path)
    path_obj.mkdir(parents=True, exist_ok=True)
    return path_obj


def is_google_drive_url(value: Optional[str]) -> bool:
    return bool(value and GOOGLE_DRIVE_PATTERN.match(value.strip()))


def write_json(path: str | Path, payload: Any) -> Path:
    path_obj = Path(path)
    ensure_dir(path_obj.parent)
    path_obj.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return path_obj

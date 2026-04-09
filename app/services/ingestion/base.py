"""Asset resolution interfaces."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol


@dataclass
class ResolutionResult:
    success: bool
    source_type: str
    resolved_path: Optional[str]
    normalized_source: Optional[str]
    error_code: Optional[str] = None
    error_message: Optional[str] = None


class AssetResolver(Protocol):
    def can_handle(self, asset_reference: str) -> bool:
        ...

    def resolve(self, asset_reference: str, base_dir: Optional[str] = None) -> ResolutionResult:
        ...

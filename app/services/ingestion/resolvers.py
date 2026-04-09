"""Audio asset resolvers."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.core.constants import SOURCE_GOOGLE_DRIVE, SOURCE_LOCAL, SOURCE_UNKNOWN
from app.core.config import settings
from app.services.ingestion.base import ResolutionResult
from app.utils.files import is_google_drive_url


class LocalFileResolver:
    """Resolve local file references from absolute or base-relative paths."""

    def can_handle(self, asset_reference: str) -> bool:
        return bool(asset_reference) and not is_google_drive_url(asset_reference)

    def resolve(self, asset_reference: str, base_dir: Optional[str] = None) -> ResolutionResult:
        reference = (asset_reference or "").strip()
        candidate = Path(reference)
        if not candidate.is_absolute():
            base_path = Path(base_dir or settings.default_audio_base_dir)
            candidate = base_path / reference
        candidate = candidate.expanduser().resolve()
        if not candidate.exists():
            return ResolutionResult(
                success=False,
                source_type=SOURCE_LOCAL,
                resolved_path=None,
                normalized_source=str(candidate),
                error_code="file_not_found",
                error_message=f"Local audio file not found: {candidate}",
            )
        return ResolutionResult(
            success=True,
            source_type=SOURCE_LOCAL,
            resolved_path=str(candidate),
            normalized_source=str(candidate),
        )


class GoogleDriveResolver:
    """Stub resolver for future Google Drive download support."""

    def can_handle(self, asset_reference: str) -> bool:
        return is_google_drive_url(asset_reference)

    def resolve(self, asset_reference: str, base_dir: Optional[str] = None) -> ResolutionResult:
        del base_dir
        return ResolutionResult(
            success=False,
            source_type=SOURCE_GOOGLE_DRIVE,
            resolved_path=None,
            normalized_source=asset_reference,
            error_code="not_implemented",
            error_message="Google Drive resolution is not implemented yet in V1.",
        )


class ResolverRouter:
    """Route asset references to the first resolver that can handle them."""

    def __init__(self) -> None:
        self.resolvers = [GoogleDriveResolver(), LocalFileResolver()]

    def resolve(self, asset_reference: str, base_dir: Optional[str] = None) -> ResolutionResult:
        for resolver in self.resolvers:
            if resolver.can_handle(asset_reference):
                return resolver.resolve(asset_reference, base_dir=base_dir)
        return ResolutionResult(
            success=False,
            source_type=SOURCE_UNKNOWN,
            resolved_path=None,
            normalized_source=asset_reference,
            error_code="unsupported_source",
            error_message=f"Unsupported audio reference: {asset_reference}",
        )

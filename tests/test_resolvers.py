from pathlib import Path

from app.services.ingestion.resolvers import GoogleDriveResolver, LocalFileResolver, ResolverRouter


def test_local_file_resolver_relative_path() -> None:
    resolver = LocalFileResolver()
    result = resolver.resolve("sample_call_001.wav", base_dir="sample_data/audio")
    assert result.success is True
    assert Path(result.resolved_path).exists()


def test_google_drive_resolver_stub() -> None:
    resolver = GoogleDriveResolver()
    result = resolver.resolve("https://drive.google.com/file/d/abc123/view")
    assert result.success is False
    assert result.error_code == "not_implemented"


def test_resolver_router_detects_drive() -> None:
    router = ResolverRouter()
    result = router.resolve("https://drive.google.com/file/d/abc123/view")
    assert result.source_type == "google_drive"

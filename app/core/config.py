"""Environment-backed configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    app_name: str = os.getenv("APP_NAME", "DialNexa Call Analytics V1")
    environment: str = os.getenv("ENVIRONMENT", "development")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/call_analytics.db")
    deepgram_api_key: str = os.getenv("DEEPGRAM_API_KEY", "")
    deepgram_model: str = os.getenv("DEEPGRAM_MODEL", "nova-2")
    transcription_provider: str = os.getenv("TRANSCRIPTION_PROVIDER", "deepgram")
    fixture_transcript_dir: str = os.getenv("FIXTURE_TRANSCRIPT_DIR", "sample_data/fixtures")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    groq_base_url: str = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1/chat/completions")
    enable_groq_call_analysis: bool = os.getenv("ENABLE_GROQ_CALL_ANALYSIS", "false").lower() == "true"
    reports_dir: str = os.getenv("REPORTS_DIR", "reports")
    default_audio_base_dir: str = os.getenv("DEFAULT_AUDIO_BASE_DIR", "sample_data/audio")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    request_timeout_sec: int = int(os.getenv("REQUEST_TIMEOUT_SEC", "120"))

    @property
    def sqlite_connect_args(self) -> dict[str, bool]:
        if self.database_url.startswith("sqlite"):
            return {"check_same_thread": False}
        return {}

    def ensure_directories(self) -> None:
        for raw_path in (self.reports_dir, "data", self.fixture_transcript_dir):
            Path(raw_path).mkdir(parents=True, exist_ok=True)


settings = Settings()

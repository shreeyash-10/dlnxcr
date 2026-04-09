"""Shared test fixtures."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ["DATABASE_URL"] = "sqlite:///./data/test_call_analytics.db"
os.environ["TRANSCRIPTION_PROVIDER"] = "fixture"
os.environ["FIXTURE_TRANSCRIPT_DIR"] = "sample_data/fixtures"
os.environ["REPORTS_DIR"] = "reports/test_outputs"
os.environ["DEFAULT_AUDIO_BASE_DIR"] = "sample_data/audio"

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.main import app


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def db_session():
    with SessionLocal() as db:
        yield db


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_csv_path() -> str:
    return str(Path("sample_data/metadata/sample_calls.csv"))

"""Report schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportArtifactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    report_type: str
    artifact_path: str
    created_at: datetime


class ReportGenerationResponse(BaseModel):
    campaign_id: int
    artifacts: list[ReportArtifactResponse]

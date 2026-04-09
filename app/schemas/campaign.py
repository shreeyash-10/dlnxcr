"""Campaign-related schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CampaignCreate(BaseModel):
    name: str
    client_name: str


class CampaignSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    client_name: str
    created_at: datetime


class CampaignDetail(CampaignSummary):
    call_count: int
    report_count: int
    processing_breakdown: dict[str, int]

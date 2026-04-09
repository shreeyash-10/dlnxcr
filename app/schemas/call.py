"""Call-related schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class ImportCallsRequest(BaseModel):
    csv_path: str
    audio_base_dir: Optional[str] = None


class ImportCallsResponse(BaseModel):
    campaign_id: int
    imported_count: int
    ready_count: int
    resolution_failed_count: int
    errors: list[str] = Field(default_factory=list)


class ProcessCampaignRequest(BaseModel):
    regenerate_reports: bool = True


class ProcessCampaignResponse(BaseModel):
    campaign_id: int
    processed_count: int
    failed_count: int
    skipped_count: int
    report_paths: list[str] = Field(default_factory=list)


class CallSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    external_call_id: str
    campaign_id: int
    audio_path: Optional[str]
    source_type: str
    call_timestamp: Optional[datetime]
    duration_sec: Optional[float]
    booking_outcome: Optional[str]
    attendance_outcome: Optional[str]
    processing_status: str
    error_message: Optional[str]
    summary_internal: Optional[str]
    summary_client: Optional[str]
    risk_label: Optional[str]
    created_at: datetime


class TranscriptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    call_id: int
    provider: str
    language: Optional[str]
    raw_transcript: str
    diarized_json: Optional[Any]
    provider_payload_json: Optional[Any]
    confidence: Optional[float]
    created_at: datetime


class CallMetricsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    call_id: int
    total_duration_sec: Optional[float]
    total_speech_sec: Optional[float]
    total_silence_sec: Optional[float]
    silence_ratio: Optional[float]
    agent_speech_sec: Optional[float]
    customer_speech_sec: Optional[float]
    agent_talk_ratio: Optional[float]
    customer_talk_ratio: Optional[float]
    interruption_count: Optional[int]
    overlap_duration_sec: Optional[float]
    avg_pause_sec: Optional[float]
    max_pause_sec: Optional[float]
    speech_rate_agent: Optional[float]
    speech_rate_customer: Optional[float]
    filler_rate_customer: Optional[float]
    pitch_mean_agent: Optional[float]
    pitch_var_agent: Optional[float]
    pitch_mean_customer: Optional[float]
    pitch_var_customer: Optional[float]
    energy_mean: Optional[float]
    energy_var: Optional[float]
    sentiment_avg: Optional[float]
    sentiment_final: Optional[str]
    created_at: datetime


class CallSignalsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    call_id: int
    commitment_score: Optional[float]
    attendance_risk_score: Optional[float]
    booking_quality_score: Optional[float]
    confusion_score: Optional[float]
    objection_score: Optional[float]
    booking_clarity_score: Optional[float]
    reminder_confirmed: Optional[bool]
    slot_repeated_back: Optional[bool]
    next_steps_explained: Optional[bool]
    candidate_questions_count: Optional[int]
    weak_commitment_flag: Optional[bool]
    friction_tags_json: Optional[Any]
    objection_tags_json: Optional[Any]
    risk_flags_json: Optional[Any]
    score_reasons_json: Optional[Any]
    created_at: datetime

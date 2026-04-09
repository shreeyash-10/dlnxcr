"""Call and utterance ORM models."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.core.constants import PROCESSING_PENDING, SOURCE_UNKNOWN


class Call(Base):
    __tablename__ = "calls"
    __table_args__ = (UniqueConstraint("campaign_id", "external_call_id", name="uq_campaign_external_call_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    external_call_id: Mapped[str] = mapped_column(String(255), nullable=False)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id"), nullable=False, index=True)
    agent_id: Mapped[Optional[str]] = mapped_column(String(255))
    customer_id: Mapped[Optional[str]] = mapped_column(String(255))
    audio_path: Mapped[Optional[str]] = mapped_column(String(1024))
    source_type: Mapped[str] = mapped_column(String(50), default=SOURCE_UNKNOWN, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(1024))
    call_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime)
    duration_sec: Mapped[Optional[float]] = mapped_column(Float)
    booking_outcome: Mapped[Optional[str]] = mapped_column(String(255))
    attendance_outcome: Mapped[Optional[str]] = mapped_column(String(255))
    crm_status: Mapped[Optional[str]] = mapped_column(String(255))
    processing_status: Mapped[str] = mapped_column(String(50), default=PROCESSING_PENDING, nullable=False)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    summary_internal: Mapped[Optional[str]] = mapped_column(Text)
    summary_client: Mapped[Optional[str]] = mapped_column(Text)
    risk_label: Mapped[Optional[str]] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    campaign = relationship("Campaign", back_populates="calls")
    transcript = relationship("Transcript", back_populates="call", uselist=False, cascade="all, delete-orphan")
    utterances = relationship("Utterance", back_populates="call", cascade="all, delete-orphan")
    metrics = relationship("CallMetrics", back_populates="call", uselist=False, cascade="all, delete-orphan")
    signals = relationship("CallSignals", back_populates="call", uselist=False, cascade="all, delete-orphan")
    stage_analysis = relationship("CallStageAnalysis", back_populates="call", uselist=False, cascade="all, delete-orphan")


class Utterance(Base):
    __tablename__ = "utterances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    call_id: Mapped[int] = mapped_column(ForeignKey("calls.id"), nullable=False, index=True)
    speaker_label: Mapped[str] = mapped_column(String(50), nullable=False)
    start_sec: Mapped[float] = mapped_column(Float, nullable=False)
    end_sec: Mapped[float] = mapped_column(Float, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    sentiment_label: Mapped[Optional[str]] = mapped_column(String(50))
    sentiment_score: Mapped[Optional[float]] = mapped_column(Float)
    confidence: Mapped[Optional[float]] = mapped_column(Float)

    call = relationship("Call", back_populates="utterances")

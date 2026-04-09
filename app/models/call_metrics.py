"""Call metrics ORM model."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CallMetrics(Base):
    __tablename__ = "call_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    call_id: Mapped[int] = mapped_column(ForeignKey("calls.id"), nullable=False, unique=True)
    total_duration_sec: Mapped[Optional[float]] = mapped_column(Float)
    total_speech_sec: Mapped[Optional[float]] = mapped_column(Float)
    total_silence_sec: Mapped[Optional[float]] = mapped_column(Float)
    silence_ratio: Mapped[Optional[float]] = mapped_column(Float)
    agent_speech_sec: Mapped[Optional[float]] = mapped_column(Float)
    customer_speech_sec: Mapped[Optional[float]] = mapped_column(Float)
    agent_talk_ratio: Mapped[Optional[float]] = mapped_column(Float)
    customer_talk_ratio: Mapped[Optional[float]] = mapped_column(Float)
    interruption_count: Mapped[Optional[int]] = mapped_column(Integer)
    overlap_duration_sec: Mapped[Optional[float]] = mapped_column(Float)
    avg_pause_sec: Mapped[Optional[float]] = mapped_column(Float)
    max_pause_sec: Mapped[Optional[float]] = mapped_column(Float)
    speech_rate_agent: Mapped[Optional[float]] = mapped_column(Float)
    speech_rate_customer: Mapped[Optional[float]] = mapped_column(Float)
    filler_rate_customer: Mapped[Optional[float]] = mapped_column(Float)
    pitch_mean_agent: Mapped[Optional[float]] = mapped_column(Float)
    pitch_var_agent: Mapped[Optional[float]] = mapped_column(Float)
    pitch_mean_customer: Mapped[Optional[float]] = mapped_column(Float)
    pitch_var_customer: Mapped[Optional[float]] = mapped_column(Float)
    energy_mean: Mapped[Optional[float]] = mapped_column(Float)
    energy_var: Mapped[Optional[float]] = mapped_column(Float)
    sentiment_avg: Mapped[Optional[float]] = mapped_column(Float)
    sentiment_final: Mapped[Optional[str]] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    call = relationship("Call", back_populates="metrics")

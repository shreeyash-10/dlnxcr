"""Call signals ORM model."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CallSignals(Base):
    __tablename__ = "call_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    call_id: Mapped[int] = mapped_column(ForeignKey("calls.id"), nullable=False, unique=True)
    commitment_score: Mapped[Optional[float]] = mapped_column(Float)
    attendance_risk_score: Mapped[Optional[float]] = mapped_column(Float)
    booking_quality_score: Mapped[Optional[float]] = mapped_column(Float)
    confusion_score: Mapped[Optional[float]] = mapped_column(Float)
    objection_score: Mapped[Optional[float]] = mapped_column(Float)
    booking_clarity_score: Mapped[Optional[float]] = mapped_column(Float)
    reminder_confirmed: Mapped[Optional[bool]] = mapped_column(Boolean)
    slot_repeated_back: Mapped[Optional[bool]] = mapped_column(Boolean)
    next_steps_explained: Mapped[Optional[bool]] = mapped_column(Boolean)
    candidate_questions_count: Mapped[Optional[int]] = mapped_column(Integer)
    weak_commitment_flag: Mapped[Optional[bool]] = mapped_column(Boolean)
    friction_tags_json: Mapped[Optional[Any]] = mapped_column(JSON)
    objection_tags_json: Mapped[Optional[Any]] = mapped_column(JSON)
    risk_flags_json: Mapped[Optional[Any]] = mapped_column(JSON)
    score_reasons_json: Mapped[Optional[Any]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    call = relationship("Call", back_populates="signals")

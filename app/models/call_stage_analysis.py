"""Call stage analysis ORM model."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CallStageAnalysis(Base):
    __tablename__ = "call_stage_analysis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    call_id: Mapped[int] = mapped_column(ForeignKey("calls.id"), nullable=False, unique=True)
    intro_summary: Mapped[Optional[str]] = mapped_column(Text)
    qualification_summary: Mapped[Optional[str]] = mapped_column(Text)
    booking_attempt_summary: Mapped[Optional[str]] = mapped_column(Text)
    objection_handling_summary: Mapped[Optional[str]] = mapped_column(Text)
    closing_summary: Mapped[Optional[str]] = mapped_column(Text)
    stage_json: Mapped[Optional[Any]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    call = relationship("Call", back_populates="stage_analysis")

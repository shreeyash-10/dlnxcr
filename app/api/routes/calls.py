"""Call routes."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models import Call
from app.schemas.call import CallMetricsResponse, CallSignalsResponse, CallSummary, TranscriptResponse

router = APIRouter(prefix="/calls", tags=["calls"])


def _get_call_or_404(db: Session, call_id: int) -> Call:
    call = db.get(Call, call_id)
    if not call:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Call not found")
    return call


@router.get("/{call_id}", response_model=CallSummary)
def get_call(call_id: int, db: Session = Depends(get_db)) -> Call:
    return _get_call_or_404(db, call_id)


@router.get("/{call_id}/status")
def get_call_status(call_id: int, db: Session = Depends(get_db)) -> dict[str, Optional[str]]:
    call = _get_call_or_404(db, call_id)
    return {"processing_status": call.processing_status, "error_message": call.error_message}


@router.get("/{call_id}/transcript", response_model=TranscriptResponse)
def get_call_transcript(call_id: int, db: Session = Depends(get_db)):
    call = _get_call_or_404(db, call_id)
    if not call.transcript:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transcript not found")
    return call.transcript


@router.get("/{call_id}/metrics", response_model=CallMetricsResponse)
def get_call_metrics(call_id: int, db: Session = Depends(get_db)):
    call = _get_call_or_404(db, call_id)
    if not call.metrics:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metrics not found")
    return call.metrics


@router.get("/{call_id}/signals", response_model=CallSignalsResponse)
def get_call_signals(call_id: int, db: Session = Depends(get_db)):
    call = _get_call_or_404(db, call_id)
    if not call.signals:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Signals not found")
    return call.signals

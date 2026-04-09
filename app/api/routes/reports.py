"""Report routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models import Campaign, ReportArtifact
from app.schemas.report import ReportArtifactResponse, ReportGenerationResponse

router = APIRouter(prefix="/campaigns/{campaign_id}/reports", tags=["reports"])


@router.post("", response_model=ReportGenerationResponse)
def generate_reports(campaign_id: int, db: Session = Depends(get_db)) -> ReportGenerationResponse:
    from app.services.reporting.service import ReportingService

    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    service = ReportingService(db)
    artifacts = service.generate_campaign_reports(campaign_id)
    return ReportGenerationResponse(campaign_id=campaign_id, artifacts=[ReportArtifactResponse.model_validate(item) for item in artifacts])


@router.get("", response_model=list[ReportArtifactResponse])
def list_reports(campaign_id: int, db: Session = Depends(get_db)) -> list[ReportArtifact]:
    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    artifacts = db.scalars(
        select(ReportArtifact).where(ReportArtifact.campaign_id == campaign_id).order_by(ReportArtifact.created_at.desc())
    ).all()
    return list(artifacts)

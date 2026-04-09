"""Campaign routes."""

from __future__ import annotations

from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_db
from app.models import Campaign
from app.schemas.call import ImportCallsRequest, ImportCallsResponse, ProcessCampaignRequest, ProcessCampaignResponse
from app.schemas.campaign import CampaignCreate, CampaignDetail, CampaignSummary

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


@router.post("", response_model=CampaignSummary, status_code=status.HTTP_201_CREATED)
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)) -> Campaign:
    campaign = Campaign(name=payload.name, client_name=payload.client_name)
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@router.get("", response_model=list[CampaignSummary])
def list_campaigns(db: Session = Depends(get_db)) -> list[Campaign]:
    return list(db.scalars(select(Campaign).order_by(Campaign.created_at.desc())).all())


@router.get("/{campaign_id}", response_model=CampaignDetail)
def get_campaign(campaign_id: int, db: Session = Depends(get_db)) -> CampaignDetail:
    campaign = db.scalar(
        select(Campaign)
        .options(selectinload(Campaign.calls), selectinload(Campaign.report_artifacts))
        .where(Campaign.id == campaign_id)
    )
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    breakdown = Counter(call.processing_status for call in campaign.calls)
    return CampaignDetail(
        id=campaign.id,
        name=campaign.name,
        client_name=campaign.client_name,
        created_at=campaign.created_at,
        call_count=len(campaign.calls),
        report_count=len(campaign.report_artifacts),
        processing_breakdown=dict(breakdown),
    )


@router.post("/{campaign_id}/import", response_model=ImportCallsResponse)
def import_campaign_calls(
    campaign_id: int,
    payload: ImportCallsRequest,
    db: Session = Depends(get_db),
) -> ImportCallsResponse:
    from app.services.ingestion.service import IngestionService

    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    service = IngestionService(db)
    return service.import_calls(campaign_id=campaign_id, csv_path=payload.csv_path, audio_base_dir=payload.audio_base_dir)


@router.post("/{campaign_id}/process", response_model=ProcessCampaignResponse)
def process_campaign(
    campaign_id: int,
    payload: ProcessCampaignRequest,
    db: Session = Depends(get_db),
) -> ProcessCampaignResponse:
    from app.services.pipeline import CallProcessingPipeline

    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    pipeline = CallProcessingPipeline(db)
    return pipeline.process_campaign(campaign_id=campaign_id, regenerate_reports=payload.regenerate_reports)

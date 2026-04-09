from app.models import Campaign
from app.services.ingestion.service import IngestionService


def test_csv_ingestion_creates_calls(db_session, sample_csv_path: str) -> None:
    campaign = Campaign(name="Test Campaign", client_name="Client")
    db_session.add(campaign)
    db_session.commit()
    db_session.refresh(campaign)

    result = IngestionService(db_session).import_calls(
        campaign_id=campaign.id,
        csv_path=sample_csv_path,
        audio_base_dir="sample_data/audio",
    )

    assert result.imported_count == 2
    assert result.ready_count == 2
    assert result.resolution_failed_count == 0

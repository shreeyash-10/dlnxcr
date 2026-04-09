from pathlib import Path

from app.models import Campaign
from app.services.ingestion.service import IngestionService
from app.services.pipeline import CallProcessingPipeline


def test_processing_pipeline_end_to_end(db_session, sample_csv_path: str) -> None:
    campaign = Campaign(name="Sample Campaign", client_name="DialNexa")
    db_session.add(campaign)
    db_session.commit()
    db_session.refresh(campaign)

    ingest_result = IngestionService(db_session).import_calls(
        campaign_id=campaign.id,
        csv_path=sample_csv_path,
        audio_base_dir="sample_data/audio",
    )
    assert ingest_result.ready_count == 2

    result = CallProcessingPipeline(db_session).process_campaign(campaign.id, regenerate_reports=True)
    assert result.processed_count == 2
    assert result.failed_count == 0
    assert any(path.endswith(".md") for path in result.report_paths)
    assert Path("reports/test_outputs/campaign_1/calls/call_1_metrics.json").exists()

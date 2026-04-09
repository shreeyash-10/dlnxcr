from pathlib import Path

from app.models import Call, CallMetrics, CallSignals, Campaign
from app.services.reporting.service import ReportingService


def test_report_generation_writes_artifacts(db_session) -> None:
    campaign = Campaign(name="Campaign", client_name="Client")
    call = Call(campaign=campaign, external_call_id="c1", processing_status="completed", risk_label="medium")
    db_session.add_all([campaign, call])
    db_session.flush()
    db_session.add(CallMetrics(call_id=call.id, customer_talk_ratio=0.4, agent_talk_ratio=0.6, avg_pause_sec=1.2))
    db_session.add(
        CallSignals(
            call_id=call.id,
            commitment_score=60,
            attendance_risk_score=45,
            booking_quality_score=70,
            confusion_score=10,
            objection_score=5,
            booking_clarity_score=75,
            reminder_confirmed=True,
            slot_repeated_back=True,
            next_steps_explained=True,
            weak_commitment_flag=False,
            friction_tags_json=["timing_conflict"],
            objection_tags_json=["schedule_objection"],
            risk_flags_json=[],
            score_reasons_json=["Reminder confirmed."],
        )
    )
    db_session.commit()

    artifacts = ReportingService(db_session).generate_campaign_reports(campaign.id)
    assert len(artifacts) == 5
    assert all(Path(item.artifact_path).exists() for item in artifacts)

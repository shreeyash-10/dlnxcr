from app.models import Call, CallMetrics, CallSignals, Campaign
from app.services.scoring.service import ScoringService


def test_scoring_increases_risk_for_weak_commitment(db_session) -> None:
    campaign = Campaign(name="Campaign", client_name="Client")
    call = Call(campaign=campaign, external_call_id="c2", audio_path="sample_data/audio/sample_call_002.wav")
    db_session.add_all([campaign, call])
    db_session.flush()
    db_session.add(
        CallMetrics(
            call_id=call.id,
            max_pause_sec=4.5,
            customer_talk_ratio=0.2,
        )
    )
    db_session.add(
        CallSignals(
            call_id=call.id,
            reminder_confirmed=False,
            slot_repeated_back=False,
            next_steps_explained=False,
            weak_commitment_flag=True,
            confusion_score=25,
            objection_score=30,
            booking_clarity_score=20,
            friction_tags_json=["timing_conflict"],
            objection_tags_json=["schedule_objection"],
            risk_flags_json=[],
            score_reasons_json=[],
        )
    )
    db_session.commit()

    signals = ScoringService(db_session).score(call)
    assert signals.attendance_risk_score >= 65
    assert call.risk_label == "high"
    assert signals.commitment_score < 50

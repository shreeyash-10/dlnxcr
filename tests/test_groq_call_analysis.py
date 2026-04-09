from pathlib import Path

from app.models import Call, CallMetrics, CallSignals, CallStageAnalysis, Campaign, Transcript, Utterance
from app.services.llm_analysis.service import GroqCallAnalysisService


def test_groq_prompt_generation_writes_markdown(db_session) -> None:
    campaign = Campaign(name="Campaign", client_name="Client")
    call = Call(
        campaign=campaign,
        external_call_id="groq_1",
        processing_status="completed",
        summary_internal="Internal summary",
        summary_client="Client summary",
    )
    db_session.add_all([campaign, call])
    db_session.flush()
    db_session.add(
        Transcript(
            call=call,
            provider="fixture",
            language="en",
            raw_transcript="Customer asked to move the slot because the timing did not work.",
            diarized_json=[],
            provider_payload_json={},
            confidence=0.99,
        )
    )
    db_session.add(Utterance(call_id=call.id, speaker_label="speaker_0", start_sec=0, end_sec=2, text="Would Saturday at 2PM work?", confidence=0.9))
    db_session.add(Utterance(call_id=call.id, speaker_label="speaker_1", start_sec=2, end_sec=4, text="This weekend is difficult for me.", confidence=0.9))
    db_session.add(CallMetrics(call=call, total_duration_sec=120, avg_pause_sec=1.8, max_pause_sec=4.1, silence_ratio=0.4, customer_talk_ratio=0.31))
    db_session.add(
        CallSignals(
            call=call,
            commitment_score=38,
            attendance_risk_score=72,
            booking_quality_score=45,
            confusion_score=20,
            objection_score=40,
            booking_clarity_score=35,
            reminder_confirmed=False,
            slot_repeated_back=False,
            next_steps_explained=False,
            weak_commitment_flag=True,
            friction_tags_json=["timing_conflict"],
            objection_tags_json=["schedule_objection"],
            risk_flags_json=["weak_commitment"],
            score_reasons_json=["Weak commitment language detected."],
        )
    )
    db_session.add(
        CallStageAnalysis(
            call=call,
            booking_attempt_summary="Weekend slot offered",
            objection_handling_summary="Customer resisted current weekend",
            stage_json=[],
        )
    )
    db_session.commit()

    result = GroqCallAnalysisService(db_session).generate_for_call(call.id, run_llm=False)
    prompt_path = Path(result["prompt_path"])
    assert prompt_path.exists()
    content = prompt_path.read_text(encoding="utf-8")
    assert "Groq Call Analysis Package" in content
    assert "Acoustic And Librosa Metrics" in content
    assert "schedule_objection" in content

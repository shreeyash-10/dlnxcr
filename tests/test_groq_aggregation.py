from pathlib import Path

from app.models import Call, CallMetrics, CallSignals, CallStageAnalysis, Campaign, Transcript
from app.services.llm_analysis.aggregation import CampaignGroqAggregationService
from app.utils.files import ensure_dir, write_json


def test_groq_aggregation_exports_csv_and_summary(db_session) -> None:
    campaign = Campaign(name="Campaign", client_name="Client")
    call = Call(campaign=campaign, external_call_id="agg_1", processing_status="completed", risk_label="medium")
    db_session.add_all([campaign, call])
    db_session.flush()
    db_session.add(Transcript(call=call, provider="fixture", language="en", raw_transcript="Booked for Saturday.", diarized_json=[], provider_payload_json={}, confidence=0.9))
    db_session.add(CallMetrics(call=call, silence_ratio=0.4, max_pause_sec=3.2, agent_talk_ratio=0.61, customer_talk_ratio=0.39))
    db_session.add(
        CallSignals(
            call=call,
            commitment_score=62,
            attendance_risk_score=58,
            booking_quality_score=55,
            friction_tags_json=["timing_conflict"],
            objection_tags_json=["schedule_objection"],
            risk_flags_json=["missing_reminder_confirmation"],
        )
    )
    db_session.add(CallStageAnalysis(call=call, closing_summary="Booked for Saturday at 2PM.", stage_json=[]))
    db_session.commit()

    calls_dir = ensure_dir(Path("reports/test_outputs") / f"campaign_{campaign.id}" / "calls")
    (calls_dir / f"call_{call.id}_groq_analysis.md").write_text(
        """**Call ID:** 1
**Overall Risk Label:** *medium*

## 1. Overall Assessment
Moderate risk.

## 2. Primary Problems
Missing reminder confirmation.

## 3. Non-Speech / Acoustic Issues
Long pauses.

## 4. Conversation / Funnel Issues
Weak close.

## 5. Evidence Table
Evidence.

## 6. Root Cause
Script skipped confirmation.

## 7. Recommended Fixes
Add reminder confirmation.

## 8. Final JSON Summary
```json
{"call_id": 1, "risk_level": "medium", "outcome_risk": "moderate", "primary_issue_tags": ["missing_reminder_confirmation"], "non_speech_issue_tags": ["long_pauses"], "confidence": 0.91}
```
""",
        encoding="utf-8",
    )
    write_json(
        calls_dir / f"call_{call.id}_groq_analysis.json",
        {"model": "openai/gpt-oss-120b", "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 5}}},
    )
    (calls_dir / f"call_{call.id}_groq_prompt.md").write_text("# Prompt", encoding="utf-8")

    result = CampaignGroqAggregationService(db_session).export_campaign(campaign.id)
    csv_path = Path(result["csv_path"])
    summary_path = Path(result["summary_md_path"])
    assert csv_path.exists()
    assert summary_path.exists()
    csv_content = csv_path.read_text(encoding="utf-8")
    assert "groq_primary_issue_tags" in csv_content
    assert "missing_reminder_confirmation" in csv_content

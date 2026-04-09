from app.models import Call, CallSignals, Campaign, Utterance
from app.services.signal_extraction.service import SignalExtractionService


def test_signal_extraction_detects_booking_signals(db_session) -> None:
    campaign = Campaign(name="Campaign", client_name="Client")
    call = Call(campaign=campaign, external_call_id="c1", audio_path="sample_data/audio/sample_call_001.wav")
    db_session.add_all([campaign, call])
    db_session.flush()
    db_session.add_all(
        [
            Utterance(call_id=call.id, speaker_label="speaker_0", start_sec=0, end_sec=2, text="Hello, your appointment is booked for Tuesday at 10 am. We will send a WhatsApp reminder."),
            Utterance(call_id=call.id, speaker_label="speaker_1", start_sec=2, end_sec=4, text="Okay yes Tuesday at 10 am works for me."),
        ]
    )
    db_session.commit()

    signals = SignalExtractionService(db_session).extract(call)
    assert isinstance(signals, CallSignals)
    assert signals.slot_repeated_back is True
    assert signals.reminder_confirmed is True
    assert signals.booking_clarity_score >= 60

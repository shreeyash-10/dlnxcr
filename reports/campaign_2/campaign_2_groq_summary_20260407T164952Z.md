# Campaign 2 Groq Aggregate Summary

## Coverage
- Campaign: Voice AI Assignment Retry
- Client: Crio
- Total calls in export: 28
- Completed calls summarized: 28

## Call-Wise Export
- CSV: `campaign_2_call_metrics_groq_*.csv`
- Included fields: call metadata, transcript stats, librosa metrics, deterministic scores/flags, stage summaries, Groq risk/tags, Groq token usage, and Groq section text.

## Groq Risk Overview
- Risk labels: {'high': 19, 'medium': 8, 'moderate': 1}
- Outcome risk labels: {'attendance_risk': 19, 'attendance_risk_high': 1, 'high_attendance_risk_due_to_unresolved_price_objection_and_missing_reminder_confirmation': 1, 'moderate': 2, 'booking_at_risk': 1, 'elevated': 1, 'high': 1, 'booking_at_risk_due_to_equipment_barrier_and_missing_reminder': 1, 'elevated_due_to_timing_friction': 1}
- Average Groq confidence: 0.933

## Most Common Groq Issue Tags
- Primary issue tags: {'missing_reminder_confirmation': 24, 'missing_slot_repeat_back': 17, 'long_pauses': 10, 'weak_commitment': 7, 'price_objection': 5, 'low_customer_engagement': 5, 'price_objection_unaddressed': 3, 'high_agent_talk_ratio': 3, 'price_objection_unhandled': 2, 'agent_dominance': 2}
- Non-speech issue tags: {'high_silence_ratio': 27, 'long_pauses': 7, 'long_max_pause': 7, 'no_overlap': 6, 'long_pause': 4, 'fast_speech_rate': 3, 'max_pause_exceeds_threshold': 3, 'no_overlap_or_interruption': 3, 'agent_dominant_talk': 2, 'imbalanced_talk_ratio': 2}

## Most Common Deterministic Flags
- Risk flags: {'missing_reminder_confirmation': 27, 'objections_present': 21, 'missing_slot_repeat_back': 18, 'confusion_detected': 2, 'weak_commitment': 1}
- Friction tags: {'price_objection': 21, 'timing_conflict': 1}
- Objection tags: {'price_objection': 21, 'schedule_objection': 1}

## Audio / Call Pattern Averages
- Average silence ratio: 0.5533
- Average agent talk ratio: 0.6987
- Average customer talk ratio: 0.3013
- Average max pause: 10.6114
- Average attendance risk score: 65.4464
- Average commitment score: 54.4643
- Average booking quality score: 59.4286

## Highest-Risk Calls
- Call 30 / mmsv5iqf81AfS2: risk `high`, attendance risk `91.5`, issues `weak_commitment|price_objection|missing_slot_repeat_back|missing_reminder_confirmation`
- Call 38 / mmsv5iqfXfcChr: risk `high`, attendance risk `78.5`, issues `low_agent_engagement|missing_slot_confirmation|price_objection_unhandled|long_pauses`
- Call 32 / mmsv5iqfBhhGx5: risk `high`, attendance risk `77.75`, issues `confusion|missing_slot_repeat_back|missing_reminder_confirmation|low_customer_engagement|price_objection_unaddressed`
- Call 39 / mmsv5iqfc8D1oz: risk `high`, attendance risk `77.0`, issues `one_sided_conversation|missing_slot_repeat_back|missing_reminder_confirmation|weak_commitment|long_pause_before_agreement`
- Call 31 / mmsv5iqfAQggkm: risk `high`, attendance risk `77.0`, issues `agent_talk_dominance|missing_slot_repeat_back|missing_reminder_confirmation|no_next_step_explained|excessive_silence|script_drift`

## Recommended Focus Areas
- Prioritize the top recurring Groq issue tags when revising the booking script and QA rubric.
- Use the call-wise CSV to sort by silence ratio, talk-ratio imbalance, missing reminder confirmation, and Groq risk label.
- Review calls where deterministic tags and Groq tags disagree; those are useful for improving heuristics.

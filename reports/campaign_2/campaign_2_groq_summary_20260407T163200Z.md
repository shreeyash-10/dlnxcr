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
- Risk labels: {'unknown': 27, 'medium': 1}
- Outcome risk labels: {'attendance_risk': 17, 'attendance': 3, 'high': 1, 'moderate': 3, 'attendance_risk_78.5': 1, 'booking_failure': 1, 'high_attendance_risk_due_to_unresolved_device_objection_and_missing_reminder': 1, 'attendance_risk_high': 1}
- Average Groq confidence: 0.934

## Most Common Groq Issue Tags
- Primary issue tags: {'missing_reminder_confirmation': 26, 'missing_slot_repeat_back': 17, 'long_pauses': 14, 'price_objection': 6, 'weak_commitment': 5, 'low_customer_engagement': 5, 'price_objection_unhandled': 4, 'talk_ratio_imbalance': 3, 'next_steps_not_explained': 3, 'agent_dominant_talk': 2}
- Non-speech issue tags: {'high_silence_ratio': 26, 'long_pauses': 5, 'no_overlap': 5, 'low_customer_talk_ratio': 5, 'long_max_pause': 4, 'max_pause_exceeds_threshold': 4, 'fast_speech_rate': 2, 'agent_dominant_talk': 2, 'no_overlap_but_one_sided': 2, 'excessive_filler': 2}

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
- Call 30 / mmsv5iqf81AfS2: risk `None`, attendance risk `91.5`, issues `weak_commitment|missing_slot_repeat_back|missing_reminder_confirmation|price_objection`
- Call 38 / mmsv5iqfXfcChr: risk `None`, attendance risk `78.5`, issues `missing_slot_repeat_back|missing_reminder_confirmation|next_steps_not_explained|price_objection_unhandled|long_pauses|low_agent_talk_ratio`
- Call 32 / mmsv5iqfBhhGx5: risk `None`, attendance risk `77.75`, issues `missing_slot_repeat_back|missing_reminder_confirmation|confusion_detected|high_agent_talk_ratio|fast_speech_rate|price_objection_unhandled`
- Call 31 / mmsv5iqfAQggkm: risk `None`, attendance risk `77.0`, issues `talk_ratio_imbalance|long_silences|missing_booking_confirmation|script_drift|low_customer_engagement`
- Call 39 / mmsv5iqfc8D1oz: risk `None`, attendance risk `77.0`, issues `zero_customer_talk|missing_slot_repeat_back|missing_reminder_confirmation|no_next_step_explanation|long_pauses|over_scripted_monologue`

## Recommended Focus Areas
- Prioritize the top recurring Groq issue tags when revising the booking script and QA rubric.
- Use the call-wise CSV to sort by silence ratio, talk-ratio imbalance, missing reminder confirmation, and Groq risk label.
- Review calls where deterministic tags and Groq tags disagree; those are useful for improving heuristics.

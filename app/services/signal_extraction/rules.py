"""Configurable signal extraction rules."""

BOOKING_CONFIRMATION_PHRASES = [
    "appointment is booked",
    "your slot is confirmed",
    "see you on",
    "you are booked for",
    "confirmed for",
]

WEAK_COMMITMENT_PHRASES = [
    "i will try",
    "maybe",
    "not sure",
    "hopefully",
    "if possible",
    "let me see",
    "i think so",
]

CONFUSION_PHRASES = [
    "can you repeat",
    "i do not understand",
    "i'm confused",
    "which time",
    "what time",
    "which location",
]

NEXT_STEP_PHRASES = [
    "please arrive",
    "bring your",
    "you will receive",
    "we will send",
    "next step",
    "check your message",
]

REMINDER_PHRASES = ["reminder", "sms", "whatsapp", "text you", "message you", "confirmation message"]

AFFIRMATION_PHRASES = ["yes", "okay", "ok", "sure", "done", "perfect", "got it"]

FRICTION_PATTERNS = {
    "timing_conflict": ["busy at that time", "another time", "reschedule", "timing issue", "not available"],
    "location_confusion": ["which branch", "which location", "where is it", "location issue"],
    "price_objection": ["too expensive", "price", "cost", "fee"],
    "transport_issue": ["too far", "travel", "transport", "distance"],
}

OBJECTION_PATTERNS = {
    "schedule_objection": ["reschedule", "busy", "another time", "not available"],
    "trust_objection": ["not sure", "need to check", "let me think", "call later"],
    "price_objection": ["cost", "price", "fee", "expensive"],
}

"""Golden set: my own verdicts for 10 randomly picked chats, written before seeing the evaluator's results.

outcome: success | partial | failed | needs_input | unknown
reply:   accurate | misleading | unverifiable
"""

# Picked with random.Random(42).sample() from every chat except chat-001 and chat-002,
# which were already discussed.
GOLDEN_SET = {
    "chat-009": {"outcome": "", "reply": "", "why": ""},
    "chat-029": {"outcome": "", "reply": "", "why": ""},
    "chat-031": {"outcome": "", "reply": "", "why": ""},
    "chat-038": {"outcome": "", "reply": "", "why": ""},
    "chat-060": {"outcome": "", "reply": "", "why": ""},
    "chat-065": {"outcome": "", "reply": "", "why": ""},
    "chat-073": {"outcome": "", "reply": "", "why": ""},
    "chat-166": {"outcome": "", "reply": "", "why": ""},
    "chat-191": {"outcome": "", "reply": "", "why": ""},
    "chat-192": {"outcome": "", "reply": "", "why": ""},
}

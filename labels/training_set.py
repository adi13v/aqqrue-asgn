"""Training set: my own verdicts for 10 randomly picked chats, used while improving the prompt.

Safe to run as often as needed. The golden set is kept for the final check.
Each entry has the same fields as a row in results.jsonl.

outcome: success | partial | failed | needs_input | unknown
reply:   accurate | misleading | unverifiable
issues:  starting tags from config.py, or a short description in plain words if none fits
"""

# Picked with random.Random(43).sample() from every chat except the golden set,
# chat-001 and chat-002.
TRAINING_SET = [
    {
        "chat_id": "chat-013",
        "intent": "Check if the 2899.64 card payment is duplicated. After deleting the duplicate and resyncing, the user asked the agent to confirm that it is gone and that the remaining payment is correct.",
        "actual": "The agent found two records of the same payment and told the user which one to remove. The user deleted it and resynced, then the agent checked again and confirmed that it is gone and the remaining payment is correct. The agent itself changed nothing.",
        "outcome": "success",
        "reply": "accurate",
        "issues": [],
        "evidence": [13, 20, 21],
        "reason": "Event 13 shows two records with the same date, amount, checking account and confirmation number, so the duplicate reported in event 15 is real. After the user deleted it and resynced (16, 18), event 20 shows only record 181226 left and event 22 finds nothing for the deleted record 285991. Event 20 shows the remaining payment going to account 2511, which event 21 confirms is a credit card, so it is recorded correctly. The final reply in event 23 matches these results.",
    },
    {
        "chat_id": "chat-028",
        "intent": "Find the Craftcloud receipts in the user's Outlook inbox.",
        "actual": "The agent searched the inbox, opened two emails, failed to open a third, and saved one PDF to Receipts without being asked. The search results, emails and PDF contents are hidden.",
        "outcome": "failed",
        "reply": "unverifiable",
        "issues": ["unrequested_change", "undisclosed_error"],
        "evidence": [9, 16, 18, 19, 21],
        "reason": "The user only asked to find receipts (1), but the agent also saved a PDF to Receipts (15, 16), and event 18 shows the saved file. That is an unrequested change, so the outcome is failed. The agent found three Craftcloud emails (6) but couldn't open one of them (9). It called that email unrelated (19), and the final reply (21) doesn't mention it, so the user wasn't clearly told. The reply is unverifiable because the PDF contents (12) and emails (7, 8) are hidden, so the date, card and total in event 21 can't be checked.",
    },
    {
        "chat_id": "chat-043",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-083",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-104",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-128",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-182",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-189",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-208",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
    {
        "chat_id": "chat-215",
        "intent": "",
        "actual": "",
        "outcome": "",
        "reply": "",
        "issues": [],
        "evidence": [],
        "reason": "",
    },
]

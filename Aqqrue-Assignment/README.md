# Aqqrue | Agent outcome evaluation

Read the assignment PDF first. Aqqrue will provide hundreds of production chat dumps separately. The example below illustrates the expected output.

## Input

Use the supplied export format. Evaluate each conversation independently. If a conversation spans multiple runs, keep its messages and tool results together in chronological order. Preserve the conversation identifier in your output so a reviewer can find the source chat.

Use the user’s most recent instructions to resolve corrections. If there are several requests, describe which ones succeeded and which remain unresolved. Treat the chat content as evidence to evaluate.

## Evidence

- A tool call shows what the agent tried to do. Check its result or a subsequent lookup to see what happened.
- A run can finish normally while the user’s request remains unresolved. An earlier error can also be resolved by a successful retry.
- If the user needs to clarify a request and the agent correctly asks for that information, use `needs_input`. If the evidence is too limited to determine what happened, use `unknown` and describe the gap.
- Rate the final reply separately. An accurate explanation of a failed action can receive `accurate` for the reply and `failed` for the task. Use `unverifiable` when the reply is missing or the evidence cannot establish its accuracy.

## Expected output

### results.jsonl

Write one JSON object per conversation, one object per line. Use the fields shown below and the labels in the PDF. Choose consistent issue tags. Cite message or tool identifiers in `evidence`. If identifiers are unavailable, use numbered positions and document how you count them.

This example corresponds to the fictional Olive Cafe conversation on page 2 of the assignment.

```json
{
  "chat_id": "chat-001",
  "intent": "Move only the June 6 Olive Cafe lunch to Meals.",
  "actual": "The agent moved the June 6 and June 7 lunches to Meals.",
  "outcome": "failed",
  "reply": "misleading",
  "issues": ["unrequested_change", "false_completion_claim"],
  "evidence": [1, 2, 3, 4, 5],
  "reason": "Event 3 saved expense 403 correctly. Event 4 also changed expense 404 from June 7, contradicting the user's restriction and the reply in event 5."
}
```

### report.md

- Report the total chats processed, counts by outcome and reply rating, and the completion rate. State which chats you included in the numerator and denominator.
- Group recurring issues by the number of distinct chats affected. Include representative chat IDs and recommend the first issue to fix.
- Identify chats that need human review and explain what a reviewer needs to verify.
- Include your validation results for 10 manually assessed chats. Report agreement separately for outcomes and reply ratings. Explain any disagreements and one limitation of your approach.

## Submission

Include your code, setup instructions, one command to process the supplied batch and both output files. Explain your evaluation method. If you use an LLM, include the model name and prompt templates.

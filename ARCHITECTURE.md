# Grader architecture

The grader checks how well the evaluator's verdicts match our own hand-written ones.
It tells us what to fix in the evaluator's prompt, and gives the agreement numbers for `report.md`.

Three names used in this doc:

- **Agent**: Aqqrue's assistant, the one in the chats.
- **Evaluator**: the LLM that reads a chat and writes a verdict on the agent. The model is set in `llm.py`.
- **Grader**: plain code that compares the evaluator's verdict with our label.

Status: design agreed, not built yet.

## How it works

```
labeled chat --> evaluator --> its verdict --+
                                             +--> compare --> scores
                     our label --------------+
```

Chats we haven't labeled yet are skipped.

## What is graded

| Field | Result | Formula |
|---|---|---|
| `outcome` | PASS / FAIL | exact match |
| `reply` | PASS / FAIL | exact match |
| `issues` matched | %, higher is better | tags we both picked ÷ our tags |
| `issues` extra | %, lower is better | tags only the evaluator picked ÷ the evaluator's tags |
| `evidence` matched | %, higher is better | our ids that the evaluator cited ÷ our ids |
| `evidence` extra | count | ids only the evaluator cited |
| `intent`, `actual`, `reason` | not graded | printed when `outcome` or `reply` fails |

### Issues

- Read matched and extra together. The evaluator could get 100% matched by picking every tag, and only extra would show it.
- If we have no tags, matched shows `–`. If the evaluator has no tags, extra shows `–`.
- Missed and extra tag names are printed under the chat.

### Evidence

- Extra ids don't lower the score, because citing some context is usually harmless.
- Our labels list only the must-have ids. Test for each id: "without this event, could I still prove the verdict?" If yes, leave it out.
- An id that doesn't exist in the chat is an error, and the grader prints a warning.
- A low score is a hint, not a failure. Two events can prove the same thing.

### Totals

Add up the counts across all chats first, then divide. Don't average the percentages.
The one exception is evidence extra, which is shown as an average per chat.

## Example output (made-up results)

```
chat     outcome  reply  issues matched  issues extra  evidence     extra
chat-A   PASS     PASS     –               –            67% (2/3)    +2
chat-B   FAIL     PASS     0% (0/1)        –            60% (3/5)    +4
chat-C   PASS     PASS   100% (1/1)       50% (1/2)    100% (4/4)    +0
--------------------------------------------------------------------------
TOTAL    2/3      3/3     50% (1/2)       50% (1/2)     75% (9/12)   avg +2.0
```

When a label is wrong, read the evaluator's text in this order:

1. `intent` is wrong: it misunderstood the request.
2. `actual` is wrong: it misread the tool results.
3. Both are right: it misapplied the label rules.

## Issue tags

We and the evaluator pick from the same fixed list, so comparing tags is a plain text match.

| Tag | Meaning |
|---|---|
| `wrong_answer` | gave the user an incorrect answer |
| `wrong_record` | changed the wrong record |
| `unrequested_change` | changed something the user didn't ask for |
| `false_completion_claim` | said something was done when it wasn't |
| `unresolved_tool_error` | a tool failed and the agent never fixed it |
| `other` | a problem that fits none of these, described in `other_issue` |

`other_issue` is an extra field for the evaluator's description. It is removed before writing `results.jsonl`, so the output matches the README.

### How the list grows

The list is locked during a run. We only change it between runs:

1. Run all 250 chats.
2. Collect every `other_issue` description.
3. Group the ones that mean the same thing. An LLM can suggest groups, but we approve them.
4. Turn each problem that keeps coming back into a new tag. One-offs stay as `other`.
5. Update our own labels that used `other`, if a new tag now fits.

`other` is not ranked as an issue in `report.md`, because it mixes unrelated problems.

## Two labeled sets

| Set | File | Used for |
|---|---|---|
| Training | `training_set.py` | run as often as needed while improving the prompt |
| Golden | `golden_set.py` | run once at the end, for the numbers in `report.md` |

Each set has 10 chats, so one chat is worth 10 points. Look at which chats changed, not only the score.

## Order of work

1. Label the training and golden sets by hand.
2. Run the grader on the training set, fix the prompt, and repeat.
3. Discovery run: run all 250 chats, group the `other` descriptions, and lock the final tag list.
4. Run the grader on the training set again, to check that the new tags didn't break anything.
5. Run the grader on the golden set once.
6. Final run: run all 250 chats and write `results.jsonl` and `report.md`.

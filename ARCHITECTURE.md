# Grader architecture

The grader checks how well the evaluator's verdicts match our own hand-written ones.
It tells us what to fix in the evaluator's prompt, and gives the agreement numbers for `report.md`.

Three names used in this doc:

- **Agent**: Aqqrue's assistant, the one in the chats.
- **Evaluator**: the LLM that reads a chat and writes a verdict on the agent. The model and how hard it thinks (`EFFORT`) are set in `config.py`, and its instructions are in `prompts/system_prompt.md`.
- **Grader**: code that compares the evaluator's verdict with our label. It uses an LLM for one thing only: matching issues that have different names.

**Expected** means our hand-written label. **Predicted** means the evaluator's verdict.

Run it with `uv run run_tests.py`, or `uv run run_tests.py --golden` for the golden set. It prints the scores in the terminal and links to an HTML page in `output/`,
which shows expected next to predicted for every chat. That page has client data, so it stays local.

## Files

```
config.py            every setting: model, group size, starting tags, file paths
llm.py               sends one request to the LLM
run_evaluation.py    command: evaluate every chat in a file
run_tests.py         command: grade the evaluator

evaluator/           judges chats
  evaluate.py        runs the chats in groups
  tags.py            grows the tag list and merges similar tags
  verdict.py         the verdict format
  leaderboard.py     ranks issues by the number of chats
  report.py          writes the HTML report of a full run
  report_template.html

grader/              checks verdicts against our labels
  grade.py           compares one chat and averages the totals
  match.py           matches issues by meaning
  report.py          writes the HTML report
  report_template.html

prompts/             one file per LLM task
  system_prompt.md   judge a chat
  merge_prompt.md    merge similar tags
  match_prompt.md    match issues by meaning

labels/              our hand-written verdicts
  training_set.py
  golden_set.py

data/                client chats, never committed
output/              generated files
  evaluation/        full runs, one folder per input file
  golden/            test on the golden set
  training/          test on the training set
```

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
| `issues` matched | %, higher is better | expected tags that were predicted ÷ all expected tags |
| `issues` extra | %, lower is better | predicted tags that weren't expected ÷ all predicted tags |
| `evidence` matched | %, higher is better | expected ids that were cited ÷ all expected ids |
| `evidence` extra | count | cited ids that weren't expected |
| `intent`, `actual`, `reason` | not graded | shown side by side in the HTML report |

### Issues

- Read matched and extra together. The evaluator could get 100% matched by picking every tag, and only extra would show it.
- If there are no expected tags, matched shows `–`. If there are no predicted tags, extra shows `–`.
- Expected and predicted issues are shown side by side in the HTML report.

### Evidence

- Extra ids don't lower the score, because citing some context is usually harmless.
- Our labels list only the must-have ids. Test for each id: "without this event, could I still prove the verdict?" If yes, leave it out.
- An id that doesn't exist in the chat is an error, and the HTML report shows it as "Not in this chat".
- A low score is a hint, not a failure. Two events can prove the same thing.

### Totals

- `outcome` and `reply`: chats that pass ÷ all graded chats.
- `issues` and `evidence`: the average of each chat's own number. A chat that shows `–` is left out of that average, so clean chats don't push the issues score up.

## Example output (made-up results)

```
┏━━━━━━━━┳━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━┓
┃        ┃         ┃       ┃ issues     ┃ issues    ┃ evidence   ┃ evidence ┃
┃ chat   ┃ outcome ┃ reply ┃ matched    ┃ extra     ┃ matched    ┃ extra    ┃
┡━━━━━━━━╇━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━┩
│ chat-A │ PASS    │ PASS  │ –          │ –         │ 67% (2/3)  │ +2       │
│ chat-B │ FAIL    │ PASS  │ 0% (0/1)   │ –         │ 60% (3/5)  │ +4       │
│ chat-C │ PASS    │ PASS  │ 100% (1/1) │ 50% (1/2) │ 100% (4/4) │ +0       │
├────────┼─────────┼───────┼────────────┼───────────┼────────────┼──────────┤
│ TOTAL  │ 67%     │ 100%  │ avg 50%    │ avg 50%   │ avg 76%    │ avg +2.0 │
│        │ 2/3     │ 3/3   │            │           │            │          │
└────────┴─────────┴───────┴────────────┴───────────┴────────────┴──────────┘
```

When a label is wrong, read the evaluator's text in this order:

1. `intent` is wrong: it misunderstood the request.
2. `actual` is wrong: it misread the tool results.
3. Both are right: it misapplied the label rules.

## Issue tags

Every run starts with these five tags:

| Tag | Meaning |
|---|---|
| `wrong_answer` | gave the user an incorrect answer |
| `wrong_record` | changed the wrong record |
| `unrequested_change` | changed something the user didn't ask for |
| `false_completion_claim` | said something was done when it wasn't |
| `undisclosed_error` | a tool failed and the agent didn't clearly tell the user |

### How the list grows

The list grows during the run, in `evaluator/`:

1. Chats run in groups (`GROUP_SIZE` in `config.py`). Override it for one run with `--group-size`, for example `uv run run_tests.py --group-size 1`.
2. The evaluator uses a tag from the list if one fits. If none does, it creates a new tag and gives its meaning.
3. New tags from one group are shown to the next group, so later chats can reuse them.
4. After the last chat, one LLM call finds tags that mean the same (`merge_prompt.md`). Code then renames them in every verdict. The five starting tags are never replaced. The same call explains what went wrong for each issue, covering everything merged into it. The leaderboard shows these explanations. Matching expected and predicted issues still uses the fixed meanings of the starting tags.

Each run starts again from the five tags, so an old run can't affect a new one.

For every issue, the evaluator gives the tag and `why`, one sentence on what happened in that chat. The tag's meaning is general and is shown to later chats. `why` can contain client details, so it is never shown to other chats. It is used in three places:

- the last step, where up to three examples of each tag help the LLM decide what to merge and explain each issue
- matching expected and predicted issues by meaning
- the HTML report

`results.jsonl` must contain only the tags, so the output matches the README. `why` and `new_tags`, the field with the meanings of new tags, are left out.

Two limits:

- Early chats see a shorter list, so they may miss a problem that a later tag would have reminded the evaluator about.
- The last step can only merge tags. It can't split a tag that is too broad, so the prompt says to create a new tag instead of stretching an old one.

### How expected and predicted issues are matched

In a label, an issue is either one of the five starting tags or a short description in plain words, like `guessed the date instead of asking`.

1. The same tag on both sides is a match.
2. If issues are left on both sides, an LLM pairs the ones that mean the same (`match_prompt.md`). It sees `why` for the predicted issues and `reason` from the label. The HTML report shows these as "Same meaning as".
3. Two starting tags never match each other, because they name different mistakes.

## Two labeled sets

| Set | File | Used for |
|---|---|---|
| Training | `labels/training_set.py` | run as often as needed while improving the prompt |
| Golden | `labels/golden_set.py` | the numbers in `report.md` |

The training set has 25 chats and the golden set has 10, so one chat moves a score by 4 or 10 points. Look at which chats changed, not only the score.

## Order of work

1. Label the training and golden sets.
2. Run the grader on the training set, fix the prompt, and repeat.
3. Run the grader on the golden set (`uv run run_tests.py --golden`).
4. Final run: run all 250 chats and write `results.jsonl` and `report.md`.

## The final run

```
uv run run_evaluation.py data/Test-Chats.jsonl
```

It evaluates every chat in the file, merges similar tags and writes its files to a folder named after the input file, here `output/evaluation/Test-Chats/`:

- `results.jsonl`: one verdict per chat, with the fields from the README. The evaluator sometimes cites a record's id as an event id, so the code removes any `evidence` id that isn't an event in the chat.
- `report.html`: the totals, the issues and the chats that need human review. A chat needs review if its outcome is `unknown` or its reply is `unverifiable`. What evidence is missing comes from the evaluator's `reason`, without another LLM call.

Each verdict is saved in `detailed_results_<code>.jsonl` in the same folder after its group finishes, as the evaluator wrote it. It has two fields that `results.jsonl` doesn't: why each issue was tagged, and the meaning of new tags. Running the same command again reuses the saved verdicts, so it only evaluates what is missing. Saved verdicts are not reused if the chats, prompt, starting tags, verdict format, model or effort changed. Use `--fresh` to evaluate every chat again.

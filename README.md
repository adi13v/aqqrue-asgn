# Aqqrue agent evaluator

Reads chats between users and Aqqrue's accounting agent, and gives each one a verdict: what the user wanted, what the agent did, whether it worked and whether its final reply was accurate.

Each chat is evaluated by Claude Haiku 5.5 (`claude-haiku-5-5`) at medium effort. Its instructions are in `prompts/system_prompt.md`, and `ARCHITECTURE.md` explains the method.

## Results

The full run on all 250 chats:

- **Report:** `report.md`
- **Verdicts:** `output/evaluation/Test-Chats/results.jsonl`, one per chat

Others:

- **Detailed verdicts:** `output/evaluation/Test-Chats/detailed_results_9f25c6d1d5.jsonl`, the same verdicts with why each issue was tagged
- **HTML report:** `output/evaluation/Test-Chats/report.html`, with every issue and the chats it was found in
- **Golden set:** `labels/golden_set.py`, the manually labelled list of 10 chats used to check the evaluator

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs Python and the packages on the first run.
2. Copy `.env.example` to `.env` and fill in the key for the provider you use:

   ```
   cp .env.example .env
   ```

3. Put the chats in `data/Test-Chats.jsonl`, one chat per line. They are client records, so git ignores this folder.

## Scripts

### Evaluate all chats

```
uv run run_evaluation.py data/Test-Chats.jsonl
```

Writes three files to `output/evaluation/Test-Chats/`, a folder named after the input file:

- `results.jsonl`: one verdict per chat.
- `detailed_results_<code>.jsonl`: the same verdicts, with why each issue was tagged.
- `report.html`: the completion rate, the counts by outcome and reply, the issues ranked by number of chats, and the chats that need human review.

To evaluate another batch, pass its path instead. It gets its own folder. The paths are printed at the end of the run.

If it stops halfway, run the same command again and it continues where it stopped.

| Option | What it does |
|---|---|
| `--group-size N` | Chats that run at the same time. The default is 3. |
| `--fresh` | Evaluates every chat again, without the saved verdicts. |

### Test the evaluator on manually curated labels

```
uv run run_tests.py --golden
```

Evaluates 10 chats and compares the evaluator's verdicts with manually curated labels (`labels/golden_set.py`). It prints the scores and the most common issues, and writes the details of every chat to `output/golden/report.html`.

It also takes `--group-size N`.

## More

- `ARCHITECTURE.md` explains how the evaluator and its tests work.
- `prompts/` has the prompts.
- `config.py` has the settings, including the model.
- `uv run run_tests.py` runs the same test on the training set, the chats used while improving the prompt.

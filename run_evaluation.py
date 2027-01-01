"""Evaluate every chat in a file.

Each input file gets its own folder in output/evaluation/, with the verdicts (results.jsonl), the same
verdicts with more detail (detailed_results_<code>.jsonl) and a page with the totals (report.html).

Run with: uv run run_evaluation.py data/Test-Chats.jsonl
If it stops halfway, run the same command again and it continues where it stopped.
Evaluate every chat again: add --fresh
"""

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

from config import EFFORT, EVALUATION, GROUP_SIZE, MODEL, STARTING_TAGS
from evaluator.evaluate import SYSTEM_PROMPT, evaluate_chats
from evaluator.leaderboard import rank_issues
from evaluator.report import write_report
from evaluator.verdict import Verdict

FIELDS = ("chat_id", "intent", "actual", "outcome", "reply", "issues", "evidence", "reason")


def load_chats(path):
    """Read one chat per line. Stop if a line can't be used, so that no chat is skipped silently."""
    chats = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if not line.strip():
            continue
        try:
            chat = json.loads(line)
            chat_id, _ = chat["chat_id"], chat["events"]
        except (ValueError, KeyError, TypeError):
            raise SystemExit(f"{path.name} line {number}: expected a JSON object with chat_id and events")
        if chat_id in chats:
            raise SystemExit(f"{path.name} line {number}: {chat_id} is in the file twice")
        chats[chat_id] = chat
    if not chats:
        raise SystemExit(f"{path.name} has no chats")
    return chats


def get_folder(path):
    return EVALUATION / path.stem  # data/Test-Chats.jsonl -> output/evaluation/Test-Chats


def get_saved_path(path):
    """Saved verdicts are reused only for the same chats, prompt, tags, output format, model and effort."""
    parts = (path.read_text(encoding="utf-8"), SYSTEM_PROMPT, json.dumps(STARTING_TAGS),
             json.dumps(Verdict.model_json_schema()), MODEL, EFFORT)
    return get_folder(path) / f"detailed_results_{hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:10]}.jsonl"


def load_saved(path):
    saved = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").split("\n"):
            try:
                verdict = Verdict.model_validate_json(line)
            except ValueError:
                continue  # an empty line, or one cut off when the run stopped
            saved[verdict.chat_id] = verdict
    return saved


def not_evaluated(chat_id, error):
    """Every chat gets a row, also when the evaluator couldn't process it."""
    return Verdict(chat_id=chat_id, intent="", actual="", evidence=[], issues=[], new_tags=[],
                   reason=f"The evaluator could not process this chat ({type(error).__name__}).",
                   outcome="unknown", reply="unverifiable")


def write_results(path, verdicts):
    """One line per chat, with the fields from the assignment's README."""
    with path.open("w", encoding="utf-8") as file:
        for verdict in verdicts:
            row = {**verdict.model_dump(), "issues": verdict.tags}
            file.write(json.dumps({field: row[field] for field in FIELDS}, ensure_ascii=False) + "\n")


def read_options():
    parser = argparse.ArgumentParser(description="Evaluate every chat in a file.")
    parser.add_argument("chats", type=Path, help="a file with one chat per line, as JSON")
    parser.add_argument("--group-size", type=int, default=GROUP_SIZE, metavar="N",
                        help="chats that run at the same time, before their new tags are shared (default: %(default)s)")
    parser.add_argument("--fresh", action="store_true", help="evaluate every chat again, without the saved verdicts")
    options = parser.parse_args()
    if options.group_size < 1:
        parser.error("--group-size must be 1 or more")
    if not options.chats.is_file():
        parser.error(f"{options.chats} is not a file")
    return options


def main():
    options = read_options()
    chats = load_chats(options.chats)
    folder = get_folder(options.chats)
    folder.mkdir(parents=True, exist_ok=True)
    results_path, report_path = folder / "results.jsonl", folder / "report.html"
    saved_path = get_saved_path(options.chats)
    if options.fresh:
        saved_path.unlink(missing_ok=True)
    saved = load_saved(saved_path)
    print(f"{len(chats)} chats, {len(saved)} already evaluated")

    with saved_path.open("a", encoding="utf-8") as file:
        def save(verdict):
            file.write("\n" + verdict.model_dump_json())  # starts a new line, in case the last one was cut off
            file.flush()

        results, tags = evaluate_chats(list(chats.values()), options.group_size, saved, save)

    errors = {chat_id: result for chat_id, result in zip(chats, results) if isinstance(result, Exception)}
    if len(errors) == len(chats):
        raise SystemExit(f"No chat could be evaluated. First error: {next(iter(errors.values()))}")
    verdicts = {chat_id: not_evaluated(chat_id, result) if chat_id in errors else result
                for chat_id, result in zip(chats, results)}
    write_results(results_path, verdicts.values())
    evaluated = datetime.fromtimestamp(saved_path.stat().st_mtime)  # when the last verdict was saved
    write_report(report_path, verdicts, rank_issues(verdicts, tags), MODEL, evaluated)
    if errors:
        print(f"\n{len(errors)} chats could not be evaluated: {', '.join(errors)}\n"
              "Run the same command again to retry only those.")
    print(f"\nInput:            {options.chats.resolve()}\n"
          f"Results:          {results_path}\n"
          f"Detailed results: {saved_path}\n"
          f"Report:           {report_path.as_uri()}")


if __name__ == "__main__":
    main()

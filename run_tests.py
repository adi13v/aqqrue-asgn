# /// script
# requires-python = ">=3.10"
# dependencies = ["openai>=3.76", "pydantic>=2.14", "python-dotenv>=1.2"]
# ///
"""Grader: compare the evaluator's verdicts with our labels in training_set.py.

Run with: uv run run_tests.py
Prints the table and writes the details to grader_report.html.
The formulas are explained in ARCHITECTURE.md.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from html_report import write_report
from llm import MODEL, Verdict, get_verdict
from training_set import TRAINING_SET

CHATS_FILE = Path(__file__).with_name("Test-Chats.jsonl")
REPORT_FILE = Path(__file__).with_name("grader_report.html")  # has client data, keep local
HEADERS = ("chat", "outcome", "reply", "issues matched", "issues extra", "evidence", "extra")
ROW = "{:<9} {:<8} {:<6} {:<15} {:<13} {:<13} {}"


def load_chats(chat_ids):
    with CHATS_FILE.open() as file:
        chats = (json.loads(line) for line in file)
        return {chat["chat_id"]: chat for chat in chats if chat["chat_id"] in chat_ids}


def check_label(label, chat):
    """Stop on typos in our own label before paying for any calls."""
    Verdict.model_validate({**label, "other_issue": ""})
    unknown = set(label["evidence"]) - event_ids(chat)
    if unknown:
        raise ValueError(f"{label['chat_id']}: no such event ids: {sorted(unknown)}")


def event_ids(chat):
    return {event["id"] for event in chat["events"]}


def evaluate(chat):
    """Return a Verdict, or the error if the call failed."""
    try:
        return get_verdict(json.dumps(chat, ensure_ascii=False))
    except Exception as error:
        return error


def grade(label, verdict, chat):
    our_tags, their_tags = set(label["issues"]), set(verdict.issues)
    our_ids, their_ids = set(label["evidence"]), set(verdict.evidence)
    return {
        "outcome": label["outcome"] == verdict.outcome,
        "reply": label["reply"] == verdict.reply,
        "our_tags": len(our_tags),
        "their_tags": len(their_tags),
        "matched_tags": len(our_tags & their_tags),
        "missed_tags": sorted(our_tags - their_tags),
        "extra_tags": sorted(their_tags - our_tags),
        "our_ids": len(our_ids),
        "matched_ids": len(our_ids & their_ids),
        "missed_ids": sorted(our_ids - their_ids),
        "extra_ids": len(their_ids - our_ids),
        "made_up_ids": sorted(their_ids - event_ids(chat)),
    }


def percent(top, bottom):
    return f"{top / bottom:.0%} ({top}/{bottom})" if bottom else "–"


def row_cells(chat_id, g):
    return [
        chat_id,
        "PASS" if g["outcome"] else "FAIL",
        "PASS" if g["reply"] else "FAIL",
        percent(g["matched_tags"], g["our_tags"]),
        percent(len(g["extra_tags"]), g["their_tags"]),
        percent(g["matched_ids"], g["our_ids"]),
        f"+{g['extra_ids']}",
    ]


def average(values):
    """Average the chats that have a value. Chats showing – are left out."""
    values = [value for value in values if value is not None]
    return {"value": sum(values) / len(values) if values else None, "chats": len(values)}


def get_totals(grades):
    def ratio(top, bottom):
        return top / bottom if bottom else None

    return {
        "outcome": average([float(g["outcome"]) for g in grades]),
        "reply": average([float(g["reply"]) for g in grades]),
        "issues matched": average([ratio(g["matched_tags"], g["our_tags"]) for g in grades]),
        "issues extra": average([ratio(len(g["extra_tags"]), g["their_tags"]) for g in grades]),
        "evidence matched": average([ratio(g["matched_ids"], g["our_ids"]) for g in grades]),
        "evidence extra": average([g["extra_ids"] for g in grades]),
    }


def print_totals(totals):
    texts = []
    for name, total in totals.items():
        value, chats = total["value"], total["chats"]
        if value is None:
            texts.append(f"{name} –")
        elif name in ("outcome", "reply"):
            texts.append(f"{name} {value:.0%} ({round(value * chats)}/{chats})")
        elif name == "evidence extra":
            texts.append(f"{name} avg +{value:.1f}")
        else:
            texts.append(f"{name} avg {value:.0%}")
    print("-" * 80)
    for i in range(0, len(texts), 2):
        print(f"{'TOTAL' if i == 0 else '':<9} {'    '.join(texts[i : i + 2])}")


def main():
    labels = [label for label in TRAINING_SET if label["outcome"] and label["reply"]]
    skipped = len(TRAINING_SET) - len(labels)
    print(f"{len(labels)} labeled chats, {skipped} skipped (no label yet)\n")
    if not labels:
        return

    chats = load_chats({label["chat_id"] for label in labels})
    for label in labels:
        check_label(label, chats[label["chat_id"]])
    with ThreadPoolExecutor(max_workers=5) as pool:
        verdicts = list(pool.map(evaluate, [chats[label["chat_id"]] for label in labels]))

    results = []
    for label, verdict in zip(labels, verdicts):
        chat_id = label["chat_id"]
        if isinstance(verdict, Exception):
            g, cells = None, [chat_id, "ERROR", "–", "–", "–", "–", "not counted"]
        else:
            g = grade(label, verdict, chats[chat_id])
            cells = row_cells(chat_id, g)
        results.append({"label": label, "verdict": verdict, "grade": g, "cells": cells})
    totals = get_totals([r["grade"] for r in results if r["grade"]])

    print(ROW.format(*HEADERS))
    for result in results:
        print(ROW.format(*result["cells"]))
    print_totals(totals)
    write_report(REPORT_FILE, results, totals, skipped, MODEL)
    print(f"\nDetails: {REPORT_FILE.as_uri()}")


if __name__ == "__main__":
    main()

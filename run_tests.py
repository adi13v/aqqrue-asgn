"""Grade the evaluator: compare its verdicts with our labels in labels/training_set.py.

Run with: uv run run_tests.py
Run one chat at a time: uv run run_tests.py --group-size 1
Prints the table and the issue leaderboard, and writes the details to output/grader_report.html.
"""

import argparse
import json

from config import CHATS_FILE, GRADER_REPORT, GROUP_SIZE, MODEL
from evaluator.evaluate import evaluate_chats
from evaluator.leaderboard import rank_issues
from grader.grade import check_label, get_totals, grade
from grader.match import match_by_meaning
from grader.report import write_report
from labels.training_set import TRAINING_SET

HEADERS = ("chat", "outcome", "reply", "issues matched", "issues extra", "evidence", "extra")
ROW = "{:<9} {:<8} {:<6} {:<15} {:<13} {:<13} {}"


def load_chats(chat_ids):
    with CHATS_FILE.open() as file:
        chats = (json.loads(line) for line in file)
        return {chat["chat_id"]: chat for chat in chats if chat["chat_id"] in chat_ids}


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


def print_leaderboard(issues):
    print("\nIssue leaderboard (predicted issues, most chats first)")
    if not issues:
        print("No issues predicted")
        return
    width = max(len(row["tag"]) for row in issues)
    print(f"{'#':<3} {'issue':<{width}}  chats  failed  found in")
    for row in issues:
        found_in = ", ".join(chat_id.removeprefix("chat-") for chat_id in row["chats"])
        print(f"{row['rank']:<3} {row['tag']:<{width}}  {len(row['chats']):<5}  {row['failed']:<6}  {found_in}")


def read_options():
    parser = argparse.ArgumentParser(description="Compare the evaluator's verdicts with our labels.")
    parser.add_argument("--group-size", type=int, default=GROUP_SIZE, metavar="N",
                        help="chats that run at the same time, before their new tags are shared (default: %(default)s)")
    options = parser.parse_args()
    if options.group_size < 1:
        parser.error("--group-size must be 1 or more")
    return options


def main():
    options = read_options()
    labels = [label for label in TRAINING_SET if label["outcome"] and label["reply"]]
    skipped = len(TRAINING_SET) - len(labels)
    print(f"{len(labels)} labeled chats, {skipped} skipped (no label yet)\n")
    if not labels:
        return

    chats = load_chats({label["chat_id"] for label in labels})
    for label in labels:
        check_label(label, chats[label["chat_id"]])
    verdicts, tags = evaluate_chats([chats[label["chat_id"]] for label in labels], options.group_size)

    print("Comparing with the labels\n", flush=True)
    results = []
    for label, verdict in zip(labels, verdicts):
        chat_id = label["chat_id"]
        if not isinstance(verdict, Exception):
            try:
                same_meaning = match_by_meaning(label, verdict, tags)
            except Exception as error:
                verdict = error
        if isinstance(verdict, Exception):
            g, cells = None, [chat_id, "ERROR", "–", "–", "–", "–", "not counted"]
        else:
            g = grade(label, verdict, chats[chat_id], tags, same_meaning)
            cells = row_cells(chat_id, g)
        results.append({"label": label, "verdict": verdict, "grade": g, "cells": cells})
    graded = [r for r in results if r["grade"]]
    totals = get_totals([r["grade"] for r in graded])
    issues = rank_issues({r["label"]["chat_id"]: r["verdict"] for r in graded}, tags)

    print(ROW.format(*HEADERS))
    for result in results:
        print(ROW.format(*result["cells"]))
    print_totals(totals)
    print_leaderboard(issues)
    write_report(GRADER_REPORT, results, totals, issues, skipped, MODEL)
    print(f"\nDetails: {GRADER_REPORT.as_uri()}")


if __name__ == "__main__":
    main()

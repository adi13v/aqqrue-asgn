"""Grade the evaluator: compare its verdicts with our labels in labels/training_set.py.

Run with: uv run run_tests.py
Run one chat at a time: uv run run_tests.py --group-size 1
Prints the table and the issue leaderboard, and writes the details to output/grader_report.html.
"""

import argparse
import json

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from config import CHATS_FILE, GRADER_REPORT, GROUP_SIZE, MODEL
from evaluator.evaluate import evaluate_chats
from evaluator.leaderboard import rank_issues
from grader.grade import check_label, get_totals, grade
from grader.match import match_by_meaning
from grader.report import write_report
from labels.training_set import TRAINING_SET

HEADERS = ("chat", "outcome", "reply", "issues\nmatched", "issues\nextra", "evidence\nmatched", "evidence\nextra")
COLORS = {"PASS": "green", "FAIL": "red", "ERROR": "red"}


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


def total_cells(totals):
    cells = ["TOTAL"]
    for name, total in totals.items():
        value, chats = total["value"], total["chats"]
        if value is None:
            cells.append("–")
        elif name in ("outcome", "reply"):
            cells.append(f"{value:.0%}\n{round(value * chats)}/{chats}")
        elif name == "evidence extra":
            cells.append(f"avg +{value:.1f}")
        else:
            cells.append(f"avg {value:.0%}")
    return cells


def print_results(results, totals):
    table = Table(*HEADERS)
    for result in results:
        table.add_row(*(f"[{COLORS[cell]}]{cell}[/]" if cell in COLORS else cell for cell in result["cells"]))
    table.add_section()
    table.add_row(*total_cells(totals), style="bold")
    Console().print(table)


def print_leaderboard(issues):
    print("\nIssue leaderboard (predicted issues, most chats first)")
    if not issues:
        print("No issues predicted")
        return
    table = Table("#", "issue", "chats", "failed", "found in", show_lines=True)
    for row in issues:
        found_in = ", ".join(chat_id.removeprefix("chat-") for chat_id in row["chats"])
        issue = f"[bold]{row['tag']}[/]\n{escape(row['meaning'])}"
        table.add_row(str(row["rank"]), issue, str(len(row["chats"])), str(row["failed"]), found_in)
    Console().print(table)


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

    print_results(results, totals)
    print_leaderboard(issues)
    write_report(GRADER_REPORT, results, totals, issues, skipped, MODEL)
    print(f"\nDetails: {GRADER_REPORT.as_uri()}")


if __name__ == "__main__":
    main()

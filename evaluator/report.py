"""Write a run's totals, issues and chats to review to one HTML page. The layout is in report_template.html."""

import re
from collections import Counter
from html import escape
from pathlib import Path
from string import Template

TEMPLATE = Template(Path(__file__).with_name("report_template.html").read_text(encoding="utf-8"))
OUTCOMES = ("success", "partial", "failed", "needs_input", "unknown")
REPLIES = ("accurate", "misleading", "unverifiable")

# Words the evaluator uses in its reason when it couldn't see or check something.
MISSING = re.compile(
    r"hidden|omitted|no visible|not (?:visible|shown)|isn't shown|unverifi|unconfirmed"
    r"|(?:cannot|can't|could not|couldn't) (?:be )?(?:fully )?(?:check|verif|confirm|settle)", re.IGNORECASE)


def missing_evidence(reason):
    """The sentences in the reason that say what couldn't be checked, or the whole reason if they say too little."""
    # Don't split after short forms like "Dr." or "Inc."
    sentences = re.split(r"(?<=[.!?])(?<![A-Z][a-z]\.)(?<![A-Z][a-z]{2}\.)\s+(?=[A-Z])", reason)
    sentences = [s for s in sentences if MISSING.search(s)]
    text = " ".join(sentences)
    return text if len(text) >= 100 else reason


def counts(title, names, values):
    total, found, rows = len(values), Counter(values), ""
    for name in names:
        share = f"{found[name] / total:.0%}"
        rows += (f'<div class="count"><span>{name}</span><span class="bar"><i style="width:{share}"></i></span>'
                 f'<b>{found[name]}</b><span class="soft">{share}</span></div>')
    return f'<div class="score"><h2>{title}</h2>{rows}</div>'


def scores(verdicts):
    outcomes = [verdict.outcome for verdict in verdicts.values()]
    done, total = outcomes.count("success"), len(outcomes)
    return (f'<div class="score"><h2>Completion rate</h2><div class="number">{done / total:.0%}</div>'
            f'<div>{done} of {total} chats</div>'
            f"<p>Chats with the outcome success, divided by all chats evaluated.</p></div>"
            + counts("Outcome", OUTCOMES, outcomes)
            + counts("Reply", REPLIES, [verdict.reply for verdict in verdicts.values()]))


def issue_rows(issues, verdicts):
    html = '<div class="row issue head"><span>#</span><span>Issue</span><span>Chats</span><span>Found in</span></div>'
    for row in issues:
        meaning = row["meaning"][:1].upper() + row["meaning"][1:]
        found_in = ", ".join(f'<span class="id">{escape(chat_id)}</span>' for chat_id in row["chats"])
        why = ""
        for chat_id in row["chats"]:
            texts = " ".join(issue.why for issue in verdicts[chat_id].issues if issue.tag == row["tag"])
            why += f"<dt>{escape(chat_id)}</dt><dd>{escape(texts)}</dd>"
        html += (f'<div class="row issue"><span class="soft">{row["rank"]}</span>'
                 f'<div class="name">{escape(row["tag"])}<small>{escape(meaning)}</small></div>'
                 f'<span data-name="Chats">{len(row["chats"])}</span><span>{found_in}</span>'
                 f"<details><summary>What happened in each chat</summary><dl>{why}</dl></details></div>")
    return html


def review_group(title, verdicts):
    if not verdicts:
        return ""
    rows = "".join(
        f'<div class="row review"><span class="name">{escape(chat_id)}</span><span>{verdict.outcome}</span>'
        f"<span>{verdict.reply}</span><span>{escape(missing_evidence(verdict.reason))}</span></div>"
        for chat_id, verdict in verdicts.items())
    return (f'<h3>{title} ({len(verdicts)})</h3><div class="sheet"><div class="row review head"><span>Chat</span>'
            f"<span>Outcome</span><span>Reply</span><span>What evidence is missing</span></div>{rows}</div>")


def write_report(path, verdicts, issues, model, evaluated):
    """verdicts is {chat id: Verdict} after the tags are merged, and issues comes from rank_issues."""
    unknown = {chat_id: v for chat_id, v in verdicts.items() if v.outcome == "unknown"}
    unverifiable = {chat_id: v for chat_id, v in verdicts.items()
                    if v.reply == "unverifiable" and chat_id not in unknown}
    with_issue = sum(bool(verdict.issues) for verdict in verdicts.values())
    facts = {"Total chats": str(len(verdicts)), "Model": model, "Evaluated": evaluated.strftime("%d %b %Y, %H:%M")}
    page = TEMPLATE.substitute(
        about="".join(f"<span>{name}: {escape(text)}</span>" for name, text in facts.items()),
        scores=scores(verdicts),
        issues_lead=f"{with_issue} of {len(verdicts)} chats have at least one issue. Ranked by the number of chats, "
                    "and a chat can have more than one.",
        issues=issue_rows(issues, verdicts) if issues else '<div class="row head">No issues found.</div>',
        review_lead=f"{len(unknown) + len(unverifiable)} of {len(verdicts)} chats. The visible steps don't settle the "
                    "outcome, or don't confirm the final reply. Numbers in the text are event ids.",
        review=review_group("Outcome unknown", unknown) + review_group("Reply can't be checked", unverifiable),
    )
    path.write_text(page, encoding="utf-8")

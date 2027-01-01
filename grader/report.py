"""Write the grader's results to one HTML page. The layout, filters and styling are in report_template.html."""

from collections import Counter
from datetime import datetime
from html import escape
from pathlib import Path
from string import Template

TEMPLATE = Template(Path(__file__).with_name("report_template.html").read_text(encoding="utf-8"))

# What each (i) button explains: top of the fraction, bottom of the fraction, how to read it.
FORMULAS = {
    "outcome": ("chats where predicted = expected", "all graded chats", "Higher is better."),
    "reply": ("chats where predicted = expected", "all graded chats", "Higher is better."),
    "issues matched": ("expected tags that were predicted", "all expected tags",
                       "Higher is better. Chats with no expected tags are excluded."),
    "issues extra": ("predicted tags that weren't expected", "all predicted tags",
                     "Lower is better. Chats with no predicted tags are excluded."),
    "evidence matched": ("expected event ids that were cited", "all expected event ids", "Higher is better."),
    "evidence extra": ("cited event ids that weren't expected", "", "For information only. Not penalized."),
}


def mark(ok):
    return f'<span class="mark {"good" if ok else "bad"}">{"✓" if ok else "✗"}</span>'


def number(name, total):
    if total["value"] is None:
        return "–"
    return f"+{total['value']:.1f}" if name == "evidence extra" else f"{total['value']:.0%}"


def passed(total):
    return round((total["value"] or 0) * total["chats"])


def scoreboard(totals):
    def info(name):
        box = name.replace(" ", "-")
        return (f'<button class="info" data-formula="{box}" aria-describedby="{box}" '
                f'aria-label="How {name} is calculated">i</button>')

    def single(name):
        total = totals[name]
        return (f'<div class="score"><h2 class="caption">{name.capitalize()} {info(name)}</h2>'
                f'<div class="number">{number(name, total)}</div>'
                f'<div class="soft">{passed(total)} of {total["chats"]} chats</div></div>')

    def double(name):
        halves = ""
        for kind, size in (("matched", ""), ("extra", " second")):
            full = f"{name} {kind}"
            halves += (f'<div><div class="number{size}">{number(full, totals[full])}</div>'
                       f'<div class="caption soft">avg {kind} {info(full)}</div></div>')
        return f'<div class="score"><h2>{name.capitalize()}</h2><div class="pair">{halves}</div></div>'

    return single("outcome") + single("reply") + double("issues") + double("evidence")


def formula_boxes(totals):
    def fraction(top, bottom):
        return f'<div class="fraction"><span>{top}</span><span>{bottom}</span></div>'

    html = ""
    for name, (top, bottom, note) in FORMULAS.items():
        total = totals[name]
        result = f"<strong>{number(name, total)}</strong>"
        if name in ("outcome", "reply"):
            steps = f'<div class="sum">{fraction(top, bottom)}<b>=</b>{fraction(passed(total), total["chats"])}<b>=</b>{result}</div>'
        else:
            each = fraction(top, bottom) if bottom else f"<span>number of {top}</span>"
            steps = (f'<div class="step"><b>Each chat</b>{each}</div>'
                     f'<div class="step"><b>Total</b><span>average across chats = {result}</span></div>')
        html += f'<div popover="manual" class="formula" id="{name.replace(" ", "-")}"><h3>{name.capitalize()}</h3>{steps}<p>{note}</p></div>'
    return html


def leaderboard(issues):
    """The predicted issues, most chats first. Clicking a chat opens it in the list below."""
    html = ""
    for row in issues:
        chats = "".join(f'<button class="text" data-open="{escape(chat_id)}">{escape(chat_id)}</button>' for chat_id in row["chats"])
        html += (f'<div class="rank"><span class="soft">{row["rank"]}</span>'
                 f'<div class="issue">{escape(row["tag"])}<small>{escape(row["meaning"])}</small></div>'
                 f'<span data-name="Chats">{len(row["chats"])}</span><span data-name="Outcome failed">{row["failed"]}</span>'
                 f'<div class="found">{chats}</div></div>')
    return html or '<div class="nothing">No issues predicted.</div>'


def wrong_fields(g):
    """The fields where predicted and expected differ, used by the filters."""
    if g is None:
        return ["error"]
    checks = {
        "outcome": g["outcome"],
        "reply": g["reply"],
        "issues": not (g["missed_tags"] or g["extra_tags"]),
        "evidence": not (g["missed_ids"] or g["made_up_ids"]),
    }
    return [name for name, ok in checks.items() if not ok] or ["none"]


def filter_chips(results):
    counts = Counter(name for r in results for name in wrong_fields(r["grade"]))
    names = {"outcome": "Outcome", "reply": "Reply", "issues": "Issues", "evidence": "Evidence", "none": "None"}
    if counts["error"]:
        names["error"] = "Failed to run"
    return "".join(f'<button class="chip" value="{value}" aria-pressed="false">{text} ({counts[value]})</button>'
                   for value, text in names.items())


def filter_values(result):
    """The values each dropdown filters on."""
    label, verdict = result["label"], result["verdict"]
    graded = result["grade"] is not None
    return {
        "expectedOutcome": ("Expected outcome", [label["outcome"]]),
        "predictedOutcome": ("Predicted outcome", [verdict.outcome] if graded else []),
        "expectedReply": ("Expected reply", [label["reply"]]),
        "predictedReply": ("Predicted reply", [verdict.reply] if graded else []),
        "tags": ("Issue tag", sorted({*label["issues"], *(verdict.tags if graded else [])})),
    }


def filter_picks(results):
    html = ""
    values = [filter_values(r) for r in results]
    for name in values[0]:
        counts = Counter(x for v in values for x in v[name][1])
        options = "".join(f'<option value="{escape(x)}">{escape(x)} ({n})</option>' for x, n in sorted(counts.items()))
        html += f'<label>{values[0][name][0]}<select name="{name}"><option value="">Any</option>{options}</select></label>'
    return html


def share(top, bottom, word):
    return f"{top / bottom:.0%} {word} ({top}/{bottom})"


def issues_text(g):
    """This chat's own percentages: matched on the first line, extra on the second."""
    missed, extra = len(g["missed_tags"]), len(g["extra_tags"])
    if not g["our_tags"] and not g["their_tags"]:
        return mark(True) + "No issues"
    matched = share(g["matched_tags"], g["our_tags"], "matched") if g["our_tags"] else "No issues expected"
    extras = share(extra, g["their_tags"], "extra") if g["their_tags"] else "0 extra"
    return mark(not missed and not extra) + f"{matched}<small>{extras}</small>"


def evidence_text(g):
    matched = share(g["matched_ids"], g["our_ids"], "matched") if g["our_ids"] else "No evidence expected"
    return mark(not (g["missed_ids"] or g["made_up_ids"])) + f"{matched}<small>{g['extra_ids']} extra</small>"


def events(ids):
    return f"{'event' if len(ids) == 1 else 'events'} {', '.join(map(str, ids))}"


def note(name, ids):
    return f"<small>{name}: {events(ids)}</small>" if ids else ""


def comparison(label, verdict, g):
    def field(name, result=""):
        return f'<div class="field">{name}<div class="result">{result}</div></div>'

    def value(html, note=""):
        return f'<div class="value">{html or "<span class=soft>None</span>"}{note}</div>'

    def same(ok):
        return mark(ok) + ("Match" if ok else "Mismatch")

    def predicted_tag(tag):
        lines = [issue.why for issue in verdict.issues if issue.tag == tag]
        if g["new_tags"].get(tag):
            lines.append(f"New tag: {g['new_tags'][tag]}")
        if tag in g["same_meaning"]:
            lines.append(f"Same meaning as: {g['same_meaning'][tag]}")
        return f"<div>{escape(tag)}{''.join(f'<small>{escape(line)}</small>' for line in lines)}</div>"

    rows = [
        ("Outcome", same(g["outcome"]), escape(label["outcome"]), escape(verdict.outcome)),
        ("Reply", same(g["reply"]), escape(label["reply"]), escape(verdict.reply)),
        ("Issues", issues_text(g), "".join(f"<div>{escape(issue)}</div>" for issue in sorted(set(label["issues"]))),
         "".join(predicted_tag(tag) for tag in sorted(verdict.tags))),
    ]
    expected_ids, predicted_ids = sorted(set(label["evidence"])), sorted(set(verdict.evidence))
    extra_ids = [i for i in predicted_ids if i not in expected_ids]
    html = '<div class="top blank"></div><div class="top">Expected</div><div class="top">Predicted</div>'
    html += "".join(field(name, result) + value(expected) + value(predicted) for name, result, expected, predicted in rows)
    html += field("Evidence", evidence_text(g))
    html += value(events(expected_ids).capitalize() if expected_ids else "", note("Not predicted", g["missed_ids"]))
    html += value(events(predicted_ids).capitalize() if predicted_ids else "",
                  note("Not expected", extra_ids) + note("Not in this chat", g["made_up_ids"]))
    html += '<div class="note">Not graded</div>'
    for name in ("intent", "actual", "reason"):
        html += field(name.capitalize()) + value(escape(label[name])) + value(escape(getattr(verdict, name)))
    return f'<div class="compare">{html}</div>'


def chat_row(result):
    label, verdict, g = result["label"], result["verdict"], result["grade"]

    def answer(name):
        expected = "" if g[name] else f"<small>expected: {escape(label[name])}</small>"
        return mark(g[name]) + escape(getattr(verdict, name)) + expected

    if g is None:
        cells = f"<span>{mark(False)}Failed to run</span>"
        detail = f'<div class="error">The call to the evaluator failed, so this chat is not counted. Run the grader again.<br>{escape(str(verdict))}</div>'
    else:
        columns = {"Outcome": answer("outcome"), "Reply": answer("reply"), "Issues": issues_text(g), "Evidence": evidence_text(g)}
        cells = "".join(f'<span data-name="{name}">{cell}</span>' for name, cell in columns.items())
        detail = comparison(label, verdict, g)
    data = {"wrong": wrong_fields(g), **{name: values for name, (_, values) in filter_values(result).items()}}
    attributes = "".join(
        f' data-{"".join("-" + c.lower() if c.isupper() else c for c in name)}="{escape(chr(10).join(values))}"'
        for name, values in data.items()
    )
    return (f'<details id="{escape(label["chat_id"])}"{attributes}><summary class="row"><span class="arrow"></span>'
            f'<span class="chat">{escape(label["chat_id"])}</span>{cells}</summary>{detail}</details>')


def write_report(path, name, results, totals, issues, skipped, model):
    now = datetime.now().strftime("%d %b %Y, %H:%M")
    facts = {"Chats": name, "Model": model, "Run": now, "Labeled": f"{len(results)} of {len(results) + skipped} chats"}
    page = TEMPLATE.substitute(
        about="".join(f"<span>{name}: {escape(text)}</span>" for name, text in facts.items()),
        scores=scoreboard(totals),
        formulas=formula_boxes(totals),
        leaderboard=leaderboard(issues),
        chips=filter_chips(results),
        picks=filter_picks(results),
        rows="".join(chat_row(r) for r in results),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")

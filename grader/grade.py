"""Compare one verdict with one label, and average the results. The formulas are in ARCHITECTURE.md."""

from config import STARTING_TAGS
from evaluator.verdict import Verdict


def event_ids(chat):
    return {event["id"] for event in chat["events"]}


def check_label(label, chat):
    """Stop on typos in our own label before paying for any calls."""
    Verdict.model_validate({**label, "issues": [], "new_tags": []})
    for issue in label["issues"]:
        if issue not in STARTING_TAGS and " " not in issue:
            raise ValueError(f"{label['chat_id']}: {issue} is not one of {', '.join(STARTING_TAGS)}. "
                             "Use one of these, or describe the problem in a few words.")
    unknown = set(label["evidence"]) - event_ids(chat)
    if unknown:
        raise ValueError(f"{label['chat_id']}: no such event ids: {sorted(unknown)}")


def grade(label, verdict, chat, tags, same_meaning):
    our_tags, their_tags = set(label["issues"]), set(verdict.tags)
    our_ids, their_ids = set(label["evidence"]), set(verdict.evidence)
    return {
        "outcome": label["outcome"] == verdict.outcome,
        "reply": label["reply"] == verdict.reply,
        "our_tags": len(our_tags),
        "their_tags": len(their_tags),
        "matched_tags": len(our_tags & their_tags) + len(same_meaning),
        "missed_tags": sorted(our_tags - their_tags - set(same_meaning.values())),
        "extra_tags": sorted(their_tags - our_tags - set(same_meaning)),
        "same_meaning": same_meaning,
        "new_tags": {tag: tags[tag] for tag in their_tags if tag not in STARTING_TAGS},
        "our_ids": len(our_ids),
        "matched_ids": len(our_ids & their_ids),
        "missed_ids": sorted(our_ids - their_ids),
        "extra_ids": len(their_ids - our_ids),
        "made_up_ids": sorted(their_ids - event_ids(chat)),
    }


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

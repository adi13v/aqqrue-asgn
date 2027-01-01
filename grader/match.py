"""Match expected and predicted issues that have different names but mean the same."""

import json

from pydantic import BaseModel, ConfigDict, Field

from config import STARTING_TAGS
from llm import ask, read_prompt

MATCH_PROMPT = read_prompt("match_prompt.md")


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected: int = Field(description="The id of an item in expected")
    predicted: int = Field(description="The id of an item in predicted")


class Pairs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pairs: list[Pair]


def find_same_issues(expected: list[dict], reason: str, predicted: list[dict]) -> list[tuple[int, int]]:
    """Find issues on both lists that mean the same: [(expected id, predicted id)].

    reason is the explanation from the hand-written label.
    """
    message = json.dumps({"expected": expected, "expected_reason": reason, "predicted": predicted}, ensure_ascii=False)
    return [(pair.expected, pair.predicted) for pair in ask(MATCH_PROMPT, message, Pairs).pairs]


def match_by_meaning(label, verdict, tags):
    """Match issues that have different names but mean the same: {predicted: expected}.

    Two starting tags never match each other, because they name different mistakes.
    """
    our_tags, their_tags = set(label["issues"]), set(verdict.tags)
    ours, theirs = sorted(our_tags - their_tags), sorted(their_tags - our_tags)
    if not ours or not theirs or STARTING_TAGS.keys() >= {*ours, *theirs}:
        return {}
    meanings = {**tags, **STARTING_TAGS}  # starting tags mean the same in every run
    expected = [{"id": i, "issue": tag, "meaning": meanings.get(tag, "")} for i, tag in enumerate(ours)]
    predicted = [{"id": i, "issue": tag, "meaning": meanings[tag],
                  "why": [issue.why for issue in verdict.issues if issue.tag == tag]} for i, tag in enumerate(theirs)]
    matches = {}
    for our_id, their_id in find_same_issues(expected, label["reason"], predicted):
        if our_id not in range(len(ours)) or their_id not in range(len(theirs)):
            continue
        our, their = ours[our_id], theirs[their_id]
        used = their in matches or our in matches.values()
        if not used and not STARTING_TAGS.keys() >= {our, their}:
            matches[their] = our
    return matches

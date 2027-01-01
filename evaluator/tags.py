"""The list of issue tags: it grows during a run and is cleaned up at the end."""

import json
import re
from collections import Counter

from pydantic import BaseModel, ConfigDict, Field

from config import MAX_EXAMPLES, STARTING_TAGS
from llm import ask, read_prompt

MERGE_PROMPT = read_prompt("merge_prompt.md")


class Merge(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tag: str = Field(description="The new tag to replace")
    keep: str = Field(description="The tag that takes its place")


class Merges(BaseModel):
    model_config = ConfigDict(extra="forbid")

    merges: list[Merge]


def clean(tag):
    return re.sub(r"\W+", "_", tag.lower()).strip("_")


def add_new_tags(tags, verdict):
    """Add this verdict's new tags to the list. If a tag is already there, its first meaning stays."""
    meanings = {clean(new.tag): new.meaning for new in verdict.new_tags}
    for issue in verdict.issues:
        issue.tag = clean(issue.tag)
        tags.setdefault(issue.tag, meanings.get(issue.tag, ""))


def find_merges(new_tags: dict[str, dict]) -> dict[str, str]:
    """Find new tags that mean the same as another tag: {tag to replace: tag to keep}.

    Each new tag comes with its meaning, the number of chats and a few examples.
    """
    message = json.dumps({"starting_tags": STARTING_TAGS, "new_tags": new_tags}, ensure_ascii=False)
    return {merge.tag: merge.keep for merge in ask(MERGE_PROMPT, message, Merges).merges}


def merge_tags(tags, verdicts):
    """Replace tags that mean the same with one tag. Returns the final list."""
    counts = Counter(tag for verdict in verdicts for tag in verdict.tags)
    issues = [issue for verdict in verdicts for issue in verdict.issues]
    new_tags = {
        tag: {
            "meaning": meaning,
            "chats": counts[tag],
            "examples": [issue.why for issue in issues if issue.tag == tag][:MAX_EXAMPLES],
        }
        for tag, meaning in tags.items()
        if tag not in STARTING_TAGS
    }
    if not new_tags:
        return tags
    print(f"Merging similar tags ({len(new_tags)} new)", flush=True)
    try:
        merges = find_merges(new_tags)
    except Exception as error:
        print(f"Similar tags were not merged, because the call failed: {error}")
        return tags
    merges = {tag: keep for tag, keep in merges.items() if tag in new_tags and keep in tags}

    def final(tag):
        seen = set()
        while tag in merges and tag not in seen:  # a merged tag can be merged again
            seen.add(tag)
            tag = merges[tag]
        return tag

    for issue in issues:
        issue.tag = final(issue.tag)
    return {tag: meaning for tag, meaning in tags.items() if final(tag) == tag}

"""Evaluate many chats with one list of issue tags that grows during the run.

Chats run in groups. New tags from one group are shown to the next group.
At the end, tags that mean the same are merged in every verdict.
"""

import json
from concurrent.futures import ThreadPoolExecutor

from config import GROUP_SIZE, STARTING_TAGS
from evaluator.tags import add_new_tags, merge_tags
from evaluator.verdict import Verdict
from llm import ask, read_prompt

SYSTEM_PROMPT = read_prompt("system_prompt.md")


def get_verdict(chat: str, tags: dict[str, str] = STARTING_TAGS) -> Verdict:
    """Evaluate one chat. tags are the issue tags known so far, with their meanings."""
    tag_list = "\n".join(f"- `{tag}`: {meaning}" for tag, meaning in tags.items())
    return ask(f"{SYSTEM_PROMPT}\n{tag_list}", chat, Verdict)


def evaluate(chat, tags):
    """Return a Verdict, or the error if the call failed."""
    try:
        verdict = get_verdict(json.dumps(chat, ensure_ascii=False), tags)
        verdict.chat_id = chat["chat_id"]  # never rely on the LLM to copy it
        print(f"  {chat['chat_id']} done", flush=True)
        return verdict
    except Exception as error:
        print(f"  {chat['chat_id']} failed: {type(error).__name__}", flush=True)
        return error


def remove_wrong_ids(chat, verdict):
    """Keep only evidence ids that are events in this chat. The LLM sometimes cites a record's id instead."""
    event_ids = {event.get("id") for event in chat["events"]}
    verdict.evidence = [event_id for event_id in verdict.evidence if event_id in event_ids]


def evaluate_chats(chats, group_size=GROUP_SIZE, saved=None, save=None):
    """Return the verdicts (or errors) in the same order as the chats, and the final tag list.

    saved is {chat id: Verdict} from an earlier run, and those chats are not evaluated again.
    save is called with each new verdict as the LLM wrote it, before wrong ids are removed and tags are merged.
    """
    tags, results = dict(STARTING_TAGS), dict(saved or {})
    for verdict in results.values():
        add_new_tags(tags, verdict)
    todo = [chat for chat in chats if chat["chat_id"] not in results]
    with ThreadPoolExecutor(max_workers=group_size) as pool:
        for start in range(0, len(todo), group_size):
            group = todo[start : start + group_size]
            print(f"Evaluating {start + 1}-{start + len(group)} of {len(todo)}: "
                  f"{', '.join(chat['chat_id'] for chat in group)}", flush=True)
            verdicts = list(pool.map(lambda chat: evaluate(chat, tags), group))
            for chat, verdict in zip(group, verdicts):
                if not isinstance(verdict, Exception):
                    add_new_tags(tags, verdict)
                    if save:
                        save(verdict)
                results[chat["chat_id"]] = verdict
    results = [results[chat["chat_id"]] for chat in chats]
    for chat, result in zip(chats, results):
        if not isinstance(result, Exception):
            remove_wrong_ids(chat, result)
    tags = merge_tags(tags, [result for result in results if not isinstance(result, Exception)])
    return results, tags

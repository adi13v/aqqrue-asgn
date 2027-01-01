"""The issue leaderboard: which issues show up in the most chats."""


def rank_issues(verdicts, tags):
    """Return one row per issue, most chats first. verdicts is {chat id: Verdict}, after the tags are merged."""
    rows = []
    for tag, meaning in tags.items():
        chats = [chat_id for chat_id, verdict in verdicts.items() if tag in verdict.tags]
        if chats:
            failed = sum(verdicts[chat_id].outcome == "failed" for chat_id in chats)
            rows.append({"tag": tag, "meaning": meaning, "chats": sorted(chats), "failed": failed})
    for row in rows:
        row["rank"] = 1 + sum(len(other["chats"]) > len(row["chats"]) for other in rows)  # a tie shares a rank
    return sorted(rows, key=lambda row: (row["rank"], -row["failed"], row["tag"]))

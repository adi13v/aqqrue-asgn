"""The verdict: what the evaluator answers for one chat."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Issue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tag: str
    why: str = Field(description="What happened in this chat, in one short sentence")


class NewTag(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tag: str
    meaning: str = Field(description="The kind of mistake, in one short sentence that fits any chat")


class Verdict(BaseModel):
    """Evaluation of one agent chat."""

    model_config = ConfigDict(extra="forbid")

    chat_id: str = Field(description="The chat's id, copied from the input")
    intent: str = Field(description="What the user wanted, after any corrections")
    actual: str = Field(description="What the agent actually did, based on tool results")
    evidence: list[int] = Field(description="Ids of the events that support the verdict")
    issues: list[Issue] = Field(description="What the agent did wrong. Empty if nothing")
    new_tags: list[NewTag] = Field(
        description="The tags in issues that are not on the list yet. Empty if all of them are"
    )
    reason: str = Field(description="Short explanation that cites event ids")
    outcome: Literal["success", "partial", "failed", "needs_input", "unknown"] = Field(
        description="success: full request done, nothing extra. "
        "partial: only part done, nothing extra. "
        "failed: missed the goal, wrong answer, or any wrong or extra change. "
        "needs_input: correctly asked the user for information and is waiting. "
        "unknown: not enough evidence to tell."
    )
    reply: Literal["accurate", "misleading", "unverifiable"] = Field(
        description="Rates the agent's final reply, separate from the outcome. "
        "accurate: the evidence supports it, including an honest report of a failure. "
        "misleading: the evidence contradicts it. "
        "unverifiable: no reply, or a fact the user would rely on, "
        "such as an amount, date or count, can't be checked."
    )

    @property
    def tags(self) -> list[str]:
        """The issue tags alone, each one once."""
        return list(dict.fromkeys(issue.tag for issue in self.issues))

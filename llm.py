# /// script
# requires-python = ">=3.10"
# dependencies = ["openai>=3.76", "pydantic>=2.14", "python-dotenv>=1.2"]
# ///
"""Send a prompt to Claude Haiku through OpenRouter and get a Verdict back."""

import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ConfigDict, Field

MODEL = "anthropic/claude-haiku-5.5"

load_dotenv()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


class Verdict(BaseModel):
    """Evaluation of one agent chat."""

    model_config = ConfigDict(extra="forbid")

    chat_id: str = Field(description="The chat's id, copied from the input")
    intent: str = Field(description="What the user wanted, after any corrections")
    actual: str = Field(description="What the agent actually did, based on tool results")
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
        "unverifiable: no reply, or not enough evidence to check it."
    )
    issues: list[str] = Field(
        description="Short snake_case tags, e.g. unrequested_change. Empty if none"
    )
    evidence: list[int] = Field(description="Ids of the events that support the verdict")
    reason: str = Field(description="Short explanation that cites event ids")


def get_verdict(prompt: str) -> Verdict:
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "verdict",
                "strict": True,
                "schema": Verdict.model_json_schema(),
            },
        },
        extra_body={
            "provider": {
                "require_parameters": True,  # only providers that enforce the schema
                "data_collection": "deny",  # chats are client records
            }
        },
    )
    if not response.choices or not response.choices[0].message.content:
        raise RuntimeError(f"No answer from {MODEL}: {response}")
    return Verdict.model_validate_json(response.choices[0].message.content)

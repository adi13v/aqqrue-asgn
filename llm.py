"""Send one request to the LLM and get a structured answer back."""

import os

from anthropic import Anthropic
from openai import OpenAI

from config import EFFORT, MAX_TOKENS, MODEL, OPENROUTER_URL, PROMPTS, PROVIDER

if PROVIDER == "anthropic":
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
else:
    client = OpenAI(base_url=OPENROUTER_URL, api_key=os.environ["OPENROUTER_API_KEY"])


def read_prompt(name):
    return (PROMPTS / name).read_text(encoding="utf-8")


def ask(instructions, message, answer_type):
    """Send one request and return the answer as an answer_type (a pydantic model)."""
    send = ask_anthropic if PROVIDER == "anthropic" else ask_openrouter
    return send(instructions, message, answer_type)


def ask_anthropic(instructions, message, answer_type):
    response = client.messages.parse(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=instructions,
        messages=[{"role": "user", "content": message}],
        output_format=answer_type,
        output_config={"effort": EFFORT},
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"No answer from {MODEL}: {response.stop_reason}")
    return response.parsed_output


def ask_openrouter(instructions, message, answer_type):
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": message},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": answer_type.__name__.lower(),
                "strict": True,
                "schema": answer_type.model_json_schema(),
            },
        },
        extra_body={
            "reasoning": {"effort": EFFORT},
            "provider": {
                "require_parameters": True,  # only providers that enforce the schema
                "data_collection": "deny",  # chats are client records
            }
        },
    )
    if not response.choices or not response.choices[0].message.content:
        raise RuntimeError(f"No answer from {MODEL}: {response}")
    return answer_type.model_validate_json(response.choices[0].message.content)

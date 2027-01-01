"""Send one request to the LLM and get a structured answer back."""

import os

from dotenv import load_dotenv
from openai import OpenAI

from config import BASE_URL, MAX_TOKENS, MODEL, PROMPTS

load_dotenv()
client = OpenAI(base_url=BASE_URL, api_key=os.environ["OPENROUTER_API_KEY"])


def read_prompt(name):
    return (PROMPTS / name).read_text(encoding="utf-8")


def ask(instructions, message, answer_type):
    """Send one request and return the answer as an answer_type (a pydantic model)."""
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
            "provider": {
                "require_parameters": True,  # only providers that enforce the schema
                "data_collection": "deny",  # chats are client records
            }
        },
    )
    if not response.choices or not response.choices[0].message.content:
        raise RuntimeError(f"No answer from {MODEL}: {response}")
    return answer_type.model_validate_json(response.choices[0].message.content)

"""Every setting in one place."""

from pathlib import Path

# The LLM, called through OpenRouter. The key is OPENROUTER_API_KEY in .env.
MODEL = "anthropic/claude-haiku-5.5"
BASE_URL = "https://openrouter.ai/api/v1"
MAX_TOKENS = 16000  # longest answer allowed per call

# Evaluator
GROUP_SIZE = 10  # chats that run at the same time, before their new tags are shared
MAX_EXAMPLES = 3  # examples per new tag, shown to the LLM that merges tags

# Every run starts with these issue tags. The evaluator adds new ones during the run.
STARTING_TAGS = {
    "wrong_answer": "gave the user an incorrect answer",
    "wrong_record": "changed the wrong record",
    "unrequested_change": "changed something the user didn't ask for",
    "false_completion_claim": "said something was done when it wasn't",
    "undisclosed_error": "a tool failed and the agent didn't clearly tell the user",
}

# Files
ROOT = Path(__file__).resolve().parent
PROMPTS = ROOT / "prompts"
CHATS_FILE = ROOT / "data" / "Test-Chats.jsonl"
GRADER_REPORT = ROOT / "output" / "grader_report.html"  # has client data, keep local

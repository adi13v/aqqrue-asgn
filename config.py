"""Every setting in one place."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Where the LLM runs: "openrouter" (default) or "anthropic". Set LLM_PROVIDER in .env to change it.
# The key is OPENROUTER_API_KEY or ANTHROPIC_API_KEY, also in .env.
PROVIDER = os.environ.get("LLM_PROVIDER") or "openrouter"
MODELS = {"openrouter": "anthropic/claude-haiku-5.5", "anthropic": "claude-haiku-5-5"}
if PROVIDER not in MODELS:
    raise SystemExit(f"LLM_PROVIDER must be one of {', '.join(MODELS)}, not {PROVIDER}")
MODEL = MODELS[PROVIDER]
OPENROUTER_URL = "https://openrouter.ai/api/v1"
MAX_TOKENS = 16000  # longest answer allowed per call
EFFORT = "medium"  # how hard the model thinks: low, medium, high, xhigh or max

# Evaluator
GROUP_SIZE = 3  # chats that run at the same time, before their new tags are shared (or use --group-size)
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
OUTPUT = ROOT / "output"  # has client data, keep local
EVALUATION = OUTPUT / "evaluation"  # one folder per input file
GOLDEN_REPORT = OUTPUT / "golden" / "report.html"
TRAINING_REPORT = OUTPUT / "training" / "report.html"

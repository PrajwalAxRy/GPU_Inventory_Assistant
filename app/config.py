"""LLM provider selection for the inventory chat.

Both providers are "normal" key usage — a real Anthropic key against
api.anthropic.com, or a real OpenAI key against api.openai.com. A gateway
can still be reached via the *_BASE_URL env vars, but neither defaults to
one.
"""
import os

LLM_PROVIDER = os.environ.get("INVENTORY_PROVIDER", "anthropic")

# LLM_GATEWAY_KEY is accepted as a fallback so a deployment that already sets
# it (e.g. behind a gateway) doesn't need the same secret under two names.
_GATEWAY_KEY = os.environ.get("LLM_GATEWAY_KEY")

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY") or _GATEWAY_KEY
ANTHROPIC_BASE_URL = os.environ.get("ANTHROPIC_BASE_URL", "")
ANTHROPIC_MODEL = os.environ.get("INVENTORY_MODEL", "claude-sonnet-5")

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY") or _GATEWAY_KEY
OPENAI_BASE_URL = os.environ.get("OPENAI_BASE_URL", "")
OPENAI_MODEL = os.environ.get("INVENTORY_OPENAI_MODEL", "gpt-5")


def active_api_key() -> str | None:
    """The key `main.py` checks for before offering the chat tab at all."""
    return OPENAI_API_KEY if LLM_PROVIDER == "openai" else ANTHROPIC_API_KEY

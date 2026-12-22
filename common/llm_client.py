"""Reusable LLM client for Research Verifier.

Reads configuration from environment variables (as established by common/config.py)
and wraps the Groq SDK. Designed to be called by LangGraph workflows and
other components — not hardcoded for any single use case.

Environment variables (loaded from .env by config.py):
  LLM_PROVIDER       — currently "groq" (default if absent)
  GROQ_MODEL         — "openai/gpt-oss-20b" (default if absent)
  GROQ_API_KEY       — Groq API key
"""

import os
import groq
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


def _get_env(var_name: str, default: str | None = None) -> str:
    """Read environment variable; raise RuntimeError if absent and no default."""
    value = os.environ.get(var_name, default)
    if value is None:
        raise RuntimeError(
            f"Environment variable {var_name} is not set. "
            "Add it to .env or your environment."
        )
    return value

def get_model_name(model: str | None = None) -> str:
    """Resolve the configured LLM model name."""
    return model or _get_env("GROQ_MODEL", "openai/gpt-oss-20b")


def generate(
    messages: list,
    model: str | None = None,
    **kwargs,
) -> str:
    """Generate a response from the configured LLM.

    Args:
        messages: List of message dicts with {"role": "user"|"assistant"|"system",
                  "content": str}.  Typically a conversation turn or prompt.
        model:  Override model name.  Falls back to GROQ_MODEL env var,
                then to "openai/gpt-oss-20b".
        **kwargs:  Passed through to the Groq API  (e.g. temperature, max_tokens).

    Returns:
        The model's response content as a plain string.

    Raises:
        RuntimeError:  If the Groq API key is missing, the provider is
                       unsupported, or the API call fails.
    """

    # Resolve model name
    model_name = get_model_name(model)
    provider = os.environ.get("LLM_PROVIDER", "groq")

    # Only Groq is supported at this time; unsupported providers get a clear error.
    if provider != "groq":
        raise RuntimeError(
            f"Unsupported LLM provider: {provider}. "
            "Currently only 'groq' is supported."
        )

    api_key = _get_env("GROQ_API_KEY")


    client = groq.Groq(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            **kwargs,
        )
    except Exception as exc:
        raise RuntimeError(f"Groq API call failed: {exc}") from exc

    # Safely extract the response text; guard against empty/missing choices.
    choice = getattr(response, "choices", None)
    if not choice:
        raise RuntimeError("Groq API returned no choices.")

    msg = choice[0].message
    content = getattr(msg, "content", None)
    if not content:
        raise RuntimeError("Groq API returned an empty message content.")

    return content.strip()
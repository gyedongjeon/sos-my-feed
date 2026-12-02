"""One entry point for calling the AI model the reader set up."""

import json
import os

from .db import get_connection

SETUP_HINT = "Choose a model and enter its API key on the Settings page."


class LLMError(Exception):
    """Raised with a user-facing message when the model cannot produce a reply."""


def _no_transport(*args, **params):
    raise LLMError("AI models cannot be called here.")


# How a request is sent to a provider; set by what the app runs on (`main.py`).
send = _no_transport


def llm_config() -> tuple[str, str | None]:
    """The model ("<provider>/<model>") and API key to use.

    The model saved on the Settings page comes first, with its saved key. Otherwise LLM_MODEL
    from the environment is used and LiteLLM reads that provider's key from the environment
    too (returned here as None).
    """
    with get_connection() as conn:
        rows = conn.execute("SELECT key, value FROM settings WHERE key IN ('llm_model', 'llm_api_key')")
        saved = {row["key"]: row["value"] for row in rows}
    if saved.get("llm_model"):
        return saved["llm_model"], saved.get("llm_api_key")
    return os.environ.get("LLM_MODEL", "").strip(), None


def complete(system: str, user: str, **params) -> str:
    """Send one system + user message and return the model's text reply. Extra keyword
    arguments (e.g. response_format, timeout) are passed through to the transport."""
    model, api_key = llm_config()
    if not model:
        raise LLMError(f"No model is configured. {SETUP_HINT}")
    # Providers return transient 429/503 under load; retry a couple of times. Fail fast instead
    # of leaving the reader waiting on a stalled request.
    text = (send(model, api_key, system, user, **{"num_retries": 2, "timeout": 30, **params}) or "").strip()
    if not text:
        raise LLMError("The model returned an empty reply.")
    return text


def parse_json_reply(reply: str) -> dict:
    """The JSON object a model replied with."""
    # Some providers wrap JSON in a Markdown code fence.
    reply = reply.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
    try:
        found = json.loads(reply)
    except ValueError as e:
        raise LLMError(f"The model returned a reply in an unexpected format: {e}") from e
    if not isinstance(found, dict):
        raise LLMError("The model returned a reply in an unexpected format: not an object")
    return found

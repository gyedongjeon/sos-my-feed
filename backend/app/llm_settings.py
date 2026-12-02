"""The AI model the reader sets up, stored in the database with its key."""

from .db import get_connection
from .llm import LLMError, complete, llm_config
from .problem import Problem


def _get(key: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def get_llm_settings() -> dict:
    """The key itself is never sent back to the page, only its last characters."""
    saved_model, saved_key = _get("llm_model"), _get("llm_api_key")
    if saved_model:
        return {"model": saved_model, "source": "app", "key_hint": saved_key[-4:] if saved_key else None}
    model, _ = llm_config()
    return {"model": model or None, "source": "env" if model else None, "key_hint": None}


def save_llm_settings(model: str, api_key: str) -> dict:
    key = api_key.strip()
    previous = _get("llm_model") or ""
    same_provider = previous.split("/")[0] == model.split("/")[0]
    # A saved key belongs to one provider, so it is kept only while the provider stays the same.
    if not key and not (same_provider and _get("llm_api_key")):
        raise Problem(422, "Enter the API key for this provider.")
    with get_connection() as conn:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('llm_model', ?)", (model,))
        if key:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('llm_api_key', ?)", (key,))
    return get_llm_settings()


def delete_llm_settings() -> dict:
    with get_connection() as conn:
        conn.execute("DELETE FROM settings WHERE key IN ('llm_model', 'llm_api_key')")
    return get_llm_settings()


def test_llm_settings() -> None:
    """Send the configured model a one-line request, to check the model name and key."""
    try:
        complete("Reply with the single word OK.", "Say OK.", timeout=20, num_retries=0)
    except LLMError as e:
        raise Problem(502, str(e)) from e

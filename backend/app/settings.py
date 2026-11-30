"""The reader's preferences, stored in the database (single user, so one global set)."""

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from .db import get_connection
from .llm import LLMError, complete, llm_config

router = APIRouter(prefix="/api")

# The intervals the reader can choose from; 0 refreshes only when asked.
REFRESH_MINUTES = (0, 15, 30, 60, 180)


class Settings(BaseModel):
    # The language of the pages. None until the reader (or the browser's language, on the
    # first visit) has chosen one.
    language: Literal[
        "en", "ko", "ja", "zh-Hans", "zh-Hant", "es", "fr", "de", "it", "pt",
        "pl", "ru", "uk", "tr", "vi", "th", "id", "hi", "bn",
    ] | None = None
    # A theme of the pages by its name; empty follows the system.
    theme: Literal["", "sos", "sos-night"] = ""
    # How an article is laid out for reading: the paper's colour, the size of the text in
    # pixels, the height of a line in text sizes, the margins above and beside the text in
    # pixels, and whether one page or two are shown side by side.
    reader_theme: Literal["light", "sepia", "mint", "forest", "gray", "dark"] = "light"
    reader_size: int = Field(default=20, ge=14, le=32)
    reader_line_height: float = Field(default=1.8, ge=1.2, le=2.4)
    reader_margin_v: int = Field(default=80, ge=40, le=120)
    reader_margin_h: int = Field(default=40, ge=20, le=80)
    reader_pages: int = Field(default=1, ge=1, le=2)
    # Whether the reader has been shown how pages are turned.
    reader_tutorial_seen: bool = False
    # How often the feeds are read again while the app is open, in minutes; 0 never.
    refresh_minutes: int = 30

    @field_validator("refresh_minutes")
    @classmethod
    def _offered(cls, minutes: int) -> int:
        # An int rather than a Literal, since the database gives back the text "30".
        if minutes not in REFRESH_MINUTES:
            raise ValueError(f"Expected one of {REFRESH_MINUTES}")
        return minutes


# The languages of the pages by their English names, as a model is told them.
LANGUAGE_NAMES = {
    "en": "English", "ko": "Korean", "ja": "Japanese", "zh-Hans": "Simplified Chinese",
    "zh-Hant": "Traditional Chinese", "es": "Spanish", "fr": "French", "de": "German",
    "it": "Italian", "pt": "Portuguese", "pl": "Polish", "ru": "Russian", "uk": "Ukrainian",
    "tr": "Turkish", "vi": "Vietnamese", "th": "Thai", "id": "Indonesian", "hi": "Hindi",
    "bn": "Bengali",
}


def page_language() -> str:
    """The code of the language the pages are shown in; English until one is chosen."""
    return get_settings().language or "en"


@router.get("/settings", response_model=Settings)
def get_settings() -> Settings:
    with get_connection() as conn:
        saved = {row["key"]: row["value"] for row in conn.execute("SELECT key, value FROM settings")}
    return Settings(**{key: value for key, value in saved.items() if key in Settings.model_fields})


@router.put("/settings", response_model=Settings)
def save_settings(body: Settings) -> Settings:
    with get_connection() as conn:
        for key, value in body.model_dump().items():
            if value is None:
                conn.execute("DELETE FROM settings WHERE key = ?", (key,))
            else:
                conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    return get_settings()


def _get(key: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


class LLMSettings(BaseModel):
    # "<provider>/<model>" as named by LiteLLM; None when no model is configured.
    model: str | None
    # "app" when saved on the Settings page, "env" when it comes from the LLM_MODEL environment variable.
    source: Literal["app", "env"] | None
    # The key itself is never sent back to the page, only its last characters.
    key_hint: str | None


class LLMSettingsUpdate(BaseModel):
    model: str = Field(min_length=3, max_length=200, pattern=r"^[^/\s]+/\S+$")
    # Empty keeps the key that is already saved.
    api_key: str = Field(default="", max_length=500)


@router.get("/settings/llm", response_model=LLMSettings)
def get_llm_settings() -> LLMSettings:
    saved_model, saved_key = _get("llm_model"), _get("llm_api_key")
    if saved_model:
        return LLMSettings(model=saved_model, source="app", key_hint=saved_key[-4:] if saved_key else None)
    model, _ = llm_config()
    return LLMSettings(model=model or None, source="env" if model else None, key_hint=None)


@router.put("/settings/llm", response_model=LLMSettings)
def save_llm_settings(body: LLMSettingsUpdate) -> LLMSettings:
    key = body.api_key.strip()
    previous = _get("llm_model") or ""
    same_provider = previous.split("/")[0] == body.model.split("/")[0]
    # A saved key belongs to one provider, so it is kept only while the provider stays the same.
    if not key and not (same_provider and _get("llm_api_key")):
        raise HTTPException(status_code=422, detail="Enter the API key for this provider.")
    with get_connection() as conn:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('llm_model', ?)", (body.model,))
        if key:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('llm_api_key', ?)", (key,))
    return get_llm_settings()


@router.delete("/settings/llm", response_model=LLMSettings)
def delete_llm_settings() -> LLMSettings:
    with get_connection() as conn:
        conn.execute("DELETE FROM settings WHERE key IN ('llm_model', 'llm_api_key')")
    return get_llm_settings()


@router.post("/settings/llm/test", status_code=204)
def test_llm_settings() -> None:
    """Send the configured model a one-line request, to check the model name and key."""
    try:
        complete("Reply with the single word OK.", "Say OK.", timeout=20, num_retries=0)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

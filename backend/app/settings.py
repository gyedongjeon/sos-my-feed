"""The reader's preferences, stored in the database (single user, so one global set)."""

from .db import get_connection

# The intervals the reader can choose from; 0 refreshes only when asked.
REFRESH_MINUTES = (0, 15, 30, 60, 180)

# What holds until the reader chooses otherwise.
DEFAULTS = {
    "language": None,
    "theme": "",
    "reader_theme": "light",
    "reader_size": 20,
    "reader_line_height": 1.8,
    "reader_margin_v": 80,
    "reader_margin_h": 40,
    "reader_pages": 1,
    "reader_tutorial_seen": False,
    "reader_volume_keys": True,
    "refresh_minutes": 30,
    "links_inside": True,
}

# The languages of the pages by their English names, as a model is told them.
LANGUAGE_NAMES = {
    "en": "English", "ko": "Korean", "ja": "Japanese", "zh-Hans": "Simplified Chinese",
    "zh-Hant": "Traditional Chinese", "es": "Spanish", "fr": "French", "de": "German",
    "it": "Italian", "pt": "Portuguese", "pl": "Polish", "ru": "Russian", "uk": "Ukrainian",
    "tr": "Turkish", "vi": "Vietnamese", "th": "Thai", "id": "Indonesian", "hi": "Hindi",
    "bn": "Bengali",
}


def _from_text(key: str, text: str):
    """A saved value as it was before it was kept as text."""
    default = DEFAULTS[key]
    if isinstance(default, bool):
        return text == "True"
    return text if default is None else type(default)(text)


def page_language() -> str:
    """The code of the language the pages are shown in; English until one is chosen."""
    return get_settings()["language"] or "en"


def get_settings() -> dict:
    with get_connection() as conn:
        saved = {row["key"]: row["value"] for row in conn.execute("SELECT key, value FROM settings")}
    return {**DEFAULTS, **{key: _from_text(key, value) for key, value in saved.items() if key in DEFAULTS}}


def save_settings(chosen: dict) -> dict:
    with get_connection() as conn:
        for key in DEFAULTS:
            value = chosen[key]
            if value is None:
                conn.execute("DELETE FROM settings WHERE key = ?", (key,))
            else:
                conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    return get_settings()

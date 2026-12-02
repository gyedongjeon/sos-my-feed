"""The other apps of the SOS series, from the list the site keeps for the apps."""

import base64
import json

from .feeds import UNREADABLE, fetch_public
from .problem import Problem

SITE = "https://sosmy.app/"
# What the site calls this app.
THIS_APP = "feed"

# The lists loaded since the app was started, by language.
_loaded: dict[str, list[dict]] = {}


def _get(address: str) -> bytes:
    data, final, _ = fetch_public(address)
    if not final.startswith(SITE):
        raise ValueError("Redirected away from the site")
    return data


def _icon(address: str | None) -> str | None:
    if not address or not address.startswith(SITE):
        return None
    try:
        return "data:image/svg+xml;base64," + base64.b64encode(_get(address)).decode()
    except UNREADABLE:
        return None


def _read(entry: object) -> dict | None:
    """An app of the list; None for this one, and for one that cannot be shown or leads away from the site."""
    if not isinstance(entry, dict):
        return None
    app = {key: entry.get(key) for key in ("slug", "name", "tagline", "summary", "url")}
    icon, platforms = entry.get("icon"), entry.get("platforms", [])
    if not all(isinstance(value, str) for value in app.values()) or not isinstance(icon, str | None):
        return None
    if not isinstance(platforms, list) or not all(isinstance(name, str) for name in platforms):
        return None
    if app["slug"] == THIS_APP or not app["url"].startswith(SITE):
        return None
    # In the list the icon's address; for the page the image itself, so that only the backend asks the site.
    return {**app, "icon": _icon(icon), "platforms": platforms}


def other_apps(locale: str) -> list[dict]:
    if locale not in _loaded:
        try:
            entries = json.loads(_get(f"{SITE}api/v1/apps/{locale}.json"))["apps"]
            if not isinstance(entries, list):
                raise ValueError("not a list")
        # UNREADABLE also covers, as a ValueError, text that is not JSON or not UTF-8.
        except (*UNREADABLE, KeyError, TypeError) as e:
            raise Problem(502, "The list of apps could not be loaded.") from e
        _loaded[locale] = [app for app in map(_read, entries) if app]
    return _loaded[locale]

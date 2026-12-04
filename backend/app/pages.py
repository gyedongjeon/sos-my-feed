"""The library: pages from no feed, saved by their address to be read like the articles of a feed.
A page's text is kept as it was when it was saved, so that it can be read after it has changed,
gone, or while there is no connection."""

import json
import sqlite3

from .articles import UNREADABLE, read_article
from .db import get_connection
from .problem import Problem

LISTED = "SELECT id, url, title, read, saved_at, position FROM saved_pages"


def _listed(row) -> dict:
    return {**dict(row), "read": bool(row["read"])}


def list_pages() -> list[dict]:
    """The pages saved, the newest first."""
    with get_connection() as conn:
        return [_listed(row) for row in conn.execute(f"{LISTED} ORDER BY saved_at DESC, id DESC")]


def save_page(url: str, title: str = "") -> dict:
    """Reads the page at an address and keeps it, with its text and the title given for it, such
    as that of its feed, or else the title the page gives itself."""
    url = url.strip()
    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM saved_pages WHERE url = ?", (url,)).fetchone():
            raise Problem(409, "Already saved.")
    try:
        text = read_article(url)
    except UNREADABLE as e:
        raise Problem(502, "Could not read this page.") from e
    with get_connection() as conn:
        try:
            page_id = conn.execute(
                "INSERT INTO saved_pages (url, title, blocks) VALUES (?, ?, ?)",
                (url, title.strip() or text["title"], json.dumps(text["blocks"])),
            ).lastrowid
        except sqlite3.IntegrityError as e:
            # Saved in the meantime, by a second request for the same address.
            raise Problem(409, "Already saved.") from e
        return _listed(conn.execute(f"{LISTED} WHERE id = ?", (page_id,)).fetchone())


def page_text(page_id: int) -> dict:
    """The title and text of a page, as they were when it was saved."""
    with get_connection() as conn:
        row = conn.execute("SELECT title, blocks FROM saved_pages WHERE id = ?", (page_id,)).fetchone()
    if row is None:
        raise Problem(404, "No such page.")
    return {"title": row["title"], "blocks": json.loads(row["blocks"])}


def mark_page(page_id: int, read: bool) -> None:
    with get_connection() as conn:
        if not conn.execute("UPDATE saved_pages SET read = ? WHERE id = ?", (int(read), page_id)).rowcount:
            raise Problem(404, "No such page.")


def place_page(page_id: int, position: float) -> None:
    """Keeps how far a page was read, from 0 (its start) to 1 (its end)."""
    with get_connection() as conn:
        if not conn.execute("UPDATE saved_pages SET position = ? WHERE id = ?", (position, page_id)).rowcount:
            raise Problem(404, "No such page.")


def remove_page(page_id: int) -> None:
    with get_connection() as conn:
        if not conn.execute("DELETE FROM saved_pages WHERE id = ?", (page_id,)).rowcount:
            raise Problem(404, "No such page.")

"""The feeds the reader subscribed to, kept in the database with the articles they held when
they were last read."""

import sqlite3

from .db import get_connection
from .feeds import UNREADABLE, download, feed_address
from .problem import Problem


def _feeds(conn: sqlite3.Connection) -> list[dict]:
    articles: dict[int, list[dict]] = {}
    rows = conn.execute(
        "SELECT a.feed_id, a.title, a.url, a.summary, a.date, r.url IS NOT NULL AS read FROM articles a"
        " LEFT JOIN read_articles r ON r.feed_id = a.feed_id AND r.url = a.url ORDER BY a.id"
    )
    for row in rows:
        articles.setdefault(row["feed_id"], []).append(
            {**{key: row[key] for key in ("title", "url", "summary", "date")}, "read": bool(row["read"])}
        )
    return [
        {"id": row["id"], "url": row["url"], "title": row["title"], "articles": articles.get(row["id"], [])}
        for row in conn.execute("SELECT id, url, title FROM feeds ORDER BY id")
    ]


def _keep(conn: sqlite3.Connection, feed_id: int, read: dict) -> None:
    """Replaces what is kept of a feed by what was just read from it."""
    conn.execute("UPDATE feeds SET title = ? WHERE id = ?", (read["title"], feed_id))
    conn.execute("DELETE FROM articles WHERE feed_id = ?", (feed_id,))
    conn.executemany(
        "INSERT INTO articles (feed_id, title, url, summary, date) VALUES (?, ?, ?, ?, ?)",
        [(feed_id, a["title"], a["url"], a["summary"], a["date"]) for a in read["articles"]],
    )
    conn.execute(
        "DELETE FROM read_articles WHERE feed_id = ? AND url NOT IN (SELECT url FROM articles WHERE feed_id = ?)",
        (feed_id, feed_id),
    )


def list_feeds() -> list[dict]:
    with get_connection() as conn:
        return _feeds(conn)


def _named_feed(url: str) -> str | None:
    """The feed the page at an address names, if it is a page that names one."""
    try:
        return feed_address(url)
    except UNREADABLE:
        return None


def subscribe(url: str) -> dict:
    url = url.strip()
    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM feeds WHERE url = ?", (url,)).fetchone():
            raise Problem(409, "Already subscribed.")
    try:
        read = download(url)
    except UNREADABLE as e:
        # Not a feed: perhaps a page of the site, which names its feed as browsers find it.
        url = _named_feed(url)
        if url is None:
            raise Problem(502, "Could not read this feed.") from e
        try:
            read = download(url)
        except UNREADABLE as e:
            raise Problem(502, "Could not read this feed.") from e
    with get_connection() as conn:
        try:
            feed_id = conn.execute("INSERT INTO feeds (url, title) VALUES (?, ?)", (url, read["title"])).lastrowid
        except sqlite3.IntegrityError as e:
            # Subscribed to in the meantime, by a second request for the same address.
            raise Problem(409, "Already subscribed.") from e
        _keep(conn, feed_id, read)
        return next(feed for feed in _feeds(conn) if feed["id"] == feed_id)


def refresh() -> dict:
    """Reads every feed again; `failed` names those that could not be read, which keep their articles."""
    with get_connection() as conn:
        subscribed = conn.execute("SELECT id, url, title FROM feeds ORDER BY id").fetchall()
    failed = []
    for feed in subscribed:
        try:
            read = download(feed["url"])
        except UNREADABLE:
            failed.append(feed["title"])
            continue
        # Each feed is saved as soon as it is read, so one that fails later does not undo it.
        with get_connection() as conn:
            _keep(conn, feed["id"], read)
    with get_connection() as conn:
        return {"feeds": _feeds(conn), "failed": failed}


def mark(feed_id: int, urls: list[str], read: bool) -> None:
    """Marks articles of a feed as read, or as unread again."""
    with get_connection() as conn:
        if not conn.execute("SELECT 1 FROM feeds WHERE id = ?", (feed_id,)).fetchone():
            raise Problem(404, "No such feed.")
        for url in set(urls):
            if read:
                conn.execute(
                    "INSERT OR IGNORE INTO read_articles (feed_id, url)"
                    " SELECT feed_id, url FROM articles WHERE feed_id = ? AND url = ?",
                    (feed_id, url),
                )
            else:
                conn.execute("DELETE FROM read_articles WHERE feed_id = ? AND url = ?", (feed_id, url))


def unsubscribe(feed_id: int) -> None:
    with get_connection() as conn:
        if conn.execute("DELETE FROM feeds WHERE id = ?", (feed_id,)).rowcount == 0:
            raise Problem(404, "No such feed.")

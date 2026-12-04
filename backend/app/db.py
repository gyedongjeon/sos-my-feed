"""SQLite access."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from .paths import DATA_DIR

DB_PATH = DATA_DIR / "app.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feeds (
    id INTEGER PRIMARY KEY,
    -- The address subscribed to.
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL
);

-- The articles a feed held when it was last read, in the feed's own order.
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY,
    feed_id INTEGER NOT NULL REFERENCES feeds (id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    -- As the feed wrote it; empty when the feed gave none.
    date TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS articles_by_feed ON articles (feed_id);

-- The articles the reader has read, by their address. Kept apart from `articles`, which is
-- replaced each time a feed is read; forgotten once an article is no longer in its feed.
CREATE TABLE IF NOT EXISTS read_articles (
    feed_id INTEGER NOT NULL REFERENCES feeds (id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    PRIMARY KEY (feed_id, url)
);

-- The reader's list of words, each with the sentence and the article it was chosen in. Kept
-- apart from the feeds, so a word stays after its article has left its feed.
CREATE TABLE IF NOT EXISTS saved_words (
    id INTEGER PRIMARY KEY,
    word TEXT NOT NULL,
    sentence TEXT NOT NULL,
    article_url TEXT NOT NULL,
    article_title TEXT NOT NULL,
    -- The title of the feed the article came from.
    source TEXT NOT NULL,
    saved_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    UNIQUE (word, sentence, article_url)
);

-- What the AI model said a word means in a sentence, in a language of the pages, so that a word
-- is asked for once in each sentence and language. Kept apart from `saved_words`: a word can be
-- explained without being saved, and saved without a model.
CREATE TABLE IF NOT EXISTS word_explanations (
    language TEXT NOT NULL,
    word TEXT NOT NULL,
    sentence TEXT NOT NULL,
    -- The explanation as JSON (`Explanation` in words.py).
    explained TEXT NOT NULL,
    PRIMARY KEY (language, word, sentence)
);

-- The library: pages from no feed, kept with their text as it was when they were saved.
CREATE TABLE IF NOT EXISTS saved_pages (
    id INTEGER PRIMARY KEY,
    url TEXT NOT NULL UNIQUE,
    -- The title the page gave itself; empty when it gave none.
    title TEXT NOT NULL,
    -- The text of the page as JSON: its blocks, as `articles.read_article` gives them.
    blocks TEXT NOT NULL,
    read INTEGER NOT NULL DEFAULT 0,
    saved_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    -- How far the page was read, from 0 (its start) to 1 (its end).
    position REAL NOT NULL DEFAULT 0
);
"""

# Columns added to a table after it was first made: the table, the column, and its definition.
ADDED_COLUMNS = [
    ("saved_pages", "position", "REAL NOT NULL DEFAULT 0"),
]


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """A connection for one block of work: what the block changed is saved when it ends and
    dropped when it fails, and the connection is closed either way. Leaving it open would
    keep the database file locked on Windows."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(SCHEMA)
        for table, column, definition in ADDED_COLUMNS:
            if column not in {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

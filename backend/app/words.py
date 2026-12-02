"""The reader's list of words: a word or short phrase chosen in an article, kept with the
sentence it stood in and the article it came from, so that it can be read again in its place."""

import json

from .db import get_connection
from .problem import Problem
from .settings import page_language

# The saved words, each with its explanation in the language of the pages (`?`) if there is one.
SAVED = """
    SELECT w.id, w.word, w.sentence, w.article_url, w.article_title, w.source, w.saved_at, e.explained
    FROM saved_words w
    LEFT JOIN word_explanations e ON e.language = ? AND e.word = w.word AND e.sentence = w.sentence
"""


def _saved(row) -> dict:
    explained = row["explained"]
    return {
        **{key: row[key] for key in row.keys() if key != "explained"},
        "explanation": json.loads(explained) if explained else None,
    }


def list_words() -> list[dict]:
    """The words saved, the newest first."""
    with get_connection() as conn:
        rows = conn.execute(f"{SAVED} ORDER BY w.saved_at DESC, w.id DESC", (page_language(),)).fetchall()
    return [_saved(row) for row in rows]


def save_word(word: str, sentence: str, article_url: str, article_title: str, source: str) -> dict:
    """Saves a word with its sentence and article; saved again from the same sentence of the
    same article, it is kept once."""
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO saved_words (word, sentence, article_url, article_title, source)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT (word, sentence, article_url) DO UPDATE SET
                   article_title = excluded.article_title, source = excluded.source""",
            (word, sentence, article_url, article_title, source),
        )
        row = conn.execute(
            f"{SAVED} WHERE w.word = ? AND w.sentence = ? AND w.article_url = ?",
            (page_language(), word, sentence, article_url),
        ).fetchone()
    return _saved(row)


def remove_word(word_id: int) -> None:
    with get_connection() as conn:
        if not conn.execute("DELETE FROM saved_words WHERE id = ?", (word_id,)).rowcount:
            raise Problem(404, "No such word.")

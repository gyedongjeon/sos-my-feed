"""The reader's list of words: a word or short phrase chosen in an article, kept with the
sentence it stood in and the article it came from, so that it can be read again in its place."""

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field, model_validator

from .db import get_connection

router = APIRouter(prefix="/api")


class WordInSentence(BaseModel):
    word: str = Field(min_length=1, max_length=100)
    sentence: str = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def word_in_sentence(self):
        self.word, self.sentence = self.word.strip(), self.sentence.strip()
        if not self.word or self.word.lower() not in self.sentence.lower():
            raise ValueError("The word is not in the sentence.")
        return self


class WordToSave(WordInSentence):
    article_url: str = Field(min_length=1, max_length=2000)
    article_title: str = Field(default="", max_length=500)
    # The feed the article came from, by its title.
    source: str = Field(default="", max_length=500)


class SavedWord(BaseModel):
    id: int
    word: str
    sentence: str
    article_url: str
    article_title: str
    source: str
    saved_at: str


SAVED = "id, word, sentence, article_url, article_title, source, saved_at"


@router.get("/words", response_model=list[SavedWord])
def list_words() -> list[SavedWord]:
    """The words saved, the newest first."""
    with get_connection() as conn:
        rows = conn.execute(f"SELECT {SAVED} FROM saved_words ORDER BY saved_at DESC, id DESC").fetchall()
    return [SavedWord(**row) for row in rows]


@router.post("/words", response_model=SavedWord, status_code=201)
def save_word(body: WordToSave) -> SavedWord:
    """Saves a word with its sentence and article; saved again from the same sentence of the
    same article, it is kept once."""
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO saved_words (word, sentence, article_url, article_title, source)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT (word, sentence, article_url) DO UPDATE SET
                   article_title = excluded.article_title, source = excluded.source""",
            (body.word, body.sentence, body.article_url, body.article_title, body.source),
        )
        row = conn.execute(
            f"SELECT {SAVED} FROM saved_words WHERE word = ? AND sentence = ? AND article_url = ?",
            (body.word, body.sentence, body.article_url),
        ).fetchone()
    return SavedWord(**row)


@router.delete("/words/{word_id}", status_code=204)
def remove_word(word_id: int) -> Response:
    with get_connection() as conn:
        if not conn.execute("DELETE FROM saved_words WHERE id = ?", (word_id,)).rowcount:
            raise HTTPException(status_code=404, detail="No such word.")
    return Response(status_code=204)

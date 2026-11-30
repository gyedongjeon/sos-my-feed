"""The reader's list of words: a word or short phrase chosen in an article, kept with the
sentence it stood in and the article it came from, so that it can be read again in its place.
With an AI model set up, a word is also explained in the language of the pages, for the meaning
it has in its sentence."""

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field, model_validator

from .db import get_connection
from .llm import LLMError, complete, parse_json_reply
from .settings import LANGUAGE_NAMES, page_language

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


class Explanation(BaseModel):
    # The word's dictionary form, or that of the phrase it is part of, in the sentence's language.
    headword: str = Field(min_length=1)
    pronunciation: str = ""
    part_of_speech: str = ""
    meaning: str = Field(min_length=1)
    # The whole sentence in the language of the pages; "" when it is already in that language.
    translation: str = ""


class SavedWord(BaseModel):
    id: int
    word: str
    sentence: str
    article_url: str
    article_title: str
    source: str
    saved_at: str
    # In the language of the pages, once the model has explained it there.
    explanation: Explanation | None = None


# The saved words, each with its explanation in the language of the pages (`?`) if there is one.
SAVED = """
    SELECT w.id, w.word, w.sentence, w.article_url, w.article_title, w.source, w.saved_at, e.explained
    FROM saved_words w
    LEFT JOIN word_explanations e ON e.language = ? AND e.word = w.word AND e.sentence = w.sentence
"""


def _saved(row) -> SavedWord:
    explained = row["explained"]
    return SavedWord(
        **{key: row[key] for key in row.keys() if key != "explained"},
        explanation=Explanation.model_validate_json(explained) if explained else None,
    )


@router.get("/words", response_model=list[SavedWord])
def list_words() -> list[SavedWord]:
    """The words saved, the newest first."""
    with get_connection() as conn:
        rows = conn.execute(f"{SAVED} ORDER BY w.saved_at DESC, w.id DESC", (page_language(),)).fetchall()
    return [_saved(row) for row in rows]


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
            f"{SAVED} WHERE w.word = ? AND w.sentence = ? AND w.article_url = ?",
            (page_language(), body.word, body.sentence, body.article_url),
        ).fetchone()
    return _saved(row)


@router.delete("/words/{word_id}", status_code=204)
def remove_word(word_id: int) -> Response:
    with get_connection() as conn:
        if not conn.execute("DELETE FROM saved_words WHERE id = ?", (word_id,)).rowcount:
            raise HTTPException(status_code=404, detail="No such word.")
    return Response(status_code=204)


PROMPT = """\
Someone who reads {language} reads an article and selects a word or short phrase in a sentence
they want explained. The sentence may be in any language. Explain the selection to them in
{language}, as a good learner's dictionary would, for the meaning it has in that sentence.

- headword: the dictionary form of the selection in the language of the sentence (a verb's
  infinitive, a noun's singular), alone, and never the form it has in the sentence when that is
  another. When the selection means what it does here only together with other words of the
  sentence (a verb whose parts are apart, a phrasal verb, an idiom), that phrase in its
  dictionary form instead; then explain the phrase.
- pronunciation: how headword is said, as a learner's dictionary of that language gives it: in
  the International Phonetic Alphabet with its stress marks, but in pinyin with tone marks for
  Chinese and in hiragana for Japanese. Just the symbols, without slashes or brackets.
- part_of_speech: in {language}, one or two words.
- meaning: in {language}, short like a dictionary entry: the meaning it has here first, then at
  most two other common ones, separated by commas.
- translation: the whole sentence translated into natural {language}, keeping its meaning and
  tone; an empty string when the sentence is already in {language}.

Reply with a single JSON object matching this schema, and nothing else:
{schema}"""


def _explain(word: str, sentence: str, language: str) -> Explanation:
    reply = complete(
        PROMPT.format(language=language, schema=Explanation.model_json_schema()),
        f"Sentence: {sentence}\nSelected: {word}",
        max_tokens=1000,
        response_format={"type": "json_object"},
        reasoning_effort="low",
    )
    found = parse_json_reply(reply, Explanation)
    found.pronunciation = found.pronunciation.strip().strip("/[]").strip()
    return found


@router.post("/words/explain", response_model=Explanation)
def explain_word(body: WordInSentence) -> Explanation:
    """What a word means in its sentence, in the language of the pages. Kept once explained, so
    a word is asked for once in each sentence and language."""
    key = (page_language(), body.word, body.sentence)
    with get_connection() as conn:
        row = conn.execute(
            "SELECT explained FROM word_explanations WHERE language = ? AND word = ? AND sentence = ?", key
        ).fetchone()
    if row:
        return Explanation.model_validate_json(row["explained"])
    try:
        found = _explain(body.word, body.sentence, LANGUAGE_NAMES[key[0]])
    except LLMError as e:
        raise HTTPException(status_code=502, detail=f"Could not explain the word: {e}") from e
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO word_explanations (language, word, sentence, explained) VALUES (?, ?, ?, ?)",
            (*key, found.model_dump_json()),
        )
    return found

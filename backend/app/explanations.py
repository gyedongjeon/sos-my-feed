"""What the AI model says a word means, in the language of the pages, for the meaning it has in
its sentence."""

import json

from .db import get_connection
from .llm import LLMError, complete, parse_json_reply
from .problem import Problem
from .settings import LANGUAGE_NAMES, page_language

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

# headword: the word's dictionary form, or that of the phrase it is part of, in the sentence's
# language. translation: the whole sentence in the language of the pages; "" when it is already
# in that language.
SCHEMA = {'properties': {'headword': {'minLength': 1, 'title': 'Headword', 'type': 'string'},
                'pronunciation': {'default': '', 'title': 'Pronunciation', 'type': 'string'},
                'part_of_speech': {'default': '', 'title': 'Part Of Speech', 'type': 'string'},
                'meaning': {'minLength': 1, 'title': 'Meaning', 'type': 'string'},
                'translation': {'default': '', 'title': 'Translation', 'type': 'string'}},
 'required': ['headword', 'meaning'],
 'title': 'Explanation',
 'type': 'object'}


def _check(reply: dict) -> dict:
    """The parts of an explanation in a reply."""
    found = {part: reply.get(part, "") for part in SCHEMA["properties"]}
    if not all(isinstance(text, str) for text in found.values()) or not all(found[part] for part in SCHEMA["required"]):
        raise LLMError("The model returned a reply in an unexpected format: not an explanation")
    return found


def _explain(word: str, sentence: str, language: str) -> dict:
    reply = complete(
        PROMPT.format(language=language, schema=SCHEMA),
        f"Sentence: {sentence}\nSelected: {word}",
        max_tokens=1000,
        response_format={"type": "json_object"},
        reasoning_effort="low",
    )
    found = _check(parse_json_reply(reply))
    found["pronunciation"] = found["pronunciation"].strip().strip("/[]").strip()
    return found


def explain_word(word: str, sentence: str) -> dict:
    """What a word means in its sentence, in the language of the pages. Kept once explained, so
    a word is asked for once in each sentence and language."""
    key = (page_language(), word, sentence)
    with get_connection() as conn:
        row = conn.execute(
            "SELECT explained FROM word_explanations WHERE language = ? AND word = ? AND sentence = ?", key
        ).fetchone()
    if row:
        return json.loads(row["explained"])
    try:
        found = _explain(word, sentence, LANGUAGE_NAMES[key[0]])
    except LLMError as e:
        raise Problem(502, f"Could not explain the word: {e}") from e
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO word_explanations (language, word, sentence, explained) VALUES (?, ?, ?, ?)",
            (*key, json.dumps(found, ensure_ascii=False)),
        )
    return found

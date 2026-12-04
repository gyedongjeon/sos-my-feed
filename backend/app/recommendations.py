"""Feeds of the directory the AI model recommends for what the reader says they like to read.

The directory is too long to show the model whole, so it is asked twice: first for the topics and
words that what the reader said is about, which narrow the feeds of the language to the
candidates; then for the candidates to recommend, by their numbers, with why. Only feeds of the
directory can be recommended, never an address the model makes up.
"""

from . import directory
from .db import get_connection
from .llm import LLMError, complete, parse_json_reply
from .problem import Problem
from .settings import LANGUAGE_NAMES, page_language

# How many feeds the model is shown, and how many it may recommend.
CANDIDATES = 120
MOST = 10

NARROW_PROMPT = """\
Someone tells a feed reader app what they like to read. Name what it is about, to find feeds for
them in a directory of news sites, magazines, newsletters, and blogs:

- topics: those of this list that fit, most fitting first: {topics}
- keywords: up to 12 short words or names a feed about it would have in its title or
  description, in English and in {language}.

Reply with a single JSON object, and nothing else:
{{"topics": ["..."], "keywords": ["..."]}}"""

PICK_PROMPT = """\
Someone tells a feed reader app what they like to read. Recommend them up to {most} feeds from
the numbered list, those that fit best first. Recommend only feeds that fit; fewer, or none, is
better than ones that do not. A feed fits for what its articles are about, not for who publishes
it: a recipe site's engineering blog is about software, not cooking. Prefer a mix of kinds (news, magazines, newsletters, blogs) when
they fit equally.

For each, give its number and why it fits them, in one short sentence in {reader_language}.

Reply with a single JSON object, and nothing else:
{{"picks": [{{"id": 1, "reason": "..."}}]}}"""


def subscribed() -> set[str]:
    """The addresses subscribed to already, which are not recommended again."""
    with get_connection() as conn:
        return {row["url"] for row in conn.execute("SELECT url FROM feeds")}


def _texts(found: object) -> list[str]:
    if not isinstance(found, list) or not all(isinstance(item, str) for item in found):
        raise LLMError("The model returned a reply in an unexpected format: not a list of words")
    return found


def _candidates(feeds: list[dict], topics: list[str], keywords: list[str]) -> list[dict]:
    """The feeds most about the topics and words named, in the directory's order among equals;
    the first of the language when none is."""
    words = [word.casefold() for word in keywords if word.strip()]

    def score(feed: dict) -> int:
        text = f"{feed['title']} {feed['about']}".casefold()
        return 2 * len(set(topics) & set(feed["topics"])) + sum(word in text for word in words)

    scored = [(score(feed), index, feed) for index, feed in enumerate(feeds)]
    matching = [feed for points, _, feed in sorted(scored, key=lambda item: (-item[0], item[1])) if points]
    return (matching or feeds)[:CANDIDATES]


def _line(number: int, feed: dict) -> str:
    about = f" | {feed['about']}" if feed["about"] else ""
    return f"{number}. {feed['title']} | {feed['url']} | {feed['kind']}, {' '.join(feed['topics'])}{about}"


def _recommend(interests: str, language: str) -> list[dict]:
    known = subscribed()
    feeds = [feed for feed in directory.feeds(language) if feed["url"] not in known]
    narrowed = parse_json_reply(complete(
        NARROW_PROMPT.format(topics=", ".join(directory.TOPICS), language=LANGUAGE_NAMES[language]),
        f"What they like to read: {interests}",
        max_tokens=500,
        response_format={"type": "json_object"},
        reasoning_effort="low",
    ))
    topics = [topic for topic in _texts(narrowed.get("topics")) if topic in directory.TOPICS]
    candidates = _candidates(feeds, topics, _texts(narrowed.get("keywords")))
    listing = "\n".join(_line(number, feed) for number, feed in enumerate(candidates, 1))
    picked = parse_json_reply(complete(
        PICK_PROMPT.format(most=MOST, reader_language=LANGUAGE_NAMES[page_language()]),
        f"What they like to read: {interests}\n\nFeeds:\n{listing}",
        max_tokens=2000,
        response_format={"type": "json_object"},
        reasoning_effort="low",
    ))
    picks = picked.get("picks")
    if not isinstance(picks, list):
        raise LLMError("The model returned a reply in an unexpected format: no picks")
    chosen: list[dict] = []
    for pick in picks:
        number = pick.get("id") if isinstance(pick, dict) else None
        reason = pick.get("reason") if isinstance(pick, dict) else None
        # A number of the list, once; the model may give others, or text.
        if type(number) is not int or not 1 <= number <= len(candidates) or not isinstance(reason, str):
            continue
        feed = candidates[number - 1]
        if any(found["url"] == feed["url"] for found in chosen):
            continue
        chosen.append({**feed, "reason": reason.strip()})
        if len(chosen) == MOST:
            break
    return chosen


def recommend(interests: str, language: str) -> list[dict]:
    """Feeds in a language for what the reader likes to read, each with why, best first."""
    try:
        return _recommend(interests, language)
    except LLMError as e:
        raise Problem(502, f"Could not recommend feeds: {e}") from e

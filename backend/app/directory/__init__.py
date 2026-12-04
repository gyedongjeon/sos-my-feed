"""The directory of feeds the app knows, in each language of the pages: news sites, magazines,
newsletters, and blogs, by what they are about. The popular feeds offered to start from are among
them (`featured`); the AI model recommends from all of them.

Each language has a module of its own (`ko.py`, `zh_hans.py`, …) listing its feeds as rows of
(title, address, kind, topics separated by spaces, what it is about in a line, featured). The
addresses are checked by reading their newest articles as the reader does: see
`scripts/check_directory.py`.
"""

from importlib import import_module

KINDS = ("news", "magazine", "newsletter", "blog")

# What a feed is mostly about, as the popular feeds are chosen by. `general` is top stories.
TOPICS = ("general", "world", "business", "tech", "science", "sports", "culture")

LANGUAGES = ("en", "ko", "ja", "zh-Hans", "zh-Hant", "es", "fr", "de", "it", "pt",
             "pl", "ru", "uk", "tr", "vi", "th", "id", "hi", "bn")

_read: dict[str, list[dict]] = {}


def module_name(language: str) -> str:
    return language.lower().replace("-", "_")


def feeds(language: str) -> list[dict]:
    """The feeds in a language, in the order of their module, as the pages are given them."""
    if language not in _read:
        rows = import_module(f"{__name__}.{module_name(language)}").FEEDS
        _read[language] = [
            dict(title=title, url=url, language=language, kind=kind, topics=topics.split(), about=about, featured=featured)
            for title, url, kind, topics, about, featured in rows
        ]
    return [dict(feed, topics=list(feed["topics"])) for feed in _read[language]]

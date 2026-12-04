"""Reads the newest articles of the feeds of the directory as the reader does, and names those
whose articles cannot be read: behind a paywall, refusing the app, or gone.

    cd backend && uv run python scripts/check_directory.py [language …] [--new FILE.json]

With languages, only theirs are read; with `--new`, the feeds of a JSON list of
{title, url, language} are read instead, as candidates for the directory. It reaches the
network, so it is run by hand when the directory changes, not by the tests.
"""

import json
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import directory  # noqa: E402
from app.articles import read_article  # noqa: E402
from app.feeds import download  # noqa: E402

# The articles read of each feed, and the text below which, at the median, a feed is not read:
# a notice to subscribe or accept cookies, or a headline alone.
ARTICLES = 5
SHORTEST = 400


def verdict(lengths: list[int | None]) -> str | None:
    """Why a feed cannot be read, from the length of the text read of each of its newest
    articles (None for one that could not be fetched); None when it can be."""
    if not lengths:
        return "no articles"
    read = [length for length in lengths if length is not None]
    if len(read) * 2 < len(lengths):
        return "most articles refused"
    if statistics.median(read) < SHORTEST:
        return "only a notice or a few words"
    if len(read) >= 3 and len(set(read)) == 1 and read[0] < 1500:
        return "the same short text for every article"
    return None


def check(feed: dict) -> tuple[dict, str | None]:
    try:
        articles = download(feed["url"])["articles"][:ARTICLES]
    except Exception as error:  # noqa: BLE001 - any failure leaves the feed out
        return feed, f"feed: {type(error).__name__}"
    lengths = []
    for article in articles:
        try:
            blocks = read_article(article["url"])["blocks"]
            lengths.append(sum(len(block.get("text", "")) for block in blocks))
        except Exception:  # noqa: BLE001
            lengths.append(None)
    return feed, verdict(lengths)


def main(arguments: list[str]) -> int:
    if arguments[:1] == ["--new"]:
        feeds = json.loads(Path(arguments[1]).read_text(encoding="utf-8"))
    else:
        feeds = [feed for language in (arguments or directory.LANGUAGES) for feed in directory.feeds(language)]
    with ThreadPoolExecutor(24) as pool:
        results = list(pool.map(check, feeds))
    unreadable = [(feed, why) for feed, why in results if why]
    for feed, why in unreadable:
        print(f"{feed['language']}\t{feed['title']}\t{feed['url']}\t{why}")
    print(f"{len(feeds) - len(unreadable)} of {len(feeds)} readable", file=sys.stderr)
    return 1 if unreadable else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

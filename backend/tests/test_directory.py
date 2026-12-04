"""The directory of feeds the app knows, by language: news sites, magazines, and blogs."""

from urllib.parse import urlsplit

from app import directory

PAGE_LANGUAGES = ["en", "ko", "ja", "zh-Hans", "zh-Hant", "es", "fr", "de", "it", "pt",
                  "pl", "ru", "uk", "tr", "vi", "th", "id", "hi", "bn"]


def test_it_has_feeds_in_every_language_of_the_pages():
    for language in PAGE_LANGUAGES:
        assert directory.feeds(language), language


def test_it_lists_each_address_once_as_a_web_address():
    urls = [feed["url"] for language in PAGE_LANGUAGES for feed in directory.feeds(language)]
    assert len(set(urls)) == len(urls)
    for url in urls:
        assert urlsplit(url).scheme in ("https", "http") and urlsplit(url).hostname, url


def test_every_feed_has_a_name_a_known_kind_and_known_topics():
    for language in PAGE_LANGUAGES:
        for feed in directory.feeds(language):
            assert feed["title"].strip(), feed
            assert feed["language"] == language
            assert feed["kind"] in directory.KINDS, feed
            assert feed["topics"] and set(feed["topics"]) <= set(directory.TOPICS), feed


def test_every_language_has_popular_feeds_to_start_from():
    for language in PAGE_LANGUAGES:
        assert any(feed["featured"] for feed in directory.feeds(language)), language


def test_the_popular_feeds_are_about_the_topics_they_are_chosen_by():
    for language in PAGE_LANGUAGES:
        for feed in directory.feeds(language):
            if feed["featured"]:
                assert set(feed["topics"]) <= set(directory.POPULAR_TOPICS), feed


def test_personal_blogs_are_not_among_the_popular_feeds():
    blogs = [feed for language in PAGE_LANGUAGES for feed in directory.feeds(language) if feed["kind"] == "blog"]
    assert blogs
    assert not any(feed["featured"] for feed in blogs)


def test_the_feeds_of_a_language_are_listed(client):
    listed = client.get("/api/directory", params={"language": "ko"}).json()
    assert listed == directory.feeds("ko")
    assert set(listed[0]) == {"title", "url", "language", "kind", "topics", "about", "featured"}


def test_only_the_popular_feeds_are_listed_when_asked(client):
    listed = client.get("/api/directory", params={"language": "en", "featured": "true"}).json()
    assert listed and all(feed["featured"] for feed in listed)
    assert len(listed) < len(directory.feeds("en"))


def test_a_language_the_pages_do_not_have_is_refused(client):
    assert client.get("/api/directory", params={"language": "sv"}).status_code == 422
    assert client.get("/api/directory").status_code == 422


def checker():
    """The script that reads the directory's feeds, loaded without running it."""
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "scripts" / "check_directory.py"
    spec = importlib.util.spec_from_file_location("check_directory", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_feed_whose_articles_read_is_kept():
    assert checker().verdict([2400, 900, 3100, None, 1800]) is None


def test_a_feed_whose_articles_are_mostly_refused_is_not():
    assert checker().verdict([5000, None, None, None, 4000]) == "most articles refused"


def test_a_feed_of_notices_or_headlines_is_not():
    assert checker().verdict([209, 209, 209, 209, 209]) == "only a notice or a few words"
    assert checker().verdict([960, 960, 960, 960]) == "the same short text for every article"
    assert checker().verdict([]) == "no articles"

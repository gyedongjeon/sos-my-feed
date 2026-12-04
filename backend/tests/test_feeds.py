"""Reading RSS and Atom feeds."""

import pytest

from email.message import Message

from app import feeds
from app.feeds import feed_address, feed_links, parse_feed
# Taken before each test blocks the network through it, for the one test that checks it.
from app.feeds import fetch_public as real_fetch_public


def test_atom_relative_article_link():
    feed = parse_feed(
        b'<feed xmlns="http://www.w3.org/2005/Atom"><title>Lab</title>'
        b'<entry><title>Note</title><link href="/note"/></entry></feed>',
        "https://example.org/feed",
    )
    assert feed["articles"][0]["url"] == "https://example.org/note"


def test_rss_preserves_publication_date_and_strips_summary_markup():
    feed = parse_feed(
        b"""<rss><channel><title>News</title><item>
        <title>Report</title><link>https://example.org/report</link>
        <pubDate>Tue, 24 Nov 2026 16:00:00 GMT</pubDate>
        <description><![CDATA[<p>Latest news</p>]]></description>
        </item></channel></rss>""",
        "https://example.org/rss",
    )
    article = feed["articles"][0]
    assert article["summary"] == "Latest news"
    assert article["date"] == "Tue, 24 Nov 2026 16:00:00 GMT"


def test_html_page_is_rejected():
    with pytest.raises(ValueError):
        parse_feed(b"<html><body/></html>", "https://example.org")


def test_the_feeds_a_page_names_are_found_in_its_head():
    page = b"""<html><head>
        <link rel="stylesheet" href="/style.css">
        <link rel="alternate" type="text/html" hreflang="ko" href="/ko/">
        <link rel="alternate" type="application/rss+xml" title="Posts" href="/feed.xml">
        <link rel="Alternate feed" type="application/atom+xml" href="https://example.org/atom">
        </head><body><a rel="alternate" type="application/rss+xml" href="/not-a-link-element">x</a></body></html>"""
    assert feed_links(page, "https://www.example.org/blog/post") == [
        "https://www.example.org/feed.xml",
        "https://example.org/atom",
    ]


def test_a_page_that_names_no_feed_has_none():
    assert feed_links(b"<html><head><title>Plain</title></head></html>", "https://example.org") == []


def html_page(monkeypatch, page: bytes, content_type: str = "text/html"):
    headers = Message()
    headers["Content-Type"] = content_type
    monkeypatch.setattr(feeds, "fetch_public", lambda url: (page, url, headers))


def test_the_feed_of_a_page_is_the_first_it_names(monkeypatch):
    html_page(monkeypatch, b'<head><link rel="alternate" type="application/rss+xml" href="/rss"></head>')
    assert feed_address("https://example.org/blog") == "https://example.org/rss"


def test_what_is_not_a_page_names_no_feed(monkeypatch):
    html_page(monkeypatch, b'<link rel="alternate" type="application/rss+xml" href="/rss">', "image/png")
    assert feed_address("https://example.org/picture") is None


def test_requests_name_the_app_in_a_form_sites_accept(monkeypatch):
    """Some sites refuse a bare client name; the app names itself the way feed readers do."""
    import http.client
    import socket

    sent = {}

    def request(self, method, path, headers=None, **kwargs):
        sent.update(headers or {})
        raise OSError("stop before the network")

    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(None, None, None, None, ("93.184.215.14", 443))])
    monkeypatch.setattr(http.client.HTTPConnection, "request", request)
    with pytest.raises(OSError):
        real_fetch_public("https://example.org/feed")
    assert sent["User-Agent"] == "Mozilla/5.0 (compatible; SOS-My-Feed/0.1; +https://github.com/sosmyapp/sos-my-feed)"

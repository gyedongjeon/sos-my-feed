"""The library: pages from no feed, kept with their text to be read like the articles of a feed."""

from email.message import Message

import pytest

from app import articles

ESSAY = b'<head><meta property="og:title" content="An essay"></head><article><p>The essay begins.</p></article>'


@pytest.fixture
def web(monkeypatch):
    """A web where each address answers the page given for it, and any other cannot be reached."""
    pages = {"https://example.org/essay": ESSAY}

    def fetch(url):
        if url not in pages:
            raise OSError("offline")
        headers = Message()
        headers["Content-Type"] = "text/html"
        return pages[url], url, headers

    monkeypatch.setattr(articles, "fetch_public", fetch)
    return pages


def save(client, url="https://example.org/essay"):
    return client.post("/api/pages", json={"url": url})


def test_a_saved_page_is_listed_with_its_title_unread(client, web):
    response = save(client)
    assert response.status_code == 201
    saved = response.json()
    assert saved["url"] == "https://example.org/essay"
    assert saved["title"] == "An essay"
    assert saved["read"] is False
    assert saved["saved_at"]
    assert client.get("/api/pages").json() == [saved]


def test_a_saved_page_keeps_its_text(client, web):
    page_id = save(client).json()["id"]
    web["https://example.org/essay"] = b"<article><p>Changed since.</p></article>"
    assert client.get(f"/api/pages/{page_id}/text").json() == {
        "title": "An essay",
        "blocks": [{"kind": "paragraph", "text": "The essay begins."}],
    }


def test_a_page_that_cannot_be_read_is_not_saved(client, web):
    assert save(client, "https://example.org/gone").status_code == 502
    assert client.get("/api/pages").json() == []


def test_a_page_is_saved_once(client, web):
    save(client)
    assert save(client).status_code == 409
    assert len(client.get("/api/pages").json()) == 1


def test_the_newest_page_is_listed_first(client, web):
    web["https://example.org/later"] = b"<head><title>Later</title></head><article><p>Text.</p></article>"
    save(client)
    save(client, "https://example.org/later")
    assert [page["title"] for page in client.get("/api/pages").json()] == ["Later", "An essay"]


def test_a_page_is_marked_read_and_unread(client, web):
    page_id = save(client).json()["id"]
    assert client.put(f"/api/pages/{page_id}/read", json={"read": True}).status_code == 204
    assert client.get("/api/pages").json()[0]["read"] is True
    client.put(f"/api/pages/{page_id}/read", json={"read": False})
    assert client.get("/api/pages").json()[0]["read"] is False


def test_a_removed_page_is_no_longer_listed(client, web):
    page_id = save(client).json()["id"]
    assert client.delete(f"/api/pages/{page_id}").status_code == 204
    assert client.get("/api/pages").json() == []
    assert client.delete(f"/api/pages/{page_id}").status_code == 404


def test_a_page_that_is_not_there_is_reported(client, web):
    assert client.get("/api/pages/7/text").status_code == 404
    assert client.put("/api/pages/7/read", json={"read": True}).status_code == 404


@pytest.mark.parametrize("body", [{}, {"url": ""}, {"url": "x" * 2001}, {"url": 3}])
def test_a_page_needs_an_address(client, web, body):
    assert client.post("/api/pages", json=body).status_code == 422


@pytest.mark.parametrize("body", [{}, {"read": "yes"}, {"read": 1}])
def test_a_page_is_marked_with_true_or_false(client, web, body):
    page_id = save(client).json()["id"]
    assert client.put(f"/api/pages/{page_id}/read", json=body).status_code == 422


def test_a_page_is_saved_under_the_title_given_for_it(client, web):
    response = client.post("/api/pages", json={"url": "https://example.org/essay", "title": "As the feed calls it"})
    assert response.json()["title"] == "As the feed calls it"
    assert client.get(f"/api/pages/{response.json()['id']}/text").json()["title"] == "As the feed calls it"


@pytest.mark.parametrize("title", [3, "x" * 501])
def test_a_title_given_for_a_page_is_text_of_a_reasonable_length(client, web, title):
    assert client.post("/api/pages", json={"url": "https://example.org/essay", "title": title}).status_code == 422


def test_a_page_is_read_from_the_start_at_first(client, web):
    assert save(client).json()["position"] == 0


def test_how_far_a_page_was_read_is_kept(client, web):
    page_id = save(client).json()["id"]
    assert client.put(f"/api/pages/{page_id}/position", json={"position": 0.4}).status_code == 204
    assert client.get("/api/pages").json()[0]["position"] == 0.4
    client.put(f"/api/pages/{page_id}/position", json={"position": 1})
    assert client.get("/api/pages").json()[0]["position"] == 1


@pytest.mark.parametrize("body", [{}, {"position": -0.1}, {"position": 1.5}, {"position": "half"}, {"position": True}])
def test_how_far_a_page_was_read_is_between_its_start_and_end(client, web, body):
    page_id = save(client).json()["id"]
    assert client.put(f"/api/pages/{page_id}/position", json=body).status_code == 422


def test_how_far_a_page_that_is_not_there_was_read_is_reported(client, web):
    assert client.put("/api/pages/7/position", json={"position": 0.5}).status_code == 404


def test_a_library_saved_before_positions_were_kept_gains_them(tmp_path, monkeypatch):
    import sqlite3

    from app import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "old.db")
    with sqlite3.connect(db.DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE saved_pages (id INTEGER PRIMARY KEY, url TEXT NOT NULL UNIQUE, title TEXT NOT NULL,"
            " blocks TEXT NOT NULL, read INTEGER NOT NULL DEFAULT 0, saved_at TEXT NOT NULL DEFAULT '')"
        )
        conn.execute("INSERT INTO saved_pages (url, title, blocks) VALUES ('https://example.org/a', 'A', '[]')")
    conn.close()
    db.init_db()
    with db.get_connection() as conn:
        assert conn.execute("SELECT position FROM saved_pages").fetchone()[0] == 0

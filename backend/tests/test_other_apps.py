"""The other apps of the series, listed by the site."""

import json
from email.message import Message

import pytest

from app import other_apps

SITE = "https://sosmy.app"
SVG = b"<svg xmlns='http://www.w3.org/2000/svg'/>"


def listed(slug, **changes):
    return {
        "slug": slug,
        "name": f"SOS My {slug.title()}",
        "tagline": "A tagline",
        "summary": "A summary.",
        "url": f"{SITE}/ko/{slug}/",
        "icon": f"{SITE}/icons/{slug}.svg",
        "platforms": ["macOS"],
        **changes,
    }


@pytest.fixture
def site(monkeypatch):
    """The site by address; what is missing from it cannot be reached."""
    pages, moved, asked = {}, {}, []

    def fetch(address):
        asked.append(address)
        if address not in pages:
            raise OSError("unreachable")
        return pages[address], moved.get(address, address), Message()

    def serve(*apps, locale="ko", icons=True):
        pages[f"{SITE}/api/v1/apps/{locale}.json"] = json.dumps({"apps": apps}).encode()
        if icons:
            pages.update({app["icon"]: SVG for app in apps if isinstance(app, dict) and "icon" in app})

    monkeypatch.setattr(other_apps, "fetch_public", fetch)
    monkeypatch.setattr(other_apps, "_loaded", {})
    serve.asked, serve.pages, serve.moved = asked, pages, moved
    return serve


def ask(client, locale="ko"):
    return client.get("/api/other-apps", params={"locale": locale})


def test_other_apps_are_listed_without_this_one(client, site):
    site(listed("interview"), listed("language"), listed("feed"))
    reply = ask(client)
    assert reply.status_code == 200
    assert [app["slug"] for app in reply.json()] == ["interview", "language"]


def test_icon_comes_with_the_list(client, site):
    site(listed("language"))
    app = ask(client).json()[0]
    assert app["icon"].startswith("data:image/svg+xml;base64,")
    assert app["name"] == "SOS My Language"


def test_app_is_listed_without_an_icon_that_cannot_be_loaded(client, site):
    site(listed("language"), icons=False)
    assert ask(client).json()[0]["icon"] is None


def test_list_is_loaded_once_for_each_language(client, site):
    site(listed("language"))
    site(listed("language"), locale="en")
    for locale in ("ko", "ko", "en"):
        ask(client, locale)
    assert [address for address in site.asked if address.endswith(".json")] == [
        f"{SITE}/api/v1/apps/ko.json",
        f"{SITE}/api/v1/apps/en.json",
    ]


def test_unreachable_site_is_reported_and_asked_again(client, site):
    assert ask(client).status_code == 502
    site(listed("language"))
    assert ask(client).status_code == 200


@pytest.mark.parametrize("page", [b"<html>", b"[]", b"{}", b'{"apps": 1}', b"\xff"])
def test_reply_that_is_not_a_list_is_reported(client, site, page):
    site.pages[f"{SITE}/api/v1/apps/ko.json"] = page
    assert ask(client).status_code == 502


def test_app_that_cannot_be_read_is_left_out(client, site):
    broken = listed("broken")
    del broken["name"]
    site(broken, "text", listed("language", later_field=1))
    assert [app["slug"] for app in ask(client).json()] == ["language"]


@pytest.mark.parametrize("url", ["http://sosmy.app/language/", "https://sosmy.app.example/", "javascript:alert(1)"])
def test_app_that_leads_away_from_the_site_is_left_out(client, site, url):
    site(listed("language", url=url))
    assert ask(client).json() == []


def test_icon_from_elsewhere_is_not_loaded(client, site):
    site(listed("language", icon="https://example.org/icon.svg"))
    assert ask(client).json()[0]["icon"] is None
    assert "https://example.org/icon.svg" not in site.asked


def test_icon_the_site_redirects_elsewhere_is_not_shown(client, site):
    site(listed("language"))
    site.moved[f"{SITE}/icons/language.svg"] = "https://example.org/icon.svg"
    assert ask(client).json()[0]["icon"] is None


def test_list_the_site_redirects_elsewhere_is_reported(client, site):
    site(listed("language"))
    site.moved[f"{SITE}/api/v1/apps/ko.json"] = "https://example.org/ko.json"
    assert ask(client).status_code == 502


@pytest.mark.parametrize("locale", ["", "../x", "ko.json", "KO", "ko/../en"])
def test_language_that_is_no_code_is_refused(client, site, locale):
    assert ask(client, locale).status_code == 422
    assert site.asked == []

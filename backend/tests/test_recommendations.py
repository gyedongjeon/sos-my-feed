"""Feeds of the directory recommended by the AI model for what the reader says they like."""

import json

import pytest

from app import directory, recommendations


@pytest.fixture
def model(monkeypatch):
    """A model that first names topics and keywords, then picks feeds by their numbers; the
    test says what it replies (`replies`), and the requests it was sent are kept (`asked`)."""
    state = {"asked": [], "replies": []}

    def complete(system, user, **params):
        state["asked"].append({"system": system, "user": user})
        return json.dumps(state["replies"][len(state["asked"]) - 1])

    monkeypatch.setattr(recommendations, "complete", complete)
    return state


def listed(user: str) -> dict[int, str]:
    """The candidates the model was shown, by number: the address on each numbered line."""
    found = {}
    for line in user.splitlines():
        number, _, rest = line.partition(". ")
        if number.isdigit():
            found[int(number)] = rest.split(" | ")[1]
    return found


def recommend(client, interests="AI and machine learning research", language="en"):
    return client.post("/api/directory/recommend", json={"language": language, "interests": interests})


def test_feeds_are_recommended_with_why_in_the_order_the_model_gives(client, model):
    model["replies"] = [{"topics": ["tech"], "keywords": ["AI"]}, {"picks": [{"id": 2, "reason": "Two"}, {"id": 1, "reason": "One"}]}]
    response = recommend(client)
    assert response.status_code == 200
    shown = listed(model["asked"][1]["user"])
    feeds = {feed["url"]: feed for feed in directory.feeds("en")}
    assert response.json() == [
        {**feeds[shown[2]], "reason": "Two"},
        {**feeds[shown[1]], "reason": "One"},
    ]


def test_what_the_reader_said_reaches_the_model_both_times(client, model):
    model["replies"] = [{"topics": [], "keywords": []}, {"picks": []}]
    recommend(client, interests="marathon training and running shoes")
    assert all("marathon training and running shoes" in asked["user"] for asked in model["asked"])


def test_only_feeds_shown_to_the_model_are_recommended_once_each(client, model):
    model["replies"] = [{"topics": ["tech"], "keywords": []}, {"picks": [
        {"id": 1, "reason": "a"}, {"id": 1, "reason": "again"}, {"id": 99999, "reason": "made up"}, {"id": "2", "reason": "text"},
    ]}]
    assert [feed["reason"] for feed in recommend(client).json()] == ["a"]


def test_at_most_ten_feeds_are_recommended(client, model):
    model["replies"] = [{"topics": ["tech"], "keywords": []}, {"picks": [{"id": n, "reason": str(n)} for n in range(1, 30)]}]
    assert len(recommend(client).json()) == 10


def test_the_candidates_are_those_about_the_topics_and_words_named(client, model):
    model["replies"] = [{"topics": ["sports"], "keywords": []}, {"picks": []}]
    recommend(client)
    shown = set(listed(model["asked"][1]["user"]).values())
    about_sports = {feed["url"] for feed in directory.feeds("en") if "sports" in feed["topics"]}
    assert shown and shown <= about_sports


def test_every_feed_of_the_language_is_a_candidate_when_nothing_matches(client, model):
    model["replies"] = [{"topics": [], "keywords": ["zzzz-nothing-matches"]}, {"picks": []}]
    recommend(client, language="ko")
    shown = set(listed(model["asked"][1]["user"]).values())
    korean = [feed["url"] for feed in directory.feeds("ko")]
    assert shown == set(korean[: recommendations.CANDIDATES])


def test_feeds_subscribed_to_are_not_recommended(client, model, monkeypatch):
    first = directory.feeds("en")[0]["url"]
    monkeypatch.setattr(recommendations, "subscribed", lambda: {first})
    model["replies"] = [{"topics": [], "keywords": []}, {"picks": []}]
    recommend(client)
    assert first not in listed(model["asked"][1]["user"]).values()


def test_why_is_said_in_the_language_of_the_pages(client, model):
    client.put("/api/settings", json={"language": "ko"})
    model["replies"] = [{"topics": [], "keywords": []}, {"picks": []}]
    recommend(client)
    assert "Korean" in model["asked"][1]["system"]


def test_a_reply_that_is_not_one_is_a_failure(client, model):
    model["replies"] = [{"topics": "tech"}, {"picks": []}]
    assert recommend(client).status_code == 502


def test_without_a_model_nothing_is_recommended(client):
    response = recommend(client)
    assert response.status_code == 502
    assert "Settings" in response.json()["detail"]


def test_what_the_reader_said_must_be_said_and_short(client, model):
    assert recommend(client, interests="").status_code == 422
    assert recommend(client, interests="x" * 501).status_code == 422
    assert recommend(client, language="sv").status_code == 422

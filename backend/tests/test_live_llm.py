"""A few requests to a real LLM, to catch what mocks cannot: a prompt the model no longer
follows, a changed provider API, a retired model name.

Left out of a normal run. With a key in `.env.local` (see `.env.example`):

    uv run --env-file .env.local pytest -m live

Replies differ every time, so these tests check the shape of a reply, never its wording.
"""

import os
import re

import pytest

from app import explanations, llm, providers
from conftest import KEY_VARIABLES

pytestmark = pytest.mark.live


def test_the_model_answers_the_settings_test(client):
    assert client.post("/api/settings/llm/test").status_code == 204


def test_an_english_word_is_explained_in_korean_with_the_sentence_translated(client):
    client.put("/api/settings", json={"language": "ko"})
    response = client.post(
        "/api/words/explain",
        json={"word": "gave", "sentence": "She finally gave up smoking after ten years."},
    )
    assert response.status_code == 200, response.text
    explained = response.json()
    # Explained as the phrase it is part of, in its dictionary form.
    assert explained["headword"].lower() == "give up"
    assert re.search("[가-힣]", explained["meaning"]) and re.search("[가-힣]", explained["translation"])
    assert not explained["pronunciation"].startswith("/")


def test_a_word_in_the_language_of_the_pages_has_no_translation(client):
    response = client.post("/api/words/explain", json={"word": "harbour", "sentence": "The boats left the harbour."})
    assert response.status_code == 200, response.text
    assert response.json()["translation"] == ""


def test_the_model_is_asked_without_litellm(monkeypatch):
    """As the Android app asks it. Its form of the request is ours, so only a real answer shows it holds."""
    model = os.environ["LLM_MODEL"]
    key = os.environ[KEY_VARIABLES[model.split("/")[0]]]
    monkeypatch.setattr(llm, "send", providers.send)
    monkeypatch.setattr(llm, "llm_config", lambda: (model, key))
    explained = explanations.explain_word("gave", "She finally gave up smoking after ten years.")
    assert explained["headword"].lower() == "give up"


def test_feeds_are_recommended_from_the_directory_with_why_in_korean(client):
    from app import directory

    client.put("/api/settings", json={"language": "ko"})
    response = client.post("/api/directory/recommend", json={"language": "en", "interests": "space exploration and astronomy"})
    assert response.status_code == 200, response.text
    recommended = response.json()
    assert 1 <= len(recommended) <= 10
    known = {feed["url"] for feed in directory.feeds("en")}
    assert all(feed["url"] in known and re.search("[가-힣]", feed["reason"]) for feed in recommended)

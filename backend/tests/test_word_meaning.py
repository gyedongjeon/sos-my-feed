"""A word explained by the AI model, in the language of the pages, for the meaning it has in its sentence."""

import json

import pytest

from app import explanations

REPLY = {
    "headword": "harbour",
    "pronunciation": "/ˈhɑːbə/",
    "part_of_speech": "명사",
    "meaning": "항구, 피난처",
    "translation": "배들이 새벽에 항구를 떠났다.",
}
SENTENCE = "The boats left the harbour at dawn."


@pytest.fixture
def model(monkeypatch):
    """A model that answers with REPLY, and the requests it was sent."""
    asked = []

    def complete(system, user, **params):
        asked.append({"system": system, "user": user})
        return json.dumps(REPLY)

    monkeypatch.setattr(explanations, "complete", complete)
    return asked


def explain(client, word="harbour", sentence=SENTENCE):
    return client.post("/api/words/explain", json={"word": word, "sentence": sentence})


def test_a_word_is_explained_in_the_language_of_the_pages(client, model):
    client.put("/api/settings", json={"language": "ko"})
    response = explain(client)
    assert response.status_code == 200
    assert response.json() == {**REPLY, "pronunciation": "ˈhɑːbə"}
    assert "Korean" in model[0]["system"]
    assert "harbour" in model[0]["user"] and SENTENCE in model[0]["user"]


def test_pages_in_no_chosen_language_have_words_explained_in_english(client, model):
    explain(client)
    assert "in English" in model[0]["system"]


def test_both_scripts_of_chinese_are_named_to_the_model(client, model):
    client.put("/api/settings", json={"language": "zh-Hant"})
    explain(client)
    assert "Traditional Chinese" in model[0]["system"]


def test_a_word_is_asked_for_once_in_each_sentence_and_language(client, model):
    explain(client)
    explain(client)
    assert len(model) == 1
    explain(client, sentence="A harbour at night.")
    client.put("/api/settings", json={"language": "ko"})
    explain(client)
    assert len(model) == 3


def test_a_saved_word_is_listed_with_its_explanation_once_explained(client, model):
    article = {"article_url": "https://example.org/harbour", "article_title": "Boats", "source": "News"}
    client.post("/api/words", json={"word": "harbour", "sentence": SENTENCE, **article})
    assert client.get("/api/words").json()[0]["explanation"] is None
    explain(client)
    assert client.get("/api/words").json()[0]["explanation"]["meaning"] == REPLY["meaning"]
    # Shown in another language, it waits to be explained in that one.
    client.put("/api/settings", json={"language": "ja"})
    assert client.get("/api/words").json()[0]["explanation"] is None


def test_without_a_model_a_word_is_not_explained(client):
    response = explain(client)
    assert response.status_code == 502
    assert "Settings" in response.json()["detail"]


def test_a_reply_that_is_not_an_explanation_is_reported(client, monkeypatch):
    monkeypatch.setattr(explanations, "complete", lambda *args, **params: "Harbour means a port.")
    response = explain(client)
    assert response.status_code == 502
    assert "unexpected format" in response.json()["detail"]


def test_a_word_to_explain_must_be_in_its_sentence(client, model):
    assert explain(client, word="boat", sentence="The harbour.").status_code == 422
    assert model == []

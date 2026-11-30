"""The reader's list of words: a word chosen in an article, kept with its sentence and article."""

ARTICLE = {
    "article_url": "https://example.org/harbour",
    "article_title": "Boats at dawn",
    "source": "Example News",
}


def save(client, word: str, sentence: str, **article):
    return client.post("/api/words", json={"word": word, "sentence": sentence, **ARTICLE, **article})


def test_a_saved_word_is_listed_with_its_sentence_and_article(client):
    response = save(client, "harbour", "The boats left the harbour at dawn.")
    assert response.status_code == 201
    saved = response.json()
    assert client.get("/api/words").json() == [saved]
    assert saved["word"] == "harbour"
    assert saved["sentence"] == "The boats left the harbour at dawn."
    assert {key: saved[key] for key in ARTICLE} == ARTICLE
    assert saved["saved_at"]


def test_a_word_saved_again_from_the_same_sentence_of_the_same_article_is_kept_once(client):
    first = save(client, "harbour", "The boats left the harbour.").json()
    again = save(client, "harbour", "The boats left the harbour.").json()
    assert again["id"] == first["id"]
    save(client, "harbour", "The boats left the harbour.", article_url="https://example.org/other")
    save(client, "harbour", "A harbour at night.")
    assert len(client.get("/api/words").json()) == 3


def test_the_newest_word_is_listed_first(client):
    save(client, "boats", "The boats left.")
    save(client, "left", "The boats left.")
    assert [word["word"] for word in client.get("/api/words").json()] == ["left", "boats"]


def test_a_removed_word_is_no_longer_listed(client):
    saved = save(client, "harbour", "The harbour.").json()
    assert client.delete(f"/api/words/{saved['id']}").status_code == 204
    assert client.get("/api/words").json() == []
    assert client.delete(f"/api/words/{saved['id']}").status_code == 404


def test_a_word_is_trimmed_and_must_be_in_its_sentence(client):
    assert save(client, " harbour ", " The harbour. ").json()["word"] == "harbour"
    assert save(client, "boat", "The harbour.").status_code == 422
    assert save(client, "", "The harbour.").status_code == 422
    assert save(client, "harbour", "The harbour.", article_url="").status_code == 422

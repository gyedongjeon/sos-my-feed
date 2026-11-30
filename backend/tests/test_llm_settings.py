"""The AI model that explains words, and its API key, chosen on the Settings page."""

import litellm
import pytest

from app import llm


def test_no_model_is_set_up_at_first(client):
    assert client.get("/api/settings/llm").json() == {"model": None, "source": None, "key_hint": None}


def test_saved_key_is_never_sent_back(client):
    response = client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-flash-lite", "api_key": "secret-key-1234"})
    assert response.json() == {"model": "gemini/gemini-3.1-flash-lite", "source": "app", "key_hint": "1234"}
    assert "secret" not in client.get("/api/settings/llm").text
    assert "secret" not in client.get("/api/settings").text


def test_a_model_needs_a_key_unless_the_saved_one_is_for_the_same_provider(client):
    assert client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-flash-lite"}).status_code == 422
    client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-flash-lite", "api_key": "key-1234"})
    assert client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-pro"}).json()["key_hint"] == "1234"
    assert client.put("/api/settings/llm", json={"model": "anthropic/claude-haiku-5-5"}).status_code == 422


def test_a_model_is_written_as_provider_and_name(client):
    assert client.put("/api/settings/llm", json={"model": "gemini", "api_key": "key"}).status_code == 422


def test_a_removed_model_falls_back_to_the_environment(client, monkeypatch):
    client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-flash-lite", "api_key": "key-1234"})
    monkeypatch.setenv("LLM_MODEL", "openai/gpt-4o-mini")
    assert client.delete("/api/settings/llm").json() == {"model": "openai/gpt-4o-mini", "source": "env", "key_hint": None}


def test_the_saved_model_is_called_with_its_key(client, monkeypatch):
    client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-flash-lite", "api_key": "key-1234"})
    calls = []

    def completion(**params):
        calls.append(params)
        return litellm.ModelResponse(choices=[{"message": {"role": "assistant", "content": "OK"}}])

    monkeypatch.setattr(litellm, "completion", completion)
    assert client.post("/api/settings/llm/test").status_code == 204
    assert calls[0]["model"] == "gemini/gemini-3.1-flash-lite"
    assert calls[0]["api_key"] == "key-1234"


def test_a_test_without_a_model_says_how_to_set_one_up(client):
    response = client.post("/api/settings/llm/test")
    assert response.status_code == 502
    assert "Settings" in response.json()["detail"]


def test_a_rejected_key_is_reported(client, monkeypatch):
    client.put("/api/settings/llm", json={"model": "gemini/gemini-3.1-flash-lite", "api_key": "wrong"})

    def completion(**params):
        raise litellm.AuthenticationError("bad key", llm_provider="gemini", model="gemini-3.1-flash-lite")

    monkeypatch.setattr(litellm, "completion", completion)
    response = client.post("/api/settings/llm/test")
    assert response.status_code == 502
    assert "API key" in response.json()["detail"]


def test_a_reply_in_a_code_fence_is_read(monkeypatch):
    class Shape(llm.BaseModel):
        ok: bool

    assert llm.parse_json_reply('```json\n{"ok": true}\n```', Shape).ok
    with pytest.raises(llm.LLMError):
        llm.parse_json_reply("not json", Shape)

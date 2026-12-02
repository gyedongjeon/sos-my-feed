"""What the Android app calls the backend through. That it answers as HTTP does is checked by
the tests of the requests themselves, which run over both (see conftest.py)."""

import subprocess
import sys
from pathlib import Path

from app import bridge, subscriptions

BACKEND = Path(__file__).parent.parent


def test_the_bridge_needs_only_python_itself():
    """Pydantic and LiteLLM are not built for Android."""
    script = (
        "import sys\n"
        "for name in ('fastapi', 'pydantic', 'pydantic_core', 'litellm', 'starlette'):\n"
        "    sys.modules[name] = None\n"
        "import app.bridge\n"
    )
    done = subprocess.run([sys.executable, "-c", script], cwd=BACKEND, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_an_address_the_app_does_not_have_is_not_found():
    assert bridge.handle("GET", "/api/nothing").status == 404
    assert bridge.handle("DELETE", "/api/feeds").status == 404
    assert bridge.handle("GET", "/api/settings/llm").status == 404


def test_a_body_that_is_not_json_is_refused():
    for body in (None, "", "{", "[]", "null"):
        assert bridge.handle("POST", "/api/feeds", body).status == 422


def test_a_value_of_the_wrong_type_is_refused():
    assert bridge.handle("POST", "/api/feeds", '{"url": 1}').status == 422
    assert bridge.handle("PUT", "/api/feeds/1/read", '{"urls": [1], "read": true}').status == 422
    assert bridge.handle("PUT", "/api/settings", '{"reader_tutorial_seen": "perhaps"}').status == 422
    assert bridge.handle("PUT", "/api/settings", '{"reader_size": true}').status == 422


def test_an_unexpected_failure_is_answered(monkeypatch):
    def broken():
        raise RuntimeError("a path on the phone")

    monkeypatch.setattr(subscriptions, "list_feeds", broken)
    answer = bridge.handle("GET", "/api/feeds")
    assert answer.status == 500
    assert b"path on the phone" not in answer.body

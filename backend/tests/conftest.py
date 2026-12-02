"""Shared test setup: every test runs on its own empty data folder and never reaches the network."""

import os
import shutil
import tempfile
from pathlib import Path

# The app reads these when it is imported, so they are set before any `app` import.
_ROOT = Path(tempfile.mkdtemp(prefix="sos-my-feed-tests-"))
os.environ["SOS_MY_FEED_DATA_DIR"] = str(_ROOT / "data")
os.environ["SOS_MY_FEED_FRONTEND_DIST"] = str(_ROOT / "dist")
# LiteLLM loads a `.env` file from the working folder when it is imported, unless it is told it
# runs in production. Tests must not depend on what a developer keeps in `backend/.env`.
os.environ["LITELLM_MODE"] = "PRODUCTION"
# The model for the tests that call a real LLM (`-m live`); every other test runs without one.
LIVE_MODEL = os.environ.get("LLM_MODEL", "").strip() or "gemini/gemini-3.1-flash-lite"
os.environ.pop("LLM_MODEL", None)

import litellm  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import articles, other_apps, subscriptions  # noqa: E402
from app.db import init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.paths import DATA_DIR, FRONTEND_DIST  # noqa: E402


def _no_network(*args, **kwargs):
    raise AssertionError("A test tried to reach the network; mock the call instead.")


# The environment variable LiteLLM reads the API key from, by provider.
KEY_VARIABLES = {
    "gemini": "GEMINI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
}


@pytest.fixture(autouse=True)
def isolated(monkeypatch, request):
    """A fresh database and data folder, with fetching feeds and articles and the LLM blocked
    unless mocked."""
    # Not ignoring errors: a file that cannot be removed (on Windows, one that is still open)
    # would quietly carry one test's data into the next.
    if DATA_DIR.exists():
        shutil.rmtree(DATA_DIR)
    shutil.rmtree(FRONTEND_DIST, ignore_errors=True)
    init_db()
    monkeypatch.setattr(subscriptions, "download", _no_network)
    monkeypatch.setattr(articles, "fetch_public", _no_network)
    monkeypatch.setattr(other_apps, "fetch_public", _no_network)
    if request.node.get_closest_marker("live"):
        # The one kind of test that is allowed to reach a real model.
        variable = KEY_VARIABLES.get(LIVE_MODEL.split("/")[0])
        if not variable or not os.environ.get(variable, "").strip():
            pytest.skip(f"No API key for {LIVE_MODEL}: set {variable or 'the provider key'} to run the live tests.")
        monkeypatch.setenv("LLM_MODEL", LIVE_MODEL)
    else:
        monkeypatch.setattr(litellm, "completion", _no_network)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

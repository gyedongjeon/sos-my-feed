"""Shared test setup: every test runs on its own empty data folder and never reaches the network."""

import os
import shutil
import tempfile
from json import dumps
from pathlib import Path
from urllib.parse import urlencode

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

import httpx  # noqa: E402
import litellm  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import articles, bridge, feeds, other_apps, subscriptions  # noqa: E402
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
    monkeypatch.setattr(feeds, "fetch_public", _no_network)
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


class BridgeClient:
    """Makes the requests of the tests over the bridge, as the Android app does."""

    def request(self, method, path, json=None, content=None, params=None, headers=None):
        if params:
            path += "?" + urlencode(params)
        body = dumps(json) if json is not None else content.decode() if isinstance(content, bytes) else content
        answer = bridge.handle(method, path, body)
        return httpx.Response(answer.status, content=answer.body, headers=answer.headers)

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)

    def put(self, path, **kwargs):
        return self.request("PUT", path, **kwargs)

    def delete(self, path, **kwargs):
        return self.request("DELETE", path, **kwargs)


# What only the desktop has: the pages served over HTTP, and (live) the real models through LiteLLM.
HTTP_ONLY = {"test_app", "test_live_llm"}


def pytest_generate_tests(metafunc):
    """Every test of a request runs over HTTP and over the bridge, which must answer alike."""
    if "client" in metafunc.fixturenames:
        http_only = metafunc.module.__name__.split(".")[-1] in HTTP_ONLY
        metafunc.parametrize("client", ["http"] if http_only else ["http", "bridge"], indirect=True)


@pytest.fixture
def client(request):
    if request.param == "bridge":
        yield BridgeClient()
        return
    with TestClient(app) as test_client:
        yield test_client

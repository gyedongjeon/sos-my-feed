---
title: "feat: explain words with an AI model on Android"
date: 2026-12-02
branch: feat/android-ai
request-source: Claude Code, 2026-12-02
---

## Request

Let the reader enter an AI model's key in the Android app as well.

## Changes

- **Structure**: what asks a model is separated from LiteLLM (`via_litellm.py`) and from Pydantic. The schema in the prompt is written out as Pydantic wrote it. The desktop app still uses LiteLLM.
- **`backend/app/providers.py`** asks Google Gemini, Anthropic, OpenAI, and OpenRouter directly, with Python alone. LiteLLM and several packages it needs have no Android builds; building them for every update was rejected.
    - The hosts are fixed, redirects are not followed, and the key is kept out of every error.
    - A request refused with 400 is made once more without the options not every model takes.
- **Bridge**: the model's settings and the explaining of words, tested over both HTTP and the bridge. On Android a provider that cannot be asked is refused.
- **Pages**: the AI settings are shown in the Android app, without "Other (LiteLLM)". In all 19 languages the key is now said to be stored "on this device" (AI translations outside English and Korean).
- As on the desktop, the key is stored unencrypted in the app's database; on Android that is in the app's private storage, left out of backups.

- **Card of a word**: found on a phone, where a long explanation pushed the button to save the word off the screen. On a phone the card is now a sheet along the bottom, or the top for a word low on the screen, at most half as high; held sideways, a panel on the side the word is not on. In a larger window it stays by the word and within the window. The explanation scrolls and the buttons stay. Where it goes is decided once per word (`wordPlace.ts`), so it does not jump when the explanation comes. Laying the text out at another width puts it away.

## Verification

- `test_providers.py` was run first without the code and failed; so was the test of an untrusted certificate, a fault found in review.
- Backend `uv run pytest`; frontend `npm test`, `npm run build`, and `frontend/tests/article_reader.py`; Android unit tests, lint, and build.
- `pytest -m live` against Gemini, which now also asks without LiteLLM.
- On an Android 16 emulator: the four providers are offered, and each refused a made-up key with the app's message.
- The requester tried it on a phone: the key was saved and words were explained. The sheet that answers their report was checked by `wordPlace.test.ts` and `article_reader.py` (both run first to see them fail), and on the emulator with a made-up long explanation, a word high and low on the screen, and the button pressed.
- Not checked: the sheet on a real phone, and real replies from Anthropic, OpenAI, and OpenRouter without LiteLLM.

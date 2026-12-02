---
title: "feat: add an Android app"
date: 2026-12-02
branch: feat/android
request-source: Claude Code, 2026-12-02
---

## Request

Make an Android version, and keep Android's generated files out of the repository. Decided on being asked: reuse the Python backend, leave the AI model out of the first version, and publish an APK on GitHub Releases.

## Changes

- **Backend, structure**: the work is separated from the FastAPI routes (`routes/`). pydantic-core, LiteLLM, and some of what LiteLLM needs have no Android builds on PyPI or from Chaquopy, so they cannot be in the app.
- **`backend/app/bridge.py`** answers the same requests with Python alone. Every test of a request outside the AI model runs over both HTTP and the bridge, so their checks cannot drift apart unnoticed.
- **`android/`**: a WebView shows the built pages. Requests come over a message port given only to the pages' own origin and main frame; no local port is opened, which other apps could reach. Links open in the browser, files are saved and chosen through Android's own screens, and the back button closes a card, then the article, then goes back.
    - Rejected: porting the backend to Kotlin (two copies of the article reading and the address checks), and a client of the desktop backend (needs a computer left on, and authentication).
- **Pages**: in the app, requests and files go through `native.ts`; the AI settings are left out.
- **Fixes found on the phone**, which also apply to other touch or narrow screens: a headline no longer leaves the first page empty, pictures are lower on narrow screens, and a word held on a touch screen opens its card.
- **CI and release**: an Android job in both. The release job needs the signing secrets described in `versioning.md`; until they are set it fails and adds no app.
- **`.gitignore`**: Android builds, caches, the local SDK path, and signing keys. The Gradle wrapper is kept, as Gradle recommends.

## Verification

- Backend `uv run pytest`; frontend `npm test`, `npm run build`, and `frontend/tests/article_reader.py`; desktop `npm test` and `npx tsc --noEmit`; Android unit tests, lint, and builds.
- On an Android 16 emulator (arm64): subscribed to a live feed, read an article with its pictures, turned pages, looked up and saved a word, went back step by step, reopened with the subscriptions kept, was refused a private address, exported OPML also when the app was ended while choosing the file, and opened an outside link. A release build signed with a throwaway key installed and started.
- The debug APK was also tried by the requester, who reported that it works; on what device was not recorded.
- The desktop app was started from this branch (`npm run dev`): its backend answered the requests for feeds, settings, words, the model's settings, and OPML.
- Not checked by the author: a real phone, Android 8 to 15, choosing a file for OPML import, saving an article as Markdown, playing a video, and the GitHub jobs, which have not run.

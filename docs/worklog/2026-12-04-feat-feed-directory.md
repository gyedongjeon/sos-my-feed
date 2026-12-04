---
title: "feat: keep a directory of feeds in the backend, with the popular feeds among them"
date: 2026-12-04
branch: feat/feed-directory
request-source: Claude Code, 2026-12-04
---

## Request

Build a database of feeds of our own: as wide as possible, sites with RSS feeds in each language, by topic, personal blogs included. The AI model will recommend feeds from it. **Browse popular feeds** shows only readable news sites (#53).

This is the base: where the directory lives, its form, the check of its feeds, and the popular feeds moved into it. Filling it out, and recommending from it, come in the next PRs.

## Changes

- **Where it lives**:
    - `backend/app/directory/` holds a module of feeds for each of the 19 languages, `__init__.py` reads them, and `GET /api/directory?language=…[&featured=true]` lists them, over HTTP and the bridge.
    - It is in the backend because recommending with the model runs there, on the desktop and on Android alike.
    - The feeds are Python modules rather than JSON because the desktop app and the Android app package the backend's `.py` files. Android's packaging now includes `app/directory/*.py`; the desktop's already took `app/**/*.py`.
- **Its form**: each feed is a row of these fields:
    - title, address;
    - kind (`news`, `magazine`, `newsletter`, `blog`);
    - topics;
    - what it is about, in a line, for the model, filled in as the directory grows;
    - whether it is among the popular feeds (`featured`).
- **What it holds now (674)**:
    - The popular feeds of `catalog.ts` (`featured`), as news.
    - The 85 personal blogs #53 took out of the popular feeds, as `blog`, under the other topic each had, never featured.
- **The check**:
    - `backend/scripts/check_directory.py` reads the five newest articles of every feed, as the reader does, and names those that cannot be read.
    - Its judgement is `verdict`, the rule #53 used.
    - It reaches the network, so it is run by hand, not by the tests.
    - Run on all 684, it named 10, which are left out:
        - four blogs (Vitalik Buterin, Money Stuff, 어쩐지 오늘은, সচলায়তন);
        - six news feeds (The Times of Israel, El País · Tecnología, AS, Puls Biznesu, Hürriyet · Teknoloji, Dân trí · Thể thao). These were near the line in #53 or failed now.
- **Frontend**:
    - `catalog.ts` no longer lists feeds. It keeps the topics, the type, and the filtering by interest (`recommend`), and `popularFeeds` asks the backend once a language.
    - **Browse popular feeds** loads the language chosen and says so when the list cannot be loaded (`catalog.loadFailed`, in all 19 languages).
- Both READMEs give the new count of popular feeds (593). The README describes the directory and its check, and adding a language names the directory.

## Verification

- `cd backend && uv run pytest` (292 passed). New tests check that:
    - every language has feeds, and popular ones among them;
    - each address appears once, as a web address;
    - kinds and topics are known;
    - blogs are never popular;
    - the request lists a language's feeds and only the popular ones when asked, and refuses an unknown or missing language, over HTTP and the bridge;
    - `verdict` keeps a readable feed, and refuses one whose articles are refused or are notices.
- `cd frontend && npm test` (234 tests): `popularFeeds` asks for the language's popular feeds once, and `recommend` filters by interest. `npm run build` passes.
- `frontend/tests/article_reader.py` passes.
- `cd android && ./gradlew testDebugUnitTest lintDebug assembleDebug` passes, and `app/directory/` is in the APK's `app.imy`.

---
title: "feat: show the other SOS apps in Settings"
date: 2026-12-02
branch: feat/more-apps
request-source: Claude Code, 2026-12-02
---

## Request

Recommend the other apps of the SOS series in Settings, following `sos-my-language`.

## Changes

- **Backend**: `GET /api/other-apps?locale=` reads the list the site serves at `https://sosmy.app/api/v1/apps/<locale>.json` and the icons, leaves out this app, and keeps the list in memory until the app is closed. Icons are handed to the page as data addresses, so the page itself asks the site for nothing.
    - It reads through `fetch_public`, as everything the backend fetches. An entry that cannot be read, or whose link is not on `https://sosmy.app/`, is left out; an icon from elsewhere, or a reply redirected elsewhere, is not used.
- **Settings**: a "More SOS apps" card after "Recommend this app", in the reader's language, left out when the list cannot be loaded. Unlike `sos-my-language`, it does not wait for an AI model, which is optional here.
- **Links** open in the browser and carry `utm_campaign=app_list`; the parts shared with the recommend link were named first in a commit of their own.
- **Texts** in all 19 languages, from `sos-my-language` (AI translations outside English and Korean). The READMEs say what is asked of the site.

## Verification

- `backend/tests/test_other_apps.py`, `frontend/src/stores/otherApps.test.ts`, and the Settings part of `frontend/tests/article_reader.py` were run first without the code they test and failed. The test of `tagged` came after the structural change that named it.
- Backend `uv run pytest` (108); frontend `npm test` (163) and `npm run build`; desktop `npm test` (49) and `npx tsc --noEmit`; `frontend/tests/article_reader.py`.
- All 19 lists answer 200. Settings was opened in Chrome in Korean against the live list: both other apps came, with their tagged links.
- Not checked: the card in the desktop app.

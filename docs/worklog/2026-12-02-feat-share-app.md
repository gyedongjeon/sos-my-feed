---
title: "feat: add a link to recommend the app"
date: 2026-12-02
branch: feat/share-app
request-source: Claude Code, 2026-12-02
---

## Request

Add a way to recommend the app to a friend, following the one in `sos-my-language`.

## Changes

- Settings has a "Recommend this app" card with a button that copies the link. The plain address is shown next to it, to copy by hand if copying fails.
- The link leads to the app's page on sosmy.app in the reader's language. All 19 languages have a page there; the Chinese ones are in lower case (`zh-hans`, `zh-hant`).
- The link carries `utm_source=sos-my-feed`, `utm_medium=referral`, and `utm_campaign=app_share`, as in `sos-my-language`. No identifier of the reader is included, and the app sends nothing itself.
- The desktop app refused every permission, so a link could not be copied. It now allows `clipboard-sanitized-write` (`desktop/src/permissions.ts`). Unlike `sos-my-language`, only for the app's own page: the reader embeds YouTube and Vimeo players, which have no need of the clipboard.
- Texts in all 19 languages, taken from `sos-my-language` except `settings.shareBody`, which is written for this app. All but English and Korean are AI translations.
- README and README.ko describe it.

## Verification

- The new tests were run first without the change and failed: `frontend/src/share.test.ts`, `desktop/tests/permissions.test.ts`, and the Settings part of `frontend/tests/article_reader.py` (copying is stubbed there, both working and refused).
- Frontend `npm test` (159) and `npm run build`; desktop `npm test` (49) and `npx tsc --noEmit`; backend `uv run pytest` (86); `frontend/tests/article_reader.py`.
- All 19 addresses answer 200 on the live site.
- A minimal Electron page: `clipboard.writeText` asks for `clipboard-sanitized-write` from the main frame, and is refused when denied.
- Not checked: the packaged app, and a real copy to the clipboard.

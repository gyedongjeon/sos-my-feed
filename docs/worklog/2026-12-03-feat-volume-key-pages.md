---
title: "feat: turn pages with the volume keys on Android"
date: 2026-12-03
branch: feat/volume-key-pages
request-source: Claude Code, 2026-12-03
---

## Request

Many readers of the Android app use e-book readers: let the volume keys turn pages, besides touch. Volume up was expected to be the previous page and volume down the next; check the convention.

## Changes

- In the Android app, volume down turns to the next page of an open article and volume up to the previous one. KOReader maps the keys the same way (`event_map.lua`).
- **View settings** has a switch for it, shown only in the Android app, as Kindle, Kobo, and Play Books have one. It is on by default, since e-book readers are what it is for. It is saved as `reader_volume_keys`.
- The page tells the app when it wants the keys (`takeVolumeKeys`); the app then consumes them (`VolumeKeys.kt`) and calls `window.sosTurn`, which does what Page Down and Page Up do. Otherwise Android changes the volume as before: outside an article, when switched off, and once a video of the article was played, as its sound needs the keys.
- A held key turns one page. The release of a key belongs to whatever its press did, so closing an article meanwhile does not change the volume.
- Lint's `RestrictedApi` is suppressed on `dispatchKeyEvent` only: the method is Android's own, and only androidx marks its override.

## Verification

- Backend `pytest`, frontend `npm test` and `npm run build`, and `article_reader.py` (with a stand-in for the app: keys taken, given back, pages turned, taps unchanged) pass.
- Android `testDebugUnitTest lintDebug assembleDebug` pass.
- On a phone with Android 13, with key events sent over adb: down and up turned the pages and left the volume, a held key turned one page, taps turned pages as before, and the volume changed outside an article and with the switch off. The requester tried it on the phone too.
- Not tried on an e-book reader, nor with a video playing on a device (the browser test covers that the keys are given back).

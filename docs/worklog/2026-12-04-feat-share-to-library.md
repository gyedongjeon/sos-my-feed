---
title: "feat: keep a page shared with the app in the library"
date: 2026-12-04
branch: feat/share-to-library
request-source: Claude Code, 2026-12-04
---

## Request

Let pages that have no feed be read in the book-style reader too. This is the third of four steps: hand a page to the app from elsewhere, by Android's **Share** or by dropping a link on the desktop app.

## Changes

- **One way in for every platform**: the pages take `/library?save=<text>`. The library takes the first web address out of the text, keeps the page (or finds it if it is kept already), and opens it in the reader. Then it drops the query, so going back or reloading does not save it again.
  - `pages.keep` in the store does the saving or finding. `firstAddress` in the new `shared.ts` takes the address out of a text such as "A title https://… via News" and leaves out closing punctuation.
  - The reader is keyed by the page, so a page shared while another is open replaces it.
- **Android**: `MainActivity` takes `ACTION_SEND` of `text/plain` and loads the pages at that path. `Shared.path` builds it, and has JUnit tests. The activity is now `singleTask`, so a link shared while the app is open goes to the running app (`onNewIntent`), which loads its pages again at the library, instead of starting a second copy inside the sharing app.
- **Desktop and browser**: a link dropped anywhere on the app (`App.vue`) goes to that path, using the first address of `text/uri-list`, or else of the text. A drop into a text field is left to the field. Until now, a link dropped on the Electron window made it leave the app for the site.
- Considered and rejected:
  - Handling the Android share in the page through a message from the app. On a cold start the page is not loaded yet when the intent comes in, and a path works the same for every platform.
  - Electron's own `will-navigate`. Handling the drop in the page covers the browser too.
- Both READMEs describe sharing.

## Verification

- `cd frontend && npm test`: `shared.test.ts` covers the address in a shared text and in a dropped link, and `pages.test.ts` covers `keep` (saving, taking the address out of a text, finding without asking, a failure).
- `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_shared` opens `/library?save=Read this: https://www.example.org/essay.` and finds the page open, with the query gone from the address. It then dispatches a drop of a `text/uri-list` on the feed page and finds the same page open, kept once.
- `cd android && ./gradlew testDebugUnitTest lintDebug`: `SharedTest` passes. Lint reports the same warnings as on `main` and nothing new.
- Not tried on a device or an emulator: the share sheet and `onNewIntent` are checked only by building and the unit test of the path.

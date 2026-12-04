---
title: "feat: browse web pages inside the Android app and read their articles"
date: 2026-12-04
branch: feat/android-browser
request-source: Claude Code, 2026-12-04
---

## Request

Add a browser to the app: browse the web inside it, and turn the article of the page shown into the book-style reader with one tap. This is the second step, for Android, after the desktop app (#47). Pages and the bar are the same `/browse` route; only what shows the web pages differs.

## Changes

- **Frontend**:
    - `nativeBrowser` in `native.ts` gives `/browse` the Android app's browser through the app's port, as `{ browse: { open | place | go | tell } }` messages.
    - The app says what the browser shows by calling `window.sosBrowsed`.
    - `inAppBrowser` returns it in the Android app, so **My library** offers **Open** there too.
- **Android**:
    - A second WebView in the same frame, over the pages, made the first time it is needed and hidden until placed.
    - The place the pages give in CSS pixels is turned into screen pixels by the display's density (`Browsing.place`); anything not a valid place hides it.
    - It has JavaScript and DOM storage, as sites need, no file or content access, and no port to the app: `addWebMessageListener` is set on the app's WebView only.
    - It opens `http`/`https` only, and never the app's own host (`Browsing.opensInside`). A request to that host from within it is answered with 403 rather than the app's files.
    - Load start and finish, history, and title changes are told to the pages.
    - **Back** closes what the pages have open first, as before. Then it goes back in the browser while the browser is shown and can, before going back in the pages.
    - Loading the pages anew hides the browser until they place it again.
- Unlike the desktop app, the Android browser shares the WebView's cookie jar with the app's pages. Storage is still per origin, and the app's origin is never loaded in the browser, so sites cannot reach the app's data. Separate profiles (androidx.webkit `MULTI_PROFILE`) were left out: they need a newer WebView than the app asks for.
- Both READMEs name Android and the back button.

## Verification

- `cd frontend && npm test` (234 tests): new tests check that the Android app's browser is given there, the messages for open, place, hide, and back, and that `sosBrowsed` reaches those listening only until they stop. `npm run build` passes.
- `cd android && ./gradlew testDebugUnitTest lintDebug`: new `BrowsingTest` checks what opens inside (web pages, not the app's host, `intent:`, `file:`, `javascript:`) and places (scaling and rounding by density, and refused places). Lint reports the same findings as `main`; a new `UseKtx` finding was fixed.
- Not checked on a phone or an emulator: none was available here.

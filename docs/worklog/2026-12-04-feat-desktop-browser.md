---
title: "feat: browse web pages inside the desktop app and read their articles"
date: 2026-12-04
branch: feat/desktop-browser
request-source: Claude Code, 2026-12-04
---

## Request

Add a browser to the app: browse the web inside it, and turn the article of the page shown into the book-style reader with one tap. The article is read by its address through the backend (`fetch_public`), as any page is, rather than from what the browser shows. This is the first step, for the desktop app; Android and the links to originals follow.

## Changes

- **Frontend**:
    - `browser.ts` describes the browser the app gives the pages (`window.sosBrowser`: `open`, `place`, `go`, `listen`) and `browsable`, which takes an address typed without its scheme (`example.org` → `https://example.org/`) and refuses anything that is not a web address.
    - A new route, `/browse?url=…` (`BrowseView.vue`), has a bar of its own: back, forward, reload or stop, the address, **Read**, the bookmark (**Save to my library**), and **Open in your browser**.
    - **Read** opens the reader on the page's address, under the title the article gives itself rather than the tab's.
    - The app's pages say where the browser goes: the stage below the bar, in CSS pixels. They hide it (`place(null)`) while something of the app is over the stage, since the browser is drawn above the pages. That covers the reader, any open dialog, and the folded menu. They also hide it on leaving the route.
    - When the app column holds the browser (`has-[.browser]`), it fills the window exactly, so nothing scrolls under it.
    - **My library** offers **Open** beside **Save** when there is a browser inside the app.
    - In a plain browser, `/browse` explains that pages open in a new tab, and links the address.
    - New texts are in all 19 languages; new icons are `reload` and `book`.
- **Desktop**:
    - The browser is an Electron `WebContentsView` in the main window, made the first time it is placed.
    - Its storage is separate (`persist:browse`), and it runs sandboxed without Node or a preload.
    - Every permission request and check is refused.
    - Navigation and redirects are kept to `http`/`https`. A link to a new window opens in the same view.
    - `preload.ts` exposes `sosBrowser` to the main window over IPC. The main process answers only messages from the window's own pages, at the backend's origin (`fromApp`), never the waiting screen before them.
    - Places are scaled by the pages' zoom (`boundsOf`), and anything not a valid place hides the browser.
    - A full reload of the app's pages hides the browser until they place it again.
- The decision to read articles by address means pages behind a login or a paywall, or drawn by scripts, may read differently or not at all in the reader. Reading what the browser shows was considered and left for later: it trusts the page's DOM and needs code on each platform.
- Both READMEs describe it.

## Verification

- `cd frontend && npm test` (231 tests): new tests check `browsable` (with and without a scheme, words, `javascript:`, `file:`, `mailto:`) and that the browser is the desktop app's or none. `npm run build` passes.
- `cd desktop && npm test` (56 tests) and `npx tsc --noEmit`: new tests check `opensInside`, `boundsOf` (rounding, zoom, refused places), and `fromApp` (other ports, other origins, the waiting screen, before the app is served).
- `frontend/tests/article_reader.py`: the new `check_browser` runs the pages with a stand-in for the desktop app's browser. It checks:
    - Opening from the library, and the place given under the bar filling the window.
    - Back, and Read in the reader with the browser hidden until it closes.
    - Keeping in the library and taking out again.
    - An address without its scheme, and an invalid one.
    - Hiding under the folded menu and on leaving.
    - The page in a plain browser.
- In the desktop app from a checkout (`npm run dev`), a Wikipedia article opened under the bar, and **Read** opened it in the reader with the browser hidden.

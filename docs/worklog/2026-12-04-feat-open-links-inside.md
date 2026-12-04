---
title: "feat: open the links to an article's page in the browser inside the app"
date: 2026-12-04
branch: feat/open-links-inside
request-source: Claude Code, 2026-12-04
---

## Request

Add a browser to the app: browse the web inside it, and turn the article of the page shown into the book-style reader with one tap. This third step connects it to the rest of the app. The links to an article's page open in the browser inside the app (#47, #48), with a choice in Settings to keep opening them in the system's browser.

## Changes

- **Setting**:
    - `links_inside`, on by default, is kept with the other settings.
    - The route takes `StrictBool`, and the bridge takes only `True`/`False`, so text such as `"yes"` is refused.
    - The settings store has `linksInside` and `setLinksInside`.
    - Settings shows **Open original pages inside the app** only where there is a browser inside the app.
- **Links**:
    - `OriginalLink.vue` is a router link to `/browse?url=…` where there is a browser inside the app and the setting is on. Otherwise it is a link to a new tab, as before.
    - It replaces every link to an article's page:
        - the icon beside each article of a feed (which still marks it read) and each page of the library;
        - **Open the original page** in the reader's menu;
        - the same link when the text could not be read;
        - **Watch on the site** for a video the site plays itself.
- **The reader closes** when one of its links opens the page inside the app. The browser is then seen, which matters when the reader was opened from the browser on the page it already shows.
- The new texts are in all 19 languages; both READMEs describe the links and the choice.

## Verification

- `cd backend && uv run pytest` (275 passed): the settings tests over HTTP and the bridge include `links_inside`. They check that it defaults to on, that it is kept and replaced, and that `"yes"` is refused.
- `cd frontend && npm test` (236 tests): new store tests check that links open inside until chosen otherwise, and that the choice is saved with the others. `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_links_inside`, with a stand-in for the desktop app's browser, checks five things:
    - The icon beside an article opens it at `/browse`.
    - The reader's link closes the reader and opens `/browse`.
    - Turning the choice off makes the link open a new tab, and turning it on again undoes that.
    - The choice is kept across loads.
    - In a plain browser there is no choice, and links open a new tab.

---
title: "feat: keep an article of a feed in the library"
date: 2026-12-04
branch: feat/save-articles
request-source: Claude Code, 2026-12-04
---

## Request

Articles of a feed worth reading again should be savable too. The request came during the work on the library for pages without a feed.

## Changes

- **Reader**: a bookmark button in the menu, **Save to my library**, keeps the open article in the library, and takes it out when pressed again (`aria-pressed`). A short note at the top says what it came to. It works the same for a page opened from the library.
- **Same library, no new table**: an article kept this way is a row of `saved_pages`, with its text as it is now. So it stays readable after it leaves its feed, which keeps only the entries a feed holds, or after it is gone from its site.
- **Title**: `POST /api/pages` takes an optional `title` (at most 500 characters), and the reader sends the feed's title for the article. The library then lists it as it was listed in the feed. Without one, the page's own title is kept as before.
- The pages store has `find` by address, ignoring `#…`. Taking the address apart is now one function, `kept`, shared by `find`, `save`, and `keep`.
- Considered and left out:
  - Sending the text the reader already has, rather than having the backend read the page again. The backend would have to check blocks sent by the page over HTTP and the bridge.
  - An article whose page cannot be read is not kept. The note says so.
- Both READMEs describe the button.

## Verification

- `cd backend && uv run pytest`: new tests save a page under a given title, and refuse a title that is not text or is too long, over HTTP and the bridge.
- `cd frontend && npm test`: new tests find a kept page by its address with or without `#…`, and send the feed's title when saving.
- `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_kept_article` keeps an article from the reader, sees the note and the pressed button, finds it in the library under its feed title, and takes it out from the reader there. It also checks that the menu, now one button longer, fits a 360-pixel phone.

---
title: "feat: keep pages from no feed in a library"
date: 2026-12-04
branch: feat/library
request-source: Claude Code, 2026-12-04
---

## Request

Let pages that have no feed be read in the book-style reader too. This is the second of four steps: a **My library** menu that keeps such pages to read later.

## Changes

- **Backend**: a new table `saved_pages` keeps a page's address, title, text (its blocks as JSON), whether it is read, and when it was saved. The module `pages.py` uses Python's own library only, so it runs on Android too. Its requests are in `routes/pages.py` and in `bridge.py`:
  - `GET /api/pages` lists the pages, newest first.
  - `POST /api/pages` reads a page through `read_article`, and so through `fetch_public`, and keeps it. It answers 502 when the page cannot be read and 409 when it is kept already.
  - `GET /api/pages/{id}/text` answers the title and text kept.
  - `PUT /api/pages/{id}/read` marks the page read or unread, with a strict `true` or `false`.
  - `DELETE /api/pages/{id}` removes it.
- **Text is kept at saving**. A page saved to read later should still be readable once it has changed, gone, or there is no connection. Re-reading it each time would also show a page other than the one saved. Pictures are still loaded through `/api/image` when read.
- **Frontend**: a `pages` store, and a **My library** page at `/library`, linked from the bar between **My feed** and **My words**. Each page in the list shows its site and the date it was saved, with the same read dot and link to the original as an article of a feed, and ✕ to remove it. Opening a page marks it read. The reader takes an optional `text` loader, so a page of the library is read from the text kept rather than fetched again.
- The offer of step 1 has a second button, **Save to my library**. Once saved, a link leads to the library.
- **The menu now folds below 768 pixels instead of 640**, in a commit of its own. With a fourth link, the German bar no longer fitted in one row at 640 pixels (`check_menu` caught it).
- Both READMEs describe the library.

## Verification

- `cd backend && uv run pytest`: `test_pages.py` runs over HTTP and the bridge. It covers saving, keeping the text after the page has changed, a page that cannot be read, saving twice, order, marking, removing, a page that is not there, and refused bodies.
- `cd frontend && npm test`: `pages.test.ts` covers loading, saving (including a duplicate, a failure, and text that is not an address), marking with roll-back, removing with roll-back, and the text kept.
- `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_library` saves a page from the offer, follows the link to the library, and opens the page with the web cut off, finding its text. It also finds the page marked read, and removes it. `check_menu` now checks one row at 320, 767, and 768 pixels in all 19 languages.

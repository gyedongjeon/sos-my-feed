---
title: "feat: open a page of the library where it was left"
date: 2026-12-04
branch: feat/reading-position
request-source: Claude Code, 2026-12-04
---

## Request

Let pages that have no feed be read in the book-style reader too. This is the second half of the fourth step: a page kept to read later opens again where the reader left it.

## Changes

- **Kept as a fraction, not a page number**: how far a page was read is kept as a number from 0 (its first page) to 1 (its last). The number of pages changes with the text size, line spacing, margins, one or two pages, and the window, so a page number would lead elsewhere next time. `readThrough` and `pageAt` in `reader.ts` convert both ways.
- **Backend**: `saved_pages` has a `position` column, listed with each page. `PUT /api/pages/{id}/position` takes a number from 0 to 1, refusing `true`, text, or anything outside. `init_db` adds the column to a library made before it, through a list of added columns (`ADDED_COLUMNS` in `db.py`), the first such change of this database.
- **Reader**: takes `startAt` and turns to that place the first time its text is laid out. It emits `progress` on each page turn. The library passes the page's position and keeps each `progress`. Keeping on each turn, rather than on closing, also holds when Android ends the app while it is in the background. A place that cannot be kept is not reported; the page opens where it was before.
- Only pages of the library are placed. Articles of a feed open at their start as before; they are read once, and the feed holds no row of its own for them.
- A known limit: pictures that load after the text is first laid out can add pages, so a long article with many pictures may open a page or so short of where it was left.
- Both READMEs describe it.

## Verification

- `cd backend && uv run pytest`: new tests check a page starts at 0, a place is kept (0.4, then 1), refused bodies (missing, below 0, above 1, text, `true`), a page that is not there (404), over HTTP and the bridge. They also check that a database made before gains the column with 0 for its pages.
- `cd frontend && npm test`: new tests check `readThrough` and `pageAt`, including a text of one page and a different number of pages. They check that the store keeps a place and asks nothing when it has not changed.
- `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_reading_place` keeps a long article, turns to page 3, closes it, reloads the app, opens it from the library, and finds page 3. With the library passing 0 instead of the page's place, the check failed.

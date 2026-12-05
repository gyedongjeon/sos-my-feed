---
title: "fix: keep each page of the reader in its place on a phone"
date: 2026-12-05
branch: fix/reader-page-drift
request-source: Claude Code chat, 2026-12-05
---

## Request

On a phone, reading an article of several pages in the reader cut off a little more of the right side of the text with each page turned. Test it and fix it.

## Changes

- The reader turned a page by sliding the text by the page's width as `clientWidth` gives it, which is rounded to a whole pixel, while the browser lays out the columns at the exact width. A phone's screen is seldom a whole number of CSS pixels wide (1080 / 2.625 = 411.43), so each page landed the rounding error further right than the one before: about 0.4 px a page, several pixels by the tenth, where the end of each line is lost past the right edge.
- `paginate` in `ArticleReader.vue` now measures the page with `getBoundingClientRect().width`, which keeps the fraction. Nothing scales the reader, so the measure is the layout width.

## Verification

- New browser check `check_pages_line_up_on_a_phone` in `frontend/tests/article_reader.py`: a phone of 393 CSS px at 2.75 device pixels, with the margin made fractional (Chrome under Playwright takes whole widths only), turns through every page and expects the lines on each to start at the left edge of the page. It failed before the fix (page 4 of 18 was off by 0.41 px, growing each page) and passes after it.
- `cd frontend && npm test` (238 passed) and `npm run build`.
- `uv run --project backend --with playwright==1.58.0 python frontend/tests/article_reader.py` passes.

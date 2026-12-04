---
title: "feat: read a page that has no feed"
date: 2026-12-04
branch: feat/read-any-page
request-source: Claude Code, 2026-12-04
---

## Request

Let pages that have no feed be read in the book-style reader too. This is the first of four steps: a page can be read once, from the subscription form, without being kept.

## Changes

- **Backend**: the answer of `POST /api/article` also has the page's `title`. It is the title the page gives for sharing (`og:title`), which leaves out the site's name, or else the page's first `<title>`. It is empty when the page has neither. The reader needed no title until now, since a feed gives one for each article.
- **Subscription form**: when the address is not a feed that can be read, the feeds store keeps it as `page`, and the page offers **Read the page** under the message. An address that is no URL at all, or is subscribed already, is not offered.
- **Reader**: an article whose title is empty takes the page's title, or else the name of its site (`siteName`, new in `reader.ts`). Words saved from the page and the Markdown export use that title too.
- The site's name stands where the feed's title stands for an article of a feed.
- Considered and left for later: offering the page after any failure, including a network error. Telling a network error from a page that is not a feed would need the backend to answer the two apart. The reader already shows when a page cannot be read.
- The Korean README describes the new step, since it covers what the app does.

## Verification

- `cd backend && uv run pytest`: the new tests take the title from `og:title` and from `<title>`, and check the title in the answer over HTTP and the bridge.
- `cd frontend && npm test`: the new tests check that the store offers the page that is not a feed, offers none after a success or for text that is not an address, and that `siteName` drops `www.`.
- `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_page_from_no_feed` types the address of a page, presses **Read the page**, and finds the page's title, site, and text in the reader. Making it expect a wrong title made it fail.

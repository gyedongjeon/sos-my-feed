---
title: "feat: subscribe to the feed a page names"
date: 2026-12-04
branch: feat/feed-discovery
request-source: Claude Code, 2026-12-04
---

## Request

Let pages that have no feed be read in the book-style reader too. This is the first half of the fourth step: before offering to read a page, find out whether it does have a feed. Many sites name their feed in their pages without linking to it anywhere a reader would see.

## Changes

- **Backend**: when the address to subscribe to is not a feed, `subscribe` asks `feed_address` for the first feed the page names. That is a `<link>` whose `rel` includes `alternate` and whose type is RSS or Atom, as browsers and feed readers find it. The app subscribes to that feed and keeps the feed's address, not the page's, so refreshing reads the feed directly. A page whose feed is subscribed to already answers 409, and one whose feed cannot be read answers 502, as before.
  - `feed_links` and `feed_address` are in `feeds.py` and fetch through `fetch_public`. Only the HTML of `text/html` and `application/xhtml+xml` answers is looked at.
- **Frontend**: the feeds store tells a 409 (`Already subscribed.`) from other failures. It says "Already subscribed." and offers no page to read, rather than "Could not load the feed".
- **Tests**: `conftest.py` now also blocks `feeds.fetch_public`. It was not blocked, and nothing used it directly until now. The one test that checks the real function (the User-Agent it sends) takes it before the block.
- Considered and rejected:
  - Fetching the page once and both parsing it as a feed and looking for links. That would change `download`, which every test and refresh mocks; a page that is not a feed costs one more request instead.
  - Letting the reader choose among several feeds a page names. The first is the site's main feed in practice.
- Both READMEs describe it.

## Verification

- `cd backend && uv run pytest`: new tests find the feeds a page names (relative and absolute, `rel` with more than one token, ignoring other types and `<a>`). They cover none for a plain page and none for a non-HTML answer. Over HTTP and the bridge, they cover subscribing through a page to its feed under the feed's address, a page whose feed is subscribed to already (409), and one whose feed cannot be read (502).
- `cd frontend && npm test`: a new test checks the 409 message and that no page is offered.
- `npm run build` passes.
- `frontend/tests/article_reader.py`: the new `check_named_feed` types a blog's page whose named feed is subscribed to already, sees "Already subscribed.", and is offered no page. The run patches `feed_address`, so it reaches no network.

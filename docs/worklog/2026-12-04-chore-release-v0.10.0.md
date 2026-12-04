---
title: "chore: release v0.10.0"
date: 2026-12-04
branch: chore/release-v0.10.0
request-source: Claude Code, 2026-12-04
---

## Request

Prepare the release of what was merged since v0.9.0, and tag it once this PR passes CI.

## Changes

Raise the version from 0.9.0 to 0.10.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.9.0:

- #40 `feat: read a page that has no feed`.
- #41 `feat: keep pages from no feed in a library`.
- #42 `feat: keep a page shared with the app in the library`.
- #43 `feat: keep an article of a feed in the library`.
- #44 `feat: subscribe to the feed a page names`.
- #45 `feat: open a page of the library where it was left`.

These are features. By `docs/git-workflow/versioning.md` this raises MINOR: 0.10.0. The database gains the table `saved_pages`; a database of an earlier version is read as before, with nothing to do by hand.

PRs #40 to #44 were merged as soon as they were opened, without waiting for their CI, to save time. #40's CI passed afterwards. #45, which ran on all of them merged, passed CI before it was merged.

After this PR is merged, tag the merge commit `v0.10.0` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.10.0` passes.
- Before the merges, on the stacked branch holding all six: `cd backend && uv run pytest` (275), `cd frontend && npm test` (226) `&& npm run build`, `frontend/tests/article_reader.py`, `cd desktop && npm test` (49) `&& npx tsc --noEmit`, and `cd android && ./gradlew testDebugUnitTest lintDebug` pass.
- CI of #45 passed: Android, backend (pytest and live LLM), desktop, frontend, and Windows.
- Not checked: the packaged desktop app, updating from v0.9.0, a signed Android build, and sharing to the app on an Android phone.

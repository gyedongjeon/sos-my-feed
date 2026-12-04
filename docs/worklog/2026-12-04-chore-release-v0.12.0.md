---
title: "chore: release v0.12.0"
date: 2026-12-04
branch: chore/release-v0.12.0
request-source: Claude Code, 2026-12-04
---

## Request

Prepare the release of what was merged since v0.11.0, and tag it once this PR passes CI.

## Changes

Raise the version from 0.11.0 to 0.12.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.11.0:

- #51 `test: wait for the reader to lay out an article before reading its page count`.
- #52 `fix: escape the addresses of feeds and articles before requesting them`.
- #53 `feat: keep only readable news sites among the popular feeds`.
- #54 `feat: keep a directory of feeds in the backend, with the popular feeds among them`.
- #55 `feat: widen the directory of feeds to about 6,500 readable feeds in 19 languages`.
- #56 `feat: recommend feeds of the directory with the AI model, and list them all`.

These include features. By `docs/git-workflow/versioning.md` this raises MINOR: 0.12.0. Nothing stored changes form; there is nothing to do by hand.

#51 to #55 were merged as soon as they were opened, without waiting for their CI, to save time. #56, which ran on all of them merged, passed CI before it was merged.

After this PR is merged, tag the merge commit `v0.12.0` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.12.0` passes.
- CI of #56 passed: Android, backend (pytest and live LLM), desktop, frontend, and Windows.
- Recommendations were tried with a real model in four languages.
- Not checked: the packaged desktop app, updating from v0.11.0, and a signed Android build.

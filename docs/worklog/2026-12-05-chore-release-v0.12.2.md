---
title: "chore: release v0.12.2"
date: 2026-12-05
branch: chore/release-v0.12.2
request-source: Claude Code chat, 2026-12-05
---

## Request

Release the fix merged since v0.12.1 once its PR has passed CI, and tag the release once this PR passes CI.

## Changes

Raise the version from 0.12.1 to 0.12.2 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.12.1:

- #60 `fix: leave advertisements, share buttons, related links, and comments out of articles`.

Only fixes: by `docs/git-workflow/versioning.md` this raises PATCH: 0.12.2. Nothing stored changes form; there is nothing to do by hand.

After this PR is merged, tag the merge commit `v0.12.2` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.12.2` passes.
- CI of #60 passed: Android, backend (pytest and live LLM), desktop, frontend, and Windows.
- Not checked: the packaged desktop app, updating from v0.12.1, and a signed Android build.

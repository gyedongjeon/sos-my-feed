---
title: "chore: release v0.12.1"
date: 2026-12-05
branch: chore/release-v0.12.1
request-source: Claude Code chat, 2026-12-05
---

## Request

Release the fix merged since v0.12.0 once its PR has passed CI, and tag the release once this PR passes CI.

## Changes

Raise the version from 0.12.0 to 0.12.1 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.12.0:

- #58 `fix: keep each page of the reader in its place on a phone`.

Only a fix: by `docs/git-workflow/versioning.md` this raises PATCH: 0.12.1. Nothing stored changes form; there is nothing to do by hand.

After this PR is merged, tag the merge commit `v0.12.1` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.12.1` passes.
- CI of #58 passed: Android, backend (pytest and live LLM), desktop, frontend, and Windows.
- Not checked: the packaged desktop app, updating from v0.12.0, and a signed Android build.

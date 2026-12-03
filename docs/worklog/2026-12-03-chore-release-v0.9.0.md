---
title: "chore: release v0.9.0"
date: 2026-12-03
branch: chore/release-v0.9.0
request-source: Claude Code, 2026-12-03
---

## Request

Prepare the release of what was merged since v0.8.1.

## Changes

Raise the version from 0.8.1 to 0.9.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.8.1:

- #36 `feat: turn pages with the volume keys on Android`.
- #37 `feat: offer and install updates on Android`.
- #38 `feat: fold the menu where there is no room`.

These are features. By `docs/git-workflow/versioning.md` this raises MINOR: 0.9.0.

In a commit of its own, the generated release notes now say which installed apps update themselves: Android apps from 0.9.0 on, and Mac apps from 0.8.1 on (earlier ones accept downloads only from the repository's old address).

After this PR is merged, tag the merge commit `v0.9.0` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.9.0` passes, and `release-notes.sh` prints the new text.
- `cd backend && uv run pytest` (208), `cd frontend && npm test` (192) `&& npm run build`, `frontend/tests/article_reader.py`, and `cd desktop && npm test` (49) `&& npx tsc --noEmit` pass.
- `cd android && ./gradlew testDebugUnitTest lintDebug` passes.
- Not checked: the packaged desktop app, updating from v0.8.1, and a signed Android build.

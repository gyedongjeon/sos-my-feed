---
title: "chore: release v0.8.1"
date: 2026-12-03
branch: chore/release-v0.8.1
request-source: Claude Code, 2026-12-03
---

## Request

Prepare the release of what was merged since v0.8.0.

## Changes

Raise the version from 0.8.0 to 0.8.1 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.8.0:

- #34 `fix: keep settings changed in quick succession`.
- #33 `fix: follow the repository to its new address`.

These are fixes only. By `docs/git-workflow/versioning.md` this raises PATCH: 0.8.1.

Mac apps up to v0.8.0 accept a download only from the repository's old address, so they are expected not to install this version by themselves: it has to be downloaded by hand once. The generated release notes say there is no need to download anything. Once the release is published, its notes are to be corrected by hand for this version.

After this PR is merged, tag the merge commit `v0.8.1` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.8.1` passes: all three files are at 0.8.1.
- `cd backend && uv run pytest` (208), `cd frontend && npm test` (180) `&& npm run build`, `frontend/tests/article_reader.py`, and `cd desktop && npm test` (49) `&& npx tsc --noEmit` pass.
- `.github/scripts/start-server-check.sh`: the server starts as the installed app starts it.
- `cd android && ./gradlew testDebugUnitTest lintDebug` passes.
- The signing secrets are still listed in the repository after its move.
- Not checked: the packaged desktop app, updating from v0.8.0, and a signed Android build.

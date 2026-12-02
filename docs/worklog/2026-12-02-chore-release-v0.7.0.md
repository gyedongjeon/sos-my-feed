---
title: "chore: release v0.7.0"
date: 2026-12-02
branch: chore/release-v0.7.0
request-source: Claude Code, 2026-12-02
---

## Request

Prepare the release of what was merged since v0.6.0.

## Changes

Raise the version from 0.6.0 to 0.7.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files.

Merged since v0.6.0:

- #27 `feat: add a link to recommend the app`.
- #28 `feat: show the other SOS apps in Settings`.

These add features, and nothing that 0.6.0 users rely on breaks: the database and the dependencies are unchanged. New to them, opening Settings asks sosmy.app for the list of the other apps; the READMEs say so.

By `docs/git-workflow/versioning.md` this raises MINOR: 0.7.0.

After this PR is merged, tag the merge commit `v0.7.0` and push the tag; the release workflow builds the installers and publishes the release.

## Verification

- `.github/scripts/check-version.sh v0.7.0` passes: all three files are at 0.7.0.
- `cd backend && uv run pytest` (108), `cd frontend && npm test` (163) `&& npm run build`, and `cd desktop && npm test` (49) `&& npx tsc --noEmit` pass.
- CI, started by hand on `main` after #28, passes, including the Windows installer.
- Not checked: the two new features in the packaged app.

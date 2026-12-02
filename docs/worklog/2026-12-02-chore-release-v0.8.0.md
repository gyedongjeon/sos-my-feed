---
title: "chore: release v0.8.0"
date: 2026-12-02
branch: chore/release-v0.8.0
request-source: Claude Code, 2026-12-02
---

## Request

Prepare the release of what was merged since v0.7.0.

## Changes

Raise the version from 0.7.0 to 0.8.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json` (version code 800).

Merged since v0.7.0:

- #30 `feat: add an Android app`.
- #31 `feat: explain words with an AI model on Android`.

These add features, and nothing that 0.7.0 users rely on breaks: the database and the dependencies of the backend are unchanged.

By `docs/git-workflow/versioning.md` this raises MINOR: 0.8.0.

After this PR is merged, tag the merge commit `v0.8.0` and push the tag; the release workflow builds the installers, publishes the release, and then adds the Windows installer and, for the first time, the signed Android app.

## Verification

- `.github/scripts/check-version.sh v0.8.0` passes: all three files are at 0.8.0.
- `cd backend && uv run pytest` (208), `cd frontend && npm test` (179) `&& npm run build`, `frontend/tests/article_reader.py`, and `cd desktop && npm test` (49) `&& npx tsc --noEmit` pass.
- `.github/scripts/start-server-check.sh`: the server starts as the installed app starts it.
- Android unit tests, lint, and a release build signed with a throwaway key, which is at 0.8.0.
- The three signing secrets are set in the repository. Not checked: that they fit together, which only the release workflow's Android job, not yet run, shows.
- Not checked: the packaged desktop app, and the live tests in CI, which skip themselves for want of `GEMINI_API_KEY` (run locally for #31).

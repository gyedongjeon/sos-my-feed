---
title: "chore: release v0.6.0"
date: 2026-11-30
branch: chore/release-v0.6.0
request-source: "project chat, 2026-11-30"
---

## Request

Prepare the release of what was merged since v0.5.0.

## Changes

Raise the version from 0.5.0 to 0.6.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files.

Merged since v0.5.0:

- #22 `feat: look up a selected word in Wiktionary or on Google`.
- #23 `feat: keep the words looked up in a list of words`: **My words**, with each word's sentence and article.
- #24 `feat: explain a looked-up word with an AI model of the reader's choice`: Settings → **AI model** (LiteLLM, the reader's own API key), with explanations in the reader and in **My words**.
- #25 `feat: call the language setting "Your language" and give it its own card`.

These add features, and nothing that 0.5.0 users rely on breaks:
- An existing `app.db` gains the `saved_words` and `word_explanations` tables when the app starts, without other steps.
- Without an AI model, everything works as before, with Wiktionary and Google links for words.

The backend now depends on LiteLLM, so the first start after the update installs more packages than before. The Windows installer was built with it in CI on #25.

By `docs/git-workflow/versioning.md` this raises MINOR: 0.6.0.

After this PR is merged, tag the merge commit `v0.6.0` and push the tag; the release workflow builds the installers and publishes the release.

## Verification

- `.github/scripts/check-version.sh v0.6.0` passes: all three files are at 0.6.0.
- `cd backend && uv run pytest`, `cd frontend && npm test && npm run build`, and `cd desktop && npm test && npx tsc --noEmit` pass.

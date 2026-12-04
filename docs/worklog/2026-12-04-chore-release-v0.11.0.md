---
title: "chore: release v0.11.0"
date: 2026-12-04
branch: chore/release-v0.11.0
request-source: Claude Code, 2026-12-04
---

## Request

Prepare the release of what was merged since v0.10.0, and tag it once this PR passes CI.

## Changes

Raise the version from 0.10.0 to 0.11.0 in the three files that carry it (`backend/pyproject.toml`, `frontend/package.json`, `desktop/package.json`) and their lock files. The Android app takes its version from `frontend/package.json`.

Merged since v0.10.0:

- #47 `feat: browse web pages inside the desktop app and read their articles`.
- #48 `feat: browse web pages inside the Android app and read their articles`.
- #49 `feat: open the links to an article's page in the browser inside the app`.

These are features. By `docs/git-workflow/versioning.md` this raises MINOR: 0.11.0. The settings gain `links_inside`, on by default; settings saved by an earlier version are read as before, with nothing to do by hand.

PRs #47 and #48 were merged as soon as they were opened, without waiting for their CI, to save time. #49, which ran on all three merged, passed CI before it was merged.

After this PR is merged, tag the merge commit `v0.11.0` and push the tag.

## Verification

- `.github/scripts/check-version.sh v0.11.0` passes.
- CI of #49 passed: Android, backend (pytest and live LLM), desktop, frontend, and Windows.
- The desktop app from a checkout opened a page in its browser and read it in the reader.
- A debug build of the Android app, installed beside the released one under another application id, was checked on a phone:
    - a page opened under the bar;
    - a link inside it was followed, and the back button went back in the browser;
    - **Read** opened the article in the reader.
- Not checked: the packaged desktop app, updating from v0.10.0, and a signed Android build.

---
title: "fix: follow the repository to its new address"
date: 2026-12-03
branch: fix/repository-move
request-source: Claude Code, 2026-12-03
---

## Request

The repository moved to the GitHub organization `sosmyapp`. Find what refers to the old address and change it.

## Changes

- The desktop app's updater (`desktop/src/update.ts`) asks `sosmyapp/sos-my-feed` for releases, and accepts downloads and links only from there.
- The backend's request name (`backend/app/feeds.py`) gives the new address.
- README and README.ko: badges, release links, and the link to SOS My Language, which moved too.
- Left as they are: the link to Re:Leaf, which did not move, and an earlier worklog that records the old address.
- Desktop apps up to v0.8.0 accept a download only from the old address, while GitHub now reports the new one. They will not install the next version by themselves: it has to be downloaded by hand once. This belongs in the next release's notes.

## Verification

- The tests were changed first and failed (three in `desktop/tests/update.test.ts`, one in `backend/tests/test_feeds.py`), then passed with the change.
- Desktop `npm test` (49) and `npx tsc --noEmit`; backend `uv run pytest` (208).
- GitHub reports the v0.8.0 release page and its downloads under the new address.
- Not checked: the updater in a packaged app. The frontend and Android sources are unchanged and their tests were not run locally; CI runs them.

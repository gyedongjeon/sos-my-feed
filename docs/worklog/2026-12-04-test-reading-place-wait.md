---
title: "test: wait for the reader's layout before counting its pages"
date: 2026-12-04
branch: test/reading-place-wait
request-source: Claude Code, 2026-12-04
---

## Request

The release workflow for v0.11.0 failed in the browser test (`frontend/tests/article_reader.py`). `check_reading_place` read `1 / 1` and failed `assert total >= 4`. The same code had passed in the CI of #49 and #50, so the check is flaky, not the app. Make the check reliable.

## Changes

- `check_reading_place` waited for the counter to read `1 / …`, which it also reads before the text is laid out, while it counts a single page. It then read the total once. Now it waits until the counter reads `1 / ` followed by 4 or more, which happens only once the text is laid out. The separate assertion is gone, since the wait holds it.
- Only the test changes; the app is not changed.

## Verification

- `frontend/tests/article_reader.py` passes locally.
- The failed release run was rerun for the `v0.11.0` tag, without this change.

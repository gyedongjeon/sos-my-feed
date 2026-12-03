---
title: "fix: keep settings changed in quick succession"
date: 2026-12-03
branch: fix/settings-save-order
request-source: Claude Code, 2026-12-03
---

## Request

The browser test failed in CI on an unrelated change: after a reload the text size was 20px, not the 22px chosen. Find the cause and fix it.

## Changes

- A save sends every setting. One started before the previous had finished sent that one's old value, and so undid it: choosing a text size and then two pages could lose the size.
- Saves now run one at a time, in the order they were asked for (`frontend/src/stores/settings.ts`), so each starts from what the one before it saved.
- The same failure occurred in CI on `feat/more-apps` on 2026-12-02.

## Verification

- A new test makes two choices at once. It failed first (`reader_size` 22, not 26), then passed with the change.
- Frontend `npm test` (180) and `npm run build`; `frontend/tests/article_reader.py` three times.
- The CI failure itself was not reproduced: the browser test also passed locally four times without the change. The lost choice was reproduced in the unit test, and is the likely cause.
- Not run locally: the backend, desktop, and Android tests, whose sources are unchanged; CI runs them.

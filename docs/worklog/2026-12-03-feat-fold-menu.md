---
title: "feat: fold the menu where there is no room"
date: 2026-12-03
branch: feat/fold-menu
request-source: Claude Code, 2026-12-03
---

## Request

On a phone the app's name and the menu took two rows. Add a menu like that of `sos-my-language`.

## Changes

- Below 640 pixels the links are behind a button at the right of the bar, as in `sos-my-language`; from there on they are in a row as before. That app folds its menu below 1024 pixels, since it has seven links; here there are three.
- The menu is closed by choosing a page, Escape, a tap beside it, and the phone's back button. For the last, `goBack` asks what registered with `onBack` when no dialog is open.
- The button's name is the unused text `reader.tutorial.menu`, renamed to `nav.menu` in a commit of its own.
- Built on `feat/android-updates`, which changes the same files.

## Verification

- Frontend `npm test` and `npm run build`, and Android `testDebugUnitTest lintDebug assembleDebug` pass.
- `article_reader.py` passes: the ways to close the menu, and in all 19 languages a bar of one row at 320 and 640 pixels with nothing in it cut off. It first looked at the width of the whole page, which in CI (Linux) was wider than 320 pixels in Thai, although the bar shows no Thai text there; which element of the page that is was not found, as it does not happen on a Mac.
- On a phone with Android 13: the bar is one row, and the back button closes the menu and leaves the app open.

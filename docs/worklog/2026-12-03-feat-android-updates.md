---
title: "feat: offer and install updates on Android"
date: 2026-12-03
branch: feat/android-updates
request-source: Claude Code, 2026-12-03
---

## Request

The Android app did not say when there is a new version. Show a notice as the Mac app does, and download and install the new version from within the app.

## Changes

- When it opens, the Android app asks GitHub for the latest release. A newer one is offered in a dialog, in all 19 languages; while an article is read the dialog waits until it is closed. **Settings** shows the version and a button to check.
- **Download and install** downloads the `.apk`, with its progress and a way to cancel, and opens Android's installer. A download that was finished is used again, as when the reader first has to allow the app to install apps.
- What is installed is decided by the app, never by its pages: only files of this repository's releases, with the size and SHA-256 that GitHub reports (as on the Mac), the app's own package name, and the release's version. Android itself refuses another signing key. A release is offered only once its `.apk` is attached.
- New permission: `REQUEST_INSTALL_PACKAGES`. The file is lent to the installer by a `FileProvider` that shares only the update folder of the cache.
- Android's installer screen was chosen over a `PackageInstaller` session, since it offers to open the app again after the update.
- `org.json` is added for unit tests only.
- A separate commit first shares how the app answers its pages' messages.

## Verification

- Android `testDebugUnitTest lintDebug assembleDebug`, frontend `npm test` and `npm run build`, backend `pytest`, desktop tests, and `article_reader.py` pass.
- On a phone with Android 13, with a temporary build that reads a release from a local server: the offer was shown, a file with a wrong checksum was refused and deleted, and the right one was downloaded and opened Android's installer, which asked to allow the app to install apps.
- The requester then allowed it and installed the update on the phone: 0.8.0 became 0.8.1, the subscription was kept, and the downloaded file was deleted when the app opened again.
- Not done: an update from a real release, which needs one that has this feature.

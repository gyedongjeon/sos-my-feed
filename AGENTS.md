# Agent Instructions

This file provides specific context and operational rules for AI assistants working within the `sos-my-feed` project.

## Core Directives
- **Source of Truth**: Always refer to the following documents for project rules and conventions:
    - [docs/git-workflow/commit-convention.md](docs/git-workflow/commit-convention.md) - Rules for commit messages.
    - [docs/git-workflow/branching-strategy.md](docs/git-workflow/branching-strategy.md) - Branch naming and GitHub Flow / merge strategy.
    - [docs/git-workflow/pr-convention.md](docs/git-workflow/pr-convention.md) - PR title, description, and process conventions.
    - [docs/git-workflow/versioning.md](docs/git-workflow/versioning.md) - Semantic Versioning rules, version files, and release tags.
    - [README.md](README.md) - Project overview and structure.
- **Commits**: Use Conventional Commits as defined in [docs/git-workflow/commit-convention.md](docs/git-workflow/commit-convention.md).
- **Language**: Documentation and code comments should be in **English**. User interaction can be in Korean or English as per user preference.
    - Exception: [README.ko.md](README.ko.md) is the Korean README for users. It covers what the app does, installing, and first setup only, and links to [README.md](README.md) for everything else. When a change affects those parts of `README.md`, update `README.ko.md` in the same PR.
- **Security & Data Protection**: Never add secrets, API keys, credentials, or personal data to the repository. Worklog/PR text also follows the anonymization rules in **Worklog**.

## Development Method
Follow Kent Beck's Test-Driven Development and Tidy First.

- **TDD (Red → Green → Refactor)**:
    - Write one small failing test first, and run it to see it fail for the expected reason.
    - Write the least code that makes it pass, then refactor with all tests passing.
    - Add one test at a time. Name a test after the behavior it describes (e.g. `test_saved_key_is_never_sent_back`).
    - For a bug, first write a test that reproduces it, then fix it.
    - Run the whole suite before every commit; never commit with a failing test.
- **Tidy First (separate structural from behavioral changes)**:
    - A **structural** change rearranges code without changing what it does (rename, extract, move, reorder). A **behavioral** change adds or alters functionality.
    - Never mix the two in one commit. When both are needed, tidy first: make the structural change, confirm the tests still pass, commit it, then make the behavioral change.
    - Commit structural changes as `refactor:` and behavioral ones as `feat:` or `fix:`, per the commit convention.
    - Tidy only what makes the next change easier; keep each tidying small.
- **Running the tests**:
    - Backend: `cd backend && uv run pytest`. Tests use a temporary data folder and block network access; read feeds and articles from fixtures instead of fetching them.
    - Frontend: `cd frontend && npm test` (Vitest), and `npm run build` for the type check.
    - Desktop: `cd desktop && npm test` (Vitest), and `npx tsc --noEmit` for the type check.
    - Android: `cd android && ./gradlew testDebugUnitTest lintDebug`, after building the frontend.
    - Reading in the browser: `uv run --project backend --with playwright==1.58.0 python frontend/tests/article_reader.py`, after building the frontend. It needs Chrome and covers what depends on the browser's layout (turning pages).
    - `.github/workflows/ci.yml` runs all of these when a pull request into `main` is opened and on every later push to it (it can also be started by hand from the Actions tab). Still run the tests locally before pushing.

## Worklog (MANDATORY for every PR)
- Every PR must include exactly one branch-specific worklog file named `docs/worklog/YYYY-MM-DD-<branch-slug>.md`. This count excludes [docs/worklog/_template.md](docs/worklog/_template.md).
- Create the worklog file on the same branch as the change and commit it **before opening the PR**.
- **The worklog file is the source of truth for the PR**: PR title = the worklog `title` field; PR description = the worklog body (from `## Request` down). Generate the PR from the file, never the other way around.
- If the scope changes during review, update the worklog file first, then sync the PR description to match.
- The Security & Data Protection rules apply to worklog files too. Never name individuals — including requesters or reviewers — in a worklog. Refer to request sources by channel/system and date, not by name.
- Never modify another branch's worklog file.

## Project Mission
- **Project**: `sos-my-feed` — a local reader for the RSS and Atom feeds of news sites and blogs, for personal use: the reader subscribes to feeds, sees their articles in one list, and reads an article inside the app. It is a sibling of `sos-my-language` in the SOS series and shares its stack, look, and conventions.
- **Fetching**: feeds and articles are fetched by the backend only, through `fetch_public` in `backend/app/feeds.py`, which refuses addresses that are not public. Do not fetch a reader-supplied address any other way.
- **AI model**: optional. Words are explained by a model the reader sets up in Settings with their own API key, called only through `complete` in `backend/app/llm.py`, which sends it through LiteLLM (`via_litellm.py`) or, on Android, to the provider itself (`providers.py`). The key stays in the database and is never sent back to the page. Every feature must keep working without a model. Tests mock the model; tests that call a real one are marked `live`.
- **Texts of the pages**: the pages are shown in the 19 languages of `LANGUAGES` in `frontend/src/languages.ts` (those of the SOS series). No page or store may contain a fixed text for the reader: add a key to `frontend/src/i18n/en.ts` and to every other language file, and use `t('key')`. Messages of the backend's errors are in English for now.
- **Architecture**: Separate frontend and backend.
    - **Backend**: FastAPI (Python) with SQLite as the database. Subscriptions, their articles, and the settings are stored there, not in the browser. The modules of `backend/app/` do the work with Python's own library only; FastAPI, Pydantic, and LiteLLM stay in `routes/`, `main.py`, and `via_litellm.py`, since they cannot run on Android. A new request is added to `routes/` and to `bridge.py`; tests of requests run over both.
    - **Frontend**: Vue 3 + TypeScript + Vite, with Vue Router and Pinia. Styling uses Tailwind CSS with daisyUI as the design system; prefer daisyUI component classes and theme colors over custom CSS. Keep the shared SOS light and dark themes and the life ring and Morse motif.
    - **Desktop**: Electron shell (`desktop/`, TypeScript) that runs the backend, which serves the built frontend.
    - **Android**: Kotlin app (`android/`) that shows the built frontend in a WebView and runs the backend's modules through `backend/app/bridge.py` (Chaquopy). It opens no port.
- **Scope**: Runs locally for a single user. Do not add deployment, authentication, or multi-user features unless explicitly requested.

## Operational Preferences
- **Conciseness**: Be concise and technical in your responses.

---
title: "feat: recommend feeds of the directory with the AI model, and list them all"
date: 2026-12-04
branch: feat/recommend-feeds
request-source: Claude Code, 2026-12-04
---

## Request

Recommend feeds with the AI model from our own directory of feeds (#54, #55): the reader says what they like to read, and gets feeds that fit. Every feature must keep working without a model.

## Changes

- **Recommending** (`backend/app/recommendations.py`, `POST /api/directory/recommend {language, interests}`, over HTTP and the bridge):
    - The directory is too long to show the model whole, so it is asked twice. First for the topics and keywords of what the reader wrote; they narrow the feeds of the chosen language to 120 candidates (all of them first when nothing matches). Then for up to 10 of the candidates, by number, each with why, in the language of the pages.
    - Only feeds shown to the model can come back, once each: a number out of the list, or anything else it makes up, is dropped. Feeds already subscribed to are not offered.
    - A failed or malformed reply is a 502, as for words.
    - The model is told a feed fits for what its articles are about, not for who publishes it. Without that, cooking brought the engineering blogs of recipe companies.
- **Popular feeds**, under **Browse popular feeds**:
    - **Ask the AI**: write what you like to read, choose **Recommend**, and tick among the feeds recommended, with why. Without a model, it says to set one up in Settings, with a link.
    - **Popular / All feeds (N)**: the whole directory of the language, by the finer topics too, with a search of names and descriptions, and each feed's kind and description.
    - Feeds ticked among the recommended and the listed are subscribed to together.
- **Texts**: 17 keys for the above and the 25 finer topics, in the 19 languages.
- **README.md, README.ko.md**: what the feature does and how to use it, and that what the reader writes goes to their model.

## Tests

- `cd backend && uv run pytest`: 315 passed, with the model mocked. The new tests cover the order and reasons the model gives, only the feeds shown coming back once each and at most 10, the candidates narrowed by topics and words, feeds subscribed to left out, the language of the reasons, a malformed reply, no model, and the limits of the request.
- `uv run pytest -m live -k recommended` with a real model: recommends known feeds of the directory, with reasons in Korean. Tried by hand in four languages (Korean backend and databases, English essays, Japanese cooking, German Bundesliga): fitting feeds in 7–12 seconds.
- `cd frontend && npm test`: 238 passed; `npm run build` passes.
- `frontend/tests/article_reader.py`: without a model the catalog says to set one up; with one, two feeds come back with why and can be ticked; **All feeds** lists more than the popular ones, and a search narrows them.

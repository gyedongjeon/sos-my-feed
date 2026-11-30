---
title: "feat: keep the words looked up in a list of words"
date: 2026-11-30
branch: feat/wordbook
request-source: "project chat, 2026-11-30"
---

## Request

The second of three pull requests that bring the word lookup of `sos-my-language` to the reader (see `feat/word-links`). It was agreed that saving a word needs no AI API key: the word, its sentence, and its article are kept without one, and a model (the third pull request) only adds what the word means.

Based on `feat/word-links`; merge that first.

## Changes

### Backend (`backend/app/words.py`)
- New table `saved_words`: the word, its sentence, the article's address and title, the feed's title, and when it was saved (to the millisecond, so words saved in the same second keep their order). Kept apart from `feeds` and `articles`, so a word stays after its article has left its feed.
- `GET /api/words` lists them, newest first. `POST /api/words` saves one; saved again from the same sentence of the same article, it is kept once. `DELETE /api/words/{id}` removes one (404 when there is none).
- A word must be in its sentence, and both are trimmed (422 otherwise), as in `sos-my-language`.
- A model's explanation is not stored here. The third pull request keeps explanations in their own table, so this one needs no migration later.

### Frontend
- `words.ts`:
    - `sentenceAround` finds the sentence a selection stands in, with `Intl.Segmenter`, so that sentences are cut correctly in any script. A selection that runs over two sentences keeps both.
    - `markWord` marks the word in its sentence.
- The word card in the reader has **Save to my words**. Pressed again (`✓ Saved`), it takes the word off. Its sentence is taken from the paragraph, heading, quote, or caption the selection starts in.
- `stores/words.ts` holds the list. It is loaded when the reader opens, so the card knows whether the word is already saved.
- New page **My words** (`/words`, in the top menu). It shows each word in its sentence, with the article's title linked to its page, the feed, and the date. ✕ removes a word.
- Fourteen new texts, in all 19 languages.
- README and README.ko describe the list of words.

## Verification

- Backend `tests/test_words.py`: saving and listing with sentence and article, kept once per sentence and article, newest first, removing (and 404), trimming and refusing a word that is not in its sentence or has no article.
- Frontend: `words.test.ts` covers the sentence around a selection (one sentence, two sentences, Chinese) and marking the word. `stores/words.test.ts` covers loading, finding, saving once at the top, removing, and the error messages.
- `frontend/tests/article_reader.py` → `check_words`: saving from the card, un-saving and saving again, then **My words** shows the word marked in "Reading words.", the article link and feed, and removing it leaves the empty list. I first ran it without the reader change and saw it fail.
- `cd backend && uv run pytest`, `cd frontend && npm test && npm run build`, `cd desktop && npm test && npx tsc --noEmit`, and `frontend/tests/article_reader.py` pass.

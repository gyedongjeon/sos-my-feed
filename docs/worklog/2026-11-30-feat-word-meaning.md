---
title: "feat: explain a looked-up word with an AI model of the reader's choice"
date: 2026-11-30
branch: feat/word-meaning
request-source: "project chat, 2026-11-30"
---

## Request

The last of three pull requests that bring the word lookup of `sos-my-language` to the reader (after `feat/word-links` and `feat/wordbook`). With an AI API key added, a word selected in an article is explained by the model. Without one, the reader keeps the Wiktionary and Google links and the list of words.

Based on `feat/wordbook`; merge that first.

## Changes

### Backend
- `app/llm.py` comes from `sos-my-language`. It calls any provider through LiteLLM (new dependency, with `tenacity`) and turns provider errors into messages for the page. LiteLLM is loaded in the background when the server starts.
- `app/settings.py`, same as `sos-my-language`:
    - `GET/PUT/DELETE /api/settings/llm` set up the model (`<provider>/<model>`) and its key. Only the last four characters of the key are sent back. A saved key is kept only while the provider stays the same.
    - `POST /api/settings/llm/test` sends the model a one-line request.
    - Without a saved model, `LLM_MODEL` and the provider key from the environment are used.
- `app/words.py`:
    - `POST /api/words/explain` asks the model what the word means in its sentence. The answer is in the page language (English until one is chosen) and holds the headword (or the phrase it is part of, e.g. "give up"), pronunciation (IPA, pinyin for Chinese, hiragana for Japanese), part of speech, meaning, and the sentence translated (empty when it is already in that language).
    - Explanations are kept in their own table, `word_explanations`, keyed by language, word, and sentence. A word is asked for once in each sentence and language, and `saved_words` needed no migration.
    - `GET /api/words` gives each saved word its explanation in the page language, if there is one.
    - The check that a word is in its sentence moved into a shared base model (`refactor:` commit).
- Tests:
    - `conftest.py` blocks `litellm.completion` and keeps tests from reading `backend/.env`.
    - Tests marked `live` call a real model and run only with `-m live` and a key.
    - CI has a new `Backend (live LLM)` job that uses the `GEMINI_API_KEY` repository secret. Without it, the job's tests skip themselves.
- `backend/.env.example` shows `LLM_MODEL` and the provider keys for running from source. Real keys go in `.env.local` (git-ignored).

### Frontend
- Settings → **AI model** (`AiSettings.vue`, after `sos-my-language`): provider, model, API key, **Save and test**, **Remove**. The model and key are kept by the new `stores/llm.ts`.
- The word card in the reader:
    - With a model set up, it explains the word (Morse signal while waiting, an error with **Try again**). It shows the headword, pronunciation, part of speech, meaning, and translation above the Wiktionary and Google links.
    - Without a model, it says that one can be added in Settings.
    - An answer for an earlier word is never shown for a later one.
- **My words** shows each word's explanation. A word saved before a model was set up has **Explain**.
- 28 new texts in all 19 languages. The AI settings texts are taken from the same keys of `sos-my-language` in each language.
- README, README.ko, and AGENTS.md describe the AI model, running with `.env.local`, and the live tests.

## Verification

- Backend:
    - `tests/test_llm_settings.py`: no model at first; the key never sent back, by either settings endpoint; a key needed unless the saved one is for the same provider; the model format; falling back to the environment; the saved model called with its key; the test request without a model and with a rejected key; JSON replies in a code fence.
    - `tests/test_word_meaning.py`: explained in the page language (Korean, English by default, Traditional Chinese named as such); asked once per sentence and language; the explanation shown with a saved word only in its language; without a model 502 naming Settings; a reply that is not JSON reported; a word not in its sentence refused without asking.
- Live, with a real Gemini key (`uv run --env-file .env.local pytest -m live`, 3 passed):
    - the settings test request;
    - "gave" in "She finally gave up smoking…" explained as "give up", with meaning and translation in Korean;
    - an English sentence on English pages has no translation.
- Frontend: `stores/llm.test.ts` (not ready, ready, save and test, saved but test failed, save refused, remove) and `stores/words.test.ts` (explaining updates the saved word from that sentence, the error message).
- `frontend/tests/article_reader.py` → `check_explained`, with the model mocked:
    - set up a model in Settings (status message, key ending, key field cleared);
    - the card shows the meaning and "/ˈriːdɪŋ/ · noun", and the links stay;
    - the saved word shows its meaning in **My words**;
    - removing the model.
    - I first ran it without the reader change and saw it fail.
- Ran the app against the real Gemini key with Korean pages and checked the card on a screenshot: "read /riːd/ · 동사", with the Korean meaning and the translated sentence.
- `cd backend && uv run pytest`, `cd frontend && npm test && npm run build`, `cd desktop && npm test && npx tsc --noEmit`, and `frontend/tests/article_reader.py` pass.

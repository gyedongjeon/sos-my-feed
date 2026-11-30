---
title: "feat: look up a selected word in Wiktionary or on Google"
date: 2026-11-30
branch: feat/word-links
request-source: "project chat, 2026-11-30"
---

## Request

Bring the word lookup of `sos-my-language` to the reader: with an AI API key, words can be explained and kept in a list of words; without one, a word leads to a Google search or to Wiktionary. Planned as three pull requests, each useful on its own:

1. **This one**: select a word in an article and look it up in Wiktionary or on Google (no key needed).
2. A list of words: save the selected word with its sentence and article (no key needed).
3. A model and its API key in Settings, which explain the word and fill in its meaning in the list.

## Changes

- `frontend/src/words.ts`:
    - `chosenWord` makes a word or short phrase (at most 5 words and 40 letters) of what was selected, without the punctuation and spaces around it. A selection without a letter, or one longer than a phrase, is not offered.
    - `dictionaryLinks` builds the two links. Wiktionary is searched in the edition of the page language (`zh` for both Chinese scripts), through `index.php?search=…&go=Go`, which goes straight to the entry when there is one (whatever the case of the first letter) and lists results otherwise. Google is searched for "<word> meaning" in the page language, with `hl` set to it.
- `ArticleReader.vue`:
    - Selecting a word shows a card next to it with the two links. A word is selected by dragging over it, double-clicking it, or holding it on a touch screen (`selectionchange` once no press is in progress).
    - Selecting a word is not a tap, so the page is not turned. A double-click in the middle of the page toggles the menu twice, so the menu ends up as it was.
    - A tap beside the card, Escape (before the reader itself closes), or turning the page puts the card away.
    - The links open in the browser: in the desktop app through the existing `setWindowOpenHandler` → `shell.openExternal`.
- Five new texts (`word.*`), in all 19 languages. The Google query text is translated per language (e.g. "{word} 뜻").
- README and README.ko describe looking up a word.

Considered and left out: delaying a tap to tell it from a double-click (it would slow every page turn), and a separate "look up" mode.

## Verification

- `frontend/src/words.test.ts`: what is offered from a selection (punctuation trimmed, any script, nothing without a letter, nothing longer than a phrase), and the links (edition by language, one Chinese edition, the Google query and `hl`, escaping).
- `frontend/tests/article_reader.py` → `check_words`: a double-click in the middle shows the card with both links (`href`, `target`) and keeps the page; Escape closes the card before the reader; a word dragged over in the right fifth is offered without turning the page; a tap beside the card closes it without turning the page, and the next tap turns it. I first ran it without the reader change and saw it fail at the card.
- `cd backend && uv run pytest`, `cd frontend && npm test && npm run build`, `cd desktop && npm test && npx tsc --noEmit`, and `frontend/tests/article_reader.py` pass.
- Checked the card on a screenshot of the reader in Chrome.

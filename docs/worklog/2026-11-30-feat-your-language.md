---
title: "feat: call the language setting \"Your language\" and give it its own card"
date: 2026-11-30
branch: feat/your-language
request-source: "project chat, 2026-11-30"
---

## Request

Rename the "Display language" setting to "Your language", laid out as in `sos-my-language`: a card of its own with a title, a line on what the language is for, the language picker, and a note under it.

## Changes

- Since the AI word explanations, the language of the pages is more than a display setting. It also sets:
    - the language words are explained and sentences translated in;
    - the Wiktionary edition;
    - the Google query ("{word} meaning").
  It is the reader's own language, which `sos-my-language` already calls "Your language".
- Settings now opens with the **Your language** card:
    - "The pages are shown, and words are explained and their sentences translated, in this language. Articles and the words you save stay in their own language."
    - a **Language** picker;
    - a note that it starts from the browser's language, is saved as soon as it is picked, and that most languages were translated by AI. The note was only in the README until now.
  The theme and refresh interval keep their card.
- Texts:
    - `settings.yourLanguage`, `settings.language` (now "Language"), and `settings.yourLanguageNote` are taken from the same texts of `sos-my-language` in each of the 19 languages.
    - `settings.yourLanguageBody` is new, written for this app.
- README and README.ko call it "Your language" / "내 언어".
- Not added: a line saying that explanations are asked for again after the language changes. **Explain** on the words page already shows it, and the text would only grow longer.

## Verification

- `frontend/tests/article_reader.py`:
    - the settings page has a **Your language** region with a **Language** combobox set to English, and the note on AI translation;
    - I first ran it without the change and saw it fail.
- Checked the Korean settings page in Chrome on a screenshot ("내 언어", "언어").
- `cd backend && uv run pytest`, `cd frontend && npm test && npm run build`, `cd desktop && npm test && npx tsc --noEmit`, and `frontend/tests/article_reader.py` pass.

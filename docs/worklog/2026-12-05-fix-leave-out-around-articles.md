---
title: "fix: leave advertisements, share buttons, related links, and comments out of articles"
date: 2026-12-05
branch: fix/leave-out-around-articles
request-source: Claude Code chat, 2026-12-05
---

## Request

Words such as "Advertisement" stood alone in the reader, on DW and on other sites. Survey the feeds of the directory and improve how articles are read.

## Changes

Surveyed by reading the two newest articles of each of the 6,542 feeds of the directory through `fetch_public`, keeping their pages (12,709 read), and comparing what `ArticleParser` read from them before and after each change. Short lines repeated across sites showed what stood around the articles: labels of advertisements (1,156 "Advertisement" alone, and "Anzeige", "Publicidade", "विज्ञापन", "Reklam", …), buttons to share ("Facebook", "Share", "WhatsApp"), lists of related articles, comments ("Reply", "Log in to reply"), and links to skip part of the page.

In `backend/app/articles.py`:

- An element is named as standing around an article when a word of its classes or id (split at dashes, underscores, and capitals) names an advertisement (`ad`, `advert`, `adsense`, …) or what else stands around it (`share`, `social`, `sns`, `related`, `comments`, …), after Mozilla's Readability, unless another of its names says it holds the article (`post-content-wrap has-share-float`). `html`, `body`, `main`, and `article` are never.
- Such an element is not left out as it is read, since a whole page may be laid out in one (Asahi's `l-wrapper gate-ad`, freeCodeCamp's `inner ad-layout`): hiding them outright emptied whole articles in the survey, such as every Asahi and freeCodeCamp article. It is left out once the page is read if it holds under 200 characters that are not links, or, but for an advertisement's place, less than half of the text. Estadão sets paragraphs between its advertisements in `MultiParagraphAdStyled`, and a letter pasted from Gmail keeps its class `adO`; both are kept.
- The part of the page read as the article is chosen after this, so a longer feed of other stories after an article (the Inquirer's `feed-with-ads`) is no longer read in its place.
- Links that share the article (`facebook.com/sharer`, `twitter.com/intent`, `wa.me`, Substack's `?action=share`, …) or ask Google to prefer the site ("Prefer DW on Google") are left out, and so are links to another part of the page that skip one ("Skip next section", BBC's "Skip … and continue reading"); a paragraph that only begins with "Skip" is kept.
- A line that is only the label of an advertisement, in the languages of the directory, is left out, such as Le Figaro's "Passer la publicité" and Tistory's "반응형".
- In a caption, an element other than one set inside words (`a`, `em`, …) is set apart by a space, so a credit no longer runs into the caption ("since September 2025Image: AP", on 43 sites), unless punctuation is next to it.

Not changed: DW's short link of an article, which is a bare address like the references some articles list, and dates and headings such as "Conclusion", which are the articles' own.

## Verification

- New tests in `backend/tests/test_articles.py`, each seen failing first; `cd backend && uv run pytest` (327 passed).
- The survey's comparison: of 12,709 pages, 206 lose more than a quarter of their text, and the 30 or so looked at lose comments, lists of related or other articles, and advertisements; none lose their article. The most common lines left out are the labels of advertisements and the names of the services to share with. 1,057 captions on 171 sites gain a space, which, sampled, separates their credits.
- The DW article of the report now reads without "Advertisement", "Prefer DW on Google", and "Skip next section", and its captions keep their credits apart.
- `uv run --project backend --with playwright==1.58.0 python frontend/tests/article_reader.py` passes.

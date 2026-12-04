---
title: "feat: widen the directory of feeds to about 6,500 readable feeds in 19 languages"
date: 2026-12-04
branch: feat/directory-wide
request-source: Claude Code, 2026-12-04
---

## Request

Build our own database of feeds: as wide as possible, sites with RSS feeds in each language, by topic, personal blogs included, so that the AI model can recommend from it. Leave out sites the app cannot read, those behind a paywall or refusing the app's requests. #54 laid the base; this PR fills it.

## Changes

- **Finer topics**: besides the 7 topics of the popular feeds, a feed of the directory can be about 25 finer ones (politics, finance, startups, AI, programming, security, gadgets, games, space, health, environment, football, books, film, music, art, design, food, travel, history, ideas, education, lifestyle, cars, crypto). The popular feeds keep to the 7.
- **The feeds**: from 674 to 6,542, in every language.

    | Language | Feeds | Language | Feeds | Language | Feeds |
    |---|---|---|---|---|---|
    | en | 1,584 | fr | 405 | ru | 193 |
    | ko | 458 | de | 405 | uk | 176 |
    | es | 455 | zh-Hans | 379 | tr | 183 |
    | ja | 358 | pt | 351 | zh-Hant | 171 |
    | it | 324 | hi | 215 | th | 165 |
    | vi | 207 | pl | 189 | id | 179 |
    | bn | 145 | | | | |

    - National, regional, and independent news, and the sections of large sites by topic.
    - Specialist magazines and newsletters, company engineering blogs, research labs, and personal blogs (writers, developers, scientists, critics).
    - Every feed has a line on what it is about, which the model reads when it recommends.
- **What was left out**:
    - Every added feed passed `scripts/check_directory.py`: its newest articles read in the app. Feeds behind a paywall, refusing the app, sending only a notice, or gone were dropped, as were feeds with nothing new in about 150 days.
    - Feeds in another language than their module's, duplicates of a feed already listed, aggregators and content farms, a site now serving gambling, and state propaganda outlets.
- **The popular feeds (593) are unchanged**, except for the line on what each is about. Some personal blogs got finer topics.

## Notes

- Thinner than the rest: Traditional Chinese and Thai, whose sites often have no feed the app can read; Ukrainian and Indonesian personal blogs; crypto news in English, where most sites refuse the app.
- About 285 of the Simplified Chinese blogs come from a community list of independent blogs; they passed the check but were not vetted one by one, and their lines are generic.
- Seen along the way, for later: some sites refuse any request that is not a browser's, whatever it sends as its name; many Korean news sites on one publishing platform fail the TLS check; one Vietnamese site sends compressed data.

## Tests

- `cd backend && uv run pytest`: 293 passed. The directory's tests check every address is listed once across the languages, every feed has a known kind and topics, and the popular feeds are about their 7 topics only.
- Every popular feed was compared with the last commit: none changed but for its line.

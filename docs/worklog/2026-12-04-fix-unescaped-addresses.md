---
title: "fix: read pages whose addresses hold spaces or letters of other languages"
date: 2026-12-04
branch: fix/unescaped-addresses
request-source: Claude Code, 2026-12-04
---

## Request

Reading the newest articles of every feed of the catalog, as the app does, was the first step of tidying the catalog. It found that no article of Deutsche Welle in eight languages could be read, nor any of Sixth Tone. The cause was the app, not the sites: fix it before the catalog is tidied.

## Changes

- Feeds give the addresses of their articles as they are. DW's hold Chinese, Russian, Bengali, and other letters in the path, and Sixth Tone's hold spaces. `http.client` takes a path in ASCII with no spaces or control characters. It refused these, raising `UnicodeEncodeError` or `InvalidURL`, and the reader said the article could not be read.
- `fetch_public` now escapes the path and the query as browsers do (`escaped` in `feeds.py`). Characters an address may hold as they are, including `%`, are kept, so an address escaped already is asked for unchanged. Each redirect is escaped the same way.
- The host is not changed. An international domain name is still looked up as it is.

## Verification

- `cd backend && uv run pytest` (278 passed). New tests check the path asked for in three cases:
    - with Chinese letters in the path and the query;
    - with a space;
    - escaped already, keeping `%20`, `%2F`, and `+`.
    The first two failed before the change.
- The articles of `德国之声中文`, `DW 中文 · 每日新闻`, DW Español, Polski, на русском, Українська, Türkçe, বাংলা, and Sixth Tone were read from their live feeds.

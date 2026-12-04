---
title: "feat: keep only readable news sites among the popular feeds"
date: 2026-12-04
branch: feat/readable-catalog
request-source: Claude Code, 2026-12-04
---

## Request

Tidy **Browse popular feeds**:

- take out feeds whose articles cannot be read without paying, such as The New York Times';
- take out the sites that refuse the app;
- take out personal blogs.

The blogs move to a larger directory of feeds, with recommendations by the AI model, in later PRs.

## Changes

- **How feeds were judged**:
    - The five newest articles of each of the 718 news feeds were read with the app's own code (`download`, `read_article`), after #52 fixed addresses with spaces or other letters.
    - A feed was taken out when one of these held:
        - the feed itself could not be read;
        - most of its articles could not be fetched;
        - the text read was under 400 characters at the median;
        - every article gave the same short text, which is a subscription or consent notice rather than an article.
    - Short articles by nature, such as those of news agencies, stay: the median of those kept is above that.
- **Taken out (204)**:
    - **The feed cannot be read (4)**:  CBC News, The Korea Times, MercoPress (South Atlantic), РБК.
    - **Most articles refused or behind a paywall (65)**:  The New York Times, Sky News, The Telegraph, Politico, Haaretz (Israel), The New York Times · World, The New York Times · Business, Bloomberg · Markets, The Economist, Financial Times, Forbes · Business, MarketWatch, The New York Times · Technology, The New York Times · Science, Science (AAAS), The New York Times · Arts, The Atlantic, 조선일보, 오마이뉴스, 조선일보 · 국제, 조선일보 · 경제, 조선일보 · 스포츠, 産経ニュース, FT中文网, El País, El País · Internacional, Cinco Días, El País · Deportes, El País · Cultura, Libération, Ouest-France, Le Parisien, L'Équipe, ZEIT ONLINE, Süddeutsche Zeitung, Süddeutsche Zeitung · Politik, ZEIT ONLINE · Wirtschaft, ZEIT ONLINE · Digital, Spektrum.de, kicker, ZEIT ONLINE · Sport, Süddeutsche Zeitung · Sport, Süddeutsche Zeitung · Kultur, Público, Expresso, Газета.Ru, 3DNews, N+1, Спорт-Экспресс, Football.ua, Tempo · Nasional, NDTV इंडिया, NDTV इंडिया · देश, NDTV इंडिया · दुनिया, NDTV इंडिया · खेल, বাংলা ট্রিবিউন, জাগো নিউজ, ইত্তেফাক, ঢাকা ট্রিবিউন বাংলা, বাংলা ট্রিবিউন · বিদেশ, বাংলা ট্রিবিউন · অর্থনীতি, বাংলা ট্রিবিউন · প্রযুক্তি, বাংলা ট্রিবিউন · খেলা, ইত্তেফাক · খেলা, বাংলা ট্রিবিউন · বিনোদন.
    - **Only a notice or a few words are read (50)**, mostly paywalls (Le Monde, Il Sole 24 Ore, The Japan Times, Gazeta Wyborcza, NZZ, WELT, La Tribune), and pages whose text the reader does not find:  NBC News, KBS World (Korea), The Japan Times · Opinion, Japan Today, Japan Today · National, The Japan Times, Le Monde in English (France), The Japan Times · Business, KED Global (The Korea Economic Daily), Sky Sports, The Japan Times · Sports, The Japan Times · Culture, The Japan Times · Life, GaijinPot Blog (Japan), 동아일보, JTBC 뉴스, 동아일보 · 과학, 조선일보 · 문화, 時事ドットコム, 日経クロステック IT, 香港電台 RTHK, 中央社 · 財經, La Nación, El Universal (México), Le Monde, L'Obs, Le Monde · International, Le Monde · Économie, La Tribune, BFM Business, Le Monde · Pixels, Le Monde · Sciences, Le Monde · Sport, Le Monde · Culture, tagesschau, WELT, NZZ (Schweiz), la Repubblica, TGCom24, la Repubblica · Esteri, Il Sole 24 Ore · Mondo, Il Sole 24 Ore, la Repubblica · Economia, Il Sole 24 Ore · Economia, Il Sole 24 Ore · Tecnologia, RTP Notícias, Gazeta Wyborcza, Antyweb, Наукова думка (Кунсткамера), Anadolu Ajansı.
    - **Personal blogs (85)**: every feed under the `blogs` topic.
- **Kept (599)**: feeds in all 19 languages; Bengali has the fewest (11).
- The `blogs` topic, and its text `catalog.topic.blogs` in every language, are removed.
- Both READMEs give the new count and say how feeds were chosen.
- Some of the 50 may read again if the reader learns their pages; they can come back then.

## Verification

- `cd frontend && npm test` (236 tests):
    - the catalog still has feeds in every language;
    - each address appears once;
    - every feed has a known topic;
    - `blogs` is no longer a topic.
- `npm run build` passes.

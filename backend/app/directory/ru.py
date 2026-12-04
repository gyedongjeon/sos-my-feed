"""Feeds in Russian: (title, address, kind, topics, what it is about, featured)."""

FEEDS = [
    ('Meduza', 'https://meduza.io/rss/all', 'news', 'general', '', True),
    ('Новая газета Европа', 'https://novayagazeta.eu/feed/rss', 'news', 'general', '', True),
    ('Медиазона', 'https://zona.media/rss', 'news', 'general', '', True),
    ('The Insider', 'https://theins.ru/feed', 'news', 'general', '', True),
    ('Интерфакс', 'https://www.interfax.ru/rss.asp', 'news', 'general', '', True),
    ('BBC News Русская служба', 'https://feeds.bbci.co.uk/russian/rss.xml', 'news', 'world', '', True),
    ('DW на русском', 'https://rss.dw.com/rdf/rss-ru-all', 'news', 'world', '', True),
    ('Euronews по-русски', 'https://ru.euronews.com/rss', 'news', 'world', '', True),
    ('Коммерсантъ · Мир', 'https://www.kommersant.ru/RSS/section-world.xml', 'news', 'world', '', True),
    ('Коммерсантъ', 'https://www.kommersant.ru/RSS/main.xml', 'news', 'business', '', True),
    ('Ведомости', 'https://www.vedomosti.ru/rss/news', 'news', 'business', '', True),
    ('Хабр', 'https://habr.com/ru/rss/articles/', 'news', 'tech', '', True),
    ('iXBT', 'https://www.ixbt.com/export/news.rss', 'news', 'tech', '', True),
    ('CNews', 'https://www.cnews.ru/inc/rss/news.xml', 'news', 'tech', '', True),
    ('Naked Science', 'https://naked-science.ru/feed', 'news', 'science', '', True),
    ('Коммерсантъ · Спорт', 'https://www.kommersant.ru/RSS/section-sport.xml', 'news', 'sports', '', True),
    ('Чемпионат', 'https://www.championat.com/rss/news/', 'news', 'sports', '', True),
    ('Коммерсантъ · Культура', 'https://www.kommersant.ru/RSS/section-culture.xml', 'news', 'culture', '', True),
    ('Арзамас', 'https://arzamas.academy/feed_v1.rss', 'news', 'culture', '', True),
    ('Леонид Каганов', 'https://lleo.me/dnevnik/rss.xml', 'blog', 'culture', '', False),
]

import { afterEach, describe, expect, it, vi } from 'vitest'
import { type CatalogFeed, DIRECTORY_TOPICS, directoryFeeds, matching, popularFeeds, recommend, recommendFeeds, TOPICS } from './catalog'

const feed = (title: string, ...topics: CatalogFeed['topics']): CatalogFeed => ({
  title,
  url: `https://example.org/${title}`,
  language: 'en',
  kind: 'news',
  topics,
  about: '',
  featured: true,
})

describe('recommending feeds', () => {
  const feeds = [feed('a', 'general'), feed('b', 'tech', 'science'), feed('c', 'sports')]

  it('recommends every feed when no interest is chosen', () => {
    expect(recommend(feeds, [])).toEqual(feeds)
  })

  it('narrows them to the interests chosen, in their order', () => {
    expect(recommend(feeds, ['science', 'sports']).map((f) => f.title)).toEqual(['b', 'c'])
  })

  it('offers sites, not the blogs of people, as interests', () => {
    expect(TOPICS).not.toContain('blogs')
  })
})

describe('the popular feeds', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('are those of a language the app lists to start from', async () => {
    const asked: string[] = []
    vi.stubGlobal('fetch', async (url: string) => {
      asked.push(url)
      return new Response(JSON.stringify([feed('a', 'general')]), { status: 200 })
    })
    expect((await popularFeeds('ko')).map((f) => f.title)).toEqual(['a'])
    expect(asked).toEqual(['/api/directory?language=ko&featured=true'])
  })

  it('are asked for once a language', async () => {
    let asked = 0
    vi.stubGlobal('fetch', async () => {
      asked++
      return new Response('[]', { status: 200 })
    })
    await popularFeeds('ja')
    await popularFeeds('ja')
    expect(asked).toBe(1)
  })
})

describe('the whole directory', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('lists every feed of a language, blogs too', async () => {
    const asked: string[] = []
    vi.stubGlobal('fetch', async (url: string) => {
      asked.push(url)
      return new Response(JSON.stringify([{ ...feed('a', 'ai'), kind: 'blog', featured: false }]), { status: 200 })
    })
    expect((await directoryFeeds('de')).map((f) => f.kind)).toEqual(['blog'])
    expect(asked).toEqual(['/api/directory?language=de'])
  })

  it('is told apart by finer topics than the popular feeds', () => {
    expect(DIRECTORY_TOPICS.slice(0, TOPICS.length)).toEqual([...TOPICS])
    expect(DIRECTORY_TOPICS).toContain('ai')
  })

  it('is searched by name and what a feed is about, in any case', () => {
    const feeds = [{ ...feed('Rust Weekly'), about: 'News of the Rust language' }, { ...feed('Kitchen'), about: 'Recipes' }]
    expect(matching(feeds, '  rust ').map((f) => f.title)).toEqual(['Rust Weekly'])
    expect(matching(feeds, 'RECIPES').map((f) => f.title)).toEqual(['Kitchen'])
    expect(matching(feeds, '')).toEqual(feeds)
  })
})

describe('feeds recommended by the AI model', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('are asked for with what the reader likes, in the language chosen', async () => {
    const sent: { url: string; body: unknown }[] = []
    vi.stubGlobal('fetch', async (url: string, init: RequestInit) => {
      sent.push({ url, body: JSON.parse(init.body as string) })
      return new Response(JSON.stringify([{ ...feed('a', 'tech'), reason: 'Fits' }]), { status: 200 })
    })
    const found = await recommendFeeds('en', 'compilers')
    expect(found[0].reason).toBe('Fits')
    expect(sent).toEqual([{ url: '/api/directory/recommend', body: { language: 'en', interests: 'compilers' } }])
  })
})

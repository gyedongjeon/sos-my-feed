import { afterEach, describe, expect, it, vi } from 'vitest'
import { type CatalogFeed, popularFeeds, recommend, TOPICS } from './catalog'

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

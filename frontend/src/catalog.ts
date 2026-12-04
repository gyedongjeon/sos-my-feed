// The popular feeds to start from: well-known news sites whose articles can be read in the app,
// by language and topic. They are among the feeds of the directory the backend keeps
// (backend/app/directory), which lists them as `featured`.

import { api } from './api'
import type { PageLanguage } from './languages'

/** What a popular feed is mostly about. */
export const TOPICS = ['general', 'world', 'business', 'tech', 'science', 'sports', 'culture'] as const

export type Topic = (typeof TOPICS)[number]

/** A feed of the directory. */
export interface CatalogFeed {
  /** The site, and the section when the feed is one section of it. */
  title: string
  url: string
  /** The language the feed is written in. */
  language: PageLanguage
  kind: 'news' | 'magazine' | 'newsletter' | 'blog'
  topics: Topic[]
  /** What it is about, in a line; empty when its title says enough. */
  about: string
  /** Whether it is among the popular feeds to start from. */
  featured: boolean
}

// Asked for once a language: the list changes only with the app.
const popular = new Map<PageLanguage, Promise<CatalogFeed[]>>()

/** The popular feeds in a language. */
export function popularFeeds(language: PageLanguage): Promise<CatalogFeed[]> {
  if (!popular.has(language)) {
    const asked = api<CatalogFeed[]>(`/directory?language=${encodeURIComponent(language)}&featured=true`)
    // A request that failed is asked again the next time.
    asked.catch(() => popular.delete(language))
    popular.set(language, asked)
  }
  return popular.get(language)!
}

/** The feeds about any of the interests chosen, in their order; all of them for none. */
export function recommend(feeds: readonly CatalogFeed[], interests: readonly Topic[]): CatalogFeed[] {
  return feeds.filter((feed) => !interests.length || feed.topics.some((topic) => interests.includes(topic)))
}

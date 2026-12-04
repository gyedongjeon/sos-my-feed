// The feeds of the directory the backend keeps (backend/app/directory): news sites, magazines,
// newsletters, and blogs, by language and topic. The popular feeds to start from, well-known
// news sites whose articles can be read in the app, are among them (`featured`); the AI model
// recommends from all of them.

import { api } from './api'
import type { PageLanguage } from './languages'

/** What a popular feed is mostly about. */
export const TOPICS = ['general', 'world', 'business', 'tech', 'science', 'sports', 'culture'] as const

/** What any feed of the directory is about: those of the popular feeds, and finer ones. */
export const DIRECTORY_TOPICS = [
  ...TOPICS,
  'politics', 'finance', 'startups', 'ai', 'programming', 'security', 'gadgets', 'games',
  'space', 'health', 'environment', 'football', 'books', 'film', 'music', 'art', 'design',
  'food', 'travel', 'history', 'ideas', 'education', 'lifestyle', 'autos', 'crypto',
] as const

export type Topic = (typeof DIRECTORY_TOPICS)[number]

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

/** A feed the AI model recommends, with why. */
export interface RecommendedFeed extends CatalogFeed {
  reason: string
}

// Asked for once a language: the lists change only with the app.
const asked = new Map<string, Promise<CatalogFeed[]>>()

function listed(path: string): Promise<CatalogFeed[]> {
  if (!asked.has(path)) {
    const answer = api<CatalogFeed[]>(path)
    // A request that failed is asked again the next time.
    answer.catch(() => asked.delete(path))
    asked.set(path, answer)
  }
  return asked.get(path)!
}

/** The popular feeds in a language. */
export function popularFeeds(language: PageLanguage): Promise<CatalogFeed[]> {
  return listed(`/directory?language=${encodeURIComponent(language)}&featured=true`)
}

/** Every feed of the directory in a language. */
export function directoryFeeds(language: PageLanguage): Promise<CatalogFeed[]> {
  return listed(`/directory?language=${encodeURIComponent(language)}`)
}

/** The feeds in a language the AI model recommends for what the reader likes to read. */
export function recommendFeeds(language: PageLanguage, interests: string): Promise<RecommendedFeed[]> {
  return api<RecommendedFeed[]>('/directory/recommend', { method: 'POST', json: { language, interests } })
}

/** The feeds whose name or description holds a text; all of them for none. */
export function matching<T extends CatalogFeed>(feeds: readonly T[], text: string): T[] {
  const sought = text.trim().toLocaleLowerCase()
  return feeds.filter((feed) => !sought || `${feed.title} ${feed.about}`.toLocaleLowerCase().includes(sought))
}

/** The feeds about any of the interests chosen, in their order; all of them for none. */
export function recommend(feeds: readonly CatalogFeed[], interests: readonly Topic[]): CatalogFeed[] {
  return feeds.filter((feed) => !interests.length || feed.topics.some((topic) => interests.includes(topic)))
}

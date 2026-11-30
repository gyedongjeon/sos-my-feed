// The shapes of what the backend answers.

import type { PageLanguage } from './languages'

export type { PageLanguage }

/** A theme of the pages by its daisyUI name; empty follows the system. */
export type Theme = '' | 'sos' | 'sos-night'

export interface Article {
  title: string
  url: string
  summary: string
  /** As the feed wrote it; empty when the feed gave none. */
  date: string
  read: boolean
}

export interface Feed {
  id: number
  /** The address subscribed to; no two feeds share one. */
  url: string
  title: string
  articles: Article[]
}

/** What a refresh came to: every feed as it is now, and the titles of those that could not be read. */
export interface Refreshed {
  feeds: Feed[]
  failed: string[]
}

/** A piece of an article, in reading order: text, a picture, or a video. */
export type Block =
  | { kind: 'paragraph' | 'heading' | 'quote'; text: string }
  /** A picture, with its caption (`text`), which may be empty. */
  | { kind: 'image'; src: string; alt: string; text: string }
  /** A video, with its caption; `src` is a YouTube or Vimeo player, or empty when the video
   * plays only on the article's page. */
  | { kind: 'video'; src: string; text: string }

/** A colour of the paper an article is read on. */
export type ReaderTheme = 'light' | 'sepia' | 'mint' | 'forest' | 'gray' | 'dark'

/** How an article is laid out for reading. */
export interface ReaderSettings {
  theme: ReaderTheme
  /** The size of the text, in pixels. */
  size: number
  /** The height of a line, in text sizes. */
  lineHeight: number
  /** The margins above and below the text, and beside it, in pixels. */
  marginV: number
  marginH: number
  /** One page, or two side by side. */
  pages: number
  /** Whether the reader has been shown how pages are turned. */
  tutorialSeen: boolean
}

/** The intervals the feeds can be refreshed at, in minutes; 0 only when asked. */
export const REFRESH_MINUTES = [0, 15, 30, 60, 180] as const
export type RefreshMinutes = (typeof REFRESH_MINUTES)[number]

/** The settings as the backend keeps them. */
export interface Settings {
  /** null until the reader, or the browser's language on the first visit, has chosen one. */
  language: PageLanguage | null
  theme: Theme
  reader_theme: ReaderTheme
  reader_size: number
  reader_line_height: number
  reader_margin_v: number
  reader_margin_h: number
  reader_pages: number
  reader_tutorial_seen: boolean
  /** How often the feeds are read again while the app is open, in minutes; 0 never. */
  refresh_minutes: RefreshMinutes
}

/** Where a word was chosen: the address and title of its article, and the title of its feed. */
export interface WordSource {
  article_url: string
  article_title: string
  source: string
}

/** A word to keep in the list of words, with the sentence it stood in. */
export interface WordToSave extends WordSource {
  word: string
  sentence: string
}

/** A word in the list of words. */
export interface SavedWord extends WordToSave {
  id: number
  saved_at: string
}

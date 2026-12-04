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

/** A page from no feed, kept in the library. */
export interface SavedPage {
  id: number
  url: string
  /** The title the page gave itself; empty when it gave none. */
  title: string
  read: boolean
  saved_at: string
  /** How far it was read, from 0 (its start) to 1 (its end). */
  position: number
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
  /** Whether the volume keys turn pages, in the Android app. */
  volumeKeys: boolean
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
  reader_volume_keys: boolean
  /** How often the feeds are read again while the app is open, in minutes; 0 never. */
  refresh_minutes: RefreshMinutes
  /** Whether the links to an article's page open in the browser inside the app, where there is one. */
  links_inside: boolean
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
  /** In the language of the pages, once the AI model has explained it there. */
  explanation: Explanation | null
}

/** The AI model that explains words. */
export interface LLMSettings {
  /** "<provider>/<model>" as LiteLLM names it; null when none is set up. */
  model: string | null
  /** "app" when saved in Settings, "env" when it comes from the LLM_MODEL environment variable. */
  source: 'app' | 'env' | null
  /** The last characters of the saved key; the key itself never leaves the backend. */
  key_hint: string | null
}

/** What the AI model says a word means in its sentence, in the language of the pages. */
export interface Explanation {
  headword: string
  pronunciation: string
  part_of_speech: string
  meaning: string
  /** The whole sentence in the language of the pages; empty when it is already in it. */
  translation: string
}

/** Another app of the SOS series, as the site describes it. */
export interface OtherApp {
  slug: string
  name: string
  tagline: string
  summary: string
  url: string
  /** The image itself (a data address); null when it could not be loaded. */
  icon: string | null
  platforms: string[]
}

// The browser inside the app: web pages shown in the window, under a bar of the app's own, so
// that an article found there can be read in the reader. The desktop app gives the pages one
// (`window.sosBrowser`, from desktop/src/preload.ts), the Android app another (through its port,
// in native.ts); in a browser there is none.
import { isNative, nativeBrowser } from './native'

/** What the browser shows. */
export interface Browsed {
  url: string
  title: string
  back: boolean
  forward: boolean
  loading: boolean
}

/** A place in the window, in CSS pixels from its top left corner. */
export interface Box {
  x: number
  y: number
  width: number
  height: number
}

export interface InAppBrowser {
  /** Shows the page at a web address. */
  open(url: string): void
  /** Shows the browser at a place of the window; null hides it, as while something covers it. */
  place(box: Box | null): void
  go(step: 'back' | 'forward' | 'reload' | 'stop'): void
  /** Hears what the browser shows each time it changes; returns what stops hearing. */
  listen(heard: (state: Browsed) => void): () => void
}

declare global {
  interface Window {
    sosBrowser?: InAppBrowser
  }
}

/** The browser of the app the pages are shown in; null when they are shown in a browser. */
export function inAppBrowser(): InAppBrowser | null {
  return window.sosBrowser ?? (isNative() ? nativeBrowser() : null)
}

/** The web address for what is typed into the browser's address field, which may leave out the
 * scheme as browsers allow; null for what is not a web address. */
export function browsable(text: string): string | null {
  const typed = text.trim()
  if (!typed) return null
  const named = /^[a-z][a-z\d+.-]*:/i.test(typed)
  try {
    const url = new URL(named ? typed : `https://${typed}`)
    if (url.protocol !== 'https:' && url.protocol !== 'http:') return null
    // Without a scheme, a word alone is not taken for a site.
    if (!named && !url.hostname.includes('.')) return null
    return url.href
  } catch {
    return null
  }
}

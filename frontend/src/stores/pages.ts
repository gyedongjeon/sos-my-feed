import { defineStore } from 'pinia'
import { api } from '../api'
import { type MessageKey, t } from '../i18n'
import { firstAddress } from '../shared'
import type { Block, SavedPage } from '../types'

/** An address as the library keeps it, without the part that only points into the page; null
 * for what is not an address. */
function kept(address: string): string | null {
  try {
    const parsed = new URL(address.trim())
    parsed.hash = ''
    return parsed.href
  } catch {
    return null
  }
}

/** The library: pages from no feed, newest first, kept with their text. The backend keeps them. */
export const usePagesStore = defineStore('pages', {
  state: () => ({
    pages: [] as SavedPage[],
    busy: false,
    // What the last saving came to; null when there is nothing to say.
    message: null as MessageKey | null,
    // Why the library could not be loaded or changed.
    error: '',
  }),
  actions: {
    async load() {
      try {
        this.pages = await api<SavedPage[]>('/pages')
        this.error = ''
      } catch (e) {
        this.error = t('library.loadFailed', { error: (e as Error).message })
      }
    },
    /** The page kept at an address, if it is. */
    find(address: string): SavedPage | undefined {
      const url = kept(address)
      return this.pages.find((page) => page.url === url)
    },
    /** Saves the page at an address, under a title given for it such as its feed's or else its
     * own, and puts it at the top; undefined when it was not saved. */
    async save(address: string, title?: string): Promise<SavedPage | undefined> {
      if (this.busy) return
      this.message = null
      const url = kept(address)
      if (!url) {
        this.message = 'library.failed'
        return
      }
      if (this.find(url)) {
        this.message = 'library.duplicate'
        return
      }
      this.busy = true
      try {
        const saved = await api<SavedPage>('/pages', { method: 'POST', json: title ? { url, title } : { url } })
        this.pages = [saved, ...this.pages]
        this.message = 'library.saved'
        return saved
      } catch {
        this.message = 'library.failed'
      } finally {
        this.busy = false
      }
    },
    /** The page at the address in a text shared with the app, saved now unless it is kept
     * already; undefined when it could not be saved. */
    async keep(text: string): Promise<SavedPage | undefined> {
      const address = firstAddress(text) ?? text
      return this.find(address) ?? this.save(address)
    },
    /** Marks a page read, or unread again. The mark is shown at once and taken back if the
     * backend cannot keep it. */
    async mark(page: SavedPage, read: boolean) {
      if (page.read === read) return
      page.read = read
      try {
        await api(`/pages/${page.id}/read`, { method: 'PUT', json: { read } })
        this.error = ''
      } catch (e) {
        page.read = !read
        this.error = t('library.markFailed', { error: (e as Error).message })
      }
    },
    /** Keeps how far a page was read, from 0 (its start) to 1 (its end), to open it there again.
     * A place that cannot be kept is not worth a message: the page opens where it was before. */
    async place(page: SavedPage, position: number) {
      if (page.position === position) return
      page.position = position
      await api(`/pages/${page.id}/position`, { method: 'PUT', json: { position } }).catch(() => undefined)
    },
    async remove(id: number) {
      try {
        await api(`/pages/${id}`, { method: 'DELETE' })
        this.pages = this.pages.filter((page) => page.id !== id)
        this.error = ''
      } catch (e) {
        this.error = t('library.removeFailed', { error: (e as Error).message })
      }
    },
    /** The title and text of a page, as they were when it was saved. */
    text(id: number): Promise<{ title: string; blocks: Block[] }> {
      return api(`/pages/${id}/text`)
    },
  },
})

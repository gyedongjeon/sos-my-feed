import { defineStore } from 'pinia'
import { api } from '../api'
import { t } from '../i18n'
import type { Explanation, SavedWord, WordToSave } from '../types'

/** The reader's list of words, newest first. The backend keeps it. */
export const useWordsStore = defineStore('words', {
  state: () => ({
    words: [] as SavedWord[],
    error: '',
  }),
  actions: {
    async load() {
      try {
        this.words = await api<SavedWord[]>('/words')
        this.error = ''
      } catch (e) {
        this.error = t('words.loadFailed', { error: (e as Error).message })
      }
    },
    /** The word saved from this sentence of this article, if it is. */
    find(word: string, sentence: string, articleUrl: string): SavedWord | undefined {
      return this.words.find((w) => w.word === word && w.sentence === sentence && w.article_url === articleUrl)
    },
    /** Saves a word and puts it at the top of the list; undefined when it could not be saved. */
    async save(entry: WordToSave): Promise<SavedWord | undefined> {
      try {
        const saved = await api<SavedWord>('/words', { method: 'POST', json: entry })
        this.words = [saved, ...this.words.filter((w) => w.id !== saved.id)]
        this.error = ''
        return saved
      } catch (e) {
        this.error = t('words.saveFailed', { error: (e as Error).message })
      }
    },
    /** What the AI model says a word means in its sentence, in the language of the pages; it is
     * also shown with the saved words from that sentence. Throws a message for the reader. */
    async explain(word: string, sentence: string): Promise<Explanation> {
      let explanation: Explanation
      try {
        explanation = await api<Explanation>('/words/explain', { method: 'POST', json: { word, sentence } })
      } catch (e) {
        throw new Error(t('word.explainFailed', { error: (e as Error).message }))
      }
      for (const saved of this.words) if (saved.word === word && saved.sentence === sentence) saved.explanation = explanation
      return explanation
    },
    async remove(id: number) {
      try {
        await api(`/words/${id}`, { method: 'DELETE' })
        this.words = this.words.filter((w) => w.id !== id)
        this.error = ''
      } catch (e) {
        this.error = t('words.removeFailed', { error: (e as Error).message })
      }
    },
  },
})

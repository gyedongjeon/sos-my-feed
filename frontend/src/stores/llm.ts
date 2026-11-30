import { defineStore } from 'pinia'
import { api } from '../api'
import { t } from '../i18n'
import type { LLMSettings } from '../types'

/** The AI model that explains words, set up in Settings. The backend keeps it and its key. */
export const useLLMStore = defineStore('llm', {
  state: () => ({
    settings: null as LLMSettings | null,
    busy: false,
    // What the last save or removal came to, shown under the form.
    message: null as { ok: boolean; text: string } | null,
  }),
  getters: {
    /** Whether a model is set up, so that words are explained. */
    ready: (state) => !!state.settings?.model,
  },
  actions: {
    async load() {
      try {
        this.settings = await api<LLMSettings>('/settings/llm')
      } catch {
        // Without an answer, words are looked up as without a model.
        this.settings = null
      }
    },
    /** Saves the model with its key (empty keeps the saved one), then sends it a test request. */
    async save(model: string, apiKey: string) {
      this.busy = true
      this.message = null
      try {
        this.settings = await api<LLMSettings>('/settings/llm', { method: 'PUT', json: { model, api_key: apiKey.trim() } })
      } catch (e) {
        this.message = { ok: false, text: t('ai.saveFailed', { error: (e as Error).message }) }
        this.busy = false
        return
      }
      try {
        await api('/settings/llm/test', { method: 'POST' })
        this.message = { ok: true, text: t('ai.saved') }
      } catch (e) {
        this.message = { ok: false, text: t('ai.testFailed', { error: (e as Error).message }) }
      } finally {
        this.busy = false
      }
    },
    async remove() {
      this.busy = true
      this.message = null
      try {
        this.settings = await api<LLMSettings>('/settings/llm', { method: 'DELETE' })
      } catch (e) {
        this.message = { ok: false, text: t('ai.removeFailed', { error: (e as Error).message }) }
      } finally {
        this.busy = false
      }
    },
  },
})

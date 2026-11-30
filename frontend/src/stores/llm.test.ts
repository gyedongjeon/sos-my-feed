import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { LLMSettings } from '../types'
import { useLLMStore } from './llm'

const NONE: LLMSettings = { model: null, source: null, key_hint: null }
const GEMINI: LLMSettings = { model: 'gemini/gemini-3.1-flash-lite', source: 'app', key_hint: '1234' }

type Answer = { status?: number; body?: unknown }

function backend(answers: Record<string, Answer>) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => {
    const answer = answers[`${init?.method ?? 'GET'} ${url}`] ?? { status: 500, body: { detail: 'database is locked' } }
    return new Response(answer.body === undefined ? null : JSON.stringify(answer.body), { status: answer.status ?? 200 })
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

beforeEach(() => {
  vi.stubGlobal('navigator', { language: 'en-US' })
  setActivePinia(createPinia())
})
afterEach(() => vi.unstubAllGlobals())

describe('the AI model', () => {
  it('is not there until one is set up', async () => {
    backend({ 'GET /api/settings/llm': { body: NONE } })
    const store = useLLMStore()
    await store.load()
    expect(store.ready).toBe(false)
  })

  it('is ready once a model is set up', async () => {
    backend({ 'GET /api/settings/llm': { body: GEMINI } })
    const store = useLLMStore()
    await store.load()
    expect(store.ready).toBe(true)
    expect(store.settings).toEqual(GEMINI)
  })

  it('is saved with its key and then tried', async () => {
    const fetchMock = backend({ 'PUT /api/settings/llm': { body: GEMINI }, 'POST /api/settings/llm/test': { status: 204 } })
    const store = useLLMStore()
    await store.save('gemini/gemini-3.1-flash-lite', ' key-1234 ')
    expect(JSON.parse(fetchMock.mock.calls[0][1]!.body as string)).toEqual({ model: 'gemini/gemini-3.1-flash-lite', api_key: 'key-1234' })
    expect(store.settings).toEqual(GEMINI)
    expect(store.message).toEqual({ ok: true, text: 'Saved. The model answered a test request, so everything is ready.' })
  })

  it('says when it was saved but does not answer', async () => {
    backend({ 'PUT /api/settings/llm': { body: GEMINI }, 'POST /api/settings/llm/test': { status: 502, body: { detail: 'The API key is invalid.' } } })
    const store = useLLMStore()
    await store.save('gemini/gemini-3.1-flash-lite', 'wrong')
    expect(store.settings).toEqual(GEMINI)
    expect(store.message).toEqual({ ok: false, text: 'Saved, but the test request failed. The API key is invalid.' })
  })

  it('says when it could not be saved', async () => {
    backend({ 'PUT /api/settings/llm': { status: 422, body: { detail: 'Enter the API key for this provider.' } } })
    const store = useLLMStore()
    await store.save('anthropic/claude-haiku-5-5', '')
    expect(store.ready).toBe(false)
    expect(store.message).toEqual({ ok: false, text: 'Could not save: Enter the API key for this provider.' })
  })

  it('can be removed', async () => {
    backend({ 'GET /api/settings/llm': { body: GEMINI }, 'DELETE /api/settings/llm': { body: NONE } })
    const store = useLLMStore()
    await store.load()
    await store.remove()
    expect(store.ready).toBe(false)
  })
})

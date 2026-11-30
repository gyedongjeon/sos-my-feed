import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { SavedWord } from '../types'
import { useWordsStore } from './words'

const ARTICLE = { article_url: 'https://example.org/harbour', article_title: 'Boats at dawn', source: 'Example News' }
const saved = (id: number, word: string, sentence: string): SavedWord => ({ id, word, sentence, ...ARTICLE, saved_at: `2026-11-30T10:00:0${id}Z`, explanation: null })
const HARBOUR = saved(1, 'harbour', 'The boats left the harbour.')
const DAWN = saved(2, 'dawn', 'They left at dawn.')

type Answer = { status?: number; body?: unknown }

// A backend that answers each "METHOD /path" with what is given for it, and fails any other.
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

describe('the list of words', () => {
  it('is what the backend keeps', async () => {
    backend({ 'GET /api/words': { body: [HARBOUR] } })
    const store = useWordsStore()
    await store.load()
    expect(store.words).toEqual([HARBOUR])
    expect(store.error).toBe('')
  })

  it('says when it cannot be loaded', async () => {
    backend({})
    const store = useWordsStore()
    await store.load()
    expect(store.error).toBe('Could not load your words: database is locked')
  })

  it('finds a word saved from the same sentence of the same article', async () => {
    backend({ 'GET /api/words': { body: [HARBOUR] } })
    const store = useWordsStore()
    await store.load()
    expect(store.find('harbour', HARBOUR.sentence, ARTICLE.article_url)).toEqual(HARBOUR)
    expect(store.find('harbour', HARBOUR.sentence, 'https://example.org/other')).toBeUndefined()
    expect(store.find('boats', HARBOUR.sentence, ARTICLE.article_url)).toBeUndefined()
  })
})

describe('saving a word', () => {
  it('puts it at the top of the list, once', async () => {
    const fetchMock = backend({ 'GET /api/words': { body: [HARBOUR] }, 'POST /api/words': { status: 201, body: DAWN } })
    const store = useWordsStore()
    await store.load()
    const entry = { word: 'dawn', sentence: DAWN.sentence, ...ARTICLE }
    await store.save(entry)
    await store.save(entry)
    expect(store.words).toEqual([DAWN, HARBOUR])
    expect(JSON.parse(fetchMock.mock.calls[1][1]!.body as string)).toEqual(entry)
  })

  it('says when it fails', async () => {
    backend({ 'GET /api/words': { body: [] } })
    const store = useWordsStore()
    await store.load()
    expect(await store.save({ word: 'dawn', sentence: DAWN.sentence, ...ARTICLE })).toBeUndefined()
    expect(store.error).toBe('Could not save the word: database is locked')
  })

  it('can be undone by removing it', async () => {
    backend({ 'GET /api/words': { body: [DAWN, HARBOUR] }, 'DELETE /api/words/2': { status: 204 } })
    const store = useWordsStore()
    await store.load()
    await store.remove(2)
    expect(store.words).toEqual([HARBOUR])
  })
})

describe('explaining a word', () => {
  const EXPLAINED = { headword: 'harbour', pronunciation: 'ˈhɑːbə', part_of_speech: 'noun', meaning: 'port', translation: '' }

  it('gives what the model said, and shows it with the saved word from that sentence', async () => {
    const fetchMock = backend({ 'GET /api/words': { body: [HARBOUR, DAWN] }, 'POST /api/words/explain': { body: EXPLAINED } })
    const store = useWordsStore()
    await store.load()
    expect(await store.explain('harbour', HARBOUR.sentence)).toEqual(EXPLAINED)
    expect(JSON.parse(fetchMock.mock.calls[1][1]!.body as string)).toEqual({ word: 'harbour', sentence: HARBOUR.sentence })
    expect(store.words.map((w) => w.explanation)).toEqual([EXPLAINED, null])
  })

  it('throws what went wrong, for the place that asked to show', async () => {
    backend({ 'POST /api/words/explain': { status: 502, body: { detail: 'No model is configured.' } } })
    const store = useWordsStore()
    await expect(store.explain('harbour', HARBOUR.sentence)).rejects.toThrow('Could not explain the word: No model is configured.')
  })
})

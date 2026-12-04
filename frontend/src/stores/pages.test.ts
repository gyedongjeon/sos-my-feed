import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { SavedPage } from '../types'
import { usePagesStore } from './pages'

const page = (id: number, path: string, read = false): SavedPage => ({
  id,
  url: `https://example.org/${path}`,
  title: path,
  read,
  saved_at: `2026-12-0${id}T10:00:00Z`,
  position: 0,
})
const ESSAY = page(1, 'essay')
const NOTES = page(2, 'notes')

type Answer = { status?: number; body?: unknown }

// A backend that answers each "METHOD /path" with what is given for it, and fails any other.
function backend(answers: Record<string, Answer>) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => {
    const answer = answers[`${init?.method ?? 'GET'} ${url}`] ?? { status: 502, body: { detail: 'Could not read this page.' } }
    return new Response(answer.body === undefined ? null : JSON.stringify(answer.body), { status: answer.status ?? 200 })
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

// The store as it is once the page has loaded the given pages.
async function loaded(pages: SavedPage[], answers: Record<string, Answer> = {}) {
  const fetchMock = backend({ 'GET /api/pages': { body: pages }, ...answers })
  const store = usePagesStore()
  await store.load()
  fetchMock.mockClear()
  return { store, fetchMock }
}

beforeEach(() => {
  vi.stubGlobal('navigator', { language: 'en-US' })
  setActivePinia(createPinia())
})
afterEach(() => vi.unstubAllGlobals())

describe('the library', () => {
  it('is what the backend keeps', async () => {
    const { store } = await loaded([NOTES, ESSAY])
    expect(store.pages).toEqual([NOTES, ESSAY])
  })

  it('says why it could not be loaded', async () => {
    backend({})
    const store = usePagesStore()
    await store.load()
    expect(store.error).toContain('Could not read this page.')
  })
})

describe('saving a page', () => {
  it('puts it at the top of the library', async () => {
    const { store, fetchMock } = await loaded([ESSAY], { 'POST /api/pages': { status: 201, body: NOTES } })
    expect(await store.save(' https://example.org/notes#part ')).toEqual(NOTES)
    expect(fetchMock.mock.calls[0][1]!.body).toBe('{"url":"https://example.org/notes"}')
    expect(store.pages).toEqual([NOTES, ESSAY])
    expect(store.message).toBe('library.saved')
  })

  it('does not ask for a page that is already there', async () => {
    const { store, fetchMock } = await loaded([ESSAY])
    expect(await store.save(ESSAY.url)).toBeUndefined()
    expect(store.message).toBe('library.duplicate')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('reports a page that cannot be read', async () => {
    const { store } = await loaded([])
    expect(await store.save('https://example.org/gone')).toBeUndefined()
    expect(store.message).toBe('library.failed')
    expect(store.busy).toBe(false)
  })

  it('reports what is not an address', async () => {
    const { store, fetchMock } = await loaded([])
    expect(await store.save('not an address')).toBeUndefined()
    expect(store.message).toBe('library.failed')
    expect(fetchMock).not.toHaveBeenCalled()
  })
})

describe('marking a page', () => {
  it('shows the mark at once and keeps it', async () => {
    const { store, fetchMock } = await loaded([ESSAY], { 'PUT /api/pages/1/read': { status: 204 } })
    await store.mark(store.pages[0], true)
    expect(store.pages[0].read).toBe(true)
    expect(fetchMock.mock.calls[0][1]!.body).toBe('{"read":true}')
  })

  it('takes the mark back when the backend cannot keep it', async () => {
    const { store } = await loaded([ESSAY])
    await store.mark(store.pages[0], true)
    expect(store.pages[0].read).toBe(false)
    expect(store.error).toContain('Could not read this page.')
  })

  it('asks nothing when the page is marked so already', async () => {
    const { store, fetchMock } = await loaded([page(1, 'essay', true)])
    await store.mark(store.pages[0], true)
    expect(fetchMock).not.toHaveBeenCalled()
  })
})

describe('removing a page', () => {
  it('takes it out of the library', async () => {
    const { store } = await loaded([NOTES, ESSAY], { 'DELETE /api/pages/2': { status: 204 } })
    await store.remove(2)
    expect(store.pages).toEqual([ESSAY])
  })

  it('keeps it when the backend cannot remove it', async () => {
    const { store } = await loaded([ESSAY])
    await store.remove(1)
    expect(store.pages).toEqual([ESSAY])
    expect(store.error).toContain('Could not read this page.')
  })
})

describe('the text of a page', () => {
  it('is the one kept when the page was saved', async () => {
    const text = { title: 'essay', blocks: [{ kind: 'paragraph', text: 'Kept.' }] }
    const { store } = await loaded([ESSAY], { 'GET /api/pages/1/text': { body: text } })
    expect(await store.text(1)).toEqual(text)
  })
})

describe('keeping a shared page', () => {
  it('saves a page that is not there yet', async () => {
    const { store } = await loaded([ESSAY], { 'POST /api/pages': { status: 201, body: NOTES } })
    expect(await store.keep('https://example.org/notes')).toEqual(NOTES)
  })

  it('takes the address out of the text shared with it', async () => {
    const { store, fetchMock } = await loaded([], { 'POST /api/pages': { status: 201, body: NOTES } })
    expect(await store.keep('Notes https://example.org/notes.')).toEqual(NOTES)
    expect(fetchMock.mock.calls[0][1]!.body).toBe('{"url":"https://example.org/notes"}')
  })

  it('finds a page that is there already', async () => {
    const { store, fetchMock } = await loaded([ESSAY])
    expect(await store.keep(`${ESSAY.url}#part`)).toEqual(ESSAY)
    expect(fetchMock).not.toHaveBeenCalled()
    expect(store.message).toBeNull()
  })

  it('is nothing when the page cannot be read', async () => {
    const { store } = await loaded([])
    expect(await store.keep('https://example.org/gone')).toBeUndefined()
    expect(store.message).toBe('library.failed')
  })
})

describe('an article kept from the reader', () => {
  it('is found by its address', async () => {
    const { store } = await loaded([ESSAY])
    expect(store.find(`${ESSAY.url}#top`)).toEqual(ESSAY)
    expect(store.find('https://example.org/other')).toBeUndefined()
    expect(store.find('not an address')).toBeUndefined()
  })

  it('is saved under the title of its feed', async () => {
    const { store, fetchMock } = await loaded([], { 'POST /api/pages': { status: 201, body: NOTES } })
    await store.save(NOTES.url, 'Notes, as the feed calls them')
    expect(fetchMock.mock.calls[0][1]!.body).toBe('{"url":"https://example.org/notes","title":"Notes, as the feed calls them"}')
  })
})

describe('how far a page was read', () => {
  it('is kept', async () => {
    const { store, fetchMock } = await loaded([ESSAY], { 'PUT /api/pages/1/position': { status: 204 } })
    await store.place(store.pages[0], 0.4)
    expect(store.pages[0].position).toBe(0.4)
    expect(fetchMock.mock.calls[0][1]!.body).toBe('{"position":0.4}')
  })

  it('asks nothing when it has not changed', async () => {
    const { store, fetchMock } = await loaded([ESSAY])
    await store.place(store.pages[0], 0)
    expect(fetchMock).not.toHaveBeenCalled()
  })
})

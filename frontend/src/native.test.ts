import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

type Sent = { id: number; method?: string; path?: string; body?: string | null; save?: object }

// The port the Android app gives its pages, answering as the test says.
function androidApp(answer: (message: Sent) => object) {
  const sent: Sent[] = []
  const port = {
    onmessage: null as ((event: { data: string }) => void) | null,
    postMessage(text: string) {
      const message = JSON.parse(text) as Sent
      sent.push(message)
      queueMicrotask(() => port.onmessage?.({ data: JSON.stringify({ id: message.id, ...answer(message) }) }))
    },
  }
  vi.stubGlobal('window', { sosNative: port })
  return sent
}

beforeEach(() => vi.resetModules())
afterEach(() => vi.unstubAllGlobals())

describe('in the Android app', () => {
  it('asks the app instead of a server', async () => {
    const sent = androidApp(() => ({ status: 201, body: '{"title":"News"}' }))
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const { api } = await import('./api')
    expect(await api('/feeds', { method: 'POST', json: { url: 'https://example.org/feed' } })).toEqual({ title: 'News' })
    expect(sent[0]).toMatchObject({ method: 'POST', path: '/api/feeds', body: '{"url":"https://example.org/feed"}' })
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('gives each request its own answer', async () => {
    androidApp((message) => ({ status: 200, body: JSON.stringify(message.path) }))
    const { api } = await import('./api')
    expect(await Promise.all([api('/words'), api('/feeds')])).toEqual(['/api/words', '/api/feeds'])
  })

  it("throws the app's message when a request fails", async () => {
    androidApp(() => ({ status: 502, body: '{"detail":"Could not read this feed."}' }))
    const { api } = await import('./api')
    await expect(api('/feeds')).rejects.toThrow('Could not read this feed.')
  })

  it('returns nothing for 204 No Content', async () => {
    androidApp(() => ({ status: 204, body: '' }))
    const { api } = await import('./api')
    expect(await api('/feeds/1', { method: 'DELETE' })).toBeUndefined()
  })

  it('hands over a file to save', async () => {
    const sent = androidApp(() => ({ status: 204, body: '' }))
    const { saveFile } = await import('./native')
    saveFile('news.md', '# News', 'text/markdown')
    expect(sent[0].save).toEqual({ name: 'news.md', text: '# News', type: 'text/markdown' })
  })
})

describe('in a browser', () => {
  it('knows it is not the Android app', async () => {
    vi.stubGlobal('window', {})
    const { isNative } = await import('./native')
    expect(isNative()).toBe(false)
  })
})

describe('the back button of the phone', () => {
  const dialog = (cancels: boolean) => ({
    dispatchEvent: vi.fn((event: Event) => (cancels && event.preventDefault(), !event.defaultPrevented)),
    close: vi.fn(),
  })

  it('closes the open article', async () => {
    const open = dialog(false)
    vi.stubGlobal('document', { querySelector: () => open })
    const { goBack } = await import('./native')
    expect(goBack()).toBe(true)
    expect(open.close).toHaveBeenCalled()
  })

  it('closes what is open over the article first', async () => {
    const open = dialog(true)
    vi.stubGlobal('document', { querySelector: () => open })
    const { goBack } = await import('./native')
    expect(goBack()).toBe(true)
    expect(open.close).not.toHaveBeenCalled()
  })

  it('is left to the app when no article is open', async () => {
    vi.stubGlobal('document', { querySelector: () => null })
    const { goBack } = await import('./native')
    expect(goBack()).toBe(false)
  })
})

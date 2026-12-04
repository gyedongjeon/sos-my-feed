import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

type Sent = { id: number; method?: string; path?: string; body?: string | null; save?: object; volumeKeys?: boolean }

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

  it('closes an open menu where no article is open', async () => {
    vi.stubGlobal('document', { querySelector: () => null })
    const { goBack, onBack } = await import('./native')
    let open = true
    const remove = onBack(() => open && !(open = false))
    expect(goBack()).toBe(true)
    expect(open).toBe(false)
    expect(goBack()).toBe(false)
    open = true
    remove()
    expect(goBack()).toBe(false)
  })

  it('is left to the app when no article is open', async () => {
    vi.stubGlobal('document', { querySelector: () => null })
    const { goBack } = await import('./native')
    expect(goBack()).toBe(false)
  })
})

describe('the volume keys of the phone', () => {
  it('turn the pages of the open article as the page keys do', async () => {
    class Key extends Event {
      key: string
      constructor(type: string, init: KeyboardEventInit) {
        super(type, init)
        this.key = init.key!
      }
    }
    vi.stubGlobal('KeyboardEvent', Key)
    const keys: string[] = []
    vi.stubGlobal('document', { querySelector: () => ({ dispatchEvent: (event: Key) => keys.push(event.key) }) })
    const { turnPage } = await import('./native')
    turnPage(true)
    turnPage(false)
    expect(keys).toEqual(['PageDown', 'PageUp'])
  })

  it('do nothing when no article is open', async () => {
    vi.stubGlobal('document', { querySelector: () => null })
    const { turnPage } = await import('./native')
    expect(() => turnPage(true)).not.toThrow()
  })

  it('are asked for from the Android app and given back', async () => {
    const sent = androidApp(() => ({ status: 204, body: '' }))
    const { takeVolumeKeys } = await import('./native')
    takeVolumeKeys(true)
    takeVolumeKeys(false)
    expect(sent.map((message) => message.volumeKeys)).toEqual([true, false])
  })

  it('are left alone in a browser', async () => {
    vi.stubGlobal('window', {})
    const { takeVolumeKeys } = await import('./native')
    expect(() => takeVolumeKeys(true)).not.toThrow()
  })
})

describe('the browser of the Android app', () => {
  it('is the one the pages are given there', async () => {
    androidApp(() => ({ status: 204, body: '' }))
    const { inAppBrowser } = await import('./browser')
    expect(inAppBrowser()).not.toBeNull()
  })

  it('is asked to open, place, and steer pages', async () => {
    const sent = androidApp(() => ({ status: 204, body: '' }))
    const { inAppBrowser } = await import('./browser')
    const browser = inAppBrowser()!
    browser.open('https://example.org/')
    browser.place({ x: 0, y: 64, width: 412, height: 700 })
    browser.place(null)
    browser.go('back')
    expect(sent.map((message) => (message as { browse?: object }).browse)).toEqual([
      { open: 'https://example.org/' },
      { place: { x: 0, y: 64, width: 412, height: 700 } },
      { place: null },
      { go: 'back' },
    ])
  })

  it('says what it shows to those who listen, from when they start', async () => {
    const sent = androidApp(() => ({ status: 204, body: '' }))
    const { inAppBrowser } = await import('./browser')
    const heard: string[] = []
    const stop = inAppBrowser()!.listen((state) => heard.push(state.url))
    expect((sent[0] as { browse?: object }).browse).toEqual({ tell: true })
    const shown = { title: '', back: false, forward: false, loading: false }
    window.sosBrowsed!({ url: 'https://example.org/a', ...shown })
    stop()
    window.sosBrowsed!({ url: 'https://example.org/b', ...shown })
    expect(heard).toEqual(['https://example.org/a'])
  })
})

import { afterEach, describe, expect, it, vi } from 'vitest'
import { browsable, inAppBrowser } from './browser'

describe('an address typed into the browser', () => {
  it('is kept as it is when it is a web address', () => {
    expect(browsable('https://example.org/a?b=1')).toBe('https://example.org/a?b=1')
    expect(browsable('  http://example.org  ')).toBe('http://example.org/')
  })

  it('is taken to be on https when it names no scheme', () => {
    expect(browsable('example.org/story')).toBe('https://example.org/story')
    expect(browsable('www.example.org')).toBe('https://www.example.org/')
  })

  it('is none when it is not a web address', () => {
    expect(browsable('')).toBeNull()
    expect(browsable('two words')).toBeNull()
    expect(browsable('word')).toBeNull()
    expect(browsable('javascript:alert(1)')).toBeNull()
    expect(browsable('file:///etc/passwd')).toBeNull()
    expect(browsable('mailto:someone@example.org')).toBeNull()
  })
})

describe('the browser inside the app', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('is the one the desktop app gives the pages', () => {
    const given = { open: vi.fn(), place: vi.fn(), go: vi.fn(), listen: vi.fn() }
    vi.stubGlobal('window', { sosBrowser: given })
    expect(inAppBrowser()).toBe(given)
  })

  it('is none in a browser', () => {
    vi.stubGlobal('window', {})
    expect(inAppBrowser()).toBeNull()
  })
})

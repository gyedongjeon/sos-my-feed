import { describe, expect, test } from 'vitest'
import { boundsOf, fromApp, opensInside } from '../src/browser'

describe('what the browser inside the app opens', () => {
  test('web pages', () => {
    expect(opensInside('https://example.org/story')).toBe(true)
    expect(opensInside('http://example.org/')).toBe(true)
  })

  test('nothing else', () => {
    expect(opensInside('file:///etc/passwd')).toBe(false)
    expect(opensInside('javascript:alert(1)')).toBe(false)
    expect(opensInside('mailto:someone@example.org')).toBe(false)
    expect(opensInside('not an address')).toBe(false)
    expect(opensInside(42)).toBe(false)
  })
})

describe('where the browser is placed', () => {
  test('is the place the pages give, in whole pixels of the window', () => {
    expect(boundsOf({ x: 0, y: 64.4, width: 990.2, height: 620.6 }, 1)).toEqual({ x: 0, y: 64, width: 990, height: 621 })
  })

  test('follows the zoom of the pages', () => {
    expect(boundsOf({ x: 10, y: 50, width: 400, height: 300 }, 1.5)).toEqual({ x: 15, y: 75, width: 600, height: 450 })
  })

  test('is nowhere when the pages hide it or give no place', () => {
    expect(boundsOf(null, 1)).toBeNull()
    expect(boundsOf({ x: 0, y: 0, width: 0, height: 100 }, 1)).toBeNull()
    expect(boundsOf({ x: 0, y: 0, width: '100', height: 100 }, 1)).toBeNull()
    expect(boundsOf({ x: -5, y: 0, width: 100, height: 100 }, 1)).toBeNull()
    expect(boundsOf({ x: 0, y: 0, width: Infinity, height: 100 }, 1)).toBeNull()
    expect(boundsOf('everywhere', 1)).toBeNull()
  })
})

describe('who may steer the browser', () => {
  test('the pages of the app', () => {
    expect(fromApp('http://127.0.0.1:5123/browse?url=x', 'http://127.0.0.1:5123')).toBe(true)
  })

  test('not a page from elsewhere, nor before the app is served', () => {
    expect(fromApp('http://127.0.0.1:5124/', 'http://127.0.0.1:5123')).toBe(false)
    expect(fromApp('http://127.0.0.1:51234/', 'http://127.0.0.1:5123')).toBe(false)
    expect(fromApp('https://example.org/', 'http://127.0.0.1:5123')).toBe(false)
    expect(fromApp('data:text/html,hi', 'http://127.0.0.1:5123')).toBe(false)
    expect(fromApp(undefined, 'http://127.0.0.1:5123')).toBe(false)
    expect(fromApp('http://127.0.0.1:5123/', null)).toBe(false)
  })
})

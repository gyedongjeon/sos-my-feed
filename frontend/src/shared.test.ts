import { describe, expect, it } from 'vitest'
import { droppedAddress, firstAddress } from './shared'

describe('the address in a shared text', () => {
  it('is the first web address in it', () => {
    expect(firstAddress('A story https://example.org/a?b=1 via News')).toBe('https://example.org/a?b=1')
    expect(firstAddress('http://example.org/one http://example.org/two')).toBe('http://example.org/one')
  })

  it('leaves out the punctuation that closes a sentence or brackets', () => {
    expect(firstAddress('Read this: https://example.org/story.')).toBe('https://example.org/story')
    expect(firstAddress('(https://example.org/story)')).toBe('https://example.org/story')
  })

  it('is none when the text holds no web address', () => {
    expect(firstAddress('nothing here')).toBeNull()
    expect(firstAddress('ftp://example.org/file javascript:alert(1)')).toBeNull()
  })
})

describe('the address of a dropped link', () => {
  const dropped = (data: Record<string, string>) => ({ getData: (type: string) => data[type] ?? '' })

  it('is the first address of its list of addresses, past the comments', () => {
    expect(droppedAddress(dropped({ 'text/uri-list': '# from a page\r\nhttps://example.org/a\r\nhttps://example.org/b', 'text/plain': 'x' }))).toBe(
      'https://example.org/a',
    )
  })

  it('is taken from its text when there is no list', () => {
    expect(droppedAddress(dropped({ 'text/plain': 'See https://example.org/a' }))).toBe('https://example.org/a')
  })

  it('is none for a drop of anything else', () => {
    expect(droppedAddress(dropped({ 'text/plain': 'just words' }))).toBeNull()
    expect(droppedAddress(dropped({}))).toBeNull()
  })
})

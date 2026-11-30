import { describe, expect, it } from 'vitest'
import { chosenWord, dictionaryLinks } from './words'

describe('the words chosen in an article', () => {
  it('are what was selected, without the punctuation and spaces around them', () => {
    expect(chosenWord('harbour')).toBe('harbour')
    expect(chosenWord('  “harbour,” ')).toBe('harbour')
    expect(chosenWord('give\n up')).toBe('give up')
    expect(chosenWord("don't")).toBe("don't")
  })

  it('may be in any script', () => {
    expect(chosenWord('항구')).toBe('항구')
    expect(chosenWord('港口。')).toBe('港口')
  })

  it('are nothing when no letter is selected', () => {
    expect(chosenWord('')).toBeNull()
    expect(chosenWord('  ')).toBeNull()
    expect(chosenWord('2026, ')).toBeNull()
  })

  it('are nothing when more than a phrase is selected', () => {
    expect(chosenWord('one two three four five')).toBe('one two three four five')
    expect(chosenWord('one two three four five six')).toBeNull()
    expect(chosenWord('港'.repeat(41))).toBeNull()
  })
})

describe('the links to look a word up', () => {
  it('search the Wiktionary in the language of the pages', () => {
    expect(dictionaryLinks('harbour', 'ko').wiktionary).toBe(
      'https://ko.wiktionary.org/w/index.php?search=harbour&go=Go',
    )
  })

  it('search the one Chinese Wiktionary for either script', () => {
    expect(dictionaryLinks('港口', 'zh-Hant').wiktionary).toMatch(/^https:\/\/zh\.wiktionary\.org\//)
    expect(dictionaryLinks('港口', 'zh-Hans').wiktionary).toMatch(/^https:\/\/zh\.wiktionary\.org\//)
  })

  it('search Google for what was asked, in the language of the pages', () => {
    const google = new URL(dictionaryLinks('give up', 'ko', 'give up 뜻').google)
    expect(google.origin + google.pathname).toBe('https://www.google.com/search')
    expect(google.searchParams.get('q')).toBe('give up 뜻')
    expect(google.searchParams.get('hl')).toBe('ko')
  })

  it('escape the word', () => {
    expect(dictionaryLinks('R&D', 'en').wiktionary).toContain('search=R%26D&')
  })
})

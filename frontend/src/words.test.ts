import { describe, expect, it } from 'vitest'
import { chosenWord, dictionaryLinks, markWord, sentenceAround } from './words'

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

describe('the sentence a word was chosen in', () => {
  const text = 'Boats left at dawn. The harbour was quiet! Gulls flew over it.'

  it('is the one the selection starts in', () => {
    const at = text.indexOf('harbour')
    expect(sentenceAround(text, at, at + 'harbour'.length)).toBe('The harbour was quiet!')
    expect(sentenceAround(text, 0, 5)).toBe('Boats left at dawn.')
    expect(sentenceAround(text, text.length - 3, text.length - 1)).toBe('Gulls flew over it.')
  })

  it('runs on to the end of the selection when it spans two sentences', () => {
    const start = text.indexOf('dawn')
    expect(sentenceAround(text, start, text.indexOf('harbour') + 3)).toBe('Boats left at dawn. The harbour was quiet!')
  })

  it('is cut where a sentence ends in any script', () => {
    const chinese = '船在黎明离开。港口很安静。'
    expect(sentenceAround(chinese, chinese.indexOf('港口'), chinese.indexOf('港口') + 2)).toBe('港口很安静。')
  })
})

describe('a saved word in its sentence', () => {
  it('is marked where it first stands, whatever its case', () => {
    expect(markWord('Harbour lights. The harbour.', 'harbour')).toEqual([
      { text: 'Harbour', marked: true },
      { text: ' lights. The harbour.', marked: false },
    ])
  })

  it('leaves the sentence unmarked when the word is not there', () => {
    expect(markWord('The boats.', 'harbour')).toEqual([{ text: 'The boats.', marked: false }])
  })
})

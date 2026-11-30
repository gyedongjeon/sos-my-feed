// A word the reader selects in an article, and where it can be looked up.
import type { PageLanguage } from './languages'

// More than this is a sentence rather than a word or phrase to look up.
const MOST_WORDS = 5
const MOST_LETTERS = 40
const LETTER = /\p{L}/u
// What may stand around a word without being part of it: punctuation, symbols, and spaces.
const AROUND = /^[^\p{L}\p{M}\p{N}]+|[^\p{L}\p{M}\p{N}]+$/gu

/** The word or short phrase in a selection of text, without the punctuation and spaces around
 * it; null when there is no letter in it or it is longer than a phrase. */
export function chosenWord(selected: string): string | null {
  const word = selected.replace(AROUND, '').replace(/\s+/g, ' ')
  if (!LETTER.test(word) || word.length > MOST_LETTERS || word.split(' ').length > MOST_WORDS) return null
  return word
}

// Wiktionary has one edition for Chinese, written in either script.
const wiktionaryEdition = (language: PageLanguage) => (language.startsWith('zh') ? 'zh' : language)

/** Where a word is looked up without a model: the Wiktionary in the language of the pages,
 * which goes straight to the word's entry when there is one, and Google, searched for `query`
 * (the word and "meaning" in the language of the pages). */
export function dictionaryLinks(word: string, language: PageLanguage, query = word): { wiktionary: string; google: string } {
  const wiktionary = new URL(`https://${wiktionaryEdition(language)}.wiktionary.org/w/index.php`)
  wiktionary.search = new URLSearchParams({ search: word, go: 'Go' }).toString()
  const google = new URL('https://www.google.com/search')
  google.search = new URLSearchParams({ q: query, hl: language }).toString()
  return { wiktionary: wiktionary.href, google: google.href }
}

/** The sentence of `text` that the selection from `start` to `end` stands in, or the sentences
 * when it runs over more than one, without the spaces around them. */
export function sentenceAround(text: string, start: number, end: number): string {
  let from = 0
  let to = text.length
  for (const { index, segment } of new Intl.Segmenter(undefined, { granularity: 'sentence' }).segment(text)) {
    if (index <= start) from = index
    if (index + segment.length >= end) {
      to = index + segment.length
      break
    }
  }
  return text.slice(from, to).trim()
}

/** A sentence in pieces, with the first place `word` stands in it (whatever its case) marked. */
export function markWord(sentence: string, word: string): { text: string; marked: boolean }[] {
  const start = word ? sentence.toLowerCase().indexOf(word.toLowerCase()) : -1
  if (start < 0) return [{ text: sentence, marked: false }]
  return [
    { text: sentence.slice(0, start), marked: false },
    { text: sentence.slice(start, start + word.length), marked: true },
    { text: sentence.slice(start + word.length), marked: false },
  ].filter((piece) => piece.text)
}

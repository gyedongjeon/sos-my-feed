import { describe, expect, it } from 'vitest'
import { LANGUAGES } from './languages'
import { shareAddress, shareLink, tagged } from './share'

describe('the link to share the app', () => {
  it('leads to the English page without a language in its path', () => {
    expect(shareAddress('en')).toBe('https://sosmy.app/feed/')
  })

  it("leads to the page in the reader's language", () => {
    expect(shareAddress('ko')).toBe('https://sosmy.app/ko/feed/')
  })

  it('names the Chinese pages in lower case, as the site does', () => {
    expect(shareAddress('zh-Hans')).toBe('https://sosmy.app/zh-hans/feed/')
    expect(shareAddress('zh-Hant')).toBe('https://sosmy.app/zh-hant/feed/')
  })

  it('leads to a page of its own for every language', () => {
    expect(new Set(LANGUAGES.map((l) => shareAddress(l.code))).size).toBe(LANGUAGES.length)
  })

  it('says only that the visit came from the app', () => {
    const url = new URL(shareLink('ko'))
    expect(url.origin + url.pathname).toBe(shareAddress('ko'))
    expect(Object.fromEntries(url.searchParams)).toEqual({
      utm_source: 'sos-my-feed',
      utm_medium: 'referral',
      utm_campaign: 'app_share',
    })
  })
})

describe('a link to another app', () => {
  it('keeps the address and says only that the visit came from the app', () => {
    expect(tagged('https://sosmy.app/ko/language/', 'app_list')).toBe(
      'https://sosmy.app/ko/language/?utm_source=sos-my-feed&utm_medium=referral&utm_campaign=app_list',
    )
  })
})

import type { PageLanguage } from './languages'

const SITE = 'https://sosmy.app'

/** What the site calls a language of the pages. */
export const siteLocale = (language: PageLanguage): string => language.toLowerCase()

/** An address of the site with where the visit comes from, for its analytics: the app, never who uses it. */
export function tagged(address: string, campaign: string): string {
  const url = new URL(address)
  url.searchParams.set('utm_source', 'sos-my-feed')
  url.searchParams.set('utm_medium', 'referral') // a channel GA4 knows
  url.searchParams.set('utm_campaign', campaign)
  return url.href
}

/** The app's page on the site, in a language of the pages. */
export function shareAddress(language: PageLanguage): string {
  return language === 'en' ? `${SITE}/feed/` : `${SITE}/${siteLocale(language)}/feed/`
}

export const shareLink = (language: PageLanguage): string => tagged(shareAddress(language), 'app_share')

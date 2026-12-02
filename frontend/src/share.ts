import type { PageLanguage } from './languages'

const SITE = 'https://sosmy.app'

/** The app's page on the site, in a language of the pages. */
export function shareAddress(language: PageLanguage): string {
  return language === 'en' ? `${SITE}/feed/` : `${SITE}/${language.toLowerCase()}/feed/`
}

/** The address with where the visit comes from, for the site's analytics: the app, never who shared it. */
export function shareLink(language: PageLanguage): string {
  const url = new URL(shareAddress(language))
  url.searchParams.set('utm_source', 'sos-my-feed')
  url.searchParams.set('utm_medium', 'referral') // a channel GA4 knows
  url.searchParams.set('utm_campaign', 'app_share')
  return url.href
}

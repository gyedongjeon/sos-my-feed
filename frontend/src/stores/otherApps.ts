import { defineStore } from 'pinia'
import { api } from '../api'
import { siteLocale } from '../share'
import type { OtherApp, PageLanguage } from '../types'

/** The other apps of the SOS series, described in the reader's language. */
export const useOtherAppsStore = defineStore('otherApps', {
  state: () => ({
    apps: [] as OtherApp[],
    // The language they are wanted in; a reply that comes after it was changed is dropped.
    language: null as PageLanguage | null,
  }),
  actions: {
    /** Without the list (offline, for one) there is nothing to show, and nothing the reader has to do. */
    async load(language: PageLanguage) {
      this.language = language
      let apps: OtherApp[] = []
      try {
        apps = await api<OtherApp[]>(`/other-apps?locale=${siteLocale(language)}`)
      } catch {
        // Left empty.
      }
      if (this.language === language) this.apps = apps
    },
  },
})

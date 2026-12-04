<script setup lang="ts">
// A link to an article's page on its site: in the browser inside the app where there is one and
// the reader has not chosen otherwise in Settings, in a new tab or the system's browser elsewhere.
import { computed } from 'vue'
import { inAppBrowser } from '../browser'
import { useSettingsStore } from '../stores/settings'

defineProps<{ href: string }>()
const settings = useSettingsStore()
const browser = inAppBrowser()
const inside = computed(() => !!browser && settings.linksInside)
</script>

<template>
  <RouterLink v-if="inside" :to="{ path: '/browse', query: { url: href } }"><slot /></RouterLink>
  <a v-else :href="href" target="_blank" rel="noreferrer"><slot /></a>
</template>

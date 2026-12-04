<script setup lang="ts">
import { onMounted, onUnmounted, watch, watchEffect } from 'vue'
import { useRouter } from 'vue-router'
import { refreshEvery } from './autoRefresh'
import BrandMark from './components/BrandMark.vue'
import NavMenu from './components/NavMenu.vue'
import UpdateDialog from './components/UpdateDialog.vue'
import { droppedAddress } from './shared'
import { useFeedsStore } from './stores/feeds'
import { useSettingsStore } from './stores/settings'
import { useUpdateStore } from './stores/update'

const settings = useSettingsStore()
const feeds = useFeedsStore()

watchEffect(() => {
  document.documentElement.lang = settings.language
  if (settings.theme) document.documentElement.dataset.theme = settings.theme
  else delete document.documentElement.dataset.theme
})

const router = useRouter()

// A link dropped on the app is kept in the library and opened, rather than followed away from
// the app (which a browser, and the desktop app, would do). Dropped in a field, it is typed there.
const typedIn = (event: DragEvent) => event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement
function dragover(event: DragEvent) {
  if (typedIn(event) || !event.dataTransfer?.types.some((type) => type === 'text/uri-list' || type === 'text/plain')) return
  event.preventDefault()
  event.dataTransfer.dropEffect = 'copy'
}
function drop(event: DragEvent) {
  if (typedIn(event) || !event.dataTransfer) return
  event.preventDefault()
  const address = droppedAddress(event.dataTransfer)
  if (address) void router.push({ path: '/library', query: { save: address } })
}

// Stops refreshing the feeds on a schedule.
let stopRefreshing = () => {}
const refreshQuietly = () => void feeds.refresh({ quiet: true })

onMounted(async () => {
  window.addEventListener('dragover', dragover)
  window.addEventListener('drop', drop)
  void useUpdateStore().check()
  await Promise.all([settings.load(), feeds.load()])
  // The feeds are read again once the app opens, then every interval chosen.
  stopRefreshing = refreshEvery(settings.refreshMinutes, refreshQuietly)
  watch(
    () => settings.refreshMinutes,
    (minutes) => {
      stopRefreshing()
      stopRefreshing = refreshEvery(minutes, refreshQuietly, { now: false })
    },
  )
})
onUnmounted(() => {
  stopRefreshing()
  window.removeEventListener('dragover', dragover)
  window.removeEventListener('drop', drop)
})
</script>

<template>
  <!-- The browser fills the window below the bar, and no more. -->
  <div class="min-h-screen bg-base-200 text-base-content has-[.browser]:flex has-[.browser]:h-dvh has-[.browser]:flex-col">
    <nav class="navbar bg-neutral text-neutral-content">
      <div class="mx-auto flex w-full max-w-5xl items-center gap-2 px-2">
        <RouterLink class="flex shrink-0 items-center gap-2 px-2 font-display text-xl whitespace-nowrap" to="/">
          <BrandMark class="size-7" />
          <span><span class="font-extrabold text-primary">SOS</span> <span class="font-medium">My Feed</span></span>
        </RouterLink>
        <NavMenu />
      </div>
    </nav>
    <div v-if="settings.error || feeds.error" role="alert" class="alert alert-error alert-soft mx-auto mt-4 max-w-3xl">
      {{ settings.error || feeds.error }}
    </div>
    <RouterView />
    <UpdateDialog />
  </div>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { t } from '../i18n'
import { onBack } from '../native'

// The links to the pages: in a row, or behind a button where there is no room for a row.
const LINKS = [
  { to: '/', text: 'nav.feed' },
  { to: '/library', text: 'nav.library' },
  { to: '/words', text: 'nav.words' },
  { to: '/settings', text: 'nav.settings' },
] as const
const ACTIVE = 'bg-primary text-primary-content hover:bg-primary'
const route = useRoute()
const box = ref<HTMLElement | null>(null)
const button = ref<HTMLElement | null>(null)
const open = ref(false)

function close(): boolean {
  const was = open.value
  open.value = false
  return was
}

// Closed by choosing a page, by tapping anywhere else, by Escape, and by the phone's back button.
function away(event: Event) {
  if (!box.value?.contains(event.target as Node)) close()
}
function key(event: KeyboardEvent) {
  if (event.key === 'Escape' && close()) button.value?.focus()
}
let removeBack = () => {}
onMounted(() => {
  removeBack = onBack(close)
  document.addEventListener('pointerdown', away)
  document.addEventListener('focusin', away)
  document.addEventListener('keydown', key)
})
onBeforeUnmount(() => {
  removeBack()
  document.removeEventListener('pointerdown', away)
  document.removeEventListener('focusin', away)
  document.removeEventListener('keydown', key)
})
watch(() => route.fullPath, close)
</script>

<template>
  <div ref="box" class="relative ml-auto shrink-0">
    <button
      ref="button"
      type="button"
      class="btn btn-ghost btn-square text-neutral-content hover:bg-neutral-content/10 md:hidden"
      :aria-label="t('nav.menu')"
      :aria-expanded="open"
      aria-controls="nav-links"
      @click="open = !open"
    >
      <svg class="size-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
        <path :d="open ? 'M6 6l12 12M18 6L6 18' : 'M4 6h16M4 12h16M4 18h16'" />
      </svg>
    </button>
    <ul
      id="nav-links"
      class="menu gap-1 max-md:absolute max-md:top-full max-md:right-0 max-md:z-40 max-md:mt-2 max-md:max-h-[calc(100dvh-5rem)] max-md:w-56 max-md:flex-nowrap max-md:overflow-y-auto max-md:rounded-box max-md:border max-md:border-neutral-content/30 max-md:bg-neutral max-md:text-base max-md:shadow-lg md:menu-horizontal md:px-0"
      :class="open ? '' : 'max-md:hidden'"
    >
      <li v-for="link in LINKS" :key="link.to">
        <RouterLink
          class="hover:bg-neutral-content/10 max-md:py-2.5"
          :to="link.to"
          :active-class="link.to === '/' ? '' : ACTIVE"
          :exact-active-class="ACTIVE"
          @click="close"
          >{{ t(link.text) }}</RouterLink
        >
      </li>
    </ul>
  </div>
</template>

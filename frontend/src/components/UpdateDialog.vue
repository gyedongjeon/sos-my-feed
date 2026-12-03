<script setup lang="ts">
// Offers a newer version of the Android app, when no article is open.
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { t } from '../i18n'
import { useUpdateStore } from '../stores/update'

const update = useUpdateStore()
const dialog = ref<HTMLDialogElement>()

function show() {
  if (update.shown && !document.querySelector('dialog[open]')) dialog.value?.showModal()
}
watch(() => update.shown, (shown) => (shown ? show() : dialog.value?.close()))

// An offer found while an article is read waits until it is closed.
onMounted(() => {
  document.addEventListener('close', show, true)
  show()
})
onUnmounted(() => document.removeEventListener('close', show, true))

function closed() {
  if (update.shown) update.later()
}
</script>

<template>
  <dialog ref="dialog" class="modal" aria-labelledby="update-title" @close="closed">
    <div v-if="update.offer" class="modal-box">
      <h2 id="update-title" class="text-lg font-semibold">{{ t('update.title', { version: update.offer.version }) }}</h2>
      <p class="mt-2 text-sm text-base-content/70">{{ t('update.body') }}</p>
      <a class="link mt-2 inline-block text-sm" :href="update.offer.notes" target="_blank" rel="noreferrer">{{ t('update.notes') }}</a>
      <div v-if="update.status === 'downloading'" class="mt-4">
        <p class="text-sm">{{ t('update.downloading') }} {{ update.progress }}%</p>
        <progress class="progress progress-primary w-full" :value="update.progress" max="100" :aria-label="t('update.downloading')"></progress>
      </div>
      <div v-if="update.status === 'installing'" role="status" class="alert alert-info alert-soft mt-4">{{ t('update.installing') }}</div>
      <div v-if="update.status === 'failed'" role="alert" class="alert alert-error alert-soft mt-4">{{ t('update.failed') }}</div>
      <div class="modal-action">
        <button class="btn" @click="update.later()">{{ update.status === 'downloading' ? t('settings.cancel') : t('update.later') }}</button>
        <button class="btn btn-primary" :disabled="update.status === 'downloading'" @click="update.install()">{{ t('update.install') }}</button>
      </div>
    </div>
  </dialog>
</template>

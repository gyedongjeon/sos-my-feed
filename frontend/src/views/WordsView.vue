<script setup lang="ts">
// The list of words: each word saved in the reader, in its sentence, with the article it came from.
import { onMounted } from 'vue'
import { t } from '../i18n'
import { useSettingsStore } from '../stores/settings'
import { useWordsStore } from '../stores/words'
import { markWord } from '../words'

const words = useWordsStore()
const settings = useSettingsStore()

const savedOn = (at: string) => new Intl.DateTimeFormat(settings.language, { dateStyle: 'medium' }).format(new Date(at))

onMounted(() => words.load())
</script>

<template>
  <main class="mx-auto max-w-3xl p-4 sm:p-8">
    <h1 class="mt-6 text-2xl font-semibold">{{ t('nav.words') }}</h1>
    <p class="mb-6 text-sm text-base-content/70">{{ t('words.intro') }}</p>
    <div v-if="words.error" role="alert" class="alert alert-error alert-soft mb-4">{{ words.error }}</div>
    <p v-if="!words.words.length" class="card card-border bg-base-100 p-8 text-center text-base-content/70">{{ t('words.empty') }}</p>
    <template v-else>
      <p class="mb-2 text-sm text-base-content/60">{{ t('words.count', { count: words.words.length }) }}</p>
      <ul class="grid gap-3">
        <li v-for="word in words.words" :key="word.id" class="card card-border bg-base-100">
          <div class="card-body gap-2 p-5">
            <div class="flex items-start justify-between gap-2">
              <h2 class="text-lg font-semibold">{{ word.word }}</h2>
              <button
                class="btn btn-ghost btn-circle btn-xs hover:text-error"
                :aria-label="t('words.remove', { word: word.word })"
                :title="t('words.remove', { word: word.word })"
                @click="words.remove(word.id)"
              >
                ✕
              </button>
            </div>
            <p class="font-serif">
              <template v-for="(piece, index) in markWord(word.sentence, word.word)" :key="index">
                <mark v-if="piece.marked" class="rounded bg-primary/15 px-0.5 text-inherit">{{ piece.text }}</mark>
                <template v-else>{{ piece.text }}</template>
              </template>
            </p>
            <p class="text-xs text-base-content/60">
              <a class="link link-hover" :href="word.article_url" target="_blank" rel="noreferrer">{{ word.article_title || word.article_url }}</a>
              <template v-if="word.source"> · {{ word.source }}</template>
              · {{ savedOn(word.saved_at) }}
            </p>
          </div>
        </li>
      </ul>
    </template>
  </main>
</template>

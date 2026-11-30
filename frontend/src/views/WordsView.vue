<script setup lang="ts">
// The list of words: each word saved in the reader, in its sentence, with the article it came from.
import { onMounted, reactive } from 'vue'
import MorseSignal from '../components/MorseSignal.vue'
import { t } from '../i18n'
import { useLLMStore } from '../stores/llm'
import { useSettingsStore } from '../stores/settings'
import { useWordsStore } from '../stores/words'
import { markWord } from '../words'

const words = useWordsStore()
const settings = useSettingsStore()
const llm = useLLMStore()
// The words being explained, and why one could not be, by their id.
const explaining = reactive(new Set<number>())
const failed = reactive(new Map<number, string>())

async function explain(id: number, word: string, sentence: string) {
  explaining.add(id)
  failed.delete(id)
  try {
    await words.explain(word, sentence)
  } catch (e) {
    failed.set(id, (e as Error).message)
  } finally {
    explaining.delete(id)
  }
}

const savedOn = (at: string) => new Intl.DateTimeFormat(settings.language, { dateStyle: 'medium' }).format(new Date(at))

onMounted(() => Promise.all([words.load(), llm.load()]))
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
            <div v-if="word.explanation" class="grid gap-0.5 text-sm">
              <p v-if="word.explanation.headword !== word.word || word.explanation.pronunciation || word.explanation.part_of_speech" class="text-base-content/60">
                <span v-if="word.explanation.headword !== word.word">{{ word.explanation.headword }} </span>
                <span v-if="word.explanation.pronunciation">/{{ word.explanation.pronunciation }}/ </span>
                <span v-if="word.explanation.part_of_speech">· {{ word.explanation.part_of_speech }}</span>
              </p>
              <p class="font-medium">{{ word.explanation.meaning }}</p>
              <p v-if="word.explanation.translation" class="text-base-content/70">{{ word.explanation.translation }}</p>
            </div>
            <div v-else-if="llm.ready">
              <p v-if="explaining.has(word.id)" class="flex items-center gap-2 text-sm text-base-content/60">
                <MorseSignal animated /> {{ t('word.explaining') }}
              </p>
              <button v-else class="btn btn-xs btn-soft btn-primary" @click="explain(word.id, word.word, word.sentence)">{{ t('words.explain') }}</button>
              <p v-if="failed.has(word.id)" role="alert" class="mt-1 text-sm text-error">{{ failed.get(word.id) }}</p>
            </div>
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

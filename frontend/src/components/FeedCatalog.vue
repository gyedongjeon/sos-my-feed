<script setup lang="ts">
// Feeds to subscribe to without copying addresses: the popular ones to start from, every feed of
// the directory (news sites, magazines, newsletters, and blogs) by topic or a search, and those
// the AI model recommends for what the reader says they like, when a model is set up.
import { computed, onMounted, ref, watch } from 'vue'
import {
  type CatalogFeed,
  DIRECTORY_TOPICS,
  directoryFeeds,
  matching,
  popularFeeds,
  recommend,
  type RecommendedFeed,
  recommendFeeds,
  type Topic,
  TOPICS,
} from '../catalog'
import { t } from '../i18n'
import { LANGUAGES, type PageLanguage } from '../languages'
import { useFeedsStore } from '../stores/feeds'
import { useLLMStore } from '../stores/llm'
import { useSettingsStore } from '../stores/settings'

const feeds = useFeedsStore()
const settings = useSettingsStore()
const llm = useLLMStore()
// The language chosen here; until one is, that of the pages.
const chosenLanguage = ref<PageLanguage | null>(null)
const language = computed(() => chosenLanguage.value ?? settings.language)
// Whether every feed of the directory is listed, rather than the popular ones.
const all = ref(false)
// The interests chosen; none lists every feed in the language.
const interests = ref<Topic[]>([])
const sought = ref('')
// The addresses ticked to subscribe to.
const ticked = ref<string[]>([])

// The feeds of the language chosen, once they are loaded: the popular ones, and all of them.
const popular = ref<CatalogFeed[]>([])
const everything = ref<CatalogFeed[]>([])
const failed = ref(false)

async function load(asked: PageLanguage) {
  failed.value = false
  try {
    const [found, every] = await Promise.all([popularFeeds(asked), directoryFeeds(asked)])
    // Another language may have been chosen meanwhile.
    if (asked !== language.value) return
    popular.value = found
    everything.value = every
  } catch {
    if (asked !== language.value) return
    popular.value = []
    everything.value = []
    failed.value = true
  }
}
watch(language, load, { immediate: true })

const listed = computed(() => (all.value ? matching(everything.value, sought.value) : popular.value))
// Only the topics the list has feeds on are offered, and only those of the chosen interests
// count, so changing the language or the list never leaves it empty.
const topics = computed(() => (all.value ? DIRECTORY_TOPICS : TOPICS).filter((topic) => recommend(listed.value, [topic]).length))
const shown = computed(() => recommend(listed.value, interests.value.filter((topic) => topics.value.includes(topic))))

// What the reader likes to read, and the feeds the model recommended for it.
const wish = ref('')
const asking = ref(false)
const askError = ref('')
const recommended = ref<RecommendedFeed[] | null>(null)

async function ask() {
  const asked = language.value
  if (!wish.value.trim() || asking.value) return
  asking.value = true
  askError.value = ''
  try {
    const found = await recommendFeeds(asked, wish.value.trim())
    if (asked === language.value) recommended.value = found
  } catch (e) {
    askError.value = t('catalog.askFailed', { error: (e as Error).message })
  } finally {
    asking.value = false
  }
}
// What was recommended in another language is not offered in this one.
watch(language, () => {
  recommended.value = null
  askError.value = ''
})

const isSubscribed = (feed: CatalogFeed) => feeds.feeds.some((f) => f.url === feed.url)
const open = computed(() => shown.value.filter((feed) => !isSubscribed(feed)))
// The feeds ticked, from the recommendations and the list alike, once each.
const chosen = computed(() => {
  const offered = [...(recommended.value ?? []), ...shown.value].filter((feed) => !isSubscribed(feed) && ticked.value.includes(feed.url))
  return offered.filter((feed, i) => offered.findIndex((f) => f.url === feed.url) === i)
})

const host = (url: string) => new URL(url).hostname.replace(/^(www|feeds|rss)\d*\./, '')

function toggle<T>(list: T[], item: T): T[] {
  return list.includes(item) ? list.filter((x) => x !== item) : [...list, item]
}

function selectAll() {
  ticked.value = [...new Set([...ticked.value, ...open.value.map((feed) => feed.url)])]
}

async function subscribe() {
  await feeds.subscribeAll(chosen.value)
  ticked.value = []
}

onMounted(() => void llm.load())
</script>

<template>
  <section class="card card-border bg-base-100">
    <div class="card-body gap-4">
      <div>
        <h2 class="card-title">{{ t('catalog.title') }}</h2>
        <p class="text-sm text-base-content/70">{{ t('catalog.intro') }}</p>
      </div>

      <label class="grid gap-2 font-semibold sm:max-w-xs">
        {{ t('catalog.language') }}
        <select class="select" :value="language" @change="chosenLanguage = ($event.target as HTMLSelectElement).value as PageLanguage">
          <option v-for="l in LANGUAGES" :key="l.code" :value="l.code">{{ l.label }}</option>
        </select>
      </label>

      <!-- Recommended by the AI model, for what the reader says they like. -->
      <form class="grid gap-2 rounded-box bg-base-200 p-3" aria-labelledby="ask-title" @submit.prevent="ask">
        <h3 id="ask-title" class="font-semibold">{{ t('catalog.ask') }}</h3>
        <template v-if="llm.ready">
          <div class="flex flex-wrap gap-2">
            <input
              v-model="wish"
              type="text"
              maxlength="500"
              class="input grow basis-56"
              :aria-label="t('catalog.askLabel')"
              :placeholder="t('catalog.askPlaceholder')"
            />
            <button class="btn btn-primary" :disabled="!wish.trim() || asking">{{ t('catalog.askButton') }}</button>
          </div>
          <p v-if="asking" role="status" class="text-sm text-base-content/70">
            <span class="loading loading-dots loading-xs align-middle" aria-hidden="true"></span> {{ t('catalog.asking') }}
          </p>
          <p v-else-if="askError" role="alert" class="text-sm text-error">{{ askError }}</p>
          <p v-else-if="recommended && !recommended.length" role="status" class="text-sm text-base-content/70">{{ t('catalog.askNone') }}</p>
          <ul v-if="recommended?.length" class="grid gap-1" :aria-label="t('catalog.recommended')">
            <li v-for="feed in recommended" :key="feed.url">
              <label class="flex cursor-pointer items-start gap-3 rounded-box p-2 hover:bg-base-100" :class="{ 'cursor-default opacity-60': isSubscribed(feed) }">
                <input
                  type="checkbox"
                  class="checkbox checkbox-primary checkbox-sm mt-0.5"
                  :checked="isSubscribed(feed) || ticked.includes(feed.url)"
                  :disabled="isSubscribed(feed) || feeds.busy"
                  @change="ticked = toggle(ticked, feed.url)"
                />
                <span class="min-w-0">
                  <span class="block break-words font-medium">{{ feed.title }}</span>
                  <span class="block text-sm">{{ feed.reason }}</span>
                  <span class="text-xs text-base-content/60">
                    {{ isSubscribed(feed) ? t('catalog.subscribed') : host(feed.url) }} · {{ t(`catalog.kind.${feed.kind}`) }}
                  </span>
                </span>
              </label>
            </li>
          </ul>
        </template>
        <p v-else class="text-sm text-base-content/70">
          {{ t('catalog.askSetUp') }} <RouterLink class="link link-primary" to="/settings">{{ t('nav.settings') }}</RouterLink>
        </p>
      </form>

      <div class="join" role="group" :aria-label="t('catalog.list')">
        <button type="button" class="btn join-item btn-sm" :class="{ 'btn-primary': !all }" :aria-pressed="!all" @click="all = false">
          {{ t('catalog.popular') }}
        </button>
        <button type="button" class="btn join-item btn-sm" :class="{ 'btn-primary': all }" :aria-pressed="all" @click="all = true">
          {{ t('catalog.all', { count: everything.length }) }}
        </button>
      </div>
      <input v-if="all" v-model="sought" type="search" class="input input-sm sm:max-w-xs" :aria-label="t('catalog.search')" :placeholder="t('catalog.search')" />

      <fieldset>
        <legend class="mb-2 font-semibold">{{ t('catalog.interests') }}</legend>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="topic in topics"
            :key="topic"
            type="button"
            class="btn btn-sm rounded-full"
            :aria-pressed="interests.includes(topic)"
            :class="interests.includes(topic) ? 'btn-primary' : 'bg-base-100'"
            @click="interests = toggle(interests, topic)"
          >
            {{ t(`catalog.topic.${topic}`) }}
          </button>
        </div>
      </fieldset>

      <p v-if="failed" role="alert" class="text-sm text-error">{{ t('catalog.loadFailed') }}</p>
      <ul class="grid gap-1 sm:grid-cols-2">
        <li v-for="feed in shown" :key="feed.url">
          <label class="flex cursor-pointer items-start gap-3 rounded-box p-2 hover:bg-base-200" :class="{ 'cursor-default opacity-60': isSubscribed(feed) }">
            <input
              type="checkbox"
              class="checkbox checkbox-primary checkbox-sm mt-0.5"
              :checked="isSubscribed(feed) || ticked.includes(feed.url)"
              :disabled="isSubscribed(feed) || feeds.busy"
              @change="ticked = toggle(ticked, feed.url)"
            />
            <span class="min-w-0">
              <span class="block break-words font-medium">{{ feed.title }}</span>
              <span v-if="all && feed.about" class="block text-sm text-base-content/80">{{ feed.about }}</span>
              <span class="text-xs text-base-content/60">
                {{ isSubscribed(feed) ? t('catalog.subscribed') : host(feed.url) }} ·
                <template v-if="all">{{ t(`catalog.kind.${feed.kind}`) }} · </template>
                {{ feed.topics.map((topic) => t(`catalog.topic.${topic}`)).join(', ') }}
              </span>
            </span>
          </label>
        </li>
      </ul>

      <div class="card-actions items-center justify-end">
        <button type="button" class="btn btn-ghost btn-sm" :disabled="!open.length || feeds.busy" @click="selectAll">
          {{ t('catalog.selectAll') }}
        </button>
        <button type="button" class="btn btn-primary" :disabled="!chosen.length || feeds.busy" @click="subscribe">
          {{ t('catalog.subscribe', { count: chosen.length }) }}
        </button>
      </div>
    </div>
  </section>
</template>

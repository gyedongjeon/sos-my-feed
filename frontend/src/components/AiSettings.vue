<script setup lang="ts">
// The AI model that explains words, and its API key, as sos-my-language sets them up.
import { computed, onMounted, ref } from 'vue'
import { t } from '../i18n'
import { isNative } from '../native'
import { useLLMStore } from '../stores/llm'
import type { LLMSettings } from '../types'

// `prefix` is the provider name LiteLLM expects in front of the model.
const PROVIDERS = [
  { id: 'gemini', label: 'Google Gemini', prefix: 'gemini/', model: 'gemini-3.1-flash-lite', example: 'gemini-3.1-flash-lite', keyUrl: 'https://aistudio.google.com/apikey' },
  { id: 'anthropic', label: 'Anthropic Claude', prefix: 'anthropic/', model: 'claude-haiku-5-5', example: 'claude-haiku-5-5', keyUrl: 'https://console.anthropic.com/settings/keys' },
  { id: 'openai', label: 'OpenAI', prefix: 'openai/', model: '', example: 'gpt-4o-mini', keyUrl: 'https://platform.openai.com/api-keys' },
  { id: 'openrouter', label: 'OpenRouter', prefix: 'openrouter/', model: '', example: 'google/gemini-2.5-flash-lite', keyUrl: 'https://openrouter.ai/keys' },
  // Anything else LiteLLM supports, written out in full as "<provider>/<model>".
  { id: 'other', label: '', prefix: '', model: '', example: 'mistral/mistral-small-latest', keyUrl: '' },
] as const

// LiteLLM does not run in the Android app, which asks the named providers itself.
const offered = PROVIDERS.filter((p) => p.id !== 'other' || !isNative())

const llm = useLLMStore()
const providerId = ref<(typeof PROVIDERS)[number]['id']>('gemini')
const model = ref<string>(PROVIDERS[0].model)
const apiKey = ref('')

const provider = computed(() => PROVIDERS.find((p) => p.id === providerId.value)!)
const label = (p: (typeof PROVIDERS)[number]) => p.label || t('ai.other')
const saved = computed(() => llm.settings)
// The saved key can be kept only while the provider stays the one it was saved for.
const canKeepKey = computed(
  () => !!saved.value?.key_hint && (saved.value.model ?? '').split('/')[0] === (provider.value.prefix + model.value).split('/')[0],
)

function show(settings: LLMSettings | null) {
  if (!settings?.model) return
  const match = PROVIDERS.find((p) => p.prefix && settings.model!.startsWith(p.prefix))
  providerId.value = match?.id ?? 'other'
  model.value = match ? settings.model.slice(match.prefix.length) : settings.model
}

function onProviderChange() {
  model.value = provider.value.model
  apiKey.value = ''
}

async function save() {
  await llm.save(provider.value.prefix + model.value.trim(), apiKey.value)
  if (llm.settings?.source === 'app') apiKey.value = ''
}

onMounted(async () => {
  await llm.load()
  show(llm.settings)
})
</script>

<template>
  <section class="card card-border mb-4 bg-base-100" aria-labelledby="ai-title">
    <form class="card-body gap-4" @submit.prevent="save">
      <div>
        <h2 id="ai-title" class="card-title">{{ t('ai.title') }}</h2>
        <p class="text-sm text-base-content/70">{{ t('ai.body') }}</p>
      </div>

      <p v-if="saved?.source === 'app'" class="text-sm">
        {{ t('ai.current') }} <span class="font-mono">{{ saved.model }}</span>
        <span v-if="saved.key_hint" class="text-base-content/60">{{ t('ai.keyEnding', { hint: saved.key_hint }) }}</span>
      </p>
      <p v-else-if="saved?.source === 'env'" class="text-sm">
        {{ t('ai.current') }} <span class="font-mono">{{ saved.model }}</span>
        <span class="text-base-content/60">{{ t('ai.fromEnv') }}</span>
      </p>
      <p v-else class="text-sm text-base-content/60">{{ t('ai.noModel') }}</p>

      <label class="flex flex-col gap-1">
        <span class="text-sm font-medium">{{ t('ai.provider') }}</span>
        <select v-model="providerId" class="select w-full" :disabled="llm.busy" @change="onProviderChange">
          <option v-for="p in offered" :key="p.id" :value="p.id">{{ label(p) }}</option>
        </select>
      </label>

      <label class="flex flex-col gap-1">
        <span class="text-sm font-medium">{{ t('ai.model') }}</span>
        <input
          v-model="model"
          class="input w-full font-mono"
          :placeholder="t('ai.example', { example: provider.example })"
          :disabled="llm.busy"
          required
          spellcheck="false"
        />
        <span class="text-xs text-base-content/60">{{ providerId === 'other' ? t('ai.otherHelp') : t('ai.modelHelp') }}</span>
      </label>

      <label class="flex flex-col gap-1">
        <span class="text-sm font-medium">{{ t('ai.apiKey') }}</span>
        <input
          v-model="apiKey"
          type="password"
          class="input w-full font-mono"
          :placeholder="canKeepKey ? t('ai.keepKey') : t('ai.pasteKey')"
          :required="!canKeepKey"
          :disabled="llm.busy"
          autocomplete="off"
          spellcheck="false"
        />
        <a v-if="provider.keyUrl" class="link text-xs" :href="provider.keyUrl" target="_blank" rel="noreferrer">
          {{ t('ai.getKey', { provider: provider.label }) }}
        </a>
      </label>

      <div v-if="llm.message" :role="llm.message.ok ? 'status' : 'alert'" class="alert alert-soft" :class="llm.message.ok ? 'alert-success' : 'alert-error'">
        {{ llm.message.text }}
      </div>

      <div class="card-actions items-center">
        <button class="btn btn-primary" :disabled="llm.busy">
          <span v-if="llm.busy" class="loading loading-spinner loading-sm"></span>
          {{ t('ai.saveTest') }}
        </button>
        <button v-if="saved?.source === 'app'" type="button" class="btn btn-ghost" :disabled="llm.busy" @click="llm.remove()">
          {{ t('ai.remove') }}
        </button>
      </div>
    </form>
  </section>
</template>

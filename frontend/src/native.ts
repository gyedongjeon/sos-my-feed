// The Android app that shows the pages. There is no server there: the pages hand their requests
// to the app over a port it gives only to them (`SosNative` in android/), and the app answers.

import type { Browsed, InAppBrowser } from './browser'

interface Port {
  postMessage(message: string): void
  onmessage: ((event: { data: string }) => void) | null
}

interface Answer {
  status: number
  body: string
}

declare global {
  interface Window {
    sosNative?: Port
    sosBack?: () => boolean
    sosProgress?: (percent: number) => void
    sosTurn?: (forward: boolean) => void
    sosBrowsed?: (state: Browsed) => void
  }
}

/** Whether the pages are shown by the Android app. */
export const isNative = (): boolean => typeof window !== 'undefined' && !!window.sosNative

const waiting = new Map<number, (answer: Answer) => void>()
let lastId = 0

function send(message: object): Promise<Answer> {
  const port = window.sosNative!
  port.onmessage = ({ data }) => {
    const { id, ...answer } = JSON.parse(data) as Answer & { id: number }
    waiting.get(id)?.(answer)
    waiting.delete(id)
  }
  const id = ++lastId
  return new Promise((resolve) => {
    waiting.set(id, resolve)
    port.postMessage(JSON.stringify({ id, ...message }))
  })
}

/** Makes a request of the pages to the app, as `fetch` makes one to the server. */
export async function nativeFetch(path: string, init: RequestInit): Promise<Response> {
  const { status, body } = await send({ method: init.method ?? 'GET', path, body: init.body ?? null })
  return new Response(status === 204 ? null : body, { status })
}

/** Saves a text as a file: where the reader says in the Android app, as a download elsewhere. */
export function saveFile(name: string, text: string, type: string): void {
  if (isNative()) return void send({ save: { name, text, type } })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([text], { type }))
  link.download = name
  link.click()
  URL.revokeObjectURL(link.href)
}

// What closes something other than a dialog, such as the menu; each returns whether it was open.
const closers = new Set<() => boolean>()

/** Has the phone's back button close something; returns what takes that back. */
export function onBack(close: () => boolean): () => void {
  closers.add(close)
  return () => void closers.delete(close)
}

/** Does what the phone's back button does in an open article: as Escape does, it closes what is
 * open over the article, or else the article; where there is none, it closes the menu. Returns
 * whether something was open. */
export function goBack(): boolean {
  const dialog = document.querySelector<HTMLDialogElement>('dialog[open]')
  if (!dialog) return [...closers].some((close) => close())
  if (dialog.dispatchEvent(new Event('cancel', { cancelable: true }))) dialog.close()
  return true
}

/** Tells the Android app whether the volume keys turn pages, or change the volume as elsewhere. */
export function takeVolumeKeys(taken: boolean): void {
  if (isNative()) void send({ volumeKeys: taken })
}

/** Does what a volume key does in an open article: turns its page, as Page Down and Page Up do. */
export function turnPage(forward: boolean): void {
  const key = forward ? 'PageDown' : 'PageUp'
  document.querySelector('dialog[open]')?.dispatchEvent(new KeyboardEvent('keydown', { key, cancelable: true }))
}

/** Has the Android app do a step of an update of itself: look for one, install it, or stop doing so. */
export async function updateStep(step: 'check' | 'install' | 'cancel'): Promise<Response> {
  const { status, body } = await send({ update: step })
  return new Response(status === 204 ? null : body, { status })
}

// Those listening to what the browser of the Android app shows, which it says through `sosBrowsed`.
const browsing = new Set<(state: Browsed) => void>()
let androidBrowser: InAppBrowser | undefined

/** The browser the Android app shows over its pages, steered through the app's port. */
export function nativeBrowser(): InAppBrowser {
  if (androidBrowser) return androidBrowser
  window.sosBrowsed = (state) => browsing.forEach((hear) => hear(state))
  const browse = (message: object) => void send({ browse: message })
  androidBrowser = {
    open: (url) => browse({ open: url }),
    place: (box) => browse({ place: box }),
    go: (step) => browse({ go: step }),
    listen(hear) {
      browsing.add(hear)
      browse({ tell: true })
      return () => void browsing.delete(hear)
    },
  }
  return androidBrowser
}

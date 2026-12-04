// What the browser inside the app may do, apart from Electron so that it can be tested.

/** Whether the browser inside the app opens an address: web pages only. */
export function opensInside(url: unknown): boolean {
  if (typeof url !== 'string') return false
  try {
    const { protocol } = new URL(url)
    return protocol === 'https:' || protocol === 'http:'
  } catch {
    return false
  }
}

export interface Bounds {
  x: number
  y: number
  width: number
  height: number
}

const length = (value: unknown, least: number): value is number => typeof value === 'number' && Number.isFinite(value) && value >= least

/** Where in the window the browser is shown, from the place the pages give in CSS pixels at a
 * zoom; null hides it, as for a place that is none or not one. */
export function boundsOf(box: unknown, zoom: number): Bounds | null {
  if (!box || typeof box !== 'object') return null
  const { x, y, width, height } = box as Record<string, unknown>
  if (!length(x, 0) || !length(y, 0) || !length(width, 1) || !length(height, 1)) return null
  const scaled = (value: number) => Math.round(value * zoom)
  return { x: scaled(x), y: scaled(y), width: scaled(width), height: scaled(height) }
}

/** Whether a message comes from the app's own pages, rather than the waiting screen shown before
 * them or a page from elsewhere. */
export function fromApp(frameUrl: string | undefined, appUrl: string | null): boolean {
  if (!frameUrl || !appUrl) return false
  try {
    return new URL(frameUrl).origin === new URL(appUrl).origin
  } catch {
    return false
  }
}

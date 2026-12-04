// Addresses handed to the app from elsewhere: shared from another app, or a link dropped on it.

/** The first web address in a text, such as "A title https://…" that apps share, without the
 * punctuation that ends the sentence or bracket around it; null when there is none. */
export function firstAddress(text: string): string | null {
  const found = text.match(/\bhttps?:\/\/[^\s<>"]+/i)
  return found ? found[0].replace(/[.,;:!?)\]}'"]+$/, '') : null
}

/** The address of a link dropped on the app: the first of its list of addresses, or the first
 * in its text; null for anything else. */
export function droppedAddress(data: Pick<DataTransfer, 'getData'>): string | null {
  const listed = data
    .getData('text/uri-list')
    .split(/\r?\n/)
    .find((line) => line.trim() && !line.startsWith('#'))
  return firstAddress(listed ?? '') ?? firstAddress(data.getData('text/plain'))
}

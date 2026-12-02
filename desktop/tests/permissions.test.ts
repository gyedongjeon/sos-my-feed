import { expect, test } from 'vitest'
import { isAllowed } from '../src/permissions'

test('the app may copy a link', () => {
  expect(isAllowed('clipboard-sanitized-write', true)).toBe(true)
})

test('a video embedded in an article may not write to the clipboard', () => {
  expect(isAllowed('clipboard-sanitized-write', false)).toBe(false)
})

test('the app may not read the clipboard or ask for anything else', () => {
  expect(isAllowed('clipboard-read', true)).toBe(false)
  expect(isAllowed('geolocation', true)).toBe(false)
  expect(isAllowed('media', true)).toBe(false)
})

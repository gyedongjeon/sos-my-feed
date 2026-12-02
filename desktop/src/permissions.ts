// Copying the link to share the app; reading feeds needs nothing else a page can ask for.
const ALLOWED = ['clipboard-sanitized-write']

/** Whether a page may have a permission: only the app itself, never a video embedded in an article. */
export function isAllowed(permission: string, isMainFrame: boolean): boolean {
  return isMainFrame && ALLOWED.includes(permission)
}

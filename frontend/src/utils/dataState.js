export function keepList(next, current, forceReplace = false) {
  if (forceReplace) return Array.isArray(next) ? next : current
  return Array.isArray(next) && next.length > 0 ? next : current
}

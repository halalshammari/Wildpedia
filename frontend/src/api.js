// Keep bearer credentials in memory: no localStorage, URLs or logs.
let accessToken = null
export function setAccessToken(token) { accessToken = token }
export async function api(path, options = {}) {
  const headers = { ...options.headers }
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`
  if (options.body && !(options.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  const response = await fetch(path, { ...options, headers })
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    if (response.status === 401 && accessToken && path !== '/api/auth/login') {
      accessToken = null
      window.dispatchEvent(new Event('wildpedia-session-expired'))
    }
    const detail = data.detail
    const message = Array.isArray(detail) ? detail.map(e => `${e.field}: ${e.message}`).join(' ') : detail
    throw new Error(typeof message === 'string' ? message : 'Unable to complete the request. Please try again.')
  }
  if (options.blob) return response.blob()
  return response.status === 204 ? null : response.json()
}

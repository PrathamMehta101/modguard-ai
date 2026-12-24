const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `Request failed with HTTP ${res.status}`)
  }
  return res.json()
}

export function fetchStats() {
  return request('/api/stats')
}

export function fetchComments({ status, source, limit = 100 } = {}) {
  const params = new URLSearchParams()
  if (status) params.set('status', status)
  if (source) params.set('source', source)
  if (limit) params.set('limit', String(limit))
  const qs = params.toString()
  return request(`/api/comments${qs ? `?${qs}` : ''}`)
}

export function fetchSyncHistory(limit = 20) {
  return request(`/api/sync/history?limit=${limit}`)
}

export function triggerSync() {
  return request('/api/sync', { method: 'POST' })
}

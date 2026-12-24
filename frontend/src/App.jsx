import { useEffect, useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

function App() {
  const [health, setHealth] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch(`${API_BASE_URL}/health`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => {
        setHealth(data)
        setLoading(false)
      })
      .catch((err) => {
        setError(err.message)
        setLoading(false)
      })
  }, [])

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
      <div className="max-w-md w-full rounded-xl border border-slate-800 bg-slate-900 p-6 shadow-lg">
        <h1 className="text-2xl font-bold tracking-tight">ModGuard AI</h1>
        <p className="mt-1 text-sm text-slate-400">
          Hybrid YouTube Comment Moderation System
        </p>

        <div className="mt-6 rounded-lg border border-slate-800 bg-slate-950 p-4">
          <div className="text-xs font-medium uppercase tracking-wider text-slate-400">
            Backend Status
          </div>
          {loading && <p className="mt-2 text-sm text-slate-300">Checking...</p>}
          {error && (
            <p className="mt-2 text-sm text-rose-400">
              Disconnected: {error}
            </p>
          )}
          {health && (
            <p className="mt-2 text-sm text-emerald-400">
              Connected: {health.app} ({health.status})
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

export default App

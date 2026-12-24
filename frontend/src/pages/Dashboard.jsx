import { useCallback, useEffect, useState } from 'react'
import { RefreshCw } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  fetchComments,
  fetchStats,
  fetchSyncHistory,
  triggerSync,
} from '../api/client'

function StatCard({ label, value, subtext }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{label}</p>
      <p className="mt-2 text-3xl font-bold text-white">{value}</p>
      {subtext && <p className="mt-1 text-xs text-slate-400">{subtext}</p>}
    </div>
  )
}

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [comments, setComments] = useState([])
  const [latestSync, setLatestSync] = useState(null)
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [error, setError] = useState(null)
  const [syncMessage, setSyncMessage] = useState(null)

  const loadData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [statsData, commentsData, historyData] = await Promise.all([
        fetchStats(),
        fetchComments({ limit: 8 }),
        fetchSyncHistory(1),
      ])
      setStats(statsData)
      setComments(commentsData)
      setLatestSync(historyData[0] || null)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadData()
  }, [loadData])

  const handleFetchLatest = async () => {
    setSyncing(true)
    setSyncMessage(null)
    setError(null)
    try {
      const res = await triggerSync()
      setSyncMessage(
        `Sync ${res.status}: fetched ${res.fetched_count}, processed ${res.processed_count}, skipped ${res.skipped_count}.`
      )
      await loadData()
    } catch (err) {
      setError(err.message)
    } finally {
      setSyncing(false)
    }
  }

  const labelChartData = stats
    ? Object.entries(stats.label_counts || {}).map(([name, count]) => ({
        name,
        count,
      }))
    : []

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Dashboard</h2>
          <p className="text-sm text-slate-400">
            Overview of YouTube comment moderation and sync status.
          </p>
        </div>

        <button
          onClick={handleFetchLatest}
          disabled={syncing}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-50 cursor-pointer"
        >
          <RefreshCw className={`h-4 w-4 ${syncing ? 'animate-spin' : ''}`} />
          {syncing ? 'Fetching...' : 'Fetch Latest'}
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-800 bg-rose-950/60 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {syncMessage && (
        <div className="rounded-lg border border-emerald-800 bg-emerald-950/60 p-4 text-sm text-emerald-300">
          {syncMessage}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 rounded-xl border border-slate-800 bg-slate-900 animate-pulse" />
          ))}
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              label="Total Processed"
              value={stats?.total_comments ?? 0}
              subtext="Stored in Neon PostgreSQL"
            />
            <StatCard
              label="Allowed"
              value={stats?.allow_count ?? 0}
              subtext="Cleared by ML or LLM"
            />
            <StatCard
              label="Requires Review"
              value={stats?.review_count ?? 0}
              subtext="Flagged for human review"
            />
            <StatCard
              label="Latest Sync"
              value={latestSync ? latestSync.status : 'None'}
              subtext={
                latestSync
                  ? `Fetched ${latestSync.fetched_count} / Processed ${latestSync.processed_count}`
                  : 'Click Fetch Latest to sync'
              }
            />
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <h3 className="text-base font-semibold text-white">Toxicity & Spam Distribution</h3>
            {labelChartData.length === 0 ? (
              <p className="mt-4 text-sm text-slate-400">
                No flagged labels recorded yet.
              </p>
            ) : (
              <div className="mt-4 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={labelChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                    <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#0f172a',
                        borderColor: '#334155',
                        color: '#f8fafc',
                      }}
                    />
                    <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <h3 className="text-base font-semibold text-white">Recent Comments</h3>
            {comments.length === 0 ? (
              <p className="mt-4 text-sm text-slate-400">
                No comments synced yet. Click Fetch Latest to pull comments.
              </p>
            ) : (
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
                    <tr>
                      <th className="py-2 pr-4">Author</th>
                      <th className="py-2 pr-4">Comment</th>
                      <th className="py-2 pr-4">Status</th>
                      <th className="py-2">Source</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/70">
                    {comments.map((c) => {
                      const mod = c.moderation_result
                      return (
                        <tr key={c.id}>
                          <td className="py-3 pr-4 font-medium text-slate-200 whitespace-nowrap">
                            {c.author}
                          </td>
                          <td className="py-3 pr-4 text-slate-300 max-w-md truncate">
                            {c.text}
                          </td>
                          <td className="py-3 pr-4">
                            <span
                              className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
                                mod?.moderation_status === 'review'
                                  ? 'bg-amber-950 text-amber-300 border border-amber-800'
                                  : 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                              }`}
                            >
                              {mod?.moderation_status || 'pending'}
                            </span>
                          </td>
                          <td className="py-3 text-slate-400 uppercase text-xs">
                            {mod?.detection_source || '-'}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}

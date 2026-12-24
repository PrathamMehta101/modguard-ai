import { useCallback, useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { fetchStats, fetchSyncHistory } from '../api/client'

const SOURCE_COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ec4899']

export default function Analytics() {
  const [stats, setStats] = useState(null)
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadAnalytics = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [statsData, historyData] = await Promise.all([
        fetchStats(),
        fetchSyncHistory(20),
      ])
      setStats(statsData)
      setHistory(historyData)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAnalytics()
  }, [loadAnalytics])

  const sourceData = stats
    ? Object.entries(stats.source_breakdown || {}).map(([name, value]) => ({
        name: name.toUpperCase(),
        value,
      }))
    : []

  const labelData = stats
    ? Object.entries(stats.label_counts || {}).map(([name, count]) => ({
        name,
        count,
      }))
    : []

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Analytics & Sync History</h2>
        <p className="text-sm text-slate-400">
          Detection source breakdown, toxicity trends, and YouTube synchronization logs.
        </p>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-800 bg-rose-950/60 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="h-64 rounded-xl border border-slate-800 bg-slate-900 animate-pulse" />
      ) : (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <h3 className="text-base font-semibold text-white">Detection Source Breakdown</h3>
              {sourceData.length === 0 ? (
                <p className="mt-4 text-sm text-slate-400">No moderation data yet.</p>
              ) : (
                <div className="mt-4 h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={sourceData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        outerRadius={85}
                        label
                      >
                        {sourceData.map((_, idx) => (
                          <Cell
                            key={idx}
                            fill={SOURCE_COLORS[idx % SOURCE_COLORS.length]}
                          />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          backgroundColor: '#0f172a',
                          borderColor: '#334155',
                          color: '#f8fafc',
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <h3 className="text-base font-semibold text-white">Flagged Categories</h3>
              {labelData.length === 0 ? (
                <p className="mt-4 text-sm text-slate-400">No flagged categories yet.</p>
              ) : (
                <div className="mt-4 h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={labelData}>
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
                      <Bar dataKey="count" fill="#10b981" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <h3 className="text-base font-semibold text-white">Synchronization History</h3>
            {history.length === 0 ? (
              <p className="mt-4 text-sm text-slate-400">No sync runs recorded yet.</p>
            ) : (
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
                    <tr>
                      <th className="py-2 pr-4">Started</th>
                      <th className="py-2 pr-4">Status</th>
                      <th className="py-2 pr-4">Fetched</th>
                      <th className="py-2 pr-4">Processed</th>
                      <th className="py-2">Error</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/70">
                    {history.map((item) => (
                      <tr key={item.id}>
                        <td className="py-3 pr-4 text-slate-300 whitespace-nowrap">
                          {new Date(item.started_at).toLocaleString()}
                        </td>
                        <td className="py-3 pr-4">
                          <span
                            className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
                              item.status === 'success'
                                ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                                : 'bg-rose-950 text-rose-300 border border-rose-800'
                            }`}
                          >
                            {item.status}
                          </span>
                        </td>
                        <td className="py-3 pr-4 text-slate-300">{item.fetched_count}</td>
                        <td className="py-3 pr-4 text-slate-300">{item.processed_count}</td>
                        <td className="py-3 text-rose-400 text-xs max-w-xs truncate">
                          {item.error_message || '-'}
                        </td>
                      </tr>
                    ))}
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

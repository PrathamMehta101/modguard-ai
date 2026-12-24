import { useCallback, useEffect, useMemo, useState } from 'react'
import { Search } from 'lucide-react'
import { fetchComments } from '../api/client'

export default function Moderation() {
  const [comments, setComments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [sourceFilter, setSourceFilter] = useState('all')
  const [selectedComment, setSelectedComment] = useState(null)

  const loadComments = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchComments({
        status: statusFilter !== 'all' ? statusFilter : undefined,
        source: sourceFilter !== 'all' ? sourceFilter : undefined,
        limit: 200,
      })
      setComments(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [statusFilter, sourceFilter])

  useEffect(() => {
    loadComments()
  }, [loadComments])

  const filteredComments = useMemo(() => {
    const q = search.trim().toLowerCase()
    if (!q) return comments
    return comments.filter((c) => {
      const author = (c.author || '').toLowerCase()
      const text = (c.text || '').toLowerCase()
      const reason = (c.moderation_result?.explanation || '').toLowerCase()
      return author.includes(q) || text.includes(q) || reason.includes(q)
    })
  }, [comments, search])

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Moderation Review</h2>
        <p className="text-sm text-slate-400">
          Inspect individual comments, predicted labels, and moderation recommendations.
        </p>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by author, comment, or reason..."
            className="w-full rounded-lg border border-slate-800 bg-slate-900 pl-9 pr-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
          />
        </div>

        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
        >
          <option value="all">All Statuses</option>
          <option value="review">Review</option>
          <option value="allow">Allow</option>
        </select>

        <select
          value={sourceFilter}
          onChange={(e) => setSourceFilter(e.target.value)}
          className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-indigo-500 focus:outline-none"
        >
          <option value="all">All Sources</option>
          <option value="rules">Rules</option>
          <option value="ml">ML</option>
          <option value="llm">LLM</option>
        </select>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-800 bg-rose-950/60 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="h-64 rounded-xl border border-slate-800 bg-slate-900 animate-pulse" />
      ) : filteredComments.length === 0 ? (
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center text-sm text-slate-400">
          No comments match the current filters.
        </div>
      ) : (
        <div className="rounded-xl border border-slate-800 bg-slate-900 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-3 px-4">Author</th>
                <th className="py-3 px-4">Comment</th>
                <th className="py-3 px-4">Labels</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Source</th>
                <th className="py-3 px-4">Reason</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {filteredComments.map((c) => {
                const mod = c.moderation_result
                return (
                  <tr
                    key={c.id}
                    onClick={() => setSelectedComment(c)}
                    className="hover:bg-slate-800/40 cursor-pointer"
                  >
                    <td className="py-3 px-4 font-medium text-slate-200 whitespace-nowrap">
                      {c.author}
                    </td>
                    <td className="py-3 px-4 text-slate-300 max-w-xs truncate">
                      {c.text}
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex flex-wrap gap-1">
                        {(mod?.labels || []).length === 0 ? (
                          <span className="text-xs text-slate-500">none</span>
                        ) : (
                          mod.labels.map((lbl) => (
                            <span
                              key={lbl}
                              className="rounded bg-slate-800 px-2 py-0.5 text-xs text-slate-200"
                            >
                              {lbl}
                            </span>
                          ))
                        )}
                      </div>
                    </td>
                    <td className="py-3 px-4">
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
                    <td className="py-3 px-4 text-xs uppercase text-slate-400">
                      {mod?.detection_source || '-'}
                    </td>
                    <td className="py-3 px-4 text-slate-400 max-w-xs truncate">
                      {mod?.explanation || '-'}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}

      {selectedComment && (
        <div
          className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4"
          onClick={() => setSelectedComment(null)}
        >
          <div
            className="max-w-lg w-full rounded-xl border border-slate-800 bg-slate-900 p-6 space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-white">{selectedComment.author}</h3>
              <button
                onClick={() => setSelectedComment(null)}
                className="text-sm text-slate-400 hover:text-white cursor-pointer"
              >
                Close
              </button>
            </div>
            <p className="text-sm text-slate-200 whitespace-pre-wrap rounded-lg bg-slate-950 p-3 border border-slate-800">
              {selectedComment.text}
            </p>
            <div className="text-xs text-slate-400 space-y-1">
              <p>
                <span className="font-semibold text-slate-300">Decision:</span>{' '}
                {selectedComment.moderation_result?.moderation_status} (via{' '}
                {selectedComment.moderation_result?.detection_source})
              </p>
              <p>
                <span className="font-semibold text-slate-300">Reason:</span>{' '}
                {selectedComment.moderation_result?.explanation || 'N/A'}
              </p>
            </div>
            {selectedComment.moderation_result?.scores &&
              Object.keys(selectedComment.moderation_result.scores).length > 0 && (
                <div>
                  <p className="text-xs font-semibold text-slate-300 mb-2">
                    Raw Model Scores (uncalibrated)
                  </p>
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    {Object.entries(selectedComment.moderation_result.scores).map(
                      ([label, score]) => (
                        <div
                          key={label}
                          className="flex justify-between rounded bg-slate-950 px-2.5 py-1.5 border border-slate-800"
                        >
                          <span className="text-slate-300">{label}</span>
                          <span className="font-mono text-slate-100">{score}</span>
                        </div>
                      )
                    )}
                  </div>
                </div>
              )}
          </div>
        </div>
      )}
    </div>
  )
}

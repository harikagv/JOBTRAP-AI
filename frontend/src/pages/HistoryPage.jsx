import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Download, Eye, Search, Trash2 } from 'lucide-react'
import { RiskBadge } from '../components/RiskBadge'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api, downloadReportPdf } from '../services/api'

export function HistoryPage() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [typeFilter, setTypeFilter] = useState('all')
  const [riskFilter, setRiskFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')

  const fetchHistory = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await api.get('/api/history', {
        params: {
          analysis_type: typeFilter,
          risk_category: riskFilter,
        },
      })
      setItems(res.data?.items || [])
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load analysis history.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHistory()
  }, [typeFilter, riskFilter])

  const handleDelete = async (analysisId) => {
    try {
      await api.delete(`/api/history/${analysisId}`)
      setItems((prev) => prev.filter((item) => item.analysis_id !== analysisId))
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not delete record.')
    }
  }

  const filtered = items.filter((it) => {
    if (!search.trim()) return true
    const q = search.toLowerCase()
    return (
      (it.title || '').toLowerCase().includes(q) ||
      (it.company_name || '').toLowerCase().includes(q) ||
      (it.analysis_id || '').toLowerCase().includes(q)
    )
  })

  return (
    <DashboardLayout
      title="Analysis History"
      subtitle="Review, filter, export PDFs, or delete your saved verification records"
    >
      <div className="space-y-5">
        <div className="glass-card flex flex-wrap items-center gap-3 p-4">
          <div className="relative min-w-[220px] flex-1">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by title, company, or ID..."
              className="cyber-input pl-9"
            />
          </div>

          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="cyber-input w-auto"
          >
            <option value="all">All Modules</option>
            <option value="job">Job</option>
            <option value="internship">Internship</option>
            <option value="email">Email</option>
            <option value="url">URL</option>
            <option value="company">Company</option>
          </select>

          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="cyber-input w-auto"
          >
            <option value="all">All Risk Levels</option>
            <option value="LOW RISK">Low Risk</option>
            <option value="MEDIUM RISK">Medium Risk</option>
            <option value="HIGH RISK">High Risk</option>
            <option value="VERY HIGH RISK">Very High Risk</option>
          </select>
        </div>

        {error && <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">{error}</div>}

        <div className="glass-card overflow-hidden p-5">
          {loading ? (
            <div className="flex h-40 items-center justify-center">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-cyan-400 border-t-transparent" />
            </div>
          ) : filtered.length === 0 ? (
            <div className="py-12 text-center text-sm text-slate-400">
              No analysis records match your filters yet.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="pb-3 font-semibold">ID</th>
                    <th className="pb-3 font-semibold">Module</th>
                    <th className="pb-3 font-semibold">Title &amp; Company</th>
                    <th className="pb-3 font-semibold">Score</th>
                    <th className="pb-3 font-semibold">Risk Category</th>
                    <th className="pb-3 font-semibold">Timestamp</th>
                    <th className="pb-3 text-right font-semibold">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {filtered.map((item) => (
                    <tr key={item.analysis_id} className="hover:bg-slate-900/40">
                      <td className="py-3 font-mono text-cyan-300">{item.analysis_id}</td>
                      <td className="py-3 uppercase text-slate-300">{item.analysis_type}</td>
                      <td className="py-3">
                        <div className="font-semibold text-white">{item.title}</div>
                        <div className="text-[11px] text-slate-400">{item.company_name}</div>
                      </td>
                      <td className="py-3 font-mono font-bold text-white">{item.overall_risk_score}/100</td>
                      <td className="py-3">
                        <RiskBadge category={item.risk_category} />
                      </td>
                      <td className="py-3 font-mono text-[11px] text-slate-400">
                        {new Date(item.analysis_timestamp).toLocaleString()}
                      </td>
                      <td className="py-3 text-right">
                        <div className="inline-flex items-center gap-2">
                          <Link
                            to={`/reports/${item.analysis_id}`}
                            className="rounded-lg border border-slate-700 bg-slate-800/80 p-1.5 text-cyan-300 hover:border-cyan-400"
                            title="View Full Report"
                          >
                            <Eye className="h-3.5 w-3.5" />
                          </Link>
                          <button
                            type="button"
                            onClick={() => downloadReportPdf(item.analysis_id)}
                            className="rounded-lg border border-slate-700 bg-slate-800/80 p-1.5 text-indigo-300 hover:border-indigo-400"
                            title="Download PDF"
                          >
                            <Download className="h-3.5 w-3.5" />
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDelete(item.analysis_id)}
                            className="rounded-lg border border-slate-700 bg-slate-800/80 p-1.5 text-rose-300 hover:border-rose-400"
                            title="Delete Record"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}

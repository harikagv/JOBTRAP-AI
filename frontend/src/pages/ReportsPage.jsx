import React, { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, Download, FileBarChart2 } from 'lucide-react'
import { ExplainableReportView } from '../components/ExplainableReportView'
import { RiskBadge } from '../components/RiskBadge'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api, downloadReportPdf } from '../services/api'

export function ReportsPage() {
  const { analysisId } = useParams()
  const [report, setReport] = useState(null)
  const [list, setList] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    async function load() {
      setLoading(true)
      setError('')
      try {
        if (analysisId) {
          const res = await api.get(`/api/reports/${encodeURIComponent(analysisId)}`)
          if (active) setReport(res.data)
        } else {
          const res = await api.get('/api/history', { params: { limit: 50 } })
          if (active) setList(res.data?.items || [])
        }
      } catch (err) {
        if (active) setError(err.response?.data?.detail || 'Failed to load report.')
      } finally {
        if (active) setLoading(false)
      }
    }
    load()
    return () => {
      active = false
    }
  }, [analysisId])

  return (
    <DashboardLayout
      title={analysisId ? `Explainable AI Report — ${analysisId}` : 'Explainable AI Reports'}
      subtitle="Detailed indicator breakdowns, ML evidence, and downloadable PDF audit reports"
    >
      {loading ? (
        <div className="flex h-48 items-center justify-center">
          <div className="h-9 w-9 animate-spin rounded-full border-2 border-cyan-400 border-t-transparent" />
        </div>
      ) : error ? (
        <div className="glass-card border-rose-500/30 p-6 text-sm text-rose-300">{error}</div>
      ) : analysisId && report ? (
        <div className="space-y-4">
          <Link to="/reports" className="cyber-btn-secondary inline-flex text-xs">
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to All Reports
          </Link>
          <ExplainableReportView report={report} />
        </div>
      ) : list.length === 0 ? (
        <div className="glass-card flex flex-col items-center justify-center p-12 text-center">
          <FileBarChart2 className="mb-3 h-10 w-10 text-slate-500" />
          <h2 className="text-base font-bold text-white">No Reports Generated Yet</h2>
          <p className="mt-1 text-xs text-slate-400">
            Analyze a job posting, internship, email, or URL to generate your first Explainable AI Report.
          </p>
          <Link to="/analyze-job" className="cyber-btn-primary mt-5">
            Start New Analysis
          </Link>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {list.map((item) => (
            <div key={item.analysis_id} className="glass-card-hover flex flex-col justify-between p-5">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs text-cyan-300">{item.analysis_id}</span>
                  <RiskBadge category={item.risk_category} />
                </div>
                <h3 className="mt-3 line-clamp-2 text-sm font-bold text-white">{item.title}</h3>
                <p className="mt-1 text-xs text-slate-400">{item.company_name}</p>
                <div className="mt-3 flex items-center justify-between text-xs text-slate-300">
                  <span>Score: <strong className="font-mono">{item.overall_risk_score}/100</strong></span>
                  <span>{item.indicator_count} indicators</span>
                </div>
              </div>

              <div className="mt-5 flex items-center gap-2 border-t border-slate-800 pt-3">
                <Link to={`/reports/${item.analysis_id}`} className="cyber-btn-primary flex-1 py-2 text-xs">
                  Open Report
                </Link>
                <button
                  type="button"
                  onClick={() => downloadReportPdf(item.analysis_id)}
                  className="cyber-btn-secondary py-2 text-xs"
                  title="Download PDF"
                >
                  <Download className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  )
}

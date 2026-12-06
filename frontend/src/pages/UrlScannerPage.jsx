import React, { useState } from 'react'
import { AlertCircle, Link2, Shield } from 'lucide-react'
import { ExplainableReportView } from '../components/ExplainableReportView'
import { SampleLoader } from '../components/SampleLoader'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api } from '../services/api'

export function UrlScannerPage() {
  const [url, setUrl] = useState('')
  const [contextNote, setContextNote] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState(null)

  const handleSampleSelect = (sample) => {
    setUrl(sample.data.url || '')
    setContextNote(sample.data.context_note || '')
    setError('')
    setReport(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (url.trim().length < 4) {
      setError('Please enter a valid recruitment URL to inspect.')
      return
    }
    setLoading(true)
    try {
      const res = await api.post('/api/analyze/url', { url: url.trim(), context_note: contextNote.trim() })
      setReport(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'URL analysis failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <DashboardLayout
      title="Safe Recruitment URL Scanner"
      subtitle="Static lexical and structural inspection without executing scripts or visiting suspicious sites"
    >
      <div className="space-y-6">
        <div className="flex items-start gap-3 rounded-2xl border border-cyan-500/25 bg-cyan-500/10 p-4 text-xs text-cyan-200">
          <Shield className="mt-0.5 h-4 w-4 shrink-0 text-cyan-300" />
          <div>
            <strong>Zero-Execution Safety Guarantee:</strong> JOBTRAP AI inspects URL structure, HTTPS usage,
            IP hosts, shorteners, subdomain depth, and lookalike patterns strictly offline. It never fetches external pages
            or accesses private/internal network addresses. URL checks provide risk indicators, not absolute proof of fraud.
          </div>
        </div>

        <SampleLoader modules={['url']} onSelect={handleSampleSelect} />

        <form onSubmit={handleSubmit} className="glass-card space-y-4 p-6">
          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-300">Recruitment Website or Application URL *</label>
            <input
              type="text"
              required
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://careers.example.com/apply/software-intern"
              className="cyber-input font-mono text-xs"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-300">Context Note (Optional)</label>
            <input
              type="text"
              value={contextNote}
              onChange={(e) => setContextNote(e.target.value)}
              placeholder="Where did you receive this link? (e.g., WhatsApp forward, campus mail)"
              className="cyber-input"
            />
          </div>

          <div className="flex justify-end">
            <button type="submit" disabled={loading} className="cyber-btn-primary px-6 py-3">
              <Link2 className="h-4 w-4" />
              {loading ? 'Scanning URL Structure...' : 'Scan URL Safely'}
            </button>
          </div>
        </form>

        {report && <ExplainableReportView report={report} />}
      </div>
    </DashboardLayout>
  )
}

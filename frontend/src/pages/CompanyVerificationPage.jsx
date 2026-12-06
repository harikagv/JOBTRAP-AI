import React, { useState } from 'react'
import { AlertCircle, Building2, Info } from 'lucide-react'
import { ExplainableReportView } from '../components/ExplainableReportView'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api } from '../services/api'

export function CompanyVerificationPage() {
  const [form, setForm] = useState({
    company_name: '',
    company_website: '',
    recruiter_name: '',
    recruiter_email: '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState(null)

  const loadSample = (type) => {
    if (type === 'mismatch') {
      setForm({
        company_name: 'Infosys Global Careers (Claimed)',
        company_website: 'https://www.infosys.com',
        recruiter_name: 'Vikram HR',
        recruiter_email: 'infosys.direct.offer@gmail.com',
      })
    } else {
      setForm({
        company_name: 'Northstar Cloud Systems Inc.',
        company_website: 'https://northstarcloud.com',
        recruiter_name: 'Priya Nair',
        recruiter_email: 'priya.nair@northstarcloud.com',
      })
    }
    setReport(null)
    setError('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.company_name.trim().length < 2) {
      setError('Please enter a company name.')
      return
    }
    setLoading(true)
    try {
      const res = await api.post('/api/company/verify', form)
      setReport(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Company assessment failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <DashboardLayout
      title="Company & Recruiter Verification"
      subtitle="Analyze domain alignment, free webmail usage, missing evidence, and verification limitations"
    >
      <div className="space-y-6">
        <div className="flex items-start gap-3 rounded-2xl border border-indigo-500/25 bg-indigo-500/10 p-4 text-xs text-indigo-200">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-300" />
          <div>
            JOBTRAP AI checks domain-to-email consistency, free webmail flags, and URL safety indicators.
            It never claims a company is officially verified without reliable external corporate registry evidence.
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => loadSample('mismatch')}
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-200 hover:border-cyan-400"
          >
            Load Synthetic Mismatch Example
          </button>
          <button
            type="button"
            onClick={() => loadSample('consistent')}
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-200 hover:border-cyan-400"
          >
            Load Synthetic Consistent Example
          </button>
        </div>

        <form onSubmit={handleSubmit} className="glass-card space-y-4 p-6">
          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Company Name *</label>
              <input
                type="text"
                required
                value={form.company_name}
                onChange={(e) => setForm({ ...form, company_name: e.target.value })}
                placeholder="e.g., Northstar Cloud Systems Inc."
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Company Website</label>
              <input
                type="text"
                value={form.company_website}
                onChange={(e) => setForm({ ...form, company_website: e.target.value })}
                placeholder="https://company.com"
                className="cyber-input font-mono text-xs"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Recruiter Name</label>
              <input
                type="text"
                value={form.recruiter_name}
                onChange={(e) => setForm({ ...form, recruiter_name: e.target.value })}
                placeholder="e.g., Priya Nair"
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Recruiter Email</label>
              <input
                type="email"
                value={form.recruiter_email}
                onChange={(e) => setForm({ ...form, recruiter_email: e.target.value })}
                placeholder="recruiter@company.com"
                className="cyber-input font-mono text-xs"
              />
            </div>
          </div>

          <div className="flex justify-end">
            <button type="submit" disabled={loading} className="cyber-btn-primary px-6 py-3">
              <Building2 className="h-4 w-4" />
              {loading ? 'Assessing Company Signals...' : 'Assess Company Details'}
            </button>
          </div>
        </form>

        {report && <ExplainableReportView report={report} />}
      </div>
    </DashboardLayout>
  )
}

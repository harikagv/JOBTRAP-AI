import React, { useState } from 'react'
import { AlertCircle, Briefcase, GraduationCap, SearchCheck } from 'lucide-react'
import { ExplainableReportView } from '../components/ExplainableReportView'
import { SampleLoader } from '../components/SampleLoader'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api } from '../services/api'

const EMPTY_FORM = {
  job_title: '',
  company_name: '',
  recruiter_info: '',
  salary_details: '',
  job_location: '',
  eligibility_requirements: '',
  application_url: '',
  description: '',
}

export function AnalyzeJobPage() {
  const [mode, setMode] = useState('job') // 'job' | 'internship'
  const [form, setForm] = useState(EMPTY_FORM)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState(null)

  const handleSampleSelect = (sample) => {
    setMode(sample.module === 'internship' ? 'internship' : 'job')
    setForm({ ...EMPTY_FORM, ...sample.data })
    setError('')
    setReport(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.job_title.trim().length < 2) {
      setError('Please enter a valid job or internship title.')
      return
    }
    if (form.description.trim().length < 20) {
      setError('Please enter at least 20 characters in the description.')
      return
    }
    setLoading(true)
    try {
      const endpoint = mode === 'internship' ? '/api/analyze/internship' : '/api/analyze/job'
      const res = await api.post(endpoint, form)
      setReport(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed. Please check your inputs.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <DashboardLayout
      title="Job & Internship Fraud Analyzer"
      subtitle="Evaluate job postings and internship advertisements with Hybrid ML, NLP & URL forensics"
    >
      <div className="space-y-6">
        {/* Mode Switcher */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="inline-flex rounded-xl border border-slate-800 bg-slate-950/80 p-1">
            <button
              type="button"
              onClick={() => setMode('job')}
              className={`flex items-center gap-2 rounded-lg px-4 py-2 text-xs font-semibold transition ${
                mode === 'job'
                  ? 'bg-gradient-to-r from-indigo-600 to-cyan-500 text-white shadow'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Briefcase className="h-3.5 w-3.5" />
              Job Posting Analysis
            </button>
            <button
              type="button"
              onClick={() => setMode('internship')}
              className={`flex items-center gap-2 rounded-lg px-4 py-2 text-xs font-semibold transition ${
                mode === 'internship'
                  ? 'bg-gradient-to-r from-indigo-600 to-cyan-500 text-white shadow'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <GraduationCap className="h-3.5 w-3.5" />
              Internship Advertisement Analysis
            </button>
          </div>

          <button
            type="button"
            onClick={() => {
              setForm(EMPTY_FORM)
              setReport(null)
              setError('')
            }}
            className="cyber-btn-secondary text-xs"
          >
            Clear Form
          </button>
        </div>

        <SampleLoader modules={['job', 'internship']} onSelect={handleSampleSelect} />

        {/* Form Card */}
        <form onSubmit={handleSubmit} className="glass-card space-y-5 p-6">
          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">
                {mode === 'internship' ? 'Internship Title *' : 'Job Title *'}
              </label>
              <input
                type="text"
                required
                value={form.job_title}
                onChange={(e) => setForm({ ...form, job_title: e.target.value })}
                placeholder={mode === 'internship' ? 'e.g., AI & ML Summer Intern' : 'e.g., Junior Backend Engineer'}
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Company Name</label>
              <input
                type="text"
                value={form.company_name}
                onChange={(e) => setForm({ ...form, company_name: e.target.value })}
                placeholder="e.g., Northstar Cloud Systems Inc."
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Recruiter Information</label>
              <input
                type="text"
                value={form.recruiter_info}
                onChange={(e) => setForm({ ...form, recruiter_info: e.target.value })}
                placeholder="Name, email, or messaging contact"
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">
                {mode === 'internship' ? 'Stipend Details' : 'Salary / Compensation Details'}
              </label>
              <input
                type="text"
                value={form.salary_details}
                onChange={(e) => setForm({ ...form, salary_details: e.target.value })}
                placeholder={mode === 'internship' ? 'e.g., INR 22,000/month' : 'e.g., INR 8-11 LPA'}
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Location / Work Mode</label>
              <input
                type="text"
                value={form.job_location}
                onChange={(e) => setForm({ ...form, job_location: e.target.value })}
                placeholder="e.g., Bengaluru (Hybrid) or Remote"
                className="cyber-input"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Application URL</label>
              <input
                type="text"
                value={form.application_url}
                onChange={(e) => setForm({ ...form, application_url: e.target.value })}
                placeholder="https://careers.company.com/apply"
                className="cyber-input font-mono text-xs"
              />
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-300">Eligibility Requirements</label>
            <input
              type="text"
              value={form.eligibility_requirements}
              onChange={(e) => setForm({ ...form, eligibility_requirements: e.target.value })}
              placeholder="e.g., B.Tech CS/IT, Python, SQL, Git"
              className="cyber-input"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-300">
              {mode === 'internship' ? 'Internship Advertisement Description *' : 'Job Description *'}
            </label>
            <textarea
              required
              rows={6}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Paste the full job or internship description, selection process, and any payment or document requests..."
              className="cyber-input resize-y leading-relaxed"
            />
          </div>

          <div className="flex justify-end">
            <button type="submit" disabled={loading} className="cyber-btn-primary px-6 py-3">
              <SearchCheck className="h-4 w-4" />
              {loading
                ? 'Running AI Risk Engine...'
                : mode === 'internship'
                ? 'Analyze Internship'
                : 'Analyze Job'}
            </button>
          </div>
        </form>

        {report && <ExplainableReportView report={report} />}
      </div>
    </DashboardLayout>
  )
}

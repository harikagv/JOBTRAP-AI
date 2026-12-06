import React, { useState } from 'react'
import { AlertCircle, MailSearch, Upload } from 'lucide-react'
import { ExplainableReportView } from '../components/ExplainableReportView'
import { SampleLoader } from '../components/SampleLoader'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api } from '../services/api'

const EMPTY_EMAIL = {
  subject: '',
  sender_email: '',
  sender_name: '',
  company_name: '',
  email_body: '',
}

export function EmailAnalysisPage() {
  const [form, setForm] = useState(EMPTY_EMAIL)
  const [selectedFile, setSelectedFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState(null)

  const handleSampleSelect = (sample) => {
    setSelectedFile(null)
    setForm({ ...EMPTY_EMAIL, ...sample.data })
    setError('')
    setReport(null)
  }

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setSelectedFile(file)
    setError('')
    const reader = new FileReader()
    reader.onload = () => {
      if (typeof reader.result === 'string') {
        setForm((prev) => ({ ...prev, email_body: reader.result.slice(0, 30000) }))
      }
    }
    reader.readAsText(file)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.email_body.trim().length < 20 && !selectedFile) {
      setError('Please paste an email body (at least 20 characters) or upload a supported .txt/.eml file.')
      return
    }
    setLoading(true)
    try {
      let res
      if (selectedFile) {
        const fd = new FormData()
        fd.append('file', selectedFile)
        fd.append('subject', form.subject)
        fd.append('sender_email', form.sender_email)
        fd.append('sender_name', form.sender_name)
        fd.append('company_name', form.company_name)
        res = await api.post('/api/analyze/email/upload', fd, {
          headers: { 'Content-Type': 'multipart/form-data' },
        })
      } else {
        res = await api.post('/api/analyze/email', form)
      }
      setReport(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Email analysis failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <DashboardLayout
      title="Recruitment Email Analyzer"
      subtitle="Detect phishing wording, spoofed recruiter domains, payment requests, and fake offer letters"
    >
      <div className="space-y-6">
        <SampleLoader modules={['email']} onSelect={handleSampleSelect} />

        <form onSubmit={handleSubmit} className="glass-card space-y-5 p-6">
          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Email Subject</label>
              <input
                type="text"
                value={form.subject}
                onChange={(e) => setForm({ ...form, subject: e.target.value })}
                placeholder="e.g., FINAL SELECTION NOTICE: Offer Letter"
                className="cyber-input"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Sender Email Address</label>
              <input
                type="text"
                value={form.sender_email}
                onChange={(e) => setForm({ ...form, sender_email: e.target.value })}
                placeholder="e.g., hr@company-careers.xyz"
                className="cyber-input font-mono text-xs"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Sender Name</label>
              <input
                type="text"
                value={form.sender_name}
                onChange={(e) => setForm({ ...form, sender_name: e.target.value })}
                placeholder="e.g., HR Onboarding Desk"
                className="cyber-input"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-300">Claimed Company</label>
              <input
                type="text"
                value={form.company_name}
                onChange={(e) => setForm({ ...form, company_name: e.target.value })}
                placeholder="e.g., Acme Global Services"
                className="cyber-input"
              />
            </div>
          </div>

          <div className="rounded-xl border border-dashed border-slate-700 bg-slate-950/50 p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="text-xs text-slate-300">
                <span className="font-semibold text-cyan-300">Upload Email File (Optional):</span> Supports `.txt`, `.eml`, `.md`, `.html` (max 1 MB, parsed safely offline)
              </div>
              <label className="cyber-btn-secondary cursor-pointer text-xs">
                <Upload className="h-3.5 w-3.5" />
                {selectedFile ? selectedFile.name : 'Choose File'}
                <input
                  type="file"
                  accept=".txt,.eml,.md,.html,.htm"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-300">Email Body Content *</label>
            <textarea
              required={!selectedFile}
              rows={7}
              value={form.email_body}
              onChange={(e) => setForm({ ...form, email_body: e.target.value })}
              placeholder="Paste the recruitment email body here..."
              className="cyber-input resize-y leading-relaxed"
            />
          </div>

          <div className="flex justify-end gap-3">
            <button
              type="button"
              onClick={() => {
                setForm(EMPTY_EMAIL)
                setSelectedFile(null)
                setReport(null)
                setError('')
              }}
              className="cyber-btn-secondary"
            >
              Reset
            </button>
            <button type="submit" disabled={loading} className="cyber-btn-primary px-6 py-3">
              <MailSearch className="h-4 w-4" />
              {loading ? 'Scanning Email...' : 'Analyze Recruitment Email'}
            </button>
          </div>
        </form>

        {report && <ExplainableReportView report={report} />}
      </div>
    </DashboardLayout>
  )
}

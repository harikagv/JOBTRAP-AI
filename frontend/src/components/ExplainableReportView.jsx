import React, { useState } from 'react'
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  Cpu,
  Download,
  ExternalLink,
  Info,
  Link2,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react'
import { downloadReportPdf } from '../services/api'
import { RiskBadge, RiskScoreGauge } from './RiskBadge'

const SEVERITY_BADGE = {
  Low: 'border-slate-600/40 bg-slate-700/30 text-slate-300',
  Medium: 'border-amber-500/40 bg-amber-500/15 text-amber-300',
  High: 'border-orange-500/40 bg-orange-500/15 text-orange-300',
  Critical: 'border-rose-500/40 bg-rose-500/15 text-rose-300',
}

export function ExplainableReportView({ report }) {
  const [downloading, setDownloading] = useState(false)
  const [downloadErr, setDownloadErr] = useState('')

  if (!report) return null

  const ml = report.ml_assessment || {}
  const urlInfo = report.url_analysis
  const compInfo = report.company_assessment
  const indicators = report.suspicious_indicators || []
  const positives = report.positive_indicators || []
  const highlights = report.highlighted_phrases || []
  const recommendations = report.safety_recommendations || []

  const handleDownloadPdf = async () => {
    setDownloading(true)
    setDownloadErr('')
    try {
      await downloadReportPdf(report.analysis_id)
    } catch (err) {
      setDownloadErr(err.response?.data?.detail || 'Failed to generate PDF report.')
    } finally {
      setDownloading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Top Executive Summary Card */}
      <div className="glass-card overflow-hidden border-slate-700/80 p-6">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex flex-col items-center gap-6 sm:flex-row">
            <RiskScoreGauge score={report.overall_risk_score} category={report.risk_category} />
            <div className="space-y-2 text-center sm:text-left">
              <div className="flex flex-wrap items-center justify-center gap-2 sm:justify-start">
                <span className="rounded-md bg-slate-800 px-2 py-0.5 font-mono text-xs text-cyan-300">
                  {report.analysis_id}
                </span>
                <span className="rounded-md bg-indigo-500/15 px-2 py-0.5 text-xs font-semibold uppercase text-indigo-300">
                  {report.analysis_type}
                </span>
                <RiskBadge category={report.risk_category} />
              </div>

              <h2 className="text-xl font-bold text-white">{report.title}</h2>
              <p className="text-sm text-slate-300">
                <span className="text-slate-400">Organization / Target:</span> {report.company_name || 'Not specified'}
              </p>
              <p className="font-mono text-xs text-slate-500">
                Analyzed: {new Date(report.analysis_timestamp).toLocaleString()}
              </p>
            </div>
          </div>

          <div className="flex flex-col items-stretch gap-2 sm:items-end">
            <button
              type="button"
              onClick={handleDownloadPdf}
              disabled={downloading}
              className="cyber-btn-primary"
            >
              <Download className="h-4 w-4" />
              {downloading ? 'Generating PDF...' : 'Download Report PDF'}
            </button>
            {downloadErr && <p className="text-xs text-rose-400">{downloadErr}</p>}
          </div>
        </div>
      </div>

      {/* ML Assessment Card */}
      <div className="glass-card p-5">
        <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
          <Cpu className="h-4 w-4 text-cyan-400" />
          AI / Machine Learning Assessment
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
            <div className="text-xs text-slate-400">ML Prediction</div>
            <div className="mt-1 text-base font-bold text-white">{ml.prediction || 'N/A'}</div>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
            <div className="text-xs text-slate-400">Ensemble Fraud Probability</div>
            <div className="mt-1 font-mono text-base font-bold text-cyan-300">
              {typeof ml.fraud_probability === 'number' ? `${(ml.fraud_probability * 100).toFixed(1)}%` : 'N/A (Rule Fallback)'}
            </div>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
            <div className="text-xs text-slate-400">RF / XGBoost Split</div>
            <div className="mt-1 font-mono text-sm font-semibold text-slate-200">
              {typeof ml.rf_fraud_probability === 'number'
                ? `RF ${(ml.rf_fraud_probability * 100).toFixed(0)}% • XGB ${(ml.xgb_fraud_probability * 100).toFixed(0)}%`
                : 'Rule Engine Active'}
            </div>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
            <div className="text-xs text-slate-400">Model Dataset Source</div>
            <div className="mt-1 text-xs font-medium text-indigo-300">{ml.model_source || 'N/A'}</div>
          </div>
        </div>

        <div className="mt-3 flex items-start gap-2 rounded-xl border border-indigo-500/20 bg-indigo-500/10 p-3 text-xs text-indigo-200">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-300" />
          <span>{ml.confidence_note}</span>
        </div>
      </div>

      {/* Suspicious & Positive Indicators */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="glass-card p-5">
          <div className="mb-4 flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <ShieldAlert className="h-4 w-4 text-rose-400" />
              Detected Suspicious Indicators ({indicators.length})
            </div>
          </div>

          {indicators.length === 0 ? (
            <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4 text-sm text-emerald-300">
              No suspicious fraud patterns or red-flag rules were triggered in this input.
            </div>
          ) : (
            <div className="space-y-3">
              {indicators.map((ind, idx) => (
                <div
                  key={`${ind.code}-${idx}`}
                  className="rounded-xl border border-slate-800 bg-slate-950/70 p-4"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-white">{ind.title}</span>
                    <div className="flex items-center gap-2">
                      <span
                        className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${
                          SEVERITY_BADGE[ind.risk_contribution] || SEVERITY_BADGE.Medium
                        }`}
                      >
                        {ind.risk_contribution}
                      </span>
                      <span className="font-mono text-xs font-semibold text-rose-300">
                        +{ind.score_impact} pts
                      </span>
                    </div>
                  </div>
                  {ind.matched_text && (
                    <div className="mt-2 rounded-lg border border-rose-500/20 bg-rose-500/10 px-2.5 py-1.5 font-mono text-xs text-rose-200">
                      Detected signal: "{ind.matched_text}"
                    </div>
                  )}
                  <p className="mt-2 text-xs leading-relaxed text-slate-300">{ind.explanation}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-6">
          {/* Positive Indicators */}
          <div className="glass-card p-5">
            <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
              <CheckCircle2 className="h-4 w-4 text-emerald-400" />
              Positive / Legitimacy Signals ({positives.length})
            </div>
            {positives.length === 0 ? (
              <p className="text-xs text-slate-400">
                No explicit positive verification signals were detected in the submitted text.
              </p>
            ) : (
              <div className="space-y-2.5">
                {positives.map((pos, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-3"
                  >
                    <div className="text-xs font-semibold text-emerald-300">{pos.title}</div>
                    <p className="mt-1 text-xs text-slate-300">{pos.explanation}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Highlighted Phrases (especially useful for Emails & Ads) */}
          {highlights.length > 0 && (
            <div className="glass-card p-5">
              <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
                <AlertTriangle className="h-4 w-4 text-amber-400" />
                Highlighted Suspicious Phrases
              </div>
              <div className="space-y-2.5">
                {highlights.map((h, idx) => (
                  <div key={idx} className="rounded-xl border border-amber-500/25 bg-amber-500/10 p-3">
                    <div className="font-mono text-xs font-semibold text-amber-200">
                      "{h.phrase}"
                    </div>
                    <p className="mt-1 text-xs text-slate-300">{h.reason}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Safety Recommendations */}
          <div className="glass-card p-5">
            <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
              <ShieldCheck className="h-4 w-4 text-cyan-400" />
              Recommended Safety Actions
            </div>
            <ul className="space-y-2">
              {recommendations.map((rec, idx) => (
                <li key={idx} className="flex items-start gap-2.5 text-xs leading-relaxed text-slate-300">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-cyan-400" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* URL & Company Sub-Assessments */}
      {(urlInfo?.url_provided || compInfo) && (
        <div className="grid gap-6 lg:grid-cols-2">
          {urlInfo?.url_provided && (
            <div className="glass-card p-5">
              <div className="mb-3 flex items-center justify-between">
                <div className="flex items-center gap-2 text-sm font-semibold text-white">
                  <Link2 className="h-4 w-4 text-cyan-400" />
                  URL Security Inspection
                </div>
                <span className="font-mono text-xs font-semibold text-cyan-300">
                  URL Risk: {urlInfo.url_risk_score}/100
                </span>
              </div>

              <div className="mb-3 rounded-xl border border-slate-800 bg-slate-950/70 p-3 font-mono text-xs text-slate-300 break-all">
                {urlInfo.normalized_url || urlInfo.validation_error}
              </div>

              <div className="space-y-2">
                {(urlInfo.checks_summary || []).map((chk, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between rounded-lg border border-slate-800/80 bg-slate-950/40 px-3 py-2 text-xs"
                  >
                    <span className="font-medium text-slate-200">{chk.check}</span>
                    <span
                      className={
                        chk.status === 'pass'
                          ? 'text-emerald-300'
                          : chk.status === 'warn'
                          ? 'text-amber-300'
                          : 'text-rose-300'
                      }
                    >
                      {chk.detail}
                    </span>
                  </div>
                ))}
              </div>
              <p className="mt-3 text-[11px] text-slate-400">{urlInfo.disclaimer}</p>
            </div>
          )}

          {compInfo && (
            <div className="glass-card p-5">
              <div className="mb-3 flex items-center justify-between">
                <div className="flex items-center gap-2 text-sm font-semibold text-white">
                  <Building2 className="h-4 w-4 text-indigo-400" />
                  Company &amp; Recruiter Assessment
                </div>
                <span className="rounded-md bg-slate-800 px-2 py-0.5 text-[11px] font-semibold text-slate-200">
                  {compInfo.verification_status}
                </span>
              </div>

              <div className="space-y-3 text-xs">
                <div>
                  <div className="mb-1 font-semibold text-emerald-300">Available Evidence</div>
                  {compInfo.available_evidence?.length ? (
                    <ul className="space-y-1 text-slate-300">
                      {compInfo.available_evidence.map((e, i) => (
                        <li key={i}>• {e}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-slate-400">No verifying company details supplied.</p>
                  )}
                </div>

                {compInfo.missing_information?.length > 0 && (
                  <div>
                    <div className="mb-1 font-semibold text-amber-300">Missing Information</div>
                    <ul className="space-y-1 text-slate-300">
                      {compInfo.missing_information.map((m, i) => (
                        <li key={i}>• {m}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {compInfo.verification_limitations?.length > 0 && (
                  <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3 text-[11px] text-slate-400">
                    <div className="mb-1 font-semibold text-slate-300">Verification Limitations</div>
                    {compInfo.verification_limitations.map((l, i) => (
                      <p key={i}>• {l}</p>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

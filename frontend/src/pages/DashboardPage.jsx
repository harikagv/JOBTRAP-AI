import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Briefcase,
  CheckCircle2,
  FileBarChart2,
  Link2,
  MailSearch,
  ShieldAlert,
} from 'lucide-react'
import {
  Area,
  AreaChart,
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
import { RiskBadge } from '../components/RiskBadge'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api } from '../services/api'

const EMPTY_CHART_MSG = 'Run your first job, email, or URL analysis to populate live analytics.'

export function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    async function loadStats() {
      try {
        const res = await api.get('/api/dashboard/stats')
        if (active) setStats(res.data)
      } catch (err) {
        if (active) setError(err.response?.data?.detail || 'Failed to load dashboard analytics.')
      } finally {
        if (active) setLoading(false)
      }
    }
    loadStats()
    return () => {
      active = false
    }
  }, [])

  const kpis = stats?.kpis || {
    total_analyzed: 0,
    potentially_suspicious: 0,
    low_risk_opportunities: 0,
    high_risk_opportunities: 0,
    medium_risk_count: 0,
    high_risk_count: 0,
    very_high_risk_count: 0,
  }

  const hasData = kpis.total_analyzed > 0
  const riskComparisonData = [
    { level: 'Low', count: kpis.low_risk_opportunities, fill: '#10B981' },
    { level: 'Medium', count: kpis.medium_risk_count, fill: '#F59E0B' },
    { level: 'High', count: kpis.high_risk_count, fill: '#F97316' },
    { level: 'Very High', count: kpis.very_high_risk_count, fill: '#EF4444' },
  ]

  return (
    <DashboardLayout
      title="Security Command Dashboard"
      subtitle="Live fraud risk analytics across your saved recruitment checks"
    >
      {loading ? (
        <div className="flex h-64 items-center justify-center">
          <div className="h-9 w-9 animate-spin rounded-full border-2 border-cyan-400 border-t-transparent" />
        </div>
      ) : error ? (
        <div className="glass-card border-rose-500/30 p-6 text-sm text-rose-300">{error}</div>
      ) : (
        <div className="space-y-6">
          {/* Quick Actions */}
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-2.5">
              <Link to="/analyze-job" className="cyber-btn-primary">
                <Briefcase className="h-4 w-4" />
                Analyze Job / Internship
              </Link>
              <Link to="/email-analysis" className="cyber-btn-secondary">
                <MailSearch className="h-4 w-4" />
                Analyze Email
              </Link>
              <Link to="/url-scanner" className="cyber-btn-secondary">
                <Link2 className="h-4 w-4" />
                Scan URL
              </Link>
            </div>
          </div>

          {/* KPI Grid */}
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className="glass-card p-5">
              <div className="flex items-center justify-between text-xs font-medium text-slate-400">
                <span>Total Opportunities Analyzed</span>
                <Activity className="h-4 w-4 text-cyan-400" />
              </div>
              <div className="mt-3 font-mono text-3xl font-extrabold text-white">{kpis.total_analyzed}</div>
              <p className="mt-1 text-xs text-slate-500">All jobs, internships, emails, URLs &amp; companies</p>
            </div>

            <div className="glass-card p-5">
              <div className="flex items-center justify-between text-xs font-medium text-slate-400">
                <span>Potentially Suspicious</span>
                <AlertTriangle className="h-4 w-4 text-amber-400" />
              </div>
              <div className="mt-3 font-mono text-3xl font-extrabold text-amber-300">
                {kpis.potentially_suspicious}
              </div>
              <p className="mt-1 text-xs text-slate-500">Medium, High &amp; Very High risk records</p>
            </div>

            <div className="glass-card p-5">
              <div className="flex items-center justify-between text-xs font-medium text-slate-400">
                <span>Low-Risk Opportunities</span>
                <CheckCircle2 className="h-4 w-4 text-emerald-400" />
              </div>
              <div className="mt-3 font-mono text-3xl font-extrabold text-emerald-300">
                {kpis.low_risk_opportunities}
              </div>
              <p className="mt-1 text-xs text-slate-500">Score 0–29 with minimal fraud signals</p>
            </div>

            <div className="glass-card p-5">
              <div className="flex items-center justify-between text-xs font-medium text-slate-400">
                <span>High-Risk Opportunities</span>
                <ShieldAlert className="h-4 w-4 text-rose-400" />
              </div>
              <div className="mt-3 font-mono text-3xl font-extrabold text-rose-400">
                {kpis.high_risk_opportunities}
              </div>
              <p className="mt-1 text-xs text-slate-500">Score 60–100 flagged for critical review</p>
            </div>
          </div>

          {!hasData ? (
            <div className="glass-card flex flex-col items-center justify-center p-12 text-center">
              <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-500/15 text-cyan-300">
                <FileBarChart2 className="h-7 w-7" />
              </div>
              <h2 className="text-lg font-bold text-white">No Analyses Recorded Yet</h2>
              <p className="mt-2 max-w-md text-sm text-slate-400">
                {EMPTY_CHART_MSG} You can load any built-in synthetic test case in the Job, Email, or URL scanner to see real-time AI reports and charts.
              </p>
              <Link to="/analyze-job" className="cyber-btn-primary mt-6">
                Run Your First Analysis
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          ) : (
            <>
              {/* Charts Row 1 */}
              <div className="grid gap-6 lg:grid-cols-2">
                <div className="glass-card p-5">
                  <h3 className="mb-4 text-sm font-semibold text-white">Risk Distribution</h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={stats.risk_distribution.filter((d) => d.value > 0)}
                          dataKey="value"
                          nameKey="name"
                          cx="50%"
                          cy="50%"
                          innerRadius={55}
                          outerRadius={88}
                          paddingAngle={3}
                        >
                          {stats.risk_distribution
                            .filter((d) => d.value > 0)
                            .map((entry, idx) => (
                              <Cell key={idx} fill={entry.color} />
                            ))}
                        </Pie>
                        <Tooltip
                          contentStyle={{
                            backgroundColor: '#0F172A',
                            borderColor: '#334155',
                            borderRadius: '12px',
                            color: '#F8FAFC',
                          }}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-2 flex flex-wrap justify-center gap-4 text-xs">
                    {stats.risk_distribution.map((d) => (
                      <span key={d.name} className="flex items-center gap-1.5 text-slate-300">
                        <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: d.color }} />
                        {d.name}: <strong className="font-mono">{d.value}</strong>
                      </span>
                    ))}
                  </div>
                </div>

                <div className="glass-card p-5">
                  <h3 className="mb-4 text-sm font-semibold text-white">Analysis Activity Timeline</h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={stats.activity_series}>
                        <defs>
                          <linearGradient id="gradTotal" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#06B6D4" stopOpacity={0.45} />
                            <stop offset="95%" stopColor="#06B6D4" stopOpacity={0} />
                          </linearGradient>
                          <linearGradient id="gradSusp" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#F43F5E" stopOpacity={0.45} />
                            <stop offset="95%" stopColor="#F43F5E" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                        <XAxis dataKey="date" stroke="#64748B" fontSize={11} />
                        <YAxis stroke="#64748B" fontSize={11} allowDecimals={false} />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: '#0F172A',
                            borderColor: '#334155',
                            borderRadius: '12px',
                            color: '#F8FAFC',
                          }}
                        />
                        <Area type="monotone" dataKey="total" name="Total Scans" stroke="#06B6D4" fill="url(#gradTotal)" />
                        <Area type="monotone" dataKey="suspicious" name="Suspicious" stroke="#F43F5E" fill="url(#gradSusp)" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </div>

              {/* Charts Row 2 */}
              <div className="grid gap-6 lg:grid-cols-2">
                <div className="glass-card p-5">
                  <h3 className="mb-4 text-sm font-semibold text-white">Risk Severity Comparison</h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={riskComparisonData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                        <XAxis dataKey="level" stroke="#64748B" fontSize={12} />
                        <YAxis stroke="#64748B" fontSize={11} allowDecimals={false} />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: '#0F172A',
                            borderColor: '#334155',
                            borderRadius: '12px',
                            color: '#F8FAFC',
                          }}
                        />
                        <Bar dataKey="count" name="Analyses" radius={[8, 8, 0, 0]}>
                          {riskComparisonData.map((entry, idx) => (
                            <Cell key={idx} fill={entry.fill} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="glass-card p-5">
                  <h3 className="mb-4 text-sm font-semibold text-white">Top Triggered Suspicious Indicators</h3>
                  {stats.indicator_frequency?.length ? (
                    <div className="h-64">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={stats.indicator_frequency} layout="vertical" margin={{ left: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                          <XAxis type="number" stroke="#64748B" fontSize={11} allowDecimals={false} />
                          <YAxis
                            type="category"
                            dataKey="indicator"
                            stroke="#94A3B8"
                            fontSize={10}
                            width={165}
                            tickFormatter={(v) => (v.length > 26 ? `${v.slice(0, 24)}...` : v)}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: '#0F172A',
                              borderColor: '#334155',
                              borderRadius: '12px',
                              color: '#F8FAFC',
                            }}
                          />
                          <Bar dataKey="count" name="Occurrences" fill="#6366F1" radius={[0, 6, 6, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="flex h-64 items-center justify-center text-xs text-slate-400">
                      No suspicious indicators triggered in your saved analyses yet.
                    </div>
                  )}
                </div>
              </div>

              {/* Recent Analysis History */}
              <div className="glass-card p-5">
                <div className="mb-4 flex items-center justify-between">
                  <h3 className="text-sm font-semibold text-white">Recent Analysis History</h3>
                  <Link to="/history" className="text-xs font-semibold text-cyan-400 hover:text-cyan-300">
                    View All History →
                  </Link>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-800 text-slate-400">
                        <th className="pb-3 font-semibold">ID</th>
                        <th className="pb-3 font-semibold">Module</th>
                        <th className="pb-3 font-semibold">Title / Target</th>
                        <th className="pb-3 font-semibold">Score</th>
                        <th className="pb-3 font-semibold">Risk Category</th>
                        <th className="pb-3 text-right font-semibold">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {stats.recent_history.map((item) => (
                        <tr key={item.analysis_id} className="hover:bg-slate-900/40">
                          <td className="py-3 font-mono text-cyan-300">{item.analysis_id}</td>
                          <td className="py-3 uppercase text-slate-300">{item.analysis_type}</td>
                          <td className="py-3 font-medium text-white">
                            <div>{item.title}</div>
                            <div className="text-[11px] text-slate-400">{item.company_name}</div>
                          </td>
                          <td className="py-3 font-mono font-bold text-white">{item.overall_risk_score}/100</td>
                          <td className="py-3">
                            <RiskBadge category={item.risk_category} />
                          </td>
                          <td className="py-3 text-right">
                            <Link
                              to={`/reports/${item.analysis_id}`}
                              className="font-semibold text-cyan-400 hover:text-cyan-300"
                            >
                              View Report
                            </Link>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </DashboardLayout>
  )
}

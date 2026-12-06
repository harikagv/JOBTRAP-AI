import React, { useEffect, useState } from 'react'
import { Cpu, Database, ShieldCheck, UserCheck } from 'lucide-react'
import { useAuth } from '../hooks/useAuth'
import { DashboardLayout } from '../layouts/DashboardLayout'
import { api } from '../services/api'

export function SettingsPage() {
  const { user } = useAuth()
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    async function loadStatus() {
      try {
        const res = await api.get('/api/system/status')
        if (active) setStatus(res.data)
      } catch {
        // ignore
      } finally {
        if (active) setLoading(false)
      }
    }
    loadStatus()
    return () => {
      active = false
    }
  }, [])

  return (
    <DashboardLayout
      title="Platform Settings & System Diagnostics"
      subtitle="Account details, database connection mode, and ML engine status"
    >
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="glass-card p-6">
          <div className="mb-4 flex items-center gap-2 text-sm font-bold text-white">
            <UserCheck className="h-4 w-4 text-cyan-400" />
            Authenticated User Profile
          </div>
          <dl className="space-y-3 text-xs">
            <div className="flex justify-between border-b border-slate-800/80 pb-2">
              <dt className="text-slate-400">User ID</dt>
              <dd className="font-mono text-cyan-300">{user?.user_id}</dd>
            </div>
            <div className="flex justify-between border-b border-slate-800/80 pb-2">
              <dt className="text-slate-400">Full Name</dt>
              <dd className="font-semibold text-white">{user?.full_name}</dd>
            </div>
            <div className="flex justify-between border-b border-slate-800/80 pb-2">
              <dt className="text-slate-400">Email</dt>
              <dd className="font-mono text-slate-200">{user?.email}</dd>
            </div>
            <div className="flex justify-between border-b border-slate-800/80 pb-2">
              <dt className="text-slate-400">Role</dt>
              <dd className="uppercase text-indigo-300">{user?.role}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-400">Institution</dt>
              <dd className="text-slate-200">{user?.institution || 'Not specified'}</dd>
            </div>
          </dl>
        </div>

        <div className="glass-card p-6">
          <div className="mb-4 flex items-center gap-2 text-sm font-bold text-white">
            <Database className="h-4 w-4 text-indigo-400" />
            Database &amp; Storage Status
          </div>
          {loading ? (
            <p className="text-xs text-slate-400">Checking backend subsystems...</p>
          ) : (
            <div className="space-y-3 text-xs">
              <div className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                <span className="text-slate-400">Active Mode</span>
                <span className="rounded-full border border-cyan-500/30 bg-cyan-500/15 px-2.5 py-0.5 font-mono font-semibold text-cyan-300">
                  {status?.database?.mode || 'unknown'}
                </span>
              </div>
              <p className="leading-relaxed text-slate-300">{status?.database?.note}</p>
            </div>
          )}
        </div>

        <div className="glass-card p-6 lg:col-span-2">
          <div className="mb-4 flex items-center gap-2 text-sm font-bold text-white">
            <Cpu className="h-4 w-4 text-emerald-400" />
            AI / Machine Learning Engine Status
          </div>
          {!loading && status?.ml_engine && (
            <div className="space-y-4 text-xs">
              <div className="grid gap-4 sm:grid-cols-3">
                <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
                  <div className="text-slate-400">Models Loaded</div>
                  <div className="mt-1 font-semibold text-white">
                    {status.ml_engine.models_loaded ? 'Yes (TF-IDF + RF + XGBoost)' : 'Rule-Based Fallback'}
                  </div>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
                  <div className="text-slate-400">Training Dataset</div>
                  <div className="mt-1 font-semibold text-cyan-300">{status.ml_engine.dataset_source}</div>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5">
                  <div className="text-slate-400">Sentence Transformers</div>
                  <div className="mt-1 font-semibold text-slate-200">
                    {status.ml_engine.sentence_transformers_enabled ? 'Enabled' : 'Disabled (Optional)'}
                  </div>
                </div>
              </div>

              {status.ml_engine.metadata?.disclaimer && (
                <div className="flex items-start gap-2 rounded-xl border border-amber-500/25 bg-amber-500/10 p-3 text-amber-200">
                  <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0" />
                  <span>{status.ml_engine.metadata.disclaimer}</span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}

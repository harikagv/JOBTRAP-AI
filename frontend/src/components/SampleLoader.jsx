import React, { useEffect, useState } from 'react'
import { Sparkles } from 'lucide-react'
import { api } from '../services/api'

export function SampleLoader({ modules = ['job'], onSelect }) {
  const [samples, setSamples] = useState([])

  useEffect(() => {
    let active = true
    async function fetchSamples() {
      try {
        const res = await api.get('/api/samples')
        if (active) {
          const all = res.data?.samples || []
          setSamples(all.filter((s) => modules.includes(s.module)))
        }
      } catch {
        // Ignore if samples fail to fetch
      }
    }
    fetchSamples()
    return () => {
      active = false
    }
  }, [modules.join(',')])

  if (!samples.length) return null

  return (
    <div className="glass-card border-indigo-500/25 p-4">
      <div className="mb-2.5 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-cyan-300">
        <Sparkles className="h-3.5 w-3.5" />
        Synthetic Demonstration Test Cases
      </div>
      <div className="flex flex-wrap gap-2">
        {samples.map((sample) => (
          <button
            key={sample.id}
            type="button"
            onClick={() => onSelect(sample)}
            className="rounded-lg border border-slate-700/80 bg-slate-950/80 px-3 py-1.5 text-left text-xs font-medium text-slate-200 transition hover:border-cyan-400/60 hover:bg-slate-900 hover:text-cyan-200"
          >
            <span>{sample.label}</span>
            <span className="ml-2 rounded bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-400">
              {sample.risk_expectation}
            </span>
          </button>
        ))}
      </div>
    </div>
  )
}

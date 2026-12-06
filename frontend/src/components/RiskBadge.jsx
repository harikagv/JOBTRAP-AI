import React from 'react'

const RISK_STYLES = {
  'LOW RISK': {
    badge: 'border-emerald-500/30 bg-emerald-500/15 text-emerald-300',
    ring: '#10B981',
    bar: 'from-emerald-500 to-teal-400',
    glow: 'shadow-emerald-500/20',
  },
  'MEDIUM RISK': {
    badge: 'border-amber-500/30 bg-amber-500/15 text-amber-300',
    ring: '#F59E0B',
    bar: 'from-amber-500 to-yellow-400',
    glow: 'shadow-amber-500/20',
  },
  'HIGH RISK': {
    badge: 'border-orange-500/30 bg-orange-500/15 text-orange-300',
    ring: '#F97316',
    bar: 'from-orange-500 to-amber-500',
    glow: 'shadow-orange-500/20',
  },
  'VERY HIGH RISK': {
    badge: 'border-rose-500/30 bg-rose-500/15 text-rose-300',
    ring: '#EF4444',
    bar: 'from-rose-600 to-pink-500',
    glow: 'shadow-rose-500/20',
  },
}

export function RiskBadge({ category }) {
  const style = RISK_STYLES[category] || RISK_STYLES['MEDIUM RISK']
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold tracking-wide ${style.badge}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {category}
    </span>
  )
}

export function RiskScoreGauge({ score = 0, category = 'LOW RISK' }) {
  const style = RISK_STYLES[category] || RISK_STYLES['MEDIUM RISK']
  const clamped = Math.max(0, Math.min(100, Number(score) || 0))
  const radius = 54
  const circumference = 2 * Math.PI * radius
  const dashOffset = circumference - (clamped / 100) * circumference

  return (
    <div className="relative flex flex-col items-center justify-center">
      <svg className="h-36 w-36 -rotate-90 transform" viewBox="0 0 128 128">
        <circle
          cx="64"
          cy="64"
          r={radius}
          stroke="rgba(148, 163, 184, 0.14)"
          strokeWidth="10"
          fill="transparent"
        />
        <circle
          cx="64"
          cy="64"
          r={radius}
          stroke={style.ring}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={dashOffset}
          fill="transparent"
          className="transition-all duration-700 ease-out"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-3xl font-extrabold text-white">{clamped}</span>
        <span className="text-[11px] font-medium uppercase tracking-wider text-slate-400">Risk / 100</span>
      </div>
    </div>
  )
}

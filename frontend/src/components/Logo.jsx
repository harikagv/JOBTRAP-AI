import React from 'react'
import { ShieldAlert } from 'lucide-react'

export function Logo({ size = 'md', showTagline = false }) {
  const iconSizes = {
    sm: 'h-8 w-8 rounded-lg',
    md: 'h-10 w-10 rounded-xl',
    lg: 'h-12 w-12 rounded-2xl',
  }
  const textSizes = {
    sm: 'text-base',
    md: 'text-lg',
    lg: 'text-2xl',
  }

  return (
    <div className="flex items-center gap-3">
      <div
        className={`${iconSizes[size]} relative flex items-center justify-center bg-gradient-to-br from-indigo-500 via-blue-500 to-cyan-400 p-[1px] shadow-lg shadow-cyan-500/20`}
      >
        <div className="flex h-full w-full items-center justify-center rounded-[inherit] bg-slate-950/90">
          <ShieldAlert className="h-5 w-5 text-cyan-400" />
        </div>
      </div>
      <div>
        <div className={`font-extrabold tracking-tight text-white ${textSizes[size]}`}>
          JOBTRAP <span className="bg-gradient-to-r from-indigo-400 via-blue-400 to-cyan-300 bg-clip-text text-transparent">AI</span>
        </div>
        {showTagline && (
          <p className="text-[11px] font-medium text-slate-400">Detect Fake Jobs Before They Trap You.</p>
        )}
      </div>
    </div>
  )
}

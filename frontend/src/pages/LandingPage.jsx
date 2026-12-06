import React from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  BrainCircuit,
  Building2,
  CheckCircle2,
  FileText,
  GraduationCap,
  Link2,
  MailWarning,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from 'lucide-react'
import { Logo } from '../components/Logo'
import { useAuth } from '../hooks/useAuth'

const PIPELINE_STEPS = [
  {
    step: '01',
    title: 'Submit Opportunity',
    desc: 'Paste a job post, internship ad, recruitment email, company website, or application URL.',
    icon: FileText,
  },
  {
    step: '02',
    title: 'NLP & ML Classification',
    desc: 'TF-IDF feature extraction runs through Random Forest & XGBoost models alongside rule analysis.',
    icon: BrainCircuit,
  },
  {
    step: '03',
    title: 'URL & Domain Verification',
    desc: 'Static lexical URL inspection checks HTTPS, shorteners, IP hosts, and brand lookalikes safely.',
    icon: Link2,
  },
  {
    step: '04',
    title: 'Explainable Risk Report',
    desc: 'Receive a 0–100 risk score, exact suspicious indicators, safety advice, and a downloadable PDF.',
    icon: ShieldCheck,
  },
]

const FEATURES = [
  {
    icon: ShieldAlert,
    title: 'Job & Internship Scam Detection',
    desc: 'Spots advance registration fees, fake certificates, unrealistic stipends, and no-interview bait traps.',
  },
  {
    icon: MailWarning,
    title: 'Recruitment Email Analyzer',
    desc: 'Paste or upload .eml/.txt emails to highlight coercive deadlines, PII harvesting, and spoofed senders.',
  },
  {
    icon: Link2,
    title: 'Zero-Execution URL Scanner',
    desc: 'Safely inspects domain structure, punycode, shorteners, and typosquatting without visiting risky sites.',
  },
  {
    icon: Building2,
    title: 'Company Consistency Check',
    desc: 'Compares recruiter emails against corporate domains and flags free webmail impersonation.',
  },
  {
    icon: BrainCircuit,
    title: 'Explainable AI Scoring',
    desc: 'Never a black box—every risk point maps to a human-readable explanation and concrete matched phrase.',
  },
  {
    icon: FileText,
    title: 'Downloadable PDF Reports',
    desc: 'Export structured cybersecurity audit reports for college placement departments or personal records.',
  },
]

export function LandingPage() {
  const { isAuthenticated } = useAuth()

  return (
    <div className="min-h-screen bg-[#040711] text-slate-100">
      {/* Navbar */}
      <header className="sticky top-0 z-40 border-b border-slate-800/70 bg-[#040711]/80 backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6">
          <Logo size="md" />
          <div className="flex items-center gap-3">
            {isAuthenticated ? (
              <Link to="/dashboard" className="cyber-btn-primary">
                Open Dashboard
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="cyber-btn-secondary">
                  Sign In
                </Link>
                <Link to="/register" className="cyber-btn-primary">
                  Get Started
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden px-4 pb-20 pt-16 sm:px-6 lg:pt-24">
        <div className="mx-auto max-w-7xl">
          <div className="grid items-center gap-12 lg:grid-cols-12">
            <div className="space-y-6 lg:col-span-7">
              <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3.5 py-1.5 text-xs font-semibold text-cyan-300">
                <Sparkles className="h-3.5 w-3.5" />
                Explainable AI Recruitment Cybersecurity Platform
              </div>

              <h1 className="text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl">
                Detect Fake Jobs{' '}
                <span className="bg-gradient-to-r from-indigo-400 via-blue-400 to-cyan-300 bg-clip-text text-transparent">
                  Before They Trap You.
                </span>
              </h1>

              <p className="max-w-2xl text-base leading-relaxed text-slate-300 sm:text-lg">
                JOBTRAP AI protects college students, fresh graduates, and placement cells from fraudulent job offers,
                paid internship scams, phishing emails, and deceptive career links using Machine Learning, NLP, and static URL forensics.
              </p>

              <div className="flex flex-wrap items-center gap-4 pt-2">
                <Link to={isAuthenticated ? '/dashboard' : '/register'} className="cyber-btn-primary px-6 py-3 text-base">
                  Get Started Free
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link to="/login" className="cyber-btn-secondary px-6 py-3 text-base">
                  Try Demo Workspace
                </Link>
              </div>

              <div className="flex flex-wrap gap-6 pt-4 text-xs text-slate-400">
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                  Random Forest &amp; XGBoost + TF-IDF
                </span>
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-cyan-400" />
                  Safe Static URL Inspection
                </span>
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-indigo-400" />
                  Exportable Audit PDFs
                </span>
              </div>
            </div>

            {/* Hero Cyber Preview Card */}
            <div className="lg:col-span-5">
              <div className="glass-card relative border-cyan-500/30 p-6 shadow-cyan-500/10">
                <div className="mb-4 flex items-center justify-between border-b border-slate-800 pb-3">
                  <div className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-rose-500" />
                    <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
                    <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
                    <span className="ml-2 font-mono text-xs text-slate-400">JOBTRAP-EXPLAIN-ENGINE</span>
                  </div>
                  <span className="rounded-full border border-rose-500/40 bg-rose-500/15 px-2.5 py-0.5 text-[11px] font-bold text-rose-300">
                    SCORE: 88 / 100
                  </span>
                </div>

                <div className="space-y-3 text-xs">
                  <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-3">
                    <div className="font-semibold text-white">Upfront Fee / Deposit Request</div>
                    <p className="mt-1 font-mono text-rose-300">
                      "Pay a refundable security deposit of Rs. 2,499 via UPI..."
                    </p>
                    <p className="mt-1 text-slate-400">
                      Legitimate employers do not charge candidates fees to secure jobs or internships.
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-3">
                    <div className="font-semibold text-white">Recruiter Free Webmail Mismatch</div>
                    <p className="mt-1 font-mono text-amber-300">hr.globalapex24@gmail.com</p>
                    <p className="mt-1 text-slate-400">
                      Corporate HR correspondence should originate from a verified company domain.
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-3">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-white">URL Shortener Detected</span>
                      <span className="font-mono text-orange-300">bit.ly</span>
                    </div>
                    <p className="mt-1 text-slate-400">
                      Obfuscates final application destination. Static inspection blocked unsafe redirects.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="border-t border-slate-800/70 bg-slate-950/40 px-4 py-16 sm:px-6">
        <div className="mx-auto max-w-7xl">
          <div className="mb-10 text-center">
            <h2 className="text-2xl font-bold text-white sm:text-3xl">How JOBTRAP AI Works</h2>
            <p className="mt-2 text-sm text-slate-400">
              A transparent, multi-layered verification pipeline built for explainability and safety.
            </p>
          </div>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {PIPELINE_STEPS.map(({ step, title, desc, icon: Icon }) => (
              <div key={step} className="glass-card-hover p-5">
                <div className="mb-4 flex items-center justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500/15 text-cyan-300">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="font-mono text-xs font-bold text-slate-500">{step}</span>
                </div>
                <h3 className="text-base font-bold text-white">{title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-slate-400">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Key Features */}
      <section className="px-4 py-16 sm:px-6">
        <div className="mx-auto max-w-7xl">
          <div className="mb-10 text-center">
            <h2 className="text-2xl font-bold text-white sm:text-3xl">Comprehensive Recruitment Defense</h2>
            <p className="mt-2 text-sm text-slate-400">
              Dedicated cybersecurity modules covering every channel scammers target.
            </p>
          </div>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="glass-card-hover p-6">
                <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500/20 to-cyan-500/20 text-cyan-300">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-bold text-white">{title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-400">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="border-t border-slate-800/70 bg-slate-950/40 px-4 py-16 sm:px-6">
        <div className="mx-auto max-w-7xl">
          <div className="glass-card grid gap-8 p-8 lg:grid-cols-3">
            <div>
              <div className="mb-3 flex items-center gap-2 text-cyan-300">
                <GraduationCap className="h-5 w-5" />
                <span className="text-sm font-bold uppercase tracking-wider">For Students &amp; Freshers</span>
              </div>
              <p className="text-sm leading-relaxed text-slate-300">
                Avoid fake paid internships, certificate mills, and WhatsApp fee traps before sharing sensitive IDs or money.
              </p>
            </div>
            <div>
              <div className="mb-3 flex items-center gap-2 text-indigo-300">
                <Building2 className="h-5 w-5" />
                <span className="text-sm font-bold uppercase tracking-wider">For Placement Cells</span>
              </div>
              <p className="text-sm leading-relaxed text-slate-300">
                Pre-screen off-campus job circulars, verify domain-email alignment, and archive PDF risk reports for campus records.
              </p>
            </div>
            <div>
              <div className="mb-3 flex items-center gap-2 text-emerald-300">
                <ShieldCheck className="h-5 w-5" />
                <span className="text-sm font-bold uppercase tracking-wider">Transparent &amp; Responsible AI</span>
              </div>
              <p className="text-sm leading-relaxed text-slate-300">
                Clearly states indicator rationale, model confidence caveats, and verification limitations rather than overclaiming certainty.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800/80 px-4 py-8 sm:px-6">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 sm:flex-row">
          <Logo size="sm" showTagline />
          <p className="text-xs text-slate-500">
            JOBTRAP AI • Explainable AI Recruitment Verification Platform • Academic Cybersecurity Project
          </p>
        </div>
      </footer>
    </div>
  )
}

import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Sparkles, Database, Code2, Shield, Layout, Zap, ArrowRight } from 'lucide-react'

const features = [
  { icon: Sparkles, title: 'Intent Extraction', desc: 'Understands your natural language prompt and pulls out structured requirements.' },
  { icon: Layout, title: 'Architecture Design', desc: 'Generates pages, entities, and user roles for your app.' },
  { icon: Database, title: 'Database Schema', desc: 'Creates full DB schema with tables, fields, and relations.' },
  { icon: Code2, title: 'API Generation', desc: 'Produces a complete REST API spec with auth and CRUD endpoints.' },
  { icon: Shield, title: 'Auth System', desc: 'JWT-based auth with role-based access control built in.' },
  { icon: Zap, title: 'UI Components', desc: 'Generates React + Tailwind pages ready to run.' },
]

export default function Home() {
  const navigate = useNavigate()

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-16">
      {/* Hero */}
      <div className="text-center mb-16">
        <div className="inline-flex items-center gap-2 bg-blue-500/10 text-blue-400 border border-blue-500/20 rounded-full px-4 py-1.5 text-sm font-medium mb-6">
          <Sparkles size={14} />
          AI-Powered Software Compiler
        </div>
        <h1 className="text-5xl font-bold text-white mb-4 leading-tight">
          Natural Language → <br />
          <span className="text-blue-400">Production Software.</span>
        </h1>
        <p className="text-slate-400 text-xl max-w-2xl mx-auto mb-8">
          A compiler for software. Describe your app in plain English and get validated,
          executable full-stack code — with cross-layer validation, auto-repair, and execution simulation.
        </p>
        <button
          onClick={() => navigate('/generate')}
          className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold px-8 py-3.5 rounded-xl transition-all text-lg shadow-lg shadow-blue-500/20"
        >
          Start Compiling
          <ArrowRight size={20} />
        </button>
      </div>

      {/* Pipeline steps */}
      <div className="mb-16">
        <h2 className="text-center text-slate-400 text-sm font-semibold uppercase tracking-widest mb-6">Compiler Pipeline</h2>
        <div className="flex flex-wrap items-center justify-center gap-2 text-sm">
          {['Prompt', 'Ambiguity', 'Intent IR', 'Assumptions', 'Architecture', 'Schemas', 'Validation', 'Repair', 'Execution Check', 'Compile'].map((step, i, arr) => (
            <React.Fragment key={step}>
              <span className={`px-3 py-1.5 rounded-lg font-medium ${
                i === 0 || i === arr.length - 1
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-300'
              }`}>
                {step}
              </span>
              {i < arr.length - 1 && <span className="text-slate-600">→</span>}
            </React.Fragment>
          ))}
        </div>
      </div>

      {/* Features grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {features.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="bg-slate-900 border border-slate-800 rounded-xl p-5 hover:border-slate-700 transition-colors">
            <div className="w-9 h-9 bg-blue-500/10 rounded-lg flex items-center justify-center mb-3">
              <Icon size={18} className="text-blue-400" />
            </div>
            <h3 className="font-semibold text-white mb-1">{title}</h3>
            <p className="text-slate-400 text-sm leading-relaxed">{desc}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

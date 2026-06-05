import React, { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Sparkles, Send, CheckCircle, Circle, Loader, XCircle,
  ChevronDown, ChevronRight, ArrowRight
} from 'lucide-react'

const STEPS = [
  { key: 'ambiguity_analysis', label: 'Analyzing Ambiguity',     desc: 'Detecting vague/conflicting requirements' },
  { key: 'intent',             label: 'Extracting Intent IR',    desc: 'Parsing structured requirements' },
  { key: 'assumptions',        label: 'Generating Assumptions',  desc: 'Documenting implicit decisions' },
  { key: 'architecture',       label: 'Designing Architecture',  desc: 'Pages, entities, roles' },
  { key: 'schema',             label: 'Building DB Schema',      desc: 'Tables, fields, relations' },
  { key: 'api',                label: 'Generating API',          desc: 'REST endpoints + CRUD' },
  { key: 'auth',               label: 'Configuring Auth',        desc: 'JWT + role permissions' },
  { key: 'database_code',      label: 'Writing ORM Models',      desc: 'SQLAlchemy + migration SQL' },
  { key: 'ui',                 label: 'Generating UI',           desc: 'React + Tailwind components' },
  { key: 'validation',         label: 'Cross-Layer Validation',  desc: 'DB ↔ API ↔ UI ↔ Auth consistency' },
  { key: 'repair',             label: 'Repairing Failures',      desc: 'Patching validation errors' },
  { key: 'revalidation',       label: 'Re-validating',           desc: 'Confirming repairs' },
  { key: 'execution_simulation', label: 'Execution Simulation',  desc: 'Verifying executability' },
]

const EXAMPLES = [
  'Build a CRM with contacts, deals pipeline, and activity feed. Roles: admin, sales rep.',
  'Create a project management tool like Trello with boards, cards, and team collaboration.',
  'Build an e-commerce admin dashboard with products, orders, customers, and analytics.',
  'Create a blog platform with posts, comments, tags, and author management.',
  'Build an HR system with employees, departments, leave requests, and payroll.',
]

function StepItem({ step, status, data, error }) {
  const [open, setOpen] = useState(false)

  const icon = {
    pending:  <Circle size={18} className="text-slate-600" />,
    running:  <Loader size={18} className="text-blue-400 animate-spin" />,
    done:     <CheckCircle size={18} className="text-green-400" />,
    error:    <XCircle size={18} className="text-red-400" />,
  }[status] ?? <Circle size={18} className="text-slate-600" />

  const hasData = data && Object.keys(data).length > 0

  return (
    <div className={`border rounded-xl overflow-hidden transition-colors ${
      status === 'done'    ? 'border-green-500/20 bg-green-500/5' :
      status === 'running' ? 'border-blue-500/30 bg-blue-500/5' :
      status === 'error'   ? 'border-red-500/20 bg-red-500/5' :
      'border-slate-800 bg-slate-900/50'
    }`}>
      <div
        className="flex items-center justify-between px-4 py-3 cursor-pointer"
        onClick={() => hasData && setOpen(o => !o)}
      >
        <div className="flex items-center gap-3">
          {icon}
          <div>
            <div className="text-sm font-medium text-white">{step.label}</div>
            <div className="text-xs text-slate-500">{error || step.desc}</div>
          </div>
        </div>
        {hasData && (
          open ? <ChevronDown size={15} className="text-slate-500" /> : <ChevronRight size={15} className="text-slate-500" />
        )}
      </div>
      {open && hasData && (
        <div className="border-t border-slate-800 px-4 py-3">
          <pre className="text-xs text-slate-300 overflow-auto max-h-64 whitespace-pre-wrap">
            {JSON.stringify(data, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}

export default function Generate() {
  const navigate = useNavigate()
  const [prompt, setPrompt] = useState('')
  const [running, setRunning] = useState(false)
  const [stepStatus, setStepStatus] = useState({})
  const [stepData, setStepData] = useState({})
  const [stepError, setStepError] = useState({})
  const [projectId, setProjectId] = useState(null)
  const [appName, setAppName] = useState('')
  const [summary, setSummary] = useState(null)
  const abortRef = useRef(null)

  const reset = () => {
    setStepStatus({})
    setStepData({})
    setStepError({})
    setProjectId(null)
    setAppName('')
    setSummary(null)
  }

  const handleGenerate = async () => {
    if (!prompt.trim() || running) return
    reset()
    setRunning(true)

    const controller = new AbortController()
    abortRef.current = controller

    try {
      const res = await fetch('/api/generate/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt }),
        signal: controller.signal,
      })

      if (!res.ok) throw new Error(`Server error: ${res.status}`)

      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop()

        for (const line of lines) {
          if (!line.trim()) continue
          try {
            const event = JSON.parse(line)
            if (event.step === 'complete') {
              setProjectId(event.project_id)
              setAppName(event.app_name)
              setSummary(event.summary)
            } else {
              setStepStatus(s => ({ ...s, [event.step]: event.status }))
              if (event.data) setStepData(s => ({ ...s, [event.step]: event.data }))
              if (event.status === 'error') setStepError(s => ({ ...s, [event.step]: event.data?.error }))
            }
          } catch { /* skip malformed lines */ }
        }
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        console.error('Generation failed:', err)
      }
    } finally {
      setRunning(false)
    }
  }

  const handleDownload = () => {
    window.open(`/api/projects/${projectId}/download`, '_blank')
  }

  const allDone = STEPS.every(s => stepStatus[s.key] === 'done')

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-1">Compile Application</h1>
        <p className="text-slate-400">Describe your app and watch the compiler pipeline validate, repair, and verify every layer.</p>
      </div>

      {/* Prompt area */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 mb-4">
        <textarea
          value={prompt}
          onChange={e => setPrompt(e.target.value)}
          disabled={running}
          placeholder="Describe your app... e.g. Build a project management tool with tasks, boards, team members and roles: admin, member"
          rows={4}
          className="w-full bg-transparent text-white placeholder-slate-500 text-sm resize-none focus:outline-none leading-relaxed"
          onKeyDown={e => {
            if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleGenerate()
          }}
        />
        <div className="flex items-center justify-between mt-2 pt-3 border-t border-slate-800">
          <span className="text-xs text-slate-600">Ctrl+Enter to generate</span>
          <button
            onClick={handleGenerate}
            disabled={running || !prompt.trim()}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-semibold px-5 py-2 rounded-lg transition-colors"
          >
            {running ? <Loader size={15} className="animate-spin" /> : <Sparkles size={15} />}
            {running ? 'Compiling...' : 'Compile'}
          </button>
        </div>
      </div>

      {/* Example prompts */}
      {!running && !projectId && (
        <div className="mb-8">
          <p className="text-xs text-slate-500 mb-2 font-medium uppercase tracking-wide">Try an example</p>
          <div className="flex flex-col gap-2">
            {EXAMPLES.map((ex, i) => (
              <button
                key={i}
                onClick={() => setPrompt(ex)}
                className="text-left text-sm text-slate-400 hover:text-white bg-slate-900/50 hover:bg-slate-800 border border-slate-800 hover:border-slate-700 rounded-lg px-3 py-2 transition-all"
              >
                {ex}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Steps */}
      {(running || Object.keys(stepStatus).length > 0) && (
        <div className="space-y-2 mb-6">
          {STEPS.map(step => (
            <StepItem
              key={step.key}
              step={step}
              status={stepStatus[step.key] || 'pending'}
              data={stepData[step.key]}
              error={stepError[step.key]}
            />
          ))}
        </div>
      )}

      {/* Success panel */}
      {allDone && projectId && summary && (
        <div className="bg-gradient-to-br from-green-900/30 to-emerald-900/20 border border-green-500/30 rounded-2xl p-6">
          <div className="flex items-start justify-between mb-4">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <CheckCircle size={20} className="text-green-400" />
                <h2 className="text-lg font-bold text-white">{appName} is ready!</h2>
              </div>
              <p className="text-slate-400 text-sm">Your full-stack app has been generated.</p>
            </div>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-5">
            {[
              { label: 'Pages', value: summary.pages?.length ?? 0 },
              { label: 'Entities', value: summary.entities?.length ?? 0 },
              { label: 'Endpoints', value: summary.endpoints ?? 0 },
              { label: 'Components', value: summary.components ?? 0 },
            ].map(({ label, value }) => (
              <div key={label} className="bg-slate-900/60 rounded-lg p-3 text-center">
                <div className="text-2xl font-bold text-white">{value}</div>
                <div className="text-xs text-slate-400 mt-0.5">{label}</div>
              </div>
            ))}
          </div>
          <div className="grid grid-cols-2 gap-3 mb-5">
            <div className={`border rounded-lg p-3 ${summary.validation_passed ? 'border-green-500/30 bg-green-500/10' : 'border-red-500/30 bg-red-500/10'}`}>
              <div className="text-sm text-slate-400">Validation</div>
              <div className={`text-lg font-bold ${summary.validation_passed ? 'text-green-400' : 'text-red-400'}`}>
                {summary.validation_passed ? 'Passed' : 'Failed'}
              </div>
            </div>
            <div className={`border rounded-lg p-3 ${summary.execution_passed ? 'border-green-500/30 bg-green-500/10' : 'border-yellow-500/30 bg-yellow-500/10'}`}>
              <div className="text-sm text-slate-400">Execution</div>
              <div className={`text-lg font-bold ${summary.execution_passed ? 'text-green-400' : 'text-yellow-400'}`}>
                {summary.execution_passed ? 'Executable' : 'Warnings'}
              </div>
            </div>
          </div>
          {summary.assumptions_made > 0 && (
            <div className="bg-yellow-900/20 border border-yellow-500/30 rounded-lg p-3 mb-5">
              <div className="text-sm text-yellow-400">
                ⚠️ Made {summary.assumptions_made} assumptions due to ambiguity (score: {(summary.ambiguity_score * 100).toFixed(0)}%)
              </div>
            </div>
          )}
          <div className="flex gap-3">
            <button
              onClick={handleDownload}
              className="flex items-center gap-2 bg-green-600 hover:bg-green-500 text-white font-semibold px-5 py-2.5 rounded-lg transition-colors text-sm"
            >
              Download ZIP
            </button>
            <button
              onClick={() => navigate(`/projects/${projectId}`)}
              className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-white font-semibold px-5 py-2.5 rounded-lg transition-colors text-sm"
            >
              View Details
              <ArrowRight size={15} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

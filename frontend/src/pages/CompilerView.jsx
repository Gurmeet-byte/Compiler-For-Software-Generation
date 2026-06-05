import React, { useState } from 'react'
import { useParams } from 'react-router-dom'
import axios from 'axios'
import {
  ArrowRight, CheckCircle, XCircle, Loader, ChevronDown, ChevronRight,
  FileText, Layers, Database, Code2, Shield, Box, Layout as LayoutIcon, Sparkles
} from 'lucide-react'

const PIPELINE_STAGES = [
  { key: 'prompt', label: 'Natural Language Prompt', icon: FileText, color: 'text-slate-400' },
  { key: 'ambiguity', label: 'Ambiguity Detection', icon: Sparkles, color: 'text-purple-400' },
  { key: 'intent', label: 'Intent IR', icon: Sparkles, color: 'text-blue-400' },
  { key: 'assumptions', label: 'Assumptions', icon: Sparkles, color: 'text-orange-400' },
  { key: 'architecture', label: 'Architecture', icon: Layers, color: 'text-green-400' },
  { key: 'schema', label: 'Database Schema', icon: Database, color: 'text-purple-400' },
  { key: 'api', label: 'API Generation', icon: Code2, color: 'text-blue-400' },
  { key: 'auth', label: 'Auth Config', icon: Shield, color: 'text-orange-400' },
  { key: 'database_code', label: 'ORM Models', icon: Box, color: 'text-green-400' },
  { key: 'ui', label: 'UI Components', icon: LayoutIcon, color: 'text-blue-400' },
  { key: 'validation', label: 'Validation', icon: CheckCircle, color: 'text-green-400' },
  { key: 'repair', label: 'Repair (if needed)', icon: CheckCircle, color: 'text-orange-400' },
  { key: 'execution', label: 'Execution Simulation', icon: CheckCircle, color: 'text-purple-400' },
]

function StageCard({ stage, data, expanded, onToggle }) {
  const Icon = stage.icon
  const hasData = data && Object.keys(data).length > 0

  return (
    <div className={`border rounded-xl overflow-hidden transition-all ${
      hasData 
        ? 'border-slate-700 bg-slate-900/50' 
        : 'border-slate-800 bg-slate-900/20'
    }`}>
      <button
        onClick={() => hasData && onToggle()}
        disabled={!hasData}
        className="w-full flex items-center justify-between px-5 py-4 hover:bg-slate-800/30 transition-colors disabled:cursor-default"
      >
        <div className="flex items-center gap-3">
          <Icon size={20} className={stage.color} />
          <span className="font-medium text-white">{stage.label}</span>
        </div>
        <div className="flex items-center gap-2">
          {hasData ? (
            <>
              <CheckCircle size={16} className="text-green-400" />
              {expanded ? (
                <ChevronDown size={16} className="text-slate-500" />
              ) : (
                <ChevronRight size={16} className="text-slate-500" />
              )}
            </>
          ) : (
            <div className="w-4 h-4 rounded-full border-2 border-slate-700" />
          )}
        </div>
      </button>
      
      {expanded && hasData && (
        <div className="border-t border-slate-800 px-5 py-4">
          <pre className="text-xs text-slate-300 whitespace-pre-wrap overflow-auto max-h-96 bg-slate-950 rounded-lg p-4">
            {JSON.stringify(data, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}

export default function CompilerView() {
  const { id } = useParams()
  const [project, setProject] = useState(null)
  const [loading, setLoading] = useState(false)
  const [expandedStages, setExpandedStages] = useState({})

  React.useEffect(() => {
    if (id) {
      setLoading(true)
      axios.get(`/api/projects/${id}`)
        .then(res => setProject(res.data))
        .catch(err => console.error(err))
        .finally(() => setLoading(false))
    }
  }, [id])

  const toggleStage = (key) => {
    setExpandedStages(prev => ({ ...prev, [key]: !prev[key] }))
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-500">
        <Loader size={24} className="animate-spin mr-2" />
        Loading compiler view...
      </div>
    )
  }

  if (!project) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-400">
        Project not found
      </div>
    )
  }

  // Map project data to stages
  const stageData = {
    prompt: { prompt: project.intent?.description || 'N/A' },
    ambiguity: project.ambiguity_analysis,
    intent: project.intent,
    assumptions: project.assumptions,
    architecture: project.architecture,
    schema: project.schema,
    api: project.api,
    auth: project.auth,
    database_code: project.database_code,
    ui: project.ui,
    validation: project.validation_report,
    repair: project.repair_report,
    execution: project.execution_report,
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-1">Compiler Pipeline View</h1>
        <p className="text-slate-400">Inspect each stage of the compilation process</p>
      </div>

      {/* Visual Pipeline Flow */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 mb-8">
        <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Pipeline Flow</h2>
        <div className="flex flex-wrap items-center gap-2">
          {PIPELINE_STAGES.map((stage, i) => (
            <React.Fragment key={stage.key}>
              <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                stageData[stage.key]
                  ? 'bg-slate-800 text-white border border-slate-700'
                  : 'bg-slate-900 text-slate-600 border border-slate-800'
              }`}>
                <stage.icon size={14} className={stage.color} />
                {stage.label}
              </div>
              {i < PIPELINE_STAGES.length - 1 && (
                <ArrowRight size={14} className="text-slate-700" />
              )}
            </React.Fragment>
          ))}
        </div>
      </div>

      {/* Stage Cards */}
      <div className="space-y-3">
        {PIPELINE_STAGES.map(stage => (
          <StageCard
            key={stage.key}
            stage={stage}
            data={stageData[stage.key]}
            expanded={expandedStages[stage.key]}
            onToggle={() => toggleStage(stage.key)}
          />
        ))}
      </div>
    </div>
  )
}

import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import axios from 'axios'
import {
  ArrowLeft, Download, Layout, Database, Code2, Shield, Layers,
  ChevronDown, ChevronRight, FileCode, GitBranch
} from 'lucide-react'

function Section({ icon: Icon, title, children, defaultOpen = false }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-center justify-between px-5 py-4 hover:bg-slate-800/50 transition-colors"
      >
        <div className="flex items-center gap-3">
          <Icon size={18} className="text-blue-400" />
          <span className="font-semibold text-white">{title}</span>
        </div>
        {open ? <ChevronDown size={16} className="text-slate-500" /> : <ChevronRight size={16} className="text-slate-500" />}
      </button>
      {open && (
        <div className="border-t border-slate-800 p-5">
          {children}
        </div>
      )}
    </div>
  )
}

function Tag({ children, color = 'blue' }) {
  const colors = {
    blue: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    green: 'bg-green-500/10 text-green-400 border-green-500/20',
    purple: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
    orange: 'bg-orange-500/10 text-orange-400 border-orange-500/20',
  }
  return (
    <span className={`text-xs border px-2.5 py-1 rounded-full ${colors[color]}`}>
      {children}
    </span>
  )
}

function CodeBlock({ code }) {
  return (
    <pre className="bg-slate-950 rounded-lg p-4 text-xs text-slate-300 overflow-auto max-h-80 whitespace-pre-wrap leading-relaxed">
      {code}
    </pre>
  )
}

export default function ProjectDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [project, setProject] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    axios.get(`/api/projects/${id}`)
      .then(res => setProject(res.data))
      .catch(() => setError('Project not found'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="flex items-center justify-center py-24 text-slate-500">Loading...</div>
  if (error) return <div className="flex items-center justify-center py-24 text-red-400">{error}</div>

  const { intent, architecture, schema, api, auth, database_code, ui } = project

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-10">
      {/* Header */}
      <div className="flex items-start justify-between mb-8">
        <div>
          <button
            onClick={() => navigate('/projects')}
            className="flex items-center gap-1.5 text-slate-400 hover:text-white text-sm mb-3 transition-colors"
          >
            <ArrowLeft size={15} /> Back to projects
          </button>
          <h1 className="text-3xl font-bold text-white">{intent?.app_name}</h1>
          <p className="text-slate-400 mt-1">{intent?.description}</p>
        </div>
        <div className="flex gap-3 shrink-0">
          <button
            onClick={() => navigate(`/projects/${id}/compiler`)}
            className="flex items-center gap-2 bg-purple-600 hover:bg-purple-500 text-white font-semibold px-4 py-2.5 rounded-lg transition-colors text-sm"
          >
            <GitBranch size={15} />
            Compiler View
          </button>
          <button
            onClick={() => window.open(`/api/projects/${id}/download`, '_blank')}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold px-4 py-2.5 rounded-lg transition-colors text-sm"
          >
            <Download size={15} />
            Download ZIP
          </button>
        </div>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
        {[
          { label: 'Pages', value: architecture?.pages?.length ?? 0, color: 'text-blue-400' },
          { label: 'Entities', value: architecture?.entities?.length ?? 0, color: 'text-purple-400' },
          { label: 'Endpoints', value: api?.endpoints?.length ?? 0, color: 'text-green-400' },
          { label: 'Components', value: ui?.components?.length ?? 0, color: 'text-orange-400' },
        ].map(({ label, value, color }) => (
          <div key={label} className="bg-slate-900 border border-slate-800 rounded-xl p-4 text-center">
            <div className={`text-3xl font-bold ${color}`}>{value}</div>
            <div className="text-xs text-slate-400 mt-1">{label}</div>
          </div>
        ))}
      </div>

      <div className="space-y-3">

        {/* Architecture */}
        <Section icon={Layout} title="Architecture" defaultOpen>
          <div className="space-y-3">
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Pages</p>
              <div className="flex flex-wrap gap-2">
                {architecture?.pages?.map(p => <Tag key={p} color="blue">{p}</Tag>)}
              </div>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Entities</p>
              <div className="flex flex-wrap gap-2">
                {architecture?.entities?.map(e => <Tag key={e} color="purple">{e}</Tag>)}
              </div>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Roles</p>
              <div className="flex flex-wrap gap-2">
                {architecture?.roles?.map(r => <Tag key={r} color="orange">{r}</Tag>)}
              </div>
            </div>
          </div>
        </Section>

        {/* Database Schema */}
        <Section icon={Database} title="Database Schema">
          <div className="space-y-4">
            {schema?.tables?.map(table => (
              <div key={table.name} className="border border-slate-800 rounded-lg overflow-hidden">
                <div className="bg-slate-800/50 px-4 py-2 text-sm font-semibold text-white">{table.name}</div>
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-800">
                      <th className="text-left px-4 py-2 text-xs text-slate-500 font-medium">Field</th>
                      <th className="text-left px-4 py-2 text-xs text-slate-500 font-medium">Type</th>
                      <th className="text-left px-4 py-2 text-xs text-slate-500 font-medium">Attrs</th>
                    </tr>
                  </thead>
                  <tbody>
                    {table.fields?.map(field => (
                      <tr key={field.name} className="border-b border-slate-800/50">
                        <td className="px-4 py-2 text-slate-300 font-mono text-xs">{field.name}</td>
                        <td className="px-4 py-2 text-blue-400 font-mono text-xs">{field.type}</td>
                        <td className="px-4 py-2">
                          <div className="flex gap-1">
                            {field.primary_key && <Tag color="green">PK</Tag>}
                            {field.nullable === false && <Tag color="orange">required</Tag>}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ))}
          </div>
        </Section>

        {/* API Endpoints */}
        <Section icon={Code2} title="API Endpoints">
          <div className="space-y-2">
            {api?.endpoints?.map((ep, i) => (
              <div key={i} className="flex items-start gap-3 p-3 bg-slate-950 rounded-lg">
                <span className={`text-xs font-bold px-2 py-0.5 rounded font-mono shrink-0 ${
                  ep.method === 'GET'    ? 'bg-green-500/20 text-green-400' :
                  ep.method === 'POST'   ? 'bg-blue-500/20 text-blue-400' :
                  ep.method === 'PUT'    ? 'bg-yellow-500/20 text-yellow-400' :
                  ep.method === 'DELETE' ? 'bg-red-500/20 text-red-400' :
                  'bg-slate-700 text-slate-300'
                }`}>
                  {ep.method}
                </span>
                <div className="min-w-0">
                  <code className="text-sm text-white font-mono">{ep.path}</code>
                  {ep.description && <p className="text-xs text-slate-500 mt-0.5">{ep.description}</p>}
                </div>
                {ep.auth_required && (
                  <span className="ml-auto text-xs text-slate-500 shrink-0">🔒</span>
                )}
              </div>
            ))}
          </div>
        </Section>

        {/* Auth */}
        <Section icon={Shield} title="Auth Config">
          <div className="space-y-3">
            <div className="flex gap-4 text-sm">
              <div>
                <span className="text-slate-500 text-xs">Strategy</span>
                <div className="text-white font-semibold mt-0.5">{auth?.strategy?.toUpperCase()}</div>
              </div>
              <div>
                <span className="text-slate-500 text-xs">Token Expiry</span>
                <div className="text-white font-semibold mt-0.5">{auth?.token_expiry}</div>
              </div>
            </div>
            {auth?.permissions && (
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Permissions</p>
                {Object.entries(auth.permissions).map(([role, perms]) => (
                  <div key={role} className="flex items-center gap-2 mb-2">
                    <Tag color="orange">{role}</Tag>
                    <span className="text-slate-400 text-xs">{perms.join(', ')}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </Section>

        {/* ORM Models */}
        <Section icon={Layers} title="SQLAlchemy Models">
          <CodeBlock code={database_code?.models_code || '# Not generated'} />
        </Section>

        {/* Migration SQL */}
        <Section icon={Database} title="Migration SQL">
          <CodeBlock code={database_code?.migration_sql || '-- Not generated'} />
        </Section>

        {/* UI Components */}
        <Section icon={FileCode} title="UI Components">
          <div className="space-y-4">
            {ui?.components?.map((comp, i) => (
              <div key={i}>
                <div className="flex items-center gap-2 mb-2">
                  <code className="text-sm text-blue-400 font-mono">{comp.filename}</code>
                  <Tag color="purple">{comp.type}</Tag>
                </div>
                <CodeBlock code={comp.code} />
              </div>
            ))}
          </div>
        </Section>

      </div>
    </div>
  )
}

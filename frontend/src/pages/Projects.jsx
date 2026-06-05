import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { FolderOpen, ArrowRight, Sparkles, Trash2, Download } from 'lucide-react'

export default function Projects() {
  const navigate = useNavigate()
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchProjects = async () => {
    try {
      const { data } = await axios.get('/api/projects')
      setProjects(data)
    } catch (err) {
      setError('Failed to load projects')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchProjects() }, [])

  const handleDelete = async (e, id) => {
    e.stopPropagation()
    if (!confirm('Delete this project?')) return
    try {
      await axios.delete(`/api/projects/${id}`)
      setProjects(p => p.filter(proj => proj.project_id !== id))
    } catch { /* ignore */ }
  }

  const handleDownload = (e, id) => {
    e.stopPropagation()
    window.open(`/api/projects/${id}/download`, '_blank')
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-500">
        Loading projects...
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center py-24 text-red-400">
        {error}
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-10">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white mb-1">Projects</h1>
          <p className="text-slate-400">Your generated apps</p>
        </div>
        <button
          onClick={() => navigate('/generate')}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white text-sm font-semibold px-4 py-2 rounded-lg transition-colors"
        >
          <Sparkles size={14} />
          New App
        </button>
      </div>

      {projects.length === 0 ? (
        <div className="text-center py-24">
          <FolderOpen size={48} className="text-slate-700 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-white mb-2">No projects yet</h2>
          <p className="text-slate-400 mb-6">Generate your first app to see it here.</p>
          <button
            onClick={() => navigate('/generate')}
            className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold px-6 py-2.5 rounded-lg transition-colors"
          >
            <Sparkles size={16} />
            Generate App
          </button>
        </div>
      ) : (
        <div className="grid gap-4">
          {projects.map(project => (
            <div
              key={project.project_id}
              onClick={() => navigate(`/projects/${project.project_id}`)}
              className="group bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-xl p-5 cursor-pointer transition-all"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h3 className="text-lg font-semibold text-white mb-2">{project.app_name}</h3>
                  <div className="flex flex-wrap gap-1.5 mb-2">
                    {project.pages?.slice(0, 5).map(page => (
                      <span key={page} className="text-xs bg-blue-500/10 text-blue-400 border border-blue-500/20 px-2 py-0.5 rounded-full">
                        {page}
                      </span>
                    ))}
                    {project.pages?.length > 5 && (
                      <span className="text-xs text-slate-500">+{project.pages.length - 5} more</span>
                    )}
                  </div>
                  <div className="text-xs text-slate-500">
                    {project.entities?.join(', ')}
                  </div>
                </div>
                <div className="flex items-center gap-2 ml-4 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button
                    onClick={e => handleDownload(e, project.project_id)}
                    className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
                    title="Download"
                  >
                    <Download size={15} />
                  </button>
                  <button
                    onClick={e => handleDelete(e, project.project_id)}
                    className="p-2 rounded-lg bg-slate-800 hover:bg-red-900/50 text-slate-400 hover:text-red-400 transition-colors"
                    title="Delete"
                  >
                    <Trash2 size={15} />
                  </button>
                  <ArrowRight size={18} className="text-slate-500" />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

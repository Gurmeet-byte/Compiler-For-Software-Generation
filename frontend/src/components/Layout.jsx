import React from 'react'
import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { Sparkles, FolderOpen, Zap, BarChart3 } from 'lucide-react'

export default function Layout() {
  return (
    <div className="min-h-screen flex flex-col bg-slate-950">
      {/* Top nav */}
      <nav className="border-b border-slate-800 bg-slate-900/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex items-center justify-between h-14">
          <NavLink to="/" className="flex items-center gap-2 font-bold text-white text-lg">
            <Zap size={22} className="text-blue-400" />
            AI Software Compiler
          </NavLink>
          <div className="flex items-center gap-1">
            <NavLink
              to="/generate"
              className={({ isActive }) =>
                `flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`
              }
            >
              <Sparkles size={15} />
              Compile
            </NavLink>
            <NavLink
              to="/projects"
              className={({ isActive }) =>
                `flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`
              }
            >
              <FolderOpen size={15} />
              Projects
            </NavLink>
            <NavLink
              to="/benchmark"
              className={({ isActive }) =>
                `flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`
              }
            >
              <BarChart3 size={15} />
              Benchmark
            </NavLink>
          </div>
        </div>
      </nav>

      {/* Page content */}
      <main className="flex-1">
        <Outlet />
      </main>
    </div>
  )
}

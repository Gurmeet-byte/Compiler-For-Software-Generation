import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Home from './pages/Home'
import Generate from './pages/Generate'
import Projects from './pages/Projects'
import ProjectDetail from './pages/ProjectDetail'
import Benchmark from './pages/Benchmark'
import CompilerView from './pages/CompilerView'
import Layout from './components/Layout'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="generate" element={<Generate />} />
          <Route path="projects" element={<Projects />} />
          <Route path="projects/:id" element={<ProjectDetail />} />
          <Route path="projects/:id/compiler" element={<CompilerView />} />
          <Route path="benchmark" element={<Benchmark />} />
        </Route>
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  )
}

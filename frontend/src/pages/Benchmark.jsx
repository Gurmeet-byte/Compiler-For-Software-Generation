import React, { useState, useEffect } from 'react'
import axios from 'axios'
import {
  Activity, CheckCircle, XCircle, AlertTriangle, Clock,
  TrendingUp, PlayCircle, Loader, BarChart3
} from 'lucide-react'

function MetricCard({ label, value, trend, icon: Icon, color = 'blue' }) {
  const colors = {
    blue: 'text-blue-400 bg-blue-500/10',
    green: 'text-green-400 bg-green-500/10',
    red: 'text-red-400 bg-red-500/10',
    orange: 'text-orange-400 bg-orange-500/10',
    purple: 'text-purple-400 bg-purple-500/10',
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
      <div className="flex items-start justify-between mb-3">
        <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${colors[color]}`}>
          <Icon size={20} />
        </div>
        {trend !== undefined && (
          <div className={`text-xs font-medium ${trend >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {trend >= 0 ? '+' : ''}{trend.toFixed(1)}%
          </div>
        )}
      </div>
      <div className="text-3xl font-bold text-white mb-1">{value}</div>
      <div className="text-sm text-slate-400">{label}</div>
    </div>
  )
}

function ResultRow({ result }) {
  const statusColor = result.success ? 'text-green-400' : 'text-red-400'
  const StatusIcon = result.success ? CheckCircle : XCircle

  return (
    <div className="bg-slate-900/50 border border-slate-800 rounded-lg p-4">
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          <StatusIcon size={18} className={statusColor} />
          <span className="font-medium text-white">{result.test_name}</span>
        </div>
        <span className="text-xs text-slate-500">{result.latency_ms.toFixed(0)}ms</span>
      </div>
      
      {result.errors.length > 0 && (
        <div className="bg-red-500/10 border border-red-500/20 rounded px-2 py-1 text-xs text-red-400 mb-2">
          {result.errors[0]}
        </div>
      )}

      <div className="grid grid-cols-4 gap-2 text-xs">
        {result.validation && (
          <div className="text-center">
            <div className={result.validation.failed === 0 ? 'text-green-400' : 'text-red-400'}>
              {result.validation.passed}/{result.validation.total_checks}
            </div>
            <div className="text-slate-500">Validation</div>
          </div>
        )}
        {result.repair && (
          <div className="text-center">
            <div className={result.repair.issues_repaired > 0 ? 'text-orange-400' : 'text-slate-400'}>
              {result.repair.issues_repaired}/{result.repair.issues_detected}
            </div>
            <div className="text-slate-500">Repaired</div>
          </div>
        )}
        {result.execution && (
          <div className="text-center">
            <div className={result.execution.executable ? 'text-green-400' : 'text-red-400'}>
              {result.execution.passed_checks}/{result.execution.passed_checks + result.execution.failed_checks}
            </div>
            <div className="text-slate-500">Execution</div>
          </div>
        )}
        {result.ambiguity && (
          <div className="text-center">
            <div className={result.ambiguity.ambiguity_score < 0.3 ? 'text-green-400' : 'text-orange-400'}>
              {(result.ambiguity.ambiguity_score * 100).toFixed(0)}%
            </div>
            <div className="text-slate-500">Ambiguity</div>
          </div>
        )}
      </div>
    </div>
  )
}

export default function Benchmark() {
  const [metrics, setMetrics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [testType, setTestType] = useState('realistic')

  const fetchMetrics = async () => {
    try {
      const { data } = await axios.get('/api/benchmark/metrics')
      setMetrics(data)
    } catch (err) {
      console.error('Failed to load metrics', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchMetrics()
  }, [])

  const handleRunBenchmark = async () => {
    setRunning(true)
    try {
      const { data } = await axios.post('/api/benchmark/run', { type: testType })
      setMetrics({ current: data, history: [...(metrics?.history || []), data] })
    } catch (err) {
      console.error('Benchmark failed', err)
    } finally {
      setRunning(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-500">
        <Loader size={24} className="animate-spin mr-2" />
        Loading benchmark data...
      </div>
    )
  }

  const current = metrics?.current

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white mb-1">Evaluation Dashboard</h1>
          <p className="text-slate-400">Compiler pipeline metrics and benchmark results</p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={testType}
            onChange={e => setTestType(e.target.value)}
            className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="realistic">Realistic (10)</option>
            <option value="edge_cases">Edge Cases (10)</option>
            <option value="all">All Tests (20)</option>
          </select>
          <button
            onClick={handleRunBenchmark}
            disabled={running}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold px-5 py-2 rounded-lg transition-colors"
          >
            {running ? (
              <>
                <Loader size={16} className="animate-spin" />
                Running...
              </>
            ) : (
              <>
                <PlayCircle size={16} />
                Run Benchmark
              </>
            )}
          </button>
        </div>
      </div>

      {!current ? (
        <div className="text-center py-24">
          <BarChart3 size={48} className="text-slate-700 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-white mb-2">No benchmark data yet</h2>
          <p className="text-slate-400 mb-6">Run your first benchmark to see metrics.</p>
          <button
            onClick={handleRunBenchmark}
            disabled={running}
            className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold px-6 py-2.5 rounded-lg transition-colors"
          >
            <PlayCircle size={18} />
            Run Benchmark
          </button>
        </div>
      ) : (
        <>
          {/* Overview Metrics */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
            <MetricCard
              label="Success Rate"
              value={`${(current.success_rate * 100).toFixed(0)}%`}
              icon={Activity}
              color="green"
            />
            <MetricCard
              label="Validation Pass"
              value={`${(current.validation_pass_rate * 100).toFixed(0)}%`}
              icon={CheckCircle}
              color="blue"
            />
            <MetricCard
              label="Repair Success"
              value={`${(current.repair_success_rate * 100).toFixed(0)}%`}
              icon={AlertTriangle}
              color="orange"
            />
            <MetricCard
              label="Executable"
              value={`${(current.execution_pass_rate * 100).toFixed(0)}%`}
              icon={CheckCircle}
              color="purple"
            />
            <MetricCard
              label="Avg Latency"
              value={`${(current.avg_latency_ms / 1000).toFixed(1)}s`}
              icon={Clock}
              color="blue"
            />
            <MetricCard
              label="Total Tests"
              value={current.total_tests}
              icon={BarChart3}
              color="blue"
            />
          </div>

          {/* Detailed Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Validation</h3>
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Passed</span>
                  <span className="text-green-400 font-semibold">{current.validation_passed}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Pass Rate</span>
                  <span className="text-white font-semibold">{(current.validation_pass_rate * 100).toFixed(0)}%</span>
                </div>
              </div>
            </div>

            <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Repair</h3>
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Attempted</span>
                  <span className="text-orange-400 font-semibold">{current.repairs_attempted}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Successful</span>
                  <span className="text-green-400 font-semibold">{current.repairs_successful}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Success Rate</span>
                  <span className="text-white font-semibold">{(current.repair_success_rate * 100).toFixed(0)}%</span>
                </div>
              </div>
            </div>

            <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-3">Latency</h3>
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Avg</span>
                  <span className="text-white font-semibold">{(current.avg_latency_ms / 1000).toFixed(2)}s</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Min</span>
                  <span className="text-green-400 font-semibold">{(current.min_latency_ms / 1000).toFixed(2)}s</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Max</span>
                  <span className="text-red-400 font-semibold">{(current.max_latency_ms / 1000).toFixed(2)}s</span>
                </div>
              </div>
            </div>
          </div>

          {/* Test Results */}
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
            <h2 className="text-lg font-semibold text-white mb-4">Test Results</h2>
            <div className="space-y-3">
              {current.results?.map((result, i) => (
                <ResultRow key={i} result={result} />
              ))}
            </div>
          </div>

          {/* History Chart (placeholder for now) */}
          {metrics.history && metrics.history.length > 1 && (
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 mt-8">
              <h2 className="text-lg font-semibold text-white mb-4">History</h2>
              <div className="text-sm text-slate-400">
                {metrics.history.length} benchmark runs recorded
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

import React, { useState, useEffect } from 'react';
import { 
  Activity, 
  Cpu, 
  Zap, 
  Clock, 
  CheckCircle2, 
  AlertTriangle, 
  RefreshCw, 
  ExternalLink, 
  BarChart3, 
  Sparkles, 
  ChevronDown, 
  ChevronRight,
  Database
} from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function ApiUsage() {
  const [summary, setSummary] = useState(null);
  const [runs, setRuns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedRun, setExpandedRun] = useState(null);
  const [error, setError] = useState(null);

  const fetchMetrics = async () => {
    setLoading(true);
    setError(null);
    try {
      const [summaryRes, runsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/api/mlflow/summary`),
        axios.get(`${API_BASE_URL}/api/mlflow/runs?limit=25`)
      ]);
      setSummary(summaryRes.data);
      setRuns(runsRes.data);
    } catch (err) {
      console.error("Failed to fetch MLflow usage metrics:", err);
      setError("Unable to load MLflow usage metrics. Ensure the backend server is active.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMetrics();
    const interval = setInterval(fetchMetrics, 20000); // Auto refresh every 20s
    return () => clearInterval(interval);
  }, []);

  const formatDate = (epochMs) => {
    if (!epochMs) return "Unknown";
    try {
      const dt = new Date(epochMs);
      return dt.toLocaleString(undefined, { 
        month: 'short', 
        day: 'numeric', 
        hour: '2-digit', 
        minute: '2-digit', 
        second: '2-digit' 
      });
    } catch (e) {
      return String(epochMs);
    }
  };

  const toggleExpand = (runId) => {
    setExpandedRun(prev => prev === runId ? null : runId);
  };

  return (
    <div className="flex-1 min-w-0 overflow-y-auto bg-[#FCFCFC] p-4 sm:p-6 md:p-8">
      <div className="max-w-5xl mx-auto flex flex-col gap-8">
        
        {/* Page Header */}
        <div className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-xl font-bold text-dark m-0 flex items-center gap-2.5">
              <Activity className="w-6 h-6 text-primary" />
              <span>API Usage &amp; MLflow Tracking</span>
            </h2>
            <p className="text-sm text-gray-400 mt-1">
              Live observability for LLM inference latency, query logs, token usage, and MLflow experiment metrics.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <a
              href="http://localhost:5000"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1.5 bg-secondary/80 hover:bg-secondary border border-gray-200 text-dark font-bold text-xs px-3.5 py-2 rounded-xl transition-all shadow-sm"
              title="Open full MLflow UI (requires `mlflow ui` command on port 5000)"
            >
              <ExternalLink className="w-3.5 h-3.5 text-primary" />
              <span>Open MLflow UI</span>
            </a>
            <button
              onClick={fetchMetrics}
              disabled={loading}
              className="flex items-center gap-1.5 bg-primary text-white font-bold text-xs px-3.5 py-2 rounded-xl shadow-md shadow-primary/20 hover:bg-primary/95 transition-all disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Error message */}
        {error && (
          <div className="bg-rose-50 border border-rose-100 text-rose-700 px-4 py-3 rounded-2xl text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Key Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          
          {/* Total Inferences */}
          <div className="bg-white border border-gray-100 p-5 rounded-3xl shadow-sm flex items-center justify-between">
            <div>
              <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Total Inferences</span>
              <span className="text-2xl font-black text-dark mt-1 block">
                {summary?.total_runs ?? 0}
              </span>
              <span className="text-[10px] text-emerald-600 font-semibold mt-0.5 block">
                Tracked in SQLite
              </span>
            </div>
            <div className="bg-primary/10 text-primary p-3 rounded-2xl">
              <Zap className="w-6 h-6" />
            </div>
          </div>

          {/* Average Latency */}
          <div className="bg-white border border-gray-100 p-5 rounded-3xl shadow-sm flex items-center justify-between">
            <div>
              <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Avg Latency</span>
              <span className="text-2xl font-black text-dark mt-1 block">
                {summary?.avg_latency ? `${summary.avg_latency}s` : '0.0s'}
              </span>
              <span className="text-[10px] text-gray-400 font-medium mt-0.5 block">
                Min: {summary?.min_latency || 0}s | Max: {summary?.max_latency || 0}s
              </span>
            </div>
            <div className="bg-amber-50 text-amber-600 p-3 rounded-2xl">
              <Clock className="w-6 h-6" />
            </div>
          </div>

          {/* Success Rate */}
          <div className="bg-white border border-gray-100 p-5 rounded-3xl shadow-sm flex items-center justify-between">
            <div>
              <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Success Rate</span>
              <span className="text-2xl font-black text-dark mt-1 block">
                {summary?.success_rate ?? 100}%
              </span>
              <span className="text-[10px] text-emerald-600 font-semibold mt-0.5 block">
                {summary?.success_runs ?? 0} / {summary?.total_runs ?? 0} successful
              </span>
            </div>
            <div className="bg-emerald-50 text-emerald-600 p-3 rounded-2xl">
              <CheckCircle2 className="w-6 h-6" />
            </div>
          </div>

          {/* LLM Engine */}
          <div className="bg-white border border-gray-100 p-5 rounded-3xl shadow-sm flex items-center justify-between">
            <div>
              <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider block">Active LLM Engine</span>
              <span className="text-sm font-bold text-dark mt-1 block truncate max-w-[130px]" title={summary?.model_name || "Groq LLaMA"}>
                {summary?.model_name?.includes('/') ? summary.model_name.split('/')[1] : (summary?.model_name || "Groq LLaMA")}
              </span>
              <span className="text-[10px] text-primary font-semibold mt-0.5 block">
                Groq Fast Inference
              </span>
            </div>
            <div className="bg-purple-50 text-purple-600 p-3 rounded-2xl">
              <Cpu className="w-6 h-6" />
            </div>
          </div>

        </div>

        {/* Experiment Configuration Info Banner */}
        <div className="bg-white border border-gray-100 rounded-3xl p-5 shadow-sm flex flex-wrap items-center justify-between gap-4 text-xs">
          <div className="flex items-center gap-3">
            <div className="bg-primary/10 text-primary p-2.5 rounded-xl">
              <Database className="w-4 h-4" />
            </div>
            <div>
              <span className="font-bold text-dark block">Experiment: {summary?.experiment_name || "InsightAI_LLM_Tracking"}</span>
              <span className="text-gray-400 text-[11px] block mt-0.5 truncate max-w-lg">
                Tracking URI: {summary?.tracking_uri || "sqlite:///mlflow/mlflow.db"}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 bg-emerald-50 text-emerald-600 px-3 py-1.5 rounded-full font-bold text-[11px]">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              MLflow Logging Active
            </span>
          </div>
        </div>

        {/* Recent Tracked Inference Runs */}
        <div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-gray-50 pb-4 mb-5">
            <div className="flex items-center gap-2">
              <BarChart3 className="w-5 h-5 text-primary" />
              <h3 className="text-sm font-bold text-dark">Recent Tracked Interaction Runs</h3>
            </div>
            <span className="text-xs text-gray-400 font-medium">
              Showing last {runs.length} runs
            </span>
          </div>

          {runs.length === 0 ? (
            <div className="text-center py-12 text-gray-400 text-sm bg-secondary/20 rounded-2xl border border-gray-100/50">
              <Sparkles className="w-8 h-8 text-gray-300 mx-auto mb-2" />
              <p className="font-semibold">No MLflow runs recorded yet</p>
              <p className="text-xs text-gray-400 mt-0.5">Interact in the Chat Sandbox to start logging LLM queries and metrics.</p>
            </div>
          ) : (
            <div className="flex flex-col gap-2.5">
              {runs.map((run) => {
                const isExpanded = expandedRun === run.run_id;
                const latency = run.metrics?.latency_seconds;
                const queryPreview = run.tags?.user_query_preview || run.analysis?.query || "Query preview unavailable";
                const responseSnippet = run.analysis?.response || "";

                return (
                  <div
                    key={run.run_id}
                    className="border border-gray-100 rounded-2xl overflow-hidden transition-all bg-secondary/15 hover:bg-secondary/30"
                  >
                    {/* Run Header Row */}
                    <div
                      onClick={() => toggleExpand(run.run_id)}
                      className="p-4 flex items-center justify-between cursor-pointer select-none"
                    >
                      <div className="flex items-center gap-3 overflow-hidden pr-4 flex-1">
                        <div className="text-gray-400">
                          {isExpanded ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
                        </div>
                        <span className="font-mono text-xs font-bold text-dark shrink-0 bg-white border border-gray-200 px-2 py-0.5 rounded-lg">
                          {run.run_id.substring(0, 8)}
                        </span>
                        <span className="text-xs font-semibold text-gray-800 truncate" title={queryPreview}>
                          "{queryPreview}"
                        </span>
                      </div>

                      <div className="flex items-center gap-4 shrink-0 text-xs">
                        {latency !== undefined && (
                          <span className="text-[11px] font-bold text-gray-600 bg-white px-2.5 py-1 rounded-lg border border-gray-100">
                            ⚡ {latency}s
                          </span>
                        )}

                        <span className={`text-[10px] font-bold px-2.5 py-1 rounded-full ${
                          run.status === 'FINISHED' || run.status === 'SUCCESS'
                            ? 'bg-emerald-50 text-emerald-600 border border-emerald-100'
                            : 'bg-rose-50 text-rose-600 border border-rose-100'
                        }`}>
                          {run.status}
                        </span>

                        <span className="text-[10px] text-gray-400 font-medium">
                          {formatDate(run.started_at)}
                        </span>
                      </div>
                    </div>

                    {/* Expanded Run Details */}
                    {isExpanded && (
                      <div className="bg-white border-t border-gray-100 p-5 flex flex-col gap-4 animate-fade-in text-xs">
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                          <div className="bg-secondary/40 p-3 rounded-xl">
                            <span className="text-xxs font-bold text-gray-400 uppercase block">Latency</span>
                            <span className="font-bold text-dark mt-0.5 block">{latency ? `${latency}s` : 'N/A'}</span>
                          </div>
                          <div className="bg-secondary/40 p-3 rounded-xl">
                            <span className="text-xxs font-bold text-gray-400 uppercase block">Charts Count</span>
                            <span className="font-bold text-dark mt-0.5 block">{run.metrics?.charts_count ?? 0}</span>
                          </div>
                          <div className="bg-secondary/40 p-3 rounded-xl">
                            <span className="text-xxs font-bold text-gray-400 uppercase block">Query Length</span>
                            <span className="font-bold text-dark mt-0.5 block">{run.metrics?.query_length ?? 'N/A'} chars</span>
                          </div>
                          <div className="bg-secondary/40 p-3 rounded-xl">
                            <span className="text-xxs font-bold text-gray-400 uppercase block">Response Length</span>
                            <span className="font-bold text-dark mt-0.5 block">{run.metrics?.response_length ?? 'N/A'} chars</span>
                          </div>
                        </div>

                        {/* Full User Query */}
                        <div>
                          <span className="font-bold text-dark block mb-1">User Query:</span>
                          <div className="bg-secondary/40 p-3 rounded-xl text-gray-700 font-mono text-xs whitespace-pre-wrap">
                            {run.analysis?.query || queryPreview}
                          </div>
                        </div>

                        {/* Agent Response */}
                        {responseSnippet && (
                          <div>
                            <span className="font-bold text-dark block mb-1">Agent Response Artifact:</span>
                            <div className="bg-dark text-gray-200 p-4 rounded-xl font-mono text-xs max-h-48 overflow-y-auto whitespace-pre-wrap leading-relaxed">
                              {responseSnippet}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>

      </div>
    </div>
  );
}

export default ApiUsage;

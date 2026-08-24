import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { AlertTriangle, Search, RefreshCw, TrendingDown, Lightbulb, ShieldCheck } from 'lucide-react';
import { API_BASE_URL } from '../api/config';

const format = (value) => new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value ?? 0);

export default function RCAAgent() {
  const [datasets, setDatasets] = useState([]);
  const [datasetId, setDatasetId] = useState('');
  const [question, setQuestion] = useState('Why did sales decrease in July?');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    axios.get(`${API_BASE_URL}/api/csv/tables`).then(({ data }) => {
      setDatasets(data || []);
      setDatasetId((data || [])[0] || '');
    }).catch(() => setError('Unable to load uploaded datasets.'));
  }, []);

  const investigate = async (event) => {
    event.preventDefault();
    if (!datasetId) return setError('Upload a CSV dataset in CSV Analytics first.');
    setLoading(true); setError(''); setResult(null);
    try {
      const { data } = await axios.post(`${API_BASE_URL}/api/rca/analyze`, { dataset_id: datasetId, question });
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'The RCA analysis could not be completed.');
    } finally { setLoading(false); }
  };

  const performance = result?.performance_change;
  return <div className="flex-1 min-w-0 overflow-y-auto bg-[#FCFCFC] p-4 sm:p-6 md:p-8">
    <div className="max-w-5xl mx-auto space-y-6">
      <div><h2 className="text-xl font-bold text-dark">Root Cause Analysis Agent</h2><p className="text-sm text-gray-400 mt-1">Evidence-first investigation using your uploaded business data.</p></div>
      <form onSubmit={investigate} className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm space-y-4">
        <div className="grid md:grid-cols-3 gap-4"><label className="text-xs font-bold text-gray-500">Dataset<select value={datasetId} onChange={e => setDatasetId(e.target.value)} className="mt-2 w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm bg-white"><option value="">Select a dataset</option>{datasets.map(dataset => <option key={dataset} value={dataset}>{dataset}</option>)}</select></label><label className="md:col-span-2 text-xs font-bold text-gray-500">What do you want to investigate?<input value={question} onChange={e => setQuestion(e.target.value)} className="mt-2 w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm" placeholder="Why did sales decrease in July?" /></label></div>
        <button disabled={loading} className="bg-primary text-white px-5 py-2.5 rounded-xl text-sm font-bold flex items-center gap-2 disabled:opacity-60">{loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}{loading ? 'Investigating…' : 'Investigate'}</button>
      </form>
      {error && <div className="bg-rose-50 border border-rose-100 rounded-2xl p-4 text-sm text-rose-600 flex gap-2"><AlertTriangle className="w-5 h-5 shrink-0" />{error}</div>}
      {result && <>
        <section className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm"><div className="flex gap-3 items-center"><div className="p-2.5 bg-rose-50 text-rose-600 rounded-xl"><TrendingDown className="w-5 h-5" /></div><div><p className="text-xs font-bold uppercase tracking-wide text-gray-400">Result · {performance.comparison}</p><h3 className="text-lg font-bold text-dark capitalize">{performance.direction === 'ranking' ? performance.comparison : performance.direction === 'information' ? `${performance.metric.replaceAll('_', ' ')}: ${format(performance.current_value)}` : `${performance.metric.replaceAll('_', ' ')} ${performance.direction} by ${performance.percentage_change == null ? 'n/a' : `${Math.abs(performance.percentage_change)}%`}`}</h3>{!['ranking', 'information'].includes(performance.direction) && <p className="text-sm text-gray-500">{format(performance.previous_value)} → {format(performance.current_value)} ({format(performance.absolute_change)})</p>}<p className="mt-2 text-xs text-primary font-semibold">Scope: {result.analysis_scope}</p></div></div>{result.analysis_notes.map(note => <p key={note} className="mt-4 text-xs text-amber-700 bg-amber-50 rounded-lg p-3">{note}</p>)}</section>
        {result.narrative && <section className="bg-primary/5 border border-primary/10 rounded-3xl p-5 text-sm text-gray-700"><span className="font-bold text-primary">Evidence summary: </span>{result.narrative}</section>}
        <section className="grid lg:grid-cols-2 gap-6"><div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm"><h3 className="font-bold text-dark mb-4">{result.result_type === 'descriptive' ? 'Descriptive findings' : 'Root-cause assessment & evidence'}</h3>{result.root_causes.length ? <div className="space-y-4">{result.root_causes.map((cause, index) => <article key={`${cause.title}-${index}`} className="border border-gray-100 rounded-2xl p-4"><div className="flex justify-between gap-3"><h4 className="font-bold text-sm text-dark">{cause.title}</h4><span className="text-[10px] font-bold bg-primary/10 text-primary px-2 py-1 rounded-full">{cause.confidence} confidence</span></div><p className="text-sm text-gray-600 mt-2">{cause.observed_fact}</p>{cause.possible_cause && <p className="text-xs text-amber-700 mt-2 bg-amber-50 p-2 rounded-lg">Possible driver: {cause.possible_cause}</p>}</article>)}</div> : <p className="text-sm text-gray-500">No contributor-level cause could be established from the available dimensions.</p>}</div><div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm"><h3 className="font-bold text-dark mb-4">Recommended actions</h3>{result.recommendations.length ? <ol className="space-y-4">{result.recommendations.map((item, index) => { const recommendation = typeof item === 'string' ? { action: item, sources: [] } : item; return <li key={index} className="flex gap-3 text-sm text-gray-600"><Lightbulb className="w-4 h-4 mt-0.5 text-amber-500 shrink-0" /><div><span>{index + 1}. {recommendation.action}</span>{recommendation.basis && <p className="text-xs text-gray-400 mt-1">{recommendation.basis}</p>}{recommendation.sources?.length > 0 && <div className="mt-2 text-xs"><span className="font-semibold text-gray-500">Public guidance: </span>{recommendation.sources.map((source, sourceIndex) => <a key={source.url} href={source.url} target="_blank" rel="noreferrer" className="text-primary hover:underline">{sourceIndex ? ' · ' : ''}{source.title}</a>)}</div>}{recommendation.research_status && <p className="text-xs text-gray-400 mt-1">{recommendation.research_status}</p>}</div></li>})}</ol> : <p className="text-sm text-gray-500">No specific action can be supported by the available evidence.</p>}<div className="mt-6 pt-4 border-t border-gray-100 text-xs text-gray-400 flex gap-2"><ShieldCheck className="w-4 h-4 text-primary" />Dataset facts and external public guidance are shown separately.</div></div></section>
      </>}
    </div>
  </div>;
}

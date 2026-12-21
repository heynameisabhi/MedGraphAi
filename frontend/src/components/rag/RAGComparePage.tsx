import React, { useState, useEffect } from 'react';
import { RAGAPI } from '../../lib/api';
import { RAGCompareResponse, RetrievedChunk, RAGStatusResponse } from '../../types';
import { EmergencyBanner } from '../ui/EmergencyBanner';

// ── Sub-components ────────────────────────────────────────────────────────────

const PipelineBadge: React.FC<{ label: string; color: string }> = ({ label, color }) => (
  <span
    className={`inline-flex items-center gap-1.5 text-xs font-bold tracking-wide uppercase px-2.5 py-1 rounded-full ${color}`}
  >
    <span className="w-1.5 h-1.5 rounded-full bg-current opacity-80" />
    {label}
  </span>
);

const DurationBadge: React.FC<{ seconds: number }> = ({ seconds }) => (
  <span className="text-xs text-slate-400 ml-2">{seconds.toFixed(2)}s</span>
);

const ResponsePanel: React.FC<{
  title: string;
  badge: React.ReactNode;
  response: string;
  duration: number;
  accentClass: string;
}> = ({ title, badge, response, duration, accentClass }) => (
  <div className={`flex flex-col bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden`}>
    {/* Header */}
    <div className={`flex items-center justify-between px-5 py-3.5 border-b border-slate-100 ${accentClass}`}>
      <div className="flex items-center gap-3">
        {badge}
        <span className="text-sm font-semibold text-slate-700">{title}</span>
      </div>
      <DurationBadge seconds={duration} />
    </div>
    {/* Body */}
    <div className="flex-1 px-5 py-4 max-h-96 overflow-y-auto">
      <p className="text-sm text-slate-700 whitespace-pre-wrap leading-relaxed">{response || '—'}</p>
    </div>
  </div>
);

const RetrievedContextCard: React.FC<{ chunks: RetrievedChunk[] }> = ({ chunks }) => {
  const [expanded, setExpanded] = useState<number | null>(null);

  if (chunks.length === 0) return null;

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
      <div className="flex items-center justify-between px-5 py-3.5 border-b border-slate-100 bg-emerald-50/60">
        <div className="flex items-center gap-2">
          <svg className="w-4 h-4 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <span className="text-sm font-semibold text-slate-700">Retrieved Patient Context</span>
          <span className="text-xs bg-emerald-100 text-emerald-700 px-2 py-0.5 rounded-full font-medium">
            {chunks.length} chunk{chunks.length !== 1 ? 's' : ''}
          </span>
        </div>
      </div>
      <div className="divide-y divide-slate-50">
        {chunks.map((chunk, idx) => (
          <div key={idx} className="px-5 py-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-700 text-xs font-bold flex items-center justify-center flex-shrink-0">
                  {idx + 1}
                </div>
                <div>
                  <span className="text-sm font-semibold text-slate-800">Patient {chunk.patient_id}</span>
                  <span className="text-xs text-slate-400 ml-2">Chunk {chunk.chunk_id}</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {/* Similarity bar */}
                <div className="flex items-center gap-1.5">
                  <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-emerald-400 rounded-full transition-all"
                      style={{ width: `${Math.round(chunk.score * 100)}%` }}
                    />
                  </div>
                  <span className="text-xs text-slate-500 w-10 text-right">{(chunk.score * 100).toFixed(0)}%</span>
                </div>
                <button
                  onClick={() => setExpanded(expanded === idx ? null : idx)}
                  className="text-xs text-blue-500 hover:text-blue-700 underline ml-1"
                >
                  {expanded === idx ? 'hide' : 'preview'}
                </button>
              </div>
            </div>
            {expanded === idx && (
              <div className="mt-2 ml-9 p-3 bg-slate-50 rounded-lg border border-slate-100">
                <p className="text-xs text-slate-600 whitespace-pre-wrap leading-relaxed">{chunk.text_preview}</p>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

const SampleQuery: React.FC<{ text: string; onClick: (q: string) => void }> = ({ text, onClick }) => (
  <button
    onClick={() => onClick(text)}
    className="text-left text-xs bg-slate-50 hover:bg-blue-50 border border-slate-200 hover:border-blue-200 text-slate-600 hover:text-blue-700 px-3 py-2 rounded-lg transition-all duration-150"
  >
    {text}
  </button>
);

// ── RAG Status Banner ─────────────────────────────────────────────────────────

const RAGStatusBanner: React.FC<{ status: RAGStatusResponse | null }> = ({ status }) => {
  if (!status) return null;

  if (status.ready) {
    return (
      <div className="flex items-center gap-2 bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs px-4 py-2.5 rounded-xl">
        <svg className="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
        </svg>
        <span><strong>Vector store ready.</strong> FAISS index and patient metadata loaded.</span>
      </div>
    );
  }

  return (
    <div className="bg-amber-50 border border-amber-200 text-amber-800 text-xs px-4 py-3 rounded-xl space-y-1.5">
      <div className="flex items-center gap-2 font-semibold">
        <svg className="w-4 h-4 flex-shrink-0 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        Vector store not built — Naive RAG pipeline unavailable.
      </div>
      <p className="ml-6 text-amber-700">
        Run these scripts in order to prepare the data:
      </p>
      <ol className="ml-6 space-y-1 list-decimal list-inside text-amber-700">
        <li><code className="bg-amber-100 px-1 rounded">python scripts/download_mimic.py</code></li>
        <li><code className="bg-amber-100 px-1 rounded">python scripts/prepare_patient_histories.py --mimic_dir &lt;path&gt;</code></li>
        <li><code className="bg-amber-100 px-1 rounded">python scripts/create_embeddings.py</code></li>
      </ol>
      <p className="ml-6 text-amber-700">Direct BioMistral queries still work while the vector store is being built.</p>
    </div>
  );
};

// ── Main Page ─────────────────────────────────────────────────────────────────

const SAMPLE_QUERIES = [
  'What conditions are associated with frequent urination and increased thirst?',
  'What diagnoses are documented for patients with chest pain and shortness of breath?',
  'What medications are typically prescribed for hypertension?',
  'What laboratory findings are associated with kidney disease?',
  'Describe the major clinical events for a patient with diabetes mellitus.',
];

export const RAGComparePage: React.FC = () => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<RAGCompareResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ragStatus, setRagStatus] = useState<RAGStatusResponse | null>(null);
  const [statusLoading, setStatusLoading] = useState(true);

  // Check vector store status on mount
  useEffect(() => {
    RAGAPI.getStatus()
      .then(setRagStatus)
      .catch(() => setRagStatus(null))
      .finally(() => setStatusLoading(false));
  }, []);

  const handleCompare = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await RAGAPI.compare(query.trim());
      setResult(response);
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setError(typeof detail === 'string' ? detail : 'An error occurred. Check the backend logs.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      handleCompare();
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">

      {/* Page Title */}
      <div className="space-y-1">
        <h1 className="text-2xl font-bold text-slate-900">RAG Pipeline Comparison</h1>
        <p className="text-sm text-slate-500">
          Compare <strong>Direct BioMistral</strong> (no context) vs{' '}
          <strong>Naive RAG + BioMistral</strong> (MIMIC-IV patient history retrieval)
        </p>
      </div>

      {/* Status Banner */}
      {!statusLoading && <RAGStatusBanner status={ragStatus} />}

      {/* Query Input Card */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-5 space-y-4">
        <label className="block text-sm font-semibold text-slate-700">Medical Query</label>
        <textarea
          id="rag-query-input"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={3}
          placeholder="e.g. What conditions are associated with frequent urination and increased thirst?"
          className="w-full resize-none rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent transition"
        />

        {/* Sample queries */}
        <div className="space-y-2">
          <p className="text-xs text-slate-400 font-medium">Sample queries</p>
          <div className="flex flex-wrap gap-2">
            {SAMPLE_QUERIES.map((q) => (
              <SampleQuery key={q} text={q} onClick={setQuery} />
            ))}
          </div>
        </div>

        <div className="flex items-center justify-between">
          <p className="text-xs text-slate-400">Ctrl+Enter to submit</p>
          <button
            id="rag-compare-btn"
            onClick={handleCompare}
            disabled={loading || !query.trim()}
            className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 disabled:cursor-not-allowed text-white text-sm font-semibold px-5 py-2.5 rounded-xl transition-all duration-150 shadow-sm hover:shadow-md"
          >
            {loading ? (
              <>
                <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                </svg>
                Running pipelines…
              </>
            ) : (
              <>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
                Compare Pipelines
              </>
            )}
          </button>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl">
          <svg className="w-5 h-5 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div>
            <p className="font-semibold">Pipeline Error</p>
            <p className="mt-0.5 text-xs">{error}</p>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {['Direct BioMistral', 'Naive RAG + BioMistral'].map((label) => (
            <div key={label} className="bg-white rounded-2xl border border-slate-100 shadow-sm p-5 space-y-3 animate-pulse">
              <div className="h-4 bg-slate-100 rounded w-1/3" />
              <div className="space-y-2">
                <div className="h-3 bg-slate-100 rounded w-full" />
                <div className="h-3 bg-slate-100 rounded w-5/6" />
                <div className="h-3 bg-slate-100 rounded w-4/6" />
                <div className="h-3 bg-slate-100 rounded w-3/4" />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Results */}
      {result && !loading && (
        <div className="space-y-5">
          {/* Query echo */}
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
            <span className="italic">"{result.query}"</span>
          </div>

          {/* Emergency Warning Banner */}
          <EmergencyBanner warning={result.emergencyWarning} />

          {/* Side-by-side response panels */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <ResponsePanel
              title="Direct BioMistral"
              badge={<PipelineBadge label="Pipeline A" color="bg-blue-100 text-blue-700" />}
              response={result.direct_response}
              duration={result.direct_duration_s}
              accentClass="bg-blue-50/60"
            />
            <ResponsePanel
              title="Naive RAG + BioMistral"
              badge={<PipelineBadge label="Pipeline B" color="bg-emerald-100 text-emerald-700" />}
              response={result.rag_response}
              duration={result.rag_duration_s}
              accentClass="bg-emerald-50/60"
            />
          </div>

          {/* Retrieved context */}
          <RetrievedContextCard chunks={result.retrieved_context} />

          {/* Observation prompt */}
          <div className="bg-slate-50 border border-slate-200 rounded-2xl px-5 py-4">
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wide mb-2">Observation Guide</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-slate-600">
              <div>
                <p className="font-semibold text-blue-600 mb-1">Direct BioMistral (Pipeline A)</p>
                <ul className="space-y-0.5 list-disc list-inside text-slate-500">
                  <li>Is the response generic?</li>
                  <li>Does it mention specific patients?</li>
                  <li>Does it hallucinate details?</li>
                </ul>
              </div>
              <div>
                <p className="font-semibold text-emerald-600 mb-1">Naive RAG (Pipeline B)</p>
                <ul className="space-y-0.5 list-disc list-inside text-slate-500">
                  <li>Does it use retrieved patient history?</li>
                  <li>Does the answer change meaningfully?</li>
                  <li>Does retrieval introduce irrelevant info?</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default RAGComparePage;

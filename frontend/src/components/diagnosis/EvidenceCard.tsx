import React from 'react';
import { Database, CheckCircle2, ShieldCheck } from 'lucide-react';
import { EvidenceData } from '../../types';

interface EvidenceCardProps {
  evidence: EvidenceData;
  topDiagnosis?: string;
  confidence?: number;
}

export const EvidenceCard: React.FC<EvidenceCardProps> = ({
  evidence,
  topDiagnosis,
  confidence,
}) => {
  const topCandidate = evidence.rankedCandidates?.[0];
  const matchedSymptoms = evidence.confirmedSymptoms || [];
  const confPct = confidence ? Math.round(confidence <= 1.0 ? confidence * 100 : confidence) : 100;

  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-5">
      <div className="flex items-center justify-between border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center font-bold">
            <Database className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-slate-900">Knowledge Graph Evidence</h3>
            <p className="text-xs text-slate-500">Deterministic Neo4j path coverage metrics</p>
          </div>
        </div>
        <span className="flex items-center space-x-1 text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-1 rounded-full">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Verified Graph Data</span>
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-slate-50 border border-slate-200 p-3.5 rounded-xl">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-1">Leading Diagnosis</span>
          <span className="text-sm font-extrabold text-slate-900 truncate block">{topDiagnosis || topCandidate?.disease || 'N/A'}</span>
        </div>

        <div className="bg-slate-50 border border-slate-200 p-3.5 rounded-xl">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-1">Symptom Coverage</span>
          <span className="text-sm font-extrabold text-slate-900 block">
            {topCandidate?.matchedCount && topCandidate?.totalSymptoms
              ? `${topCandidate.matchedCount} / ${topCandidate.totalSymptoms} (${topCandidate.coverage}%)`
              : `${matchedSymptoms.length} Symptoms Matched`}
          </span>
        </div>

        <div className="bg-slate-50 border border-slate-200 p-3.5 rounded-xl">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-1">Graph Confidence</span>
          <span className="text-sm font-extrabold text-emerald-600 block">{confPct}%</span>
        </div>
      </div>

      {/* Matched Symptoms List */}
      <div>
        <h4 className="text-xs font-bold text-slate-600 uppercase tracking-wider mb-2">
          Confirmed Matched Symptoms ({matchedSymptoms.length})
        </h4>
        <div className="flex flex-wrap gap-2">
          {matchedSymptoms.map((sym, idx) => (
            <span
              key={idx}
              className="inline-flex items-center space-x-1.5 text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200 px-3 py-1.5 rounded-lg"
            >
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
              <span>{sym}</span>
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};

import React from 'react';
import { Gauge } from 'lucide-react';
import { useDiagnosis } from '../../lib/context';

export const ConfidenceCard: React.FC = () => {
  const { confidence, isReady } = useDiagnosis();

  const confPct = Math.round(confidence <= 1.0 ? confidence * 100 : confidence);

  const getBarColor = (val: number) => {
    if (val >= 85) return 'bg-emerald-500';
    if (val >= 60) return 'bg-amber-500';
    return 'bg-brand-500';
  };

  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2 text-slate-700 font-semibold text-xs uppercase tracking-wider">
          <Gauge className="w-4 h-4 text-brand-600" />
          <span>Diagnostic Confidence</span>
        </div>
        <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${isReady ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-100 text-slate-700'}`}>
          {isReady ? 'Ready' : 'Evaluating'}
        </span>
      </div>

      <div className="flex items-baseline justify-between mb-2">
        <span className="text-3xl font-extrabold text-slate-900">{confPct}%</span>
        <span className="text-xs text-slate-500 font-medium">Threshold: 85%</span>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden p-0.5 border border-slate-200">
        <div
          className={`h-full rounded-full transition-all duration-500 ease-out ${getBarColor(confPct)}`}
          style={{ width: `${Math.min(confPct, 100)}%` }}
        />
      </div>
    </div>
  );
};

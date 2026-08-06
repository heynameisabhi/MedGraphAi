import React from 'react';
import { CheckCircle2, XCircle, Activity } from 'lucide-react';
import { useDiagnosis } from '../../lib/context';

export const ProgressCard: React.FC = () => {
  const { confirmedSymptoms, deniedSymptoms } = useDiagnosis();

  const totalSymptoms = confirmedSymptoms.length + deniedSymptoms.length;

  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2 text-slate-700 font-semibold text-xs uppercase tracking-wider">
          <Activity className="w-4 h-4 text-brand-600" />
          <span>Symptom Tracker</span>
        </div>
        <span className="text-xs font-bold text-slate-600 bg-slate-100 px-2 py-0.5 rounded-full">
          {totalSymptoms} Collected
        </span>
      </div>

      {/* Confirmed Symptoms */}
      <div>
        <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 flex items-center space-x-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
          <span>Confirmed ({confirmedSymptoms.length})</span>
        </h4>
        {confirmedSymptoms.length > 0 ? (
          <div className="flex flex-wrap gap-1.5">
            {confirmedSymptoms.map((sym, idx) => (
              <span
                key={idx}
                className="inline-flex items-center space-x-1 text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-1 rounded-lg"
              >
                <span>✔ {sym}</span>
              </span>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-400 italic">No confirmed symptoms yet</p>
        )}
      </div>

      {/* Denied Symptoms */}
      <div>
        <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 flex items-center space-x-1.5">
          <XCircle className="w-3.5 h-3.5 text-rose-500" />
          <span>Denied ({deniedSymptoms.length})</span>
        </h4>
        {deniedSymptoms.length > 0 ? (
          <div className="flex flex-wrap gap-1.5">
            {deniedSymptoms.map((sym, idx) => (
              <span
                key={idx}
                className="inline-flex items-center space-x-1 text-xs font-medium bg-rose-50 text-rose-800 border border-rose-200 px-2.5 py-1 rounded-lg"
              >
                <span>✖ {sym}</span>
              </span>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-400 italic">No denied symptoms</p>
        )}
      </div>
    </div>
  );
};

import React from 'react';
import { Network } from 'lucide-react';
import { useDiagnosis } from '../../lib/context';

export const DifferentialCard: React.FC = () => {
  const { topDiseases } = useDiagnosis();

  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
      <div className="flex items-center space-x-2 text-slate-700 font-semibold text-xs uppercase tracking-wider mb-3">
        <Network className="w-4 h-4 text-brand-600" />
        <span>Differential Candidates</span>
      </div>

      {topDiseases.length > 0 ? (
        <ul className="space-y-2">
          {topDiseases.slice(0, 5).map((disease, idx) => (
            <li
              key={idx}
              className={`flex items-center justify-between p-2.5 rounded-xl border text-xs font-medium transition-all ${
                idx === 0
                  ? 'bg-brand-50 border-brand-200 text-brand-900 font-bold shadow-xs'
                  : 'bg-slate-50 border-slate-200 text-slate-700'
              }`}
            >
              <div className="flex items-center space-x-2 truncate">
                <span
                  className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold ${
                    idx === 0 ? 'bg-brand-600 text-white' : 'bg-slate-200 text-slate-600'
                  }`}
                >
                  #{idx + 1}
                </span>
                <span className="truncate">{disease}</span>
              </div>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-xs text-slate-400 italic text-center py-4">Awaiting initial symptom input...</p>
      )}
    </div>
  );
};

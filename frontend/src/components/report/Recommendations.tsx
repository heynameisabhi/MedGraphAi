import React from 'react';
import { ListChecks, AlertCircle } from 'lucide-react';

interface RecommendationsProps {
  recommendations: string[];
}

export const Recommendations: React.FC<RecommendationsProps> = ({ recommendations }) => {
  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4">
      <div className="flex items-center space-x-2 text-brand-700 font-bold text-sm">
        <ListChecks className="w-5 h-5 text-brand-600" />
        <h3>Clinical Recommendations & Next Steps</h3>
      </div>

      {recommendations && recommendations.length > 0 ? (
        <ul className="space-y-2.5">
          {recommendations.map((rec, idx) => (
            <li
              key={idx}
              className="flex items-start space-x-3 bg-slate-50 border border-slate-200 p-3.5 rounded-xl text-xs text-slate-800 font-medium leading-relaxed"
            >
              <div className="w-5 h-5 rounded-full bg-brand-100 text-brand-700 flex items-center justify-center font-bold text-[10px] shrink-0 mt-0.5">
                {idx + 1}
              </div>
              <span>{rec}</span>
            </li>
          ))}
        </ul>
      ) : (
        <div className="flex items-center space-x-2 text-slate-500 text-xs italic bg-slate-50 p-4 rounded-xl border border-slate-200">
          <AlertCircle className="w-4 h-4 text-slate-400 shrink-0" />
          <span>Follow standard clinical evaluation protocols for confirmed symptoms.</span>
        </div>
      )}
    </div>
  );
};

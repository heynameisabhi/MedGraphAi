import React from 'react';
import { Award, FileText, Brain, ChevronRight } from 'lucide-react';
import { ClinicalReport } from '../../types';

interface SummaryProps {
  report: ClinicalReport;
}

export const Summary: React.FC<SummaryProps> = ({ report }) => {
  const confPct = Math.round(report.confidence <= 1.0 ? report.confidence * 100 : report.confidence);

  return (
    <div className="space-y-6">
      {/* Top Diagnosis Hero Card */}
      <div className="bg-gradient-to-br from-brand-900 via-brand-800 to-slate-900 text-white rounded-2xl p-6 sm:p-8 shadow-xl relative overflow-hidden">
        <div className="absolute top-0 right-0 -mr-12 -mt-12 w-48 h-48 bg-brand-500/10 rounded-full blur-2xl pointer-events-none"></div>

        <div className="flex items-center space-x-2 text-brand-300 font-semibold text-xs uppercase tracking-wider mb-2">
          <Award className="w-4 h-4 text-amber-400" />
          <span>Primary Diagnostic Candidate</span>
        </div>

        <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between gap-2 mb-4">
          <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">{report.topDiagnosis}</h2>
          <div className="inline-flex items-center space-x-2 bg-emerald-500/20 border border-emerald-400/30 text-emerald-300 px-3 py-1 rounded-full text-xs font-bold w-fit">
            <span>Confidence: {confPct}%</span>
          </div>
        </div>

        <p className="text-slate-300 text-sm leading-relaxed max-w-3xl">{report.summary}</p>
      </div>

      {/* Clinical Reasoning Section */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-3">
        <div className="flex items-center space-x-2 text-brand-700 font-bold text-sm">
          <Brain className="w-5 h-5 text-brand-600" />
          <h3>BioMistral Clinical Reasoning</h3>
        </div>
        <div className="text-slate-700 text-sm leading-relaxed bg-slate-50 border border-slate-200 p-4 rounded-xl">
          <p>{report.reasoning}</p>
        </div>
      </div>

      {/* Alternative Differential Candidates Table */}
      {report.alternatives && report.alternatives.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4">
          <div className="flex items-center space-x-2 text-slate-800 font-bold text-sm">
            <FileText className="w-4 h-4 text-slate-600" />
            <h3>Alternative Differential Candidates</h3>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="bg-slate-100 border-b border-slate-200 text-slate-600 font-bold uppercase tracking-wider">
                  <th className="py-2.5 px-3">Disease Candidate</th>
                  <th className="py-2.5 px-3">Confidence</th>
                  <th className="py-2.5 px-3">Reasoning / Graph Evidence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {report.alternatives.map((alt, idx) => {
                  const altConf = Math.round(alt.confidence <= 1.0 ? alt.confidence * 100 : alt.confidence);
                  return (
                    <tr key={idx} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-3 font-semibold text-slate-900 flex items-center space-x-1.5">
                        <ChevronRight className="w-3.5 h-3.5 text-slate-400" />
                        <span>{alt.disease}</span>
                      </td>
                      <td className="py-3 px-3 font-bold text-slate-700">{altConf}%</td>
                      <td className="py-3 px-3 text-slate-600">{alt.reason || 'Lower symptom coverage.'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

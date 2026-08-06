import React from 'react';
import { Activity, ShieldAlert, RotateCcw, Stethoscope } from 'lucide-react';
import { useDiagnosis } from '../../lib/context';

export const Header: React.FC = () => {
  const { status, resetAssessment } = useDiagnosis();

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-30 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-700 to-brand-500 flex items-center justify-center shadow-md shadow-brand-500/20 text-white">
            <Stethoscope className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-bold text-slate-900 tracking-tight">MedGraph<span className="text-brand-600">AI</span></h1>
              <span className="px-2 py-0.5 text-xs font-semibold bg-brand-50 text-brand-700 rounded-full border border-brand-200">
                v1.0 REST API
              </span>
            </div>
            <p className="text-xs text-slate-500 hidden sm:block">Clinical Decision Support & Knowledge Graph Platform</p>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          <div className="hidden md:flex items-center space-x-2 text-xs font-medium text-slate-600 bg-slate-100 px-3 py-1.5 rounded-lg border border-slate-200">
            <Activity className="w-4 h-4 text-emerald-500 animate-pulse" />
            <span>BioMistral 7B & Neo4j Active</span>
          </div>

          {status !== 'IDLE' && (
            <button
              onClick={resetAssessment}
              className="flex items-center space-x-1.5 text-xs font-semibold text-slate-700 hover:text-brand-600 bg-slate-100 hover:bg-brand-50 px-3 py-1.5 rounded-lg border border-slate-200 transition-colors"
              title="Start New Assessment"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>New Assessment</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
};

export const DisclaimerBanner: React.FC = () => {
  return (
    <div className="bg-amber-50 border-b border-amber-200 text-amber-800 text-xs py-2 px-4 text-center flex items-center justify-center space-x-2">
      <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0" />
      <span>
        <strong>Clinical Support Notice:</strong> MedGraphAI provides decision support using deterministic Knowledge Graph logic. It is not a substitute for professional medical advice or emergency care.
      </span>
    </div>
  );
};

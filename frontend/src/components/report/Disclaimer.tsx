import React from 'react';
import { ShieldAlert, Clock, Cpu } from 'lucide-react';
import { ClinicalReportMetadata } from '../../types';

interface DisclaimerProps {
  disclaimer: string;
  metadata?: ClinicalReportMetadata;
}

export const Disclaimer: React.FC<DisclaimerProps> = ({ disclaimer, metadata }) => {
  return (
    <div className="space-y-4">
      {/* Mandatory Disclaimer Box */}
      <div className="bg-amber-50/80 border border-amber-200 rounded-2xl p-5 text-amber-900 text-xs leading-relaxed space-y-2">
        <div className="flex items-center space-x-2 text-amber-800 font-bold text-xs uppercase tracking-wider">
          <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0" />
          <span>Mandatory Clinical Disclaimer</span>
        </div>
        <p className="font-medium text-amber-900/90">{disclaimer}</p>
      </div>

      {/* Audit Metadata Footer */}
      {metadata && (
        <div className="bg-slate-100/70 border border-slate-200 rounded-xl p-3 px-4 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500 font-medium">
          <div className="flex items-center space-x-1.5">
            <Cpu className="w-3.5 h-3.5 text-slate-400" />
            <span>Model: <strong>{metadata.modelName}</strong> ({metadata.modelVersion})</span>
          </div>

          <div className="flex items-center space-x-1.5">
            <Clock className="w-3.5 h-3.5 text-slate-400" />
            <span>Latency: <strong>{metadata.processingTimeSeconds.toFixed(2)}s</strong></span>
          </div>

          <div>
            <span>Generated: {new Date(metadata.generatedAt).toLocaleString()}</span>
          </div>
        </div>
      )}
    </div>
  );
};

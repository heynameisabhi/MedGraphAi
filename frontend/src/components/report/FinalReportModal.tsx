import React from 'react';
import { Summary } from './Summary';
import { Recommendations } from './Recommendations';
import { Disclaimer } from './Disclaimer';
import { EvidenceCard } from '../diagnosis/EvidenceCard';
import { EmergencyBanner } from '../ui/EmergencyBanner';
import { ReportResponse } from '../../types';
import { FileText, RotateCcw } from 'lucide-react';
import { useDiagnosis } from '../../lib/context';

interface FinalReportModalProps {
  reportData: ReportResponse;
}

export const FinalReportModal: React.FC<FinalReportModalProps> = ({ reportData }) => {
  const { resetAssessment } = useDiagnosis();
  const { report, evidence } = reportData;

  return (
    <div className="space-y-6 max-w-4xl mx-auto py-4">
      <div className="flex items-center justify-between border-b border-slate-200 pb-4">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-brand-600 text-white flex items-center justify-center shadow-md">
            <FileText className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-slate-900">Comprehensive Clinical Report</h2>
            <p className="text-xs text-slate-500">Deterministic Graph Reasoning & BioMistral 7B Synthesis</p>
          </div>
        </div>

        <button
          onClick={resetAssessment}
          className="flex items-center space-x-1.5 text-xs font-semibold text-slate-700 hover:text-brand-600 bg-white hover:bg-brand-50 px-4 py-2 rounded-xl border border-slate-300 transition-colors shadow-xs"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>New Assessment</span>
        </button>
      </div>

      {/* Emergency Warning Banner */}
      <EmergencyBanner warning={reportData.emergencyWarning} />

      {/* 1. Hero Summary & Top Diagnosis */}
      <Summary report={report} />

      {/* 2. Knowledge Graph Evidence Card (Rendered independently from LLM text) */}
      <EvidenceCard
        evidence={evidence}
        topDiagnosis={report.topDiagnosis}
        confidence={report.confidence}
      />

      {/* 3. Clinical Recommendations & Next Steps */}
      <Recommendations recommendations={report.recommendations} />

      {/* 4. Mandatory Clinical Disclaimer & Metadata Footer */}
      <Disclaimer disclaimer={report.disclaimer} metadata={report.metadata} />
    </div>
  );
};

import React, { useState } from 'react';
import { Header, DisclaimerBanner } from './components/ui/Header';
import { ChatWindow } from './components/chat/ChatWindow';
import { ConfidenceCard } from './components/diagnosis/ConfidenceCard';
import { ProgressCard } from './components/diagnosis/ProgressCard';
import { DifferentialCard } from './components/diagnosis/DifferentialCard';
import { FinalReportModal } from './components/report/FinalReportModal';
import { RAGComparePage } from './components/rag/RAGComparePage';
import { DiagnosisProvider, useDiagnosis } from './lib/context';

// ── Page types ────────────────────────────────────────────────────────────────

type ActivePage = 'diagnosis' | 'rag';

// ── Navigation Tab ────────────────────────────────────────────────────────────

const NavTab: React.FC<{
  label: string;
  icon: React.ReactNode;
  active: boolean;
  onClick: () => void;
  id: string;
}> = ({ label, icon, active, onClick, id }) => (
  <button
    id={id}
    onClick={onClick}
    className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold rounded-lg transition-all duration-150
      ${active
        ? 'bg-white text-slate-900 shadow-sm border border-slate-200'
        : 'text-slate-500 hover:text-slate-700 hover:bg-slate-100'
      }`}
  >
    {icon}
    {label}
  </button>
);

// ── Diagnosis Page ────────────────────────────────────────────────────────────

const DiagnosisPage: React.FC = () => {
  const { status, reportResponse } = useDiagnosis();

  if (status === 'COMPLETE' && reportResponse) {
    return (
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <FinalReportModal reportData={reportResponse} />
      </main>
    );
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Interactive Chat Window (col-span-7) */}
        <div className="lg:col-span-7 space-y-4">
          <ChatWindow />
        </div>

        {/* Right Column: Diagnostic Sidebar (col-span-5) */}
        <div className="lg:col-span-5 space-y-5 sticky top-20">
          <ConfidenceCard />
          <ProgressCard />
          <DifferentialCard />
        </div>
      </div>
    </main>
  );
};

// ── Root App ──────────────────────────────────────────────────────────────────

export const App: React.FC = () => {
  const [activePage, setActivePage] = useState<ActivePage>('diagnosis');

  return (
    <DiagnosisProvider>
      <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
        <Header />
        <DisclaimerBanner />

        {/* Page Navigation */}
        <div className="bg-slate-50 border-b border-slate-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-2 flex items-center gap-2">
            <NavTab
              id="nav-diagnosis"
              label="Diagnosis Assistant"
              active={activePage === 'diagnosis'}
              onClick={() => setActivePage('diagnosis')}
              icon={
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              }
            />
            <NavTab
              id="nav-rag-compare"
              label="RAG Comparison"
              active={activePage === 'rag'}
              onClick={() => setActivePage('rag')}
              icon={
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              }
            />
          </div>
        </div>

        {/* Active Page */}
        {activePage === 'diagnosis' ? <DiagnosisPage /> : <RAGComparePage />}
      </div>
    </DiagnosisProvider>
  );
};

export default App;

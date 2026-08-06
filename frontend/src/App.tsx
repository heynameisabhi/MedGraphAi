import React from 'react';
import { Header, DisclaimerBanner } from './components/ui/Header';
import { ChatWindow } from './components/chat/ChatWindow';
import { ConfidenceCard } from './components/diagnosis/ConfidenceCard';
import { ProgressCard } from './components/diagnosis/ProgressCard';
import { DifferentialCard } from './components/diagnosis/DifferentialCard';
import { FinalReportModal } from './components/report/FinalReportModal';
import { DiagnosisProvider, useDiagnosis } from './lib/context';

const MainContent: React.FC = () => {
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

export const App: React.FC = () => {
  return (
    <DiagnosisProvider>
      <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
        <Header />
        <DisclaimerBanner />
        <MainContent />
      </div>
    </DiagnosisProvider>
  );
};

export default App;

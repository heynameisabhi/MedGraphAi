import React, { useRef, useEffect } from 'react';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';
import { InputBox } from './InputBox';
import { useDiagnosis } from '../../lib/context';
import { Stethoscope } from 'lucide-react';

export const ChatWindow: React.FC = () => {
  const {
    messages,
    status,
    isLoading,
    isGeneratingReport,
    startAssessment,
    submitAnswer,
  } = useDiagnosis();

  const chatContainerRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    // Scroll only the inner chat container so mobile viewports never jump to the sidebar cards
    const el = chatContainerRef.current;
    if (el) {
      el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' });
    }
  };

  useEffect(() => {
    if (messages.length > 0 || isLoading || isGeneratingReport) {
      scrollToBottom();
    }
  }, [messages, isLoading, isGeneratingReport]);

  const isIdle = status === 'IDLE';

  return (
    <div className="flex flex-col h-[65vh] min-h-[420px] sm:h-[700px] bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
      {/* Chat Messages Timeline */}
      <div
        ref={chatContainerRef}
        className="flex-1 overflow-y-auto overscroll-contain p-4 sm:p-6 space-y-2 bg-slate-50/50"
      >
        {isIdle ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-6 text-slate-500 my-auto">
            <div className="w-16 h-16 rounded-2xl bg-brand-100 text-brand-600 flex items-center justify-center mb-4 shadow-sm">
              <Stethoscope className="w-8 h-8" />
            </div>
            <h2 className="text-lg font-bold text-slate-900 mb-2">Welcome to MedGraphAI</h2>
            <p className="text-sm text-slate-600 max-w-md mb-6 leading-relaxed">
              Describe your symptoms below to begin a structured clinical assessment powered by our Knowledge Graph & BioMistral 7B.
            </p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <MessageBubble
              key={msg.id}
              message={msg}
              isLatestQuestion={idx === messages.length - 1 && status === 'QUESTION_REQUIRED'}
              onAnswer={submitAnswer}
              disabled={isLoading || isGeneratingReport}
            />
          ))
        )}

        {isLoading && <TypingIndicator />}

        {isGeneratingReport && (
          <div className="flex items-center justify-center p-4 bg-brand-50 border border-brand-200 rounded-xl text-brand-700 text-xs font-semibold space-x-2 animate-pulse my-2">
            <span>Synthesizing BioMistral Clinical Report from Graph Evidence...</span>
          </div>
        )}
      </div>

      {/* Input Box */}
      <InputBox
        onSend={(text) => {
          if (isIdle) {
            startAssessment(text);
          } else {
            const lower = text.trim().toLowerCase();
            if (['no', 'nope', 'nah', 'false', 'n', 'dont', "don't"].includes(lower)) {
              submitAnswer(false);
            } else {
              submitAnswer(true);
            }
          }
        }}
        disabled={isLoading || isGeneratingReport || status === 'COMPLETE'}
        isInitial={isIdle}
      />
    </div>
  );
};

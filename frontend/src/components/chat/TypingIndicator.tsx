import React from 'react';
import { Bot } from 'lucide-react';

export const TypingIndicator: React.FC = () => {
  return (
    <div className="flex w-full space-x-3 justify-start my-3">
      <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-white shrink-0 shadow-sm mt-1">
        <Bot className="w-5 h-5" />
      </div>

      <div className="bg-white border border-slate-200 rounded-2xl rounded-tl-none px-4 py-3 shadow-sm flex items-center space-x-2">
        <span className="text-xs font-medium text-slate-500">Querying Knowledge Graph...</span>
        <div className="flex space-x-1">
          <div className="w-1.5 h-1.5 bg-brand-500 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
          <div className="w-1.5 h-1.5 bg-brand-500 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
          <div className="w-1.5 h-1.5 bg-brand-500 rounded-full animate-bounce"></div>
        </div>
      </div>
    </div>
  );
};

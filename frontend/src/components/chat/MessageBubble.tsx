import React from 'react';
import { Bot, User, CheckCircle2, XCircle } from 'lucide-react';
import { ChatMessage } from '../../types';

interface MessageBubbleProps {
  message: ChatMessage;
  isLatestQuestion?: boolean;
  onAnswer?: (answer: boolean) => void;
  disabled?: boolean;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  message,
  isLatestQuestion = false,
  onAnswer,
  disabled = false,
}) => {
  const isSystem = message.sender === 'system';

  return (
    <div className={`flex w-full space-x-3 ${isSystem ? 'justify-start' : 'justify-end'} my-3`}>
      {isSystem && (
        <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-white shrink-0 shadow-sm mt-1">
          <Bot className="w-5 h-5" />
        </div>
      )}

      <div className={`max-w-xl flex flex-col ${isSystem ? 'items-start' : 'items-end'}`}>
        <div
          className={`rounded-2xl px-4 py-3 text-sm shadow-sm leading-relaxed ${
            isSystem
              ? 'bg-white text-slate-800 border border-slate-200 rounded-tl-none'
              : 'bg-brand-600 text-white rounded-tr-none font-medium'
          }`}
        >
          <p>{message.text}</p>

          {/* Interactive Yes / No action buttons for active system question */}
          {isSystem && message.isQuestion && isLatestQuestion && onAnswer && (
            <div className="mt-3 pt-3 border-t border-slate-100 flex items-center space-x-3">
              <button
                onClick={() => onAnswer(true)}
                disabled={disabled}
                className="flex-1 flex items-center justify-center space-x-2 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-semibold text-xs py-2 px-4 rounded-xl transition-all shadow-sm hover:shadow-emerald-600/20 active:scale-95"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>Yes</span>
              </button>
              <button
                onClick={() => onAnswer(false)}
                disabled={disabled}
                className="flex-1 flex items-center justify-center space-x-2 bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white font-semibold text-xs py-2 px-4 rounded-xl transition-all shadow-sm hover:shadow-rose-600/20 active:scale-95"
              >
                <XCircle className="w-4 h-4" />
                <span>No</span>
              </button>
            </div>
          )}
        </div>

        <span className="text-[10px] text-slate-400 mt-1 px-1">{message.timestamp}</span>
      </div>

      {!isSystem && (
        <div className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center text-white shrink-0 shadow-sm mt-1">
          <User className="w-5 h-5" />
        </div>
      )}
    </div>
  );
};

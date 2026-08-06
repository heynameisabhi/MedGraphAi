import React, { useState, FormEvent } from 'react';
import { Send, Sparkles } from 'lucide-react';

interface InputBoxProps {
  onSend: (text: string) => void;
  disabled?: boolean;
  placeholder?: string;
  isInitial?: boolean;
}

const SAMPLE_PROMPTS = [
  "I have fever and cough.",
  "I have severe headache and fever with neck stiffness.",
  "I have chest pain and shortness of breath.",
  "I have abdominal pain and vomiting.",
];

export const InputBox: React.FC<InputBoxProps> = ({
  onSend,
  disabled = false,
  placeholder = "Describe symptoms (e.g. 'I have fever and cough')...",
  isInitial = false,
}) => {
  const [text, setText] = useState('');

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (text.trim() && !disabled) {
      onSend(text.trim());
      setText('');
    }
  };

  const handlePillClick = (sample: string) => {
    if (!disabled) {
      onSend(sample);
    }
  };

  return (
    <div className="w-full bg-white border-t border-slate-200 p-4 shadow-lg rounded-b-2xl">
      {isInitial && (
        <div className="mb-3">
          <div className="flex items-center space-x-1.5 text-xs font-semibold text-slate-500 mb-2">
            <Sparkles className="w-3.5 h-3.5 text-brand-500" />
            <span>Example symptom prompts:</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {SAMPLE_PROMPTS.map((sample, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => handlePillClick(sample)}
                disabled={disabled}
                className="text-xs bg-slate-100 hover:bg-brand-50 hover:text-brand-700 text-slate-700 border border-slate-200 hover:border-brand-300 px-3 py-1.5 rounded-full transition-all text-left disabled:opacity-50"
              >
                "{sample}"
              </button>
            ))}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex items-center space-x-2">
        <input
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={disabled}
          placeholder={placeholder}
          className="flex-1 bg-slate-50 border border-slate-300 focus:border-brand-500 focus:bg-white focus:ring-2 focus:ring-brand-500/20 text-slate-900 text-sm rounded-xl px-4 py-3 outline-none transition-all disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={!text.trim() || disabled}
          className="bg-brand-600 hover:bg-brand-700 disabled:bg-slate-300 text-white font-semibold text-sm px-5 py-3 rounded-xl transition-all shadow-md shadow-brand-600/20 active:scale-95 shrink-0 flex items-center space-x-2"
        >
          <span>Send</span>
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};

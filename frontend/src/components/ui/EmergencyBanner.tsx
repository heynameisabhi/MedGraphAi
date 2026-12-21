import React from 'react';
import { AlertTriangle, PhoneCall } from 'lucide-react';
import { EmergencyWarning } from '../../types';

interface EmergencyBannerProps {
  warning?: EmergencyWarning | null;
  className?: string;
}

export const EmergencyBanner: React.FC<EmergencyBannerProps> = ({ warning, className = '' }) => {
  if (!warning || !warning.is_emergency) return null;

  const isCritical = warning.severity === 'critical';

  return (
    <div
      role="alert"
      className={`rounded-2xl border-2 px-5 py-4 shadow-sm ${
        isCritical
          ? 'bg-red-50 border-red-400 text-red-900'
          : 'bg-amber-50 border-amber-400 text-amber-900'
      } ${className}`}
    >
      <div className="flex items-start gap-3">
        <div
          className={`w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 ${
            isCritical ? 'bg-red-600 text-white' : 'bg-amber-500 text-white'
          }`}
        >
          {isCritical ? <PhoneCall className="w-5 h-5" /> : <AlertTriangle className="w-5 h-5" />}
        </div>

        <div className="flex-1 space-y-1.5">
          <p className="text-sm font-bold leading-snug">{warning.title}</p>
          <p className="text-xs leading-relaxed opacity-95">{warning.message}</p>
          <p className="text-xs font-semibold leading-relaxed">{warning.action}</p>

          {warning.matched_indicators && warning.matched_indicators.length > 0 && (
            <div className="flex flex-wrap gap-1.5 pt-1">
              {warning.matched_indicators.map((item) => (
                <span
                  key={item}
                  className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${
                    isCritical
                      ? 'bg-red-100 border-red-200 text-red-800'
                      : 'bg-amber-100 border-amber-200 text-amber-800'
                  }`}
                >
                  {item}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

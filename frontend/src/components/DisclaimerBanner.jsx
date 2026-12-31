import React from 'react';
import { Info } from 'lucide-react';

export default function DisclaimerBanner({ text }) {
  return (
    <div className="rounded-xl border border-amber-400/20 bg-amber-500/5 px-4 py-3 text-xs text-slate-300 flex items-start gap-2.5">
      <Info className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
      <p className="leading-relaxed">
        {text ||
          'Vedic astrology is a traditional cultural and interpretive belief system, not scientifically established predictive certainty. Interpretations never guarantee future outcomes in marriage, career, health, or finance.'}
      </p>
    </div>
  );
}

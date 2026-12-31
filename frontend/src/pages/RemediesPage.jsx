import React, { useEffect, useState } from 'react';
import { Leaf } from 'lucide-react';
import { apiFetch } from '../services/api';
import DisclaimerBanner from '../components/DisclaimerBanner';

export default function RemediesPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    apiFetch('/api/remedies').then(setData).catch(() => {});
  }, []);

  if (!data) return <div className="text-sm text-amber-300">Loading traditional remedies...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Traditional Vedic Remedies</h1>
        <p className="text-xs text-slate-400">Mantras, prayers, charitable actions, lifestyle mindfulness, and educational gemstone context.</p>
      </div>

      <DisclaimerBanner text={data.disclaimer} />

      {data.personalized_focus_planets?.length > 0 && (
        <div className="cosmic-card rounded-2xl p-4 text-xs text-amber-200">
          Based on your current Mahadasha & chart Dosha notes, highlighted focus planets:{' '}
          <strong>{data.personalized_focus_planets.join(', ')}</strong>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {(data.remedies || []).map((r) => (
          <div key={r.planet} className="cosmic-card rounded-2xl p-5 space-y-2.5 text-xs">
            <h3 className="text-base font-semibold text-amber-300 flex items-center gap-2">
              <Leaf className="w-4 h-4 text-emerald-300" /> {r.planet}
            </h3>
            <p><strong className="text-white">Mantra:</strong> <span className="text-slate-300">{r.mantra}</span></p>
            <p><strong className="text-white">Traditional Prayer:</strong> <span className="text-slate-300">{r.prayer}</span></p>
            <p><strong className="text-white">Charity (Daan):</strong> <span className="text-slate-300">{r.charity}</span></p>
            <p><strong className="text-white">Spiritual Practice:</strong> <span className="text-slate-300">{r.spiritual_practice}</span></p>
            <p><strong className="text-white">Lifestyle Guidance:</strong> <span className="text-slate-300">{r.lifestyle}</span></p>
            <p className="pt-2 border-t border-white/10 text-slate-400 italic">{r.gemstone_info}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

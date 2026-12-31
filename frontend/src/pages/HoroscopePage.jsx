import React, { useEffect, useState } from 'react';
import { apiFetch } from '../services/api';
import DisclaimerBanner from '../components/DisclaimerBanner';

const PERIODS = [
  { key: 'daily', label: 'Daily' },
  { key: 'tomorrow', label: 'Tomorrow' },
  { key: 'weekly', label: 'Weekly' },
  { key: 'monthly', label: 'Monthly' },
  { key: 'yearly', label: 'Yearly' },
];

export default function HoroscopePage() {
  const [period, setPeriod] = useState('daily');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    apiFetch(`/api/horoscope?period=${period}`, { skipAuth: true })
      .then(setData)
      .finally(() => setLoading(false));
  }, [period]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Vedic Rashi Horoscope</h1>
          <p className="text-xs text-slate-400">
            Real planetary transit (Gochar) interpretations across all 12 Moon Rashis.
          </p>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {PERIODS.map((p) => (
            <button
              key={p.key}
              onClick={() => setPeriod(p.key)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-medium ${
                period === p.key ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'bg-white/5 text-slate-300'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {data?.distinction_notice && <DisclaimerBanner text={data.distinction_notice} />}

      {loading ? (
        <p className="text-sm text-amber-300">Calculating planetary transits...</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {(data?.horoscopes || []).map((h) => (
            <div key={h.rashi} className="cosmic-card rounded-2xl p-5 space-y-2.5">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-semibold text-amber-300">
                  {h.rashi} ({h.english})
                </h3>
                <span className="text-[11px] text-slate-400">Lord: {h.lord}</span>
              </div>
              <p className="text-xs text-slate-200 leading-relaxed">{h.overview}</p>
              <div className="pt-2 border-t border-white/5 space-y-1.5 text-[11px] text-slate-300">
                <p><strong className="text-amber-200">Career:</strong> {h.career}</p>
                <p><strong className="text-purple-200">Relationships:</strong> {h.relationships}</p>
                <p><strong className="text-emerald-200">Finance:</strong> {h.finance}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

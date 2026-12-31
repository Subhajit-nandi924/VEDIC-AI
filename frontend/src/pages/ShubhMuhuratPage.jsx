import React, { useEffect, useState } from 'react';
import { Sparkles, Clock, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { apiFetch } from '../services/api';
import LocationSearchInput from '../components/LocationSearchInput';
import DisclaimerBanner from '../components/DisclaimerBanner';

export default function ShubhMuhuratPage() {
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().slice(0, 10));
  const [loc, setLoc] = useState({
    city: 'Kolkata',
    country: 'India',
    latitude: 22.5726,
    longitude: 88.3639,
    timezone: 'Asia/Kolkata',
  });
  const [data, setData] = useState(null);
  const [tab, setTab] = useState('day');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const qs = new URLSearchParams({
      date: selectedDate,
      lat: String(loc.latitude),
      lon: String(loc.longitude),
      tz: loc.timezone,
      city: `${loc.city}, ${loc.country}`,
    });
    apiFetch(`/api/muhurat?${qs.toString()}`)
      .then(setData)
      .finally(() => setLoading(false));
  }, [selectedDate, loc]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Shubh Muhurat & Choghadiya</h1>
        <p className="text-xs text-slate-400">
          Astronomical Choghadiya, Planetary Horas, Brahma/Abhijit/Godhuli Muhurat, and event timing guidance.
        </p>
      </div>

      <div className="cosmic-card rounded-2xl p-5 grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Select Date</label>
          <input
            type="date"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Location</label>
          <LocationSearchInput value={`${loc.city}, ${loc.country}`} onSelect={setLoc} />
        </div>
      </div>

      {loading || !data ? (
        <div className="cosmic-card rounded-2xl p-8 text-center text-sm text-amber-300 animate-pulse">
          Calculating Choghadiya & Planetary Horas...
        </div>
      ) : (
        <>
          {/* Key Muhurats */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            <div className="cosmic-card rounded-2xl p-4">
              <p className="text-[11px] text-slate-400">Brahma Muhurat</p>
              <p className="text-sm font-semibold text-amber-300 mt-1">{data.key_muhurats.brahma_muhurat}</p>
            </div>
            <div className="cosmic-card rounded-2xl p-4">
              <p className="text-[11px] text-slate-400">Abhijit Muhurat</p>
              <p className="text-sm font-semibold text-emerald-300 mt-1">{data.key_muhurats.abhijit_muhurat}</p>
            </div>
            <div className="cosmic-card rounded-2xl p-4">
              <p className="text-[11px] text-slate-400">Godhuli Muhurat</p>
              <p className="text-sm font-semibold text-purple-200 mt-1">{data.key_muhurats.godhuli_muhurat}</p>
            </div>
            <div className="cosmic-card rounded-2xl p-4 border-rose-500/25">
              <p className="text-[11px] text-rose-300 flex items-center gap-1">
                <AlertTriangle className="w-3 h-3" /> Rahu Kaal (Avoid)
              </p>
              <p className="text-sm font-semibold text-white mt-1">{data.key_muhurats.rahu_kaal_avoid}</p>
            </div>
          </div>

          {/* Event Guidance */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.event_guidance.map((ev) => (
              <div key={ev.category} className="cosmic-card rounded-2xl p-5 space-y-2 text-xs">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4 text-amber-400" /> {ev.category}
                  </h3>
                  <span className="px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 text-[10px]">
                    {ev.status}
                  </span>
                </div>
                <p className="text-slate-300">{ev.note}</p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {ev.best_windows.map((w) => (
                    <span key={w} className="px-2 py-1 rounded-lg bg-white/[0.04] border border-white/10 text-amber-200">
                      {w}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* Choghadiya & Hora Tabs */}
          <div className="cosmic-card rounded-2xl p-5 space-y-4">
            <div className="flex flex-wrap gap-2">
              {[
                { k: 'day', l: 'Day Choghadiya' },
                { k: 'night', l: 'Night Choghadiya' },
                { k: 'hora', l: 'Planetary Horas' },
              ].map((t) => (
                <button
                  key={t.k}
                  onClick={() => setTab(t.k)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-medium ${
                    tab === t.k ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'bg-white/5 text-slate-300'
                  }`}
                >
                  {t.l}
                </button>
              ))}
            </div>

            {tab !== 'hora' ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
                {(tab === 'day' ? data.day_choghadiya : data.night_choghadiya).map((slot, idx) => (
                  <div
                    key={`${slot.name}-${idx}`}
                    className={`p-3 rounded-xl border ${
                      slot.auspicious ? 'bg-emerald-500/10 border-emerald-400/25' : 'bg-white/[0.02] border-white/10'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <strong className="text-white">{slot.name}</strong>
                      {slot.auspicious && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />}
                    </div>
                    <p className="text-amber-200 mt-1 flex items-center gap-1">
                      <Clock className="w-3 h-3" /> {slot.time}
                    </p>
                    <p className="text-[11px] text-slate-400 mt-0.5">{slot.quality}</p>
                  </div>
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
                {data.planetary_horas.map((h) => (
                  <div key={h.hora_number} className="p-3 rounded-xl bg-white/[0.03] border border-white/10">
                    <div className="flex justify-between font-semibold">
                      <span className="text-amber-300">Hora #{h.hora_number} · {h.planet}</span>
                      <span className="text-slate-300">{h.time}</span>
                    </div>
                    <p className="text-slate-400 mt-1">{h.favorable_for}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          <DisclaimerBanner />
        </>
      )}
    </div>
  );
}

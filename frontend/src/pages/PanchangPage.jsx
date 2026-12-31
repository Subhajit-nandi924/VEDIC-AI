import React, { useEffect, useState } from 'react';
import { Calendar, Sunrise, Sunset, Moon, Clock } from 'lucide-react';
import { apiFetch } from '../services/api';
import LocationSearchInput from '../components/LocationSearchInput';

export default function PanchangPage() {
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().slice(0, 10));
  const [loc, setLoc] = useState({
    city: 'Kolkata',
    country: 'India',
    latitude: 22.5726,
    longitude: 88.3639,
    timezone: 'Asia/Kolkata',
  });
  const [panchang, setPanchang] = useState(null);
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
    apiFetch(`/api/panchang?${qs.toString()}`, { skipAuth: true })
      .then(setPanchang)
      .finally(() => setLoading(false));
  }, [selectedDate, loc]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Daily Vedic Panchang</h1>
        <p className="text-xs text-slate-400">
          Astronomically computed Tithi, Vara, Nakshatra, Yoga, Karana, Sun/Moon rise & set, and Vedic Muhurats.
        </p>
      </div>

      <div className="cosmic-card rounded-2xl p-5 grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Date</label>
          <input
            type="date"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Location</label>
          <LocationSearchInput
            value={`${loc.city}, ${loc.country}`}
            onSelect={(picked) => setLoc(picked)}
          />
        </div>
      </div>

      {loading || !panchang ? (
        <p className="text-sm text-amber-300">Computing astronomical Panchang...</p>
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            {[
              { label: 'Tithi', value: panchang.tithi?.name, sub: `${panchang.tithi?.elapsed_percent}% elapsed` },
              { label: 'Vara', value: panchang.vara?.name, sub: `Lord: ${panchang.vara?.lord}` },
              { label: 'Nakshatra', value: `${panchang.nakshatra?.name} (P${panchang.nakshatra?.pada})`, sub: `Lord: ${panchang.nakshatra?.lord}` },
              { label: 'Yoga', value: panchang.yoga?.name, sub: `Nitya Yoga #${panchang.yoga?.number}` },
              { label: 'Karana', value: panchang.karana?.name, sub: 'Half-Tithi' },
            ].map((item) => (
              <div key={item.label} className="cosmic-card rounded-2xl p-4">
                <p className="text-[11px] text-slate-400">{item.label}</p>
                <p className="text-sm font-semibold text-amber-200 mt-1">{item.value}</p>
                <p className="text-[10px] text-slate-400 mt-0.5">{item.sub}</p>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="cosmic-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                <Calendar className="w-4 h-4 text-amber-400" /> Solar & Lunar Timings ({panchang.location})
              </h3>
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-white/[0.03] flex items-center gap-2.5">
                  <Sunrise className="w-4 h-4 text-amber-300" />
                  <div><span className="text-slate-400 block">Sunrise</span><strong className="text-white">{panchang.sunrise}</strong></div>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.03] flex items-center gap-2.5">
                  <Sunset className="w-4 h-4 text-orange-300" />
                  <div><span className="text-slate-400 block">Sunset</span><strong className="text-white">{panchang.sunset}</strong></div>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.03] flex items-center gap-2.5">
                  <Moon className="w-4 h-4 text-purple-300" />
                  <div><span className="text-slate-400 block">Moonrise</span><strong className="text-white">{panchang.moonrise}</strong></div>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.03] flex items-center gap-2.5">
                  <Moon className="w-4 h-4 text-slate-400" />
                  <div><span className="text-slate-400 block">Moonset</span><strong className="text-white">{panchang.moonset}</strong></div>
                </div>
              </div>
            </div>

            <div className="cosmic-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                <Clock className="w-4 h-4 text-purple-300" /> Auspicious & Caution Muhurats
              </h3>
              <div className="space-y-2 text-xs">
                <div className="flex justify-between p-2.5 rounded-xl bg-emerald-500/10 border border-emerald-400/20">
                  <span className="text-emerald-200 font-medium">Abhijit Muhurat (Auspicious)</span>
                  <span className="text-white font-semibold">{panchang.abhijit_muhurat}</span>
                </div>
                <div className="flex justify-between p-2.5 rounded-xl bg-rose-500/10 border border-rose-400/20">
                  <span className="text-rose-200 font-medium">Rahu Kaal</span>
                  <span className="text-white font-semibold">{panchang.rahu_kaal}</span>
                </div>
                <div className="flex justify-between p-2.5 rounded-xl bg-white/[0.03]">
                  <span className="text-slate-300">Yamaganda</span>
                  <span className="text-white">{panchang.yamaganda}</span>
                </div>
                <div className="flex justify-between p-2.5 rounded-xl bg-white/[0.03]">
                  <span className="text-slate-300">Gulika Kaal</span>
                  <span className="text-white">{panchang.gulika_kaal}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

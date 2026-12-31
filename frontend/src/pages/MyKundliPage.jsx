import React, { useEffect, useState } from 'react';
import { Download, Sparkles, Trash2 } from 'lucide-react';
import { apiFetch, downloadProtectedFile } from '../services/api';
import { useAuth } from '../context/AuthContext';
import LocationSearchInput from '../components/LocationSearchInput';
import KundliChartSVG from '../components/KundliChartSVG';
import DisclaimerBanner from '../components/DisclaimerBanner';

const CHART_TABS = [
  { key: 'D1', label: 'D1 Rashi' },
  { key: 'D9', label: 'D9 Navamsa' },
  { key: 'D10', label: 'D10 Dashamsa' },
  { key: 'D7', label: 'D7 Saptamsa' },
  { key: 'D12', label: 'D12 Dwadashamsa' },
  { key: 'Moon', label: 'Moon Chart' },
  { key: 'Bhava', label: 'Bhava Chart' },
];

export default function MyKundliPage() {
  const { user } = useAuth();
  const [form, setForm] = useState({
    label: 'Primary Birth Chart',
    full_name: user?.full_name || '',
    date_of_birth: '1997-04-14',
    time_of_birth: '08:15',
    birth_city: 'Kolkata',
    birth_state: 'West Bengal',
    birth_country: 'India',
    latitude: 22.5726,
    longitude: 88.3639,
    timezone: 'Asia/Kolkata',
    ayanamsa: 'LAHIRI',
    is_primary: true,
  });
  const [savedList, setSavedList] = useState([]);
  const [activeReport, setActiveReport] = useState(null);
  const [activeChartKey, setActiveChartKey] = useState('D1');
  const [chartStyle, setChartStyle] = useState('north');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchSaved = async () => {
    try {
      const data = await apiFetch('/api/kundli/my');
      const list = data.kundlis || [];
      setSavedList(list);
      if (list.length > 0 && !activeReport) {
        setActiveReport(list[0]);
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    fetchSaved();
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const report = await apiFetch('/api/kundli/generate', {
        method: 'POST',
        body: form,
      });
      setActiveReport(report);
      await fetchSaved();
    } catch (err) {
      setError(err.message || 'Failed to generate Kundli');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    await apiFetch(`/api/kundli/${id}`, { method: 'DELETE' });
    const next = savedList.filter((k) => k.id !== id);
    setSavedList(next);
    if (activeReport?.id === id) {
      setActiveReport(next[0] || null);
    }
  };

  const handlePdfDownload = async () => {
    if (!activeReport) return;
    await downloadProtectedFile(
      `/api/kundli/${activeReport.id}/pdf`,
      `${activeReport.title.replace(/\s+/g, '_')}.pdf`
    );
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">My Vedic Kundli Generator</h1>
        <p className="text-xs text-slate-400">
          Real Sidereal Lahiri calculations with D1, D9, D10, D7, D12, Moon & Bhava charts, House Lords, Yogas & PDF export.
        </p>
      </div>

      {/* Birth Details Form */}
      <form onSubmit={handleGenerate} className="cosmic-card rounded-2xl p-5 sm:p-6 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs text-slate-300 mb-1">Full Name</label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder="Enter person's full name"
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-300 mb-1">Date of Birth</label>
            <input
              type="date"
              required
              value={form.date_of_birth}
              onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-300 mb-1">Exact Time of Birth</label>
            <input
              type="time"
              required
              value={form.time_of_birth}
              onChange={(e) => setForm({ ...form, time_of_birth: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-300 mb-1">Ayanamsa</label>
            <select
              value={form.ayanamsa}
              onChange={(e) => setForm({ ...form, ayanamsa: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
            >
              <option value="LAHIRI">Lahiri (Chitrapaksha)</option>
              <option value="KP">KP (Krishnamurti)</option>
              <option value="RAMAN">B.V. Raman</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-end">
          <div className="lg:col-span-5">
            <label className="block text-xs text-slate-300 mb-1">Birth City Search</label>
            <LocationSearchInput
              value={`${form.birth_city}${form.birth_state ? ', ' + form.birth_state : ''}, ${form.birth_country}`}
              onSelect={(loc) =>
                setForm({
                  ...form,
                  birth_city: loc.city,
                  birth_state: loc.state,
                  birth_country: loc.country,
                  latitude: loc.latitude,
                  longitude: loc.longitude,
                  timezone: loc.timezone,
                })
              }
            />
          </div>
          <div className="lg:col-span-2">
            <label className="block text-xs text-slate-400 mb-1">Latitude</label>
            <input
              type="number"
              step="0.0001"
              value={form.latitude}
              onChange={(e) => setForm({ ...form, latitude: parseFloat(e.target.value) || 0 })}
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-white/15 text-xs text-white"
            />
          </div>
          <div className="lg:col-span-2">
            <label className="block text-xs text-slate-400 mb-1">Longitude</label>
            <input
              type="number"
              step="0.0001"
              value={form.longitude}
              onChange={(e) => setForm({ ...form, longitude: parseFloat(e.target.value) || 0 })}
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-white/15 text-xs text-white"
            />
          </div>
          <div className="lg:col-span-3">
            <label className="block text-xs text-slate-400 mb-1">Time Zone</label>
            <input
              type="text"
              value={form.timezone}
              onChange={(e) => setForm({ ...form, timezone: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-white/15 text-xs text-white"
            />
          </div>
        </div>

        {error && <p className="text-xs text-rose-400">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm inline-flex items-center gap-2"
        >
          <Sparkles className="w-4 h-4" />
          {loading ? 'Calculating & Saving...' : 'Calculate & Save Kundli'}
        </button>
      </form>

      {/* Saved Kundlis selector */}
      {savedList.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {savedList.map((item) => (
            <div
              key={item.id}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs border cursor-pointer ${
                activeReport?.id === item.id
                  ? 'bg-amber-400/20 border-amber-400 text-amber-200'
                  : 'bg-white/[0.03] border-white/10 text-slate-300'
              }`}
              onClick={() => setActiveReport(item)}
            >
              <span>{item.title}</span>
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  handleDelete(item.id);
                }}
                className="text-slate-400 hover:text-rose-400"
                title="Delete Kundli"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Active Report Display */}
      {activeReport && (
        <div className="space-y-6">
          <div className="cosmic-card rounded-2xl p-5 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-lg font-semibold text-amber-300">{activeReport.title}</h2>
                <p className="text-xs text-slate-400">
                  Ayanamsa: {activeReport.ayanamsa} ({activeReport.ayanamsa_value}°) · Lagna: {activeReport.ascendant_sign} · Moon: {activeReport.moon_sign} ({activeReport.moon_nakshatra} P{activeReport.moon_pada})
                </p>
              </div>
              <div className="flex items-center gap-2">
                <div className="inline-flex rounded-lg border border-amber-400/25 overflow-hidden text-xs">
                  <button
                    onClick={() => setChartStyle('north')}
                    className={`px-3 py-1.5 ${chartStyle === 'north' ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'text-slate-300'}`}
                  >
                    North Indian
                  </button>
                  <button
                    onClick={() => setChartStyle('south')}
                    className={`px-3 py-1.5 ${chartStyle === 'south' ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'text-slate-300'}`}
                  >
                    South Indian
                  </button>
                </div>
                <button
                  onClick={handlePdfDownload}
                  className="px-3.5 py-1.5 rounded-lg bg-purple-700/70 hover:bg-purple-600 text-white text-xs font-medium inline-flex items-center gap-1.5"
                >
                  <Download className="w-3.5 h-3.5" /> PDF Report
                </button>
              </div>
            </div>

            <div className="flex flex-wrap gap-1.5">
              {CHART_TABS.map((t) => (
                <button
                  key={t.key}
                  onClick={() => setActiveChartKey(t.key)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-medium ${
                    activeChartKey === t.key
                      ? 'bg-amber-400 text-cosmic-950 font-semibold'
                      : 'bg-white/5 text-slate-300 hover:bg-white/10'
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
              <div className="lg:col-span-5">
                <KundliChartSVG
                  chart={activeReport.charts?.[activeChartKey]}
                  styleType={chartStyle}
                  title={activeReport.charts?.[activeChartKey]?.title}
                />
              </div>

              <div className="lg:col-span-7 overflow-x-auto">
                <h3 className="text-sm font-semibold text-white mb-2">12 Houses & Lords</h3>
                <table className="w-full text-xs text-left border-collapse">
                  <thead>
                    <tr className="border-b border-white/10 text-amber-300">
                      <th className="py-2 pr-3">House</th>
                      <th className="py-2 pr-3">Sign</th>
                      <th className="py-2 pr-3">Lord</th>
                      <th className="py-2 pr-3">Lord Placed</th>
                      <th className="py-2">Planets</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(activeReport.charts?.house_lords || []).map((hl) => (
                      <tr key={hl.house} className="border-b border-white/5 text-slate-300">
                        <td className="py-1.5 pr-3 font-medium text-white">H{hl.house}</td>
                        <td className="py-1.5 pr-3">{hl.sign}</td>
                        <td className="py-1.5 pr-3">{hl.lord}</td>
                        <td className="py-1.5 pr-3">H{hl.lord_placed_in_house}</td>
                        <td className="py-1.5 text-amber-200">{hl.occupants?.join(', ') || '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Planetary Positions Table */}
          <div className="cosmic-card rounded-2xl p-5 overflow-x-auto">
            <h3 className="text-base font-semibold text-white mb-3">Planetary Positions, Nakshatras & Aspects</h3>
            <table className="w-full text-xs text-left border-collapse min-w-[680px]">
              <thead>
                <tr className="border-b border-white/10 text-amber-300">
                  <th className="py-2 pr-3">Planet</th>
                  <th className="py-2 pr-3">Sign</th>
                  <th className="py-2 pr-3">Degree</th>
                  <th className="py-2 pr-3">House</th>
                  <th className="py-2 pr-3">Nakshatra (Pada)</th>
                  <th className="py-2 pr-3">Dignity</th>
                  <th className="py-2 pr-3">Motion</th>
                  <th className="py-2">Aspects Houses</th>
                </tr>
              </thead>
              <tbody>
                {(activeReport.planets || []).map((p) => (
                  <tr key={p.planet_name} className="border-b border-white/5 text-slate-200">
                    <td className="py-2 pr-3 font-semibold text-white">{p.planet_name}</td>
                    <td className="py-2 pr-3">{p.sign}</td>
                    <td className="py-2 pr-3">{Number(p.degree_in_sign).toFixed(2)}°</td>
                    <td className="py-2 pr-3">House {p.house}</td>
                    <td className="py-2 pr-3">{p.nakshatra} (P{p.nakshatra_pada})</td>
                    <td className="py-2 pr-3">{p.dignity}</td>
                    <td className="py-2 pr-3">
                      {p.is_retrograde ? <span className="text-amber-300">Retrograde (R)</span> : 'Direct'}
                    </td>
                    <td className="py-2 text-slate-400">{(p.aspects?.houses || []).map((h) => `H${h}`).join(', ')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Yogas & Doshas */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="cosmic-card rounded-2xl p-5 space-y-2.5">
              <h3 className="text-sm font-semibold text-amber-300">Vedic Yogas</h3>
              {(activeReport.yogas_doshas?.yogas || []).map((y) => (
                <div key={y.name} className="p-3 rounded-xl bg-white/[0.03] text-xs">
                  <span className="font-semibold text-white">{y.name}</span>{' '}
                  <span className={y.present ? 'text-emerald-300' : 'text-slate-500'}>({y.strength})</span>
                  <p className="text-slate-400 mt-1">{y.explanation}</p>
                </div>
              ))}
            </div>
            <div className="cosmic-card rounded-2xl p-5 space-y-2.5">
              <h3 className="text-sm font-semibold text-amber-300">Doshas & Sade Sati</h3>
              {(activeReport.yogas_doshas?.doshas || []).map((d) => (
                <div key={d.name} className="p-3 rounded-xl bg-white/[0.03] text-xs">
                  <span className="font-semibold text-white">{d.name}</span>{' '}
                  <span className={d.present ? 'text-amber-300' : 'text-emerald-300'}>({d.severity})</span>
                  <p className="text-slate-400 mt-1">{d.explanation}</p>
                </div>
              ))}
            </div>
          </div>

          <DisclaimerBanner />
        </div>
      )}
    </div>
  );
}

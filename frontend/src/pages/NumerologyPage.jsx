import React, { useEffect, useState } from 'react';
import { Hash, Download } from 'lucide-react';
import { apiFetch, downloadProtectedFile } from '../services/api';
import { useAuth } from '../context/AuthContext';
import DisclaimerBanner from '../components/DisclaimerBanner';

export default function NumerologyPage() {
  const { user } = useAuth();
  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    date_of_birth: '1996-08-15',
    target_year: new Date().getFullYear(),
  });
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const loadHistory = () => {
    apiFetch('/api/numerology/my').then((d) => setHistory(d.reports || [])).catch(() => {});
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await apiFetch('/api/numerology/calculate', { method: 'POST', body: form });
      setResult(data);
      loadHistory();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Vedic & Chaldean Numerology</h1>
        <p className="text-xs text-slate-400">
          Calculate Mulank (Birth Number), Bhagyank (Destiny), Chaldean & Pythagorean Name Numbers, Personal Year, and Lo Shu Grid.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="cosmic-card rounded-2xl p-5 grid grid-cols-1 sm:grid-cols-4 gap-4 items-end">
        <div className="sm:col-span-2">
          <label className="block text-xs text-slate-300 mb-1">Full Name</label>
          <input
            type="text"
            required
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            placeholder="Enter full name"
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Date of Birth</label>
          <input
            type="date"
            required
            value={form.date_of_birth}
            onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="py-2.5 px-4 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm inline-flex items-center justify-center gap-1.5"
        >
          <Hash className="w-4 h-4" /> {loading ? 'Calculating...' : 'Calculate'}
        </button>
      </form>

      {result && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 lg:grid-cols-5 gap-3">
            {[
              { label: 'Mulank (Birth)', val: result.mulank, sub: result.interpretations.mulank.planet },
              { label: 'Bhagyank (Destiny)', val: result.bhagyank, sub: result.interpretations.bhagyank.planet },
              { label: 'Chaldean Name #', val: result.name_number_chaldean, sub: `Compound ${result.name_number_chaldean_compound}` },
              { label: 'Pythagorean Name #', val: result.name_number_pythagorean, sub: 'Expression' },
              { label: `Personal Year (${result.target_year})`, val: result.personal_year, sub: result.interpretations.personal_year_theme.planet },
            ].map((c) => (
              <div key={c.label} className="cosmic-card rounded-2xl p-4">
                <p className="text-[11px] text-slate-400">{c.label}</p>
                <p className="font-display text-2xl font-bold text-amber-300 mt-1">{c.val}</p>
                <p className="text-[10px] text-purple-200">{c.sub}</p>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Lo Shu Grid */}
            <div className="lg:col-span-5 cosmic-card rounded-2xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-amber-300">Lo Shu Numerology Grid</h3>
                {result.id && (
                  <button
                    onClick={() => downloadProtectedFile(`/api/numerology/${result.id}/pdf`, `Numerology_${result.full_name}.pdf`)}
                    className="px-3 py-1 rounded-lg bg-purple-700/70 text-white text-xs inline-flex items-center gap-1"
                  >
                    <Download className="w-3.5 h-3.5" /> PDF
                  </button>
                )}
              </div>
              <div className="grid grid-cols-3 gap-2 max-w-[260px] mx-auto">
                {result.loshu_grid.rows.flat().map((cell) => (
                  <div
                    key={cell.num}
                    className={`aspect-square rounded-xl border flex flex-col items-center justify-center ${
                      cell.count > 0 ? 'bg-amber-400/15 border-amber-400/45 text-white' : 'bg-white/[0.02] border-white/10 text-slate-500'
                    }`}
                  >
                    <span className="font-display text-xl font-bold">{cell.count > 0 ? String(cell.num).repeat(Math.min(3, cell.count)) : '—'}</span>
                    <span className="text-[10px]">#{cell.num}</span>
                  </div>
                ))}
              </div>
              <div className="text-xs text-slate-300 space-y-1 pt-2">
                <p><strong>Active Planes:</strong> {result.loshu_grid.active_planes.join(', ') || 'Developing balance'}</p>
                <p><strong>Missing Digits:</strong> {result.loshu_grid.missing_numbers.join(', ') || 'None'}</p>
              </div>
            </div>

            {/* Interpretations */}
            <div className="lg:col-span-7 cosmic-card rounded-2xl p-5 space-y-3 text-xs">
              <h3 className="text-sm font-semibold text-white">Detailed Number Meanings</h3>
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <strong className="text-amber-300">Mulank {result.mulank} ({result.interpretations.mulank.planet}):</strong>{' '}
                {result.interpretations.mulank.trait} Lucky Colors: {result.interpretations.mulank.lucky_colors} · Days: {result.interpretations.mulank.lucky_days}.
              </div>
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <strong className="text-purple-300">Bhagyank {result.bhagyank} ({result.interpretations.bhagyank.planet}):</strong>{' '}
                {result.interpretations.bhagyank.trait}
              </div>
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <strong className="text-emerald-300">Personal Year {result.personal_year}:</strong>{' '}
                {result.interpretations.personal_year_theme.guidance}
              </div>
              <p className="text-slate-300">{result.interpretations.name_harmony}</p>
            </div>
          </div>

          <DisclaimerBanner text={result.disclaimer} />
        </div>
      )}

      {history.length > 0 && (
        <div className="cosmic-card rounded-2xl p-5 space-y-2">
          <h3 className="text-sm font-semibold text-amber-300">Saved Numerology Reports</h3>
          <div className="space-y-2 text-xs">
            {history.slice(0, 5).map((h) => (
              <div key={h.id} className="p-2.5 rounded-xl bg-white/[0.03] flex items-center justify-between">
                <span className="text-white">{h.full_name} ({h.date_of_birth}) — Mulank {h.mulank}, Bhagyank {h.bhagyank}</span>
                <button
                  onClick={() => downloadProtectedFile(`/api/numerology/${h.id}/pdf`, `Numerology_${h.full_name}.pdf`)}
                  className="text-amber-300 hover:underline inline-flex items-center gap-1"
                >
                  <Download className="w-3.5 h-3.5" /> PDF
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

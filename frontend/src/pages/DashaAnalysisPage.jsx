import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Clock } from 'lucide-react';
import { apiFetch } from '../services/api';

export default function DashaAnalysisPage() {
  const [kundlis, setKundlis] = useState([]);
  const [selected, setSelected] = useState(null);
  const [selectedMaha, setSelectedMaha] = useState(0);
  const [selectedAntar, setSelectedAntar] = useState(0);

  useEffect(() => {
    apiFetch('/api/kundli/my')
      .then((d) => {
        const list = d.kundlis || [];
        setKundlis(list);
        if (list.length) {
          setSelected(list[0]);
          const idx = (list[0].dasha?.mahadashas || []).findIndex((m) => m.is_current);
          if (idx >= 0) setSelectedMaha(idx);
        }
      })
      .catch(() => {});
  }, []);

  if (!selected) {
    return (
      <div className="cosmic-card rounded-2xl p-8 text-center space-y-3">
        <Clock className="w-8 h-8 text-amber-400 mx-auto" />
        <h2 className="text-lg font-semibold text-white">Generate a Kundli First</h2>
        <p className="text-xs text-slate-400">Vimshottari Dasha is calculated from your Moon&apos;s exact Nakshatra and birth balance.</p>
        <Link to="/dashboard/kundli" className="inline-block px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
          Go to My Kundli
        </Link>
      </div>
    );
  }

  const dasha = selected.dasha || {};
  const mahas = dasha.mahadashas || [];
  const activeMaha = mahas[selectedMaha] || mahas[0];
  const antars = activeMaha?.antardashas || [];
  const activeAntar = antars[selectedAntar] || antars[0];
  const pratyantars = activeAntar?.pratyantardashas || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Vimshottari Dasha Analysis</h1>
          <p className="text-xs text-slate-400">
            Birth Nakshatra: {dasha.birth_nakshatra} (Pada {dasha.birth_nakshatra_pada}) · Balance at Birth: {dasha.balance_at_birth_years} yrs of {dasha.birth_nakshatra_lord}
          </p>
        </div>
        {kundlis.length > 1 && (
          <select
            value={selected.id}
            onChange={(e) => setSelected(kundlis.find((k) => k.id === e.target.value))}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-amber-400/25 text-xs text-white"
          >
            {kundlis.map((k) => (
              <option key={k.id} value={k.id}>{k.title}</option>
            ))}
          </select>
        )}
      </div>

      {/* Running Dasha summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="cosmic-card rounded-2xl p-4">
          <p className="text-xs text-slate-400">Current Mahadasha</p>
          <p className="text-lg font-bold text-amber-300">{dasha.current_mahadasha?.planet}</p>
          <p className="text-xs text-slate-300">{dasha.current_mahadasha?.start_date} → {dasha.current_mahadasha?.end_date}</p>
        </div>
        <div className="cosmic-card rounded-2xl p-4">
          <p className="text-xs text-slate-400">Current Antardasha</p>
          <p className="text-lg font-bold text-purple-300">{dasha.current_antardasha?.planet}</p>
          <p className="text-xs text-slate-300">{dasha.current_antardasha?.start_date} → {dasha.current_antardasha?.end_date}</p>
        </div>
        <div className="cosmic-card rounded-2xl p-4">
          <p className="text-xs text-slate-400">Current Pratyantardasha</p>
          <p className="text-lg font-bold text-emerald-300">{dasha.current_pratyantardasha?.planet || '—'}</p>
          <p className="text-xs text-slate-300">
            {dasha.current_pratyantardasha ? `${dasha.current_pratyantardasha.start_date} → ${dasha.current_pratyantardasha.end_date}` : ''}
          </p>
        </div>
      </div>

      {/* 3-level drilldown */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="cosmic-card rounded-2xl p-4 space-y-2">
          <h3 className="text-sm font-semibold text-amber-300">1. Mahadasha Periods</h3>
          {mahas.map((m, i) => (
            <button
              key={`${m.planet}-${m.start_date}`}
              onClick={() => {
                setSelectedMaha(i);
                setSelectedAntar(0);
              }}
              className={`w-full text-left p-2.5 rounded-xl text-xs border transition ${
                selectedMaha === i
                  ? 'bg-amber-400/20 border-amber-400 text-white'
                  : 'bg-white/[0.02] border-white/5 text-slate-300 hover:bg-white/[0.05]'
              }`}
            >
              <div className="flex justify-between font-semibold">
                <span>{m.planet} ({m.effective_years}y)</span>
                <span className={m.is_current ? 'text-emerald-300' : 'text-slate-400'}>{m.status}</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-0.5">{m.start_date} – {m.end_date}</p>
            </button>
          ))}
        </div>

        <div className="cosmic-card rounded-2xl p-4 space-y-2">
          <h3 className="text-sm font-semibold text-purple-300">2. Antardasha ({activeMaha?.planet})</h3>
          {antars.map((a, i) => (
            <button
              key={`${a.planet}-${a.start_date}`}
              onClick={() => setSelectedAntar(i)}
              className={`w-full text-left p-2.5 rounded-xl text-xs border transition ${
                selectedAntar === i
                  ? 'bg-purple-600/30 border-purple-400 text-white'
                  : 'bg-white/[0.02] border-white/5 text-slate-300 hover:bg-white/[0.05]'
              }`}
            >
              <div className="flex justify-between font-semibold">
                <span>{activeMaha?.planet} – {a.planet}</span>
                <span className={a.is_current ? 'text-emerald-300' : 'text-slate-400'}>{a.status}</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-0.5">{a.start_date} – {a.end_date}</p>
            </button>
          ))}
        </div>

        <div className="cosmic-card rounded-2xl p-4 space-y-2">
          <h3 className="text-sm font-semibold text-emerald-300">3. Pratyantardasha ({activeAntar?.planet})</h3>
          {pratyantars.map((p) => (
            <div
              key={`${p.planet}-${p.start_date}`}
              className={`p-2.5 rounded-xl text-xs border ${
                p.is_current ? 'bg-emerald-500/15 border-emerald-400/50 text-white' : 'bg-white/[0.02] border-white/5 text-slate-300'
              }`}
            >
              <div className="flex justify-between font-semibold">
                <span>{p.mahadasha}-{p.antardasha}-{p.planet}</span>
                <span className="text-[11px] text-slate-400">{p.duration_days}d</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-0.5">{p.start_date} – {p.end_date}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

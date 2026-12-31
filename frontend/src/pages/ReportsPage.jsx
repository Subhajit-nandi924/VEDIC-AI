import React, { useEffect, useState } from 'react';
import { Download, FileText } from 'lucide-react';
import { apiFetch, downloadProtectedFile } from '../services/api';

export default function ReportsPage() {
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    apiFetch('/api/reports/summary').then(setSummary).catch(() => {});
  }, []);

  const now = new Date();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Downloadable Astrology Reports</h1>
        <p className="text-xs text-slate-400">Free PDF downloads for your saved Kundli charts, Ashtakoota matchings, Numerology reports, and Monthly Calendar.</p>
      </div>

      <div className="cosmic-card rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-semibold text-amber-300">Monthly Personal Astrology Calendar PDF</h3>
          <p className="text-xs text-slate-400">Includes daily Tithis, Nakshatras, Ekadashi/Purnima/Amavasya & Natal Moon highlights.</p>
        </div>
        <button
          onClick={() =>
            downloadProtectedFile(
              `/api/calendar/pdf?year=${now.getFullYear()}&month=${now.getMonth() + 1}`,
              `Vedic_Calendar_${now.getFullYear()}_${now.getMonth() + 1}.pdf`
            )
          }
          className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs inline-flex items-center gap-1.5"
        >
          <Download className="w-4 h-4" /> Download This Month PDF
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <FileText className="w-4 h-4 text-amber-400" /> Kundli Reports
          </h3>
          {summary?.kundlis?.length ? (
            summary.kundlis.map((k) => (
              <div key={k.id} className="p-3 rounded-xl bg-white/[0.03] flex items-center justify-between gap-2 text-xs">
                <div className="min-w-0">
                  <p className="text-white font-medium truncate">{k.title}</p>
                  <p className="text-slate-400">{k.ascendant} · {k.moon_sign}</p>
                </div>
                <button onClick={() => downloadProtectedFile(k.pdf_url, `${k.title.replace(/\s+/g, '_')}.pdf`)} className="px-2.5 py-1.5 rounded-lg bg-purple-700/70 text-white shrink-0">
                  PDF
                </button>
              </div>
            ))
          ) : (
            <p className="text-xs text-slate-400">No Kundli reports yet.</p>
          )}
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <FileText className="w-4 h-4 text-purple-300" /> Kundli Matching Reports
          </h3>
          {summary?.matchings?.length ? (
            summary.matchings.map((m) => (
              <div key={m.id} className="p-3 rounded-xl bg-white/[0.03] flex items-center justify-between gap-2 text-xs">
                <div className="min-w-0">
                  <p className="text-white font-medium truncate">{m.title}</p>
                  <p className="text-slate-400">{m.score} / 36 Gunas</p>
                </div>
                <button onClick={() => downloadProtectedFile(m.pdf_url, `Matching_${m.id.slice(0, 8)}.pdf`)} className="px-2.5 py-1.5 rounded-lg bg-purple-700/70 text-white shrink-0">
                  PDF
                </button>
              </div>
            ))
          ) : (
            <p className="text-xs text-slate-400">No matching reports yet.</p>
          )}
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <FileText className="w-4 h-4 text-emerald-300" /> Numerology Reports
          </h3>
          {summary?.numerology?.length ? (
            summary.numerology.map((n) => (
              <div key={n.id} className="p-3 rounded-xl bg-white/[0.03] flex items-center justify-between gap-2 text-xs">
                <p className="text-white font-medium truncate">{n.title}</p>
                <button onClick={() => downloadProtectedFile(n.pdf_url, `Numerology_${n.id.slice(0, 8)}.pdf`)} className="px-2.5 py-1.5 rounded-lg bg-purple-700/70 text-white shrink-0">
                  PDF
                </button>
              </div>
            ))
          ) : (
            <p className="text-xs text-slate-400">No numerology reports yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}

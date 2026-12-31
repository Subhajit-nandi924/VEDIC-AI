import React, { useEffect, useState } from 'react';
import { BookOpen } from 'lucide-react';
import { apiFetch } from '../services/api';

const CATEGORIES = ['All', 'Core Principles', 'Navagraha', '12 Houses', 'Timing Systems', 'Panchang'];

export default function LearningCentrePage() {
  const [modules, setModules] = useState([]);
  const [cat, setCat] = useState('All');

  useEffect(() => {
    const qs = cat === 'All' ? '' : `?category=${encodeURIComponent(cat)}`;
    apiFetch(`/api/learning-centre${qs}`, { skipAuth: true }).then((d) => setModules(d.modules || []));
  }, [cat]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Vedic Astrology Learning Centre</h1>
        <p className="text-xs text-slate-400">Free self-paced Jyotisha lessons in English & Banglish explaining Kundli, Grahas, Houses, Nakshatras & Dashas.</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((c) => (
          <button
            key={c}
            onClick={() => setCat(c)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-medium ${
              cat === c ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'bg-white/5 text-slate-300'
            }`}
          >
            {c}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {modules.map((m) => (
          <div key={m.id} className="cosmic-card rounded-2xl p-6 space-y-3">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] uppercase tracking-wider text-amber-400 font-semibold">{m.category}</span>
              <BookOpen className="w-4 h-4 text-purple-300" />
            </div>
            <h3 className="text-base font-semibold text-white">{m.title}</h3>
            <p className="text-xs text-slate-200 leading-relaxed">{m.english_summary}</p>
            <div className="p-3 rounded-xl bg-purple-900/25 border border-purple-400/20 text-xs text-amber-100">
              <strong>Banglish Guide:</strong> {m.banglish_summary}
            </div>
            <ul className="space-y-1.5 text-xs text-slate-300 list-disc pl-4">
              {m.key_points.map((pt) => (
                <li key={pt}>{pt}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
}

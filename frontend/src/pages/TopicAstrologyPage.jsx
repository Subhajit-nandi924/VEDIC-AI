import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MessageSquare } from 'lucide-react';
import { apiFetch } from '../services/api';
import DisclaimerBanner from '../components/DisclaimerBanner';

const TOPIC_CONFIG = {
  career: {
    title: 'Career Astrology',
    subtitle: '10th House, 10th Lord, Saturn (Karmakaraka), Sun, D10 Dashamsa & Current Dasha',
    houses: [10, 6, 9, 12],
    planets: ['Sun', 'Saturn', 'Mercury'],
    prompts: [
      'Amar career kemon hobe?',
      'Amar chakri kobe pabo?',
      'Amar bidesh jawar jog ache?',
      'What are my government job or business indications?',
    ],
  },
  marriage: {
    title: 'Marriage & Relationship Astrology',
    subtitle: '7th House, 7th Lord, 5th House, Venus, Jupiter, D9 Navamsa & Mangal Dosha',
    houses: [7, 5, 2, 11],
    planets: ['Venus', 'Jupiter', 'Mars'],
    prompts: [
      'Amar biye kobe hobe?',
      'Amar biye love marriage hobe naki arranged?',
      'Amar Mangal Dosha ache ki?',
      'How is my spouse compatibility in my chart?',
    ],
  },
  finance: {
    title: 'Finance & Wealth Astrology',
    subtitle: '2nd House (Dhana), 11th House (Labha), Dhana Yoga, Jupiter, Venus & Property (4th)',
    houses: [2, 11, 4, 9],
    planets: ['Jupiter', 'Venus', 'Mercury'],
    prompts: [
      'Amar taka poisa kemon hobe?',
      'Amar chart-e Dhana Yoga ache ki?',
      'How are my property and savings prospects?',
    ],
  },
  love: {
    title: 'Love & Relationship Astrology',
    subtitle: '5th House (Romance), 7th House (Partnership), 11th House, Venus, Moon & Mars',
    houses: [5, 7, 11, 4],
    planets: ['Venus', 'Moon', 'Mars'],
    prompts: [
      'Amar love life kemon jabe?',
      'Amar biye love marriage hobe naki arranged?',
      'Amar partner er sathe compatibility kemon?',
    ],
  },
};

export default function TopicAstrologyPage({ topic }) {
  const cfg = TOPIC_CONFIG[topic] || TOPIC_CONFIG.career;
  const [kundli, setKundli] = useState(null);

  useEffect(() => {
    apiFetch('/api/kundli/my')
      .then((d) => setKundli(d.kundlis?.[0] || null))
      .catch(() => {});
  }, []);

  const houseLords = (kundli?.charts?.house_lords || []).filter((h) => cfg.houses.includes(h.house));
  const keyPlanets = (kundli?.planets || []).filter((p) => cfg.planets.includes(p.planet_name));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">{cfg.title}</h1>
        <p className="text-xs text-slate-400">{cfg.subtitle}</p>
      </div>

      {!kundli ? (
        <div className="cosmic-card rounded-2xl p-6 space-y-3">
          <p className="text-sm text-slate-200">Generate your Kundli to view chart-specific houses and planets for {cfg.title}.</p>
          <Link to="/dashboard/kundli" className="inline-block px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
            Generate My Kundli
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="cosmic-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-semibold text-amber-300">Relevant Houses in Your Chart</h3>
              {houseLords.map((hl) => (
                <div key={hl.house} className="p-3 rounded-xl bg-white/[0.03] text-xs space-y-1">
                  <div className="flex justify-between">
                    <strong className="text-white">House {hl.house} ({hl.sign})</strong>
                    <span className="text-amber-300">Lord: {hl.lord} (in H{hl.lord_placed_in_house})</span>
                  </div>
                  <p className="text-slate-400">Occupants: {hl.occupants?.join(', ') || 'Empty'}</p>
                </div>
              ))}
            </div>

            <div className="cosmic-card rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-semibold text-amber-300">Key Significator Planets</h3>
              {keyPlanets.map((p) => (
                <div key={p.planet_name} className="p-3 rounded-xl bg-white/[0.03] text-xs space-y-1">
                  <div className="flex justify-between">
                    <strong className="text-white">{p.planet_name} {p.is_retrograde ? '(R)' : ''}</strong>
                    <span className="text-purple-200">{p.dignity}</span>
                  </div>
                  <p className="text-slate-300">{p.sign} · House {p.house} · {p.nakshatra} (P{p.nakshatra_pada})</p>
                </div>
              ))}
            </div>
          </div>

          <div className="cosmic-card rounded-2xl p-5 space-y-3">
            <h3 className="text-sm font-semibold text-amber-300">Yogas, Doshas & Running Dasha Context</h3>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <span className="text-slate-400 block">Current Dasha</span>
                <strong className="text-white">
                  {kundli.dasha?.current_mahadasha?.planet} – {kundli.dasha?.current_antardasha?.planet}
                </strong>
              </div>
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <span className="text-slate-400 block">D9 / D10 Divisional Lagna</span>
                <strong className="text-amber-200">
                  D9: {kundli.charts?.D9?.ascendant_sign} · D10: {kundli.charts?.D10?.ascendant_sign}
                </strong>
              </div>
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <span className="text-slate-400 block">Active Yogas</span>
                <strong className="text-emerald-300">
                  {(kundli.yogas_doshas?.yogas || []).filter((y) => y.present).map((y) => y.name).join(', ') || 'Balanced Chart'}
                </strong>
              </div>
            </div>
          </div>

          <div className="cosmic-card rounded-2xl p-5 space-y-3">
            <h3 className="text-sm font-semibold text-white">Ask VEDIC AI About Your {cfg.title}</h3>
            <div className="flex flex-wrap gap-2">
              {cfg.prompts.map((prompt) => (
                <Link
                  key={prompt}
                  to={`/dashboard/ai-astrologer?prompt=${encodeURIComponent(prompt)}`}
                  className="px-3.5 py-2 rounded-xl bg-amber-400/15 border border-amber-400/30 hover:bg-amber-400/25 text-xs text-amber-200 inline-flex items-center gap-1.5"
                >
                  <MessageSquare className="w-3.5 h-3.5" /> {prompt}
                </Link>
              ))}
            </div>
          </div>
        </>
      )}

      <DisclaimerBanner />
    </div>
  );
}

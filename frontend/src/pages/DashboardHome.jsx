import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  MessageSquare,
  Sun,
  Calendar,
  Clock,
  HeartHandshake,
  Megaphone,
  ArrowRight,
  Compass,
  Hash,
  Hand,
  BookOpen,
  CalendarDays,
  Mic,
  FileText,
  Briefcase,
  Heart,
  Coins,
  Leaf,
  Sparkle,
} from 'lucide-react';
import { apiFetch } from '../services/api';
import DisclaimerBanner from '../components/DisclaimerBanner';

const ASTROTALK_SERVICES = [
  { to: '/dashboard/ai-astrologer', title: 'AI Astrologer', sub: 'Banglish, বাংলা, हिंदी', icon: MessageSquare, accent: 'text-amber-300' },
  { to: '/dashboard/voice', title: 'Voice Consultation', sub: 'Speak naturally', icon: Mic, accent: 'text-purple-300' },
  { to: '/dashboard/kundli', title: 'Free Kundli', sub: 'D1, D9, D10 & Bhava', icon: Sparkles, accent: 'text-amber-300' },
  { to: '/dashboard/matching', title: 'Kundli Matching', sub: '36 Guna Milan', icon: HeartHandshake, accent: 'text-rose-300' },
  { to: '/dashboard/horoscope', title: 'Horoscope', sub: 'Daily to Yearly', icon: Sun, accent: 'text-amber-200' },
  { to: '/dashboard/panchang', title: 'Daily Panchang', sub: 'Tithi & Rahu Kaal', icon: Calendar, accent: 'text-indigo-300' },
  { to: '/dashboard/muhurat', title: 'Shubh Muhurat', sub: 'Choghadiya & Hora', icon: Compass, accent: 'text-emerald-300' },
  { to: '/dashboard/dasha', title: 'Vimshottari Dasha', sub: 'Maha/Antar/Pratyantar', icon: Clock, accent: 'text-amber-300' },
  { to: '/dashboard/marriage', title: 'Marriage Prediction', sub: '7th House & D9', icon: Heart, accent: 'text-rose-300' },
  { to: '/dashboard/career', title: 'Career Prediction', sub: '10th House & D10', icon: Briefcase, accent: 'text-sky-300' },
  { to: '/dashboard/finance', title: 'Finance Astrology', sub: 'Dhana & Labha Yoga', icon: Coins, accent: 'text-emerald-300' },
  { to: '/dashboard/love', title: 'Love & Relationship', sub: '5th House & Venus', icon: Sparkle, accent: 'text-pink-300' },
  { to: '/dashboard/numerology', title: 'Numerology', sub: 'Mulank & Lo Shu Grid', icon: Hash, accent: 'text-amber-300' },
  { to: '/dashboard/palmistry', title: 'AI Palmistry', sub: 'Palm photo & lines', icon: Hand, accent: 'text-purple-300' },
  { to: '/dashboard/remedies', title: 'Vedic Remedies', sub: 'Mantras & charity', icon: Leaf, accent: 'text-emerald-300' },
  { to: '/dashboard/learning', title: 'Learning Centre', sub: 'Jyotisha lessons', icon: BookOpen, accent: 'text-indigo-300' },
  { to: '/dashboard/calendar', title: 'Astrology Calendar', sub: 'Tarabala & Vrat', icon: CalendarDays, accent: 'text-amber-200' },
  { to: '/dashboard/reports', title: 'PDF Reports', sub: 'Download free PDFs', icon: FileText, accent: 'text-amber-300' },
];

export default function DashboardHome() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch('/api/dashboard/summary')
      .then((d) => setSummary(d))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-28 rounded-3xl bg-white/5" />
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-24 rounded-2xl bg-white/5" />
          ))}
        </div>
      </div>
    );
  }

  const user = summary?.user;
  const k = summary?.kundli_snapshot;
  const panchang = summary?.today_panchang;
  const horo = summary?.today_horoscope;

  return (
    <div className="space-y-6">
      {/* Welcome & Profile Banner */}
      <div className="cosmic-card rounded-3xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs text-emerald-300 font-medium">100% Free Access · All Features Unlocked</span>
          <h1 className="font-display text-2xl sm:text-3xl font-bold text-white mt-1">
            Namaskar, {user?.full_name}
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            User ID: <span className="text-amber-300 font-mono">{user?.user_uid}</span> · Preferred Language:{' '}
            <span className="capitalize text-slate-200">{user?.profile?.preferred_language || 'auto'}</span>
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link
            to="/dashboard/ai-astrologer"
            className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-xs inline-flex items-center gap-1.5"
          >
            <MessageSquare className="w-4 h-4" /> Talk to AI Astrologer
          </Link>
          <Link
            to="/dashboard/voice"
            className="px-4 py-2.5 rounded-xl bg-purple-700/60 border border-purple-400/40 text-white font-medium text-xs inline-flex items-center gap-1.5"
          >
            <Mic className="w-4 h-4 text-amber-300" /> Voice Consult
          </Link>
          <Link
            to="/dashboard/kundli"
            className="px-4 py-2.5 rounded-xl border border-amber-400/35 text-amber-200 hover:bg-amber-400/10 text-xs font-medium inline-flex items-center gap-1.5"
          >
            <Sparkles className="w-4 h-4" /> {k ? 'View My Kundli' : 'Generate Kundli'}
          </Link>
        </div>
      </div>

      {/* Announcements */}
      {summary?.announcements?.length > 0 && (
        <div className="space-y-2">
          {summary.announcements.map((a) => (
            <div key={a.id} className="rounded-2xl border border-purple-400/30 bg-purple-900/25 px-4 py-3 flex items-start gap-3 text-xs">
              <Megaphone className="w-4 h-4 text-amber-300 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold text-amber-200">{a.title}: </span>
                <span className="text-slate-200">{a.message}</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* AstroTalk-Inspired Free Astrology Services Hub */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="font-display text-lg font-bold text-white">Explore Free Vedic Services</h2>
          <span className="text-[11px] text-emerald-300">No Paywall · Instant Access</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-3">
          {ASTROTALK_SERVICES.map((svc) => (
            <Link
              key={svc.to}
              to={svc.to}
              className="cosmic-card cosmic-card-hover rounded-2xl p-3.5 flex flex-col justify-between gap-2"
            >
              <div className="w-8 h-8 rounded-xl bg-white/[0.05] flex items-center justify-center">
                <svc.icon className={`w-4 h-4 ${svc.accent}`} />
              </div>
              <div>
                <p className="text-xs font-semibold text-white truncate">{svc.title}</p>
                <p className="text-[10px] text-slate-400 truncate">{svc.sub}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Core Vedic Profile Metrics */}
      {k ? (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          {[
            { label: 'Ascendant (Lagna)', val: k.ascendant_sign },
            { label: 'Moon Sign (Rashi)', val: k.moon_sign },
            { label: 'Sun Sign', val: k.sun_sign },
            { label: 'Nakshatra', val: `${k.moon_nakshatra} (P${k.moon_pada})` },
            { label: 'Current Mahadasha', val: `${k.current_mahadasha?.planet} (${k.current_antardasha?.planet})` },
          ].map((item) => (
            <div key={item.label} className="cosmic-card rounded-2xl p-4">
              <p className="text-[11px] text-slate-400">{item.label}</p>
              <p className="text-sm font-semibold text-amber-200 mt-1">{item.val}</p>
            </div>
          ))}
        </div>
      ) : (
        <div className="cosmic-card rounded-2xl p-5 flex flex-col sm:flex-row items-center justify-between gap-4 border-dashed border-amber-400/35">
          <div>
            <h3 className="text-sm font-semibold text-amber-200">No Saved Kundli Yet</h3>
            <p className="text-xs text-slate-300 mt-0.5">
              Generate your birth chart once so the AI Astrologer can read your exact Lagna, Moon Sign, Nakshatra, and Mahadasha.
            </p>
          </div>
          <Link to="/dashboard/kundli" className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs shrink-0">
            Generate My Kundli
          </Link>
        </div>
      )}

      {/* Today's Horoscope & Panchang */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-white flex items-center gap-2">
              <Sun className="w-4 h-4 text-amber-400" /> Today&apos;s Horoscope ({horo?.rashi || 'Mesh'})
            </h2>
            <Link to="/dashboard/horoscope" className="text-xs text-amber-300 hover:underline">All 12 Rashis →</Link>
          </div>
          {horo && (
            <>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">{horo.overview}</p>
              <p className="text-xs text-slate-400">{horo.career}</p>
            </>
          )}
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-white flex items-center gap-2">
              <Calendar className="w-4 h-4 text-purple-300" /> Today&apos;s Panchang
            </h2>
            <Link to="/dashboard/panchang" className="text-xs text-amber-300 hover:underline">Full Panchang →</Link>
          </div>
          {panchang && (
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              <div className="p-2.5 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Tithi</span><span className="text-white font-medium">{panchang.tithi?.name}</span></div>
              <div className="p-2.5 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Nakshatra</span><span className="text-white font-medium">{panchang.nakshatra?.name} (P{panchang.nakshatra?.pada})</span></div>
              <div className="p-2.5 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Sunrise / Sunset</span><span className="text-amber-200 font-medium">{panchang.sunrise} / {panchang.sunset}</span></div>
              <div className="p-2.5 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Rahu Kaal</span><span className="text-rose-300 font-medium">{panchang.rahu_kaal}</span></div>
            </div>
          )}
        </div>
      </div>

      {/* Transits, Saved Kundlis, Recent Chats, Quick Banglish Prompts */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-amber-300">Important Planetary Transits</h3>
          <div className="space-y-1.5 text-xs">
            {summary?.planetary_transits &&
              ['Sun', 'Moon', 'Mars', 'Jupiter', 'Saturn', 'Rahu'].map((p) => {
                const tr = summary.planetary_transits[p];
                if (!tr) return null;
                return (
                  <div key={p} className="flex items-center justify-between py-1 border-b border-white/5 last:border-0">
                    <span className="text-slate-300">{p}{tr.is_retrograde && p !== 'Rahu' ? ' (R)' : ''}</span>
                    <span className="text-white font-medium">{tr.sign} ({tr.degree}°)</span>
                  </div>
                );
              })}
          </div>
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-amber-300">Saved Kundlis</h3>
            <Link to="/dashboard/kundli" className="text-xs text-slate-400 hover:text-white">Manage</Link>
          </div>
          {summary?.saved_kundlis?.length ? (
            <div className="space-y-2">
              {summary.saved_kundlis.map((sk) => (
                <Link key={sk.id} to="/dashboard/kundli" className="block p-2.5 rounded-xl bg-white/[0.03] hover:bg-white/[0.06] text-xs">
                  <p className="text-white font-medium truncate">{sk.title}</p>
                  <p className="text-[10px] text-slate-400 mt-0.5">{sk.ascendant_sign} · {sk.moon_sign}</p>
                </Link>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400">No saved Kundli reports yet.</p>
          )}
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-amber-300">Recent AI Conversations</h3>
            <Link to="/dashboard/history" className="text-xs text-slate-400 hover:text-white">View all</Link>
          </div>
          {summary?.recent_conversations?.length ? (
            <div className="space-y-2">
              {summary.recent_conversations.map((c) => (
                <Link key={c.id} to={`/dashboard/ai-astrologer?conv=${c.id}`} className="block p-2.5 rounded-xl bg-white/[0.03] hover:bg-white/[0.06] text-xs">
                  <p className="text-white font-medium truncate">{c.title}</p>
                  <p className="text-[10px] text-slate-400 mt-0.5 capitalize">{c.detected_language} · {c.topic_context}</p>
                </Link>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400">No conversations yet. Ask in Banglish or English!</p>
          )}
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-amber-300">Quick Banglish Prompts</h3>
          <div className="grid grid-cols-1 gap-2 text-xs">
            {[
              'Amar biye kobe hobe?',
              'Amar chakri kobe pabo?',
              'Amar vagge ki ache?',
              'Amar kundli te ki dosh ache?',
            ].map((q) => (
              <Link
                key={q}
                to={`/dashboard/ai-astrologer?prompt=${encodeURIComponent(q)}`}
                className="flex items-center justify-between p-2.5 rounded-xl bg-white/[0.03] hover:bg-amber-400/10 text-slate-200 border border-white/5"
              >
                <span className="truncate">{q}</span>
                <ArrowRight className="w-3.5 h-3.5 text-amber-400 shrink-0" />
              </Link>
            ))}
          </div>
        </div>
      </div>

      <DisclaimerBanner />
    </div>
  );
}

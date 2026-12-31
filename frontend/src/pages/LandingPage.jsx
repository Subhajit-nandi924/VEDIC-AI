import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Sparkles,
  MessageCircle,
  Compass,
  Calendar,
  HeartHandshake,
  Clock,
  Shield,
  ChevronDown,
  ArrowRight,
  Star,
  Globe,
  CheckCircle2,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import KundliChartSVG from '../components/KundliChartSVG';
import LocationSearchInput from '../components/LocationSearchInput';
import DisclaimerBanner from '../components/DisclaimerBanner';
import { apiFetch } from '../services/api';

const RASHI_LIST = [
  'Mesh', 'Vrishabh', 'Mithun', 'Karka', 'Simha', 'Kanya',
  'Tula', 'Vrishchik', 'Dhanu', 'Makar', 'Kumbh', 'Meen',
];

const FAQS = [
  {
    q: 'Is VEDIC AI really free to access?',
    a: 'Yes. All standard user features—Free Kundli generation, D1/D9/D10 divisional charts, Panchang, Rashi Horoscope, Kundli Matching, Vimshottari Dasha, and AI Astrologer chat—are 100% free with no subscription required.',
  },
  {
    q: 'Does the AI understand Banglish, Bengali, and Hindi?',
    a: 'Yes! You can chat naturally in Banglish (e.g., "Amar biye kobe hobe?", "Amr chakri kmn hbe?"), Bengali script, Hindi, Hinglish, English, or mixed language without manually switching language settings.',
  },
  {
    q: 'How are Kundli and planetary positions calculated?',
    a: 'Every chart uses real astronomical planetary positions, Sidereal Zodiac, Lahiri Ayanamsa, exact birth coordinates, and timezone conversions—never fabricated or randomized numbers.',
  },
  {
    q: 'Does astrology guarantee future predictions?',
    a: 'No. Vedic astrology is a traditional cultural and interpretive belief system, not scientifically established predictive certainty. Our AI explains astrological reasoning respectfully without making guarantees.',
  },
];

export default function LandingPage() {
  // Free Kundli Generator state
  const [kundliForm, setKundliForm] = useState({
    full_name: 'Arjun Sen',
    date_of_birth: '1996-08-15',
    time_of_birth: '07:45',
    birth_city: 'Kolkata',
    birth_state: 'West Bengal',
    birth_country: 'India',
    latitude: 22.5726,
    longitude: 88.3639,
    timezone: 'Asia/Kolkata',
    ayanamsa: 'LAHIRI',
  });
  const [previewKundli, setPreviewKundli] = useState(null);
  const [kundliLoading, setKundliLoading] = useState(false);
  const [kundliError, setKundliError] = useState('');
  const [chartStyle, setChartStyle] = useState('north');

  // Live Horoscope state
  const [selectedRashi, setSelectedRashi] = useState('Mesh');
  const [horoscope, setHoroscope] = useState(null);

  // FAQ state
  const [openFaq, setOpenFaq] = useState(0);

  useEffect(() => {
    apiFetch(`/api/horoscope?rashi=${encodeURIComponent(selectedRashi)}&period=daily`, { skipAuth: true })
      .then((data) => setHoroscope(data))
      .catch(() => {});
  }, [selectedRashi]);

  const handlePreviewKundli = async (e) => {
    e.preventDefault();
    setKundliLoading(true);
    setKundliError('');
    try {
      const data = await apiFetch('/api/kundli/preview', {
        method: 'POST',
        body: kundliForm,
        skipAuth: true,
      });
      setPreviewKundli(data);
    } catch (err) {
      setKundliError(err.message || 'Unable to compute Kundli');
    } finally {
      setKundliLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* 1. Navigation Bar */}
      <Navbar />

      <main className="flex-1">
        {/* 2. Hero Section */}
        <section className="relative pt-14 pb-20 sm:pt-20 sm:pb-28 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
            <motion.div
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="lg:col-span-7 space-y-6"
            >
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border border-emerald-400/30 bg-emerald-500/10 text-emerald-200 text-xs font-medium">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                100% Free to Access – No Subscription Required.
              </div>

              <h1 className="font-display text-3xl sm:text-5xl lg:text-[3.35rem] font-bold leading-tight text-white">
                Discover Your Cosmic Blueprint with{' '}
                <span className="gold-gradient-text">VEDIC AI</span>
              </h1>

              <p className="text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
                Explore Your Life Through the Wisdom of Vedic Astrology and the Intelligence of AI.
              </p>

              <div className="flex flex-wrap gap-3 pt-2">
                <a
                  href="#free-kundli"
                  className="px-5 py-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic hover:brightness-110 transition inline-flex items-center gap-2"
                >
                  <Sparkles className="w-4 h-4" /> Generate Free Kundli
                </a>
                <Link
                  to="/dashboard/ai-astrologer"
                  className="px-5 py-3 rounded-xl bg-royal-700/80 border border-purple-400/40 text-white font-semibold text-sm hover:bg-royal-600 transition inline-flex items-center gap-2"
                >
                  <MessageCircle className="w-4 h-4 text-amber-300" /> Talk to AI Astrologer
                </Link>
                <a
                  href="#vedic-intro"
                  className="px-5 py-3 rounded-xl border border-amber-400/30 text-amber-200 hover:bg-amber-400/10 font-medium text-sm transition inline-flex items-center gap-2"
                >
                  Explore Astrology <ArrowRight className="w-4 h-4" />
                </a>
              </div>

              <div className="pt-3 flex flex-wrap gap-4 text-xs text-slate-400">
                <span className="flex items-center gap-1.5"><Globe className="w-3.5 h-3.5 text-amber-400" /> Understands Banglish, Bengali, Hindi, Hinglish & English</span>
                <span className="flex items-center gap-1.5"><Compass className="w-3.5 h-3.5 text-purple-400" /> Sidereal Lahiri Ayanamsa Engine</span>
              </div>
            </motion.div>

            {/* Cosmic Mandala & Zodiac Wheel Illustration */}
            <motion.div
              initial={{ opacity: 0, scale: 0.94 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.7 }}
              className="lg:col-span-5 flex justify-center"
            >
              <div className="relative w-72 h-72 sm:w-96 sm:h-96 rounded-full cosmic-card p-5 flex items-center justify-center shadow-purpleGlow">
                <svg viewBox="0 0 300 300" className="w-full h-full">
                  <defs>
                    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
                      <stop offset="0%" stopColor="#fbbf24" stopOpacity="0.35" />
                      <stop offset="100%" stopColor="#1e1b4b" stopOpacity="0" />
                    </radialGradient>
                  </defs>
                  <circle cx="150" cy="150" r="140" fill="url(#coreGlow)" stroke="rgba(251,191,36,0.45)" strokeWidth="1.2" />
                  <circle cx="150" cy="150" r="112" fill="none" stroke="rgba(167,139,250,0.4)" strokeWidth="1" strokeDasharray="4 4" />
                  <circle cx="150" cy="150" r="78" fill="none" stroke="rgba(251,191,36,0.4)" strokeWidth="1" />
                  {/* North Indian Kundli diamond inside cosmic ring */}
                  <rect x="96" y="96" width="108" height="108" fill="rgba(15,23,42,0.75)" stroke="#fbbf24" strokeWidth="1.2" />
                  <line x1="96" y1="96" x2="204" y2="204" stroke="rgba(251,191,36,0.6)" strokeWidth="1" />
                  <line x1="204" y1="96" x2="96" y2="204" stroke="rgba(251,191,36,0.6)" strokeWidth="1" />
                  <polygon points="150,96 204,150 150,204 96,150" fill="none" stroke="#fde68a" strokeWidth="1.1" />
                  {['♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓'].map((sym, idx) => {
                    const ang = ((idx * 30 - 90) * Math.PI) / 180;
                    const tx = 150 + 126 * Math.cos(ang);
                    const ty = 154 + 126 * Math.sin(ang);
                    return (
                      <text key={sym} x={tx} y={ty} textAnchor="middle" fill="#fde68a" fontSize="13">
                        {sym}
                      </text>
                    );
                  })}
                  <text x="150" y="147" textAnchor="middle" fill="#fbbf24" fontSize="11" fontWeight="700">JYOTISHA</text>
                  <text x="150" y="161" textAnchor="middle" fill="#cbd5e1" fontSize="8">LAHIRI SIDEREAL</text>
                </svg>
              </div>
            </motion.div>
          </div>
        </section>

        {/* 3. Introduction to Vedic Astrology */}
        <section id="vedic-intro" className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="cosmic-card rounded-3xl p-6 sm:p-10 grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
            <div className="space-y-4">
              <span className="text-xs uppercase tracking-widest text-amber-400 font-semibold">Traditional Jyotisha Shastra</span>
              <h2 className="font-display text-2xl sm:text-3xl font-bold text-white">
                Rooted in Ancient Sidereal Astronomy
              </h2>
              <p className="text-sm sm:text-base text-slate-300 leading-relaxed">
                Indian Vedic Astrology (Jyotisha) maps the sky using the Sidereal Zodiac adjusted by the Lahiri (Chitrapaksha) Ayanamsa. Rather than relying on generic sun-sign clichés, a true Vedic reading evaluates your exact Ascendant (Lagna), Moon Nakshatra, 12 houses, planetary aspects, divisional charts (D9, D10), and active Vimshottari Mahadasha periods.
              </p>
            </div>
            <div className="grid grid-cols-2 gap-4 text-sm">
              {[
                { title: 'Sidereal Zodiac', desc: 'True astronomical star-aligned positions with Lahiri Ayanamsa.' },
                { title: '27 Nakshatras', desc: 'Lunar mansion & Pada precision driving Vimshottari Dasha.' },
                { title: 'Divisional Charts', desc: 'D1 Rashi, D9 Navamsa, D10 Dashamsa, D7, D12, Moon & Bhava.' },
                { title: 'Yogas & Doshas', desc: 'Raj, Dhana, Gajakesari, Mangal, Kaal Sarp & live Sade Sati.' },
              ].map((card) => (
                <div key={card.title} className="rounded-2xl bg-white/[0.03] border border-white/10 p-4">
                  <h3 className="font-semibold text-amber-300 mb-1">{card.title}</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">{card.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* 4. Features Overview */}
        <section className="py-14 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="text-center max-w-2xl mx-auto mb-10 space-y-2">
            <h2 className="font-display text-2xl sm:text-3xl font-bold text-white">Complete Vedic Intelligence Platform</h2>
            <p className="text-sm text-slate-400">Real astronomical calculations paired with conversational multilingual AI.</p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {[
              { icon: Sparkles, title: 'Real Kundli Engine', desc: 'Full D1, D9, D10, D7, D12, Moon & Bhava charts in North & South Indian styles with PDF export.' },
              { icon: MessageCircle, title: 'WhatsApp-Style Banglish AI', desc: 'Talk naturally in Banglish, Bengali, Hindi, Hinglish, or English—no formal grammar needed.' },
              { icon: Clock, title: 'Vimshottari Dasha', desc: 'Exact Mahadasha, Antardasha & Pratyantardasha timelines calculated from Moon balance at birth.' },
              { icon: Calendar, title: 'Dynamic Panchang', desc: 'Real location-specific Tithi, Nakshatra, Yoga, Karana, Sunrise/Sunset, Rahu Kaal & Abhijit Muhurat.' },
              { icon: HeartHandshake, title: 'Ashtakoota Matching', desc: 'Traditional 36-Guna Milan compatibility analysis alongside Mangal Dosha comparison.' },
              { icon: Compass, title: 'Shubh Muhurat & Calendar', desc: 'Choghadiya, Planetary Horas, Abhijit Muhurat, and personalized monthly Tarabala calendars.' },
              { icon: Star, title: 'Numerology, Palmistry & Voice', desc: 'Lo Shu Grid, Hastarekha palm reading, Banglish voice consultation, Learning Centre & PDFs.' },
              { icon: Shield, title: 'Privacy First & Free', desc: 'All standard astrology tools are free to access, and private chat history stays strictly yours.' },
            ].map((f) => (
              <div key={f.title} className="cosmic-card cosmic-card-hover rounded-2xl p-6 space-y-3">
                <div className="w-10 h-10 rounded-xl bg-amber-400/15 border border-amber-400/30 flex items-center justify-center">
                  <f.icon className="w-5 h-5 text-amber-300" />
                </div>
                <h3 className="font-semibold text-white text-base">{f.title}</h3>
                <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* 5. Free Kundli Generator */}
        <section id="free-kundli" className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="cosmic-card rounded-3xl p-6 sm:p-10 space-y-8">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <span className="text-xs uppercase tracking-widest text-amber-400 font-semibold">Live Astronomical Calculator</span>
                <h2 className="font-display text-2xl sm:text-3xl font-bold text-white mt-1">Free Vedic Kundli Generator</h2>
                <p className="text-sm text-slate-400 mt-1">Enter birth details to calculate your Sidereal Lagna, Moon Sign, Nakshatra & D1 Chart instantly.</p>
              </div>
              <Link
                to="/register"
                className="px-4 py-2 rounded-xl border border-amber-400/35 text-amber-200 hover:bg-amber-400/10 text-xs font-medium self-start"
              >
                Create Free Account to Save & Export PDF →
              </Link>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
              <form onSubmit={handlePreviewKundli} className="lg:col-span-6 space-y-4">
                <div>
                  <label className="block text-xs text-slate-300 mb-1">Full Name</label>
                  <input
                    type="text"
                    required
                    value={kundliForm.full_name}
                    onChange={(e) => setKundliForm({ ...kundliForm, full_name: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
                  />
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs text-slate-300 mb-1">Date of Birth</label>
                    <input
                      type="date"
                      required
                      value={kundliForm.date_of_birth}
                      onChange={(e) => setKundliForm({ ...kundliForm, date_of_birth: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-slate-300 mb-1">Exact Time of Birth</label>
                    <input
                      type="time"
                      required
                      value={kundliForm.time_of_birth}
                      onChange={(e) => setKundliForm({ ...kundliForm, time_of_birth: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs text-slate-300 mb-1">Search Birth City (Auto-populates Lat/Lon & Timezone)</label>
                  <LocationSearchInput
                    value={`${kundliForm.birth_city}, ${kundliForm.birth_country}`}
                    onSelect={(loc) =>
                      setKundliForm({
                        ...kundliForm,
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

                <div className="grid grid-cols-3 gap-3 text-xs">
                  <div>
                    <label className="block text-slate-400 mb-1">Latitude</label>
                    <input
                      type="number"
                      step="0.0001"
                      value={kundliForm.latitude}
                      onChange={(e) => setKundliForm({ ...kundliForm, latitude: parseFloat(e.target.value) || 0 })}
                      className="w-full px-2.5 py-2 rounded-lg bg-cosmic-950/80 border border-white/10 text-slate-200"
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 mb-1">Longitude</label>
                    <input
                      type="number"
                      step="0.0001"
                      value={kundliForm.longitude}
                      onChange={(e) => setKundliForm({ ...kundliForm, longitude: parseFloat(e.target.value) || 0 })}
                      className="w-full px-2.5 py-2 rounded-lg bg-cosmic-950/80 border border-white/10 text-slate-200"
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 mb-1">Time Zone</label>
                    <input
                      type="text"
                      value={kundliForm.timezone}
                      onChange={(e) => setKundliForm({ ...kundliForm, timezone: e.target.value })}
                      className="w-full px-2.5 py-2 rounded-lg bg-cosmic-950/80 border border-white/10 text-slate-200"
                    />
                  </div>
                </div>

                {kundliError && <p className="text-xs text-rose-400">{kundliError}</p>}

                <button
                  type="submit"
                  disabled={kundliLoading}
                  className="w-full py-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic hover:brightness-110 transition disabled:opacity-60"
                >
                  {kundliLoading ? 'Calculating Sidereal Positions...' : 'Generate Free Kundli'}
                </button>
              </form>

              <div className="lg:col-span-6">
                {previewKundli ? (
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs">
                      <div className="rounded-xl bg-white/[0.04] border border-white/10 p-3">
                        <p className="text-slate-400">Ascendant</p>
                        <p className="font-semibold text-amber-300 mt-0.5">{previewKundli.ascendant_sign}</p>
                      </div>
                      <div className="rounded-xl bg-white/[0.04] border border-white/10 p-3">
                        <p className="text-slate-400">Moon Rashi</p>
                        <p className="font-semibold text-white mt-0.5">{previewKundli.moon_sign}</p>
                      </div>
                      <div className="rounded-xl bg-white/[0.04] border border-white/10 p-3">
                        <p className="text-slate-400">Nakshatra</p>
                        <p className="font-semibold text-purple-200 mt-0.5">{previewKundli.moon_nakshatra} (P{previewKundli.moon_pada})</p>
                      </div>
                      <div className="rounded-xl bg-white/[0.04] border border-white/10 p-3">
                        <p className="text-slate-400">Mahadasha</p>
                        <p className="font-semibold text-emerald-300 mt-0.5">{previewKundli.dasha?.current_mahadasha?.planet}</p>
                      </div>
                    </div>

                    <div className="flex items-center justify-between">
                      <span className="text-xs text-slate-400">Lahiri Ayanamsa: {previewKundli.ayanamsa_value}°</span>
                      <div className="inline-flex rounded-lg border border-amber-400/25 overflow-hidden text-xs">
                        <button
                          type="button"
                          onClick={() => setChartStyle('north')}
                          className={`px-3 py-1 ${chartStyle === 'north' ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'text-slate-300'}`}
                        >
                          North Indian
                        </button>
                        <button
                          type="button"
                          onClick={() => setChartStyle('south')}
                          className={`px-3 py-1 ${chartStyle === 'south' ? 'bg-amber-400 text-cosmic-950 font-semibold' : 'text-slate-300'}`}
                        >
                          South Indian
                        </button>
                      </div>
                    </div>

                    <KundliChartSVG chart={previewKundli.charts?.D1} styleType={chartStyle} title="D1 Rashi Chart" />
                  </div>
                ) : (
                  <div className="h-full min-h-[300px] rounded-2xl border border-dashed border-amber-400/25 bg-white/[0.02] flex flex-col items-center justify-center p-6 text-center space-y-3">
                    <Star className="w-8 h-8 text-amber-400/80" />
                    <p className="text-sm text-slate-200 font-medium">Your Real Sidereal Kundli Appears Here</p>
                    <p className="text-xs text-slate-400 max-w-sm">
                      Submit the birth form to inspect your Ascendant, Moon Sign, Nakshatra, Dasha, and North/South Indian chart.
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>

        {/* 6. AI Astrologer Preview (WhatsApp-style Banglish) */}
        <section id="ai-preview" className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
            <div className="lg:col-span-5 space-y-4">
              <span className="text-xs uppercase tracking-widest text-amber-400 font-semibold">Natural Multilingual NLU</span>
              <h2 className="font-display text-2xl sm:text-3xl font-bold text-white">
                Talk Like WhatsApp — In Banglish, Bengali, Hindi, or English
              </h2>
              <p className="text-sm text-slate-300 leading-relaxed">
                No stiff commands or forced English. Ask questions naturally with everyday spelling like &ldquo;Amar biye kobe hobe?&rdquo;, &ldquo;Amr career kmn jabe?&rdquo;, or &ldquo;Meri shaadi kab hogi?&rdquo; and VEDIC AI automatically responds in your language using your real birth chart.
              </p>
              <Link
                to="/dashboard/ai-astrologer"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic"
              >
                <MessageCircle className="w-4 h-4" /> Start Free AI Consultation
              </Link>
            </div>

            <div className="lg:col-span-7 cosmic-card rounded-3xl p-5 sm:p-6 space-y-3.5">
              <div className="flex items-center justify-between pb-3 border-b border-white/10">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-full bg-amber-400/20 border border-amber-400/40 flex items-center justify-center">
                    <Sparkles className="w-4 h-4 text-amber-300" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-white">VEDIC AI Astrologer</p>
                    <p className="text-[11px] text-emerald-300">Auto-detects Banglish · Bengali · Hindi · English</p>
                  </div>
                </div>
                <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-purple-500/20 text-purple-200 border border-purple-400/30">
                  Banglish Mode
                </span>
              </div>

              <div className="flex justify-end">
                <div className="max-w-[82%] rounded-2xl rounded-br-sm bg-gradient-to-r from-amber-500/25 to-purple-600/30 border border-amber-400/30 px-4 py-2.5 text-sm text-white">
                  Amar biye kobe hobe?
                </div>
              </div>
              <div className="flex justify-start">
                <div className="max-w-[88%] rounded-2xl rounded-bl-sm bg-[#0D1333] border border-white/10 px-4 py-2.5 text-xs sm:text-sm text-slate-200 leading-relaxed">
                  Tomar marriage timing analyze korar jonno tomar 7th House, Venus, Jupiter ebong current Mahadasha check korte hobe. Tomar saved Kundli onujayi traditional astrological indications o Dasha window dekhano hoy.
                </div>
              </div>
              <div className="flex justify-end">
                <div className="max-w-[82%] rounded-2xl rounded-br-sm bg-gradient-to-r from-amber-500/25 to-purple-600/30 border border-amber-400/30 px-4 py-2.5 text-sm text-white">
                  Amar career kemon hobe?
                </div>
              </div>
              <div className="flex justify-start">
                <div className="max-w-[88%] rounded-2xl rounded-bl-sm bg-[#0D1333] border border-white/10 px-4 py-2.5 text-xs sm:text-sm text-slate-200 leading-relaxed">
                  Tomar 10th House, 10th Lord, Saturn, D10 Dashamsa ebong current Dasha analyze kore career-related traditional Vedic interpretation dite pari.
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 7. How It Works */}
        <section className="py-14 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <h2 className="font-display text-2xl sm:text-3xl font-bold text-white text-center mb-10">How VEDIC AI Works</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              { step: '01', title: 'Enter Birth Details', desc: 'Register free and enter your birth date, exact time, and city with automatic coordinates & timezone.' },
              { step: '02', title: 'Real Astronomical Engine', desc: 'Our Sidereal engine computes your D1, D9, D10, Nakshatras, Yogas, Doshas & Vimshottari Dasha.' },
              { step: '03', title: 'Chat Naturally in Your Language', desc: 'Ask anything in Banglish, Bengali, Hindi, Hinglish, or English—grounded strictly in your chart.' },
            ].map((item) => (
              <div key={item.step} className="cosmic-card rounded-2xl p-6 space-y-2 relative overflow-hidden">
                <span className="font-display text-4xl font-bold text-amber-400/20">{item.step}</span>
                <h3 className="text-lg font-semibold text-white">{item.title}</h3>
                <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* 8. Horoscope Section */}
        <section id="horoscope" className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="cosmic-card rounded-3xl p-6 sm:p-10 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h2 className="font-display text-2xl sm:text-3xl font-bold text-white">Today&apos;s Transit Rashi Horoscope</h2>
                <p className="text-xs sm:text-sm text-slate-400 mt-1">
                  Calculated from live sidereal planetary transits (general Rashi overview, distinct from personalized Kundli readings).
                </p>
              </div>
              <Link to="/dashboard/horoscope" className="text-xs text-amber-300 hover:underline font-medium">
                View Weekly, Monthly & Yearly →
              </Link>
            </div>

            <div className="flex flex-wrap gap-2">
              {RASHI_LIST.map((r) => (
                <button
                  key={r}
                  onClick={() => setSelectedRashi(r)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-medium transition ${
                    selectedRashi === r
                      ? 'bg-amber-400 text-cosmic-950 font-semibold'
                      : 'bg-white/5 text-slate-300 hover:bg-white/10'
                  }`}
                >
                  {r}
                </button>
              ))}
            </div>

            {horoscope?.horoscopes?.[0] && (
              <div className="rounded-2xl bg-[#070B1E]/90 border border-amber-400/20 p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="text-lg font-semibold text-amber-300">
                    {horoscope.horoscopes[0].rashi} ({horoscope.horoscopes[0].english})
                  </h3>
                  <span className="text-xs text-slate-400">Transit Date: {horoscope.target_date}</span>
                </div>
                <p className="text-sm text-slate-200 leading-relaxed">{horoscope.horoscopes[0].overview}</p>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2 text-xs">
                  <div className="p-3 rounded-xl bg-white/[0.03] border border-white/5">
                    <span className="text-amber-300 font-semibold block mb-1">Career</span>
                    <span className="text-slate-300">{horoscope.horoscopes[0].career}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-white/[0.03] border border-white/5">
                    <span className="text-purple-300 font-semibold block mb-1">Relationships</span>
                    <span className="text-slate-300">{horoscope.horoscopes[0].relationships}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-white/[0.03] border border-white/5">
                    <span className="text-emerald-300 font-semibold block mb-1">Finance</span>
                    <span className="text-slate-300">{horoscope.horoscopes[0].finance}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>

        {/* 9. Kundli Matching Section */}
        <section id="matching" className="py-14 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div className="cosmic-card rounded-3xl p-6 sm:p-10 flex flex-col lg:flex-row items-center justify-between gap-8">
            <div className="space-y-3 max-w-2xl">
              <span className="text-xs uppercase tracking-widest text-amber-400 font-semibold">Ashtakoota Guna Milan</span>
              <h2 className="font-display text-2xl sm:text-3xl font-bold text-white">
                Traditional 36-Guna Kundli Matching & Mangal Dosha Check
              </h2>
              <p className="text-sm text-slate-300 leading-relaxed">
                Evaluate compatibility between two birth charts across all 8 classical Kootas—Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot, and Nadi—plus real Mangal Dosha comparison and side-by-side D1 charts.
              </p>
            </div>
            <Link
              to="/dashboard/matching"
              className="px-6 py-3.5 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic shrink-0 inline-flex items-center gap-2"
            >
              <HeartHandshake className="w-4 h-4" /> Check Compatibility Free
            </Link>
          </div>
        </section>

        {/* 10. FAQ Section */}
        <section id="faq" className="py-14 px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto">
          <h2 className="font-display text-2xl sm:text-3xl font-bold text-white text-center mb-8">Frequently Asked Questions</h2>
          <div className="space-y-3">
            {FAQS.map((item, idx) => (
              <div key={item.q} className="cosmic-card rounded-2xl overflow-hidden">
                <button
                  onClick={() => setOpenFaq(openFaq === idx ? -1 : idx)}
                  className="w-full px-5 py-4 text-left flex items-center justify-between gap-4 text-sm sm:text-base font-medium text-white"
                >
                  <span>{item.q}</span>
                  <ChevronDown className={`w-4 h-4 text-amber-400 shrink-0 transition-transform ${openFaq === idx ? 'rotate-180' : ''}`} />
                </button>
                {openFaq === idx && (
                  <div className="px-5 pb-4 text-xs sm:text-sm text-slate-300 leading-relaxed border-t border-white/5 pt-3">
                    {item.a}
                  </div>
                )}
              </div>
            ))}
          </div>
          <div className="mt-8">
            <DisclaimerBanner />
          </div>
        </section>
      </main>

      {/* 11. Footer */}
      <Footer />
    </div>
  );
}

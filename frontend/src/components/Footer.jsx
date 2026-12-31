import React from 'react';
import { Link } from 'react-router-dom';
import { Sparkles } from 'lucide-react';
import DisclaimerBanner from './DisclaimerBanner';

export default function Footer() {
  return (
    <footer className="border-t border-amber-400/15 bg-[#040610]/90 mt-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-amber-400" />
              <span className="font-display font-bold text-lg gold-gradient-text">VEDIC AI</span>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Your Personal AI Vedic Astrologer. Accurate sidereal Lahiri calculations combined with natural Banglish, Bengali, Hindi, Hinglish, and English guidance.
            </p>
            <p className="text-xs font-medium text-emerald-300">100% Free to Access – No Subscription Required.</p>
          </div>
          <div>
            <h4 className="text-sm font-semibold text-amber-300 mb-3">Astrology Tools</h4>
            <ul className="space-y-2 text-xs text-slate-400">
              <li><a href="/#free-kundli" className="hover:text-white">Free Kundli Generator</a></li>
              <li><a href="/#horoscope" className="hover:text-white">Rashi Horoscope</a></li>
              <li><Link to="/dashboard/panchang" className="hover:text-white">Daily Panchang</Link></li>
              <li><Link to="/dashboard/matching" className="hover:text-white">Ashtakoota Kundli Matching</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-sm font-semibold text-amber-300 mb-3">AI Consultation</h4>
            <ul className="space-y-2 text-xs text-slate-400">
              <li><Link to="/dashboard/ai-astrologer" className="hover:text-white">Talk to AI Astrologer</Link></li>
              <li><Link to="/dashboard/dasha" className="hover:text-white">Vimshottari Dasha</Link></li>
              <li><Link to="/dashboard/remedies" className="hover:text-white">Traditional Remedies</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-sm font-semibold text-amber-300 mb-3">Account & Privacy</h4>
            <ul className="space-y-2 text-xs text-slate-400">
              <li><Link to="/login" className="hover:text-white">Sign In</Link></li>
              <li><Link to="/register" className="hover:text-white">Register Free</Link></li>
              <li><Link to="/forgot-password" className="hover:text-white">Password Recovery</Link></li>
              <li><span className="text-slate-500">Private conversations stay strictly private.</span></li>
            </ul>
          </div>
        </div>

        <DisclaimerBanner />

        <div className="pt-4 border-t border-white/10 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-500">
          <p>© {new Date().getFullYear()} VEDIC AI – Your Personal AI Astrologer. All standard features free.</p>
          <p>Sidereal Lahiri Ayanamsa · Traditional Jyotisha Framework</p>
        </div>
      </div>
    </footer>
  );
}

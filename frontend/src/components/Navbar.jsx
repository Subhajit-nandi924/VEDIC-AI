import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Menu, Sparkles, X, ShieldCheck, LayoutDashboard, LogOut } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <header className="sticky top-0 z-40 border-b border-amber-400/15 bg-[#050714]/85 backdrop-blur-xl">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2.5 group shrink-0">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-400 to-purple-600 p-0.5 shadow-cosmic">
            <div className="w-full h-full rounded-[10px] bg-cosmic-950 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-amber-400 group-hover:scale-110 transition" />
            </div>
          </div>
          <div>
            <span className="font-display font-bold tracking-wider text-base sm:text-lg gold-gradient-text">VEDIC AI</span>
            <p className="text-[10px] text-slate-400 -mt-1 hidden sm:block">Personal AI Astrologer</p>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-6 text-sm text-slate-300">
          <a href="/#vedic-intro" className="hover:text-amber-300 transition">Vedic Astrology</a>
          <a href="/#free-kundli" className="hover:text-amber-300 transition">Free Kundli</a>
          <a href="/#ai-preview" className="hover:text-amber-300 transition">Banglish AI</a>
          <a href="/#horoscope" className="hover:text-amber-300 transition">Horoscope</a>
          <a href="/#matching" className="hover:text-amber-300 transition">Matching</a>
          <a href="/#faq" className="hover:text-amber-300 transition">FAQ</a>
        </nav>

        <div className="hidden md:flex items-center gap-3">
          {user ? (
            <>
              {(user.role === 'ADMIN' || user.role === 'SUPER_ADMIN') && (
                <Link
                  to="/admin"
                  className="px-3 py-1.5 rounded-lg border border-purple-400/35 text-purple-200 hover:bg-purple-900/40 text-xs font-medium flex items-center gap-1.5"
                >
                  <ShieldCheck className="w-3.5 h-3.5 text-amber-300" /> Admin
                </Link>
              )}
              <Link
                to="/dashboard"
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm hover:brightness-110 flex items-center gap-1.5"
              >
                <LayoutDashboard className="w-4 h-4" /> Dashboard
              </Link>
              <button
                onClick={handleLogout}
                className="p-2 rounded-lg text-slate-300 hover:text-white hover:bg-white/5"
                title="Logout"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="px-3.5 py-2 text-sm text-slate-200 hover:text-amber-300 font-medium">
                Sign In
              </Link>
              <Link
                to="/register"
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic hover:brightness-110 transition"
              >
                Get Started Free
              </Link>
            </>
          )}
        </div>

        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="md:hidden p-2 rounded-lg text-slate-200 hover:bg-white/10"
          aria-label="Toggle Menu"
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden border-t border-amber-400/15 bg-[#070919]/95 px-4 py-4 space-y-3">
          <div className="grid grid-cols-2 gap-2 text-sm text-slate-300">
            <a href="/#vedic-intro" onClick={() => setMobileOpen(false)} className="py-1.5 hover:text-amber-300">Vedic Astrology</a>
            <a href="/#free-kundli" onClick={() => setMobileOpen(false)} className="py-1.5 hover:text-amber-300">Free Kundli</a>
            <a href="/#ai-preview" onClick={() => setMobileOpen(false)} className="py-1.5 hover:text-amber-300">Banglish AI</a>
            <a href="/#horoscope" onClick={() => setMobileOpen(false)} className="py-1.5 hover:text-amber-300">Horoscope</a>
            <a href="/#matching" onClick={() => setMobileOpen(false)} className="py-1.5 hover:text-amber-300">Matching</a>
            <a href="/#faq" onClick={() => setMobileOpen(false)} className="py-1.5 hover:text-amber-300">FAQ</a>
          </div>
          <div className="pt-2 border-t border-white/10 flex flex-col gap-2">
            {user ? (
              <>
                <Link to="/dashboard" onClick={() => setMobileOpen(false)} className="w-full text-center py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-sm">
                  Go to Dashboard
                </Link>
                {(user.role === 'ADMIN' || user.role === 'SUPER_ADMIN') && (
                  <Link to="/admin" onClick={() => setMobileOpen(false)} className="w-full text-center py-2 rounded-xl border border-purple-400/35 text-purple-200 text-sm">
                    Admin Panel
                  </Link>
                )}
              </>
            ) : (
              <>
                <Link to="/login" onClick={() => setMobileOpen(false)} className="w-full text-center py-2 rounded-xl border border-white/15 text-slate-200 text-sm">
                  Sign In
                </Link>
                <Link to="/register" onClick={() => setMobileOpen(false)} className="w-full text-center py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-sm">
                  Create Free Account
                </Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
}

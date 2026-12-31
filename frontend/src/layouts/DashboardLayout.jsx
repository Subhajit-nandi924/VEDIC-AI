import React, { useState } from 'react';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  MessageSquare,
  Sparkles,
  Sun,
  HeartHandshake,
  Calendar,
  Clock,
  Briefcase,
  Heart,
  Coins,
  Leaf,
  History,
  User,
  Settings,
  LogOut,
  Menu,
  X,
  ShieldCheck,
  Compass,
  Hash,
  Hand,
  BookOpen,
  CalendarDays,
  Mic,
  FileText,
  Sparkle,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/dashboard/ai-astrologer', label: 'AI Astrologer', icon: MessageSquare },
  { to: '/dashboard/voice', label: 'AI Voice Consult', icon: Mic },
  { to: '/dashboard/kundli', label: 'My Kundli', icon: Sparkles },
  { to: '/dashboard/horoscope', label: 'Horoscope', icon: Sun },
  { to: '/dashboard/matching', label: 'Kundli Matching', icon: HeartHandshake },
  { to: '/dashboard/panchang', label: 'Panchang', icon: Calendar },
  { to: '/dashboard/muhurat', label: 'Shubh Muhurat', icon: Compass },
  { to: '/dashboard/calendar', label: 'Astrology Calendar', icon: CalendarDays },
  { to: '/dashboard/dasha', label: 'Dasha Analysis', icon: Clock },
  { to: '/dashboard/career', label: 'Career Astrology', icon: Briefcase },
  { to: '/dashboard/marriage', label: 'Marriage Astrology', icon: Heart },
  { to: '/dashboard/love', label: 'Love & Relationship', icon: Sparkle },
  { to: '/dashboard/finance', label: 'Finance Astrology', icon: Coins },
  { to: '/dashboard/numerology', label: 'Numerology', icon: Hash },
  { to: '/dashboard/palmistry', label: 'Palmistry', icon: Hand },
  { to: '/dashboard/remedies', label: 'Remedies', icon: Leaf },
  { to: '/dashboard/learning', label: 'Learning Centre', icon: BookOpen },
  { to: '/dashboard/reports', label: 'Download Reports', icon: FileText },
  { to: '/dashboard/history', label: 'Chat History', icon: History },
  { to: '/dashboard/profile', label: 'My Profile', icon: User },
  { to: '/dashboard/settings', label: 'Settings', icon: Settings },
];

export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const navContent = (
    <div className="flex flex-col h-full">
      <div className="px-4 py-4 border-b border-amber-400/15 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-amber-400" />
          <span className="font-display font-bold tracking-wider gold-gradient-text">VEDIC AI</span>
        </Link>
        <button onClick={() => setSidebarOpen(false)} className="lg:hidden p-1 text-slate-400 hover:text-white">
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="px-4 py-3 border-b border-white/5 bg-white/[0.02]">
        <p className="text-xs font-semibold text-white truncate">{user?.full_name}</p>
        <p className="text-[11px] text-amber-300/80 font-mono">{user?.user_uid}</p>
      </div>

      <nav className="flex-1 overflow-y-auto px-2.5 py-3 space-y-1">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            onClick={() => setSidebarOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-2.5 px-3 py-2 rounded-xl text-sm transition ${
                isActive
                  ? 'bg-gradient-to-r from-amber-400/20 to-purple-600/25 text-amber-200 border border-amber-400/30 font-medium'
                  : 'text-slate-300 hover:text-white hover:bg-white/5'
              }`
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            <span className="truncate">{label}</span>
          </NavLink>
        ))}

        {(user?.role === 'ADMIN' || user?.role === 'SUPER_ADMIN') && (
          <Link
            to="/admin"
            className="mt-3 flex items-center gap-2.5 px-3 py-2 rounded-xl text-sm bg-purple-700/25 border border-purple-400/30 text-purple-200 hover:bg-purple-700/40"
          >
            <ShieldCheck className="w-4 h-4 text-amber-300 shrink-0" />
            <span>Admin Dashboard</span>
          </Link>
        )}
      </nav>

      <div className="p-3 border-t border-white/10">
        <button
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-sm text-rose-300 hover:bg-rose-500/10 transition"
        >
          <LogOut className="w-4 h-4" /> Logout
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-transparent overflow-x-hidden">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 border-r border-amber-400/15 bg-[#06091A]/90 backdrop-blur-xl sticky top-0 h-screen">
        {navContent}
      </aside>

      {/* Mobile Drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 bg-[#070A1D] border-r border-amber-400/20 h-full">{navContent}</div>
          <div className="flex-1 bg-black/60" onClick={() => setSidebarOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="lg:hidden sticky top-0 z-30 h-14 px-4 border-b border-amber-400/15 bg-[#06091A]/90 backdrop-blur-xl flex items-center justify-between">
          <button onClick={() => setSidebarOpen(true)} className="p-2 rounded-lg text-slate-200 hover:bg-white/10">
            <Menu className="w-5 h-5" />
          </button>
          <span className="font-display font-bold gold-gradient-text">VEDIC AI</span>
          <Link to="/dashboard/ai-astrologer" className="text-xs px-2.5 py-1 rounded-lg bg-amber-400 text-cosmic-950 font-semibold">
            AI Chat
          </Link>
        </header>

        <main className="flex-1 p-4 pb-24 sm:p-6 sm:pb-24 lg:p-8 lg:pb-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>

        {/* Mobile Bottom Navigation */}
        <nav className="lg:hidden fixed bottom-0 inset-x-0 z-30 h-16 bg-[#06091A]/95 backdrop-blur-xl border-t border-amber-400/20 grid grid-cols-5 items-center text-[10px]">
          <NavLink to="/dashboard" end className={({ isActive }) => `flex flex-col items-center gap-0.5 ${isActive ? 'text-amber-300 font-semibold' : 'text-slate-400'}`}>
            <LayoutDashboard className="w-4 h-4" /> Home
          </NavLink>
          <NavLink to="/dashboard/ai-astrologer" className={({ isActive }) => `flex flex-col items-center gap-0.5 ${isActive ? 'text-amber-300 font-semibold' : 'text-slate-400'}`}>
            <MessageSquare className="w-4 h-4" /> AI Chat
          </NavLink>
          <NavLink to="/dashboard/kundli" className={({ isActive }) => `flex flex-col items-center gap-0.5 ${isActive ? 'text-amber-300 font-semibold' : 'text-slate-400'}`}>
            <Sparkles className="w-4 h-4" /> Kundli
          </NavLink>
          <NavLink to="/dashboard/panchang" className={({ isActive }) => `flex flex-col items-center gap-0.5 ${isActive ? 'text-amber-300 font-semibold' : 'text-slate-400'}`}>
            <Calendar className="w-4 h-4" /> Panchang
          </NavLink>
          <button type="button" onClick={() => setSidebarOpen(true)} className="flex flex-col items-center gap-0.5 text-slate-300">
            <Menu className="w-4 h-4" /> Services
          </button>
        </nav>
      </div>
    </div>
  );
}

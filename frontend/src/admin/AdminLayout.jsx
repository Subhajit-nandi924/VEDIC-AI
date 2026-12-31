import React, { useState } from 'react';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  Activity,
  BarChart3,
  Shield,
  Settings,
  ArrowLeft,
  LogOut,
  Menu,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function AdminLayout() {
  const [open, setOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const isSuperAdmin = user?.role === 'SUPER_ADMIN';

  const links = [
    { to: '/admin', label: 'Admin Overview', icon: LayoutDashboard, end: true },
    { to: '/admin/users', label: 'User Management', icon: Users },
    { to: '/admin/activity', label: 'Activity Logs', icon: Activity },
    { to: '/admin/analytics', label: 'Analytics & Notices', icon: BarChart3 },
    ...(isSuperAdmin
      ? [
          { to: '/admin/admins', label: 'Admin Management', icon: Shield },
          { to: '/admin/settings', label: 'System Settings', icon: Settings },
        ]
      : []),
  ];

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const sidebar = (
    <div className="flex flex-col h-full">
      <div className="px-4 py-4 border-b border-amber-400/15 flex items-center justify-between">
        <div>
          <span className="font-display font-bold text-base gold-gradient-text">VEDIC AI ADMIN</span>
          <p className="text-[10px] text-purple-300">{user?.role}</p>
        </div>
        <button onClick={() => setOpen(false)} className="lg:hidden text-slate-400">
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 p-3 space-y-1">
        {links.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            onClick={() => setOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-2.5 px-3 py-2 rounded-xl text-sm transition ${
                isActive
                  ? 'bg-purple-700/40 text-amber-200 border border-amber-400/30 font-medium'
                  : 'text-slate-300 hover:bg-white/5'
              }`
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-3 border-t border-white/10 space-y-2">
        <Link
          to="/dashboard"
          className="w-full flex items-center justify-center gap-2 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-xs text-slate-200"
        >
          <ArrowLeft className="w-3.5 h-3.5" /> User Dashboard
        </Link>
        <button
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 py-2 rounded-xl text-xs text-rose-300 hover:bg-rose-500/10"
        >
          <LogOut className="w-3.5 h-3.5" /> Logout
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex overflow-x-hidden">
      <aside className="hidden lg:block w-64 shrink-0 border-r border-amber-400/15 bg-[#06091A]/95 sticky top-0 h-screen">
        {sidebar}
      </aside>
      {open && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 bg-[#070A1D] border-r border-amber-400/20 h-full">{sidebar}</div>
          <div className="flex-1 bg-black/60" onClick={() => setOpen(false)} />
        </div>
      )}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="lg:hidden h-14 px-4 border-b border-amber-400/15 bg-[#06091A]/90 flex items-center justify-between">
          <button onClick={() => setOpen(true)} className="p-2 text-slate-200">
            <Menu className="w-5 h-5" />
          </button>
          <span className="font-display font-bold gold-gradient-text text-sm">ADMIN CONSOLE</span>
          <Link to="/dashboard" className="text-xs text-amber-300">Exit</Link>
        </header>
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

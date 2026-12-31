import React, { useEffect, useState } from 'react';
import { Server } from 'lucide-react';
import { apiFetch } from '../services/api';

export default function AdminDashboardPage() {
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [system, setSystem] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([apiFetch('/api/admin/dashboard'), apiFetch('/api/admin/analytics'), apiFetch('/api/admin/system')])
      .then(([d, a, s]) => {
        setStats(d.stats);
        setAnalytics(a);
        setSystem(s.system);
      })
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="text-sm text-rose-400">{error}</p>;
  if (!stats) return <p className="text-sm text-amber-300">Loading real-time platform statistics...</p>;

  const cards = [
    { label: 'Total Registered Users', val: stats.total_users },
    { label: 'Active Users', val: stats.active_users },
    { label: 'Inactive Users', val: stats.inactive_users },
    { label: 'Suspended Users', val: stats.suspended_users },
    { label: "Today's Registrations", val: stats.today_registrations },
    { label: 'Weekly Registrations', val: stats.weekly_registrations },
    { label: 'Monthly Registrations', val: stats.monthly_registrations },
    { label: 'Total Logins', val: stats.total_logins },
    { label: 'Currently Active Sessions', val: stats.active_sessions },
    { label: 'Total AI Conversations', val: stats.total_ai_conversations },
    { label: 'Total Kundli Generations', val: stats.total_kundli_generations },
    { label: 'Total Kundli Matchings', val: stats.total_kundli_matchings },
    { label: 'Horoscope Views', val: stats.total_horoscope_views ?? 0 },
    { label: 'Numerology Reports', val: stats.total_numerology_reports ?? 0 },
    { label: 'Palmistry Readings', val: stats.total_palmistry_readings ?? 0 },
  ];

  const maxDaily = Math.max(1, ...(analytics?.daily_series || []).map((d) => Math.max(d.registrations, d.activity_events)));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Platform Admin Overview</h1>
        <p className="text-xs text-slate-400">Live PostgreSQL / SQLite database statistics. Private user chats remain strictly private.</p>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3.5">
        {cards.map((c) => (
          <div key={c.label} className="cosmic-card rounded-2xl p-4">
            <p className="text-[11px] text-slate-400">{c.label}</p>
            <p className="font-display text-2xl font-bold text-amber-300 mt-1">{c.val}</p>
          </div>
        ))}
      </div>

      {system && (
        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Server className="w-4 h-4 text-emerald-400" /> System Monitoring
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 text-xs">
            <div className="p-3 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Status</span><strong className="text-emerald-300 uppercase">{system.status}</strong></div>
            <div className="p-3 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Database</span><strong className="text-white">{system.database_dialect}</strong></div>
            <div className="p-3 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">AI Provider</span><strong className="text-amber-200">{system.ai_provider_mode}</strong></div>
            <div className="p-3 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Ayanamsa</span><strong className="text-white">{system.default_ayanamsa}</strong></div>
            <div className="p-3 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">24h Failed Logins</span><strong className="text-rose-300">{system.failed_logins_24h}</strong></div>
            <div className="p-3 rounded-xl bg-white/[0.03]"><span className="text-slate-400 block">Total Logs</span><strong className="text-white">{system.total_activity_logs}</strong></div>
          </div>
        </div>
      )}

      {analytics && (
        <div className="cosmic-card rounded-2xl p-5 space-y-4">
          <h3 className="text-sm font-semibold text-white">14-Day Registrations & Activity Trend</h3>
          <div className="flex items-end justify-between gap-1.5 h-36 pt-4 overflow-x-auto">
            {analytics.daily_series.map((d) => (
              <div key={d.date} className="flex-1 flex flex-col items-center gap-1 min-w-[28px]" title={`${d.date}: ${d.registrations} regs, ${d.activity_events} events`}>
                <div className="w-full flex items-end justify-center gap-0.5 h-24">
                  <div
                    className="w-2.5 rounded-t bg-amber-400"
                    style={{ height: `${Math.max(4, (d.registrations / maxDaily) * 100)}%` }}
                  />
                  <div
                    className="w-2.5 rounded-t bg-purple-400/80"
                    style={{ height: `${Math.max(4, (d.activity_events / maxDaily) * 100)}%` }}
                  />
                </div>
                <span className="text-[9px] text-slate-400">{d.date.slice(5)}</span>
              </div>
            ))}
          </div>
          <div className="flex gap-4 text-[11px] text-slate-400">
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 bg-amber-400 rounded-sm" /> Registrations</span>
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 bg-purple-400/80 rounded-sm" /> Activity Events</span>
          </div>
        </div>
      )}
    </div>
  );
}

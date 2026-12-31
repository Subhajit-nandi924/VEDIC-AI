import React, { useEffect, useState } from 'react';
import { Trash2 } from 'lucide-react';
import { apiFetch } from '../services/api';

function HorizontalBars({ title, items, labelKey, valueKey, colorClass = 'bg-amber-400' }) {
  const maxVal = Math.max(1, ...items.map((i) => i[valueKey] || 0));
  return (
    <div className="cosmic-card rounded-2xl p-5 space-y-3">
      <h3 className="text-sm font-semibold text-white">{title}</h3>
      {items.length === 0 ? (
        <p className="text-xs text-slate-400">No data recorded yet.</p>
      ) : (
        <div className="space-y-2.5">
          {items.map((item) => (
            <div key={item[labelKey]} className="space-y-1 text-xs">
              <div className="flex justify-between text-slate-300">
                <span className="capitalize">{item[labelKey]}</span>
                <span className="font-semibold text-white">{item[valueKey]}</span>
              </div>
              <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                <div
                  className={`h-full rounded-full ${colorClass}`}
                  style={{ width: `${Math.max(4, ((item[valueKey] || 0) / maxVal) * 100)}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function AdminAnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [announcements, setAnnouncements] = useState([]);
  const [noticeForm, setNoticeForm] = useState({ title: '', message: '', level: 'info', is_active: true });

  const load = async () => {
    const [a, n] = await Promise.all([apiFetch('/api/admin/analytics'), apiFetch('/api/admin/announcements')]);
    setAnalytics(a);
    setAnnouncements(n.announcements || []);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const handleCreateNotice = async (e) => {
    e.preventDefault();
    await apiFetch('/api/admin/announcements', { method: 'POST', body: noticeForm });
    setNoticeForm({ title: '', message: '', level: 'info', is_active: true });
    load();
  };

  const handleDeleteNotice = async (id) => {
    await apiFetch(`/api/admin/announcements/${id}`, { method: 'DELETE' });
    load();
  };

  const handleToggleNotice = async (a) => {
    await apiFetch(`/api/admin/announcements/${a.id}`, {
      method: 'PATCH',
      body: { title: a.title, message: a.message, level: a.level, is_active: !a.is_active },
    });
    load();
  };

  if (!analytics) return <p className="text-sm text-amber-300">Loading analytics...</p>;

  const loginBars = [
    { label: 'Successful Logins', count: analytics.login_stats.successful_logins },
    { label: 'Failed Logins', count: analytics.login_stats.failed_logins },
    { label: 'Logouts', count: analytics.login_stats.logouts },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Analytics & Announcements</h1>
        <p className="text-xs text-slate-400">Monthly registrations, login health, AI language/topic usage, feature usage, and notices.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <HorizontalBars title="Monthly Registrations" items={analytics.monthly_registrations} labelKey="month" valueKey="registrations" />
        <HorizontalBars title="Feature Usage" items={analytics.feature_usage} labelKey="feature" valueKey="count" colorClass="bg-purple-400" />
        <HorizontalBars title="Login Statistics" items={loginBars} labelKey="label" valueKey="count" colorClass="bg-emerald-400" />
        <HorizontalBars title="AI Usage by Language" items={analytics.ai_usage.by_language} labelKey="language" valueKey="count" colorClass="bg-amber-300" />
      </div>

      <HorizontalBars title="AI Usage by Astrology Topic" items={analytics.ai_usage.by_topic} labelKey="topic" valueKey="count" colorClass="bg-indigo-400" />

      {/* Announcements Manager */}
      <div className="cosmic-card rounded-2xl p-6 space-y-4">
        <h3 className="text-base font-semibold text-amber-300">Platform Announcements</h3>
        <form onSubmit={handleCreateNotice} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input
            type="text"
            required
            placeholder="Announcement Title"
            value={noticeForm.title}
            onChange={(e) => setNoticeForm({ ...noticeForm, title: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <input
            type="text"
            required
            placeholder="Message for users..."
            value={noticeForm.message}
            onChange={(e) => setNoticeForm({ ...noticeForm, message: e.target.value })}
            className="sm:col-span-2 px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <button type="submit" className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
            Publish Notice
          </button>
        </form>

        <div className="space-y-2">
          {announcements.map((a) => (
            <div key={a.id} className="p-3 rounded-xl bg-white/[0.03] flex items-center justify-between gap-3 text-xs">
              <div>
                <strong className="text-white">{a.title}:</strong> <span className="text-slate-300">{a.message}</span>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <button
                  onClick={() => handleToggleNotice(a)}
                  className={`px-2.5 py-1 rounded-lg text-[10px] font-semibold ${
                    a.is_active ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-600/30 text-slate-300'
                  }`}
                >
                  {a.is_active ? 'Active' : 'Paused'}
                </button>
                <button onClick={() => handleDeleteNotice(a.id)} className="text-rose-300 hover:text-rose-200 p-1">
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

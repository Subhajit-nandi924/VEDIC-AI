import React, { useEffect, useState } from 'react';
import { apiFetch } from '../services/api';

export default function AdminActivityPage() {
  const [logs, setLogs] = useState([]);
  const [eventType, setEventType] = useState('');
  const [search, setSearch] = useState('');

  const load = async () => {
    const qs = new URLSearchParams();
    if (eventType) qs.set('event_type', eventType);
    if (search.trim()) qs.set('search', search.trim());
    const data = await apiFetch(`/api/admin/activity?${qs.toString()}`);
    setLogs(data.logs || []);
  };

  useEffect(() => {
    load().catch(() => {});
  }, [eventType]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">User Activity Logs</h1>
        <p className="text-xs text-slate-400">Real-time tracking of registration, logins, Kundli generations, AI chats, matching, and status changes.</p>
      </div>

      <div className="cosmic-card rounded-2xl p-4 flex flex-wrap gap-3">
        <select
          value={eventType}
          onChange={(e) => setEventType(e.target.value)}
          className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
        >
          <option value="">All Events</option>
          <option value="REGISTRATION">REGISTRATION</option>
          <option value="LOGIN_SUCCESS">LOGIN_SUCCESS</option>
          <option value="LOGIN_FAILED">LOGIN_FAILED</option>
          <option value="LOGOUT">LOGOUT</option>
          <option value="KUNDLI_GENERATED">KUNDLI_GENERATED</option>
          <option value="AI_CHAT">AI_CHAT</option>
          <option value="KUNDLI_MATCHING">KUNDLI_MATCHING</option>
          <option value="PASSWORD_RESET">PASSWORD_RESET</option>
          <option value="ACCOUNT_STATUS_CHANGE">ACCOUNT_STATUS_CHANGE</option>
        </select>
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && load()}
          placeholder="Filter by email or description..."
          className="flex-1 min-w-[200px] px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
        />
        <button onClick={load} className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
          Filter
        </button>
      </div>

      <div className="cosmic-card rounded-2xl p-4 overflow-x-auto">
        <table className="w-full text-xs text-left border-collapse min-w-[680px]">
          <thead>
            <tr className="border-b border-white/10 text-amber-300">
              <th className="py-2 pr-3">Timestamp</th>
              <th className="py-2 pr-3">Event</th>
              <th className="py-2 pr-3">Actor Email</th>
              <th className="py-2 pr-3">Description</th>
              <th className="py-2">IP Address</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((l) => (
              <tr key={l.id} className="border-b border-white/5 text-slate-200">
                <td className="py-2 pr-3 text-slate-400">{l.created_at.slice(0, 19).replace('T', ' ')}</td>
                <td className="py-2 pr-3 font-semibold text-purple-200">{l.event_type}</td>
                <td className="py-2 pr-3">{l.actor_email || '—'}</td>
                <td className="py-2 pr-3 text-slate-300">{l.description}</td>
                <td className="py-2 text-slate-400">{l.ip_address || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

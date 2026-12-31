import React, { useEffect, useState } from 'react';
import { apiFetch } from '../services/api';

export default function AdminSettingsPage() {
  const [settings, setSettings] = useState([]);
  const [msg, setMsg] = useState('');

  const load = async () => {
    const data = await apiFetch('/api/admin/settings');
    setSettings(data.settings || []);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const handleSave = async (key, value) => {
    setMsg('');
    await apiFetch('/api/admin/settings', { method: 'PATCH', body: { key, value } });
    setMsg(`Updated setting: ${key}`);
    load();
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">System Settings</h1>
        <p className="text-xs text-slate-400">Super Admin configuration for AI provider routing, Ayanamsa defaults, and platform notices.</p>
      </div>
      {msg && <p className="text-xs text-emerald-300">{msg}</p>}
      <div className="space-y-3">
        {settings.map((s) => (
          <SettingRow key={s.key} item={s} onSave={handleSave} />
        ))}
      </div>
    </div>
  );
}

function SettingRow({ item, onSave }) {
  const [val, setVal] = useState(item.value);
  return (
    <div className="cosmic-card rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
      <div className="flex-1">
        <p className="font-semibold text-amber-200 font-mono">{item.key}</p>
        <p className="text-slate-400">{item.description}</p>
      </div>
      <div className="flex items-center gap-2 sm:w-96">
        <input
          type="text"
          value={val}
          onChange={(e) => setVal(e.target.value)}
          className="flex-1 px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-white"
        />
        <button
          onClick={() => onSave(item.key, val)}
          className="px-3.5 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold shrink-0"
        >
          Save
        </button>
      </div>
    </div>
  );
}

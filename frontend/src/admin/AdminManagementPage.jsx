import React, { useEffect, useState } from 'react';
import { Shield } from 'lucide-react';
import { apiFetch } from '../services/api';

export default function AdminManagementPage() {
  const [admins, setAdmins] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [form, setForm] = useState({ full_name: '', email: '', password: '' });
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  const load = async () => {
    const [a, l] = await Promise.all([apiFetch('/api/admin/admins'), apiFetch('/api/admin/audit-logs')]);
    setAdmins(a.admins || []);
    setAuditLogs(l.audit_logs || []);
  };

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      await apiFetch('/api/admin/admins', {
        method: 'POST',
        body: { ...form, password: form.password || null },
      });
      setForm({ full_name: '', email: '', password: '' });
      setMsg('Admin account configured.');
      load();
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const togglePerm = async (admin, key) => {
    await apiFetch(`/api/admin/admins/${admin.id}/permissions`, {
      method: 'PATCH',
      body: { [key]: !admin.permissions[key] },
    });
    load();
  };

  const revokeAdmin = async (adminId) => {
    if (!window.confirm('Remove admin access and revert to standard USER?')) return;
    await apiFetch(`/api/admin/admins/${adminId}`, { method: 'DELETE' });
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white flex items-center gap-2">
          <Shield className="w-6 h-6 text-amber-400" /> Super Admin: Admin Management
        </h1>
        <p className="text-xs text-slate-400">Create admins, configure granular permissions, suspend or remove admin access, and audit privileged actions.</p>
      </div>

      <form onSubmit={handleCreate} className="cosmic-card rounded-2xl p-5 space-y-3">
        <h3 className="text-sm font-semibold text-amber-300">Create or Promote Admin</h3>
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input
            type="text"
            required
            placeholder="Full Name"
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <input
            type="email"
            required
            placeholder="Email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <input
            type="password"
            placeholder="Password (if new user)"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <button type="submit" className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
            Grant Admin Access
          </button>
        </div>
        {msg && <p className="text-xs text-emerald-300">{msg}</p>}
        {err && <p className="text-xs text-rose-400">{err}</p>}
      </form>

      <div className="cosmic-card rounded-2xl p-5 space-y-3">
        <h3 className="text-sm font-semibold text-white">Active Admins & Permissions</h3>
        <div className="space-y-3">
          {admins.map((a) => (
            <div key={a.id} className="p-4 rounded-xl bg-white/[0.03] border border-white/10 space-y-2 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <strong className="text-amber-200">{a.full_name}</strong> ({a.email}) · <span className="text-purple-300">{a.role}</span> · Status: {a.status}
                </div>
                {a.role === 'ADMIN' && (
                  <button onClick={() => revokeAdmin(a.id)} className="px-3 py-1 rounded bg-rose-500/20 text-rose-300">
                    Revoke Admin
                  </button>
                )}
              </div>
              {a.role === 'ADMIN' && (
                <div className="flex flex-wrap gap-2 pt-1">
                  {['can_manage_users', 'can_view_analytics', 'can_manage_announcements', 'can_export_users'].map((permKey) => (
                    <button
                      key={permKey}
                      onClick={() => togglePerm(a, permKey)}
                      className={`px-2.5 py-1 rounded-lg border ${
                        a.permissions[permKey] ? 'bg-emerald-500/20 border-emerald-400/40 text-emerald-200' : 'bg-white/5 border-white/10 text-slate-400'
                      }`}
                    >
                      {permKey.replace('can_', '').replace(/_/g, ' ')}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="cosmic-card rounded-2xl p-5 space-y-3">
        <h3 className="text-sm font-semibold text-white">Privileged Audit Log</h3>
        <div className="space-y-1.5 text-xs max-h-64 overflow-y-auto">
          {auditLogs.map((l) => (
            <div key={l.id} className="p-2.5 rounded-lg bg-white/[0.02] flex justify-between gap-3">
              <span className="text-slate-200">
                <strong className="text-amber-300">{l.action}</strong> — {JSON.stringify(l.details)}
              </span>
              <span className="text-slate-400 shrink-0">{l.created_at.slice(0, 19).replace('T', ' ')}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

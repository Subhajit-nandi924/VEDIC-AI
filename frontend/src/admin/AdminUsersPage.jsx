import React, { useEffect, useState } from 'react';
import { Download, Search, Eye, Trash2 } from 'lucide-react';
import { apiFetch, downloadProtectedFile } from '../services/api';

export default function AdminUsersPage() {
  const [users, setUsers] = useState([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [regDate, setRegDate] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);
  const [err, setErr] = useState('');

  const load = async () => {
    const qs = new URLSearchParams();
    if (search.trim()) qs.set('search', search.trim());
    if (statusFilter) qs.set('status', statusFilter);
    if (roleFilter) qs.set('role', roleFilter);
    if (regDate) qs.set('reg_date', regDate);
    try {
      const data = await apiFetch(`/api/admin/users?${qs.toString()}`);
      setUsers(data.users || []);
      setTotal(data.total || 0);
    } catch (e) {
      setErr(e.message);
    }
  };

  useEffect(() => {
    load();
  }, [statusFilter, roleFilter, regDate]);

  const handleStatusChange = async (userId, nextStatus) => {
    setErr('');
    try {
      await apiFetch(`/api/admin/users/${userId}/status`, {
        method: 'PATCH',
        body: { status: nextStatus },
      });
      load();
    } catch (e) {
      setErr(e.message);
    }
  };

  const handleDelete = async (u) => {
    if (!window.confirm(`Permanently delete user ${u.full_name} (${u.user_uid})?`)) return;
    setErr('');
    try {
      await apiFetch(`/api/admin/users/${u.id}`, { method: 'DELETE' });
      load();
    } catch (e) {
      setErr(e.message);
    }
  };

  const handleInspect = async (userId) => {
    const detail = await apiFetch(`/api/admin/users/${userId}`);
    setSelectedUser(detail);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">User Management</h1>
          <p className="text-xs text-slate-400">Total matching accounts: {total}. Sensitive credentials & private chats are strictly hidden.</p>
        </div>
        <button
          onClick={() => downloadProtectedFile('/api/admin/users/export/csv', 'vedic_ai_users.csv')}
          className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs inline-flex items-center gap-1.5"
        >
          <Download className="w-3.5 h-3.5" /> Export CSV
        </button>
      </div>

      {/* Search & Filters */}
      <div className="cosmic-card rounded-2xl p-4 grid grid-cols-1 sm:grid-cols-5 gap-3">
        <div className="sm:col-span-2 flex gap-2">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && load()}
              placeholder="Search name, email, or User UID..."
              className="w-full pl-9 pr-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
            />
          </div>
          <button onClick={load} className="px-3.5 py-2 rounded-xl bg-purple-600 text-white text-xs font-medium">
            Search
          </button>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
        >
          <option value="">All Statuses</option>
          <option value="ACTIVE">ACTIVE</option>
          <option value="INACTIVE">INACTIVE</option>
          <option value="SUSPENDED">SUSPENDED</option>
        </select>
        <select
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value)}
          className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
        >
          <option value="">All Roles</option>
          <option value="USER">USER</option>
          <option value="ADMIN">ADMIN</option>
          <option value="SUPER_ADMIN">SUPER_ADMIN</option>
        </select>
        <input
          type="date"
          value={regDate}
          onChange={(e) => setRegDate(e.target.value)}
          className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
        />
      </div>

      {err && <p className="text-xs text-rose-400">{err}</p>}

      <div className="cosmic-card rounded-2xl p-4 overflow-x-auto">
        <table className="w-full text-xs text-left border-collapse min-w-[880px]">
          <thead>
            <tr className="border-b border-white/10 text-amber-300">
              <th className="py-2 pr-3">User UID</th>
              <th className="py-2 pr-3">Name & Email</th>
              <th className="py-2 pr-3">Role</th>
              <th className="py-2 pr-3">Status</th>
              <th className="py-2 pr-3">Registered</th>
              <th className="py-2 pr-3">Last Login</th>
              <th className="py-2 pr-3">Last Activity</th>
              <th className="py-2">Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-b border-white/5 text-slate-200">
                <td className="py-2.5 pr-3 font-mono text-amber-200">{u.user_uid}</td>
                <td className="py-2.5 pr-3">
                  <div className="font-medium text-white">{u.full_name}</div>
                  <div className="text-slate-400">{u.email}</div>
                </td>
                <td className="py-2.5 pr-3">{u.role}</td>
                <td className="py-2.5 pr-3">
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                      u.status === 'ACTIVE'
                        ? 'bg-emerald-500/20 text-emerald-300'
                        : u.status === 'SUSPENDED'
                        ? 'bg-rose-500/20 text-rose-300'
                        : 'bg-slate-500/20 text-slate-300'
                    }`}
                  >
                    {u.status}
                  </span>
                </td>
                <td className="py-2.5 pr-3 text-slate-400">{u.registration_date} {u.registration_time}</td>
                <td className="py-2.5 pr-3 text-slate-400">{u.last_login_at ? u.last_login_at.slice(0, 16).replace('T', ' ') : 'Never'}</td>
                <td className="py-2.5 pr-3 text-slate-400">{u.last_active_at ? u.last_active_at.slice(0, 16).replace('T', ' ') : 'Never'}</td>
                <td className="py-2.5 flex items-center gap-1.5">
                  <button onClick={() => handleInspect(u.id)} className="p-1.5 rounded bg-white/5 hover:bg-white/10" title="View details">
                    <Eye className="w-3.5 h-3.5" />
                  </button>
                  {u.status !== 'ACTIVE' && (
                    <button onClick={() => handleStatusChange(u.id, 'ACTIVE')} className="px-2 py-1 rounded bg-emerald-600/30 text-emerald-200 text-[10px]">
                      Activate
                    </button>
                  )}
                  {u.status === 'ACTIVE' && (
                    <>
                      <button onClick={() => handleStatusChange(u.id, 'INACTIVE')} className="px-2 py-1 rounded bg-slate-600/40 text-slate-200 text-[10px]">
                        Deactivate
                      </button>
                      <button onClick={() => handleStatusChange(u.id, 'SUSPENDED')} className="px-2 py-1 rounded bg-amber-600/30 text-amber-200 text-[10px]">
                        Suspend
                      </button>
                    </>
                  )}
                  <button onClick={() => handleDelete(u)} className="p-1.5 rounded text-rose-300 hover:bg-rose-500/15" title="Delete user">
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selectedUser && (
        <div className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4" onClick={() => setSelectedUser(null)}>
          <div className="cosmic-card rounded-2xl p-6 max-w-lg w-full space-y-3 text-xs" onClick={(e) => e.stopPropagation()}>
            <div className="flex justify-between items-center">
              <h3 className="text-base font-semibold text-amber-300">{selectedUser.user.full_name} ({selectedUser.user.user_uid})</h3>
              <button onClick={() => setSelectedUser(null)} className="text-slate-400 hover:text-white">Close</button>
            </div>
            <p className="text-slate-300">
              Email: {selectedUser.user.email} · Status: {selectedUser.user.status} · Last Active:{' '}
              {selectedUser.user.last_active_at || 'N/A'}
            </p>
            <div className="grid grid-cols-3 gap-2">
              <div className="p-2.5 rounded-xl bg-white/[0.04]">Kundlis: <strong>{selectedUser.usage_summary.kundli_count}</strong></div>
              <div className="p-2.5 rounded-xl bg-white/[0.04]">AI Chats: <strong>{selectedUser.usage_summary.conversation_count}</strong></div>
              <div className="p-2.5 rounded-xl bg-white/[0.04]">Matchings: <strong>{selectedUser.usage_summary.matching_count}</strong></div>
            </div>
            <div className="max-h-48 overflow-y-auto space-y-1.5 pt-2">
              {selectedUser.recent_activity.map((log) => (
                <div key={log.id} className="p-2 rounded bg-white/[0.03] flex justify-between">
                  <span>{log.event_type}: {log.description}</span>
                  <span className="text-slate-400">{log.created_at.slice(0, 10)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

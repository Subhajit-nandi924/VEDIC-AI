import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, Trash2, Edit3, MessageSquare } from 'lucide-react';
import { apiFetch, downloadProtectedFile } from '../services/api';
import { useAuth } from '../context/AuthContext';
import LocationSearchInput from '../components/LocationSearchInput';

export default function ProfilePage() {
  const { setUser } = useAuth();
  const [profile, setProfile] = useState(null);
  const [kundlis, setKundlis] = useState([]);
  const [chats, setChats] = useState([]);
  const [form, setForm] = useState({ full_name: '', mobile_number: '', bio: '' });
  const [emailChange, setEmailChange] = useState({ new_email: '', current_password: '', token: '' });
  const [emailStep, setEmailStep] = useState(0);
  const [editingBirth, setEditingBirth] = useState(null);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  const loadAll = async () => {
    const [p, k, c] = await Promise.all([
      apiFetch('/api/profile'),
      apiFetch('/api/kundli/my'),
      apiFetch('/api/ai/conversations'),
    ]);
    setProfile(p);
    setKundlis(k.kundlis || []);
    setChats(c.conversations || []);
    setForm({
      full_name: p.user.full_name || '',
      mobile_number: p.user.mobile_number || '',
      bio: p.bio || '',
    });
  };

  useEffect(() => {
    loadAll().catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      const res = await apiFetch('/api/profile', { method: 'PATCH', body: form });
      setUser(res.user);
      setMsg('Profile updated successfully.');
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const handleRequestEmail = async (e) => {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      const res = await apiFetch('/api/profile/request-email-change', {
        method: 'POST',
        body: { new_email: emailChange.new_email, current_password: emailChange.current_password },
      });
      setEmailStep(1);
      if (res.dev_verification_token) {
        setEmailChange((p) => ({ ...p, token: res.dev_verification_token }));
      }
      setMsg(res.message);
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const handleConfirmEmail = async (e) => {
    e.preventDefault();
    setErr('');
    try {
      const res = await apiFetch('/api/profile/confirm-email-change', {
        method: 'POST',
        body: { token: emailChange.token },
      });
      setUser(res.user);
      setEmailStep(0);
      setMsg('Email verified and updated!');
      loadAll();
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const handleSaveBirth = async (e) => {
    e.preventDefault();
    if (!editingBirth) return;
    setErr('');
    setMsg('');
    try {
      await apiFetch(`/api/profile/birth-details/${editingBirth.id}`, {
        method: 'PUT',
        body: {
          label: editingBirth.label || 'My Birth Chart',
          full_name: editingBirth.full_name,
          date_of_birth: editingBirth.date_of_birth,
          time_of_birth: editingBirth.time_of_birth.slice(0, 5),
          birth_city: editingBirth.birth_city,
          birth_state: editingBirth.birth_state || '',
          birth_country: editingBirth.birth_country,
          latitude: Number(editingBirth.latitude),
          longitude: Number(editingBirth.longitude),
          timezone: editingBirth.timezone,
          ayanamsa: editingBirth.ayanamsa || 'LAHIRI',
          is_primary: true,
        },
      });
      setEditingBirth(null);
      setMsg('Birth details updated.');
      loadAll();
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const handleDeleteKundli = async (id) => {
    await apiFetch(`/api/kundli/${id}`, { method: 'DELETE' });
    loadAll();
  };

  const handleDeleteChat = async (id) => {
    await apiFetch(`/api/ai/conversations/${id}`, { method: 'DELETE' });
    loadAll();
  };

  if (!profile) return <div className="text-sm text-amber-300">Loading profile...</div>;

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">My Profile</h1>
        <p className="text-xs text-slate-400">
          Unique User ID: <span className="text-amber-300 font-mono">{profile.user.user_uid}</span> · Registered:{' '}
          {profile.user.registration_date} {profile.user.registration_time}
        </p>
      </div>

      <form onSubmit={handleSave} className="cosmic-card rounded-2xl p-6 space-y-4">
        <h3 className="text-sm font-semibold text-amber-300">Personal Details</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-slate-300 mb-1">Full Name</label>
            <input
              type="text"
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-300 mb-1">Mobile Number</label>
            <input
              type="tel"
              value={form.mobile_number}
              onChange={(e) => setForm({ ...form, mobile_number: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
            />
          </div>
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Bio / Astrological Interests</label>
          <textarea
            rows={2}
            value={form.bio}
            onChange={(e) => setForm({ ...form, bio: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <button type="submit" className="px-5 py-2.5 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
          Save Changes
        </button>
      </form>

      <div className="cosmic-card rounded-2xl p-6 space-y-4">
        <h3 className="text-sm font-semibold text-amber-300">Update Email (With Verification)</h3>
        <p className="text-xs text-slate-400">Current Email: {profile.user.email}</p>
        {emailStep === 0 ? (
          <form onSubmit={handleRequestEmail} className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <input
              type="email"
              required
              placeholder="New email"
              value={emailChange.new_email}
              onChange={(e) => setEmailChange({ ...emailChange, new_email: e.target.value })}
              className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
            />
            <input
              type="password"
              required
              placeholder="Current password"
              value={emailChange.current_password}
              onChange={(e) => setEmailChange({ ...emailChange, current_password: e.target.value })}
              className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
            />
            <button type="submit" className="px-4 py-2 rounded-xl bg-purple-600 text-white text-xs font-medium">
              Send Verification Token
            </button>
          </form>
        ) : (
          <form onSubmit={handleConfirmEmail} className="flex flex-wrap gap-3">
            <input
              type="text"
              required
              placeholder="Verification token"
              value={emailChange.token}
              onChange={(e) => setEmailChange({ ...emailChange, token: e.target.value })}
              className="flex-1 min-w-[220px] px-3 py-2 rounded-xl bg-cosmic-950 border border-amber-400/35 text-xs text-white"
            />
            <button type="submit" className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 text-xs font-semibold">
              Confirm Email Change
            </button>
          </form>
        )}
      </div>

      {/* Birth Details Management */}
      <div className="cosmic-card rounded-2xl p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-amber-300">Saved Birth Details</h3>
          <Link to="/dashboard/kundli" className="text-xs text-amber-200 hover:underline">
            + Add New Chart
          </Link>
        </div>
        {profile.birth_details?.length ? (
          <div className="space-y-2.5 text-xs">
            {profile.birth_details.map((bd) => (
              <div key={bd.id} className="p-3 rounded-xl bg-white/[0.03] border border-white/10 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <strong className="text-white">{bd.full_name}</strong> · {bd.date_of_birth} at {bd.time_of_birth} ·{' '}
                  <span className="text-slate-300">{bd.birth_city}, {bd.birth_country}</span>
                </div>
                <button
                  onClick={() => setEditingBirth({ ...bd })}
                  className="px-2.5 py-1 rounded-lg bg-white/5 hover:bg-white/10 text-amber-200 inline-flex items-center gap-1"
                >
                  <Edit3 className="w-3 h-3" /> Edit
                </button>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-400">No birth details saved yet.</p>
        )}

        {editingBirth && (
          <form onSubmit={handleSaveBirth} className="p-4 rounded-xl bg-cosmic-950/90 border border-amber-400/30 space-y-3 text-xs">
            <h4 className="font-semibold text-amber-200">Edit Birth Details</h4>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <input
                type="text"
                required
                value={editingBirth.full_name}
                onChange={(e) => setEditingBirth({ ...editingBirth, full_name: e.target.value })}
                className="px-3 py-2 rounded-lg bg-cosmic-900 border border-white/15 text-white"
              />
              <input
                type="date"
                required
                value={editingBirth.date_of_birth}
                onChange={(e) => setEditingBirth({ ...editingBirth, date_of_birth: e.target.value })}
                className="px-3 py-2 rounded-lg bg-cosmic-900 border border-white/15 text-white"
              />
              <input
                type="time"
                required
                value={editingBirth.time_of_birth.slice(0, 5)}
                onChange={(e) => setEditingBirth({ ...editingBirth, time_of_birth: e.target.value })}
                className="px-3 py-2 rounded-lg bg-cosmic-900 border border-white/15 text-white"
              />
            </div>
            <LocationSearchInput
              value={`${editingBirth.birth_city}, ${editingBirth.birth_country}`}
              onSelect={(loc) =>
                setEditingBirth({
                  ...editingBirth,
                  birth_city: loc.city,
                  birth_state: loc.state,
                  birth_country: loc.country,
                  latitude: loc.latitude,
                  longitude: loc.longitude,
                  timezone: loc.timezone,
                })
              }
            />
            <div className="flex gap-2">
              <button type="submit" className="px-4 py-1.5 rounded-lg bg-amber-400 text-cosmic-950 font-semibold">
                Save Birth Details
              </button>
              <button type="button" onClick={() => setEditingBirth(null)} className="px-3 py-1.5 rounded-lg bg-white/5 text-slate-300">
                Cancel
              </button>
            </div>
          </form>
        )}
      </div>

      {/* Manage Saved Kundlis & Chat History */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-amber-300">Saved Kundlis ({kundlis.length})</h3>
            <Link to="/dashboard/kundli" className="text-xs text-slate-400 hover:text-white">Open Kundli</Link>
          </div>
          {kundlis.length === 0 ? (
            <p className="text-xs text-slate-400">No saved Kundlis yet.</p>
          ) : (
            <div className="space-y-2 text-xs">
              {kundlis.map((k) => (
                <div key={k.id} className="p-2.5 rounded-xl bg-white/[0.03] flex items-center justify-between gap-2">
                  <div className="min-w-0">
                    <p className="text-white font-medium truncate">{k.title}</p>
                    <p className="text-[11px] text-slate-400">{k.ascendant_sign} · {k.moon_sign}</p>
                  </div>
                  <div className="flex items-center gap-1.5 shrink-0">
                    <button
                      onClick={() => downloadProtectedFile(`/api/kundli/${k.id}/pdf`, `${k.title.replace(/\s+/g, '_')}.pdf`)}
                      className="p-1.5 rounded bg-white/5 text-amber-200 hover:bg-white/10"
                      title="Download PDF"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleDeleteKundli(k.id)}
                      className="p-1.5 rounded text-rose-300 hover:bg-rose-500/15"
                      title="Delete Kundli"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-amber-300">Chat History ({chats.length})</h3>
            <Link to="/dashboard/history" className="text-xs text-slate-400 hover:text-white">Full History</Link>
          </div>
          {chats.length === 0 ? (
            <p className="text-xs text-slate-400">No chat conversations yet.</p>
          ) : (
            <div className="space-y-2 text-xs">
              {chats.slice(0, 5).map((c) => (
                <div key={c.id} className="p-2.5 rounded-xl bg-white/[0.03] flex items-center justify-between gap-2">
                  <Link to={`/dashboard/ai-astrologer?conv=${c.id}`} className="min-w-0 flex items-center gap-2 text-white hover:text-amber-200">
                    <MessageSquare className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                    <span className="truncate">{c.title}</span>
                  </Link>
                  <button
                    onClick={() => handleDeleteChat(c.id)}
                    className="p-1.5 rounded text-rose-300 hover:bg-rose-500/15 shrink-0"
                    title="Delete chat"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {msg && <p className="text-xs text-emerald-300">{msg}</p>}
      {err && <p className="text-xs text-rose-400">{err}</p>}
    </div>
  );
}

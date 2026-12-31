import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiFetch, clearStoredTokens } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

export default function SettingsPage() {
  const { user, setUser } = useAuth();
  const { theme, setTheme } = useTheme();
  const navigate = useNavigate();

  const [prefs, setPrefs] = useState({
    preferred_language: user?.profile?.preferred_language || 'auto',
    theme: user?.profile?.theme || theme,
    voice_enabled: user?.profile?.voice_enabled ?? true,
  });
  const [pwForm, setPwForm] = useState({ current_password: '', new_password: '', confirm_password: '' });
  const [delPw, setDelPw] = useState('');
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  const savePrefs = async (e) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      const res = await apiFetch('/api/profile', { method: 'PATCH', body: prefs });
      setTheme(prefs.theme);
      setUser(res.user);
      setMsg('Preferences saved.');
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      const res = await apiFetch('/api/profile/change-password', { method: 'POST', body: pwForm });
      setPwForm({ current_password: '', new_password: '', confirm_password: '' });
      setMsg(res.message);
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const handleDeleteAccount = async () => {
    if (!window.confirm('Permanently delete your VEDIC AI account and all saved Kundlis & chat history?')) return;
    setErr('');
    try {
      await apiFetch('/api/profile', {
        method: 'DELETE',
        body: { password: delPw, confirmation: 'DELETE' },
      });
      clearStoredTokens();
      setUser(null);
      navigate('/');
    } catch (e2) {
      setErr(e2.message);
    }
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Settings</h1>
        <p className="text-xs text-slate-400">Customize AI language preference, cosmic theme, password, and account controls.</p>
      </div>

      <form onSubmit={savePrefs} className="cosmic-card rounded-2xl p-6 space-y-4">
        <h3 className="text-sm font-semibold text-amber-300">Language & Theme Preferences</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-slate-300 mb-1">Preferred AI Language</label>
            <select
              value={prefs.preferred_language}
              onChange={(e) => setPrefs({ ...prefs, preferred_language: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
            >
              <option value="auto">Automatic (Matches Your Message – Recommended)</option>
              <option value="banglish">Banglish</option>
              <option value="bengali">Bengali (বাংলা)</option>
              <option value="english">English</option>
              <option value="hindi">Hindi (हिंदी)</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-300 mb-1">Cosmic Theme</label>
            <select
              value={prefs.theme}
              onChange={(e) => setPrefs({ ...prefs, theme: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950 border border-amber-400/25 text-sm text-white"
            >
              <option value="cosmic-dark">Cosmic Navy & Gold</option>
              <option value="royal-purple">Royal Purple & Nebula</option>
              <option value="midnight-gold">Midnight Obsidian & Gold</option>
            </select>
          </div>
        </div>
        <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
          <input
            type="checkbox"
            checked={prefs.voice_enabled}
            onChange={(e) => setPrefs({ ...prefs, voice_enabled: e.target.checked })}
          />
          Enable voice interaction controls in AI Astrologer
        </label>
        <button type="submit" className="px-5 py-2.5 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
          Save Preferences
        </button>
      </form>

      <form onSubmit={handlePasswordChange} className="cosmic-card rounded-2xl p-6 space-y-4">
        <h3 className="text-sm font-semibold text-amber-300">Change Password</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <input
            type="password"
            required
            placeholder="Current Password"
            value={pwForm.current_password}
            onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="New Password"
            value={pwForm.new_password}
            onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="Confirm Password"
            value={pwForm.confirm_password}
            onChange={(e) => setPwForm({ ...pwForm, confirm_password: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
        </div>
        <button type="submit" className="px-5 py-2 rounded-xl bg-purple-600 text-white text-xs font-medium">
          Update Password
        </button>
      </form>

      {user?.role !== 'SUPER_ADMIN' && (
        <div className="cosmic-card rounded-2xl p-6 border border-rose-500/30 space-y-3">
          <h3 className="text-sm font-semibold text-rose-300">Danger Zone: Delete Account</h3>
          <p className="text-xs text-slate-400">Deletes your account, saved Kundli charts, and private AI chat history permanently.</p>
          <div className="flex flex-wrap gap-3">
            <input
              type="password"
              placeholder="Confirm current password"
              value={delPw}
              onChange={(e) => setDelPw(e.target.value)}
              className="px-3 py-2 rounded-xl bg-cosmic-950 border border-rose-500/30 text-xs text-white"
            />
            <button
              type="button"
              onClick={handleDeleteAccount}
              className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold"
            >
              Delete My Account
            </button>
          </div>
        </div>
      )}

      {msg && <p className="text-xs text-emerald-300">{msg}</p>}
      {err && <p className="text-xs text-rose-400">{err}</p>}
    </div>
  );
}

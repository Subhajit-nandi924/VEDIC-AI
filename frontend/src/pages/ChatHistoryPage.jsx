import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MessageSquare, Trash2, Edit3 } from 'lucide-react';
import { apiFetch } from '../services/api';

export default function ChatHistoryPage() {
  const [conversations, setConversations] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [draft, setDraft] = useState('');

  const load = async () => {
    const data = await apiFetch('/api/ai/conversations');
    setConversations(data.conversations || []);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const handleRename = async (id) => {
    if (draft.trim()) {
      await apiFetch(`/api/ai/conversations/${id}`, { method: 'PATCH', body: { title: draft.trim() } });
    }
    setEditingId(null);
    load();
  };

  const handleDelete = async (id) => {
    await apiFetch(`/api/ai/conversations/${id}`, { method: 'DELETE' });
    load();
  };

  const handleClearAll = async () => {
    if (!window.confirm('Delete ALL your AI consultation history? This cannot be undone.')) return;
    await apiFetch('/api/ai/conversations', { method: 'DELETE' });
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Chat History</h1>
          <p className="text-xs text-slate-400">Your private AI Astrologer sessions. Strictly isolated to your account.</p>
        </div>
        {conversations.length > 0 && (
          <button
            onClick={handleClearAll}
            className="px-3.5 py-2 rounded-xl border border-rose-500/35 text-rose-300 hover:bg-rose-500/10 text-xs font-medium"
          >
            Clear All History
          </button>
        )}
      </div>

      {conversations.length === 0 ? (
        <div className="cosmic-card rounded-2xl p-8 text-center space-y-3">
          <p className="text-sm text-slate-300">No chat sessions yet.</p>
          <Link to="/dashboard/ai-astrologer" className="inline-block px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
            Start New Consultation
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {conversations.map((c) => (
            <div key={c.id} className="cosmic-card rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="min-w-0 flex-1 space-y-1">
                {editingId === c.id ? (
                  <input
                    autoFocus
                    value={draft}
                    onChange={(e) => setDraft(e.target.value)}
                    onBlur={() => handleRename(c.id)}
                    onKeyDown={(e) => e.key === 'Enter' && handleRename(c.id)}
                    className="w-full max-w-md px-2.5 py-1 rounded-lg bg-cosmic-950 border border-amber-400/40 text-sm text-white"
                  />
                ) : (
                  <Link to={`/dashboard/ai-astrologer?conv=${c.id}`} className="text-sm font-semibold text-amber-200 hover:underline flex items-center gap-2">
                    <MessageSquare className="w-4 h-4 shrink-0" />
                    <span className="truncate">{c.title}</span>
                  </Link>
                )}
                <p className="text-xs text-slate-400 truncate">{c.last_message_preview}</p>
                <p className="text-[11px] text-slate-500 capitalize">
                  Language: {c.detected_language} · Topic: {c.topic_context || 'general'} · {c.message_count} messages
                </p>
              </div>
              <div className="flex items-center gap-2">
                <Link
                  to={`/dashboard/ai-astrologer?conv=${c.id}`}
                  className="px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-xs text-white"
                >
                  Continue
                </Link>
                <button
                  onClick={() => {
                    setEditingId(c.id);
                    setDraft(c.title);
                  }}
                  className="p-2 rounded-lg text-slate-400 hover:text-amber-300"
                  title="Rename"
                >
                  <Edit3 className="w-4 h-4" />
                </button>
                <button
                  onClick={() => handleDelete(c.id)}
                  className="p-2 rounded-lg text-slate-400 hover:text-rose-400"
                  title="Delete"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

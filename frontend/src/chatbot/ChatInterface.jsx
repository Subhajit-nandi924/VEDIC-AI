import React, { useEffect, useRef, useState } from 'react';
import {
  Send,
  Plus,
  Copy,
  Check,
  RotateCcw,
  Square,
  Trash2,
  Edit3,
  Mic,
  MicOff,
  Volume2,
  Sparkles,
  MessageSquare,
  Eraser,
} from 'lucide-react';
import { apiFetch } from '../services/api';
import { useVoiceInput } from '../hooks/useVoiceInput';
import DisclaimerBanner from '../components/DisclaimerBanner';

const SUGGESTED_PROMPTS = [
  'Amar biye kobe hobe?',
  'Amar career kemon hobe?',
  'Amar future kemon?',
  'Amar rashi ki?',
  'Amar kundli analysis koro.',
  'Amar current dasha bolo.',
];

export default function ChatInterface({ initialConversationId = null, initialPrompt = '' }) {
  const [conversations, setConversations] = useState([]);
  const [activeConvId, setActiveConvId] = useState(initialConversationId);
  const [messages, setMessages] = useState([]);
  const [kundlis, setKundlis] = useState([]);
  const [selectedKundliId, setSelectedKundliId] = useState('');
  const [input, setInput] = useState(initialPrompt || '');
  const [sending, setSending] = useState(false);
  const [copiedId, setCopiedId] = useState(null);
  const [editingTitleId, setEditingTitleId] = useState(null);
  const [titleDraft, setTitleDraft] = useState('');
  const [error, setError] = useState('');

  const abortRef = useRef(null);
  const bottomRef = useRef(null);
  const { isSupported, listening, voiceError, speechLang, setSpeechLang, startListening, stopListening, speakText } =
    useVoiceInput();

  const loadConversations = async () => {
    try {
      const data = await apiFetch('/api/ai/conversations');
      setConversations(data.conversations || []);
    } catch {
      // ignore
    }
  };

  const loadKundlis = async () => {
    try {
      const data = await apiFetch('/api/kundli/my');
      setKundlis(data.kundlis || []);
      if (data.kundlis?.length && !selectedKundliId) {
        setSelectedKundliId(data.kundlis[0].id);
      }
    } catch {
      // ignore
    }
  };

  const openConversation = async (convId) => {
    if (!convId) {
      setActiveConvId(null);
      setMessages([]);
      return;
    }
    try {
      const data = await apiFetch(`/api/ai/conversations/${convId}`);
      setActiveConvId(convId);
      setMessages(data.messages || []);
      if (data.conversation?.kundli_report_id) {
        setSelectedKundliId(data.conversation.kundli_report_id);
      }
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadConversations();
    loadKundlis();
  }, []);

  useEffect(() => {
    if (initialConversationId) {
      openConversation(initialConversationId);
    }
  }, [initialConversationId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const sendMessage = async (textOverride = null, regenerate = false) => {
    const content = (textOverride !== null ? textOverride : input).trim();
    if (!content || sending) return;

    setError('');
    if (!regenerate) {
      setInput('');
      setMessages((prev) => [
        ...prev,
        {
          id: `temp-${Date.now()}`,
          role: 'user',
          content,
          created_at: new Date().toISOString(),
        },
      ]);
    }

    setSending(true);
    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const res = await apiFetch('/api/ai/chat', {
        method: 'POST',
        signal: controller.signal,
        body: {
          message: content,
          conversation_id: activeConvId,
          kundli_id: selectedKundliId || null,
          regenerate_last: regenerate,
        },
      });
      setActiveConvId(res.conversation.id);
      setMessages((prev) => {
        const cleaned = regenerate ? prev.slice(0, -1) : prev.filter((m) => !String(m.id).startsWith('temp-'));
        return regenerate
          ? [...cleaned, res.assistant_message]
          : [...cleaned, res.user_message, res.assistant_message];
      });
      await loadConversations();
    } catch (err) {
      if (!regenerate) {
        setMessages((prev) => prev.filter((m) => !String(m.id).startsWith('temp-')));
        setInput(content);
      }
      if (err.name === 'AbortError') {
        setError('Generation stopped.');
      } else {
        setError(err.message || 'Failed to get AI response.');
      }
    } finally {
      setSending(false);
      abortRef.current = null;
    }
  };

  const handleStop = () => {
    abortRef.current?.abort();
    setSending(false);
  };

  const handleCopy = (id, text) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 1500);
  };

  const handleRegenerate = () => {
    const lastUser = [...messages].reverse().find((m) => m.role === 'user');
    if (lastUser) {
      sendMessage(lastUser.content, true);
    }
  };

  const handleClearCurrent = async () => {
    if (!activeConvId) {
      setMessages([]);
      return;
    }
    await apiFetch(`/api/ai/conversations/${activeConvId}/clear`, { method: 'POST' });
    setMessages([]);
    loadConversations();
  };

  const handleDeleteConv = async (id) => {
    await apiFetch(`/api/ai/conversations/${id}`, { method: 'DELETE' });
    if (activeConvId === id) {
      setActiveConvId(null);
      setMessages([]);
    }
    loadConversations();
  };

  const handleRenameSubmit = async (id) => {
    if (!titleDraft.trim()) {
      setEditingTitleId(null);
      return;
    }
    await apiFetch(`/api/ai/conversations/${id}`, {
      method: 'PATCH',
      body: { title: titleDraft.trim() },
    });
    setEditingTitleId(null);
    loadConversations();
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 h-[calc(100vh-8rem)] min-h-[560px]">
      {/* Chat History Sidebar */}
      <div className="lg:col-span-4 xl:col-span-3 cosmic-card rounded-2xl p-3 flex flex-col max-h-64 lg:max-h-full">
        <div className="flex items-center gap-2 mb-3">
          <button
            onClick={() => openConversation(null)}
            className="flex-1 py-2 px-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-xs flex items-center justify-center gap-1.5"
          >
            <Plus className="w-4 h-4" /> New Chat
          </button>
        </div>

        {kundlis.length > 0 && (
          <div className="mb-3">
            <label className="block text-[10px] uppercase tracking-wider text-slate-400 mb-1">Active Birth Chart</label>
            <select
              value={selectedKundliId}
              onChange={(e) => setSelectedKundliId(e.target.value)}
              className="w-full px-2.5 py-1.5 rounded-lg bg-cosmic-950 border border-amber-400/25 text-xs text-slate-200"
            >
              {kundlis.map((k) => (
                <option key={k.id} value={k.id}>
                  {k.title} ({k.moon_sign})
                </option>
              ))}
            </select>
          </div>
        )}

        <div className="flex-1 overflow-y-auto space-y-1.5 pr-1">
          {conversations.length === 0 ? (
            <p className="text-xs text-slate-400 text-center py-6">No previous chats yet.</p>
          ) : (
            conversations.map((c) => (
              <div
                key={c.id}
                className={`group rounded-xl p-2.5 text-xs cursor-pointer transition border ${
                  activeConvId === c.id
                    ? 'bg-purple-900/45 border-amber-400/40 text-white'
                    : 'bg-white/[0.02] border-transparent hover:bg-white/[0.05] text-slate-300'
                }`}
                onClick={() => openConversation(c.id)}
              >
                {editingTitleId === c.id ? (
                  <input
                    autoFocus
                    value={titleDraft}
                    onClick={(e) => e.stopPropagation()}
                    onChange={(e) => setTitleDraft(e.target.value)}
                    onBlur={() => handleRenameSubmit(c.id)}
                    onKeyDown={(e) => e.key === 'Enter' && handleRenameSubmit(c.id)}
                    className="w-full bg-cosmic-950 border border-amber-400/40 rounded px-2 py-1 text-xs text-white"
                  />
                ) : (
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0 flex-1">
                      <p className="font-medium truncate flex items-center gap-1.5">
                        <MessageSquare className="w-3 h-3 text-amber-400 shrink-0" />
                        <span className="truncate">{c.title}</span>
                      </p>
                      <p className="text-[10px] text-slate-400 mt-0.5 capitalize">{c.detected_language} · {c.topic_context || 'general'}</p>
                    </div>
                    <div className="flex items-center gap-1 opacity-80 lg:opacity-0 group-hover:opacity-100">
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          setEditingTitleId(c.id);
                          setTitleDraft(c.title);
                        }}
                        className="p-1 hover:text-amber-300"
                        title="Rename"
                      >
                        <Edit3 className="w-3 h-3" />
                      </button>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteConv(c.id);
                        }}
                        className="p-1 hover:text-rose-400"
                        title="Delete"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>

      {/* Main WhatsApp-Style Chat Area */}
      <div className="lg:col-span-8 xl:col-span-9 cosmic-card rounded-2xl flex flex-col overflow-hidden">
        {/* Header */}
        <div className="px-4 py-3 border-b border-amber-400/15 flex flex-wrap items-center justify-between gap-2 bg-[#070B1E]/70">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-full bg-amber-400/20 border border-amber-400/40 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-amber-300" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">VEDIC AI Astrologer</h2>
              <p className="text-[11px] text-emerald-300">Auto-detects Banglish · বাংলা · हिंदी · Hinglish · English</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {isSupported && (
              <select
                value={speechLang}
                onChange={(e) => setSpeechLang(e.target.value)}
                className="px-2 py-1 rounded-lg bg-cosmic-950 border border-white/15 text-[11px] text-slate-300"
                title="Voice recognition language"
              >
                <option value="bn-BD">Voice: Bengali (BD)</option>
                <option value="bn-IN">Voice: Bengali (IN)</option>
                <option value="hi-IN">Voice: Hindi (IN)</option>
                <option value="en-US">Voice: English</option>
              </select>
            )}
            <button
              onClick={handleClearCurrent}
              className="px-2.5 py-1.5 rounded-lg border border-white/10 text-xs text-slate-300 hover:bg-white/5 flex items-center gap-1"
              title="Clear conversation"
            >
              <Eraser className="w-3.5 h-3.5" /> Clear
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center max-w-xl mx-auto space-y-5 py-6">
              <Sparkles className="w-10 h-10 text-amber-400" />
              <div>
                <h3 className="text-lg font-semibold text-white">Ask Anything About Your Birth Chart</h3>
                <p className="text-xs text-slate-400 mt-1">
                  Write naturally in Banglish, Bengali, Hindi, Hinglish, or English. Follow-up questions remember your context!
                </p>
              </div>
              <div className="flex flex-wrap justify-center gap-2">
                {SUGGESTED_PROMPTS.map((p) => (
                  <button
                    key={p}
                    onClick={() => sendMessage(p)}
                    className="px-3.5 py-2 rounded-xl bg-white/[0.04] hover:bg-amber-400/15 border border-amber-400/20 text-xs text-amber-200 transition"
                  >
                    {p}
                  </button>
                ))}
              </div>
              <DisclaimerBanner />
            </div>
          ) : (
            messages.map((m, idx) => {
              const isUser = m.role === 'user';
              const isLastAssistant = !isUser && idx === messages.length - 1;
              return (
                <div key={m.id || idx} className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[88%] sm:max-w-[78%] rounded-2xl px-4 py-3 text-sm leading-relaxed space-y-2 ${
                      isUser
                        ? 'rounded-br-sm bg-gradient-to-br from-amber-500/30 to-purple-600/35 border border-amber-400/35 text-white'
                        : 'rounded-bl-sm bg-[#0D1333]/95 border border-white/10 text-slate-100'
                    }`}
                  >
                    <div className="whitespace-pre-wrap">{m.content}</div>
                    <div className="flex flex-wrap items-center justify-between gap-3 pt-1 text-[10px] text-slate-400">
                      <span>
                        {m.created_at ? new Date(m.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
                        {m.detected_language ? ` · ${m.detected_language}` : ''}
                      </span>
                      {!isUser && (
                        <div className="flex items-center gap-2">
                          <button
                            type="button"
                            onClick={() => handleCopy(m.id, m.content)}
                            className="hover:text-amber-300 inline-flex items-center gap-1"
                          >
                            {copiedId === m.id ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                            Copy
                          </button>
                          <button
                            type="button"
                            onClick={() => speakText(m.content, speechLang)}
                            className="hover:text-amber-300 inline-flex items-center gap-1"
                            title="Listen"
                          >
                            <Volume2 className="w-3 h-3" />
                          </button>
                          {isLastAssistant && !sending && (
                            <button
                              type="button"
                              onClick={handleRegenerate}
                              className="hover:text-amber-300 inline-flex items-center gap-1"
                            >
                              <RotateCcw className="w-3 h-3" /> Regenerate
                            </button>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              );
            })
          )}

          {sending && (
            <div className="flex justify-start">
              <div className="rounded-2xl rounded-bl-sm bg-[#0D1333]/95 border border-amber-400/25 px-4 py-3 text-xs text-amber-200 flex items-center gap-2">
                <span className="flex gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-bounce" />
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-bounce [animation-delay:0.15s]" />
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-bounce [animation-delay:0.3s]" />
                </span>
                Analyzing planetary houses, Nakshatras & Vimshottari Dasha...
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input Composer */}
        <div className="p-3 border-t border-amber-400/15 bg-[#070B1E]/80 space-y-2">
          {(error || voiceError) && (
            <p className="text-xs text-rose-400 px-1">{error || voiceError}</p>
          )}
          <div className="flex items-end gap-2">
            {isSupported && (
              <button
                type="button"
                onClick={() => (listening ? stopListening() : startListening((txt) => setInput((prev) => `${prev ? prev + ' ' : ''}${txt}`)))}
                className={`p-2.5 rounded-xl border transition shrink-0 ${
                  listening
                    ? 'bg-rose-500/25 border-rose-400 text-rose-200 animate-pulse'
                    : 'bg-cosmic-950 border-white/15 text-slate-300 hover:text-amber-300'
                }`}
                title="Voice input (Bengali, Hindi, English)"
              >
                {listening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
              </button>
            )}

            <textarea
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask in Banglish, বাংলা, हिंदी, Hinglish or English... (Enter to send, Shift+Enter for new line)"
              className="flex-1 resize-none px-3.5 py-2.5 rounded-xl bg-cosmic-950/90 border border-amber-400/25 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-amber-400 max-h-32"
            />

            {sending ? (
              <button
                type="button"
                onClick={handleStop}
                className="p-2.5 px-4 rounded-xl bg-rose-500/80 text-white text-xs font-semibold flex items-center gap-1.5 shrink-0"
              >
                <Square className="w-3.5 h-3.5" /> Stop
              </button>
            ) : (
              <button
                type="button"
                onClick={() => sendMessage()}
                disabled={!input.trim()}
                className="p-2.5 px-4 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-xs flex items-center gap-1.5 shrink-0 disabled:opacity-50"
              >
                <Send className="w-4 h-4" /> Send
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

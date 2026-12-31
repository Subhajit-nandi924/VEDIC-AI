import React, { useState } from 'react';
import { Mic, MicOff, Volume2, VolumeX, Sparkles } from 'lucide-react';
import { apiFetch } from '../services/api';
import { useVoiceInput } from '../hooks/useVoiceInput';
import DisclaimerBanner from '../components/DisclaimerBanner';

export default function VoiceConsultationPage() {
  const { isSupported, listening, voiceError, speechLang, setSpeechLang, startListening, stopListening, speakText } =
    useVoiceInput();
  const [convId, setConvId] = useState(null);
  const [turns, setTurns] = useState([]);
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [loading, setLoading] = useState(false);
  const [manualText, setManualText] = useState('');

  const submitQuery = async (spokenText) => {
    const clean = spokenText.trim();
    if (!clean || loading) return;
    setLoading(true);
    try {
      const res = await apiFetch('/api/ai/chat', {
        method: 'POST',
        body: { message: clean, conversation_id: convId },
      });
      setConvId(res.conversation.id);
      setTurns((prev) => [...prev, res.user_message, res.assistant_message]);
      if (autoSpeak) {
        speakText(res.assistant_message.content, speechLang);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">AI Voice Consultation</h1>
        <p className="text-xs text-slate-400">
          Speak naturally in Bengali, Banglish, Hindi, or English—our multilingual engine interprets your real chart and reads back insights.
        </p>
      </div>

      <div className="cosmic-card rounded-3xl p-6 sm:p-8 flex flex-col items-center text-center space-y-5">
        <div className="flex flex-wrap items-center justify-center gap-3 text-xs">
          <select
            value={speechLang}
            onChange={(e) => setSpeechLang(e.target.value)}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-amber-400/25 text-white"
          >
            <option value="bn-BD">Bengali / Banglish (bn-BD)</option>
            <option value="bn-IN">Bengali (bn-IN)</option>
            <option value="hi-IN">Hindi / Hinglish (hi-IN)</option>
            <option value="en-US">English (en-US)</option>
          </select>
          <button
            type="button"
            onClick={() => {
              if (autoSpeak && window.speechSynthesis) window.speechSynthesis.cancel();
              setAutoSpeak(!autoSpeak);
            }}
            className="px-3 py-2 rounded-xl bg-white/5 border border-white/10 text-slate-200 inline-flex items-center gap-1.5"
          >
            {autoSpeak ? <Volume2 className="w-4 h-4 text-emerald-300" /> : <VolumeX className="w-4 h-4 text-slate-400" />}
            {autoSpeak ? 'Auto Voice Reply: ON' : 'Auto Voice Reply: OFF'}
          </button>
        </div>

        <button
          type="button"
          disabled={!isSupported || loading}
          onClick={() => (listening ? stopListening() : startListening(submitQuery))}
          className={`w-28 h-28 rounded-full flex flex-col items-center justify-center gap-1 font-semibold text-xs shadow-cosmic transition ${
            listening
              ? 'bg-rose-500 text-white animate-pulse'
              : 'bg-gradient-to-br from-amber-400 to-purple-600 text-white hover:scale-105'
          } disabled:opacity-50`}
        >
          {listening ? <MicOff className="w-8 h-8" /> : <Mic className="w-8 h-8" />}
          <span>{listening ? 'Stop' : loading ? 'Thinking...' : 'Tap to Speak'}</span>
        </button>

        {!isSupported && (
          <p className="text-xs text-amber-300">
            Browser SpeechRecognition is unavailable here. Use the quick text input below or open in Chrome/Edge.
          </p>
        )}
        {voiceError && <p className="text-xs text-rose-400">{voiceError}</p>}

        <form
          onSubmit={(e) => {
            e.preventDefault();
            submitQuery(manualText);
            setManualText('');
          }}
          className="w-full max-w-lg flex gap-2"
        >
          <input
            type="text"
            value={manualText}
            onChange={(e) => setManualText(e.target.value)}
            placeholder="Or type your query (e.g., Amar biye kobe hobe?)..."
            className="flex-1 px-3.5 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-xs text-white"
          />
          <button type="submit" className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-xs">
            Ask
          </button>
        </form>
      </div>

      {turns.length > 0 && (
        <div className="cosmic-card rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-semibold text-amber-300 flex items-center gap-2">
            <Sparkles className="w-4 h-4" /> Voice Consultation Transcript
          </h3>
          {turns.map((t, i) => (
            <div key={t.id || i} className={`p-3 rounded-xl text-xs whitespace-pre-wrap ${t.role === 'user' ? 'bg-amber-400/15 text-white' : 'bg-white/[0.03] text-slate-200'}`}>
              <strong className="block mb-1 text-amber-300">{t.role === 'user' ? 'You' : 'VEDIC AI'}</strong>
              {t.content}
            </div>
          ))}
        </div>
      )}

      <DisclaimerBanner />
    </div>
  );
}

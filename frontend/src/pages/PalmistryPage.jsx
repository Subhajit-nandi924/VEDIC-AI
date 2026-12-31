import React, { useEffect, useState } from 'react';
import { Hand, Upload } from 'lucide-react';
import { apiFetch } from '../services/api';
import DisclaimerBanner from '../components/DisclaimerBanner';

export default function PalmistryPage() {
  const [form, setForm] = useState({
    hand_side: 'right',
    hand_shape: 'Earth',
    heart_line: 'deep_curved',
    head_line: 'long_clear',
    life_line: 'wide_sweeping',
    fate_line: 'strong_vertical',
    dominant_mount: 'Jupiter',
  });
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadHistory = () => {
    apiFetch('/api/palmistry/my').then((d) => setHistory(d.readings || [])).catch(() => {});
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const fd = new FormData();
      Object.entries(form).forEach(([k, v]) => fd.append(k, v));
      if (file) fd.append('palm_image', file);
      const data = await apiFetch('/api/palmistry/analyze', { method: 'POST', body: fd });
      setResult(data);
      loadHistory();
    } catch (err) {
      setError(err.message || 'Palmistry analysis failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">AI Palmistry (Hastarekha Shastra)</h1>
        <p className="text-xs text-slate-400">
          Upload an optional palm photo for image edge-density & shape analysis paired with Heart, Head, Life, Fate lines and Mounts.
        </p>
      </div>

      <form onSubmit={handleAnalyze} className="cosmic-card rounded-2xl p-5 sm:p-6 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
          <div>
            <label className="block text-slate-300 mb-1">Hand Side</label>
            <select value={form.hand_side} onChange={(e) => setForm({ ...form, hand_side: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="right">Right Hand</option>
              <option value="left">Left Hand</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Hand Shape Element</label>
            <select value={form.hand_shape} onChange={(e) => setForm({ ...form, hand_shape: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="Earth">Earth (Square palm, firm lines)</option>
              <option value="Fire">Fire (Broad palm, shorter fingers)</option>
              <option value="Air">Air (Square palm, long fingers)</option>
              <option value="Water">Water (Long palm, slender fingers)</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Heart Line</label>
            <select value={form.heart_line} onChange={(e) => setForm({ ...form, heart_line: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="deep_curved">Deep & Curved Upward</option>
              <option value="straight_balanced">Straight & Balanced</option>
              <option value="chained_soft">Soft / Chained</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Head Line</label>
            <select value={form.head_line} onChange={(e) => setForm({ ...form, head_line: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="long_clear">Long & Clear</option>
              <option value="sloping_creative">Sloping Toward Moon Mount</option>
              <option value="short_practical">Short & Practical</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Life Line</label>
            <select value={form.life_line} onChange={(e) => setForm({ ...form, life_line: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="wide_sweeping">Wide Sweeping Arc</option>
              <option value="deep_steady">Deep & Steady</option>
              <option value="faint_delicate">Fine / Delicate</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Fate Line</label>
            <select value={form.fate_line} onChange={(e) => setForm({ ...form, fate_line: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="strong_vertical">Strong Vertical</option>
              <option value="shifting_branched">Branched / Shifting</option>
              <option value="subtle_absent">Subtle or Faint</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Prominent Mount</label>
            <select value={form.dominant_mount} onChange={(e) => setForm({ ...form, dominant_mount: e.target.value })} className="w-full px-3 py-2.5 rounded-xl bg-cosmic-950 border border-white/15 text-white">
              <option value="Jupiter">Jupiter (Index Base)</option>
              <option value="Saturn">Saturn (Middle Finger Base)</option>
              <option value="Sun">Sun / Apollo (Ring Finger Base)</option>
              <option value="Mercury">Mercury (Little Finger Base)</option>
              <option value="Venus">Venus (Thumb Base)</option>
              <option value="Moon">Moon (Outer Lower Palm)</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Palm Photo (Optional PNG/JPG)</label>
            <label className="flex items-center gap-2 px-3 py-2 rounded-xl bg-cosmic-950 border border-dashed border-amber-400/35 text-amber-200 cursor-pointer truncate">
              <Upload className="w-4 h-4 shrink-0" />
              <span className="truncate">{file ? file.name : 'Choose Palm Image'}</span>
              <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files?.[0] || null)} className="hidden" />
            </label>
          </div>
        </div>

        {error && <p className="text-xs text-rose-400">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm inline-flex items-center gap-2"
        >
          <Hand className="w-4 h-4" /> {loading ? 'Analyzing Palm...' : 'Generate Palmistry Reading'}
        </button>
      </form>

      {result && (
        <div className="cosmic-card rounded-2xl p-6 space-y-3">
          <h3 className="text-base font-semibold text-amber-300">Hastarekha Shastra Interpretation</h3>
          {result.image_metrics && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
              <div className="p-2.5 rounded-xl bg-white/[0.03]">Resolution: <strong>{result.image_metrics.width}×{result.image_metrics.height}</strong></div>
              <div className="p-2.5 rounded-xl bg-white/[0.03]">Contrast: <strong>{result.image_metrics.contrast}</strong></div>
              <div className="p-2.5 rounded-xl bg-white/[0.03]">Ridge Density: <strong>{result.image_metrics.line_edge_density}</strong></div>
              <div className="p-2.5 rounded-xl bg-white/[0.03]">Visual Shape Cue: <strong>{result.image_metrics.suggested_hand_shape}</strong></div>
            </div>
          )}
          <div className="text-xs sm:text-sm text-slate-200 whitespace-pre-wrap leading-relaxed">{result.interpretation}</div>
        </div>
      )}

      {history.length > 0 && (
        <div className="cosmic-card rounded-2xl p-5 space-y-2">
          <h3 className="text-sm font-semibold text-amber-300">Past Palmistry Readings</h3>
          {history.slice(0, 4).map((r) => (
            <div key={r.id} className="p-3 rounded-xl bg-white/[0.03] text-xs text-slate-300">
              <strong className="text-white">{r.hand_side.toUpperCase()} Hand ({r.hand_shape})</strong> — {r.created_at.slice(0, 10)}
            </div>
          ))}
        </div>
      )}

      <DisclaimerBanner text="Palmistry (Hastarekha Shastra) is a traditional reflective practice, never a medical evaluation or deterministic guarantee." />
    </div>
  );
}

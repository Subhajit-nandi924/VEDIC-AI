import React, { useEffect, useState } from 'react';
import { Calendar as CalIcon, Download, Plus, Trash2 } from 'lucide-react';
import { apiFetch, downloadProtectedFile } from '../services/api';

export default function PersonalCalendarPage() {
  const now = new Date();
  const [year, setYear] = useState(now.getFullYear());
  const [month, setMonth] = useState(now.getMonth() + 1);
  const [cal, setCal] = useState(null);
  const [noteForm, setNoteForm] = useState({ event_date: now.toISOString().slice(0, 10), title: '', category: 'muhurat', notes: '' });

  const load = () => {
    apiFetch(`/api/calendar?year=${year}&month=${month}`).then(setCal).catch(() => {});
  };

  useEffect(() => {
    load();
  }, [year, month]);

  const handleAddNote = async (e) => {
    e.preventDefault();
    await apiFetch('/api/calendar/notes', { method: 'POST', body: noteForm });
    setNoteForm({ ...noteForm, title: '', notes: '' });
    load();
  };

  const handleDeleteNote = async (id) => {
    await apiFetch(`/api/calendar/notes/${id}`, { method: 'DELETE' });
    load();
  };

  const changeMonth = (delta) => {
    let m = month + delta;
    let y = year;
    if (m < 1) {
      m = 12;
      y -= 1;
    } else if (m > 12) {
      m = 1;
      y += 1;
    }
    setYear(y);
    setMonth(m);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Personal Astrology Calendar</h1>
          <p className="text-xs text-slate-400">
            Daily Tithi, Nakshatra, Ekadashi/Purnima/Amavasya, and personal Natal Moon Tarabala & Chandrashtama cues.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={() => changeMonth(-1)} className="px-3 py-1.5 rounded-lg bg-white/5 text-xs text-white">← Prev</button>
          <span className="text-sm font-semibold text-amber-300 px-2">{cal ? `${cal.month_name} ${cal.year}` : `${year}-${month}`}</span>
          <button onClick={() => changeMonth(1)} className="px-3 py-1.5 rounded-lg bg-white/5 text-xs text-white">Next →</button>
          <button
            onClick={() => downloadProtectedFile(`/api/calendar/pdf?year=${year}&month=${month}`, `Vedic_Calendar_${year}_${month}.pdf`)}
            className="px-3.5 py-1.5 rounded-lg bg-purple-700/70 text-white text-xs inline-flex items-center gap-1"
          >
            <Download className="w-3.5 h-3.5" /> PDF
          </button>
        </div>
      </div>

      {cal && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-5 gap-3">
          {cal.days.map((d) => {
            const isCaution = d.personal_status.includes('Chandrashtama');
            const isFavorable = d.personal_status.includes('Favorable') || d.personal_status.includes('Tarabala');
            return (
              <div
                key={d.date}
                className={`cosmic-card rounded-xl p-3 text-xs space-y-1 border ${
                  isCaution ? 'border-rose-400/35' : isFavorable ? 'border-emerald-400/30' : 'border-white/10'
                }`}
              >
                <div className="flex justify-between font-semibold">
                  <span className="text-amber-300">{d.day} {d.weekday}</span>
                  <span className="text-slate-400">{d.moon_sign}</span>
                </div>
                <p className="text-white font-medium">{d.tithi}</p>
                <p className="text-slate-400">{d.nakshatra}</p>
                {d.events.length > 0 && (
                  <div className="flex flex-wrap gap-1 pt-0.5">
                    {d.events.map((ev) => (
                      <span key={ev} className="px-1.5 py-0.5 rounded bg-amber-400/20 text-amber-200 text-[10px]">
                        {ev}
                      </span>
                    ))}
                  </div>
                )}
                {cal.personalized && (
                  <p className={`text-[10px] ${isCaution ? 'text-rose-300' : isFavorable ? 'text-emerald-300' : 'text-slate-500'}`}>
                    {d.personal_status}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Personal Calendar Reminders */}
      <div className="cosmic-card rounded-2xl p-5 space-y-4">
        <h3 className="text-sm font-semibold text-amber-300 flex items-center gap-2">
          <CalIcon className="w-4 h-4" /> Personal Spiritual & Muhurat Notes
        </h3>
        <form onSubmit={handleAddNote} className="grid grid-cols-1 sm:grid-cols-4 gap-3 text-xs">
          <input
            type="date"
            required
            value={noteForm.event_date}
            onChange={(e) => setNoteForm({ ...noteForm, event_date: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-white"
          />
          <input
            type="text"
            required
            placeholder="Reminder title (e.g., Ekadashi Puja)"
            value={noteForm.title}
            onChange={(e) => setNoteForm({ ...noteForm, title: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-white"
          />
          <select
            value={noteForm.category}
            onChange={(e) => setNoteForm({ ...noteForm, category: e.target.value })}
            className="px-3 py-2 rounded-xl bg-cosmic-950 border border-white/15 text-white"
          >
            <option value="muhurat">Muhurat</option>
            <option value="fasting">Fasting / Vrat</option>
            <option value="remedy">Remedy / Mantra</option>
            <option value="personal">Personal</option>
          </select>
          <button type="submit" className="px-4 py-2 rounded-xl bg-amber-400 text-cosmic-950 font-semibold inline-flex items-center justify-center gap-1">
            <Plus className="w-3.5 h-3.5" /> Add Note
          </button>
        </form>

        {cal?.notes?.length > 0 && (
          <div className="space-y-2 text-xs">
            {cal.notes.map((n) => (
              <div key={n.id} className="p-2.5 rounded-xl bg-white/[0.03] flex items-center justify-between">
                <span><strong className="text-amber-200">{n.event_date}</strong> ({n.category}): {n.title}</span>
                <button onClick={() => handleDeleteNote(n.id)} className="text-rose-300 hover:text-rose-200">
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

import React, { useEffect, useRef, useState } from 'react';
import { MapPin, Search } from 'lucide-react';
import { apiFetch } from '../services/api';

export default function LocationSearchInput({
  value,
  onSelect,
  placeholder = 'Search birth city (e.g., Kolkata, Dhaka, Delhi, Mumbai)',
}) {
  const [query, setQuery] = useState(value || '');
  const [results, setResults] = useState([]);
  const [open, setOpen] = useState(false);
  const wrapperRef = useRef(null);

  useEffect(() => {
    setQuery(value || '');
  }, [value]);

  useEffect(() => {
    const handleOutside = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    const handleEscape = (e) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', handleOutside);
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('mousedown', handleOutside);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  useEffect(() => {
    if (!open) return;
    const timer = setTimeout(async () => {
      try {
        const data = await apiFetch(`/api/locations/search?q=${encodeURIComponent(query)}&limit=8`, { skipAuth: true });
        setResults(data.results || []);
      } catch {
        setResults([]);
      }
    }, 220);
    return () => clearTimeout(timer);
  }, [query, open]);

  return (
    <div className="relative" ref={wrapperRef}>
      <div className="relative">
        <Search className="w-4 h-4 text-amber-400/80 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          type="text"
          value={query}
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
          }}
          placeholder={placeholder}
          className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-amber-400"
        />
      </div>
      {open && results.length > 0 && (
        <div className="absolute z-30 mt-1 w-full max-h-56 overflow-y-auto rounded-xl bg-[#0D1330] border border-amber-400/30 shadow-2xl">
          {results.map((loc, idx) => (
            <button
              type="button"
              key={`${loc.city}-${loc.country}-${idx}`}
              onClick={() => {
                setQuery(`${loc.city}, ${loc.country}`);
                setOpen(false);
                onSelect(loc);
              }}
              className="w-full text-left px-3 py-2.5 text-sm hover:bg-purple-900/40 flex items-center justify-between gap-2 border-b border-white/5 last:border-0"
            >
              <span className="flex items-center gap-2 text-slate-100">
                <MapPin className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                <span>
                  {loc.city}{loc.state ? `, ${loc.state}` : ''}, {loc.country}
                </span>
              </span>
              <span className="text-[11px] text-slate-400 shrink-0">{loc.timezone}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

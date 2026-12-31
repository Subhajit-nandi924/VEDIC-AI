import React, { useState } from 'react';
import { HeartHandshake } from 'lucide-react';
import { apiFetch } from '../services/api';
import LocationSearchInput from '../components/LocationSearchInput';
import KundliChartSVG from '../components/KundliChartSVG';
import DisclaimerBanner from '../components/DisclaimerBanner';

const defaultPerson = (name, dob, tob) => ({
  label: name,
  full_name: name,
  date_of_birth: dob,
  time_of_birth: tob,
  birth_city: 'Kolkata',
  birth_state: 'West Bengal',
  birth_country: 'India',
  latitude: 22.5726,
  longitude: 88.3639,
  timezone: 'Asia/Kolkata',
  ayanamsa: 'LAHIRI',
  is_primary: false,
});

function PersonBirthForm({ title, person, setPerson }) {
  return (
    <div className="cosmic-card rounded-2xl p-5 space-y-3">
      <h3 className="text-sm font-semibold text-amber-300">{title}</h3>
      <div>
        <label className="block text-xs text-slate-300 mb-1">Full Name</label>
        <input
          type="text"
          required
          value={person.full_name}
          onChange={(e) => setPerson({ ...person, full_name: e.target.value })}
          className="w-full px-3 py-2 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
        />
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Date of Birth</label>
          <input
            type="date"
            required
            value={person.date_of_birth}
            onChange={(e) => setPerson({ ...person, date_of_birth: e.target.value })}
            className="w-full px-3 py-2 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Time of Birth</label>
          <input
            type="time"
            required
            value={person.time_of_birth}
            onChange={(e) => setPerson({ ...person, time_of_birth: e.target.value })}
            className="w-full px-3 py-2 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
          />
        </div>
      </div>
      <div>
        <label className="block text-xs text-slate-300 mb-1">Birth City</label>
        <LocationSearchInput
          value={`${person.birth_city}, ${person.birth_country}`}
          onSelect={(loc) =>
            setPerson({
              ...person,
              birth_city: loc.city,
              birth_state: loc.state,
              birth_country: loc.country,
              latitude: loc.latitude,
              longitude: loc.longitude,
              timezone: loc.timezone,
            })
          }
        />
      </div>
    </div>
  );
}

export default function KundliMatchingPage() {
  const [person1, setPerson1] = useState(defaultPerson('Person 1', '1995-05-15', '08:30'));
  const [person2, setPerson2] = useState(defaultPerson('Person 2', '1997-11-22', '14:20'));
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleMatch = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch('/api/kundli/matching', {
        method: 'POST',
        body: { person1, person2 },
      });
      setResult(data);
    } catch (err) {
      setError(err.message || 'Matching calculation failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-white">Ashtakoota Kundli Matching</h1>
        <p className="text-xs text-slate-400">Traditional 36-Guna compatibility & Mangal Dosha comparison from real birth charts.</p>
      </div>

      <form onSubmit={handleMatch} className="space-y-4">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <PersonBirthForm title="First Person Details" person={person1} setPerson={setPerson1} />
          <PersonBirthForm title="Second Person Details" person={person2} setPerson={setPerson2} />
        </div>
        {error && <p className="text-xs text-rose-400">{error}</p>}
        <button
          type="submit"
          disabled={loading}
          className="px-6 py-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm inline-flex items-center gap-2"
        >
          <HeartHandshake className="w-4 h-4" />
          {loading ? 'Calculating 36 Gunas...' : 'Calculate Compatibility'}
        </button>
      </form>

      {result && (
        <div className="space-y-6">
          <div className="cosmic-card rounded-2xl p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="text-xs text-slate-400">Total Guna Milan Score</p>
                <h2 className="font-display text-3xl font-bold text-amber-300">
                  {result.total_guna_score} / {result.max_guna_score}
                </h2>
                <p className="text-sm font-medium text-emerald-300 mt-0.5">{result.verdict}</p>
              </div>
              <div className="text-xs text-slate-300 max-w-xl">{result.interpretation}</div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left border-collapse min-w-[600px]">
                <thead>
                  <tr className="border-b border-white/10 text-amber-300">
                    <th className="py-2 pr-3">Koota</th>
                    <th className="py-2 pr-3">{result.person1_name}</th>
                    <th className="py-2 pr-3">{result.person2_name}</th>
                    <th className="py-2 pr-3">Score</th>
                    <th className="py-2">Explanation</th>
                  </tr>
                </thead>
                <tbody>
                  {(result.ashtakoota?.kootas || []).map((k) => (
                    <tr key={k.name} className="border-b border-white/5 text-slate-200">
                      <td className="py-2 pr-3 font-semibold text-white">{k.name}</td>
                      <td className="py-2 pr-3">{k.person1}</td>
                      <td className="py-2 pr-3">{k.person2}</td>
                      <td className="py-2 pr-3 font-semibold text-amber-300">{k.score} / {k.max}</td>
                      <td className="py-2 text-slate-400">{k.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="cosmic-card rounded-2xl p-5 space-y-2 text-xs">
            <h3 className="text-sm font-semibold text-amber-300">Mangal Dosha Comparison</h3>
            <p className="text-slate-200">{result.mangal_dosha?.comparison_note}</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <strong className="text-white">{result.person1_name}:</strong> {result.mangal_dosha?.person1?.severity} — {result.mangal_dosha?.person1?.explanation}
              </div>
              <div className="p-3 rounded-xl bg-white/[0.03]">
                <strong className="text-white">{result.person2_name}:</strong> {result.mangal_dosha?.person2?.severity} — {result.mangal_dosha?.person2?.explanation}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <KundliChartSVG chart={result.charts?.person1_d1} title={`${result.person1_name} – D1`} />
            <KundliChartSVG chart={result.charts?.person2_d1} title={`${result.person2_name} – D1`} />
          </div>

          <DisclaimerBanner />
        </div>
      )}
    </div>
  );
}

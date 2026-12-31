import React from 'react';

const PLANET_ABBR = {
  Sun: 'Su',
  Moon: 'Mo',
  Mars: 'Ma',
  Mercury: 'Me',
  Jupiter: 'Ju',
  Venus: 'Ve',
  Saturn: 'Sa',
  Rahu: 'Ra',
  Ketu: 'Ke',
};

function formatPlanets(planets = []) {
  return planets.map((p) => {
    const abbr = PLANET_ABBR[p.planet] || p.planet.slice(0, 2);
    return `${abbr}${p.is_retrograde && p.planet !== 'Rahu' && p.planet !== 'Ketu' ? '(R)' : ''}`;
  });
}

// Traditional North Indian House center & label coordinates on a 320x320 diamond chart
const NORTH_CENTERS = {
  1: { x: 160, y: 82, signY: 50 },
  2: { x: 82, y: 42, signY: 20 },
  3: { x: 40, y: 84, signY: 64 },
  4: { x: 82, y: 160, signY: 132 },
  5: { x: 40, y: 238, signY: 218 },
  6: { x: 82, y: 282, signY: 298 },
  7: { x: 160, y: 238, signY: 270 },
  8: { x: 238, y: 282, signY: 298 },
  9: { x: 280, y: 238, signY: 218 },
  10: { x: 238, y: 160, signY: 132 },
  11: { x: 280, y: 84, signY: 64 },
  12: { x: 238, y: 42, signY: 20 },
};

// South Indian fixed Rashi grid (4x4 outer 12 cells): sign_index (0=Aries..11=Pisces) -> (col, row)
const SOUTH_POS = {
  11: [0, 0], // Pisces
  0: [1, 0],  // Aries
  1: [2, 0],  // Taurus
  2: [3, 0],  // Gemini
  3: [3, 1],  // Cancer
  4: [3, 2],  // Leo
  5: [3, 3],  // Virgo
  6: [2, 3],  // Libra
  7: [1, 3],  // Scorpio
  8: [0, 3],  // Sagittarius
  9: [0, 2],  // Capricorn
  10: [0, 1], // Aquarius
};

const RASHI_SHORT = ['Me', 'Vr', 'Mi', 'Ka', 'Si', 'Kn', 'Tu', 'Vs', 'Dh', 'Mk', 'Ku', 'Mn'];

export default function KundliChartSVG({ chart, styleType = 'north', title }) {
  if (!chart || !chart.houses) return null;

  const byHouse = {};
  const bySign = {};
  chart.houses.forEach((h) => {
    byHouse[h.house] = h;
    bySign[h.sign_index] = h;
  });

  if (styleType === 'south') {
    const cell = 76;
    const pad = 8;
    const size = cell * 4 + pad * 2;
    return (
      <div className="w-full max-w-[340px] mx-auto">
        {title && <p className="text-center text-xs font-medium text-amber-300 mb-2">{title} (South Indian)</p>}
        <svg viewBox={`0 0 ${size} ${size}`} className="w-full h-auto rounded-xl bg-[#090D24]/90 border border-amber-400/25">
          {/* Outer 12 sign boxes */}
          {Object.entries(SOUTH_POS).map(([sIdxStr, [col, row]]) => {
            const sIdx = Number(sIdxStr);
            const h = bySign[sIdx];
            const x = pad + col * cell;
            const y = pad + row * cell;
            const isLagna = sIdx === chart.ascendant_sign_index;
            const planets = formatPlanets(h?.planets || []);
            return (
              <g key={sIdx}>
                <rect
                  x={x}
                  y={y}
                  width={cell}
                  height={cell}
                  fill={isLagna ? 'rgba(251, 191, 36, 0.10)' : 'rgba(30, 27, 75, 0.35)'}
                  stroke="rgba(251, 191, 36, 0.45)"
                  strokeWidth="1"
                />
                {isLagna && (
                  <line x1={x} y1={y + 16} x2={x + 16} y2={y} stroke="#fbbf24" strokeWidth="1.2" />
                )}
                <text x={x + 5} y={y + 13} fill="#94a3b8" fontSize="9" fontWeight="600">
                  {RASHI_SHORT[sIdx]} {h ? `(H${h.house})` : ''}
                </text>
                {isLagna && (
                  <text x={x + cell - 24} y={y + 13} fill="#fbbf24" fontSize="9" fontWeight="700">
                    Asc
                  </text>
                )}
                <text x={x + cell / 2} y={y + 34} textAnchor="middle" fill="#fde68a" fontSize="10.5" fontWeight="600">
                  {planets.slice(0, 3).join(' ')}
                </text>
                {planets.length > 3 && (
                  <text x={x + cell / 2} y={y + 49} textAnchor="middle" fill="#fde68a" fontSize="10.5" fontWeight="600">
                    {planets.slice(3, 6).join(' ')}
                  </text>
                )}
                {planets.length > 6 && (
                  <text x={x + cell / 2} y={y + 64} textAnchor="middle" fill="#fde68a" fontSize="10" fontWeight="600">
                    {planets.slice(6).join(' ')}
                  </text>
                )}
              </g>
            );
          })}
          {/* Center box */}
          <rect
            x={pad + cell}
            y={pad + cell}
            width={cell * 2}
            height={cell * 2}
            fill="rgba(15, 18, 45, 0.85)"
            stroke="rgba(251, 191, 36, 0.45)"
            strokeWidth="1"
          />
          <text x={size / 2} y={size / 2 - 6} textAnchor="middle" fill="#fbbf24" fontSize="12" fontWeight="700">
            VEDIC AI
          </text>
          <text x={size / 2} y={size / 2 + 12} textAnchor="middle" fill="#cbd5e1" fontSize="9.5">
            {chart.ascendant_sign}
          </text>
        </svg>
      </div>
    );
  }

  // North Indian Diamond Chart
  return (
    <div className="w-full max-w-[340px] mx-auto">
      {title && <p className="text-center text-xs font-medium text-amber-300 mb-2">{title} (North Indian)</p>}
      <svg viewBox="0 0 320 320" className="w-full h-auto rounded-xl bg-[#090D24]/90 border border-amber-400/25">
        <rect x="8" y="8" width="304" height="304" fill="rgba(30, 27, 75, 0.30)" stroke="rgba(251, 191, 36, 0.55)" strokeWidth="1.3" />
        {/* Diagonals */}
        <line x1="8" y1="8" x2="312" y2="312" stroke="rgba(251, 191, 36, 0.48)" strokeWidth="1.1" />
        <line x1="312" y1="8" x2="8" y2="312" stroke="rgba(251, 191, 36, 0.48)" strokeWidth="1.1" />
        {/* Inner diamond */}
        <polygon points="160,8 312,160 160,312 8,160" fill="none" stroke="rgba(251, 191, 36, 0.55)" strokeWidth="1.2" />

        {Array.from({ length: 12 }).map((_, idx) => {
          const hNum = idx + 1;
          const h = byHouse[hNum];
          const pos = NORTH_CENTERS[hNum];
          const planets = formatPlanets(h?.planets || []);
          const signNo = (h?.sign_index ?? 0) + 1;

          return (
            <g key={hNum}>
              <text x={pos.x} y={pos.signY} textAnchor="middle" fill="#94a3b8" fontSize="9.5" fontWeight="600">
                {signNo} {hNum === 1 ? '· Lagna' : ''}
              </text>
              <text x={pos.x} y={pos.y} textAnchor="middle" fill="#fde68a" fontSize="10.5" fontWeight="700">
                {planets.slice(0, 3).join(' ')}
              </text>
              {planets.length > 3 && (
                <text x={pos.x} y={pos.y + 13} textAnchor="middle" fill="#fde68a" fontSize="10" fontWeight="700">
                  {planets.slice(3, 6).join(' ')}
                </text>
              )}
              {planets.length > 6 && (
                <text x={pos.x} y={pos.y + 25} textAnchor="middle" fill="#fde68a" fontSize="9.5" fontWeight="700">
                  {planets.slice(6).join(' ')}
                </text>
              )}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

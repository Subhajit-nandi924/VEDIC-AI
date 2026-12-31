import React from 'react';
import { useTheme } from '../context/ThemeContext';

export default function CosmicBackground() {
  const { bgGradient } = useTheme();

  return (
    <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
      <div className={`absolute inset-0 bg-gradient-to-br ${bgGradient}`} />
      <div
        className="absolute -top-40 -left-32 w-[34rem] h-[34rem] rounded-full opacity-25 blur-3xl"
        style={{ background: 'radial-gradient(circle, rgba(139,92,246,0.55) 0%, transparent 70%)' }}
      />
      <div
        className="absolute top-1/3 -right-32 w-[32rem] h-[32rem] rounded-full opacity-20 blur-3xl"
        style={{ background: 'radial-gradient(circle, rgba(251,191,36,0.45) 0%, transparent 70%)' }}
      />
      <div
        className="absolute bottom-0 left-1/3 w-[28rem] h-[28rem] rounded-full opacity-20 blur-3xl"
        style={{ background: 'radial-gradient(circle, rgba(59,130,246,0.35) 0%, transparent 70%)' }}
      />

      {/* Subtle sacred mandala watermark */}
      <svg
        viewBox="0 0 400 400"
        className="absolute -right-24 top-12 w-[520px] h-[520px] opacity-[0.045] text-amber-300 animate-mandala"
        fill="none"
        stroke="currentColor"
        strokeWidth="0.9"
      >
        <circle cx="200" cy="200" r="185" />
        <circle cx="200" cy="200" r="150" strokeDasharray="4 6" />
        <circle cx="200" cy="200" r="110" />
        <circle cx="200" cy="200" r="70" />
        <polygon points="200,20 356,290 44,290" />
        <polygon points="200,380 356,110 44,110" />
        {Array.from({ length: 12 }).map((_, i) => {
          const angle = (i * 30 * Math.PI) / 180;
          const x2 = 200 + 185 * Math.cos(angle);
          const y2 = 200 + 185 * Math.sin(angle);
          return <line key={i} x1="200" y1="200" x2={x2} y2={y2} />;
        })}
      </svg>

      {/* Subtle starfield dots */}
      <div
        className="absolute inset-0 opacity-30"
        style={{
          backgroundImage:
            'radial-gradient(1px 1px at 12% 18%, #fde68a 100%, transparent 0), ' +
            'radial-gradient(1px 1px at 28% 72%, #e2e8f0 100%, transparent 0), ' +
            'radial-gradient(1.5px 1.5px at 45% 24%, #fbbf24 100%, transparent 0), ' +
            'radial-gradient(1px 1px at 67% 62%, #c4b5fd 100%, transparent 0), ' +
            'radial-gradient(1px 1px at 84% 33%, #fef3c7 100%, transparent 0), ' +
            'radial-gradient(1.5px 1.5px at 91% 81%, #fbbf24 100%, transparent 0)',
          backgroundSize: '360px 360px',
        }}
      />
    </div>
  );
}

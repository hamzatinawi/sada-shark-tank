import React from 'react';

export default function SadaLogo({ size = 44 }) {
  return (
    <div className="flex items-center gap-3 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 64 64"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="shrink-0 drop-shadow-[0_0_12px_rgba(34,211,238,0.28)]"
      >
        <rect width="64" height="64" rx="16" fill="#0F2A44" stroke="#0EA5A4" strokeOpacity="0.45" strokeWidth="1.5" />
        {/* Warm echo core */}
        <circle cx="24" cy="32" r="7.5" fill="#0EA5A4" />
        <circle cx="24" cy="32" r="3.2" fill="#EEF8F8" />
        {/* Inner echo arc */}
        <path
          d="M35 21.5C40.2 26.7 40.2 37.3 35 42.5"
          stroke="#22D3EE"
          strokeWidth="3.6"
          strokeLinecap="round"
        />
        {/* Outer echo arc */}
        <path
          d="M43.5 14.5C51.8 22.8 51.8 41.2 43.5 49.5"
          stroke="#0EA5A4"
          strokeWidth="3.6"
          strokeLinecap="round"
        />
        {/* Subtle left balance wave */}
        <path
          d="M14.5 25.5C11.8 28.8 11.8 35.2 14.5 38.5"
          stroke="#22D3EE"
          strokeOpacity="0.85"
          strokeWidth="3"
          strokeLinecap="round"
        />
      </svg>

      <div className="leading-tight">
        <div className="flex items-baseline gap-2">
          <span className="text-2xl font-extrabold tracking-tight text-white">Sada</span>
          <span className="text-slate-500 font-light">|</span>
          <span className="font-arabic text-2xl font-bold text-[#22D3EE]" dir="rtl">
            صدى
          </span>
        </div>
        <p className="text-xs text-slate-300 tracking-wide">
          Your Voice, Never Lost <span className="text-slate-500 mx-1">•</span>{' '}
          <span className="font-arabic text-[#0EA5A4]" dir="rtl">
            صوتك راجعلك
          </span>
        </p>
      </div>
    </div>
  );
}

import { useState } from "react";

import { useOrbitMotion } from "./useOrbitMotion";

type InnerOrbitArtworkProps = { quiet?: boolean };

export function InnerOrbitArtwork({ quiet = false }: InnerOrbitArtworkProps) {
  const [paused, setPaused] = useState(false);
  const ref = useOrbitMotion({ paused, quiet });

  return (
    <div className="inner-orbit" data-quiet={quiet} data-testid="inner-orbit" ref={ref}>
      <svg aria-hidden="true" className="inner-orbit__svg" preserveAspectRatio="xMidYMid slice" viewBox="0 0 1600 1000">
        <defs>
          <filter height="140%" id="orbit-watercolor" width="140%" x="-20%" y="-20%">
            <feTurbulence baseFrequency="0.012 0.026" numOctaves="3" seed="17" type="fractalNoise" />
            <feDisplacementMap in="SourceGraphic" scale="22" />
            <feGaussianBlur stdDeviation="0.45" />
          </filter>
          <filter id="orbit-paper-grain">
            <feTurbulence baseFrequency="0.7" numOctaves="3" seed="9" type="fractalNoise" />
            <feColorMatrix values="0 0 0 0 0.14 0 0 0 0 0.12 0 0 0 0 0.09 0 0 0 .12 0" />
          </filter>
          <radialGradient id="orbit-ivory" cx="45%" cy="40%" r="72%">
            <stop offset="0" stopColor="#fffdf8" stopOpacity="0.82" />
            <stop offset="0.68" stopColor="#f0ede4" stopOpacity="0.76" />
            <stop offset="1" stopColor="#ded8cd" stopOpacity="0.9" />
          </radialGradient>
          <linearGradient id="orbit-sage-wash" x1="0" x2="1" y1="0" y2="1">
            <stop offset="0" stopColor="#a5b5a8" stopOpacity="0.12" />
            <stop offset="0.5" stopColor="#748e7f" stopOpacity="0.48" />
            <stop offset="1" stopColor="#50665b" stopOpacity="0.08" />
          </linearGradient>
          <linearGradient id="orbit-terracotta-wash" x1="0" x2="1" y1="1" y2="0">
            <stop offset="0" stopColor="#c77d5c" stopOpacity="0.08" />
            <stop offset="0.56" stopColor="#c77d5c" stopOpacity="0.52" />
            <stop offset="1" stopColor="#e3aa8e" stopOpacity="0.1" />
          </linearGradient>
          <linearGradient id="orbit-lilac-wash" x1="1" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#b5aec5" stopOpacity="0.46" />
            <stop offset="0.6" stopColor="#c8bed2" stopOpacity="0.14" />
            <stop offset="1" stopColor="#b5aec5" stopOpacity="0" />
          </linearGradient>
        </defs>
        <rect fill="url(#orbit-ivory)" height="1000" width="1600" />
        <g className="orbit-pigment-motion orbit-pigment-motion--lilac">
          <g className="orbit-pigment orbit-pigment--lilac" filter="url(#orbit-watercolor)">
            <path d="M-40 240C120 80 274 102 386 190s236 105 346 16c128-103 275-138 429-52 127 72 248 70 484-71v274c-174 119-344 136-494 65-163-76-302-53-431 46-153 116-284 91-408-8C184 366 74 386-40 454Z" fill="url(#orbit-lilac-wash)" />
            <path d="M1020-20c88 96 125 184 109 269-20 106 52 191 216 256 92 36 181 29 292-25l18 208c-185 74-337 51-471-24-155-87-231-205-222-351 6-104-6-180-42-333Z" fill="#b5aec5" fillOpacity="0.2" />
          </g>
        </g>
        <g className="orbit-pigment-motion orbit-pigment-motion--terracotta">
          <g className="orbit-pigment orbit-pigment--terracotta" filter="url(#orbit-watercolor)">
            <path d="M-90 672c162-119 299-153 421-103 107 44 159 127 265 159 108 34 200 1 300-62 145-92 284-105 401-15 118 91 230 112 356 40v296H-90Z" fill="url(#orbit-terracotta-wash)" />
            <path d="M128 90c63 72 100 147 94 222-7 85 52 121 177 107 122-14 220 19 297 100 52 55 119 78 196 67-37 101-120 151-229 132-121-20-207-92-264-196-42-76-100-98-174-65-82 36-161 28-238-25Z" fill="#c77d5c" fillOpacity="0.22" />
          </g>
        </g>
        <g className="orbit-pigment-motion orbit-pigment-motion--sage">
          <g className="orbit-pigment orbit-pigment--sage" filter="url(#orbit-watercolor)">
            <path d="M806 262c111-116 231-147 343-71 75 51 87 116 146 175 79 79 178 96 299 42v318c-130 52-251 22-357-79-90-86-133-182-228-208-87-24-156 20-220 97-91 110-192 120-295 51 118-35 206-124 312-325Z" fill="url(#orbit-sage-wash)" />
            <path d="M-32 510c116-63 220-75 309-36 82 36 139 95 234 106 103 12 185-55 255-201l-45 347c-95 94-198 126-310 93-106-31-187-91-280-91-54 0-110 17-163 50Z" fill="#a5b5a8" fillOpacity="0.25" />
          </g>
        </g>
        <g className="orbit-lines" fill="none" strokeLinecap="round">
          <path d="M-60 770C190 512 390 459 555 610c145 133 249 142 363 45 130-111 243-144 366-66 101 64 216 41 371-78" stroke="#343d36" strokeOpacity="0.42" strokeWidth="3" />
          <path d="M76 194c210 120 369 132 504 30 130-97 255-96 377 5 105 87 220 112 354 67 89-30 179-28 270 8" stroke="#c77d5c" strokeOpacity="0.58" strokeWidth="2" />
          <path d="M190 932c92-176 216-253 356-224 154 32 225 176 371 180 133 3 239-103 326-267 60-111 146-157 257-139" stroke="#50665b" strokeOpacity="0.38" strokeWidth="4" />
          <path d="M544 6c-52 143-40 261 37 356 93 114 90 225-9 333-76 84-97 176-61 299" stroke="#b5aec5" strokeOpacity="0.55" strokeWidth="2" />
        </g>
        <g className="orbit-ink-marks" fill="none" stroke="#343d36" strokeLinecap="round">
          <path d="M700 482c37-21 75-24 110-9m-96-13c13-12 28-21 45-26m-18 44c27 7 50 21 68 42" strokeOpacity="0.38" strokeWidth="2" />
          <path d="M1210 754c42-31 85-43 127-36m-129 53c38 15 69 35 92 61" strokeOpacity="0.28" strokeWidth="2" />
          <path d="M280 359c24-12 52-15 82-9m-73-25c17 0 31 5 44 15" stroke="#c77d5c" strokeOpacity="0.48" strokeWidth="2" />
        </g>
        <rect className="orbit-grain" filter="url(#orbit-paper-grain)" height="1000" opacity="0.22" width="1600" />
      </svg>
      <button aria-pressed={paused} className="inner-orbit__pause" onClick={() => setPaused((value) => !value)} type="button">
        {paused ? "Resume artwork motion" : "Pause artwork motion"}
      </button>
    </div>
  );
}

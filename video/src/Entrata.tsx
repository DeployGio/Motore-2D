import React, {useEffect, useState} from 'react';
import {geoGraticule10, geoOrthographic, geoPath} from 'd3-geo';
import {AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Entrata comune a tutti i video: VOLO DAL GLOBO (Gio 16/12, al posto dell'oblò a fumetto).
// La Terra gira nello spazio, la camera si tuffa in picchiata sul luogo della prima scena e "atterra" sulla mappa.
// Non ritarda niente: voce e prima scena partono dal fotogramma 0, il globo sta SOPRA e sfuma alla fine
// proprio quando lo zoom arriva all'inquadratura della prima scena (stesso centro lon/lat).
export const ENTRATA_S = 1.0;
const W = 1080, H = 1920, CY = 700; // stesso centro della mappa omini
const DEG = Math.PI / 180;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

let cache: Promise<any[]> | null = null;
const useWorld = () => {
  const [data, setData] = useState<any[] | null>(null);
  const [handle] = useState(() => delayRender('entrata-globo'));
  useEffect(() => {
    if (!cache) cache = fetch(staticFile('countries.json')).then((r) => r.json()).then((j) => j.features);
    cache.then((f) => { setData(f); continueRender(handle); }).catch(() => { setData([]); continueRender(handle); });
  }, [handle]);
  return data;
};

// stelle fisse (pseudo-casuali ma sempre uguali)
const STARS = Array.from({length: 140}, (_, i) => {
  const r = (k: number) => (((Math.sin(i * 91.7 + k * 37.3) * 43758.5453) % 1) + 1) % 1;
  return {x: r(1) * W, y: r(2) * H, s: 1 + r(3) * 2.6, o: 0.35 + r(4) * 0.65};
});

// target = [lon, lat, ampiezza in gradi] della prima scena (camera della prima tappa omini), se c'è
export const Entrata: React.FC<{accent: string; accent2: string; target?: number[] | null}> = ({accent, target}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const world = useWorld();
  const end = Math.round(ENTRATA_S * fps);
  if (frame >= end || !world) return null;
  const t = frame / end;

  const [tLon, tLat, tSpan] = target && target.length >= 2 ? [target[0], target[1], target[2] ?? 30] : [12.5, 42, 30];
  // il globo arriva girando da est, e un po' da sotto l'equatore
  const turn = Easing.inOut(Easing.cubic)(Math.min(1, t / 0.62));
  const lon = tLon + 110 * (1 - turn);
  const lat = tLat * turn + 8 * (1 - turn) * Math.sin(t * Math.PI);
  // zoom: prima il globo intero che "respira", poi la picchiata che accelera fino alla scala della mappa
  const R0 = 360;
  const kk = W / (tSpan * DEG); // scala della mappa omini (Mercator) nella prima scena
  const R1 = kk / Math.cos(tLat * DEG); // Mercator ingrandisce di 1/cos(lat): stessa scala della mappa
  const dive = Easing.in(Easing.cubic)(interpolate(t, [0.22, 0.86], [0, 1], clamp));
  const R = R0 * (1 + 0.04 * Math.sin(t * Math.PI * 2)) * Math.pow(Math.max(1, R1 / R0), dive);

  const proj = geoOrthographic().rotate([-lon, -lat]).scale(R).translate([W / 2, CY]).clipAngle(90).precision(0.6);
  const path = geoPath(proj);
  const fade = interpolate(t, [0.84, 1], [1, 0], clamp);
  const spaceOp = interpolate(R, [1250, 1700], [1, 0], clamp); // lo spazio sparisce solo quando il globo copre tutto lo schermo
  const streaks = interpolate(t, [0.4, 0.65, 0.9], [0, 1, 0], clamp);
  const pin = interpolate(t, [0.45, 0.58, 0.88], [0, 1, 0], clamp);
  const [px, py] = proj([tLon, tLat]) || [W / 2, CY];

  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: fade}}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute'}}>
        <defs>
          <radialGradient id="enSpace" cx="50%" cy="40%" r="75%">
            <stop offset="0%" stopColor="#1B2350" />
            <stop offset="100%" stopColor="#05060F" />
          </radialGradient>
          <radialGradient id="enAtmo">
            <stop offset="86%" stopColor="#6EC6FF" stopOpacity="0" />
            <stop offset="93%" stopColor="#6EC6FF" stopOpacity="0.55" />
            <stop offset="100%" stopColor="#6EC6FF" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="enShade" cx="38%" cy="32%" r="70%">
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.18" />
            <stop offset="60%" stopColor="#000000" stopOpacity="0" />
            <stop offset="100%" stopColor="#000000" stopOpacity="0.45" />
          </radialGradient>
        </defs>

        {/* spazio con stelle che scivolano un po' (parallasse) */}
        <g opacity={spaceOp}>
          <rect width={W} height={H} fill="url(#enSpace)" />
          {STARS.map((s, i) => (
            <circle key={i} cx={(s.x - frame * (1 + s.s)) % W + (s.x - frame * (1 + s.s) < 0 ? W : 0)} cy={s.y} r={s.s}
              fill="white" opacity={s.o * (0.7 + 0.3 * Math.sin(frame * 0.5 + i))} />
          ))}
        </g>

        {/* atmosfera */}
        <circle cx={W / 2} cy={CY} r={R * 1.12} fill="url(#enAtmo)" opacity={spaceOp} />
        {/* oceano */}
        <circle cx={W / 2} cy={CY} r={R} fill="#1F5F8F" />
        <path d={path(geoGraticule10()) || ''} fill="none" stroke="white" strokeOpacity={0.12 * spaceOp} strokeWidth={1.5} />
        {/* terre */}
        {world.map((f, i) => (
          <path key={i} d={path(f) || ''} fill="#8DB86B" stroke="#F7F3E8" strokeOpacity={0.7} strokeWidth={1.6} strokeLinejoin="round" />
        ))}
        {/* luce e ombra del globo */}
        <circle cx={W / 2} cy={CY} r={R} fill="url(#enShade)" opacity={spaceOp} />

        {/* puntina che segna dove si atterra */}
        {pin > 0.01 ? (
          <g transform={`translate(${px} ${py}) scale(${pin})`}>
            <circle r={70 * (1.4 - pin * 0.4)} fill="none" stroke={accent} strokeWidth={8} opacity={pin} />
            <path d="M0,0 C-30,-40 -34,-62 -34,-78 A34,34 0 1 1 34,-78 C34,-62 30,-40 0,0 Z" fill="#E63946" stroke="#1B1712" strokeWidth={6} />
            <circle cy={-80} r={13} fill="white" />
          </g>
        ) : null}

        {/* linee di velocità della picchiata */}
        {streaks > 0.01 ? (
          <g opacity={streaks}>
            {Array.from({length: 26}, (_, i) => {
              const a = (i / 26) * Math.PI * 2 + i * 0.13;
              const r0 = 520 + ((frame * 60 + i * 97) % 700);
              const r1 = r0 + 180 + (i % 4) * 70;
              return <line key={i} x1={W / 2 + Math.cos(a) * r0} y1={CY + Math.sin(a) * r0} x2={W / 2 + Math.cos(a) * r1} y2={CY + Math.sin(a) * r1}
                stroke="white" strokeOpacity={0.75} strokeWidth={5 + (i % 3) * 3} strokeLinecap="round" />;
            })}
          </g>
        ) : null}
      </svg>
    </AbsoluteFill>
  );
};

// Animazione continua "a mappa con personaggi" (Gio 15/12, modello: short "Perché in Svizzera si parla italiano?"):
// un solo mondo (rilievo vero + confini), la camera vola da un'inquadratura all'altra, i paesi hanno una faccia
// che reagisce, omini cartoon con fumetti scritti a mano, una riga luminosa che si disegna, contatori in alto.
// Prima storia: TORDESILLAS, perché in Brasile si parla portoghese.
import React, {useEffect, useState} from 'react';
import {geoMercator, geoPath, geoInterpolate, geoBounds} from 'd3-geo';
import {AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, staticFile} from 'remotion';
import type {Segment} from './Short';
import {useStageClock} from './Continuo';
import type {ContinuousProps} from './Continuo';

const W = 1080, H = 1920;
const DEG = Math.PI / 180;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const RW = 6000, RH = 3409, RTOP = 78, K0 = RW / (2 * Math.PI);
const merc = (latDeg: number) => Math.log(Math.tan(Math.PI / 4 + (latDeg * DEG) / 2));
const rnd = (i: number, s = 1) => (((Math.sin(i * 12.9898 * s + 78.233) * 43758.5453) % 1) + 1) % 1;

type Feature = {type: 'Feature'; properties: {n: string; lx: number; ly: number}; geometry: any};
let cache: Promise<Feature[]> | null = null;
const useFeatures = () => {
  const [data, setData] = useState<Feature[] | null>(null);
  const [handle] = useState(() => delayRender('geo-countries'));
  useEffect(() => {
    if (!cache) cache = fetch(staticFile('countries.json')).then((r) => r.json()).then((j) => j.features);
    cache.then((f) => {
      // solo i paesi tra Americhe, Atlantico, Europa occidentale e Africa: meno calcoli per fotogramma
      const keep = f.filter((x: Feature) => {
        try {
          const [[w, s], [e, n]] = geoBounds(x as any);
          return e > -120 && w < 30 && n > -60 && s < 65;
        } catch { return false; }
      });
      setData(keep); continueRender(handle);
    }).catch(() => continueRender(handle));
  }, [handle]);
  return data;
};

// ------------------------------------------------------------------ pezzi riutilizzabili (repertorio)
export const INK = '#24160E';
export const SKIN = '#F7D3B0';

export type Mood = 'happy' | 'angry' | 'shock' | 'sly' | 'sad' | 'calm';

export const Face: React.FC<{mood: Mood; s?: number; look?: number; blink?: boolean}> = ({mood, s = 1, look = 0, blink}) => {
  // occhi grandi bianchi + pupille, sopracciglia e bocca secondo l'umore (come i paesi "vivi" del modello)
  const ey = mood === 'happy' || mood === 'sly' ? 0 : 1;
  return (
    <g transform={`scale(${s})`}>
      {ey ? (
        <>
          {[-34, 34].map((x) => (
            <g key={x}>
              <ellipse cx={x} cy={-10} rx={26} ry={blink ? 3 : 31} fill="white" stroke={INK} strokeWidth={5} />
              {!blink ? <circle cx={x + look * 10} cy={-6 + (mood === 'sad' ? 6 : 0)} r={mood === 'shock' ? 9 : 12} fill={INK} /> : null}
              {!blink ? <circle cx={x + look * 10 + 4} cy={-11} r={4} fill="white" /> : null}
            </g>
          ))}
          {mood === 'angry' ? <><path d="M-62,-50 L-12,-34" stroke={INK} strokeWidth={9} strokeLinecap="round" /><path d="M62,-50 L12,-34" stroke={INK} strokeWidth={9} strokeLinecap="round" /></> : null}
          {mood === 'sad' ? <><path d="M-60,-40 L-14,-52" stroke={INK} strokeWidth={8} strokeLinecap="round" /><path d="M60,-40 L14,-52" stroke={INK} strokeWidth={8} strokeLinecap="round" /></> : null}
        </>
      ) : (
        <>
          <path d="M-60,-6 Q-36,-36 -12,-6" fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />
          {mood === 'sly'
            ? <path d="M14,-10 L58,-10" stroke={INK} strokeWidth={9} strokeLinecap="round" />
            : <path d="M12,-6 Q36,-36 60,-6" fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />}
        </>
      )}
      {mood === 'happy' || mood === 'sly' ? <path d="M-26,24 Q0,60 26,24 Z" fill="#8E1B1B" stroke={INK} strokeWidth={6} strokeLinejoin="round" /> : null}
      {mood === 'shock' ? <ellipse cx={0} cy={40} rx={14} ry={18} fill="#8E1B1B" stroke={INK} strokeWidth={6} /> : null}
      {mood === 'angry' || mood === 'sad' ? <path d="M-24,46 Q0,26 24,46" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" /> : null}
      {mood === 'calm' ? <path d="M-18,34 Q0,44 18,34" fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" /> : null}
    </g>
  );
};

type Kind = 'reES' | 'rePT' | 'papa' | 'navigatore' | 'colono' | 'brasiliano';

// Omino cartoon "chibi": testa grande, contorno scuro, cappello o corona secondo il personaggio. Alto ~230 px a s=1.
const Chibi: React.FC<{kind: Kind; mood?: Mood; s?: number; bob?: number; flip?: boolean; prop?: 'pen' | 'flag' | 'scroll' | 'none'}> = ({kind, mood = 'calm', s = 1, bob = 0, flip, prop = 'none'}) => {
  const robe = {reES: ['#C8102E', '#FFC400'], rePT: ['#046A38', '#DA291C'], papa: ['#FAFAF5', '#E8C14A'], navigatore: ['#1F3A68', '#C9A44C'], colono: ['#7A4E2D', '#D9B77E'], brasiliano: ['#009739', '#FEDD00']}[kind];
  const eyes = mood === 'angry' ? 'angry' : mood === 'shock' ? 'shock' : mood === 'happy' ? 'happy' : 'calm';
  return (
    <g transform={`translate(0 ${-Math.abs(Math.sin(bob)) * 10}) scale(${(flip ? -1 : 1) * s} ${s})`}>
      <ellipse cx={0} cy={6} rx={70} ry={14} fill="black" opacity={0.3} />
      {/* corpo / veste */}
      <path d="M-62,0 Q-66,-90 -36,-118 L36,-118 Q66,-90 62,0 Z" fill={robe[0]} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      {kind === 'reES' || kind === 'rePT' ? (
        <>
          {/* mantello con bordo d'ermellino */}
          <path d="M-36,-118 Q0,-96 36,-118 L30,-100 Q0,-80 -30,-100 Z" fill="white" stroke={INK} strokeWidth={5} />
          {[-18, 0, 18].map((x) => <circle key={x} cx={x} cy={-98 + Math.abs(x) * 0.2} r={3.5} fill={INK} />)}
          <rect x={-8} y={-84} width={16} height={84} fill={robe[1]} stroke={INK} strokeWidth={4} />
        </>
      ) : null}
      {kind === 'papa' ? (
        <>
          <path d="M-14,-118 L-20,0 M14,-118 L20,0" stroke={robe[1]} strokeWidth={14} />
          <path d="M-8,-70 h16 M0,-80 v26" stroke="#B8860B" strokeWidth={6} />
        </>
      ) : null}
      {kind === 'navigatore' || kind === 'colono' ? <path d="M-30,-60 H30" stroke={robe[1]} strokeWidth={10} /> : null}
      {kind === 'brasiliano' ? <circle cx={0} cy={-60} r={18} fill="#012169" stroke={INK} strokeWidth={4} /> : null}
      {/* braccia */}
      <ellipse cx={-58} cy={-62} rx={16} ry={30} fill={robe[0]} stroke={INK} strokeWidth={5} transform="rotate(18 -58 -62)" />
      <ellipse cx={58} cy={-62} rx={16} ry={30} fill={robe[0]} stroke={INK} strokeWidth={5} transform="rotate(-18 58 -62)" />
      <circle cx={-64} cy={-34} r={12} fill={SKIN} stroke={INK} strokeWidth={4} />
      <circle cx={64} cy={-34} r={12} fill={SKIN} stroke={INK} strokeWidth={4} />
      {/* testa */}
      <circle cx={0} cy={-178} r={66} fill={SKIN} stroke={INK} strokeWidth={6} />
      <circle cx={-38} cy={-160} r={11} fill="#F29A8A" opacity={0.7} />
      <circle cx={38} cy={-160} r={11} fill="#F29A8A" opacity={0.7} />
      <g transform="translate(0 -170) scale(0.55)"><Face mood={eyes as Mood} /></g>
      {kind === 'navigatore' ? <path d="M-46,-150 Q0,-92 46,-150 Q40,-112 0,-106 Q-40,-112 -46,-150 Z" fill="#5B3A1E" stroke={INK} strokeWidth={4} /> : null}
      {kind === 'colono' ? <path d="M-30,-128 Q0,-118 30,-128" stroke="#5B3A1E" strokeWidth={8} fill="none" /> : null}
      {/* copricapo */}
      {kind === 'reES' || kind === 'rePT' ? (
        <g transform="translate(0 -236)">
          <path d="M-52,10 L-58,-40 L-30,-14 L0,-52 L30,-14 L58,-40 L52,10 Z" fill="#F5C518" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          {[-30, 0, 30].map((x, i) => <circle key={x} cx={x} cy={-4} r={7} fill={i === 1 ? '#D62828' : '#1D7BD8'} stroke={INK} strokeWidth={3} />)}
        </g>
      ) : null}
      {kind === 'papa' ? (
        <g transform="translate(0 -232)">
          <path d="M-44,8 Q-50,-70 0,-104 Q50,-70 44,8 Z" fill="#FAFAF5" stroke={INK} strokeWidth={6} />
          <path d="M-46,-10 H46 M-40,-44 H40" stroke="#E8C14A" strokeWidth={9} />
          <path d="M0,-104 V-128 M-10,-118 H10" stroke="#E8C14A" strokeWidth={7} strokeLinecap="round" />
        </g>
      ) : null}
      {kind === 'navigatore' ? (
        <g transform="translate(0 -232)">
          <ellipse cx={0} cy={10} rx={82} ry={18} fill="#2A1A10" stroke={INK} strokeWidth={5} />
          <path d="M-46,10 Q-40,-46 0,-50 Q40,-46 46,10 Z" fill="#2A1A10" stroke={INK} strokeWidth={5} />
          <path d="M30,-30 Q90,-80 60,-4" fill="#E23B3B" stroke={INK} strokeWidth={4} />
        </g>
      ) : null}
      {kind === 'colono' ? (
        <g transform="translate(0 -230)">
          <ellipse cx={0} cy={12} rx={96} ry={20} fill="#B8874A" stroke={INK} strokeWidth={5} />
          <path d="M-48,12 Q-44,-40 0,-44 Q44,-40 48,12 Z" fill="#C99A5A" stroke={INK} strokeWidth={5} />
          <path d="M-46,0 H46" stroke="#6B3E1E" strokeWidth={8} />
        </g>
      ) : null}
      {kind === 'brasiliano' ? <path d="M-64,-206 Q0,-268 64,-206 Q30,-226 0,-224 Q-30,-226 -64,-206 Z" fill="#3B2412" stroke={INK} strokeWidth={5} /> : null}
      {/* oggetto in mano */}
      {prop === 'pen' ? <g transform="translate(70 -40) rotate(30)"><path d="M0,0 L10,-120 Q30,-150 22,-90 Z" fill="white" stroke={INK} strokeWidth={4} /><path d="M0,0 L-4,16" stroke={INK} strokeWidth={5} /></g> : null}
      {prop === 'flag' ? (
        <g transform="translate(66 -30)">
          <path d="M0,20 V-170" stroke="#5B3A1E" strokeWidth={8} strokeLinecap="round" />
          <rect x={0} y={-170} width={90} height={60} fill="#046A38" stroke={INK} strokeWidth={4} />
          <rect x={36} y={-170} width={54} height={60} fill="#DA291C" stroke={INK} strokeWidth={4} />
          <circle cx={36} cy={-140} r={13} fill="#FFE000" stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
      {prop === 'scroll' ? (
        <g transform="translate(70 -70) rotate(-6)">
          <rect x={-10} y={-70} width={110} height={140} rx={6} fill="#F3E3BC" stroke={INK} strokeWidth={4} />
          {[-46, -30, -14, 2, 18].map((y) => <path key={y} d={`M6,${y} H84`} stroke="#9A7B4F" strokeWidth={4} />)}
          <circle cx={70} cy={46} r={13} fill="#B3261E" stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
    </g>
  );
};

// Fumetto bianco scritto a mano (Caveat) con la codina verso chi parla.
export const Bubble: React.FC<{x: number; y: number; text: string; p: number; tail?: 'down' | 'up' | 'left' | 'right'; size?: number}> = ({x, y, text, p, tail = 'down', size = 66}) => {
  if (p <= 0.01) return null;
  const lines = text.split('\n');
  const w = Math.max(...lines.map((l) => l.length)) * size * 0.46 + 70;
  const h = lines.length * size * 1.08 + 40;
  const bx = Math.max(20 + w / 2, Math.min(W - 20 - w / 2, x));
  const tx = Math.max(-w / 2 + 40, Math.min(w / 2 - 40, x - bx));
  return (
    <g transform={`translate(${bx} ${y}) scale(${Math.max(0, p)})`} opacity={Math.min(1, p * 2)}>
      <rect x={-w / 2 + 6} y={-h / 2 + 10} width={w} height={h} rx={26} fill="black" opacity={0.25} />
      {tail === 'down' ? <path d={`M${tx - 22},${h / 2 - 4} L${tx},${h / 2 + 40} L${tx + 26},${h / 2 - 4}`} fill="white" stroke={INK} strokeWidth={6} strokeLinejoin="round" /> : null}
      {tail === 'up' ? <path d={`M${tx - 22},${-h / 2 + 4} L${tx},${-h / 2 - 40} L${tx + 26},${-h / 2 + 4}`} fill="white" stroke={INK} strokeWidth={6} strokeLinejoin="round" /> : null}
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={26} fill="white" stroke={INK} strokeWidth={6} />
      {tail === 'down' ? <rect x={tx - 20} y={h / 2 - 8} width={44} height={10} fill="white" /> : null}
      {tail === 'up' ? <rect x={tx - 20} y={-h / 2 - 2} width={44} height={10} fill="white" /> : null}
      {lines.map((l, i) => (
        <text key={i} x={0} y={(i - (lines.length - 1) / 2) * size * 1.05} textAnchor="middle" dominantBaseline="central"
          fontFamily="Caveat" fontWeight={700} fontSize={size} fill={INK}>{l}</text>
      ))}
    </g>
  );
};

// Bandiera rotonda (badge), come le spille del modello.
const Badge: React.FC<{x: number; y: number; p: number; kind: 'ES' | 'PT' | 'VA' | 'BR'}> = ({x, y, p, kind}) => {
  if (p <= 0.01) return null;
  const id = `bd${kind}`;
  return (
    <g transform={`translate(${x} ${y}) scale(${Math.max(0, p)})`}>
      <defs><clipPath id={id}><circle r={56} /></clipPath></defs>
      <circle r={66} fill="white" stroke={INK} strokeWidth={5} />
      <g clipPath={`url(#${id})`}>
        {kind === 'ES' ? <><rect x={-60} y={-60} width={120} height={120} fill="#C8102E" /><rect x={-60} y={-28} width={120} height={56} fill="#FFC400" /></> : null}
        {kind === 'PT' ? <><rect x={-60} y={-60} width={120} height={120} fill="#DA291C" /><rect x={-60} y={-60} width={48} height={120} fill="#046A38" /><circle cx={-12} cy={0} r={20} fill="#FFE000" stroke={INK} strokeWidth={3} /></> : null}
        {kind === 'VA' ? <><rect x={-60} y={-60} width={60} height={120} fill="#FFE000" /><rect x={0} y={-60} width={60} height={120} fill="white" /><path d="M14,-20 l20,34 M34,-20 l-20,34" stroke="#B8860B" strokeWidth={7} /></> : null}
        {kind === 'BR' ? <><rect x={-60} y={-60} width={120} height={120} fill="#009739" /><path d="M-48,0 L0,-34 L48,0 L0,34 Z" fill="#FEDD00" /><circle r={18} fill="#012169" /></> : null}
      </g>
    </g>
  );
};

const Caravel: React.FC<{s?: number; bob: number; sail: 'ES' | 'PT'}> = ({s = 1, bob, sail}) => (
  <g transform={`scale(${s}) rotate(${Math.sin(bob) * 4})`}>
    <path d="M-70,-6 Q0,14 76,-10 L60,30 Q0,44 -56,30 Z" fill="#8B5A2B" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <path d="M-10,-6 V-120 M34,-8 V-96" stroke="#5B3A1E" strokeWidth={6} />
    <path d="M-48,-104 Q-10,-120 28,-104 Q32,-64 26,-24 Q-10,-36 -46,-24 Q-52,-64 -48,-104 Z" fill="#FFF8EA" stroke={INK} strokeWidth={4} />
    <path d="M14,-86 Q34,-94 56,-86 Q60,-58 54,-30 Q34,-36 14,-30 Z" fill="#FFF8EA" stroke={INK} strokeWidth={4} />
    {sail === 'PT'
      ? <path d="M-10,-86 V-42 M-30,-64 H10" stroke="#C8102E" strokeWidth={10} />
      : <><rect x={-30} y={-80} width={40} height={30} fill="#C8102E" /><rect x={-30} y={-70} width={40} height={10} fill="#FFC400" /></>}
    <path d="M-10,-120 l26,8 l-26,8 Z" fill={sail === 'PT' ? '#046A38' : '#C8102E'} />
  </g>
);

// ------------------------------------------------------------------ TORDESILLAS, tutta la storia
// stage: 0 Sud America spagnolo · 1 Brasile portoghese · 2 "colpa di una riga" · 3 Colombo 1492 · 4 Portogallo arrabbiato ·
// 5 il Papa spagnolo · 6 la riga del 1493 · 7 al Portogallo resta mare · 8 Tordesillas 1494, riga a ovest, 370 leghe ·
// 9 la riga taglia una terra sconosciuta · 10 Cabral 1500, giro largo · 11 "Terra!" la costa è portoghese ·
// 12 i coloni avanzano a ovest · 13 Trattato di Madrid 1750 · 14 oggi: 200 milioni contro 10 · 15 finale (loop col primo).
const CAM: [number, number, number][] = [
  [-60, -24, 66], [-53, -13, 46], [-55, -16, 54], [-36, 32, 100], [-34, 33, 96], [-36, 32, 100], [-38, 30, 100], [-32, 30, 96],
  [-30, 26, 92], [-46, -8, 46], [-28, 8, 82], [-42, -12, 36], [-54, -12, 50], [-54, -14, 56], [-36, 14, 84], [-60, -24, 66],
];
const LINE_LON = [-46.6, -46.6, -46.6, -38, -38, -38, -38, -38, -46.6, -46.6, -46.6, -46.6, -46.6, -46.6, -46.6, -46.6];
const LINE_ON = [0, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1];
const ZONES_ON = [0, 0, 0, 0, 0, 0, 1, 1, 1, 0.6, 0.35, 0, 0, 0, 0, 0];
const SPANISH = ['Argentina', 'Bolivia', 'Cile', 'Colombia', 'Ecuador', 'Paraguay', 'Perù', 'Uruguay', 'Venezuela', 'Messico', 'Guatemala',
  'Honduras', 'El Salvador', 'Nicaragua', 'Costa Rica', 'Panama', 'Cuba', 'Repubblica Dominicana'];
const SP_ON = [1, 0.85, 0.5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.35, 0.35, 0, 1];
const IBERIA_ON = [0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0];
// Brasile: quanto è verde e fino a che longitudine (verso ovest) arriva il verde
const BR_ON = [0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1];
const BR_WEST = [-80, -80, -80, -80, -80, -80, -80, -80, -80, -80, -80, -46.6, -64, -80, -80, -80];
const TOP: (null | {v: number; suf: string; pre?: string})[] = [
  null, null, null, {v: 1492, suf: ''}, {v: 1492, suf: ''}, {v: 1493, suf: ''}, {v: 1493, suf: ''}, {v: 1493, suf: ''},
  {v: 1494, suf: ''}, {v: 1494, suf: ''}, {v: 1500, suf: ''}, {v: 1500, suf: ''}, {v: 1650, suf: ''}, {v: 1750, suf: ''}, null, null,
];

const P = {
  palos: [-6.9, 37.2], canarie: [-15.5, 28.1], sanSalvador: [-74.5, 24.0], lisbona: [-9.14, 38.7], capoVerde: [-23.6, 15.1],
  arco: [-32, -2], portoSeguro: [-39.06, -16.45], madrid: [-3.7, 40.4], roma: [12.5, 41.9], brasile: [-51, -10], portogallo: [-8.2, 39.6],
};

const routePts = (stops: number[][], n = 60) => {
  const out: number[][] = [];
  for (let i = 0; i < stops.length - 1; i++) {
    const f = geoInterpolate(stops[i] as [number, number], stops[i + 1] as [number, number]);
    for (let j = 0; j < n; j++) out.push(f(j / n));
  }
  out.push(stops[stops.length - 1]);
  return out;
};
const COLUMBUS = routePts([P.palos, P.canarie, [-45, 26], P.sanSalvador]);
const CABRAL = routePts([P.lisbona, P.canarie, P.capoVerde, [-30, 4], P.arco, [-36, -12], P.portoSeguro]);

export const Hatch: React.FC<{id: string; color: string}> = ({id, color}) => (
  <pattern id={id} width={34} height={34} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width={34} height={34} fill={color} fillOpacity={0.18} />
    <rect width={14} height={34} fill={color} fillOpacity={0.55} />
  </pattern>
);

export const TordesillasStory: React.FC<ContinuousProps> = ({keys, t0}) => {
  const feats = useFeatures();
  const c = useStageClock(keys, t0);
  const {frame, k, local, len, sp} = c;
  const st = (s: Segment) => Math.max(0, Math.min(15, s.stage ?? 0));
  const stage = st(c.cur);
  const prev = k > 0 ? st(keys[k - 1]) : -1;

  // camera: lon/lat lineari, ampiezza in scala logaritmica (lo zoom sembra costante)
  const tr = 1.25;
  const lon = c.blend((s) => CAM[st(s)][0], tr);
  const lat = c.blend((s) => CAM[st(s)][1], tr);
  const span = Math.exp(c.blend((s) => Math.log(CAM[st(s)][2]), tr)) * (1 - 0.015 * Math.sin(frame / 70));
  const cy = 660;
  const kk = W / (span * DEG);
  const proj = geoMercator().center([lon, lat]).scale(kk).translate([W / 2, cy]).clipExtent([[-60, -60], [W + 60, H + 60]]);
  const path = geoPath(proj);
  const pt = (p: number[]) => proj(p as [number, number]) || [0, 0];
  const zs = Math.max(0.55, Math.min(1.25, 56 / span)); // grandezza di facce e omini con lo zoom

  const s = kk / K0;
  const rx = W / 2 - kk * lon * DEG - (RW / 2) * s;
  const ry = cy + kk * merc(lat) - K0 * merc(RTOP) * s;

  const lineLon = c.blend((s2) => LINE_LON[st(s2)], stage === 8 ? 1.8 : 0.8, Easing.inOut(Easing.cubic));
  const lineX = pt([lineLon, 0])[0];
  const lineOn = c.blend((s2) => LINE_ON[st(s2)], 0.5);
  // la riga si disegna dall'alto quando compare (2: anticipo, 6: il Papa la traccia)
  const draw = (stage === 2 || stage === 6) && prev !== stage ? interpolate(local, [0.15, stage === 6 ? 1.6 : 1.1], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)}) : 1;
  const zones = c.blend((s2) => ZONES_ON[st(s2)], 0.6);
  const spAmt = c.blend((s2) => SP_ON[st(s2)], 0.6);
  const ibAmt = c.blend((s2) => IBERIA_ON[st(s2)], 0.6);
  const brAmt = c.blend((s2) => BR_ON[st(s2)], 0.6);
  const brWestLon = stage === 12 || stage === 13
    ? c.blend((s2) => BR_WEST[st(s2)], Math.max(1, len * 0.9), Easing.inOut(Easing.quad))
    : c.blend((s2) => BR_WEST[st(s2)], 0.9);
  const brWestX = pt([brWestLon, 0])[0];
  const hidden = stage === 9 ? sp(0.5, {damping: 18, stiffness: 70}) : prev === 9 ? interpolate(local, [0, 0.4], [1, 0], clamp) : 0;

  const show = (list: number[], delay = 0, cfg: any = {damping: 11, stiffness: 140}) =>
    list.includes(stage) ? sp(delay, cfg) : list.includes(prev) ? interpolate(local, [0, 0.3], [1, 0], clamp) : 0;
  const bob = frame / 6;

  // contatore in alto (anni che scorrono, come "500 anni fa" nel modello)
  const top = TOP[stage];
  const topPrev = prev >= 0 ? TOP[prev] : null;
  const topVal = top ? Math.round(topPrev ? interpolate(local, [0, 0.9], [topPrev.v, top.v], {...clamp, easing: Easing.out(Easing.cubic)}) : top.v) : 0;
  const topP = top ? (topPrev ? 1 : sp(0.05)) : topPrev ? interpolate(local, [0, 0.3], [1, 0], clamp) : 0;

  const brC = pt([c.blend((s2) => (st(s2) === 11 || st(s2) === 9 ? -41.5 : P.brasile[0]), 0.9), c.blend((s2) => (st(s2) === 11 || st(s2) === 9 ? -8 : P.brasile[1]), 0.9)]);
  const ptC = pt(P.portogallo);
  const esC = pt(P.madrid);

  if (!feats) return <AbsoluteFill style={{backgroundColor: '#1F5F8F'}} />;
  const byName = (n: string) => feats.find((f) => f.properties.n === n);
  const brasile = byName('Brasile');

  // rotte (Colombo 3, Cabral 10-11)
  const routeD = (pts: number[][], p: number) => {
    const n = Math.max(2, Math.round(pts.length * p));
    return pts.slice(0, n).map((q, i) => { const [x, y] = pt(q); return `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`; }).join(' ');
  };
  const colP = stage === 3 ? interpolate(local, [0.2, len * 0.95], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)}) : stage > 3 && stage < 6 ? 1 : 0;
  const colOp = c.blend((s2) => ([3, 4].includes(st(s2)) ? 1 : 0), 0.5);
  const cabP = stage === 10 ? interpolate(local, [0.1, len * 1.05], [0, 0.93], {...clamp, easing: Easing.inOut(Easing.sin)}) : stage === 11 ? interpolate(local, [0, 0.8], [0.93, 1], clamp) : 0;
  const cabOp = c.blend((s2) => ([10, 11].includes(st(s2)) ? 1 : 0), 0.5);
  const shipAt = (pts: number[][], p: number) => {
    const i = Math.min(pts.length - 1, Math.max(0, Math.round((pts.length - 1) * p)));
    const j = Math.min(pts.length - 1, i + 1);
    const a = pt(pts[i]), b = pt(pts[j]);
    return {x: a[0], y: a[1], flip: b[0] < a[0]};
  };

  // 370 leghe: freccia da Capo Verde alla riga
  const legP = stage === 8 ? interpolate(local, [0.8, 2.0], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)}) : prev === 8 ? interpolate(local, [0, 0.3], [1, 0], clamp) : 0;
  const cv = pt(P.capoVerde);

  // 14: popolazione
  const popP = show([14], 0.5);
  const popBR = Math.round(interpolate(local, [0.5, 2.2], [0, 213], {...clamp, easing: Easing.out(Easing.cubic)}));

  // facce del Brasile secondo la tappa
  const brMood: Mood = stage === 2 ? 'shock' : stage === 9 ? 'shock' : stage === 11 ? 'shock' : stage === 13 ? 'sly' : 'happy';
  const brLook = stage === 2 || stage === 9 ? 1 : 0;
  const brFace = Math.max(show([1, 2, 11, 12, 13, 14, 15], 0.15), stage === 9 ? hidden : 0);
  const blink = frame % 90 < 4;

  return (
    <AbsoluteFill style={{backgroundColor: '#1F5F8F', overflow: 'hidden'}}>
      <Img src={staticFile('relief.jpg')} style={{position: 'absolute', left: 0, top: 0, width: RW, height: RH, maxWidth: 'none',
        transformOrigin: '0 0', transform: `translate(${rx}px, ${ry}px) scale(${s})`, filter: 'saturate(1.15) brightness(1.02)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 38%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.5) 100%)'}} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <filter id="tdShadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="10" floodColor="#000" floodOpacity="0.55" /></filter>
          <filter id="tdGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
          <Hatch id="tdES" color="#E0352B" />
          <Hatch id="tdPT" color="#1FB24A" />
          <clipPath id="tdBrClip"><rect x={brWestX} y={-100} width={W + 200 - Math.min(W, brWestX)} height={H + 200} /></clipPath>
          <clipPath id="tdEast"><rect x={lineX} y={-100} width={Math.max(0, W + 200 - lineX)} height={H + 200} /></clipPath>
        </defs>

        {/* confini di tutti i paesi: linee bianche sottili */}
        {feats.map((f, i) => <path key={`b${i}`} d={path(f) || ''} fill="none" stroke="white" strokeOpacity={0.45} strokeWidth={1.8} strokeLinejoin="round" />)}

        {/* metà del mondo assegnate: tratteggio rosso a ovest, verde a est */}
        {zones > 0.01 ? (
          <g opacity={zones}>
            <rect x={-100} y={-100} width={Math.max(0, lineX + 100)} height={H + 200} fill="url(#tdES)" />
            <rect x={lineX} y={-100} width={Math.max(0, W + 100 - lineX)} height={H + 200} fill="url(#tdPT)" />
          </g>
        ) : null}

        {/* America spagnola */}
        {spAmt > 0.01 ? (
          <g filter="url(#tdShadow)">
            {SPANISH.map((n) => { const f = byName(n); return f ? <path key={n} d={path(f) || ''} fill="#E0352B" fillOpacity={0.88 * spAmt} stroke="white" strokeOpacity={spAmt} strokeWidth={3} strokeLinejoin="round" /> : null; })}
          </g>
        ) : null}
        {/* Spagna e Portogallo in Europa */}
        {ibAmt > 0.01 ? (
          <g filter="url(#tdShadow)">
            {(['Spagna', 'Portogallo'] as const).map((n) => { const f = byName(n); return f ? <path key={n} d={path(f) || ''} fill={n === 'Spagna' ? '#E0352B' : '#1FB24A'} fillOpacity={0.92 * ibAmt} stroke="white" strokeOpacity={ibAmt} strokeWidth={4} strokeLinejoin="round" /> : null; })}
          </g>
        ) : null}

        {/* Brasile: sagoma nascosta (9) e verde che avanza (11-12) */}
        {brasile && hidden > 0.01 ? (
          <g clipPath="url(#tdEast)" opacity={hidden}>
            <path d={path(brasile) || ''} fill="#FFFFFF" fillOpacity={0.22} stroke="white" strokeWidth={5} strokeDasharray="16 12" strokeDashoffset={-frame * 1.5} />
          </g>
        ) : null}
        {brasile && brAmt > 0.01 ? (
          <g filter="url(#tdShadow)" clipPath="url(#tdBrClip)">
            <path d={path(brasile) || ''} fill="#22C24F" fillOpacity={0.92 * brAmt} stroke="white" strokeOpacity={brAmt} strokeWidth={5} strokeLinejoin="round" />
          </g>
        ) : null}
        {brasile && brAmt > 0.01 && (stage === 12 || stage === 13) ? (
          // bordo luminoso del fronte che avanza
          <g clipPath="url(#tdBrClip)" opacity={0.9}><path d={path(brasile) || ''} fill="none" stroke="#C9FFD5" strokeWidth={10} filter="url(#tdGlow)" opacity={0.5} /></g>
        ) : null}

        {/* rotta di Colombo */}
        {colOp > 0.01 ? (
          <g opacity={colOp}>
            <path d={routeD(COLUMBUS, colP)} fill="none" stroke="#FFE27A" strokeWidth={8} strokeLinecap="round" strokeDasharray="2 18" filter="url(#tdGlow)" />
          </g>
        ) : null}
        {/* rotta di Cabral */}
        {cabOp > 0.01 ? (
          <g opacity={cabOp}>
            <path d={routeD(CABRAL, Math.max(0.02, cabP))} fill="none" stroke="#FFE27A" strokeWidth={8} strokeLinecap="round" filter="url(#tdGlow)" />
          </g>
        ) : null}

        {/* la riga */}
        {lineOn > 0.01 ? (
          <g opacity={lineOn}>
            <line x1={lineX} y1={-20} x2={lineX} y2={-20 + (H * 0.66 + 20) * draw} stroke="#FFF3B0" strokeWidth={12} strokeLinecap="round" filter="url(#tdGlow)" />
            <line x1={lineX} y1={-20} x2={lineX} y2={-20 + (H * 0.66 + 20) * draw} stroke="white" strokeWidth={5} strokeLinecap="round" />
          </g>
        ) : null}
        {/* 370 leghe */}
        {legP > 0.01 ? (
          <g opacity={Math.min(1, legP * 2)}>
            <circle cx={cv[0]} cy={cv[1]} r={12} fill="#FFE27A" stroke={INK} strokeWidth={4} />
            <line x1={cv[0]} y1={cv[1]} x2={cv[0] + (lineX - cv[0]) * legP} y2={cv[1]} stroke="#FFE27A" strokeWidth={8} strokeDasharray="20 12" strokeDashoffset={-frame * 2} />
            <path d={`M${cv[0] + (lineX - cv[0]) * legP},${cv[1]} l26,-18 v36 Z`} fill="#FFE27A" />
            <text x={(cv[0] + lineX) / 2} y={cv[1] - 34} textAnchor="middle" fontFamily="Anton" fontSize={64} fill="white" stroke={INK} strokeWidth={9} paintOrder="stroke">
              {Math.round(370 * legP)} LEGHE
            </text>
            <text x={cv[0] + 20} y={cv[1] + 58} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={50} fill="white" stroke={INK} strokeWidth={7} paintOrder="stroke">Capo Verde</text>
          </g>
        ) : null}
      </svg>

      {/* etichetta scritta a mano della riga, con freccia (come "Gottardo" nel modello) */}
      <svg width={W} height={H} style={{position: 'absolute'}}>
        {(() => {
          const lab = stage >= 8 ? 'Tordesillas' : 'la riga del Papa';
          const p = show([6, 7, 8, 9], 0.9);
          if (p < 0.01 || lineOn < 0.01) return null;
          const lx = Math.min(W - 230, Math.max(230, lineX + 210)), ly = 400;
          return (
            <g opacity={Math.min(1, p * 1.5)} transform={`translate(${lx} ${ly}) scale(${0.7 + 0.3 * p}) translate(${-lx} ${-ly})`}>
              <text x={lx} y={ly} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={70} fill="white" stroke={INK} strokeWidth={8} paintOrder="stroke">{lab}</text>
              <path d={`M${lx - 120},${ly + 24} Q${lineX + 40},${ly + 40} ${lineX + 14},${ly + 110}`} fill="none" stroke="white" strokeWidth={6} strokeLinecap="round" />
              <path d={`M${lineX + 14},${ly + 110} l-4,-30 M${lineX + 14},${ly + 110} l24,-18`} stroke="white" strokeWidth={6} strokeLinecap="round" />
            </g>
          );
        })()}

        {/* (0) «¡Hola!» dai paesi spagnoli */}
        {[['Argentina', [-64, -35], 0.3], ['Colombia', [-73, 4], 0.75], ['Perù', [-75, -10], 1.2]].map(([n, p, d], i) => {
          const q = show([0], d as number);
          const [x, y] = pt(p as number[]);
          return <Bubble key={n as string} x={x} y={y - 70} text="¡Hola!" p={q} size={58} />;
        })}

        {/* faccia del Brasile */}
        {brFace > 0.01 ? (
          <g transform={`translate(${brC[0]} ${brC[1]}) scale(${zs * Math.max(0, brFace) * (stage === 14 ? 1.25 : 1)})`}>
            <Face mood={brMood} look={brLook} blink={blink && brMood !== 'happy'} s={1.25} />
          </g>
        ) : null}
        <Bubble x={brC[0] + 40} y={brC[1] - 150 * zs} text="Olá!" p={show([1, 14], 0.5)} />
        {stage === 9 ? (
          <text x={brC[0] + 190} y={brC[1] + 20} textAnchor="middle" fontFamily="Anton" fontSize={170 * zs} fill="white" stroke={INK} strokeWidth={10} paintOrder="stroke"
            opacity={hidden} transform={`rotate(${Math.sin(frame / 8) * 6} ${brC[0] + 120} ${brC[1]})`}>?</text>
        ) : null}

        {/* (3) caravella di Colombo */}
        {stage === 3 || (prev === 3 && local < 0.4) ? (() => {
          const sh = shipAt(COLUMBUS, colP);
          return <g transform={`translate(${sh.x} ${sh.y - 30})`} opacity={colOp}><Caravel s={0.75} bob={bob} sail="ES" /></g>;
        })() : null}
        {stage === 3 ? (() => {
          const [x, y] = pt(P.sanSalvador);
          const q = interpolate(local, [len * 0.85, len * 0.95], [0, 1], clamp);
          return <Bubble x={x + 40} y={y - 190} text="America!" p={q} size={56} />;
        })() : null}

        {/* (10-11) flotta di Cabral */}
        {cabOp > 0.01 ? (() => {
          const sh = shipAt(CABRAL, cabP);
          return <g transform={`translate(${sh.x} ${sh.y - 30})`} opacity={cabOp}><Caravel s={0.8} bob={bob} sail="PT" /></g>;
        })() : null}
        {(() => {
          const [x, y] = pt(P.portoSeguro);
          const fp = show([11, 12], 0.6, {damping: 9, stiffness: 160});
          return fp > 0.01 ? (
            <g transform={`translate(${x + 30} ${y + 20}) scale(${0.55 * zs * Math.max(0, fp)})`}>
              <Chibi kind="navigatore" mood="happy" bob={bob * 0.5} prop="flag" />
            </g>
          ) : null;
        })()}
        {(() => { const [x, y] = pt(P.portoSeguro); return <Bubble x={x - 60} y={y - 220 * zs} text="Terra!" p={show([11], 0.9)} />; })()}

        {/* (12) coloni che camminano verso ovest */}
        {[0, 1, 2].map((i) => {
          const q = show([12], 0.2 + i * 0.25);
          if (q < 0.01) return null;
          const walk = interpolate(local, [0.2, len], [0, 1], clamp);
          const lo = -44 - 18 * walk - i * 3, la = -8 - i * 5.5;
          const [x, y] = pt([lo, la]);
          return <g key={i} transform={`translate(${x} ${y}) scale(${0.42 * zs * Math.max(0, q)})`}><Chibi kind="colono" mood="happy" bob={bob + i} flip prop={i === 0 ? 'flag' : 'none'} /></g>;
        })}

        {/* (3-8, 13) i re */}
        {(() => {
          const pPT = show([4, 5, 6, 7, 8], 0.15, {damping: 9, stiffness: 150});
          const pES = show([3, 4, 5, 6, 7, 8], 0.35, {damping: 9, stiffness: 150});
          const moodPT: Mood = stage === 4 || stage === 7 ? 'angry' : stage === 8 ? 'happy' : 'calm';
          const moodES: Mood = stage === 4 || stage === 7 ? 'sly' : stage === 3 ? 'happy' : 'calm';
          return (
            <>
              {pES > 0.01 ? <g transform={`translate(${Math.min(W - 90, esC[0] + 30)} ${esC[1] + 230}) scale(${0.78 * Math.max(0, pES)})`}><Chibi kind="reES" mood={moodES === 'sly' ? 'happy' : moodES} bob={bob * 0.7} flip /></g> : null}
              {pPT > 0.01 ? <g transform={`translate(${ptC[0] - 170} ${ptC[1] + 200}) scale(${0.78 * Math.max(0, pPT)})`}><Chibi kind="rePT" mood={moodPT} bob={bob * 0.8 + 1} /></g> : null}
            </>
          );
        })()}
        <Bubble x={ptC[0] - 230} y={ptC[1] - 110} text={'Quelle terre\nsono nostre!'} p={show([4], 0.4)} size={58} />
        <Bubble x={ptC[0] - 230} y={ptC[1] - 110} text={'Solo mare?!'} p={show([7], 0.5)} size={62} />
        <Bubble x={ptC[0] - 230} y={ptC[1] - 110} text={'Così va meglio.'} p={show([8], 2.2)} size={58} />

        {/* (13) la Spagna firma */}
        {(() => {
          const q = show([13], 0.2, {damping: 10, stiffness: 140});
          if (q < 0.01) return null;
          const [x, y] = pt([-70, -22]);
          return (
            <g>
              <g transform={`translate(${x} ${y + 120}) scale(${0.62 * Math.max(0, q)})`}><Chibi kind="reES" mood="sad" bob={bob * 0.4} prop="scroll" /></g>
              <Bubble x={x + 10} y={y - 120} text={'E va bene...'} p={show([13], 0.9)} size={60} />
            </g>
          );
        })()}

        {/* (5-6) il Papa, spagnolo, traccia la riga */}
        {(() => {
          const q = show([5, 6], 0.1, {damping: 9, stiffness: 140});
          if (q < 0.01) return null;
          const x = stage === 6 ? Math.max(150, lineX - 190) : 440;
          const y = stage === 6 ? 640 : 700;
          return (
            <g>
              <g transform={`translate(${x} ${y}) scale(${0.85 * Math.max(0, q)})`}><Chibi kind="papa" mood="calm" bob={bob * 0.5} prop={stage === 6 ? 'pen' : 'none'} /></g>
              <Badge x={x + 120} y={y - 260} p={show([5], 0.8, {damping: 8, stiffness: 180})} kind="ES" />
            </g>
          );
        })()}

        {/* (7) onde nell'oceano rimasto al Portogallo */}
        {show([7], 0.3) > 0.01 ? Array.from({length: 9}).map((_, i) => {
          const x = lineX + 60 + ((W - lineX - 120) * rnd(i, 2.3));
          const y = 420 + 560 * rnd(i, 5.1);
          return <path key={i} d={`M${x - 40},${y} q20,-18 40,0 t40,0`} fill="none" stroke="white" strokeWidth={6} strokeLinecap="round"
            opacity={show([7], 0.3 + i * 0.06) * (0.6 + 0.4 * Math.sin(frame / 7 + i))} transform={`translate(${Math.sin(frame / 15 + i) * 10} 0)`} />;
        }) : null}

        {/* (14) oggi: 213 milioni contro 10 */}
        {popP > 0.01 ? (
          <g opacity={Math.min(1, popP * 1.5)}>
            {(() => {
              const [px, py] = pt(P.portogallo);
              return (
                <g>
                  <g transform={`translate(${px} ${py})`}><Face mood="shock" s={0.35} /></g>
                  <g transform={`translate(${Math.max(170, px - 60)} ${py + 120})`}>
                    <rect x={-140} y={-46} width={280} height={92} rx={46} fill="#14110F" stroke="#1FB24A" strokeWidth={6} />
                    <text x={0} y={4} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={56} fill="white">10 MILIONI</text>
                  </g>
                </g>
              );
            })()}
            <g transform={`translate(${brC[0]} ${brC[1] + 190})`}>
              <rect x={-200} y={-56} width={400} height={112} rx={56} fill="#14110F" stroke="#FEDD00" strokeWidth={7} />
              <text x={0} y={4} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={68} fill="white">{popBR} MILIONI</text>
            </g>
            <Badge x={brC[0] + 230} y={brC[1] - 60} p={show([14], 1.0, {damping: 8, stiffness: 180})} kind="BR" />
            <Badge x={Math.max(80, pt(P.portogallo)[0] - 150)} y={pt(P.portogallo)[1] + 30} p={show([14], 0.8, {damping: 8, stiffness: 180})} kind="PT" />
          </g>
        ) : null}

        {/* badge in alto a destra, come nel modello */}
        <Badge x={W - 110} y={330} p={show([1, 2], 0.6, {damping: 8, stiffness: 180})} kind="PT" />
        <Badge x={W - 110} y={330} p={show([0], 0.9, {damping: 8, stiffness: 180})} kind="ES" />
        <Badge x={W - 110} y={330} p={show([10, 11], 0.4, {damping: 8, stiffness: 180})} kind="PT" />
      </svg>

      {/* (2, 15) cartello "LINGUA" come il cartello del modello */}
      {(() => {
        const q = show([2], 0.1, {damping: 10, stiffness: 150});
        if (q < 0.01) return null;
        return (
          <div style={{position: 'absolute', left: Math.min(W - 330, Math.max(30, brC[0] - 160)), top: Math.max(120, brC[1] - 420 * zs), transform: `scale(${q})`, transformOrigin: '50% 100%',
            background: '#1E4FA3', border: `6px solid ${INK}`, borderRadius: 16, padding: '12px 26px', boxShadow: '0 14px 30px rgba(0,0,0,0.5)', textAlign: 'center'}}>
            <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 26, color: '#CFE0FF', letterSpacing: 3}}>LINGUA UFFICIALE</div>
            <div style={{fontFamily: 'Anton', fontSize: 64, color: 'white', letterSpacing: 2}}>PORTOGHESE</div>
          </div>
        );
      })()}

      {/* contatore in alto */}
      {topP > 0.01 && top ? (
        <div style={{position: 'absolute', top: 120, left: 0, right: 0, textAlign: 'center', transform: `scale(${0.6 + 0.4 * Math.min(1, topP)})`, opacity: Math.min(1, topP * 1.5)}}>
          <span style={{fontFamily: 'Anton', fontSize: 120, color: '#FFE54C', WebkitTextStroke: '12px #24160E', paintOrder: 'stroke fill', letterSpacing: 3, textShadow: '0 10px 24px rgba(0,0,0,0.5)'}}>
            {top.pre ?? topVal}
          </span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// Animazione continua "OMINI" (Gio 15/12: "voglio tutte le storie così"). Motore GENERICO guidato dal copione:
// il copione ha un blocco "omini" con i personaggi e una lista di tappe; ogni scena usa {"tipo": "omini", "valore": N}.
// Un solo mondo: rilievo vero + confini, camera che vola, paesi colorati con una faccia che reagisce, omini cartoon con
// fumetti scritti a mano, righe/rotte/frecce che si disegnano, anni che scorrono in alto, numeri che contano, cartelli.
// Nato dalla storia di Tordesillas (Geo.tsx), ma qui niente è scritto per una storia sola: tutto viene dal copione.
// Formato completo: docs/omini.md
import React, {useEffect, useMemo, useState} from 'react';
import {geoMercator, geoPath, geoInterpolate, geoBounds} from 'd3-geo';
import {AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, staticFile} from 'remotion';
import type {Segment} from './Short';
import {useStageClock} from './Continuo';
import type {ContinuousProps} from './Continuo';
import {Bubble, Face, Hatch, INK, SKIN} from './Geo';
import {Sfondo} from './Scenari';
import {Persona, posaC, manoDavanti} from './Persone';
import type {SfondoSpec} from './Scenari';
import type {Mood} from './Geo';

const W = 1080, H = 1920;
const DEG = Math.PI / 180;
const CY = 700; // centro della mappa sullo schermo (i sottotitoli stanno sotto, da y 1250)
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const RW = 6000, RH = 3409, RTOP = 78, K0 = RW / (2 * Math.PI);
const merc = (latDeg: number) => Math.log(Math.tan(Math.PI / 4 + (Math.max(-85, Math.min(85, latDeg)) * DEG) / 2));
const rnd = (i: number, s = 1) => (((Math.sin(i * 12.9898 * s + 78.233) * 43758.5453) % 1) + 1) % 1;

type LL = [number, number];
type Where = {dove?: LL; schermo?: [number, number]};
type PaeseSpec = string | {colore?: string; faccia?: Mood; dove?: LL; fumetto?: string; taglio?: [number, number, number, number]; nome?: string; scala?: number};
type OminoSpec = Where & {azione?: string; azione_da?: number; chi: string; umore?: Mood; fumetto?: string; ritardo?: number; oggetto?: string; verso?: LL; verso_schermo?: [number, number]; scala?: number; gira?: boolean};
type LineaSpec = {id?: string; punti: LL[]; tipo?: 'rotta' | 'freccia' | 'riga' | 'confine'; colore?: string; nave?: string; etichetta?: string};
type OggettoSpec = Where & {id?: string; tipo: string; testo?: string; sopra?: string; colori?: string[]; scala?: number; ritardo?: number};
type Tappa = {
  camera?: [number, number, number];
  anno?: number | string | null;
  paesi?: Record<string, PaeseSpec>;
  omini?: OminoSpec[];
  fumetti?: (Where & {testo: string; ritardo?: number})[];
  linee?: LineaSpec[];
  zone?: {lon: number; ovest?: string; est?: string} | null;
  etichette?: (Where & {testo: string; ritardo?: number})[];
  numeri?: (Where & {id?: string; a: number; da?: number; testo?: string; colore?: string; ritardo?: number})[];
  cartello?: (Where & {sopra?: string; testo: string; colore?: string}) | null;
  oggetti?: OggettoSpec[];
  sfondo?: SfondoSpec | null; // scena disegnata al posto della mappa (Scenari.tsx)
};
type CastSpec = Record<string, {cappello?: string; tipo?: string; colori?: string[]; pelle?: string; barba?: boolean; baffi?: boolean; capelli?: string; nome?: string; bandana?: string}>;

// ------------------------------------------------------------------ paesi (caricati una volta, filtrati sulla zona del video)
type Feature = {type: 'Feature'; properties: {n: string; lx: number; ly: number}; geometry: any};
let cache: Promise<Feature[]> | null = null;
const useFeatures = (box: [number, number, number, number]) => {
  const [data, setData] = useState<Feature[] | null>(null);
  const [handle] = useState(() => delayRender('omini-countries'));
  useEffect(() => {
    if (!cache) cache = fetch(staticFile('countries.json')).then((r) => r.json()).then((j) => j.features);
    cache.then((f) => {
      const keep = f.filter((x: Feature) => {
        try {
          const [[w, s], [e, n]] = geoBounds(x as any);
          if (e < w) return true; // attraversa la linea del cambio di data (Russia, Fiji...)
          return e > box[0] && w < box[2] && n > box[1] && s < box[3];
        } catch { return false; }
      });
      setData(keep); continueRender(handle);
    }).catch(() => continueRender(handle));
  }, [handle]);
  return data;
};

// ------------------------------------------------------------------ omino generico
// tipo: re, regina, papa, imperatore, zar, soldato, navigatore, esploratore, contadino, colono, scienziato, mercante,
// monaco, cercatore, faraone, samurai, generico, donna. colori = [veste, dettaglio].
const DEFAULT_COLORS: Record<string, [string, string]> = {
  re: ['#B3261E', '#F5C518'], regina: ['#6A2C91', '#F5C518'], papa: ['#FAFAF5', '#E8C14A'], imperatore: ['#1F3A93', '#E8C14A'],
  zar: ['#7A1F1F', '#E8C14A'], soldato: ['#2F4F2F', '#C9A44C'], navigatore: ['#1F3A68', '#C9A44C'], esploratore: ['#8A6D3B', '#5B3A1E'],
  contadino: ['#7A4E2D', '#D9B77E'], colono: ['#7A4E2D', '#D9B77E'], scienziato: ['#F2F2F2', '#3B5BA9'], mercante: ['#2B2B2B', '#B08D57'],
  monaco: ['#6B4A2B', '#3E2A17'], cercatore: ['#4A6FA5', '#8B5A2B'], faraone: ['#F1E3B0', '#1F5FA8'], samurai: ['#3A3A6A', '#B3261E'],
  romano: ['#F4F1EA', '#B3261E'], generico: ['#3B6EA5', '#F2C14E'], donna: ['#C2185B', '#F8BBD0'],
  // Gio 15/12 notte: storie di crimine vero (18:30) e storie buffe di oggi (21:00)
  mafioso: ['#2B2B30', '#B3261E'], poliziotto: ['#1F2F5A', '#E8C14A'], giudice: ['#161616', '#E8C14A'], politico: ['#34405A', '#B3261E'],
  detective: ['#B08D57', '#5B3A1E'], carcerato: ['#F2F2F2', '#1A1A1A'], ragazzo: ['#5E8C31', '#F2F2F2'], giornalista: ['#6D4C8D', '#F2C14E'],
  // Gio 16/12: crimine di oggi (hacker, cripto) e storie da tutta la storia della Terra (preistoria)
  hacker: ['#2A2D34', '#39FF88'], cavernicolo: ['#C98B3E', '#5B3A1E'],
};
const SUIT = new Set(['mafioso', 'politico', 'detective', 'giornalista']);
const PANTS: Record<string, string> = {hacker: '#22252B', mafioso: '#1E1E22', politico: '#283247', poliziotto: '#16223F', detective: '#4A3A28', ragazzo: '#2F3E5C', giornalista: '#3A3A3A'};

// ------------------------------------------------------------------ AZIONI (Gio 18/12: "una vera animazione 2D", azioni vere)
// pugno, colpito, cade, a_terra, corre, scappa, braccia_su, esulta, indica, spinge, parla, lancia, ammanettato, conta_soldi.
// t = secondi dall'inizio della tappa, r = quando parte l'azione. Gli stessi tempi stanno in clipping/sfx.py (_azioni).
export const COLPI = (r: number, len: number) => { const out: number[] = []; for (let k = 0; k < 5; k++) { const h = r + 0.35 + k * 0.62; if (h < len - 0.15) out.push(h); } return out; };
type Posa = {la: number; ra: number; le: number; re: number; lean: number; dx: number; dy: number; walk: number; fx?: string; fxP?: number};
const ease = (x: number) => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3);
const posa = (az: string | undefined, t: number, r: number, len: number): Posa => {
  const P: Posa = {la: 16, ra: 16, le: 1, re: 1, lean: 0, dx: 0, dy: 0, walk: 0};
  if (!az || t < r - 0.05) return P;
  const u = t - r;
  const hits = COLPI(r, len);
  const last = hits.filter((h) => h <= t + 0.12).pop();
  switch (az) {
    case 'pugno': {
      const h = hits.find((x) => t >= x - 0.18 && t < x + 0.44);
      const e = h === undefined ? 0 : t < h ? ease((t - (h - 0.18)) / 0.18) : Math.max(0, 1 - (t - h - 0.08) / 0.36);
      return {...P, la: 140, le: 0.8, ra: 16 + 100 * e, re: 1 + 0.6 * e, lean: 9 * e, dx: 26 * e, fx: h !== undefined && t >= h ? 'pow' : undefined, fxP: h !== undefined ? (t - h) / 0.35 : 0};
    }
    case 'colpito': {
      const q = last !== undefined && t >= last + 0.0 ? Math.exp(-(t - last) * 7) : 0;
      return {...P, la: 40 + 50 * q, ra: 40 + 50 * q, lean: -15 * q, dx: -34 * q, fx: last !== undefined ? 'stelle' : undefined, fxP: u};
    }
    case 'cade': {
      const f = ease((u - 0.15) / 0.45);
      return {...P, la: 16 + 100 * f, ra: 16 + 120 * f, lean: -86 * f, dy: 0, fx: f > 0.95 ? 'polvere' : undefined, fxP: u - 0.6};
    }
    case 'a_terra': return {...P, la: 100, ra: 130, lean: -86, fx: 'stelle', fxP: u};
    case 'corre': case 'scappa': {
      const sw = Math.sin(t * 16);
      return {...P, la: 16 + 50 * sw, ra: 16 - 50 * sw, lean: 10, walk: 1, dy: -Math.abs(Math.sin(t * 16)) * 14, fx: 'velocita', fxP: u};
    }
    case 'braccia_su': { const f = ease(u / 0.3); return {...P, la: 16 + 150 * f, ra: 16 + 150 * f, re: 1.1, le: 1.1}; }
    case 'esulta': { const f = ease(u / 0.25); const j = Math.abs(Math.sin(u * 7)); return {...P, la: 16 + 140 * f + 10 * Math.sin(u * 14), ra: 16 + 140 * f - 10 * Math.sin(u * 14), dy: -j * 34 * f}; }
    case 'indica': { const f = ease(u / 0.3); return {...P, ra: 16 + 76 * f, re: 1 + 0.4 * f}; }
    case 'spinge': {
      const h = hits[0] ?? r + 0.35; const e = t < h ? ease((t - h + 0.25) / 0.25) : Math.max(0.6, 1 - (t - h) / 0.8);
      return {...P, la: 16 + 74 * e, ra: 16 + 74 * e, le: 1 + 0.4 * e, re: 1 + 0.4 * e, lean: 12 * e, dx: 30 * e};
    }
    case 'parla': return {...P, ra: 50 + 30 * Math.sin(u * 7), re: 1.05, la: 30 + 12 * Math.sin(u * 5 + 1)};
    case 'lancia': { const f = ease((u - 0.1) / 0.25), g = ease((u - 0.45) / 0.15); return {...P, ra: 16 + 160 * f - 100 * g, re: 1.2, lean: -6 * f + 14 * g}; }
    case 'ammanettato': return {...P, la: -8, ra: -8, le: 0.9, re: 0.9, lean: 4};
    case 'conta_soldi': return {...P, la: 60, ra: 60 + 18 * Math.sin(u * 12), le: 0.85, re: 0.85};
    default: return P;
  }
};

const Braccio: React.FC<{side: number; ang: number; ext: number; robe: string; pelle: string}> = ({side, ang, ext, robe, pelle}) => {
  const sx = side * 48, sy = -98, L = 66 * ext;
  const a = (ang * Math.PI) / 180;
  const hx = sx + side * Math.sin(a) * L, hy = sy + Math.cos(a) * L;
  const ex = sx + side * Math.sin(a * 0.85) * L * 0.5 + side * 6, ey = sy + Math.cos(a * 0.85) * L * 0.5;
  const d = `M${sx},${sy} Q${ex},${ey} ${hx},${hy}`;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={36} strokeLinecap="round" />
      <path d={d} fill="none" stroke={robe} strokeWidth={26} strokeLinecap="round" />
      <circle cx={hx} cy={hy} r={13} fill={pelle} stroke={INK} strokeWidth={4} />
    </g>
  );
};

const Effetto: React.FC<{fx?: string; p: number; frame: number; hand: [number, number]}> = ({fx, p, frame, hand}) => {
  if (!fx) return null;
  if (fx === 'pow' && p >= 0 && p < 1) {
    const sc = 0.6 + 0.6 * ease(p * 2.5);
    return (
      <g transform={`translate(${hand[0] + 40} ${hand[1] - 10}) scale(${sc}) rotate(${-10 + p * 20})`} opacity={1 - Math.max(0, p - 0.6) / 0.4}>
        <path d="M0,-70 L18,-28 L66,-40 L34,-4 L72,30 L22,24 L8,70 L-10,28 L-60,46 L-30,4 L-70,-30 L-18,-24 Z" fill="#FFE14D" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <text x={0} y={8} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={44} fill="#D62828">POW!</text>
      </g>
    );
  }
  if (fx === 'stelle') return (
    <g>{[0, 1, 2].map((i) => { const a = frame / 8 + (i * Math.PI * 2) / 3; return <path key={i} transform={`translate(${Math.cos(a) * 70} ${-250 + Math.sin(a) * 18}) scale(0.9)`} d="M0,-16 L5,-5 L16,-4 L7,4 L10,16 L0,9 L-10,16 L-7,4 L-16,-4 L-5,-5 Z" fill="#FFE14D" stroke={INK} strokeWidth={3} />; })}</g>
  );
  if (fx === 'polvere' && p < 1.2) return (
    <g opacity={Math.max(0, 1 - p / 1.2)}>{[-1, 1].map((sd) => [0, 1, 2].map((i) => <circle key={`${sd}${i}`} cx={sd * (60 + p * 120 + i * 30)} cy={-10 - i * 14 - p * 20} r={18 + p * 20 - i * 4} fill="#D8CFC2" stroke={INK} strokeWidth={3} />))}</g>
  );
  if (fx === 'velocita') return (
    <g opacity={0.8}>{[0, 1, 2, 3].map((i) => { const o = (frame * 9 + i * 37) % 120; return <path key={i} d={`M${-90 - o},${-200 + i * 50} h${-70 + i * 8}`} stroke="white" strokeWidth={8} strokeLinecap="round" />; })}</g>
  );
  return null;
};

const Omino: React.FC<{azione?: string; azT?: number; azR?: number; azLen?: number; frame?: number; bandana?: string; tipo?: string; colori?: string[]; pelle?: string; barba?: boolean; baffi?: boolean; capelli?: string; mood?: Mood; bob?: number; flip?: boolean; prop?: string; propColors?: string[]; walk?: boolean}> = (
  {tipo = 'generico', colori, pelle = SKIN, barba, baffi, capelli = '#3B2412', mood = 'calm', bob = 0, flip, prop, walk: walk0, bandana, azione, azT = 0, azR = 0.3, azLen = 3, frame = 0}) => {
  const ps = posa(azione, azT, azR, azLen);
  const walk = walk0 || ps.walk > 0;
  if (ps.walk) bob = azT * 8;
  const [robe, det] = [colori?.[0] || (DEFAULT_COLORS[tipo] || DEFAULT_COLORS.generico)[0], colori?.[1] || (DEFAULT_COLORS[tipo] || DEFAULT_COLORS.generico)[1]];
  const royal = tipo === 're' || tipo === 'regina' || tipo === 'zar' || tipo === 'imperatore';
  const longHair = tipo === 'regina' || tipo === 'donna';
  const hair = tipo === 'scienziato' || tipo === 'giudice' ? '#E3E3E3' : capelli;
  const step = walk ? Math.sin(bob * 2) * 16 : 0; // piedi che camminano (omini più vivi, Gio 15/12)
  const shoe = PANTS[tipo] ? '#1A1A1A' : '#3B2412';
  return (
    <g transform={`translate(0 ${-Math.abs(Math.sin(bob)) * 10}) scale(${flip ? -1 : 1} 1)`}>
    {ps.fx === 'velocita' ? <Effetto fx={ps.fx} p={ps.fxP || 0} frame={frame} hand={[0, 0]} /> : null}
    {ps.fx === 'polvere' ? <Effetto fx={ps.fx} p={ps.fxP || 0} frame={frame} hand={[0, 0]} /> : null}
    <g transform={`translate(${ps.dx} ${ps.dy}) rotate(${ps.lean})`}>
      <ellipse cx={0} cy={8} rx={74} ry={14} fill="black" opacity={0.3} />
      {/* piedi e gambe */}
      {[-1, 1].map((side) => (
        <g key={side} transform={`translate(${side * 24 + side * step} ${walk ? -Math.max(0, side * Math.sin(bob * 2)) * 8 : 0})`}>
          {PANTS[tipo] ? <rect x={-13} y={-22} width={26} height={24} fill={PANTS[tipo]} stroke={INK} strokeWidth={4} /> : null}
          <path d={`M${-18},2 Q-20,-12 0,-12 Q${side * 26 + 4},-12 ${side * 28 + 2},2 Z`} fill={shoe} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
          <path d={`M-6,-8 Q${side * 8},-11 ${side * 14},-8`} stroke="white" strokeOpacity={0.35} strokeWidth={3} fill="none" />
        </g>
      ))}
      {longHair ? <path d="M-70,-150 Q-84,-60 -50,-60 L50,-60 Q84,-60 70,-150 Z" fill={hair} stroke={INK} strokeWidth={5} /> : null}
      {/* corpo */}
      <path d="M-62,-10 Q-66,-90 -36,-118 L36,-118 Q66,-90 62,-10 Z" fill={robe} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      {tipo === 'mafioso' ? <g stroke="white" strokeOpacity={0.28} strokeWidth={3}>{[-44, -30, -16, 16, 30, 44].map((x) => <path key={x} d={`M${x},-112 L${x * 1.12},-14`} />)}</g> : null}
      {tipo === 'carcerato' ? <g>{[-100, -76, -52, -28].map((y) => <path key={y} d={`M${-64 + (y + 118) * 0.05},${y} H${64 - (y + 118) * 0.05}`} stroke={det} strokeWidth={11} />)}</g> : null}
      {SUIT.has(tipo) ? (
        <>
          <path d="M-30,-118 L0,-62 L30,-118 Z" fill="white" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
          <path d="M0,-112 L-9,-100 L-5,-70 L0,-60 L5,-70 L9,-100 Z" fill={det} stroke={INK} strokeWidth={3} strokeLinejoin="round" />
          <path d="M-30,-118 L-10,-80 L-26,-74 M30,-118 L10,-80 L26,-74" fill="none" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
          {[-44, -28].map((y) => <circle key={y} cx={0} cy={y} r={4} fill={INK} />)}
        </>
      ) : null}
      {tipo === 'poliziotto' ? (
        <>
          <path d="M-36,-118 L0,-92 L36,-118" fill="none" stroke="#9FB4D8" strokeWidth={8} strokeLinejoin="round" />
          <path d="M-62,-24 H62" stroke="#111" strokeWidth={12} />
          <path d="M-36,-84 l6,-12 l6,12 l13,2 l-10,9 l3,13 l-12,-7 l-12,7 l3,-13 l-10,-9 Z" fill={det} stroke={INK} strokeWidth={3} />
        </>
      ) : null}
      {tipo === 'giudice' ? <><path d="M-20,-118 L-14,-74 L0,-80 L14,-74 L20,-118 Z" fill="white" stroke={INK} strokeWidth={4} /><path d="M-40,-110 Q-46,-60 -30,-20 M40,-110 Q46,-60 30,-20" stroke={det} strokeWidth={7} fill="none" /></> : null}
      {tipo === 'ragazzo' ? <><path d="M-34,-60 Q0,-48 34,-60 L30,-30 Q0,-22 -30,-30 Z" fill="black" opacity={0.18} /><path d="M-14,-118 L-12,-90 M14,-118 L12,-90" stroke={det} strokeWidth={5} strokeLinecap="round" /></> : null}
      {/* luce e ombra sul corpo: più volume */}
      <path d="M30,-114 Q60,-86 58,-14 L40,-14 Q46,-80 22,-112 Z" fill="black" opacity={0.13} />
      <path d="M-34,-110 Q-54,-84 -52,-40" fill="none" stroke="white" strokeOpacity={0.28} strokeWidth={8} strokeLinecap="round" />
      {royal ? (
        <>
          <path d="M-36,-118 Q0,-96 36,-118 L30,-100 Q0,-80 -30,-100 Z" fill="white" stroke={INK} strokeWidth={5} />
          {[-18, 0, 18].map((x) => <circle key={x} cx={x} cy={-98 + Math.abs(x) * 0.2} r={3.5} fill={INK} />)}
          <rect x={-8} y={-84} width={16} height={84} fill={det} stroke={INK} strokeWidth={4} />
        </>
      ) : null}
      {tipo === 'papa' ? <><path d="M-14,-118 L-20,0 M14,-118 L20,0" stroke={det} strokeWidth={14} /><path d="M-8,-70 h16 M0,-80 v26" stroke="#B8860B" strokeWidth={6} /></> : null}
      {tipo === 'soldato' || tipo === 'navigatore' || tipo === 'samurai' ? <path d="M-44,-110 L44,-20 M44,-110 L-44,-20" stroke={det} strokeWidth={9} /> : null}
      {tipo === 'scienziato' ? <path d="M-10,-118 L0,-60 L10,-118" fill={det} stroke={INK} strokeWidth={4} /> : null}
      {tipo === 'mercante' || tipo === 'colono' || tipo === 'contadino' || tipo === 'esploratore' || tipo === 'cercatore' ? <path d="M-58,-46 H58" stroke={det} strokeWidth={10} /> : null}
      {tipo === 'romano' ? <path d="M-40,-116 Q10,-70 50,-6" fill="none" stroke={det} strokeWidth={16} /> : null}
      {tipo === 'monaco' ? <path d="M-6,-118 V0" stroke={det} strokeWidth={8} /> : null}
      {tipo === 'faraone' ? <path d="M-40,-118 Q0,-80 40,-118 L44,-96 Q0,-60 -44,-96 Z" fill={det} stroke={INK} strokeWidth={4} /> : null}
      {bandana ? ( // bandana al collo (gang: Crips blu, Bloods rossi)
        <g>
          <path d="M-46,-120 Q0,-104 46,-120 L0,-58 Z" fill={bandana} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          {[[-18, -108], [14, -106], [0, -86], [-6, -100], [24, -114]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={3.5} fill="white" opacity={0.85} />)}
          <path d="M-46,-120 Q0,-104 46,-120" fill="none" stroke="white" strokeOpacity={0.3} strokeWidth={4} />
        </g>
      ) : null}
      {/* braccia e mani */}
      <Braccio side={-1} ang={ps.la} ext={ps.le} robe={robe} pelle={pelle} />
      <Braccio side={1} ang={ps.ra} ext={ps.re} robe={robe} pelle={pelle} />
      {tipo === 'hacker' ? <path d="M-84,-160 Q-90,-262 0,-264 Q90,-262 84,-160 Q80,-110 40,-108 L-40,-108 Q-80,-110 -84,-160 Z" fill={robe} stroke={INK} strokeWidth={6} /> : null}
      {/* testa */}
      <circle cx={0} cy={-178} r={66} fill={pelle} stroke={INK} strokeWidth={6} />
      <path d="M-40,-218 Q-64,-196 -60,-160" fill="none" stroke="white" strokeOpacity={0.35} strokeWidth={8} strokeLinecap="round" />
      {tipo === 'generico' || tipo === 'donna' || tipo === 'regina' || tipo === 'scienziato' || tipo === 'contadino' || tipo === 'mercante' || tipo === 'politico' || tipo === 'giudice' || tipo === 'carcerato' || tipo === 'giornalista' ? (
        <path d={tipo === 'scienziato' ? 'M-70,-170 Q-80,-230 -40,-226 M70,-170 Q80,-230 40,-226' : 'M-64,-196 Q-50,-262 0,-250 Q54,-262 64,-196 Q36,-226 0,-224 Q-36,-226 -64,-196 Z'}
          fill={tipo === 'scienziato' ? 'none' : hair} stroke={tipo === 'scienziato' ? hair : INK} strokeWidth={tipo === 'scienziato' ? 18 : 5} strokeLinecap="round" />
      ) : null}
      {tipo === 'hacker' ? <><path d="M-70,-200 Q-60,-252 0,-252 Q60,-252 70,-200 Q40,-236 0,-234 Q-40,-236 -70,-200 Z" fill={robe} stroke={INK} strokeWidth={5} />
        <path d="M-14,-108 L-18,-60 M14,-108 L18,-60" stroke={det} strokeWidth={5} strokeLinecap="round" /><path d="M-40,-40 H40" stroke="black" strokeOpacity={0.25} strokeWidth={14} /></> : null}
      {tipo === 'cavernicolo' ? <><path d="M-70,-180 Q-86,-250 -30,-258 Q0,-280 34,-258 Q90,-250 72,-180 L60,-206 L46,-186 L30,-214 L10,-196 L-10,-218 L-28,-194 L-46,-214 L-58,-186 Z" fill={hair} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        {[[-34, -86], [10, -96], [30, -50], [-16, -40], [-44, -30], [40, -88]].map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx={9} ry={7} fill={det} />)}
        <path d="M-40,-118 L40,-20" stroke={det} strokeWidth={10} /></> : null}
      {tipo === 'monaco' ? <path d="M-66,-180 Q-70,-120 -36,-118 L36,-118 Q70,-120 66,-180 Q60,-258 0,-254 Q-60,-258 -66,-180 Z M-46,-182 Q0,-224 46,-182 Q46,-130 0,-128 Q-46,-130 -46,-182 Z" fill={robe} stroke={INK} strokeWidth={5} fillRule="evenodd" /> : null}
      <circle cx={-38} cy={-160} r={11} fill="#F29A8A" opacity={0.7} />
      <circle cx={38} cy={-160} r={11} fill="#F29A8A" opacity={0.7} />
      <g transform="translate(0 -170) scale(0.55)"><Face mood={mood} /></g>
      {tipo === 'scienziato' ? <g fill="none" stroke={INK} strokeWidth={4}><circle cx={-19} cy={-178} r={17} /><circle cx={19} cy={-178} r={17} /><path d="M-2,-178 H2" /></g> : null}
      {barba ? <path d="M-58,-160 Q-50,-96 0,-92 Q50,-96 58,-160 Q40,-128 0,-128 Q-40,-128 -58,-160 Z" fill={hair === '#EDEDED' ? '#EDEDED' : '#5B3A1E'} stroke={INK} strokeWidth={4} /> : null}
      {baffi || tipo === 'zar' ? <path d="M-30,-140 Q-14,-152 0,-142 Q14,-152 30,-140 Q14,-134 0,-138 Q-14,-134 -30,-140 Z" fill="#3B2412" stroke={INK} strokeWidth={3} /> : null}
      {/* copricapo */}
      {tipo === 're' || tipo === 'regina' ? (
        <g transform="translate(0 -236)">
          <path d="M-52,10 L-58,-40 L-30,-14 L0,-52 L30,-14 L58,-40 L52,10 Z" fill="#F5C518" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          {[-30, 0, 30].map((x, i) => <circle key={x} cx={x} cy={-4} r={7} fill={i === 1 ? '#D62828' : '#1D7BD8'} stroke={INK} strokeWidth={3} />)}
        </g>
      ) : null}
      {tipo === 'zar' ? (
        <g transform="translate(0 -236)">
          <path d="M-50,14 Q-56,-50 0,-60 Q56,-50 50,14 Z" fill={det} stroke={INK} strokeWidth={6} />
          <path d="M-54,12 H54" stroke="#F4F1EA" strokeWidth={16} strokeLinecap="round" />
          <path d="M0,-60 V-84 M-10,-74 H10" stroke={INK} strokeWidth={6} strokeLinecap="round" />
        </g>
      ) : null}
      {tipo === 'papa' ? (
        <g transform="translate(0 -232)">
          <path d="M-44,8 Q-50,-70 0,-104 Q50,-70 44,8 Z" fill="#FAFAF5" stroke={INK} strokeWidth={6} />
          <path d="M-46,-10 H46 M-40,-44 H40" stroke="#E8C14A" strokeWidth={9} />
          <path d="M0,-104 V-128 M-10,-118 H10" stroke="#E8C14A" strokeWidth={7} strokeLinecap="round" />
        </g>
      ) : null}
      {tipo === 'imperatore' ? (
        // bicorno
        <g transform="translate(0 -236)">
          <path d="M-96,14 Q-60,-70 0,-62 Q60,-70 96,14 Q0,-6 -96,14 Z" fill="#1A1A1A" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <circle cx={30} cy={-20} r={13} fill="#1F3A93" stroke="white" strokeWidth={5} />
        </g>
      ) : null}
      {tipo === 'soldato' ? (
        <g transform="translate(0 -238)">
          <path d="M-46,16 L-40,-60 L40,-60 L46,16 Z" fill={robe} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M-56,16 H56" stroke={INK} strokeWidth={10} strokeLinecap="round" />
          <circle cx={0} cy={-26} r={11} fill={det} stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
      {tipo === 'samurai' ? (
        <g transform="translate(0 -236)">
          <path d="M-66,12 Q-60,-56 0,-58 Q60,-56 66,12 Z" fill="#2A2A2A" stroke={INK} strokeWidth={6} />
          <path d="M-30,-40 Q-60,-110 -10,-70 M30,-40 Q60,-110 10,-70" fill="none" stroke="#E8C14A" strokeWidth={9} strokeLinecap="round" />
        </g>
      ) : null}
      {tipo === 'navigatore' ? (
        <g transform="translate(0 -232)">
          <ellipse cx={0} cy={10} rx={82} ry={18} fill="#2A1A10" stroke={INK} strokeWidth={5} />
          <path d="M-46,10 Q-40,-46 0,-50 Q40,-46 46,10 Z" fill="#2A1A10" stroke={INK} strokeWidth={5} />
          <path d="M30,-30 Q90,-80 60,-4" fill="#E23B3B" stroke={INK} strokeWidth={4} />
        </g>
      ) : null}
      {tipo === 'colono' || tipo === 'contadino' || tipo === 'cercatore' || tipo === 'esploratore' ? (
        <g transform="translate(0 -230)">
          <ellipse cx={0} cy={12} rx={tipo === 'esploratore' ? 80 : 96} ry={20} fill={tipo === 'cercatore' ? '#6B4A2B' : '#B8874A'} stroke={INK} strokeWidth={5} />
          <path d="M-48,12 Q-44,-40 0,-44 Q44,-40 48,12 Z" fill={tipo === 'cercatore' ? '#7A5534' : tipo === 'esploratore' ? '#E8DCC0' : '#C99A5A'} stroke={INK} strokeWidth={5} />
          <path d="M-46,0 H46" stroke="#6B3E1E" strokeWidth={8} />
        </g>
      ) : null}
      {tipo === 'mercante' ? (
        <g transform="translate(0 -236)">
          <rect x={-40} y={-80} width={80} height={90} fill="#1A1A1A" stroke={INK} strokeWidth={5} />
          <ellipse cx={0} cy={12} rx={70} ry={14} fill="#1A1A1A" stroke={INK} strokeWidth={5} />
          <path d="M-40,-10 H40" stroke={det} strokeWidth={10} />
        </g>
      ) : null}
      {tipo === 'romano' ? (
        <g>{Array.from({length: 9}).map((_, i) => { const a = Math.PI * (1.05 + i * 0.11); return <ellipse key={i} cx={Math.cos(a) * 64} cy={-190 + Math.sin(a) * 52} rx={16} ry={8} fill="#3F8F3A" stroke={INK} strokeWidth={3} transform={`rotate(${a * 57.3 + 90} ${Math.cos(a) * 64} ${-190 + Math.sin(a) * 52})`} />; })}
          <path d="M-64,-200 Q-40,-262 0,-250 Q40,-262 64,-200 Q30,-226 0,-224 Q-30,-226 -64,-200 Z" fill={capelli} stroke={INK} strokeWidth={5} /></g>
      ) : null}
      {tipo === 'faraone' ? (
        <g transform="translate(0 -232)">
          <path d="M-70,70 L-56,-30 Q0,-70 56,-30 L70,70 L40,40 L40,0 L-40,0 L-40,40 Z" fill="#F1E3B0" stroke={INK} strokeWidth={5} />
          {[-48, -30, 30, 48].map((x) => <path key={x} d={`M${x},-20 L${x * 1.2},60`} stroke="#1F5FA8" strokeWidth={8} />)}
        </g>
      ) : null}
      {tipo === 'mafioso' || tipo === 'detective' ? (
        // borsalino
        <g transform="translate(0 -232)">
          <ellipse cx={0} cy={10} rx={90} ry={17} fill={tipo === 'detective' ? '#8A6D45' : '#1A1A1A'} stroke={INK} strokeWidth={5} />
          <path d="M-50,10 Q-52,-48 -20,-52 Q0,-40 20,-52 Q52,-48 50,10 Z" fill={tipo === 'detective' ? '#9C7C50' : '#222'} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <path d="M-50,-2 Q0,8 50,-2" stroke={tipo === 'detective' ? '#4A3622' : det} strokeWidth={10} fill="none" />
        </g>
      ) : null}
      {tipo === 'poliziotto' ? (
        <g transform="translate(0 -234)">
          <path d="M-60,-30 Q0,-70 60,-30 L48,4 H-48 Z" fill={robe} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <path d="M-50,4 H50 L58,20 Q0,30 -40,18 Z" fill="#111" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
          <path d="M-48,-6 H48" stroke={det} strokeWidth={6} />
          <circle cx={0} cy={-30} r={10} fill={det} stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
      {tipo === 'ragazzo' ? (
        // cappellino
        <g transform="translate(0 -230)">
          <path d="M-56,6 Q-56,-58 0,-60 Q56,-58 56,6 Z" fill={robe} stroke={INK} strokeWidth={5} />
          <path d="M20,2 Q80,-4 96,12 Q60,18 20,14 Z" fill={robe} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <circle cx={0} cy={-58} r={6} fill={det} stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
      {/* oggetto in mano */}
      {prop === 'penna' ? <g transform="translate(70 -40) rotate(30)"><path d="M0,0 L10,-120 Q30,-150 22,-90 Z" fill="white" stroke={INK} strokeWidth={4} /><path d="M0,0 L-4,16" stroke={INK} strokeWidth={5} /></g> : null}
      {prop === 'bandiera' ? (
        <g transform="translate(66 -30)">
          <path d="M0,20 V-170" stroke="#5B3A1E" strokeWidth={8} strokeLinecap="round" />
          <rect x={0} y={-170} width={90} height={60} fill={det} stroke={INK} strokeWidth={4} />
        </g>
      ) : null}
      {prop === 'pergamena' ? (
        <g transform="translate(70 -70) rotate(-6)">
          <rect x={-10} y={-70} width={110} height={140} rx={6} fill="#F3E3BC" stroke={INK} strokeWidth={4} />
          {[-46, -30, -14, 2, 18].map((y) => <path key={y} d={`M6,${y} H84`} stroke="#9A7B4F" strokeWidth={4} />)}
          <circle cx={70} cy={46} r={13} fill="#B3261E" stroke={INK} strokeWidth={3} />
        </g>
      ) : null}
      {prop === 'soldi' ? <g transform="translate(78 -20)"><Bag /></g> : null}
      {prop === 'spada' ? <g transform="translate(70 -36) rotate(-30)"><path d="M0,0 V-150" stroke="#D8DDE3" strokeWidth={12} strokeLinecap="round" /><path d="M-22,-4 H22" stroke="#8B5A2B" strokeWidth={10} strokeLinecap="round" /></g> : null}
      {prop === 'fucile' ? <g transform="translate(60 -30) rotate(-55)"><path d="M0,0 H170" stroke="#5B3A1E" strokeWidth={14} strokeLinecap="round" /><path d="M60,0 H190" stroke="#555" strokeWidth={7} /></g> : null}
      {prop === 'cannocchiale' ? <g transform="translate(56 -56) rotate(-40)"><rect x={0} y={-10} width={110} height={20} rx={6} fill="#B08D57" stroke={INK} strokeWidth={4} /><rect x={100} y={-14} width={26} height={28} rx={4} fill="#8B6A37" stroke={INK} strokeWidth={4} /></g> : null}
      {prop === 'libro' ? <g transform="translate(64 -40)"><rect x={-6} y={-54} width={70} height={84} rx={4} fill="#8E1B1B" stroke={INK} strokeWidth={4} /><path d="M4,-46 V22" stroke="#F3E3BC" strokeWidth={6} /></g> : null}
      {prop === 'valigetta' ? <g transform="translate(78 -8)"><rect x={-34} y={-30} width={68} height={50} rx={6} fill="#5B3A1E" stroke={INK} strokeWidth={4} /><path d="M-12,-30 V-42 H12 V-30" fill="none" stroke={INK} strokeWidth={5} /><path d="M-34,-10 H34" stroke="#3B2412" strokeWidth={4} /></g> : null}
      {prop === 'manette' ? <g transform="translate(72 -30)" fill="none" stroke="#B8C2CC" strokeWidth={8}><circle cx={-14} cy={0} r={16} /><circle cx={22} cy={0} r={16} /><path d="M2,0 H6" stroke="#8A949E" /></g> : null}
      {prop === 'giornale' ? <g transform="translate(70 -60) rotate(-8)"><rect x={-10} y={-56} width={96} height={112} fill="#F4F1EA" stroke={INK} strokeWidth={4} /><rect x={0} y={-46} width={76} height={18} fill={INK} />{[-16, -2, 12, 26, 40].map((y) => <path key={y} d={`M0,${y} H${y % 28 === 12 ? 40 : 76}`} stroke="#999" strokeWidth={5} />)}</g> : null}
      {prop === 'microfono' ? <g transform="translate(66 -46) rotate(-25)"><path d="M0,0 V-70" stroke="#333" strokeWidth={10} strokeLinecap="round" /><circle cx={0} cy={-80} r={18} fill="#555" stroke={INK} strokeWidth={4} /><rect x={-14} y={-50} width={28} height={16} fill={det} stroke={INK} strokeWidth={3} /></g> : null}
      {prop === 'telefono' ? <g transform="translate(46 -150) rotate(20)"><rect x={-12} y={-40} width={24} height={64} rx={8} fill="#222" stroke={INK} strokeWidth={4} /><rect x={-7} y={-32} width={14} height={38} rx={3} fill="#7FC8F8" /></g> : null}
      {prop === 'lente' ? <g transform="translate(76 -60) rotate(-30)"><path d="M0,0 V60" stroke="#5B3A1E" strokeWidth={10} strokeLinecap="round" /><circle cx={0} cy={-26} r={28} fill="#CDEBFF" fillOpacity={0.6} stroke="#B08D57" strokeWidth={8} /></g> : null}
      {prop === 'martelletto' ? <g transform="translate(70 -40) rotate(-30)"><path d="M0,0 V-80" stroke="#8B5A2B" strokeWidth={9} strokeLinecap="round" /><rect x={-28} y={-106} width={56} height={30} rx={8} fill="#A0522D" stroke={INK} strokeWidth={4} /></g> : null}
      {prop === 'pizza' ? <g transform="translate(80 -40)"><circle r={38} fill="#E9B872" stroke={INK} strokeWidth={4} /><circle r={30} fill="#D9442B" />{[[-12, -8], [10, 6], [-4, 14], [14, -12]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={6} fill="#FFF3C4" />)}</g> : null}
      {prop === 'piccone' ? <g transform="translate(66 -36) rotate(-20)"><path d="M0,10 V-130" stroke="#8B5A2B" strokeWidth={10} strokeLinecap="round" /><path d="M-50,-120 Q0,-150 50,-120" fill="none" stroke="#777" strokeWidth={12} strokeLinecap="round" /></g> : null}
      {ps.fx === 'stelle' ? <Effetto fx="stelle" p={ps.fxP || 0} frame={frame} hand={[0, 0]} /> : null}
      {ps.fx === 'pow' ? (() => { const a = (ps.ra * Math.PI) / 180, L = 66 * ps.re; return <g transform={`translate(${48 + Math.sin(a) * L} ${-98 + Math.cos(a) * L}) scale(${flip ? -1 : 1} 1)`}><Effetto fx="pow" p={ps.fxP || 0} frame={frame} hand={[flip ? -80 : 0, 0]} /></g>; })() : null}
    </g>
    </g>
  );
};

// ------------------------------------------------------------------ oggetti
const Bag: React.FC = () => (
  <g>
    <path d="M-40,40 Q-56,-10 -18,-34 L18,-34 Q56,-10 40,40 Z" fill="#C9A35A" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <path d="M-20,-34 L-28,-52 L28,-52 L20,-34" fill="#B08D57" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <text x={0} y={18} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={46} fill={INK}>$</text>
  </g>
);

const Oggetto: React.FC<{o: OggettoSpec; frame: number; num?: string; loc?: number}> = ({o, frame, num, loc = 9}) => {
  const col = o.colori || [];
  switch (o.tipo) {
    case 'trattato': { // foglio del trattato: le righe si scrivono, poi due firme (colori = [firma 1, firma 2])
      const lines = [-70, -40, -10, 20, 50];
      const wr = (i: number) => Math.max(0, Math.min(1, (loc - 0.3 - i * 0.18) / 0.25));
      const sig = (i: number) => Math.max(0, Math.min(1, (loc - 1.4 - i * 0.6) / 0.5));
      return (
        <g transform={`rotate(${-4 + Math.sin(frame / 40) * 1.5})`}>
          <rect x={-150} y={-190} width={300} height={380} rx={8} fill="#F6EEDB" stroke={INK} strokeWidth={6} />
          <rect x={-150} y={-190} width={300} height={380} rx={8} fill="none" stroke="#C9A44C" strokeWidth={3} transform="scale(0.92)" />
          <text x={0} y={-140} textAnchor="middle" fontFamily="Anton" fontSize={34} fill={INK}>{o.testo || 'TRATTATO DI PACE'}</text>
          {lines.map((y, i) => <path key={y} d={`M-110,${y} H${-110 + 220 * wr(i)}`} stroke="#8A7A5A" strokeWidth={6} strokeLinecap="round" />)}
          {[0, 1].map((i) => <path key={i} d={`M${i ? 20 : -120},140 q15,-30 25,0 t25,0 t25,-10 t25,5`} fill="none" stroke={col[i] || (i ? '#D62828' : '#1D5FD1')} strokeWidth={6} strokeLinecap="round"
            pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - sig(i)} />)}
          <path d="M-120,160 H-20 M20,160 H120" stroke={INK} strokeWidth={3} />
        </g>
      );
    }
    case 'stretta': { // stretta di mano (colori = [manica sinistra, manica destra])
      const sh = Math.sin(frame / 4) * 6;
      return (
        <g transform={`translate(0 ${sh})`}>
          <path d="M-260,40 L-70,-10 L-60,40 L-250,90 Z" fill={col[0] || '#1D5FD1'} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M260,40 L70,-10 L60,40 L250,90 Z" fill={col[1] || '#D62828'} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M-80,-14 Q-20,-50 40,-20 Q70,0 50,30 Q0,60 -70,44 Z" fill="#8D5A3B" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M80,-14 Q30,-40 -20,-26 Q-50,-10 -30,20 Q10,50 70,44 Z" fill="#A86E48" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          {[-10, 6, 22].map((y) => <path key={y} d={`M-30,${y} Q-10,${y - 6} 10,${y}`} fill="none" stroke={INK} strokeWidth={4} />)}
        </g>
      );
    }
    case 'bandana': return ( // bandana piegata (colori = [colore])
      <g transform={`rotate(${Math.sin(frame / 12) * 6})`}>
        <path d="M-110,-40 Q0,-70 110,-40 L0,90 Z" fill={col[0] || '#1D5FD1'} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        {Array.from({length: 9}).map((_, i) => <circle key={i} cx={-60 + (i % 5) * 30 + (i > 4 ? 15 : 0)} cy={-30 + (i > 4 ? 40 : 0) + (i % 2) * 8} r={6} fill="white" opacity={0.85} />)}
        <path d="M-110,-40 Q-140,-60 -150,-30 M110,-40 Q140,-60 150,-30" fill="none" stroke={col[0] || '#1D5FD1'} strokeWidth={14} strokeLinecap="round" />
      </g>
    );
    case 'smartphone': { // telefono grande: testo "calcolatrice" = app nascosta nella calcolatrice; altrimenti chat che scorre
      const calc = (o.testo || '') === 'calcolatrice';
      return (
        <g transform={`rotate(${Math.sin(frame / 30) * 3})`}>
          <rect x={-110} y={-200} width={220} height={400} rx={30} fill="#1A1A1A" stroke={INK} strokeWidth={7} />
          <rect x={-96} y={-176} width={192} height={340} rx={10} fill={calc ? '#202020' : '#0E1A12'} />
          {calc ? <g>
            <text x={84} y={-110} textAnchor="end" fontFamily="Anton" fontSize={54} fill="white">{['7', '77', '77*', '77*3', '77*3='][Math.floor(frame / 12) % 5]}</text>
            {Array.from({length: 12}).map((_, i) => <circle key={i} cx={-60 + (i % 3) * 60} cy={-40 + Math.floor(i / 3) * 52} r={22} fill={i % 3 === 2 ? '#F29A2E' : '#505050'} />)}
          </g> : Array.from({length: 6}).map((_, j) => {
            const yy = 150 - ((frame * 1.6 + j * 56) % 320);
            const right = j % 2 === 0;
            return <rect key={j} x={right ? 0 : -84} y={yy} width={84} height={34} rx={12} fill={right ? '#2E8B57' : '#3A5A7A'} />;
          })}
          {o.sopra ? <text x={0} y={236} textAnchor="middle" fontFamily="Anton" fontSize={46} fill="white" stroke={INK} strokeWidth={8} paintOrder="stroke">{o.sopra}</text> : null}
          <circle cx={0} cy={182} r={9} fill="#333" />
        </g>
      );
    }
    case 'cocaina': return ( // panetti di droga avvolti (colori = [involucro])
      <g>{[[-60, 20], [10, 30], [80, 18], [-25, -24], [45, -20]].map(([x, y], i) => <g key={i} transform={`translate(${x} ${y}) rotate(${i * 7 - 10})`}><rect x={-40} y={-24} width={80} height={48} rx={8} fill={col[0] || '#E8E2D0'} stroke={INK} strokeWidth={5} /><path d="M-40,-4 H40 M-6,-24 V24" stroke="#C9B98A" strokeWidth={6} /></g>)}</g>
    );
    case 'note': return <text x={0} y={0} textAnchor="middle" dominantBaseline="central" fontSize={120} fill={col[0] || 'white'} stroke={INK} strokeWidth={4} paintOrder="stroke" transform={`rotate(${Math.sin(frame / 8) * 12}) translate(0 ${Math.sin(frame / 6) * 10})`}>♫</text>;
    case 'soldi': return <g transform="scale(1.4)"><Bag /></g>;
    case 'oro': return (
      <g>{[[-34, 10], [30, 14], [0, -18]].map(([x, y], i) => (
        <path key={i} d={`M${x - 30},${y + 14} L${x - 18},${y - 16} L${x + 14},${y - 20} L${x + 32},${y + 4} L${x + 14},${y + 22} Z`} fill="#F5C518" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      ))}<path d="M-6,-30 l6,-14 l6,14 l14,6 l-14,6 l-6,14 l-6,-14 l-14,-6 Z" fill="white" opacity={0.5 + 0.5 * Math.sin(frame / 6)} /></g>
    );
    case 'calendario': return (
      <g>
        <rect x={-120} y={-130} width={240} height={260} rx={18} fill="white" stroke={INK} strokeWidth={7} />
        <path d={`M-120,-70 V-112 Q-120,-130 -102,-130 H102 Q120,-130 120,-112 V-70 Z`} fill={col[0] || '#D62828'} stroke={INK} strokeWidth={7} />
        {[-60, 60].map((x) => <rect key={x} x={x - 9} y={-150} width={18} height={40} rx={8} fill="#777" stroke={INK} strokeWidth={4} />)}
        <text x={0} y={-98} textAnchor="middle" dominantBaseline="central" fontFamily="Montserrat" fontWeight={800} fontSize={34} fill="white">{o.sopra || ''}</text>
        <text x={0} y={26} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={130} fill={INK}>{num ?? o.testo ?? ''}</text>
      </g>
    );
    case 'corona': return (
      <path d="M-70,30 L-80,-40 L-40,-6 L0,-60 L40,-6 L80,-40 L70,30 Z" fill="#F5C518" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
    );
    case 'bandiera': {
      const c = col.length ? col : ['#1F3A93', 'white', '#D62828'];
      const vert = (o.testo || 'v') !== 'h';
      return (
        <g>
          <path d="M-80,90 V-110" stroke="#5B3A1E" strokeWidth={10} strokeLinecap="round" />
          <g transform={`translate(-80 -110) skewY(${Math.sin(frame / 9) * 4})`}>
            {o.testo === 'croce'
              ? <g><rect x={0} y={0} width={150} height={100} fill={c[0]} /><rect x={40} y={0} width={20} height={100} fill={c[1] || 'white'} /><rect x={0} y={40} width={150} height={20} fill={c[1] || 'white'} /></g>
              : c.map((cc, i) => vert
              ? <rect key={i} x={(150 / c.length) * i} y={0} width={150 / c.length + 0.5} height={100} fill={cc} />
              : <rect key={i} x={0} y={(100 / c.length) * i} width={150} height={100 / c.length + 0.5} fill={cc} />)}
            {o.testo === 'acero' ? <path d="M75,22 L80,38 L92,32 L88,52 L100,48 L94,62 L80,64 L78,80 H72 L70,64 L56,62 L50,48 L62,52 L58,32 L70,38 Z" fill={c[0]} /> : null}
            <rect x={0} y={0} width={150} height={100} fill="none" stroke={INK} strokeWidth={5} />
          </g>
        </g>
      );
    }
    case 'nave': return <Nave colore={col[0] || '#C8102E'} bob={frame / 6} />;
    case 'esplosione': {
      const s = 1 + 0.08 * Math.sin(frame / 2);
      const pts = Array.from({length: 16}).map((_, i) => { const r = i % 2 ? 50 : 100; const a = (i / 16) * Math.PI * 2; return `${Math.cos(a) * r},${Math.sin(a) * r}`; }).join(' ');
      return <g transform={`scale(${s})`}><polygon points={pts} fill="#FFB703" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><polygon points={pts} fill="#FB5607" transform="scale(0.5)" /></g>;
    }
    case 'cuore': return <path d="M0,40 C-90,-20 -50,-90 0,-40 C50,-90 90,-20 0,40 Z" fill="#E63946" stroke={INK} strokeWidth={6} transform={`scale(${1 + 0.08 * Math.sin(frame / 4)})`} />;
    case 'x': return <g stroke="#E63946" strokeWidth={26} strokeLinecap="round"><path d="M-60,-60 L60,60 M60,-60 L-60,60" /></g>;
    case 'spunta': return <path d="M-60,0 L-16,44 L64,-50" fill="none" stroke="#2DC653" strokeWidth={26} strokeLinecap="round" strokeLinejoin="round" />;
    case 'isola': return (
      <g>
        <path d="M-110,10 Q-120,-50 -40,-60 Q30,-80 90,-40 Q130,0 80,40 Q0,70 -70,50 Q-110,40 -110,10 Z" fill="#E8D7A8" stroke={INK} strokeWidth={6} />
        <path d="M-90,8 Q-96,-36 -36,-44 Q24,-60 70,-30 Q100,0 64,26 Q0,48 -56,36 Q-90,28 -90,8 Z" fill={col[0] || '#4CAF50'} />
        {o.testo ? <text x={0} y={110} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={58} fill="white" stroke={INK} strokeWidth={8} paintOrder="stroke">{o.testo}</text> : null}
      </g>
    );
    case 'ghiaccio': return <g>{[[-50, 10], [10, -10], [50, 20]].map(([x, y], i) => <path key={i} d={`M${x - 40},${y + 30} L${x - 10},${y - 40} L${x + 34},${y + 30} Z`} fill="#DFF3FF" stroke={INK} strokeWidth={5} strokeLinejoin="round" />)}</g>;
    case 'fuoco': return (
      <g>{[0, 1, 2].map((i) => <path key={i} transform={`translate(${(i - 1) * 40} 0) scale(${1 - Math.abs(i - 1) * 0.3} ${1 + 0.12 * Math.sin(frame / 3 + i)})`}
        d="M0,40 C-40,20 -30,-20 0,-70 C30,-20 40,20 0,40 Z" fill={i === 1 ? '#FB5607' : '#FFB703'} stroke={INK} strokeWidth={5} />)}</g>
    );
    // Gio 15/12 notte: oggetti per crimine vero (18:30) e storie buffe (21:00). Simbolici, mai violenza esplicita.
    case 'auto': {
      const c = col[0] || '#2B2B30';
      const w = Math.sin(frame / 2) * 30;
      return (
        <g>
          <path d="M-130,30 V-6 Q-126,-20 -100,-24 L-66,-26 L-40,-62 Q-30,-72 -10,-72 H50 Q70,-72 80,-56 L100,-26 L122,-22 Q136,-16 136,6 V30 Z" fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M-30,-58 L-50,-28 H14 V-62 H-16 Z M26,-62 V-28 H88 L70,-56 Q64,-62 50,-62 Z" fill="#BFE3F5" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
          <rect x={122} y={-12} width={14} height={12} rx={3} fill="#FFE27A" stroke={INK} strokeWidth={3} />
          {[-80, 84].map((x) => <g key={x} transform={`translate(${x} 32) rotate(${w * 6})`}><circle r={28} fill="#1A1A1A" stroke={INK} strokeWidth={5} /><circle r={11} fill="#BBB" /><path d="M-10,0 H10" stroke="#666" strokeWidth={4} /></g>)}
        </g>
      );
    }
    case 'sirena': {
      const on = Math.floor(frame / 6) % 2 === 0;
      return (
        <g>
          <circle cx={-40} cy={-30} r={80} fill={on ? '#E63946' : '#1D7BD8'} opacity={0.25} />
          <rect x={-70} y={-10} width={140} height={30} rx={8} fill="#333" stroke={INK} strokeWidth={5} />
          <path d="M-60,-10 Q-60,-60 -30,-60 Q0,-60 0,-10 Z" fill={on ? '#FF4D5A' : '#8E1B1B'} stroke={INK} strokeWidth={5} />
          <path d="M0,-10 Q0,-60 30,-60 Q60,-60 60,-10 Z" fill={on ? '#0F3D7A' : '#4DA3FF'} stroke={INK} strokeWidth={5} />
        </g>
      );
    }
    case 'sbarre': return (
      <g>
        <rect x={-110} y={-130} width={220} height={260} rx={10} fill="#3A3A3A" opacity={0.35} />
        {[-80, -40, 0, 40, 80].map((x) => <rect key={x} x={x - 8} y={-130} width={16} height={260} rx={6} fill="#8A949E" stroke={INK} strokeWidth={4} />)}
        {[-120, 110].map((y) => <rect key={y} x={-118} y={y} width={236} height={20} rx={6} fill="#6C757D" stroke={INK} strokeWidth={4} />)}
      </g>
    );
    case 'tribunale': case 'palazzo': return (
      <g>
        <path d="M-140,-60 L0,-130 L140,-60 Z" fill="#E9E2D0" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <rect x={-130} y={-60} width={260} height={18} fill="#D8CFB8" stroke={INK} strokeWidth={5} />
        {[-100, -50, 0, 50, 100].map((x) => <rect key={x} x={x - 12} y={-42} width={24} height={120} fill="#F4EFE2" stroke={INK} strokeWidth={4} />)}
        <rect x={-150} y={78} width={300} height={24} fill="#D8CFB8" stroke={INK} strokeWidth={5} />
        {o.tipo === 'tribunale' ? <g transform="translate(0 -84)"><path d="M-30,0 H30 M0,-26 V8 M-30,0 L-40,18 H-20 Z M30,0 L20,18 H40 Z" stroke={INK} strokeWidth={4} fill="#E8C14A" /></g> : null}
        {o.testo ? <text x={0} y={-74} textAnchor="middle" dominantBaseline="central" fontFamily="Montserrat" fontWeight={800} fontSize={22} fill={INK}>{o.testo}</text> : null}
      </g>
    );
    case 'giornale': return (
      <g transform={`rotate(${-6 + Math.sin(frame / 10) * 2})`}>
        <rect x={-150} y={-110} width={300} height={220} fill="#F4F1EA" stroke={INK} strokeWidth={6} />
        <text x={0} y={-82} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={26} fill={INK}>{(o.sopra || 'ULTIMA ORA').toUpperCase()}</text>
        <path d="M-136,-64 H136" stroke={INK} strokeWidth={4} />
        <text x={0} y={-26} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={(o.testo || '').length > 14 ? 34 : 46} fill={INK}>{(o.testo || '').toUpperCase()}</text>
        <rect x={-130} y={10} width={110} height={80} fill="#BBB" stroke={INK} strokeWidth={3} />
        {[16, 34, 52, 70, 88].map((y) => <path key={y} d={`M0,${y} H130`} stroke="#AAA" strokeWidth={6} />)}
      </g>
    );
    // 16/12: torre (Torre Eiffel: testo = cartellino) e moneta (gettone/moneta: testo = scritta, sopra = anno).
    case 'torre': {
      const c = col[0] || '#9C6B3C';
      return (
        <g>
          <path d="M-110,110 Q-70,10 -34,-90 L-14,-240 H14 L34,-90 Q70,10 110,110 H70 Q40,40 0,36 Q-40,40 -70,110 Z" fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M-60,30 H60 M-38,-90 H38 M-22,-170 H22" stroke={INK} strokeWidth={6} />
          {[-80, -40, 0, 40, 80].map((x, i) => <path key={i} d={`M${x * 0.9},100 L${x * 0.35},36`} stroke="#5A3A1E" strokeWidth={3} />)}
          {[-1, 1].map((s) => <path key={s} d={`M${s * 46},26 L${s * 24},-86 M${s * 26},-96 L${s * 10},-166`} stroke="#5A3A1E" strokeWidth={3} />)}
          <path d="M0,-240 V-280" stroke={INK} strokeWidth={6} />
          <circle cx={0} cy={-284} r={7} fill="#FFD166" opacity={0.6 + 0.4 * Math.sin(frame / 5)} />
          {o.testo ? <text x={0} y={150} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={54} fill="white" stroke={INK} strokeWidth={8} paintOrder="stroke">{o.testo}</text> : null}
        </g>
      );
    }
    case 'moneta': {
      const c = col[0] || '#C77B3B';
      const sx = Math.abs(Math.cos(frame / 14)) * 0.75 + 0.25;
      return (
        <g transform={`scale(${sx} 1)`}>
          <circle r={110} fill={c} stroke={INK} strokeWidth={7} />
          <circle r={88} fill="none" stroke="#7A4A22" strokeWidth={4} strokeDasharray="6 8" />
          {o.sopra ? <text x={0} y={-40} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={34} fill={INK}>{o.sopra}</text> : null}
          <text x={0} y={18} textAnchor="middle" dominantBaseline="central" fontFamily="Montserrat" fontWeight={800} fontSize={(o.testo || '').length > 10 ? 22 : 30} fill={INK}>{(o.testo || '').toUpperCase()}</text>
        </g>
      );
    }
    case 'valigetta': return (
      <g>
        <rect x={-90} y={-50} width={180} height={110} rx={12} fill="#5B3A1E" stroke={INK} strokeWidth={6} />
        <path d="M-30,-50 V-76 H30 V-50" fill="none" stroke={INK} strokeWidth={9} />
        <path d="M-90,0 H90" stroke="#3B2412" strokeWidth={6} />
        <rect x={-12} y={-8} width={24} height={18} fill="#E8C14A" stroke={INK} strokeWidth={3} />
      </g>
    );
    case 'diamante': return (
      <g>
        <path d="M-60,-20 L-30,-56 H30 L60,-20 L0,60 Z" fill="#BDEBFF" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d="M-60,-20 H60 M-30,-56 L-12,-20 L0,60 L12,-20 L30,-56" fill="none" stroke="#5AA9D6" strokeWidth={4} />
        <path d="M30,-70 l5,-12 l5,12 l12,5 l-12,5 l-5,12 l-5,-12 l-12,-5 Z" fill="white" opacity={0.5 + 0.5 * Math.sin(frame / 5)} />
      </g>
    );
    case 'manette': return (
      <g fill="none" stroke="#B8C2CC" strokeWidth={14}>
        <circle cx={-50} cy={0} r={40} /><circle cx={50} cy={0} r={40} />
        <path d="M-10,0 H10" stroke="#8A949E" strokeWidth={10} strokeDasharray="8 6" />
      </g>
    );
    case 'pizza': return (
      <g transform={`rotate(${frame * 0.6})`}>
        <circle r={100} fill="#E9B872" stroke={INK} strokeWidth={6} /><circle r={82} fill="#D9442B" />
        {[[-30, -20], [26, 14], [-10, 40], [40, -36], [-46, 26], [10, -50]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={14} fill="#FFF3C4" />)}
        {[[-8, -6], [44, 40], [-50, -46]].map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx={10} ry={6} fill="#3F8F3A" />)}
      </g>
    );
    case 'maiale': case 'cane': case 'gatto': {
      const pig = o.tipo === 'maiale', cat = o.tipo === 'gatto';
      const c = col[0] || (pig ? '#F6A5B5' : cat ? '#F0A04B' : '#B5835A');
      const hop = Math.abs(Math.sin(frame / 5)) * 10;
      return (
        <g transform={`translate(0 ${-hop})`}>
          <ellipse cx={0} cy={60} rx={80} ry={12} fill="black" opacity={0.25} transform={`translate(0 ${hop})`} />
          {[-46, -18, 18, 46].map((x) => <rect key={x} x={x - 9} y={20} width={18} height={38} rx={8} fill={c} stroke={INK} strokeWidth={4} />)}
          <ellipse cx={0} cy={4} rx={82} ry={46} fill={c} stroke={INK} strokeWidth={6} />
          {pig ? <path d="M-82,0 q-24,-10 -14,-26" fill="none" stroke={INK} strokeWidth={5} /> : <path d={cat ? 'M-80,0 Q-120,-30 -100,-80' : 'M-80,-6 Q-110,-20 -104,-46'} fill="none" stroke={c} strokeWidth={14} strokeLinecap="round" />}
          <g transform="translate(66 -36)">
            {pig ? <><path d="M-30,-34 L-22,-62 L-6,-40 Z M14,-40 L28,-60 L32,-30 Z" fill={c} stroke={INK} strokeWidth={4} strokeLinejoin="round" /></>
              : cat ? <><path d="M-34,-26 L-28,-66 L-6,-40 Z M8,-40 L30,-64 L34,-24 Z" fill={c} stroke={INK} strokeWidth={4} strokeLinejoin="round" /></>
              : <><ellipse cx={-30} cy={-14} rx={14} ry={30} fill="#7A5534" stroke={INK} strokeWidth={4} transform="rotate(20 -30 -14)" /></>}
            <circle cx={0} cy={0} r={46} fill={c} stroke={INK} strokeWidth={6} />
            {pig ? <><ellipse cx={26} cy={12} rx={20} ry={15} fill="#F08DA2" stroke={INK} strokeWidth={4} /><circle cx={20} cy={12} r={3.5} fill={INK} /><circle cx={32} cy={12} r={3.5} fill={INK} /></>
              : <><ellipse cx={30} cy={10} rx={9} ry={7} fill={INK} />{cat ? <path d="M24,22 H60 M24,14 L60,6" stroke={INK} strokeWidth={2.5} /> : null}</>}
            <circle cx={-4} cy={-12} r={7} fill={INK} /><circle cx={18} cy={-14} r={7} fill={INK} />
            <circle cx={-2} cy={-14} r={2.5} fill="white" /><circle cx={20} cy={-16} r={2.5} fill="white" />
          </g>
        </g>
      );
    }
    // Gio 16/12: crimine di oggi e storie da tutta la storia della Terra
    case 'computer': {
      const lines = [0, 1, 2, 3, 4].map((i) => ((i * 37 + Math.floor(frame / 3) * 13) % 60) + 30);
      return (
        <g>
          <path d="M-130,50 H130 L150,78 H-150 Z" fill="#9AA3AD" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <rect x={-118} y={-110} width={236} height={160} rx={10} fill="#2A2D34" stroke={INK} strokeWidth={6} />
          <rect x={-104} y={-96} width={208} height={132} fill="#0B1410" />
          {lines.map((w, i) => <rect key={i} x={-94} y={-86 + i * 24} width={w * 2.4} height={10} rx={4} fill={o.colori?.[0] || '#39FF88'} opacity={0.85} />)}
          {o.testo ? <text x={0} y={-30} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={40} fill="#FF4D4D" stroke="#0B1410" strokeWidth={8} paintOrder="stroke" opacity={0.5 + 0.5 * Math.sin(frame / 3)}>{o.testo}</text> : null}
        </g>
      );
    }
    case 'bitcoin': {
      const sx = Math.abs(Math.cos(frame / 14)) * 0.75 + 0.25;
      return (
        <g transform={`scale(${sx} 1)`}>
          <circle r={100} fill="#F7931A" stroke={INK} strokeWidth={7} />
          <circle r={80} fill="none" stroke="#FFC46B" strokeWidth={5} />
          <g fill="none" stroke="white" strokeWidth={16} strokeLinejoin="round" strokeLinecap="round">
            <path d="M-26,-50 V50 M-26,-50 H14 Q42,-50 42,-26 Q42,-2 14,-2 H-26 M-26,-2 H20 Q48,-2 48,24 Q48,50 20,50 H-26" />
            <path d="M-10,-66 V-50 M14,-66 V-50 M-10,50 V66 M14,50 V66" strokeWidth={10} />
          </g>
        </g>
      );
    }
    case 'dinosauro': {
      const c = col[0] || '#5FA84A';
      const t = frame / 5;
      const jaw = Math.max(0, Math.sin(frame / 7)) * 16;
      return (
        <g transform={`translate(0 ${-Math.abs(Math.sin(t)) * 8})`}>
          <ellipse cx={0} cy={118} rx={130} ry={16} fill="black" opacity={0.25} />
          <path d="M-40,20 Q-150,10 -210,-20 Q-150,40 -60,70 Z" fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" transform={`rotate(${Math.sin(t) * 4} -40 40)`} />
          {[-30, 40].map((x, i) => <path key={x} d={`M${x - 26},40 L${x - 20 + (i ? 1 : -1) * Math.sin(t * 2) * 10},112 H${x + 24 + (i ? 1 : -1) * Math.sin(t * 2) * 10} L${x + 30},40 Z`} fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" />)}
          <ellipse cx={10} cy={20} rx={100} ry={70} fill={c} stroke={INK} strokeWidth={6} />
          <path d="M-20,40 Q10,80 60,40" fill="none" stroke="#F4E3A1" strokeWidth={18} strokeLinecap="round" opacity={0.7} />
          {[-40, -10, 20, 50].map((x) => <path key={x} d={`M${x},-46 l14,-26 l14,26 Z`} fill={col[1] || '#E8C14A'} stroke={INK} strokeWidth={4} strokeLinejoin="round" />)}
          <path d="M70,30 Q100,40 92,60" fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />
          <g transform="translate(110 -40)">
            <path d={`M-30,20 Q-40,-50 30,-56 Q100,-58 106,-10 L106,4 L-10,10 Z`} fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d={`M-10,10 L100,8 Q96,${36 + jaw} 40,${34 + jaw} Q0,${34 + jaw} -20,22 Z`} fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            {[20, 40, 60, 80].map((x) => <path key={x} d={`M${x},6 l6,12 l6,-12`} fill="white" stroke={INK} strokeWidth={2} />)}
            <circle cx={30} cy={-24} r={16} fill="white" stroke={INK} strokeWidth={4} /><circle cx={34} cy={-24} r={7} fill={INK} />
          </g>
        </g>
      );
    }
    case 'meteorite': {
      const sp = frame * 4;
      return (
        <g>
          <path d="M-20,-30 L-260,-250 L-40,20 Z" fill="#FFB347" opacity={0.55} />
          <path d="M-10,-20 L-190,-200 L-30,10 Z" fill="#FFE27A" opacity={0.8} />
          <g transform={`rotate(${sp})`}>
            <path d="M-60,-20 Q-50,-64 0,-62 Q56,-60 62,-6 Q60,50 4,58 Q-56,56 -60,-20 Z" fill="#6B5B4E" stroke={INK} strokeWidth={6} />
            <circle cx={-14} cy={-18} r={13} fill="#4A3F36" /><circle cx={24} cy={18} r={9} fill="#4A3F36" /><circle cx={-20} cy={28} r={7} fill="#4A3F36" />
          </g>
        </g>
      );
    }
    case 'bottiglia': {
      const g = col[0] || '#3F7D3A';
      return (
        <g transform={`rotate(${Math.sin(frame / 7) * 7})`}>
          <ellipse cx={0} cy={112} rx={52} ry={10} fill="black" opacity={0.25} />
          <path d="M-18,-120 H18 V-70 Q46,-50 46,-10 V96 Q46,110 32,110 H-32 Q-46,110 -46,96 V-10 Q-46,-50 -18,-70 Z" fill={g} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <rect x={-22} y={-136} width={44} height={20} rx={4} fill={col[1] || '#C8102E'} stroke={INK} strokeWidth={5} />
          <rect x={-40} y={6} width={80} height={60} rx={6} fill="#FFF6DC" stroke={INK} strokeWidth={4} />
          <text x={0} y={38} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={o.testo && o.testo.length > 6 ? 15 : 22} fill={INK}>{o.testo || ''}</text>
          <path d="M-30,-30 V70" stroke="white" strokeWidth={8} opacity={0.35} strokeLinecap="round" />
        </g>
      );
    }
    case 'pesce': {
      const c = col[0] || '#7FA7B8';
      const sw = Math.sin(frame / 4);
      return (
        <g transform={`translate(${Math.sin(frame / 20) * 30} ${Math.sin(frame / 9) * 8})`}>
          <path d={`M60,0 L130,${-40 + sw * 10} L130,${40 + sw * 10} Z`} fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M-110,0 Q-40,-64 70,0 Q-40,64 -110,0 Z" fill={c} stroke={INK} strokeWidth={6} />
          <path d="M-20,-30 Q0,-70 30,-34" fill={c} stroke={INK} strokeWidth={5} />
          <path d="M-60,-24 Q-50,0 -60,24" fill="none" stroke={INK} strokeWidth={4} />
          <circle cx={-80} cy={-8} r={9} fill="white" stroke={INK} strokeWidth={3} /><circle cx={-82} cy={-8} r={4} fill={INK} />
          {[0, 1, 2].map((i) => <circle key={i} cx={-130 - ((frame * 2 + i * 30) % 90)} cy={-20 - i * 14} r={6 + i * 2} fill="none" stroke="white" strokeWidth={3} opacity={0.7} />)}
        </g>
      );
    }
    case 'popcorn': return (
      <g>
        <ellipse cx={0} cy={118} rx={90} ry={12} fill="black" opacity={0.25} />
        {[[-50, -96], [-10, -112], [30, -100], [60, -84], [-70, -78], [10, -88]].map(([x, y], i) => <circle key={i} cx={x} cy={y + Math.sin(frame / 6 + i) * 4} r={22} fill="#FFF3C4" stroke={INK} strokeWidth={4} />)}
        <path d="M-80,-80 H80 L66,110 H-66 Z" fill={col[0] || '#D9442B'} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        {[-48, -16, 16, 48].map((x, i) => <path key={i} d={`M${x},-80 L${x * 0.82},110`} stroke="white" strokeWidth={12} opacity={0.9} />)}
        <rect x={-58} y={-6} width={116} height={44} rx={8} fill="#FFE27A" stroke={INK} strokeWidth={4} />
        <text x={0} y={16} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={26} fill={INK}>{o.testo || 'POPCORN'}</text>
      </g>
    );
    case 'osso': return (
      <g transform={`rotate(${-20 + Math.sin(frame / 10) * 6})`}>
        <path d="M-90,-14 H90 M-90,14 H90" stroke={INK} strokeWidth={6} />
        <rect x={-90} y={-16} width={180} height={32} fill="#F3E9D2" />
        {[-1, 1].map((s) => <g key={s}>{[-1, 1].map((v) => <circle key={v} cx={s * 100} cy={v * 22} r={26} fill="#F3E9D2" stroke={INK} strokeWidth={6} />)}</g>)}
        <rect x={-90} y={-16} width={180} height={32} fill="#F3E9D2" />
        <path d="M-90,-16 H90 M-90,16 H90" stroke={INK} strokeWidth={6} />
      </g>
    );
    case '?': case '!': return (
      <text x={0} y={0} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={170} fill="white" stroke={INK} strokeWidth={10} paintOrder="stroke"
        transform={`rotate(${Math.sin(frame / 8) * 8})`}>{o.tipo}</text>
    );
    default: return (
      <text x={0} y={0} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={90} fill="white" stroke={INK} strokeWidth={9} paintOrder="stroke">{o.testo || o.tipo}</text>
    );
  }
};

const Nave: React.FC<{colore: string; bob: number; s?: number}> = ({colore, bob, s = 1}) => (
  <g transform={`scale(${s}) rotate(${Math.sin(bob) * 4})`}>
    <path d="M-70,-6 Q0,14 76,-10 L60,30 Q0,44 -56,30 Z" fill="#8B5A2B" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <path d="M-10,-6 V-120 M34,-8 V-96" stroke="#5B3A1E" strokeWidth={6} />
    <path d="M-48,-104 Q-10,-120 28,-104 Q32,-64 26,-24 Q-10,-36 -46,-24 Q-52,-64 -48,-104 Z" fill="#FFF8EA" stroke={INK} strokeWidth={4} />
    <path d="M14,-86 Q34,-94 56,-86 Q60,-58 54,-30 Q34,-36 14,-30 Z" fill="#FFF8EA" stroke={INK} strokeWidth={4} />
    <path d="M-10,-86 V-42 M-30,-64 H10" stroke={colore} strokeWidth={10} />
    <path d="M-10,-120 l26,8 l-26,8 Z" fill={colore} />
  </g>
);

const routePts = (stops: LL[], n = 50) => {
  const out: LL[] = [];
  for (let i = 0; i < stops.length - 1; i++) {
    const f = geoInterpolate(stops[i], stops[i + 1]);
    for (let j = 0; j < n; j++) out.push(f(j / n) as LL);
  }
  out.push(stops[stops.length - 1]);
  return out;
};

// ------------------------------------------------------------------ la storia
const T = (s: Segment | undefined): Tappa => (s && s.spec) || {};
const lineKey = (l: LineaSpec, i: number) => l.id || `${l.tipo || 'rotta'}${i}:${JSON.stringify(l.punti)}`;
const paeseObj = (p: PaeseSpec) => (typeof p === 'string' ? {colore: p} : p);

export const OminiStory: React.FC<ContinuousProps> = ({keys, t0}) => {
  const c = useStageClock(keys, t0);
  const {frame, k, local, len, sp} = c;
  const cast: CastSpec = keys[0]?.cast || {};
  const cartone = keys[0]?.stile === 'cartone'; // Gio 18/12: personaggi da cartone animato (Persone.tsx)
  const cur = T(c.cur);
  const prevT = k > 0 ? T(keys[k - 1]) : null;

  // camera di ogni tappa (se manca, resta quella di prima)
  const cams = useMemo(() => {
    const out: [number, number, number][] = [];
    keys.forEach((s, i) => out.push(T(s).camera || out[i - 1] || [10, 45, 40]));
    return out;
  }, [keys]);
  const box = useMemo(() => {
    let b: [number, number, number, number] = [180, 90, -180, -90];
    cams.forEach(([lo, la, sp2]) => { b = [Math.min(b[0], lo - sp2), Math.min(b[1], la - sp2 * 1.4), Math.max(b[2], lo + sp2), Math.max(b[3], la + sp2 * 1.4)]; });
    return b;
  }, [cams]);
  const feats = useFeatures(box);

  const tr = 1.25;
  const lon = c.blend((_, i) => cams[i][0], tr);
  const lat = c.blend((_, i) => cams[i][1], tr);
  const span = Math.exp(c.blend((_, i) => Math.log(cams[i][2]), tr)) * (1 - 0.015 * Math.sin(frame / 70));
  const kk = W / (span * DEG);
  const proj = geoMercator().center([lon, lat]).scale(kk).translate([W / 2, CY]).clipExtent([[-80, -80], [W + 80, H + 80]]);
  const path = geoPath(proj);
  const pt = (p: number[]) => proj(p as [number, number]) || [-999, -999];
  const zs = Math.max(0.5, Math.min(1.2, 48 / span));
  const s = kk / K0;
  const rx = W / 2 - kk * lon * DEG - (RW / 2) * s;
  const ry = CY + kk * merc(lat) - K0 * merc(RTOP) * s;
  const bob = frame / 6;
  const blink = frame % 90 < 4;
  // Gio 16/12 (video di riferimento): centrare bene le cose. Niente attaccato o tagliato ai bordi: stesso margine a
  // sinistra e a destra, così la scena resta centrata.
  const MX = 90;
  const centra = ([x, y]: [number, number]): [number, number] => [Math.max(MX, Math.min(W - MX, x)), y];
  const where = (w: Where | undefined): [number, number] => centra(w?.schermo ? w.schermo : w?.dove ? (pt(w.dove) as [number, number]) : [W / 2, CY]);
  // compare con una molla quando la tappa inizia; svanisce nei primi 0,3 s della tappa dopo
  const pop = (here: boolean, before: boolean, delay = 0.15, cfg: any = {damping: 10, stiffness: 150}) =>
    here ? (before ? 1 : sp(delay, cfg)) : before ? interpolate(local, [0, 0.3], [1, 0], clamp) : 0;

  if (!feats) return <AbsoluteFill style={{backgroundColor: '#1F5F8F'}} />;
  const byName = (n: string) => feats.find((f) => f.properties.n === n.split('#')[0]);

  // ---------- paesi colorati: ogni coppia (paese, colore) sfuma dentro e fuori
  const entries: string[] = [];
  keys.forEach((sg) => Object.keys(T(sg).paesi || {}).forEach((n) => { if (!entries.includes(n)) entries.push(n); }));
  const colorAt = (i: number, n: string) => { const p = T(keys[i]).paesi?.[n]; return p ? paeseObj(p).colore || '#E0352B' : null; };
  const cutAt = (i: number, n: string): [number, number, number, number] | null => { const p = T(keys[i]).paesi?.[n]; return p ? paeseObj(p).taglio || null : null; };

  // ---------- linee
  const lineNow = (cur.linee || []).map((l, i) => ({l, key: lineKey(l, i)}));
  const linePrev = (prevT?.linee || []).map((l, i) => ({l, key: lineKey(l, i)}));
  const lineAll = [...lineNow, ...linePrev.filter((x) => !lineNow.find((y) => y.key === x.key))];

  // ---------- omini: posizione in ogni tappa (fine tappa = "verso" se cammina)
  const ominoAt = (i: number, chi: string) => (T(keys[i]).omini || []).find((o) => o.chi === chi);
  const chis: string[] = [];
  [prevT, cur].forEach((t) => (t?.omini || []).forEach((o) => { if (!chis.includes(o.chi)) chis.push(o.chi); }));

  // ---------- anno in alto
  const yr = cur.anno ?? null;
  const yrPrev = prevT ? prevT.anno ?? null : null;
  let yrText = '';
  let yrP = 0;
  if (yr !== null && yr !== undefined && yr !== '') {
    if (typeof yr === 'number' && typeof yrPrev === 'number' && yrPrev !== yr) {
      yrText = String(Math.round(interpolate(local, [0, 1.0], [yrPrev, yr], {...clamp, easing: Easing.out(Easing.cubic)})));
    } else yrText = String(yr);
    yrP = yrPrev !== null && yrPrev !== undefined && yrPrev !== '' ? 1 : sp(0.05);
  } else if (yrPrev !== null && yrPrev !== undefined && yrPrev !== '') {
    yrText = String(yrPrev);
    yrP = interpolate(local, [0, 0.3], [1, 0], clamp);
  }

  const zone = cur.zone || null;
  const zoneP = c.blend((sg) => (T(sg).zone ? 1 : 0), 0.6);
  const zoneLon = c.blend((sg, i) => (T(sg).zone?.lon ?? (T(keys[Math.max(0, i - 1)]).zone?.lon ?? 0)), 1.2);
  const zoneX = pt([zoneLon, 0])[0];
  const zsrc = zone || prevT?.zone || null;

  // ---------- sfondo disegnato (Scenari.tsx) al posto della mappa: dissolvenza di 0,5 s tra tappe
  const bgC = cur.sfondo || null, bgP = prevT?.sfondo || null;
  const bgSame = !!bgC && !!bgP && JSON.stringify(bgC) === JSON.stringify(bgP);
  const bgQ = interpolate(local, [0, 0.5], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
  const mapVis = 1 - (bgC && bgP ? 1 : bgC ? bgQ : bgP ? 1 - bgQ : 0);
  // la scena si avvicina piano per tutta la tappa (mai ferma), un piccolo stacco quando cambia scena
  let bgRun = 0;
  for (let i = k; i >= 0 && JSON.stringify(T(keys[i]).sfondo || null) === JSON.stringify(bgC); i--) bgRun = i;
  const bgT = c.t - keys[bgRun].start;
  const bgZoom = 1.04 + Math.min(0.12, bgT * 0.012);

  return (
    <AbsoluteFill style={{backgroundColor: '#1F5F8F', overflow: 'hidden'}}>
      <Img src={staticFile('relief.jpg')} style={{position: 'absolute', left: 0, top: 0, width: RW, height: RH, maxWidth: 'none',
        transformOrigin: '0 0', transform: `translate(${rx}px, ${ry}px) scale(${s})`, filter: 'saturate(1.15) brightness(1.02)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 36%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.5) 100%)'}} />
      {bgP && !bgSame && mapVis < 0.999 ? <AbsoluteFill style={{opacity: bgC ? 1 : 1 - bgQ}}><Sfondo spec={bgP} frame={frame} zoom={1.04 + Math.min(0.12, (c.t - c.cur.start + 3) * 0.012)} /></AbsoluteFill> : null}
      {bgC ? <AbsoluteFill style={{opacity: bgSame ? 1 : bgQ}}><Sfondo spec={bgC} frame={frame} zoom={bgZoom} /></AbsoluteFill> : null}
      {bgC || bgP ? <AbsoluteFill style={{opacity: 1 - mapVis, background: 'radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}} /> : null}
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <filter id="omShadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="10" floodColor="#000" floodOpacity="0.55" /></filter>
          <filter id="omGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
          {zsrc ? <><Hatch id="omW" color={zsrc.ovest || '#E0352B'} /><Hatch id="omE" color={zsrc.est || '#1FB24A'} /></> : null}
        </defs>

        <g opacity={mapVis}>
        {feats.map((f, i) => <path key={`b${i}`} d={path(f) || ''} fill="none" stroke="white" strokeOpacity={0.45} strokeWidth={1.8} strokeLinejoin="round" />)}

        {zsrc && zoneP > 0.01 ? (
          <g opacity={zoneP}>
            {zsrc.ovest ? <rect x={-100} y={-100} width={Math.max(0, zoneX + 100)} height={H + 200} fill="url(#omW)" /> : null}
            {zsrc.est ? <rect x={zoneX} y={-100} width={Math.max(0, W + 100 - zoneX)} height={H + 200} fill="url(#omE)" /> : null}
          </g>
        ) : null}

        {/* paesi */}
        {entries.map((n, ei) => {
          const f = byName(n);
          if (!f) return null;
          const colors = Array.from(new Set([k > 0 ? colorAt(k - 1, n) : null, colorAt(k, n)].filter(Boolean))) as string[];
          const cutNow = cutAt(k, n) || (k > 0 ? cutAt(k - 1, n) : null);
          let clip: string | undefined;
          let clipEl: React.ReactNode = null;
          if (cutNow) {
            const cb = (j: number) => c.blend((_, i) => (cutAt(i, n) || cutNow)[j], Math.max(1, len * 0.85), Easing.inOut(Easing.quad));
            const [a, b] = [pt([cb(0), cb(3)]), pt([cb(2), cb(1)])];
            clip = `omCut${ei}`;
            clipEl = <clipPath id={clip}><rect x={Math.min(a[0], b[0])} y={Math.min(a[1], b[1])} width={Math.abs(b[0] - a[0])} height={Math.abs(b[1] - a[1])} /></clipPath>;
          }
          return (
            <g key={n}>
              {clipEl ? <defs>{clipEl}</defs> : null}
              {colors.map((col) => {
                const amt = c.blend((_, i) => (colorAt(i, n) === col ? 1 : 0), 0.7);
                return amt > 0.01 ? (
                  <g key={col} filter="url(#omShadow)" clipPath={clip ? `url(#${clip})` : undefined}>
                    <path d={path(f) || ''} fill={col} fillOpacity={0.9 * amt} stroke="white" strokeOpacity={amt} strokeWidth={4} strokeLinejoin="round" />
                  </g>
                ) : null;
              })}
            </g>
          );
        })}

        {/* linee: rotte, frecce, righe */}
        {lineAll.map(({l, key}) => {
          const here = !!lineNow.find((x) => x.key === key);
          const before = !!linePrev.find((x) => x.key === key);
          const op = here ? 1 : interpolate(local, [0, 0.35], [1, 0], clamp);
          if (op < 0.01 || !l.punti || l.punti.length < 2) return null;
          const tipo = l.tipo || 'rotta';
          const dur = tipo === 'rotta' ? Math.max(1, len * 0.9) : 1.3;
          const p = here && !before ? interpolate(local, [0.2, 0.2 + dur], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)}) : 1;
          const pts = tipo === 'riga' ? l.punti : routePts(l.punti);
          const n = Math.max(2, Math.round(pts.length * Math.max(0.02, p)));
          const xy = pts.slice(0, n).map((q) => pt(q));
          const d = xy.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`).join(' ');
          const col = l.colore || (tipo === 'riga' ? '#FFF3B0' : tipo === 'freccia' ? '#E63946' : '#FFE27A');
          const tip = xy[xy.length - 1], pre = xy[Math.max(0, xy.length - 3)];
          const ang = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]) * 180 / Math.PI;
          const mid = xy[Math.floor(xy.length / 2)];
          return (
            <g key={key} opacity={op}>
              {tipo === 'riga' || tipo === 'confine' ? (
                <>
                  <path d={d} fill="none" stroke={col} strokeWidth={12} strokeLinecap="round" filter="url(#omGlow)" strokeDasharray={tipo === 'confine' ? '26 16' : undefined} />
                  <path d={d} fill="none" stroke="white" strokeWidth={5} strokeLinecap="round" strokeDasharray={tipo === 'confine' ? '26 16' : undefined} />
                </>
              ) : tipo === 'freccia' ? (
                <>
                  <path d={d} fill="none" stroke={INK} strokeWidth={30} strokeLinecap="round" strokeLinejoin="round" />
                  <path d={d} fill="none" stroke={col} strokeWidth={20} strokeLinecap="round" strokeLinejoin="round" />
                  <path d="M-10,-34 L46,0 L-10,34 Z" fill={col} stroke={INK} strokeWidth={6} strokeLinejoin="round" transform={`translate(${tip[0]} ${tip[1]}) rotate(${ang})`} />
                </>
              ) : (
                <path d={d} fill="none" stroke={col} strokeWidth={8} strokeLinecap="round" strokeDasharray="2 18" filter="url(#omGlow)" />
              )}
              {l.nave && p < 1 && here ? <g transform={`translate(${tip[0]} ${tip[1] - 30})`}><g transform={`scale(${(ang > 90 || ang < -90) ? -0.75 : 0.75} 0.75)`}><Nave colore={l.nave} bob={bob} /></g></g> : null}
              {l.nave && (p >= 1 || !here) ? <g transform={`translate(${tip[0]} ${tip[1] - 30}) scale(0.75)`}><Nave colore={l.nave} bob={bob} /></g> : null}
              {l.etichetta && p > 0.5 ? (
                <text x={mid[0]} y={mid[1] - 30} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={64} fill="white" stroke={INK} strokeWidth={8} paintOrder="stroke" opacity={interpolate(p, [0.5, 0.8], [0, 1], clamp)}>{l.etichetta}</text>
              ) : null}
            </g>
          );
        })}

        </g>

        {/* etichette scritte a mano */}
        {[...(cur.etichette || []).map((e) => ({e, here: true})), ...(prevT?.etichette || []).filter((e) => !(cur.etichette || []).find((x) => x.testo === e.testo)).map((e) => ({e, here: false}))].map(({e, here}, i) => {
          const before = !!(prevT?.etichette || []).find((x) => x.testo === e.testo);
          const p = pop(here, before, e.ritardo ?? 0.5);
          if (p < 0.01) return null;
          const [x, y] = where(e);
          return <text key={`e${i}${e.testo}`} x={x} y={y} textAnchor="middle" dominantBaseline="central" fontFamily="Caveat" fontWeight={700} fontSize={64} fill="white" stroke={INK} strokeWidth={8} paintOrder="stroke"
            opacity={Math.min(1, p * 1.5)} transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * p}) translate(${-x} ${-y})`}>{e.testo}</text>;
        })}

        {/* oggetti */}
        {[...(cur.oggetti || []).map((o, i) => ({o, key: o.id || `${o.tipo}${i}`, here: true})),
          ...(prevT?.oggetti || []).map((o, i) => ({o, key: o.id || `${o.tipo}${i}`, here: false}))
            .filter((x) => !(cur.oggetti || []).find((o, i) => (o.id || `${o.tipo}${i}`) === x.key))].map(({o, key, here}) => {
          const prevO = (prevT?.oggetti || []).find((q, i) => (q.id || `${q.tipo}${i}`) === key);
          const p = pop(here, !!prevO, o.ritardo ?? 0.3, {damping: 9, stiffness: 160});
          if (p < 0.01) return null;
          let [x, y] = where(o);
          if (here && prevO) { const [px, py] = where(prevO); const q = interpolate(local, [0, 1], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)}); x = px + (x - px) * q; y = py + (y - py) * q; }
          let num: string | undefined;
          const a = Number(o.testo), b = Number(prevO?.testo);
          if (here && prevO && o.testo && prevO.testo && !isNaN(a) && !isNaN(b) && a !== b) num = String(Math.round(interpolate(local, [0.2, 1.2], [b, a], clamp)));
          return <g key={key} transform={`translate(${x} ${y}) scale(${Math.max(0, p) * (o.scala ?? 1) * zs})`}><Oggetto o={o} frame={frame} num={num} loc={here ? local : 9} /></g>;
        })}

        {/* facce dei paesi */}
        {mapVis > 0.01 && entries.map((n) => {
          const P = cur.paesi?.[n] ? paeseObj(cur.paesi[n]) : null;
          const Q = prevT?.paesi?.[n] ? paeseObj(prevT.paesi[n]) : null;
          const here = !!P?.faccia, before = !!Q?.faccia;
          const p = pop(here, before, 0.2);
          if (p < 0.01) return null;
          const src = (here ? P : Q)!;
          const f = byName(n);
          const at = src.dove || (f ? [f.properties.lx, f.properties.ly] : null);
          if (!at) return null;
          let [x, y] = centra(pt(at) as [number, number]);
          if (here && before && Q?.dove && P?.dove) { const [qx, qy] = centra(pt(Q.dove) as [number, number]); const q = interpolate(local, [0, 1], [0, 1], clamp); x = qx + (x - qx) * q; y = qy + (y - qy) * q; }
          const moodChange = here && before && Q?.faccia !== P?.faccia ? 1 + 0.18 * Math.sin(Math.min(1, local / 0.35) * Math.PI) : 1;
          const sc = zs * (src.scala ?? 1) * Math.max(0, p) * moodChange;
          const bubble = here && P?.fumetto ? sp(0.6, {damping: 10, stiffness: 150}) : !here && Q?.fumetto ? interpolate(local, [0, 0.3], [1, 0], clamp) : (here && before && P?.fumetto && P.fumetto === Q?.fumetto ? 1 : 0);
          const text = (here ? P?.fumetto : Q?.fumetto) || '';
          return (
            <g key={`f${n}`}>
              <g transform={`translate(${x} ${y}) scale(${sc})`}><Face mood={src.faccia as Mood} blink={blink && src.faccia !== 'happy'} s={1.2} /></g>
              {text ? <Bubble x={x + 30} y={Math.max(300 + text.split('\n').length * 34, y - 170 * zs - 60)} text={text} p={bubble} size={64} /> : null}
            </g>
          );
        })}

        {/* fumetti liberi (paesi, città, voci) */}
        {(cur.fumetti || []).map((b, i) => {
          const [x, y] = where(b);
          return <Bubble key={`b${i}`} x={x} y={Math.max(300, y - 70)} text={b.testo} p={sp(b.ritardo ?? 0.3 + i * 0.35, {damping: 10, stiffness: 150})} size={58} />;
        })}
        {(prevT?.fumetti || []).map((b, i) => {
          const [x, y] = where(b);
          const p = interpolate(local, [0, 0.3], [1, 0], clamp);
          return p > 0.01 ? <Bubble key={`bp${i}`} x={x} y={Math.max(300, y - 70)} text={b.testo} p={p} size={58} /> : null;
        })}

        {/* omini */}
        {/* chi dà un pugno o spinge si disegna per ultimo: il braccio e il POW! stanno sopra all'altro */}
        {[...chis].sort((x, y) => { const w = (c2: string) => (['pugno', 'spinge', 'lancia'].includes(ominoAt(k, c2)?.azione || '') ? 1 : 0); return w(x) - w(y); }).map((chi) => {
          const ci = chis.indexOf(chi);
          const o = ominoAt(k, chi);
          const ob = k > 0 ? ominoAt(k - 1, chi) : undefined;
          const p = pop(!!o, !!ob, (o?.ritardo ?? 0.15) + ci * 0.12, {damping: 9, stiffness: 150});
          if (p < 0.01) return null;
          const me = (o || ob)!;
          const endOf = (q: OminoSpec): [number, number] => centra(q.verso_schermo ? q.verso_schermo : q.verso ? (pt(q.verso) as [number, number]) : where(q));
          let [x, y] = o ? where(o) : endOf(ob!);
          if (o && (o.verso || o.verso_schermo)) {
            const [ex, ey] = endOf(o);
            const q = interpolate(local, [0.3, len], [0, 1], clamp);
            x = x + (ex - x) * q; y = y + (ey - y) * q;
          }
          if (o && ob) {
            const [px, py] = endOf(ob);
            const q = interpolate(local, [0, 1.0], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
            const [sx, sy] = o.verso || o.verso_schermo ? [x, y] : [x, y];
            x = px + (sx - px) * q; y = py + (sy - py) * q;
          }
          const look = cast[chi] || {};
          const walking = !!(o && (o.verso || o.verso_schermo));
          const scl = 1.2 * (me.scala ?? 1) * Math.max(0, p);
          const bubP = o?.fumetto ? (ob?.fumetto === o.fumetto ? 1 : sp(o.ritardo ?? 0.55, {damping: 10, stiffness: 150})) : ob?.fumetto ? interpolate(local, [0, 0.3], [1, 0], clamp) : 0;
          const text = (o ? o.fumetto : ob?.fumetto) || '';
          const lines = text.split('\n').length;
          return (
            <g key={chi}>
              {cartone ? (() => {
                const pc = posaC(o ? o.azione : undefined, local, o?.azione_da ?? 0.3, len, walking);
                const sc2 = (me.scala ?? 1) * Math.max(0, p);
                const hd = manoDavanti(pc);
                return (
                  <g transform={`translate(${x} ${y}) scale(${sc2})`}>
                    {pc.fx === 'velocita' || pc.fx === 'polvere' ? <g transform={`scale(${me.gira ? -1 : 1} 1)`}><Effetto fx={pc.fx} p={pc.fxP || 0} frame={frame} hand={[0, 0]} /></g> : null}
                    <Persona tipo={look.tipo} colori={look.colori} pelle={look.pelle} capelli={look.capelli} barba={look.barba} baffi={look.baffi}
                      bandana={look.bandana} cappello={look.cappello} mood={me.umore || 'calm'} flip={me.gira} posa={pc} frame={frame} prop={me.oggetto} />
                    {pc.fx === 'stelle' ? <g transform="translate(0 -230)"><Effetto fx="stelle" p={pc.fxP || 0} frame={frame} hand={[0, 0]} /></g> : null}
                    {pc.fx === 'pow' ? <g transform={`translate(${(me.gira ? -1 : 1) * hd[0]} ${hd[1]})`}><Effetto fx="pow" p={pc.fxP || 0} frame={frame} hand={[me.gira ? -80 : 0, 0]} /></g> : null}
                  </g>
                );
              })() : <g transform={`translate(${x} ${y}) scale(${scl})`}>
                <Omino azione={o ? o.azione : undefined} azT={local} azR={o?.azione_da ?? 0.3} azLen={len} frame={frame} bandana={look.bandana} tipo={look.tipo} colori={look.colori} pelle={look.pelle} barba={look.barba} baffi={look.baffi} capelli={look.capelli}
                  mood={me.umore || 'calm'} bob={walking ? bob * 1.6 + ci : bob * 0.6 + ci} flip={me.gira} prop={me.oggetto} walk={walking} />
              </g>}
              {text ? <Bubble x={x} y={Math.max(290 + (lines * 64 * 1.08 + 40) / 2, y - (cartone ? 530 : 396) * (me.scala ?? 1) - (lines * 64 * 1.08 + 40) / 2 - 44)} text={text} p={bubP} size={64} /> : null}
            </g>
          );
        })}

        {/* numeri che contano */}
        {(cur.numeri || []).map((nm, i) => {
          const prevN = (prevT?.numeri || []).find((q) => (q.id || q.testo) === (nm.id || nm.testo));
          const p = prevN ? 1 : sp(nm.ritardo ?? 0.4);
          const from = prevN ? prevN.a : nm.da ?? 0;
          const v = interpolate(local, [(nm.ritardo ?? 0.4), (nm.ritardo ?? 0.4) + 1.6], [from, nm.a], {...clamp, easing: Easing.out(Easing.cubic)});
          const [x, y] = where(nm);
          const dec = Number.isInteger(nm.a) ? 0 : Math.min(2, (String(nm.a).split('.')[1] || '').length);
          const label = `${dec ? v.toFixed(dec).replace('.', ',') : Math.round(v).toLocaleString('it-IT')}${nm.testo ? ' ' + nm.testo : ''}`;
          const w = label.length * 34 + 90;
          return (
            <g key={`n${i}`} transform={`translate(${x} ${y}) scale(${Math.max(0, p)})`}>
              <rect x={-w / 2} y={-56} width={w} height={112} rx={56} fill="#14110F" stroke={nm.colore || '#FEDD00'} strokeWidth={7} />
              <text x={0} y={4} textAnchor="middle" dominantBaseline="central" fontFamily="Anton" fontSize={66} fill="white">{label}</text>
            </g>
          );
        })}
      </svg>

      {/* cartello */}
      {(() => {
        const ct = cur.cartello || null, cp = prevT?.cartello || null;
        const same = ct && cp && ct.testo === cp.testo;
        const p = ct ? (same ? 1 : sp(0.15, {damping: 10, stiffness: 150})) : cp ? interpolate(local, [0, 0.3], [1, 0], clamp) : 0;
        const src = ct || cp;
        if (!src || p < 0.01) return null;
        const [x, y] = src.schermo || src.dove ? where(src) : [W / 2, 300];
        return (
          <div style={{position: 'absolute', left: Math.max(MX + 150, Math.min(W - MX - 150, x)), top: y, transform: `translate(-50%, -100%) scale(${p})`, transformOrigin: '50% 100%',
            background: src.colore || '#1E4FA3', border: `6px solid ${INK}`, borderRadius: 16, padding: '12px 30px', boxShadow: '0 14px 30px rgba(0,0,0,0.5)', textAlign: 'center', whiteSpace: 'nowrap'}}>
            {src.sopra ? <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 26, color: '#CFE0FF', letterSpacing: 3}}>{src.sopra}</div> : null}
            <div style={{fontFamily: 'Anton', fontSize: 64, color: 'white', letterSpacing: 2}}>{src.testo}</div>
          </div>
        );
      })()}

      {/* anno in alto */}
      {yrP > 0.01 && yrText ? (
        <div style={{position: 'absolute', top: 110, left: 0, right: 0, textAlign: 'center', transform: `scale(${0.6 + 0.4 * Math.min(1, yrP)})`, opacity: Math.min(1, yrP * 1.5)}}>
          <span style={{fontFamily: 'Anton', fontSize: 120, color: '#FFE54C', WebkitTextStroke: '12px #24160E', paintOrder: 'stroke fill', letterSpacing: 3, textShadow: '0 10px 24px rgba(0,0,0,0.5)'}}>{yrText}</span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

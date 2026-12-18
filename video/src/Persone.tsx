// Personaggi da CARTONE ANIMATO (Gio 18/12: "animazione 2D, non sticker: personaggi non realisti ma da cartone, dove
// sono le persone"). Corpo intero con proporzioni normali (testa ~1/5 dell'altezza), vista di 3/4 rivolta a destra
// (con "gira" a sinistra), braccia e gambe a due segmenti che si piegano, faccia con sopracciglia/occhi/bocca per umore,
// vestiti per tipo. Si accende nel copione con  "omini": {"stile": "cartone", ...}.  Altezza ~520 px a scala 1, piedi a y 0.
import React from 'react';
import {INK, SKIN} from './Geo';
import type {Mood} from './Geo';

const rad = (d: number) => (d * Math.PI) / 180;
// direzione di un segmento: angolo da "giù", positivo = in avanti (+x)
const step = (x: number, y: number, a: number, l: number): [number, number] => [x + Math.sin(rad(a)) * l, y + Math.cos(rad(a)) * l];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const ease = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);

export type PosaC = {
  fa: number; fe: number; ba: number; be: number; // spalla/gomito braccio davanti e dietro
  fl: number; fk: number; bl: number; bk: number; // anca/ginocchio gamba davanti e dietro
  lean: number; dx: number; dy: number; fx?: string; fxP?: number; head?: number;
};

export const COLPI_C = (r: number, len: number) => { const out: number[] = []; for (let k = 0; k < 5; k++) { const h = r + 0.35 + k * 0.62; if (h < len - 0.15) out.push(h); } return out; };

export const posaC = (az: string | undefined, t: number, r: number, len: number, walking: boolean): PosaC => {
  const br = Math.sin(t * 2.2);
  const P: PosaC = {fa: 8 + br * 2, fe: 14, ba: -8 - br * 2, be: 12, fl: 4, fk: 0, bl: -5, bk: 0, lean: 0, dx: 0, dy: br * 1.5, head: br * 2};
  const walk = (amp: number, speed: number, armAmp: number, elbow: number, knee: number) => {
    const w = Math.sin(t * speed);
    return {fl: amp * w, bl: -amp * w, fk: -Math.max(0, -w) * knee - 6, bk: -Math.max(0, w) * knee - 6,
      fa: -armAmp * w, ba: armAmp * w, fe: elbow, be: elbow, dy: -Math.abs(Math.cos(t * speed)) * (amp / 3)};
  };
  if (walking && !az) Object.assign(P, walk(24, 9, 20, 22, 30));
  if (!az || t < r - 0.05) return P;
  const u = t - r;
  const hits = COLPI_C(r, len);
  const last = hits.filter((h) => h <= t + 0.1).pop();
  switch (az) {
    case 'cammina': return {...P, ...walk(24, 9, 20, 22, 30)};
    case 'corre': case 'scappa': return {...P, ...walk(42, 15, 55, 85, 70), lean: 14, fx: 'velocita', fxP: u};
    case 'pugno': {
      const h = hits.find((x) => t >= x - 0.16 && t < x + 0.42);
      const e = h === undefined ? 0 : t < h ? ease((t - (h - 0.16)) / 0.16) : Math.max(0, 1 - (t - h - 0.06) / 0.36);
      return {...P, fa: 55 + 40 * e, fe: 110 * (1 - e), ba: 45, be: 115, fl: 18, bl: -20, fk: -8, bk: -4, lean: 6 + 8 * e, dx: 30 * e,
        fx: h !== undefined && t >= h ? 'pow' : undefined, fxP: h !== undefined ? (t - h) / 0.35 : 0};
    }
    case 'colpito': {
      const q = last !== undefined ? Math.exp(-(t - last) * 7) : 0;
      return {...P, fa: 30 + 60 * q, fe: 60, ba: 20 + 50 * q, be: 60, lean: -16 * q, dx: -36 * q, head: -18 * q, fx: last !== undefined ? 'stelle' : undefined, fxP: u};
    }
    case 'cade': {
      const f = ease((u - 0.15) / 0.5);
      return {...P, fa: 8 + 120 * f, fe: 20, ba: -8 + 90 * f, be: 30, fl: 4 + 30 * f, fk: -20 * f, lean: -84 * f, head: -10 * f, fx: f > 0.95 ? 'polvere' : undefined, fxP: u - 0.65};
    }
    case 'a_terra': return {...P, fa: 120, fe: 30, ba: 100, be: 20, fl: 20, fk: -20, lean: -86, dy: 0};
    case 'braccia_su': { const f = ease(u / 0.3); return {...P, fa: 8 + 158 * f, fe: 14 - 10 * f, ba: -8 + 170 * f, be: 10}; }
    case 'esulta': { const f = ease(u / 0.25); const j = Math.abs(Math.sin(u * 7)); return {...P, fa: 160 + 8 * Math.sin(u * 14), fe: 20, ba: 150 - 8 * Math.sin(u * 14), be: 20, dy: -j * 40 * f, fk: -30 * j, bk: -30 * j}; }
    case 'indica': { const f = ease(u / 0.3); return {...P, fa: 8 + 84 * f, fe: 14 * (1 - f)}; }
    case 'spinge': {
      const h = hits[0] ?? r + 0.35; const e = t < h ? ease((t - h + 0.25) / 0.25) : Math.max(0.6, 1 - (t - h) / 0.8);
      return {...P, fa: 85 * e + 8, fe: 20 * (1 - e) + 5, ba: 80 * e, be: 20, fl: 20 * e, bl: -24 * e, lean: 12 * e, dx: 30 * e};
    }
    case 'parla': return {...P, fa: 40 + 18 * Math.sin(u * 6), fe: 70 + 20 * Math.sin(u * 9), head: 4 * Math.sin(u * 5)};
    case 'minaccia': return {...P, fa: 70, fe: 60 + 25 * Math.sin(u * 14), lean: 6, head: 6};
    case 'lancia': { const f = ease((u - 0.1) / 0.25), g = ease((u - 0.45) / 0.15); return {...P, fa: 8 + 170 * f - 110 * g, fe: 30 - 20 * g, lean: -8 * f + 14 * g}; }
    case 'ammanettato': return {...P, fa: -28, fe: 40, ba: -28, be: 40, lean: 6, head: 10, fx: 'manette'};
    case 'conta_soldi': return {...P, fa: 40, fe: 95 + 12 * Math.sin(u * 14), ba: 35, be: 95};
    case 'telefono': return {...P, fa: 20, fe: 150, head: -4};
    case 'nasconde': return {...P, fa: 30, fe: 140, ba: 20, be: 140, lean: -6, fl: 10, fk: -40, bk: -40, dy: 40};
    // Gio 18/12: azioni che MOSTRANO quello che dice la voce (programmare, montare un telefono, scrivere, fotografare)
    case 'programma': return {...P, fa: 50, fe: 40 + 9 * Math.sin(u * 23), ba: 46, be: 44 + 9 * Math.sin(u * 19 + 1), head: 6 + 2 * Math.sin(u * 3), lean: 0, fx: 'scrivania', fxP: u};
    case 'costruisce': return {...P, fa: 52, fe: 36 + 6 * Math.sin(u * 9), ba: 46, be: 46, head: 10, lean: 0, fx: 'banco', fxP: u};
    case 'messaggia': return {...P, fa: 30, fe: 100 + 4 * Math.sin(u * 20), ba: 26, be: 104 + 4 * Math.sin(u * 17), head: 12, fx: 'messaggi', fxP: u};
    case 'fotografa': return {...P, fa: 92, fe: 2, ba: 80, be: 14, head: 2, fx: 'flash', fxP: u};
    case 'barcolla': return {...P, fa: 30, fe: 80, ba: -20, be: 60, lean: 8 + 6 * Math.sin(u * 5), head: 14, ...{fl: 14 * Math.sin(u * 5), bl: -14 * Math.sin(u * 5)}};
    default: return P;
  }
};

// vestiti per tipo: [maglia, pantaloni, scarpe]
const OUTFIT: Record<string, {top: string; pants: string; shoes: string; kind: string}> = {
  ragazzo: {top: '#3B6EA5', pants: '#2F3E5C', shoes: '#F2F2F2', kind: 'felpa'},
  generico: {top: '#4A7A5A', pants: '#3A3A44', shoes: '#2A2A2A', kind: 'maglia'},
  donna: {top: '#C2185B', pants: '#2A2A3A', shoes: '#2A2A2A', kind: 'maglia'},
  poliziotto: {top: '#1F2F5A', pants: '#16223F', shoes: '#111111', kind: 'divisa'},
  mafioso: {top: '#2B2B30', pants: '#24242A', shoes: '#111111', kind: 'giacca'},
  politico: {top: '#34405A', pants: '#283247', shoes: '#111111', kind: 'giacca'},
  detective: {top: '#B08D57', pants: '#4A3A28', shoes: '#3B2412', kind: 'impermeabile'},
  hacker: {top: '#2A2D34', pants: '#22252B', shoes: '#DDDDDD', kind: 'cappuccio'},
  giornalista: {top: '#6D4C8D', pants: '#3A3A3A', shoes: '#2A2A2A', kind: 'giacca'},
  giudice: {top: '#161616', pants: '#161616', shoes: '#111111', kind: 'toga'},
  carcerato: {top: '#E8702A', pants: '#E8702A', shoes: '#F2F2F2', kind: 'tuta'},
  medico: {top: '#F2F2F2', pants: '#7FB8C8', shoes: '#F2F2F2', kind: 'camice'},
};

const Limb: React.FC<{pts: [number, number][]; w: number; col: string; cap?: 'round' | 'butt'}> = ({pts, w, col}) => {
  const d = `M${pts[0][0]},${pts[0][1]} L${pts[1][0]},${pts[1][1]} L${pts[2][0]},${pts[2][1]}`;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={w + 9} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />
    </g>
  );
};

const Faccia: React.FC<{mood: Mood; blink: boolean; pelle: string}> = ({mood, blink}) => {
  // occhi (3/4: quello davanti più grande), pupille che guardano avanti
  const brow = {angry: [14, -10], shock: [-8, -8], sad: [-10, 6], sly: [8, -4], happy: [-4, -4], calm: [0, 0]}[mood] || [0, 0];
  const eye = (x: number, r: number) => (
    blink ? <path d={`M${x - r},-4 Q${x},2 ${x + r},-4`} fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" /> : (
      <g>
        <ellipse cx={x} cy={-4} rx={r} ry={r * (mood === 'shock' ? 1.35 : 1.15)} fill="white" stroke={INK} strokeWidth={3.5} />
        <circle cx={x + r * 0.35} cy={-2} r={r * (mood === 'shock' ? 0.38 : 0.5)} fill={INK} />
        <circle cx={x + r * 0.5} cy={-6} r={r * 0.16} fill="white" />
      </g>
    ));
  const mouth = {
    happy: <path d="M-2,30 Q14,46 32,28 Q16,36 -2,30 Z" fill="#7A1F1F" stroke={INK} strokeWidth={3.5} strokeLinejoin="round" />,
    angry: <g><path d="M0,36 Q16,26 30,36 L30,40 Q16,32 0,40 Z" fill="white" stroke={INK} strokeWidth={3.5} /></g>,
    shock: <ellipse cx={16} cy={36} rx={9} ry={12} fill="#5A1414" stroke={INK} strokeWidth={3.5} />,
    sad: <path d="M2,40 Q16,28 30,40" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />,
    sly: <path d="M2,32 Q18,40 32,26" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />,
    calm: <path d="M4,34 Q16,38 28,33" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />,
  }[mood];
  return (
    <g>
      {eye(-4, 9)}
      {eye(24, 11)}
      <path d={`M-14,${-22 + brow[1] * 0.4} L2,${-22 - brow[0] * 0.5}`} stroke={INK} strokeWidth={5} strokeLinecap="round" />
      <path d={`M14,${-24 - brow[0] * 0.5} L34,${-24 + brow[1] * 0.4 + brow[0] * 0.3}`} stroke={INK} strokeWidth={5.5} strokeLinecap="round" />
      <path d="M30,4 Q42,16 30,20" fill="none" stroke={INK} strokeWidth={3.5} strokeLinecap="round" />
      {mouth}
    </g>
  );
};

export type PersonaProps = {
  tipo?: string; colori?: string[]; pelle?: string; capelli?: string; barba?: boolean; baffi?: boolean; bandana?: string;
  cappello?: string; donna?: boolean; mood?: Mood; flip?: boolean; posa: PosaC; frame: number; prop?: string;
};

export const Persona: React.FC<PersonaProps> = ({tipo = 'generico', colori, pelle = SKIN, capelli = '#2A1A10', barba, baffi, bandana, cappello, mood = 'calm', flip, posa: p, frame, prop}) => {
  const base = OUTFIT[tipo] || OUTFIT.generico;
  const top = colori?.[0] || base.top, acc = colori?.[1] || '#F2C14E';
  const pants = colori?.[2] || base.pants, shoes = base.shoes;
  const long = tipo === 'donna';
  const hipY = -232, shY = -372;
  // gambe
  const leg = (hx: number, a: number, k: number): [number, number][] => { const kn = step(hx, hipY, a, 118); return [[hx, hipY], kn, step(kn[0], kn[1], a + k, 112)]; };
  const legB = leg(-10, p.bl, p.bk), legF = leg(12, p.fl, p.fk);
  const arm = (sx: number, a: number, e: number): [number, number][] => { const el = step(sx, shY + 6, a, 92); return [[sx, shY + 6], el, step(el[0], el[1], a + e, 84)]; };
  const armB = arm(-30, p.ba, p.be), armF = arm(34, p.fa, p.fe);
  const shoe = (q: [number, number][]) => <g transform={`translate(${q[2][0]} ${q[2][1]})`}><path d="M-16,-10 Q-18,8 -10,10 L34,10 Q40,2 30,-6 Q14,-10 6,-16 Z" fill={shoes} stroke={INK} strokeWidth={4.5} strokeLinejoin="round" /><path d="M-12,7 H34" stroke={INK} strokeWidth={3} opacity={0.5} /></g>;
  const hand = (q: [number, number][]) => <circle cx={q[2][0]} cy={q[2][1]} r={14} fill={pelle} stroke={INK} strokeWidth={4} />;
  const sleeve = base.kind === 'divisa' || base.kind === 'giacca' || base.kind === 'impermeabile' || base.kind === 'cappuccio' || base.kind === 'felpa' || base.kind === 'toga' || base.kind === 'camice' || base.kind === 'tuta' ? top : pelle;
  const headY = -436 + (p.head ? 0 : 0);
  const torso = base.kind === 'impermeabile' || base.kind === 'toga' || base.kind === 'camice'
    ? 'M-44,-376 Q-6,-390 46,-376 L54,-150 Q4,-138 -50,-150 Z'
    : 'M-42,-378 Q2,-392 46,-378 Q54,-300 46,-224 Q2,-214 -40,-224 Q-50,-300 -42,-378 Z';
  return (
    <g transform={`scale(${flip ? -1 : 1} 1)`}>
      <ellipse cx={0} cy={6} rx={70} ry={13} fill="black" opacity={0.3} />
      <g transform={`translate(${p.dx} ${p.dy}) rotate(${p.lean})`}>
        {/* dietro: gamba e braccio */}
        <Limb pts={legB} w={34} col={pants} />
        {shoe(legB)}
        <Limb pts={armB} w={24} col={sleeve} />
        {hand(armB)}
        {/* busto */}
        <path d={torso} fill={top} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d="M30,-372 Q46,-300 40,-232" fill="none" stroke="black" strokeOpacity={0.15} strokeWidth={14} strokeLinecap="round" />
        {base.kind === 'felpa' || base.kind === 'cappuccio' ? <><path d="M-24,-290 H28 L22,-252 H-18 Z" fill="black" opacity={0.15} stroke={INK} strokeWidth={3} /><path d="M-6,-380 L-10,-330 M10,-380 L12,-330" stroke="#EEE" strokeWidth={4} strokeLinecap="round" /></> : null}
        {base.kind === 'giacca' ? <><path d="M-6,-384 L6,-300 L20,-384" fill="white" stroke={INK} strokeWidth={3.5} /><path d="M4,-378 L-2,-360 L6,-310 L12,-360 Z" fill={acc} stroke={INK} strokeWidth={3} /><path d="M-26,-382 L4,-300 M38,-382 L10,-300" stroke={INK} strokeWidth={4} fill="none" /></> : null}
        {base.kind === 'divisa' ? <><path d="M-42,-246 H46" stroke="#111" strokeWidth={12} /><path d="M18,-346 l5,-10 l5,10 l11,1 l-8,8 l3,11 l-11,-6 l-10,6 l3,-11 l-8,-8 Z" fill="#E8C14A" stroke={INK} strokeWidth={2.5} /><path d="M2,-380 V-250" stroke={INK} strokeWidth={3} opacity={0.5} /></> : null}
        {base.kind === 'impermeabile' ? <><path d="M2,-384 L4,-150" stroke={INK} strokeWidth={4} /><path d="M-48,-258 H52" stroke="#6B4A2B" strokeWidth={10} /></> : null}
        {base.kind === 'tuta' ? <path d="M-6,-380 V-230" stroke={INK} strokeWidth={3} opacity={0.4} /> : null}
        {base.kind === 'camice' ? <path d="M4,-384 L4,-150" stroke={INK} strokeWidth={3.5} /> : null}
        {bandana ? <path d="M-8,-392 Q14,-380 34,-392 L14,-350 Z" fill={bandana} stroke={INK} strokeWidth={3.5} strokeLinejoin="round" /> : null}
        {/* gamba davanti */}
        <Limb pts={legF} w={34} col={pants} />
        {shoe(legF)}
        {/* collo e testa */}
        <rect x={-6} y={-404} width={22} height={30} fill={pelle} stroke={INK} strokeWidth={4} />
        <g transform={`rotate(${p.head || 0} 4 -400)`}>
          {long ? <path d="M-46,-470 Q-60,-380 -40,-350 L30,-350 Q20,-420 40,-470 Z" fill={capelli} stroke={INK} strokeWidth={4.5} /> : null}
          {base.kind === 'cappuccio' ? <path d="M-58,-430 Q-62,-500 6,-504 Q66,-500 62,-430 Q58,-386 30,-384 L-30,-384 Q-58,-392 -58,-430 Z" fill={top} stroke={INK} strokeWidth={5} /> : null}
          <path d="M-40,-440 Q-42,-486 6,-488 Q52,-486 50,-438 Q50,-404 34,-394 Q10,-384 -14,-390 Q-40,-400 -40,-440 Z" fill={pelle} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <ellipse cx={-30} cy={-436} rx={9} ry={13} fill={pelle} stroke={INK} strokeWidth={4} />
          {/* capelli */}
          {base.kind !== 'cappuccio' && !cappello ? <path d="M-42,-446 Q-44,-496 8,-494 Q56,-494 52,-452 Q30,-474 2,-468 Q-22,-472 -30,-450 Z" fill={capelli} stroke={INK} strokeWidth={4.5} strokeLinejoin="round" /> : null}
          {barba ? <path d="M-34,-428 Q-30,-386 10,-384 Q42,-388 48,-420 Q30,-404 6,-406 Q-20,-404 -34,-428 Z" fill={capelli} stroke={INK} strokeWidth={3.5} /> : null}
          <g transform="translate(10 -438)"><Faccia mood={mood} blink={frame % 100 < 4} pelle={pelle} /></g>
          {baffi ? <path d="M22,-414 Q34,-422 46,-414 Q34,-410 22,-414 Z" fill={capelli} stroke={INK} strokeWidth={3} /> : null}
          <circle cx={-8} cy={-412} r={8} fill="#F29A8A" opacity={0.45} />
          {/* cappelli */}
          {cappello === 'berretto' || (!cappello && tipo === 'ragazzo') ? <g transform="translate(4 -470)"><path d="M-46,10 Q-46,-34 4,-36 Q50,-34 50,8 Z" fill={acc === '#F2C14E' ? top : acc} stroke={INK} strokeWidth={4.5} /><path d="M40,4 Q84,0 92,12 Q64,18 40,14 Z" fill={acc === '#F2C14E' ? top : acc} stroke={INK} strokeWidth={4.5} strokeLinejoin="round" /></g> : null}
          {cappello === 'bandana' || (bandana && tipo === 'ragazzo' && cappello !== 'berretto' && false) ? <g transform="translate(4 -470)"><path d="M-46,14 Q-46,-30 4,-34 Q50,-30 50,12 Q4,0 -46,14 Z" fill={bandana || acc} stroke={INK} strokeWidth={4.5} /><path d="M-44,8 L-70,24 L-60,0 Z" fill={bandana || acc} stroke={INK} strokeWidth={3.5} /></g> : null}
          {cappello === 'borsalino' || (!cappello && (tipo === 'mafioso' || tipo === 'detective')) ? <g transform="translate(4 -474)"><ellipse cx={0} cy={8} rx={66} ry={12} fill={tipo === 'detective' ? '#8A6D45' : '#1A1A1A'} stroke={INK} strokeWidth={4.5} /><path d="M-38,8 Q-40,-36 -12,-40 Q4,-30 18,-40 Q44,-36 40,8 Z" fill={tipo === 'detective' ? '#9C7C50' : '#222'} stroke={INK} strokeWidth={4.5} /><path d="M-38,0 Q2,8 40,0" stroke={acc === '#F2C14E' ? '#7A1F1F' : acc} strokeWidth={8} fill="none" /></g> : null}
          {!cappello && tipo === 'poliziotto' ? <g transform="translate(4 -472)"><path d="M-46,-20 Q4,-52 54,-20 L44,8 H-38 Z" fill={top} stroke={INK} strokeWidth={4.5} /><path d="M-38,8 H44 L60,22 Q10,28 -30,18 Z" fill="#111" stroke={INK} strokeWidth={4} /><circle cx={6} cy={-14} r={8} fill="#E8C14A" stroke={INK} strokeWidth={2.5} /></g> : null}
        </g>
        {/* attrezzi delle azioni nuove (davanti al corpo, dietro la mano) */}
        {p.fx === 'scrivania' || p.fx === 'banco' ? (
          <g>
            <rect x={40} y={-296} width={300} height={22} rx={4} fill="#6A4A2E" stroke={INK} strokeWidth={5} />
            <path d="M60,-274 V-6 M320,-274 V-6" stroke={INK} strokeWidth={10} />
            {p.fx === 'scrivania' ? (
              <g>
                <path d="M120,-300 H270 L262,-296 H128 Z" fill="#3A3D44" stroke={INK} strokeWidth={4} />
                <g transform="translate(236 -300) rotate(-12)">
                  <rect x={0} y={-130} width={110} height={130} rx={8} fill="#2A2D34" stroke={INK} strokeWidth={5} />
                  <rect x={9} y={-121} width={92} height={110} fill="#0A1E14" />
                  {Array.from({length: 7}).map((_, i) => {
                    const yy = -24 - ((Math.floor((p.fxP || 0) * 8) + i) % 7) * 14;
                    return <rect key={i} x={16 + (i % 3) * 6} y={yy} width={20 + ((i * 37 + Math.floor((p.fxP || 0) * 8) * 13) % 56)} height={7} fill={i % 3 === 0 ? '#F2C14E' : '#39FF88'} />;
                  })}
                </g>
              </g>
            ) : (
              <g>
                <rect x={140} y={-330} width={84} height={36} rx={6} fill="#1A1A1A" stroke={INK} strokeWidth={4} />
                <rect x={148} y={-324} width={68} height={24} fill="#2E7D4F" />
                {[0, 1, 2, 3].map((i) => <rect key={i} x={153 + i * 16} y={-319} width={10} height={12} fill="#E8C14A" />)}
                <rect x={232} y={-312} width={70} height={18} rx={3} fill="#2A2A2A" stroke={INK} strokeWidth={3} />
                <path d="M240,-303 H294" stroke="#888" strokeWidth={4} />
                {((p.fxP || 0) * 3) % 1 < 0.3 ? Array.from({length: 6}).map((_, i) => <path key={i} d={`M190,-318 l${Math.cos(i) * 26},${-14 - Math.abs(Math.sin(i * 2)) * 22}`} stroke="#FFD94A" strokeWidth={4} strokeLinecap="round" />) : null}
              </g>
            )}
          </g>
        ) : null}
        {p.fx === 'messaggi' ? (
          <g>
            <rect x={128} y={-372} width={34} height={58} rx={7} fill="#1A1A1A" stroke={INK} strokeWidth={4} />
            <rect x={133} y={-366} width={24} height={44} fill="#3A5A7A" />
            {[0, 1].map((k) => { const q = ((p.fxP || 0) * 0.9 + k * 0.5) % 1; return (
              <g key={k} opacity={1 - q} transform={`translate(${150 + 30 * q} ${-390 - 120 * q})`}>
                <rect x={-26} y={-16} width={52} height={28} rx={12} fill={k ? '#2E8B57' : '#3D7BE0'} stroke={INK} strokeWidth={3} />
                <path d="M-14,-2 H14" stroke="white" strokeWidth={4} strokeLinecap="round" />
              </g>); })}
          </g>
        ) : null}
        {p.fx === 'flash' ? (
          <g>
            <rect x={196} y={-410} width={26} height={46} rx={6} fill="#1A1A1A" stroke={INK} strokeWidth={4} />
            {((p.fxP || 0) % 1.1) < 0.18 ? <circle cx={222} cy={-404} r={60} fill="white" opacity={0.85} /> : null}
          </g>
        ) : null}
        {/* braccio davanti */}
        <Limb pts={armF} w={24} col={sleeve} />
        {hand(armF)}
        {prop === 'telefono' ? <rect x={armF[2][0] - 8} y={armF[2][1] - 30} width={16} height={40} rx={5} fill="#222" stroke={INK} strokeWidth={3} /> : null}
        {prop === 'soldi' ? <g transform={`translate(${armF[2][0] + 10} ${armF[2][1] - 6})`}><rect x={-22} y={-14} width={44} height={26} rx={3} fill="#5FAF5F" stroke={INK} strokeWidth={3} /><text x={0} y={4} textAnchor="middle" fontFamily="Anton" fontSize={18} fill={INK}>$</text></g> : null}
        {prop === 'valigetta' ? <g transform={`translate(${armF[2][0]} ${armF[2][1] + 26})`}><rect x={-30} y={-18} width={60} height={42} rx={5} fill="#5B3A1E" stroke={INK} strokeWidth={4} /><path d="M-10,-18 V-28 H10 V-18" fill="none" stroke={INK} strokeWidth={4} /></g> : null}
        {prop === 'manette' || p.fx === 'manette' ? <g transform={`translate(${(armF[2][0] + armB[2][0]) / 2} ${(armF[2][1] + armB[2][1]) / 2})`} fill="none" stroke="#B8C2CC" strokeWidth={6}><circle cx={-10} cy={0} r={11} /><circle cx={12} cy={0} r={11} /></g> : null}
        {prop === 'giornale' ? <g transform={`translate(${armF[2][0] + 18} ${armF[2][1] - 40}) rotate(-6)`}><rect x={-30} y={-40} width={64} height={80} fill="#F4F1EA" stroke={INK} strokeWidth={3.5} /><rect x={-22} y={-32} width={48} height={12} fill={INK} /></g> : null}
        {prop === 'computer' ? <g transform={`translate(${armF[2][0] + 20} ${armF[2][1] - 10})`}><rect x={-44} y={-50} width={88} height={56} rx={6} fill="#2A2D34" stroke={INK} strokeWidth={4} /><rect x={-36} y={-42} width={72} height={40} fill="#0E1A12" />{[0, 1, 2].map((i) => <rect key={i} x={-30} y={-36 + i * 12} width={20 + ((frame + i * 7) % 40)} height={5} fill="#39FF88" />)}</g> : null}
      </g>
    </g>
  );
};

// punto della mano davanti (per il POW!), in coordinate del personaggio non girato
export const manoDavanti = (p: PosaC): [number, number] => {
  const el = step(34, -366, p.fa, 92);
  const h = step(el[0], el[1], p.fa + p.fe, 84);
  const a = rad(p.lean), x = h[0], y = h[1];
  return [p.dx + x * Math.cos(a) - y * Math.sin(a), p.dy + x * Math.sin(a) + y * Math.cos(a)];
};

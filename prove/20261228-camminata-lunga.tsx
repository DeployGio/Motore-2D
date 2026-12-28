// "La camminata più lunga del mondo" (Mappamondo, notte 28/12): diorama di carta che scorre. L'omino cammina sempre, il
// paesaggio sotto i suoi piedi cambia (Città del Capo, savana, notte coi leoni, Sahara, piramidi, Caucaso, Siberia, Magadan,
// Roma) come una pagina che entra da destra; in alto la mappa di carta con la rotta vera e il contatore di giorni e km.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile} from 'remotion';
import {geoMercator, geoPath, geoDistance, geoInterpolate} from 'd3-geo';
import {SuMisuraProps, W, H, useT, tra, molla, quando} from './kit';
import {caso} from './scena';
import {CopertinaProps, Titolone} from './copertina';
import {Omino, AspettoOmino} from './omino';

const INK = '#2B1B17', G = 1120; // linea di terra
const io = Easing.inOut(Easing.cubic);
const K = (t: number, k: [number, number][], e = io) => interpolate(t, k.map((x) => x[0]), k.map((x) => x[1]), {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
type P = [number, number];
const ROTTA: P[] = [[18.42, -33.92], [22.6, -32.3], [26.2, -29.1], [25.9, -24.65], [27.5, -21.2], [25.85, -17.9], [28.3, -15.4], [33.4, -8.9], [35.7, -6.2], [32.9, -2.5], [32.6, 0.35], [31.6, 4.85], [31.7, 9.5], [32.5, 15.6], [30.5, 19.2], [32.9, 24.1], [31.25, 30.05],
  [34.8, 29.5], [35.9, 31.95], [36.3, 33.5], [37.1, 36.2], [41.3, 39.9], [44.8, 41.7], [44.7, 43], [44.5, 48.7], [50.2, 53.2], [61.4, 55.2], [73.4, 55], [82.9, 55], [92.9, 56], [104.3, 52.3], [113.5, 52], [124, 54], [129.7, 62], [143.2, 64.6], [150.8, 59.6]];
const ROMA: P[] = [[12.5, 41.9], [13.8, 45.6], [19, 47.5], [24, 49.8], [30.5, 50.5], [37.6, 55.7], [50.2, 55.2], [61.4, 55.2]];
const cum = (r: P[]) => { const c = [0]; for (let i = 1; i < r.length; i++) c.push(c[i - 1] + geoDistance(r[i - 1], r[i])); return c.map((x) => x / c[c.length - 1]); };
const CR = cum(ROTTA);
const fraz = (lon: number, lat: number) => { let b = 0, m = 9; ROTTA.forEach((p, i) => { const d = geoDistance(p, [lon, lat]); if (d < m) { m = d; b = i; } }); return CR[b]; };
const punto = (r: P[], c: number[], f: number): P => { let i = c.findIndex((x) => x >= f); if (i <= 0) return f <= 0 ? r[0] : r[r.length - 1]; return geoInterpolate(r[i - 1], r[i])((f - c[i - 1]) / (c[i] - c[i - 1] || 1)) as P; };
const tratto = (r: P[], c: number[], f: number): P[] => [...r.filter((_, i) => c[i] < f), punto(r, c, f)];

// ------------------------------------------------------------------------------------------------ pezzi di carta
/** sagoma di carta: ombra sotto, bordo chiaro da ritaglio */
const Carta: React.FC<{d: string; f: string; o?: number; bordo?: string}> = ({d, f, o = 0.28, bordo = '#FFF6E2'}) => <g>
  <path d={d} transform="translate(7,-10)" fill="#1B0F0A" opacity={o} /><path d={d} fill={f} stroke={bordo} strokeWidth={5} strokeLinejoin="round" /></g>;
/** profilo ondulato che scorre e si ripete */
const colline = (y: number, amp: number, passo: number, x0: number, seme: number, aguzze = false) => {
  const n0 = Math.floor(x0 / passo) - 1; let d = `M${n0 * passo - x0 - 20},2000`;
  for (let i = n0; i * passo - x0 < W + passo * 2; i++) { const x = i * passo - x0, a = y - amp * (0.35 + 0.65 * caso(((i % 97) + 97) % 97 + seme)), b = y + amp * 0.2 * caso(((i % 89) + 89) % 89 + seme + 5);
    d += aguzze ? ` L${x},${b} L${x + passo * 0.5},${a}` : ` L${x},${b} Q${x + passo * 0.5},${2 * a - b} ${x + passo},${y + amp * 0.2 * caso((((i + 1) % 89) + 89) % 89 + seme + 5)}`; }
  return `${d} L${W + 400},2000 Z`;
};
/** oggetti ripetuti lungo la strada: x sullo schermo con parallasse */
const lungo = (sc: number, passo: number, seme: number, el: (i: number, x: number) => React.ReactNode, sposta = 0.5) => {
  const n0 = Math.floor((sc - 400) / passo); return Array.from({length: Math.ceil((W + 1100) / passo)}).map((_, k) => { const i = n0 + k, j = ((i % 101) + 101) % 101; return <React.Fragment key={i}>{el(j, i * passo + caso(j + seme) * passo * sposta - sc)}</React.Fragment>; }); };

const Acacia: React.FC<{k?: number; c?: string}> = ({k = 1, c = '#6B8E3A'}) => <g transform={`scale(${k})`}><path d="M-9,0 C-4,-90 -10,-130 -44,-190 M2,-110 C10,-150 30,-170 52,-196 M-9,0 C2,-80 0,-150 4,-200" stroke="#4E3423" strokeWidth={14} fill="none" strokeLinecap="round" />
  <Carta d="M-150,-190 C-140,-236 -70,-248 -40,-240 C-10,-270 60,-268 84,-240 C130,-244 160,-216 150,-190 C90,-178 -90,-178 -150,-190 Z" f={c} /></g>;
const Elefante: React.FC<{t: number; k?: number; c?: string}> = ({t, k = 1, c = '#8E97A6'}) => { const g = (f: number) => Math.sin(t * 3.2 + f) * 13; const tr = Math.sin(t * 2.2) * 12;
  const gamba = (x: number, f: number, col: string) => <g transform={`translate(${x},-96) rotate(${g(f)})`}><path d="M-25,-20 H25 L22,94 H-22 Z" fill={col} stroke={INK} strokeWidth={6} strokeLinejoin="round" /><path d="M-15,88 h8 m5,0 h8" stroke="#F4E6CF" strokeWidth={6} strokeLinecap="round" /></g>;
  return <g transform={`scale(${k})`}>{gamba(-82, 1.5, '#6F7887')}{gamba(66, 4.6, '#6F7887')}
    <path d={`M-150,-190 q-26,40 -14,${80 + tr}`} stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" />
    <path d="M-150,-150 C-160,-270 -60,-300 20,-286 C90,-300 120,-250 116,-180 C112,-110 60,-88 -10,-88 C-90,-86 -142,-96 -150,-150 Z" fill={c} stroke={INK} strokeWidth={7} />
    <path d="M-130,-130 C-90,-92 40,-92 90,-124 C60,-94 20,-88 -20,-88 C-80,-88 -120,-96 -130,-130 Z" fill="#5D6675" opacity={0.6} />
    {gamba(-110, 4.6, c)}{gamba(36, 1.5, c)}
    <g transform={`rotate(${tr * 0.3} 110 -240)`}><path d={`M96,-300 C160,-330 220,-290 216,-226 C216,-190 206,-170 210,-120 C212,-90 ${220 + tr},-70 ${238 + tr},-66 C${226 + tr},-44 ${190 + tr},-48 182,-86 C176,-120 180,-150 162,-170 C120,-170 84,-210 96,-300 Z`} fill={c} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
      <path d="M170,-176 C186,-150 214,-146 238,-160 C214,-168 200,-180 194,-196 Z" fill="#FFF6E2" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <path d={`M120,-300 C60,-330 20,-290 30,-226 C36,-186 70,-170 104,-190 C130,-210 136,-260 120,-300 Z`} fill="#A7B0BE" stroke={INK} strokeWidth={7} transform={`rotate(${Math.sin(t * 2.6) * 7} 118 -290)`} /><circle cx={166} cy={-252} r={8} fill={INK} /><circle cx={169} cy={-255} r={3} fill="#fff" /></g></g>; };
const Giraffa: React.FC<{t: number; k?: number}> = ({t, k = 1}) => { const c = '#E8B45A', g = (f: number) => Math.sin(t * 2.8 + f) * 9, col = Math.sin(t * 1.5) * 3;
  const gm = (x: number, f: number) => <g transform={`translate(${x},-190) rotate(${g(f)})`}><path d="M-13,-10 H13 L8,188 H-8 Z" fill={c} stroke={INK} strokeWidth={6} strokeLinejoin="round" /></g>;
  return <g transform={`scale(${k})`}>{gm(-58, 2)}{gm(48, 5)}<path d="M-90,-190 C-96,-270 -20,-282 40,-296 L70,-190 C40,-160 -60,-160 -90,-190 Z" fill={c} stroke={INK} strokeWidth={7} strokeLinejoin="round" />{gm(-76, 5)}{gm(30, 2)}
    <g transform={`rotate(${col} 40 -240)`}><path d="M22,-280 L88,-520 L122,-508 L72,-220 Z" fill={c} stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M84,-548 C96,-566 122,-560 134,-544 L176,-514 C180,-498 160,-490 142,-494 L100,-498 C84,-506 78,-530 84,-548 Z" fill={c} stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M96,-556 V-584 M112,-558 V-586" stroke={INK} strokeWidth={8} strokeLinecap="round" /><circle cx={122} cy={-530} r={6} fill={INK} />
      {[[84, -470], [76, -420], [92, -380], [62, -350], [76, -310], [54, -290]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={11} fill="#A5642A" />)}</g>{[[-60, -230], [-26, -250], [8, -236], [-40, -198], [0, -196], [36, -210]].map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx={15} ry={12} fill="#A5642A" />)}</g>; };
const Leone: React.FC<{t: number; k?: number}> = ({t, k = 1}) => <g transform={`scale(${k})`}>
  <path d={`M-120,-90 C-180,-90 -190,${-150 + Math.sin(t * 3) * 14} -166,${-170 + Math.sin(t * 3) * 14}`} stroke={INK} strokeWidth={17} fill="none" strokeLinecap="round" /><path d={`M-120,-90 C-180,-90 -190,${-150 + Math.sin(t * 3) * 14} -166,${-170 + Math.sin(t * 3) * 14}`} stroke="#D99A45" strokeWidth={8} fill="none" strokeLinecap="round" /><circle cx={-164} cy={-176 + Math.sin(t * 3) * 14} r={15} fill="#7A3F1C" stroke={INK} strokeWidth={5} />
  {[-96, -58, 34, 66].map((x, i) => <path key={i} d={`M${x - 15},-60 H${x + 15} L${x + 13},-8 H${x + 26} V0 H${x - 13} Z`} fill={i % 2 ? '#E0A24C' : '#B97C34'} stroke={INK} strokeWidth={6} strokeLinejoin="round" />)}
  <path d="M-126,-70 C-134,-136 -70,-148 0,-144 C60,-142 90,-120 84,-72 C70,-44 -110,-44 -126,-70 Z" fill="#E0A24C" stroke={INK} strokeWidth={7} />
  <g transform={`rotate(${Math.sin(t * 1.7) * 4} 84 -140)`}><path d={Array.from({length: 14}).map((_, i) => { const a = i / 14 * 6.283, b = (i + 0.5) / 14 * 6.283; return `${i ? 'L' : 'M'}${84 + Math.cos(a) * 66},${-150 + Math.sin(a) * 66} L${84 + Math.cos(b) * 86},${-150 + Math.sin(b) * 86}`; }).join(' ') + ' Z'} fill="#8E4B1F" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    <circle cx={52} cy={-196} r={15} fill="#E0A24C" stroke={INK} strokeWidth={5} /><circle cx={116} cy={-196} r={15} fill="#E0A24C" stroke={INK} strokeWidth={5} /><circle cx={84} cy={-150} r={50} fill="#F0B65E" stroke={INK} strokeWidth={6} />
    {[64, 104].map((x) => <g key={x}><ellipse cx={x} cy={-162} rx={10} ry={11} fill="#FFF3A0" stroke={INK} strokeWidth={4} /><circle cx={x - 3} cy={-161} r={4.5} fill={INK} /></g>)}<path d="M48,-184 L72,-176 M120,-184 L96,-176" stroke={INK} strokeWidth={6} strokeLinecap="round" />
    <path d="M72,-144 H96 L84,-130 Z" fill="#5A2A1C" stroke={INK} strokeWidth={4} strokeLinejoin="round" /><path d={`M62,-124 Q84,${-112 + Math.sin(t * 5) * 5} 106,-124 L98,-110 H70 Z`} fill="#7A1F22" stroke={INK} strokeWidth={4} strokeLinejoin="round" /><path d="M68,-121 l4,9 l5,-8 M100,-121 l-4,9 l-5,-8" fill="#fff" stroke="#fff" strokeWidth={2} /></g></g>;
const Cammello: React.FC<{t: number; k?: number}> = ({t, k = 1}) => { const c = '#C98F4E', g = (f: number) => Math.sin(t * 3 + f) * 12, gm = (x: number, f: number, col: string) => <g transform={`translate(${x},-120) rotate(${g(f)})`}><path d="M-14,-14 H14 L8,118 H18 V124 H-12 Z" fill={col} stroke={INK} strokeWidth={6} strokeLinejoin="round" /></g>;
  return <g transform={`scale(${k})`}>{gm(-70, 2, '#9E6B34')}{gm(56, 5, '#9E6B34')}<path d="M-110,-130 C-120,-190 -90,-200 -70,-196 C-60,-250 -10,-252 0,-200 C10,-196 24,-198 34,-204 C60,-190 90,-170 110,-150 C130,-140 140,-200 146,-250 C150,-284 176,-290 196,-280 L232,-262 C236,-246 214,-240 196,-244 L182,-246 C178,-180 160,-110 110,-104 C40,-92 -90,-92 -110,-130 Z" fill={c} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
    {gm(-88, 5, c)}{gm(38, 2, c)}<path d="M-84,-194 L-6,-200 L4,-130 H-86 Z" fill="#C8372D" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><path d="M-84,-168 L0,-172 M-85,-146 H2" stroke="#FFD36A" strokeWidth={7} /><circle cx={190} cy={-268} r={5} fill={INK} /><path d="M166,-286 l-4,-16 l14,10" fill={c} stroke={INK} strokeWidth={5} strokeLinejoin="round" /></g>; };
const Abete: React.FC<{k?: number; neve?: boolean}> = ({k = 1, neve = true}) => <g transform={`scale(${k})`}><rect x={-11} y={-50} width={22} height={50} fill="#5B3B26" stroke={INK} strokeWidth={5} />{[0, 1, 2].map((i) => <g key={i} transform={`translate(0,${-40 - i * 74}) scale(${1 - i * 0.22})`}><path d="M-92,0 L0,-140 L92,0 Q46,-18 0,0 Q-46,-18 -92,0 Z" fill="#2F6B58" stroke={INK} strokeWidth={6} strokeLinejoin="round" />{neve ? <path d="M-62,-46 L0,-140 L62,-46 Q34,-66 20,-44 Q0,-70 -20,-44 Q-36,-64 -62,-46 Z" fill="#fff" /> : null}</g>)}</g>;
const Cartello: React.FC<{a: string; b?: string; c?: string; k?: number; w?: number}> = ({a, b, c = '#2F7D4F', k = 1, w = 300}) => <g transform={`scale(${k})`}><path d="M-9,0 V-240 H9 V0 Z" fill="#8A6A4F" stroke={INK} strokeWidth={6} /><rect x={-w / 2} y={-330} width={w} height={b ? 128 : 96} rx={16} fill={c} stroke={INK} strokeWidth={8} /><rect x={-w / 2 + 11} y={-319} width={w - 22} height={(b ? 128 : 96) - 22} rx={9} fill="none" stroke="#fff" strokeWidth={5} />
  <text x={0} y={b ? -266 : -262} textAnchor="middle" fontFamily="Anton" fontSize={50} fill="#fff">{a}</text>{b ? <text x={0} y={-220} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={28} fill="#FFE9A8">{b}</text> : null}</g>;
const Nuvole: React.FC<{sc: number; c?: string; y?: number}> = ({sc, c = '#fff', y = 760}) => <>{lungo(sc * 0.12, 420, 3, (i, x) => <g transform={`translate(${x},${y - caso(i) * 90}) scale(${0.6 + caso(i + 3) * 0.5})`}><Carta f={c} d="M-120,20 C-150,-20 -100,-50 -74,-40 C-60,-90 20,-90 36,-46 C70,-70 120,-40 104,-8 C140,0 130,30 100,30 H-96 Z" o={0.12} /></g>)}</>;
const Terra: React.FC<{sc: number; c: string; c2: string; seme: number; erba?: string}> = ({sc, c, c2, seme, erba}) => <g>
  <path d={`M-20,${G - 26} ${Array.from({length: 13}).map((_, i) => `L${i * 90 + 25},${G - 26 + Math.sin(i * 2.1 + Math.floor(sc / 90) * 0) * 3}`).join(' ')} L1100,2000 L-20,2000 Z`} fill={c} stroke="#FFF6E2" strokeWidth={6} />
  <rect x={-20} y={G + 118} width={1120} height={900} fill={c2} /><path d={`M-20,${G + 118} H1100`} stroke="#FFF6E2" strokeWidth={6} opacity={0.8} />
  {lungo(sc, 170, seme, (i, x) => <ellipse cx={x} cy={G + 14 + caso(i + 3) * 86} rx={22 + caso(i) * 30} ry={8} fill={c2} opacity={0.75} />)}
  {lungo(sc * 1.25, 230, seme + 9, (i, x) => <ellipse cx={x} cy={G + 190 + caso(i + 13) * 560} rx={60 + caso(i) * 80} ry={16} fill="#1B0F0A" opacity={0.12} />)}
  {erba ? lungo(sc, 120, seme + 20, (i, x) => <path d={`M${x - 14},${G - 20} l-9,-32 M${x},${G - 20} l2,-44 M${x + 12},${G - 20} l13,-30`} stroke={erba} strokeWidth={8} strokeLinecap="round" fill="none" />) : null}</g>;
const Cielo: React.FC<{a: string; b: string; id: string}> = ({a, b, id}) => <><defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={a} /><stop offset="1" stopColor={b} /></linearGradient></defs><rect x={-20} width={W + 40} height={1200} fill={`url(#${id})`} /></>;
const Neve: React.FC<{t: number; n?: number; v?: number}> = ({t, n = 110, v = 520}) => <>{Array.from({length: n}).map((_, i) => { const x = ((caso(i) * 1300 - t * v * (0.6 + caso(i + 2))) % 1300 + 1300) % 1300 - 100, y = (caso(i + 40) * 1700 + t * 260 * (0.5 + caso(i + 7))) % 1700 + 60; return <circle key={i} cx={x} cy={y} r={3 + caso(i + 9) * 8} fill="#fff" opacity={0.9} />; })}</>;

type Tappa = 'capo' | 'elefanti' | 'leoni' | 'sahara' | 'piramidi' | 'caucaso' | 'siberia' | 'magadan' | 'roma';
const Paesaggio: React.FC<{q: Tappa; t: number; u: number; T: any}> = ({q, t, u, T}) => {
  const sc = u * 250 + 60;
  if (q === 'capo') return <g><Cielo id="c1" a="#49A9E8" b="#D7F2F7" /><circle cx={860} cy={770} r={54} fill="#FFD85A" stroke="#FFF6E2" strokeWidth={6} /><Nuvole sc={sc + t * 60} />
    <g transform={`translate(${-u * 26},0)`}><Carta d="M-60,1130 L60,960 L150,850 L214,800 L820,794 L880,850 L960,930 L1240,1130 Z" f="#7C8FA6" /><path d="M214,806 L250,900 L300,810 L350,930 L420,806 L470,910 L540,802 L600,930 L660,800 L720,900 L790,800" stroke="#5F7189" strokeWidth={12} fill="none" strokeLinejoin="round" /><path d="M200,806 C320,780 700,776 836,800 C700,816 330,820 200,806 Z" fill="#fff" opacity={0.92} /></g>
    <Carta d={colline(1030, 90, 330, sc * 0.35, 4)} f="#7DB36B" /><path d={`M-20,1066 H1100 V1130 H-20 Z`} fill="#2C8FC0" stroke="#FFF6E2" strokeWidth={5} />{lungo(sc * 0.5, 150, 2, (i, x) => <path d={`M${x},1092 q18,-13 36,0 t36,0`} stroke="#BDEBFA" strokeWidth={6} fill="none" />)}
    {lungo(sc * 0.75, 260, 7, (i, x) => <g transform={`translate(${x},${G - 24})`}><rect x={-50} y={-92} width={100} height={92} fill={['#F2A65A', '#E86A5C', '#7CC2C9', '#F6D36B'][i % 4]} stroke={INK} strokeWidth={6} /><path d="M-60,-92 L0,-136 L60,-92 Z" fill="#fff" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><rect x={-14} y={-46} width={28} height={46} fill="#7A4A25" stroke={INK} strokeWidth={5} /></g>)}
    <Terra sc={sc} c="#D9A766" c2="#B07C45" seme={5} erba="#6C9A48" /><g transform={`translate(${900 - u * 120},${G - 14})`}><Cartello a="CITTÀ DEL CAPO" b="Sudafrica · km 0" w={380} k={0.82} /></g></g>;
  if (q === 'elefanti') return <g><Cielo id="c2" a="#F7A24B" b="#FFE9A8" /><circle cx={250} cy={860} r={110} fill="#FFF0B8" stroke="#FFF6E2" strokeWidth={6} /><Nuvole sc={sc + t * 40} c="#FFF3D6" /><Carta d={colline(1010, 110, 420, sc * 0.2, 14)} f="#D98E4A" />
    {lungo(sc * 0.45, 330, 17, (i, x) => <g transform={`translate(${x},1050)`}><Acacia k={0.62 + caso(i) * 0.25} c="#8C9A3F" /></g>)}<Carta d={colline(1078, 40, 360, sc * 0.6, 24)} f="#E3B252" />
    <g transform={`translate(${1010 - u * 78},${G - 22})`}><Elefante t={t} k={-1 * 0.98} c="#8E97A6" /></g>
    <Terra sc={sc} c="#E8BE62" c2="#C48F3E" seme={15} erba="#A8822E" /><g transform={`translate(${1090 - u * 84},${G + 26}) scale(1,1)`}><g transform="scale(-0.5,0.5)"><Elefante t={t + 1} c="#A3ACBA" /></g></g></g>;
  if (q === 'leoni') return <g><Cielo id="c3" a="#0E1440" b="#4B3B7C" />{Array.from({length: 70}).map((_, i) => <circle key={i} cx={caso(i) * 1080} cy={640 + caso(i + 60) * 330} r={1.5 + caso(i + 90) * 3.5} fill="#FFF6D0" opacity={0.4 + 0.6 * Math.abs(Math.sin(t * 2.5 + i))} />)}
    <circle cx={180} cy={790} r={52} fill="#FFF6D0" stroke="#fff" strokeWidth={5} /><circle cx={202} cy={776} r={44} fill="#1E2050" />
    <Carta d="M240,1130 L520,900 C560,868 640,868 680,900 L980,1130 Z" f="#3B3F73" /><path d="M520,902 C560,868 640,868 680,902 L650,926 L616,908 L586,932 L556,910 Z" fill="#fff" />
    <Carta d={colline(1070, 50, 380, 60, 34)} f="#2C3A55" /><g transform={`translate(90,${G - 40})`}><Acacia k={0.95} c="#2E4B3A" /></g><g transform={`translate(1000,${G - 40})`}><Giraffa t={t * 0.5} k={-0.5} /></g>
    <Terra sc={60} c="#6B5A54" c2="#463A44" seme={25} erba="#8A7A5C" />
    <circle cx={330} cy={G - 100} r={270} fill="#FFC861" opacity={0.16 + 0.04 * Math.sin(t * 9)} /><g transform={`translate(330,${G - 14})`}><path d="M-190,0 L0,-250 L190,0 Z" fill="#F08A3C" stroke={INK} strokeWidth={9} strokeLinejoin="round" /><path d="M-190,0 L0,-250 L-70,0 Z" fill="#C5642A" /><path d="M-64,0 L0,-186 L74,0 Z" fill="#FFE9A0" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M0,-250 V-284" stroke={INK} strokeWidth={9} strokeLinecap="round" /></g>
    <g transform={`translate(${K(u, [[0.2, 1150], [1.5, 800]])},${G - 4})`}><g transform="scale(-1.05,1.05)"><Leone t={t} /></g></g></g>;
  if (q === 'sahara') return <g><Cielo id="c4" a="#F2B04A" b="#FFF0C2" /><circle cx={800} cy={800} r={78} fill="#FFFBE6" stroke="#FFD85A" strokeWidth={12} /><circle cx={800} cy={800} r={140 + 8 * Math.sin(t * 4)} fill="#FFFBE6" opacity={0.3} />
    <Carta d={colline(1000, 130, 520, sc * 0.18, 44)} f="#E9B96A" /><Carta d={colline(1050, 100, 460, sc * 0.36, 51)} f="#DDA24F" />
    <path d={`M-20,1066 C200,1050 420,1086 640,1066 C860,1048 980,1078 1100,1062 V1110 H-20 Z`} fill="#3BA7C9" stroke="#FFF6E2" strokeWidth={6} />{lungo(sc * 0.6, 170, 4, (i, x) => <path d={`M${x},1088 q18,-12 36,0 t36,0`} stroke="#D5F5FF" strokeWidth={6} fill="none" />)}
    {lungo(sc * 0.7, 300, 47, (i, x) => <g transform={`translate(${x},${G - 26}) scale(${0.75 + caso(i) * 0.3})`}><path d="M-9,0 C0,-70 -10,-120 6,-180" stroke={INK} strokeWidth={24} fill="none" strokeLinecap="round" /><path d="M-9,0 C0,-70 -10,-120 6,-180" stroke="#8A5A34" strokeWidth={13} fill="none" strokeLinecap="round" />{[-150, -110, -60, -20, 24].map((a) => <path key={a} transform={`translate(6,-182) rotate(${a + 60 + Math.sin(t * 2 + i) * 3})`} d="M0,0 C30,-34 76,-30 104,4 C70,-6 34,0 0,8 Z" fill="#4F9A46" stroke={INK} strokeWidth={5} strokeLinejoin="round" />)}</g>)}
    <Terra sc={sc} c="#F0CC82" c2="#D6A353" seme={35} />{[0, 1].map((i) => <g key={i} transform={`translate(${860 + i * 300 - u * 74},${G + 8})`}><g transform="scale(-0.86,0.86)"><Cammello t={t + i} /></g></g>)}
    {Array.from({length: 20}).map((_, i) => { const x = ((caso(i) * 1400 - t * 560) % 1400 + 1400) % 1400 - 160; return <path key={i} d={`M${x},${800 + caso(i + 9) * 330} q40,-14 90,0`} stroke="#FFF3CF" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.6} />; })}</g>;
  if (q === 'piramidi') return <g><Cielo id="c5" a="#5DB6E6" b="#FFF0C8" /><circle cx={190} cy={760} r={58} fill="#FFE27A" stroke="#FFF6E2" strokeWidth={6} /><Nuvole sc={sc + t * 40} y={740} />
    <g transform={`translate(${-u * 34},0)`}>{[[300, 1070, 210, '#D9A24A'], [960, 1080, 260, '#CF9440'], [640, 1096, 350, '#E9B95C']].map(([x, y, h, c], i) => <g key={i} transform={`translate(${x},${y})`}><Carta d={`M0,${-(h as number)} L${(h as number) * 0.86},0 H${-(h as number) * 0.86} Z`} f={c as string} /><path d={`M0,${-(h as number)} L${(h as number) * 0.86},0 H${(h as number) * 0.2} Z`} fill="#8E5F22" opacity={0.45} />{Array.from({length: 7}).map((_, r) => { const k = (r + 1) / 8; return <path key={r} d={`M${-(h as number) * 0.86 * k},${-(h as number) * (1 - k)} H${(h as number) * 0.86 * k}`} stroke="#8E5F22" strokeWidth={4} opacity={0.5} />; })}</g>)}</g>
    <Carta d={colline(1096, 34, 420, sc * 0.6, 61)} f="#E6BC6E" /><g transform={`translate(${1010 - u * 110},${G - 18}) scale(0.8)`}><g transform="scale(-1,1)"><Cammello t={t} /></g></g><Terra sc={sc} c="#F0CC82" c2="#D6A353" seme={45} /></g>;
  if (q === 'caucaso') return <g><Cielo id="c6" a="#6FB7E8" b="#E9F6FF" /><Nuvole sc={sc * 1.6} y={760} /><Carta d={colline(1040, 260, 300, sc * 0.2, 71, true)} f="#8CA0BE" />
    <Carta d={colline(1080, 170, 260, sc * 0.4, 83, true)} f="#6D84A4" /><Carta d={colline(1080, 60, 330, sc * 0.62, 91)} f="#79A65A" />{lungo(sc * 0.8, 200, 57, (i, x) => <g transform={`translate(${x},${G - 26})`}><Abete k={0.5 + caso(i) * 0.25} neve={false} /></g>)}
    <Terra sc={sc} c="#A9B872" c2="#7E8F4E" seme={55} erba="#5F8A3C" />
    {[['SIRIA', T.siria, '#2F7D4F'], ['TURCHIA', T.turchia, '#B8322C'], ['GEORGIA', T.georgia, '#7A3FA0'], ['RUSSIA', T.russia, '#2B5DA8']].map(([n, a, c], i) => { const da = t - (a as number), x = 760 - Math.max(0, da) * 520, pz = molla(t, (a as number) - 0.15); return pz > 0.01 && x > -300 ? <g key={i} transform={`translate(${x},${G - 10}) scale(${pz})`}><Cartello a={n as string} c={c as string} w={270} k={0.92} /></g> : null; })}</g>;
  if (q === 'siberia') return <g><Cielo id="c7" a="#7FA0C4" b="#E4EFF8" /><circle cx={820} cy={800} r={46} fill="#FFF9E0" opacity={0.8} /><Carta d={colline(1030, 130, 420, sc * 0.2, 101, true)} f="#B9CCDF" />
    {lungo(sc * 0.4, 130, 67, (i, x) => <g transform={`translate(${x},1070)`}><Abete k={0.5 + caso(i) * 0.2} /></g>)}{lungo(sc * 0.75, 260, 77, (i, x) => <g transform={`translate(${x},${G - 22})`}><Abete k={0.85 + caso(i) * 0.3} /></g>)}
    <Terra sc={sc} c="#F4FAFF" c2="#CFDFEE" seme={65} />{lungo(sc, 260, 70, (i, x) => <rect x={x} y={G + 44} width={130} height={12} rx={6} fill="#8FA6BD" />)}
    <g transform={`translate(${1130 - Math.max(0, t - T.strada + 0.9) * 150},${G - 8}) scale(${molla(t, T.strada - 0.7)})`}><Cartello a="STRADA DELLE OSSA" b="Jakutsk → Magadan" w={450} c="#34495E" k={0.82} /></g></g>;
  if (q === 'magadan') return <g><Cielo id="c8" a="#6C7FC0" b="#FFD9C2" /><circle cx={760} cy={960} r={90} fill="#FFF0C8" stroke="#FFF6E2" strokeWidth={6} /><Nuvole sc={200 + t * 40} c="#FFE9E0" y={740} />
    <Carta d="M520,1130 L640,980 L720,1020 L850,900 L960,1000 L1140,930 V1130 Z" f="#A9B6D6" /><path d="M-20,1040 H1100 V1130 H-20 Z" fill="#3C78A8" stroke="#FFF6E2" strokeWidth={6} />{[0, 1, 2, 3, 4, 5].map((i) => <path key={i} transform={`translate(${((i * 210 + t * 14) % 1300) - 100},${1064 + (i % 3) * 20})`} d="M-50,0 L-28,-14 H36 L56,0 L30,10 H-34 Z" fill="#fff" stroke="#9FC4DD" strokeWidth={4} />)}
    {[60, 180, 290].map((x, i) => <g key={x} transform={`translate(${x},${G - 26})`}><rect x={-54} y={-150 - i * 24} width={108} height={150 + i * 24} fill={['#E0A878', '#C97F6A', '#D9C27A'][i]} stroke={INK} strokeWidth={6} /><path d={`M-60,${-150 - i * 24} H60`} stroke="#fff" strokeWidth={16} strokeLinecap="round" />{Array.from({length: 9}).map((_, k) => <rect key={k} x={-38 + (k % 3) * 28} y={-128 + Math.floor(k / 3) * 38} width={18} height={22} fill={k % 2 ? '#FFE9A0' : '#5B7A96'} stroke={INK} strokeWidth={3} />)}</g>)}
    <Terra sc={60} c="#F4FAFF" c2="#CFDFEE" seme={75} /><g transform={`translate(800,${G - 10}) scale(${molla(t, T.magadan - 0.3)})`}><Cartello a="MAGADAN" b="fine della strada" w={330} c="#2B5DA8" k={0.95} /></g></g>;
  return <g><Cielo id="c9" a="#FF9E57" b="#FFE6B5" /><circle cx={250} cy={850} r={78} fill="#FFF3C4" stroke="#FFF6E2" strokeWidth={6} /><Nuvole sc={sc + t * 40} c="#FFF3DE" /><Carta d={colline(1070, 90, 420, sc * 0.2, 111)} f="#C98A5A" />
    <g transform={`translate(${760 - u * 60},1100) scale(1.05)`}><Carta d="M-330,0 L-318,-250 C-200,-280 -60,-288 20,-280 L40,-206 L150,-198 L170,-130 L330,-122 L336,0 Z" f="#E8C08C" />{[0, 1, 2].map((r) => Array.from({length: 11}).map((_, i) => { const x = -290 + i * 57, y = -26 - r * 78; return (r === 2 && x > 0) || (r === 1 && x > 140) ? null : <path key={`${r}-${i}`} d={`M${x - 16},${y + 20} V${y - 16} A16,16 0 0 1 ${x + 16},${y - 16} V${y + 20} Z`} fill="#7A4A2C" />; }))}</g>
    {lungo(sc * 0.8, 420, 87, (i, x) => <g transform={`translate(${x},${G - 24})`}><path d="M-8,0 L-4,-190 H6 L10,0 Z" fill="#7A4E2E" stroke={INK} strokeWidth={5} /><Carta d="M-110,-180 C-116,-226 -60,-248 -30,-238 C0,-262 50,-258 62,-234 C104,-238 122,-206 110,-180 C70,-170 -70,-170 -110,-180 Z" f="#4F8A46" /></g>)}
    <Terra sc={sc} c="#D8B08A" c2="#A97F5C" seme={85} /></g>;
};

export const Attuale: React.FC<SuMisuraProps> = ({parole, frasi, durata}) => {
  const t = useT();
  const [paesi, setP] = useState<any[] | null>(null);
  const [h] = useState(() => delayRender('paesi'));
  useEffect(() => { fetch(staticFile('countries.json')).then((r) => r.json()).then((j) => { setP(j.features.filter((f: any) => f.properties.n !== 'Antartide')); continueRender(h); }); }, [h]);
  const q = (f: number, p?: string) => quando(frasi, parole, f, p);
  const T = useMemo(() => ({lunga: q(0, 'lunga'), km: q(0, '22.000'), barca: q(0, 'barca'), mai: q(0, 'mai'), capo: frasi[1].s, otto: q(1, '8'), el: frasi[2].s, eleph: q(2, 'elefanti'), le: frasi[3].s, leoni: q(3, 'leoni'), sa: frasi[4].s, nilo: q(4, 'nilo'), pi: frasi[5].s, piram: q(5, 'piramidi'), meta: q(5, 'metà'), ca: frasi[6].s, siria: q(6, 'siria'), turchia: q(6, 'turchia'), georgia: q(6, 'georgia'), russia: q(6, 'russia'),
    si: frasi[7].s, sessanta: q(7, '60'), strada: q(7, 'strada'), ma: frasi[8].s, magadan: q(8, 'magadan'), risulta: q(8, 'risulta'), mai2: q(8, 'mai'), ro: frasi[9].s, roma: q(9, 'roma'), quasi: q(9, 'quasi'), fi: frasi[10].s, arriv: q(10, 'arriveresti')}), [frasi, parole]);
  const tappe: [Tappa, number][] = [['capo', T.capo - 0.2], ['elefanti', T.el - 0.1], ['leoni', T.le - 0.15], ['sahara', T.sa - 0.05], ['piramidi', T.pi - 0.15], ['caucaso', T.ca - 0.1], ['siberia', T.si - 0.1], ['magadan', T.ma - 0.1], ['roma', T.ro - 0.05]];
  let n = -1; tappe.forEach(([, a], i) => { if (t >= a) n = i; });
  const pr = n >= 0 ? tra(t, tappe[n][1], tappe[n][1] + 0.55) : 1;
  // mappa: grande all'inizio, piccola in alto durante il viaggio, grande alla fine
  const gr = K(t, [[T.capo - 0.35, 1], [T.capo + 0.35, 0], [T.fi - 0.1, 0], [T.fi + 0.6, 0.12]]), nomiFine = tra(t, T.fi, T.fi + 0.4);
  const m = useMemo(() => geoMercator().rotate([-66, 0]).fitExtent([[24, 24], [976, 776]], {type: 'MultiPoint', coordinates: [[-14, -36], [150, -36], [-14, 68], [156, 68]]} as any), []);
  const path = useMemo(() => geoPath(m), [m]);
  const terre = useMemo(() => (paesi || []).map((f, i) => <path key={i} d={path(f) || ''} fill={['#E9CF9C', '#DDBB82', '#F0DBAE', '#E3C48C'][i % 4]} stroke="#A67F4E" strokeWidth={1.6} />), [paesi, path]);
  const fr = K(t, [[T.capo, 0], [T.otto, 0.02], [T.el + 0.2, 0.05], [T.eleph, fraz(27.5, -21.2) * 0.97], [T.le, fraz(28.3, -15.4)], [T.leoni, fraz(35.7, -6.2)], [T.sa, fraz(31.7, 9.5)], [T.nilo, fraz(30.5, 19.2)], [T.piram, fraz(31.25, 30.05)], [T.ca, fraz(31.25, 30.05)], [T.siria, fraz(36.3, 33.5)], [T.turchia, fraz(37.1, 36.2) + 0.02], [T.georgia, fraz(44.8, 41.7)], [T.russia, fraz(44.7, 43) + 0.01], [T.si + 0.2, fraz(82.9, 55)], [T.strada, fraz(129.7, 62)], [T.ma, 0.965], [T.magadan, 1]], Easing.inOut(Easing.quad));
  const fIntro = t < T.capo ? tra(t, 0.15, T.km + 0.4, Easing.inOut(Easing.quad)) : 0;
  const f = t < T.capo + 0.35 && gr > 0.02 ? Math.max(fr, 1 - tra(t, T.capo - 0.35, T.capo + 0.3) > 0 && t >= T.capo - 0.35 ? (1 - tra(t, T.capo - 0.35, T.capo + 0.3)) : fIntro) : fr;
  const linea = (r: P[], c: number[], k: number) => k <= 0 ? '' : 'M' + tratto(r, c, k).map((p) => { const [x, y] = m(p)!; return `${x.toFixed(1)},${y.toFixed(1)}`; }).join(' L');
  const [px, py] = m(punto(ROTTA, CR, f))!;
  // da Roma: raggiunge la rotta grande a Celjabinsk e poi la segue
  const k61 = CR[26], fRo = t > T.roma ? tra(t, T.roma, T.quasi + 0.3, Easing.inOut(Easing.quad)) : 0;
  // la mappa e' semplificata: i km veri si leggono sui punti noti (Botswana, piramidi = meta' strada, arrivo)
  const vero = K(fr, [[0, 0], [fraz(27.5, -21.2) * 0.97, 0.082], [fraz(31.25, 30.05), 0.5], [1, 1]], (x: number) => x);
  const giorno = Math.round(vero * 562), km = Math.round(vero * 22387 / 10) * 10;
  const nKm = (x: number) => x >= 1000 ? `${Math.floor(x / 1000)}.${String(x % 1000).padStart(3, '0')}` : String(x);
  const sm = 0.94 - 0.28 * (1 - gr), mx = 540 - 500 * sm, my = 226 + 64 * gr;
  const nome: Tappa = n >= 0 ? tappe[n][0] : 'capo';
  const vest: Record<Tappa, AspettoOmino> = {capo: {cappello: 'esploratore', maglia: '#E5533D', zaino: '#2F6FB0', bastone: true}, elefanti: {cappello: 'esploratore', maglia: '#E5533D', zaino: '#2F6FB0', bastone: true}, leoni: {cappello: 'nessuno', maglia: '#7C9CC4', maglia2: '#5D7CA5', pantaloni: '#5D7CA5'},
    sahara: {cappello: 'turbante', coloreCappello: '#F4EBDD', maglia: '#E9DCC0', maglia2: '#CDBB95', pantaloni: '#B08B5A', zaino: '#2F6FB0', bastone: true}, piramidi: {cappello: 'turbante', coloreCappello: '#F4EBDD', maglia: '#E9DCC0', maglia2: '#CDBB95', pantaloni: '#B08B5A', zaino: '#2F6FB0', bastone: true},
    caucaso: {cappello: 'esploratore', maglia: '#5FA36B', maglia2: '#447E50', zaino: '#2F6FB0', bastone: true, sciarpa: '#F2B33D'}, siberia: {cappello: 'colbacco', cappotto: true, maglia: '#C8502F', maglia2: '#9C3A20', pantaloni: '#39465A', sciarpa: '#F2B33D', zaino: '#2F6FB0'}, magadan: {cappello: 'colbacco', cappotto: true, maglia: '#C8502F', maglia2: '#9C3A20', pantaloni: '#39465A', sciarpa: '#F2B33D', zaino: '#2F6FB0'},
    roma: {cappello: 'nessuno', maglia: '#3F8FC5', maglia2: '#2C6E9C', zaino: '#D9532B'}};
  const fermo = nome === 'leoni' || nome === 'magadan' && t > T.magadan - 0.2;
  const ox = K(t, [[T.capo - 0.2, -160], [T.capo + 0.6, 330], [T.le - 0.2, 330], [T.le + 0.3, 520], [T.sa - 0.1, 520], [T.sa + 0.5, 330], [T.ma, 330], [T.magadan, 460], [T.ro - 0.1, 460], [T.ro + 0.5, 330]]);
  const met = molla(t, T.meta - 0.15) * (1 - tra(t, T.ca - 0.1, T.ca + 0.15));
  const Tag: React.FC<{p: number; y: number; a: string; size?: number; col?: string; bg?: string; dx?: number}> = ({p, y, a, dx = 0, size = 76, col = '#fff', bg = '#C8372D'}) => p < 0.01 ? null : <div style={{position: 'absolute', left: dx, right: -dx, top: y, textAlign: 'center', transform: `scale(${0.5 + 0.5 * p}) rotate(-2deg)`, opacity: Math.min(1, p * 1.6)}}><span style={{display: 'inline-block', background: bg, color: col, fontFamily: 'Anton', fontSize: size, letterSpacing: 2, padding: '4px 34px 8px', border: '7px solid #FFF6E2', borderRadius: 16, boxShadow: '0 12px 0 rgba(27,15,10,.35)', whiteSpace: 'nowrap'}}>{a}</span></div>;
  return <AbsoluteFill style={{background: '#8C5A36', overflow: 'hidden'}}>
    <svg width={W} height={H} style={{position: 'absolute'}}>
      <defs><pattern id="tavolo" width="1080" height="240" patternUnits="userSpaceOnUse"><rect width="1080" height="240" fill="#9A673F" /><path d="M0,40 C300,20 700,70 1080,40 M0,110 C260,130 760,80 1080,112 M0,180 C340,160 700,206 1080,182" stroke="#7E5130" strokeWidth={6} fill="none" opacity={0.6} /><rect y={234} width={1080} height={6} fill="#5E3A20" /></pattern></defs>
      <rect width={W} height={H} fill="url(#tavolo)" />
      {n > 0 && pr < 1 ? <Paesaggio q={tappe[n - 1][0]} t={t} u={t - tappe[n - 1][1]} T={T} /> : null}
      {n >= 0 ? <g transform={`translate(${(1 - pr) * 1130},${0})`}><path d={`M-24,-40 ${Array.from({length: 40}).map((_, i) => `L${-24 - (i % 2) * 16},${i * 50}`).join(' ')} L60,2000 L60,-40 Z`} fill="#FFF6E2" opacity={pr < 1 ? 1 : 0} /><Paesaggio q={nome} t={t} u={t - tappe[n][1]} T={T} /></g> : null}
      {n >= 0 ? <g transform={`translate(${ox},${G + 44 + 0})`}><ellipse cx={4} cy={8} rx={86} ry={15} fill="#1B0F0A" opacity={0.3} /><g transform="scale(1.06)"><Omino t={t} posa={fermo ? 'fermo' : 'cammina'} umore={nome === 'leoni' && t > T.leoni - 0.3 ? 'spavento' : nome === 'siberia' ? 'freddo' : nome === 'sahara' ? 'stanco' : 'felice'} aspetto={vest[nome]} /></g></g> : null}
      {nome === 'siberia' && n >= 0 ? <g opacity={tra(t, T.si, T.si + 0.6)}><Neve t={t} /></g> : null}
      {nome === 'magadan' ? <g opacity={0.8}><Neve t={t} n={40} v={90} /></g> : null}
      {nome === 'magadan' && t > T.magadan ? Array.from({length: 60}).map((_, i) => { const u = t - T.magadan, x = 540 + (caso(i) - 0.5) * 1500 * Math.min(1, u * 1.2) , y = 760 - 300 * Math.sin(Math.min(1, u) * 1.6) * caso(i + 4) + u * u * 90 + u * 120 * caso(i + 8); return <rect key={i} x={x} y={y} width={20} height={12} fill={['#E5533D', '#FFC928', '#3FA0E6', '#5FA84C'][i % 4]} transform={`rotate(${u * 300 + i * 30} ${x} ${y})`} opacity={1 - tra(u, 2, 3.2)} />; }) : null}
    </svg>
    {/* mappa di carta */}
    <div style={{position: 'absolute', left: mx, top: my, width: 1000, height: 800, transform: `scale(${sm}) rotate(${-1.2 + 0.5 * Math.sin(t * 0.8)}deg)`, transformOrigin: '0 0'}}>
      <svg width={1000} height={gr > 0.01 ? 800 : 800} viewBox="0 0 1000 800" style={{position: 'absolute', overflow: 'visible'}}>
        <clipPath id="foglio"><rect width={1000} height={782 + 18 * gr} y={8 * (1 - gr)} rx={18} /></clipPath>
        <rect x={12} y={8 * (1 - gr) + 18} width={1000} height={782 + 18 * gr} rx={18} fill="#1B0F0A" opacity={0.35} />
        <g clipPath="url(#foglio)"><rect width={1000} height={800} fill="#A9D3D6" />{[100, 200, 300, 400, 500, 600, 700, 800, 900].map((x) => <path key={x} d={`M${x},0 V800 M0,${x} H1000`} stroke="#fff" strokeWidth={2} opacity={0.28} />)}{terre}
          <path d={linea(ROTTA, CR, 1)} fill="none" stroke="#7A2A1C" strokeWidth={5} strokeDasharray="3 13" strokeLinecap="round" opacity={t > T.capo ? 0.55 : 0} />
          <path d={linea(ROTTA, CR, f)} fill="none" stroke="#FFF6E2" strokeWidth={17} strokeLinejoin="round" strokeLinecap="round" /><path d={linea(ROTTA, CR, f)} fill="none" stroke="#D6301F" strokeWidth={10} strokeLinejoin="round" strokeLinecap="round" />
          {fRo > 0 ? (() => { const a = 0.24, k1 = Math.min(1, fRo / a), k2 = Math.max(0, (fRo - a) / (1 - a)); const d1 = linea(ROMA, cum(ROMA), k1); const r2 = ROTTA.slice(26), d2 = k2 > 0 ? linea(r2, cum(r2), k2) : ''; return <>{[d1, d2].map((d, i) => d ? <g key={i}><path d={d} fill="none" stroke="#FFF6E2" strokeWidth={19} strokeLinejoin="round" strokeLinecap="round" /><path d={d} fill="none" stroke="#1F6FD0" strokeWidth={11} strokeLinejoin="round" strokeLinecap="round" /></g> : null)}</>; })() : null}
        </g>
        <rect width={1000} height={782 + 18 * gr} y={8 * (1 - gr)} rx={18} fill="none" stroke="#FFF6E2" strokeWidth={14} />
        {[[ROTTA[0], 'CITTÀ DEL CAPO', 0.6, 150, -22], [ROTTA[35], 'MAGADAN', T.km, 30, 92]].map(([p, s, a, dx, dy], i) => { const [x, y] = m(p as P)!, z = molla(t, a as number); return <g key={i} transform={`translate(${x},${y})`}><circle r={13 * z} fill="#fff" stroke={INK} strokeWidth={7} /><text x={dx as number} y={dy as number} textAnchor={i ? 'end' : 'middle'} fontFamily="Anton" fontSize={46} fill="#fff" stroke={INK} strokeWidth={11} paintOrder="stroke" opacity={z * Math.max(gr > 0.12 ? gr : 0, nomiFine)}>{s as string}</text></g>; })}
        {fRo > 0 ? (() => { const [x, y] = m(ROMA[0])!; return <g transform={`translate(${x},${y})`}><circle r={13} fill="#fff" stroke={INK} strokeWidth={7} /><text x={-16} y={-22} textAnchor="middle" fontFamily="Anton" fontSize={50} fill="#fff" stroke={INK} strokeWidth={11} paintOrder="stroke">ROMA</text></g>; })() : null}
        {t < T.ro ? <g transform={`translate(${px},${py})`}><circle r={26 + 9 * Math.sin(t * 7)} fill="#D6301F" opacity={0.3} />{gr > 0.5 ? <g transform="scale(0.36)"><Omino t={t} posa="cammina" velocita={1.6} aspetto={vest.capo} /></g> : <><path d="M0,0 C-34,-40 -30,-74 0,-76 C30,-74 34,-40 0,0 Z" fill="#D6301F" stroke={INK} strokeWidth={6} /><circle cy={-46} r={12} fill="#fff" /></>}</g> : null}
        {/* mai una barca */}
        {t > T.mai - 0.1 && t < T.capo - 0.1 ? <g transform={`translate(720,560) scale(${molla(t, T.mai - 0.1) * 1.1})`}><path d="M-90,10 H90 L62,58 H-62 Z" fill="#B5744A" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><path d="M0,4 V-120 L70,-14 H0 M-10,-14 H-58 L-10,-96 Z" fill="#fff" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><circle cy={-20} r={118} fill="none" stroke="#D6301F" strokeWidth={24} /><path d="M-82,-104 L82,64" stroke="#D6301F" strokeWidth={24} strokeDasharray={240} strokeDashoffset={240 * (1 - tra(t, T.barca - 0.25, T.barca + 0.1))} /></g> : null}
      </svg>
    </div>
    {/* contatori e titoli */}
    <Tag p={(1 - tra(t, T.km - 0.3, T.km - 0.1)) * molla(t, -0.4)} y={108} a="LA PIÙ LUNGA DEL MONDO" size={84} />
    <Tag p={molla(t, T.km - 0.1) * (1 - tra(t, T.capo - 0.3, T.capo - 0.1))} y={96} a="22.000 KM A PIEDI" size={104} />
    {n >= 0 && t < T.ro ? <div style={{position: 'absolute', left: 0, right: 0, top: 104, display: 'flex', justifyContent: 'center', gap: 20, opacity: tra(t, T.capo, T.capo + 0.4) * (1 - tra(t, T.ro - 0.3, T.ro - 0.05))}}>
      {[[`GIORNO ${giorno}`, '#C8372D', 420], [`${nKm(km)} KM`, '#2B5D7A', 400]].map(([a, c, w], i) => <div key={i} style={{background: c as string, minWidth: w as number, textAlign: 'center', color: '#fff', fontFamily: 'Anton', fontSize: 78, letterSpacing: 2, padding: '2px 22px 6px', border: '7px solid #FFF6E2', borderRadius: 16, boxShadow: '0 10px 0 rgba(27,15,10,.35)', whiteSpace: 'nowrap'}}>{a}</div>)}</div> : null}
    <Tag p={molla(t, T.otto - 0.1) * (1 - tra(t, T.el - 0.3, T.el - 0.1))} y={632} dx={70} a="8 ORE AL GIORNO" bg="#2F7D4F" size={66} />
    <Tag p={met} y={622} dx={90} a="METÀ STRADA!" bg="#E08A1E" size={84} />
    <Tag p={molla(t, T.sessanta - 0.1) * (1 - tra(t, T.ma - 0.3, T.ma - 0.1))} y={632} dx={70} a="−60 °C" bg="#2B5DA8" size={88} />
    <Tag p={molla(t, T.risulta) * (1 - tra(t, T.ro - 0.3, T.ro - 0.1))} y={632} dx={70} a="NESSUNO L'HA MAI FINITA?" bg="#34495E" size={62} />
    <Tag p={molla(t, T.quasi - 0.1) * (1 - tra(t, T.fi - 0.2, T.fi))} y={104} a="QUASI UN ANNO" bg="#1F6FD0" size={96} />
    <Tag p={molla(t, T.fi + 0.2)} y={96} a="TU FIN DOVE ARRIVERESTI?" size={86} />
  </AbsoluteFill>;
};

// copertina disegnata: la rotta vera sulla mappa e il camminatore gigante davanti
export const Copertina: React.FC<CopertinaProps> = ({lines}) => {
  const [paesi, setP] = useState<any[] | null>(null);
  const [h] = useState(() => delayRender('paesi copertina'));
  useEffect(() => { fetch(staticFile('countries.json')).then((r) => r.json()).then((j) => { setP(j.features.filter((f: any) => f.properties.n !== 'Antartide')); continueRender(h); }); }, [h]);
  const m = geoMercator().rotate([-66, 0]).fitExtent([[-30, 470], [1070, 1345]], {type: 'MultiPoint', coordinates: [[0, -36], [156, -36], [0, 68], [156, 68]]} as any), path = geoPath(m);
  const d = 'M' + ROTTA.map((p) => { const [x, y] = m(p)!; return `${x.toFixed(1)},${y.toFixed(1)}`; }).join(' L'), [ax, ay] = m(ROTTA[0])!, [bx, by] = m(ROTTA[ROTTA.length - 1])!;
  return <AbsoluteFill style={{background: '#57B7E0', overflow: 'hidden'}}><svg width={W} height={H}>
    <defs><linearGradient id="cop-m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1F86C9" /><stop offset="1" stopColor="#7CD0EA" /></linearGradient></defs>
    <rect width={W} height={H} fill="url(#cop-m)" />
    <g transform="translate(9,14)" opacity={0.35}>{(paesi || []).map((f, i) => <path key={i} d={path(f) || ''} fill="#0B2E4A" />)}</g>
    {(paesi || []).map((f, i) => <path key={i} d={path(f) || ''} fill={['#FFE3A6', '#F6C873', '#FFEFC8', '#F2D38E'][i % 4]} stroke="#A67F4E" strokeWidth={2.4} />)}
    <path d={d} fill="none" stroke="#fff" strokeWidth={38} strokeLinejoin="round" strokeLinecap="round" /><path d={d} fill="none" stroke="#E5301F" strokeWidth={23} strokeLinejoin="round" strokeLinecap="round" />
    <circle cx={ax} cy={ay} r={25} fill="#fff" stroke={INK} strokeWidth={11} />
    <g transform={`translate(${bx},${by}) scale(1.9)`}><path d="M0,0 C-34,-40 -30,-74 0,-76 C30,-74 34,-40 0,0 Z" fill="#E5301F" stroke={INK} strokeWidth={6} /><circle cy={-46} r={12} fill="#fff" /></g>
    <path d="M-20,1500 C200,1440 420,1470 640,1450 C860,1436 980,1470 1100,1450 V1940 H-20 Z" fill="#6FAE4A" stroke={INK} strokeWidth={12} />
    <ellipse cx={770} cy={1500} rx={190} ry={26} fill={INK} opacity={0.35} />
    <g transform="translate(770,1490) scale(2.3)"><Omino t={0.12} posa="cammina" umore="felice" aspetto={{cappello: 'esploratore', maglia: '#E5533D', zaino: '#2F6FB0', bastone: true}} /></g>
    <Titolone y={430} testo={lines[0]} largo={900} alto={200} />
    <Titolone x={300} y={1545} testo={lines[1]} largo={430} alto={175} fondo="#E5301F" rot={-4} />
  </svg></AbsoluteFill>;
};

// "Cosa c'è sotto casa tua?" (Mappamondo, notte 28/12): spaccato 2D disegnato. L'omino scende con la trivella, la camera lo
// segue lungo un pozzo che attraversa mondi diversi (grotta, miniera, fossa, Kola, mantello, ferro liquido), poi il taglio
// della Terra intera al centro e l'uscita in mezzo al Pacifico. Ogni mondo arriva sulla parola della voce.
import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {SuMisuraProps, W, H, useT, tra, molla, quando} from './kit';
import {caso} from './scena';
import {CopertinaProps, Titolone} from './copertina';
import {Omino} from './omino';

const INK = '#2B1B17';
const PX = 540; // il pozzo
const io = Easing.inOut(Easing.cubic);
const K = (t: number, k: [number, number][], e = io) => interpolate(t, k.map((x) => x[0]), k.map((x) => x[1]), {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

// mondi: y di inizio e fine sulla striscia verticale (pixel), fondo sfumato
const M = {
  cielo: [-1400, 0], terra: [0, 1100], grotta: [1100, 2700], miniera: [2700, 4300], fossa: [4300, 5900], kola: [5900, 7500], diamanti: [7500, 9500], mantello: [9500, 11300], ferro: [11300, 13600],
} as const;

/** bordo irregolare tra due strati */
const Bordo: React.FC<{y: number; col: string; seme: number; amp?: number}> = ({y, col, seme, amp = 34}) => {
  let d = `M-60,${y + 120} L-60,${y}`;
  for (let i = 0; i <= 12; i++) { const x = -60 + i * 100; d += ` Q${x + 50},${y + (caso(seme + i) - 0.5) * 2 * amp} ${x + 100},${y + (caso(seme + i + 40) - 0.5) * amp}`; }
  return <g><path d={`${d} L1240,${y + 120} Z`} fill={col} /><path d={d.replace(/^M\S+ L/, "M")} fill="none" stroke={INK} strokeWidth={7} strokeLinejoin="round" /></g>;
};
const Sassi: React.FC<{y0: number; y1: number; col: string; col2: string; n: number; seme: number}> = ({y0, y1, col, col2, n, seme}) => <g>
  {Array.from({length: n}).map((_, i) => { const x = caso(seme + i) * 1080, y = y0 + 70 + caso(seme + i + 99) * (y1 - y0 - 140), r = 16 + caso(seme + i + 7) * 40; if (Math.abs(x - PX) < 190 + r) return null;
    return <g key={i} transform={`translate(${x},${y}) rotate(${caso(i + seme + 5) * 180})`}>
      <path d={`M${-r},${r * 0.2} L${-r * 0.5},${-r * 0.7} L${r * 0.4},${-r * 0.8} L${r},${-r * 0.1} L${r * 0.6},${r * 0.6} L${-r * 0.4},${r * 0.7} Z`} fill={col} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <path d={`M${-r * 0.5},${-r * 0.4} L${r * 0.3},${-r * 0.55}`} stroke={col2} strokeWidth={6} strokeLinecap="round" /></g>; })}
</g>;
const Goccia: React.FC<{t: number; x: number; y: number; h: number; k: number}> = ({t, x, y, h, k}) => { const p = (t * 0.7 + k) % 1; return <ellipse cx={x} cy={y + h * p * p} rx={7} ry={12} fill="#BFF0FF" stroke={INK} strokeWidth={3} opacity={p < 0.95 ? 1 : 0} />; };

const Trivella: React.FC<{t: number; giu: number}> = ({t, giu}) => {
  const tr = Math.sin(t * 70) * 3 * giu, rot = (t * 9) % 1;
  return <g transform={`translate(${tr},0)`}>
    {/* punta */}
    <g transform="translate(0,118)">
      <path d="M-104,0 L104,0 L70,74 L0,190 L-70,74 Z" fill="#AEB8C2" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M-104,0 L-30,0 L-20,74 L0,190 L-70,74 Z" fill="#7E8893" />
      {[0, 1, 2, 3].map((i) => { const y = ((i + rot) / 4) * 176, w = y < 74 ? 104 - y * 0.46 : 70 * (190 - y) / 116; return <path key={i} d={`M${-w},${y} Q0,${y + 34} ${w},${y - 4}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />; })}
      <path d="M-104,0 L104,0 L70,74 L0,190 L-70,74 Z" fill="none" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    </g>
    {/* omino dentro la cabina */}
    <path d="M-120,120 V-86 C-120,-176 120,-176 120,-86 V120 Z" fill="#2C4A66" stroke={INK} strokeWidth={8} />
    <clipPath id="b-cab"><path d="M-120,60 V-86 C-120,-176 120,-176 120,-86 V60 Z" /></clipPath><g clipPath="url(#b-cab)"><g transform="translate(-14,196) scale(0.88)"><Omino t={t} posa="guida" umore={giu > 0.5 ? 'felice' : 'calmo'} aspetto={{cappello: 'casco', coloreCappello: '#FFC928', maglia: '#F07B2E', maglia2: '#C95F1B'}} /></g></g>
    <path d="M-120,40 V-86 C-120,-176 120,-176 120,-86 V40 Z" fill="#CFF0FF" opacity={0.2} /><path d="M-92,20 V-70 C-90,-110 -70,-128 -46,-136" fill="none" stroke="#fff" strokeOpacity={0.75} strokeWidth={12} strokeLinecap="round" />
    <path d="M-120,40 V-86 C-120,-176 120,-176 120,-86 V40" fill="none" stroke={INK} strokeWidth={8} />
    <path d="M-134,36 H134 V120 H-134 Z" fill="#FFC928" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    {[-104, -52, 0, 52, 104].map((x) => <path key={x} d={`M${x - 16},116 L${x + 14},40 H${x + 34} L${x + 4},116 Z`} fill={INK} opacity={0.85} />)}
    <path d="M-134,36 H134 V120 H-134 Z" fill="none" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    {[-1, 1].map((k) => <g key={k} transform={`translate(${k * 140},76)`}><rect x={-14} y={-50} width={28} height={100} rx={12} fill="#444C57" stroke={INK} strokeWidth={7} />
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M-10,${-44 + ((i * 24 + t * 160 * giu) % 88)} h20`} stroke="#9BA6B2" strokeWidth={6} />)}</g>)}
    <circle cx={0} cy={-158} r={20} fill={Math.sin(t * 12) > 0 ? '#FF5A47' : '#8E2A20'} stroke={INK} strokeWidth={7} />
  </g>;
};
const Lampada: React.FC<{x: number; y: number}> = ({x, y}) => <g transform={`translate(${x},${y})`}><circle r={150} fill="#FFD977" opacity={0.2} /><circle r={80} fill="#FFD977" opacity={0.25} /><path d="M0,-60 V-24" stroke={INK} strokeWidth={6} /><path d="M-24,-20 H24 L16,24 H-16 Z" fill="#FFE9A0" stroke={INK} strokeWidth={6} strokeLinejoin="round" /></g>;
const Pepita: React.FC<{x: number; y: number; k: number; t: number}> = ({x, y, k, t}) => <g transform={`translate(${x},${y}) scale(${k})`}>
  <path d="M-34,10 L-20,-24 L10,-32 L36,-8 L26,24 L-10,30 Z" fill="#FFC928" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><path d="M-18,-12 L6,-20" stroke="#FFF4B8" strokeWidth={8} strokeLinecap="round" />
  <path transform={`scale(${0.5 + 0.5 * Math.abs(Math.sin(t * 3 + x))})`} d="M34,-44 L39,-30 L53,-25 L39,-20 L34,-6 L29,-20 L15,-25 L29,-30 Z" fill="#fff" /></g>;
const Diamante: React.FC<{x: number; y: number; k: number; t: number; r?: number}> = ({x, y, k, t, r = 0}) => <g transform={`translate(${x},${y}) rotate(${r}) scale(${k})`}>
  <path d="M-46,-20 L-24,-46 H24 L46,-20 L0,44 Z" fill="#7FE3FF" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><path d="M-46,-20 L-16,-20 L0,44 Z" fill="#3FB2E8" /><path d="M-16,-20 H16 L0,44 Z" fill="#B9F3FF" /><path d="M-24,-46 L-16,-20 L0,-46 L16,-20 L24,-46" fill="none" stroke={INK} strokeWidth={4} /><path d="M-46,-20 H46" stroke={INK} strokeWidth={4} />
  <path transform={`translate(30,-44) scale(${0.4 + 0.9 * Math.abs(Math.sin(t * 2.4 + x))})`} d="M0,-24 L6,-6 L24,0 L6,6 L0,24 L-6,6 L-24,0 L-6,-6 Z" fill="#fff" /></g>;
const Minatore: React.FC<{t: number; x: number; y: number; k: number}> = ({t, x, y, k}) => { const c = (t * 1.3 + x) % 1, a = c < 0.6 ? -70 * (c / 0.6) : -70 + 110 * ((c - 0.6) / 0.4);
  return <g transform={`translate(${x},${y}) scale(${k},${Math.abs(k)})`}><Omino t={t} posa="fermo" umore="stanco" aspetto={{cappello: 'casco', coloreCappello: '#E5533D', maglia: '#5C6F87', maglia2: '#45566C', pantaloni: '#3A3F4B', pelle: '#8D5A3C'}} />
    <g transform={`translate(26,-150) rotate(${a + 40})`}><path d="M0,0 V-120" stroke={INK} strokeWidth={15} strokeLinecap="round" /><path d="M0,0 V-120" stroke="#9C6B3C" strokeWidth={8} strokeLinecap="round" /><path d="M-54,-96 Q0,-142 58,-100 Q0,-118 -54,-96 Z" fill="#AEB8C2" stroke={INK} strokeWidth={6} strokeLinejoin="round" /></g></g>; };
const PesceLanterna: React.FC<{t: number; x: number; y: number; k: number}> = ({t, x, y, k}) => <g transform={`translate(${x},${y + Math.sin(t * 2) * 14}) scale(${k},${Math.abs(k)})`}>
  <circle cx={118} cy={-108} r={120} fill="#8CFFE6" opacity={0.18} /><circle cx={118} cy={-108} r={60} fill="#8CFFE6" opacity={0.3} />
  <path d={`M-90,0 L-170,${-50 + Math.sin(t * 8) * 16} L-150,0 L-170,${50 + Math.sin(t * 8) * 16} Z`} fill="#4A3560" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
  <path d="M-110,0 C-90,-110 60,-120 120,-30 L74,6 L124,44 C70,110 -80,100 -110,0 Z" fill="#6B4D88" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
  <path d="M120,-30 L74,6 L124,44 L96,42 L92,22 L82,30 L78,8 L88,-8 L98,4 L102,-18 Z" fill="#FFF6DC" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
  <circle cx={42} cy={-38} r={22} fill="#FFF9C8" stroke={INK} strokeWidth={6} /><circle cx={48} cy={-36} r={8} fill={INK} />
  <path d="M20,-88 C40,-150 90,-150 116,-118" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" /><circle cx={118} cy={-108} r={17} fill="#D9FFF4" stroke={INK} strokeWidth={6} />
  <path d="M-40,20 L-80,64 L-20,54 Z" fill="#4A3560" stroke={INK} strokeWidth={6} strokeLinejoin="round" /></g>;

const Scritta: React.FC<{p: number; y?: number; a: string; b?: string; col?: string; size?: number}> = ({p, y = 330, a, b, col = '#fff', size = 74}) => p <= 0.01 ? null :
  <div style={{position: 'absolute', left: 40, right: 40, top: y, textAlign: 'center', transform: `scale(${0.6 + 0.4 * p})`, opacity: Math.min(1, p * 1.6)}}>
    <div style={{fontFamily: 'Anton', fontSize: size, color: col, letterSpacing: 2, lineHeight: 1.12, WebkitTextStroke: `12px ${INK}`, paintOrder: 'stroke fill'}}>{a}</div>
    {b ? <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size * 0.56, color: '#FFE54C', WebkitTextStroke: `10px ${INK}`, paintOrder: 'stroke fill'}}>{b}</div> : null}</div>;

export const Attuale: React.FC<SuMisuraProps> = ({parole, frasi, durata}) => {
  const t = useT();
  const q = (f: number, p?: string) => quando(frasi, parole, f, p);
  const T = useMemo(() => ({oggi: q(0, 'oggi'), s1: frasi[1].s, grotta: q(1, 'fondo'), s2: frasi[2].s, oro: q(2, "l'oro"), g66: q(2, '66'), s3: frasi[3].s, fossa: q(3, 'fossa'), s4: frasi[4].s, buco: q(4, 'buco'), russia: q(4, 'russia'), venti: q(4, '20'), s4b: q(4, 'ed'), s5: frasi[5].s, noi: q(5, 'noi'), nascono: q(5, 'nascono'), s6: frasi[6].s, finisce: q(6, 'finisce'), nuoti: q(6, 'nuoti'),
    s7: frasi[7].s, centro: q(7, 'centro'), sole: q(7, 'sole'), pesi: q(7, 'pesi'), s8: frasi[8].s, parte: q(8, 'parte'), sbuchi: q(8, 'sbuchi'), nz: q(8, 'nuova'), s9: frasi[9].s, uscire: q(9, 'uscire')}), [frasi, parole]);
  const piatto = Math.min(T.s5 - 1.6, Math.max(T.venti + 1.2, T.s4b));
  // discesa: posizione dell'omino sulla striscia
  const Y = K(t, [[0, -150], [T.oggi - 0.1, -150], [T.oggi + 0.35, -120], [T.s1 - 0.2, 760], [T.s1 + 1.3, 1980], [T.s2 - 0.3, 2120], [T.s2 + 1.1, 3480], [T.s3 - 0.4, 3650], [T.s3 + 0.9, 5080], [T.s4 - 0.3, 5230], [T.s4 + 1.4, 6660], [T.s5 - 0.2, 6880], [T.s5 + 2.2, 8500], [T.s6 - 0.5, 8750], [T.s6 + 0.5, 10500], [T.finisce + 0.3, 11200], [T.nuoti + 0.6, 12350], [T.s7 + 0.3, 13000]]);
  const vel = Math.abs(K(t + 0.05, [[0, 0]]) + 0) || 0; void vel;
  const giu = t < T.oggi ? 0 : 1;
  // contatore dei km: legato ai mondi
  const km = K(t, [[T.oggi + 0.35, 0], [T.s1 + 0.9, 2.2], [T.s2 - 0.3, 2.2], [T.s2 + 0.9, 4], [T.s3 - 0.4, 4], [T.s3 + 0.6, 11], [T.s4 - 0.3, 11], [T.s4 + 1.0, 12.26], [T.s5 - 0.2, 12.26], [q(5, '150') + 0.6, 150], [T.s6 - 0.6, 160], [T.s6 + 0.7, 2900], [T.nuoti, 2950], [T.s7 - 0.1, 5400], [T.s7 + 1.6, 6371]]);
  const gradi = K(t, [[T.oggi, 15], [T.s1 + 0.9, 20], [T.s2 + 0.9, 45], [T.g66, 66], [T.s3 - 0.4, 66], [T.s3 + 0.5, 3], [T.s4 - 0.3, 3], [T.s4 + 1, 180], [T.s5, 180], [q(5, '150') + 0.6, 1100], [T.s6, 1200], [T.finisce, 3700], [T.nuoti + 1, 4300], [T.s7 + 1.6, 5400]]);
  const camY = Y - 760; // l'omino sta a y 760 sullo schermo
  const vede = (m: readonly [number, number] | readonly number[]) => m[1] > camY - 200 && m[0] < camY + H + 200;
  const pozzoFine = Y + 200;
  // finale: Terra intera, poi uscita
  const spacc = tra(t, T.s7 + 0.4, T.s7 + 1.9), inSpaccato = t > T.s7 + 0.35, esce = t > T.sbuchi - 0.35;
  const RT = K(t, [[T.s7 + 0.3, 5200], [T.s7 + 1.9, 385], [T.centro + 0.7, 390], [T.sole - 0.5, 1750], [T.s8 - 0.1, 1950], [T.s8 + 0.8, 385], [T.parte + 0.2, 385], [T.sbuchi - 0.35, 1000]]);
  const pTerra = K(t, [[T.s8 + 0.7, 0], [T.sbuchi - 0.4, 1.02]], Easing.in(Easing.quad)); // 0 = centro, 1 = superficie in basso
  const kmFin = t > T.s8 ? 6371 + 6371 * Math.min(1, pTerra) : km;
  const testoKm = kmFin < 13 ? kmFin.toFixed(1).replace('.', ',') : Math.round(kmFin).toLocaleString('it-IT').replace(/^(\d)(\d{3})$/, '$1.$2');
  const scossa = giu && t < T.s7 ? 3 : 0;
  const zoomPiatto = tra(t, piatto - 0.2, piatto + 0.3) * (1 - tra(t, T.s5 - 0.5, T.s5 - 0.15));
  const strati: [number, string, string][] = [[1, '#7A4A2A', 'CROSTA'], [0.985, '#D9532B', 'MANTELLO'], [0.546, '#FFA32B', 'FERRO LIQUIDO'], [0.191, '#FFF3B0', 'CENTRO']];
  return <AbsoluteFill style={{background: '#1A0F0B', overflow: 'hidden'}}>
    {!esce && (!inSpaccato || spacc < 0.5) ? <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute'}}>
      <defs>
        <linearGradient id="b-cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3FA0E6" /><stop offset="1" stopColor="#D4F1FF" /></linearGradient>
        <linearGradient id="b-terra" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#A06A3C" /><stop offset="1" stopColor="#74482A" /></linearGradient>
        <linearGradient id="b-grotta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#4E6A8C" /><stop offset="1" stopColor="#2F4566" /></linearGradient>
        <linearGradient id="b-min" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#7C4A3A" /><stop offset="1" stopColor="#5C3030" /></linearGradient>
        <linearGradient id="b-mare" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1C5E8E" /><stop offset="1" stopColor="#07172F" /></linearGradient>
        <linearGradient id="b-kola" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6B5B73" /><stop offset="1" stopColor="#4A3348" /></linearGradient>
        <linearGradient id="b-dia" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3C2C5C" /><stop offset="1" stopColor="#5E2348" /></linearGradient>
        <linearGradient id="b-man" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#8E2B34" /><stop offset="1" stopColor="#E2542A" /></linearGradient>
        <linearGradient id="b-fer" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FF8A1F" /><stop offset="1" stopColor="#FFD84A" /></linearGradient>
        <linearGradient id="b-pozzo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#120A0A" /><stop offset="0.5" stopColor="#2E1D1A" /><stop offset="1" stopColor="#120A0A" /></linearGradient>
        <radialGradient id="b-faro"><stop offset="0" stopColor="#FFF2B8" stopOpacity="0.55" /><stop offset="1" stopColor="#FFF2B8" stopOpacity="0" /></radialGradient>
      </defs>
      <g transform={`translate(${Math.sin(t * 57) * scossa},${-camY + Math.cos(t * 49) * scossa})`}>
        {vede(M.cielo) ? <g>
          <rect x={-60} y={-1500} width={1200} height={1520} fill="url(#b-cielo)" />
          <circle cx={170} cy={-640} r={70} fill="#FFE27A" /><circle cx={170} cy={-640} r={120} fill="#FFE27A" opacity={0.3} />
          {[[800, -700, 1], [420, -820, 0.7]].map(([x, y, k], i) => <g key={i} transform={`translate(${x + t * 16},${y}) scale(${k})`} fill="#fff"><ellipse rx={110} ry={34} /><circle cx={-40} cy={-22} r={42} /><circle cx={26} cy={-34} r={54} /></g>)}
          <path d="M-60,-120 C160,-260 300,-150 520,-220 C760,-300 900,-180 1160,-240 V20 H-60 Z" fill="#8CC06A" stroke={INK} strokeWidth={6} />
          {/* casa */}
          <g transform="translate(208,-8)"><rect x={-150} y={-330} width={300} height={330} fill="#FFD9A0" stroke={INK} strokeWidth={8} /><rect x={-150} y={-330} width={56} height={330} fill="#D99A5B" opacity={0.6} />
            <path d="M-190,-320 L0,-480 L190,-320 Z" fill="#C9502F" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><path d="M-140,-346 H140 M-96,-386 H96 M-50,-426 H50" stroke="#8E321A" strokeWidth={6} />
            <rect x={-40} y={-150} width={80} height={150} fill="#3F7D6E" stroke={INK} strokeWidth={7} /><circle cx={24} cy={-72} r={7} fill="#FFE27A" stroke={INK} strokeWidth={3} />
            {[-96, 96].map((x) => <g key={x} transform={`translate(${x},-232)`}><rect x={-34} y={-38} width={68} height={76} fill="#9ADCF5" stroke={INK} strokeWidth={7} /><path d="M0,-38 V38 M-34,0 H34" stroke={INK} strokeWidth={5} /></g>)}
            <path d="M96,-420 V-500 H136 V-386" fill="#B5744A" stroke={INK} strokeWidth={7} strokeLinejoin="round" />{[0, 1, 2].map((i) => { const p = (t * 0.4 + i / 3) % 1; return <circle key={i} cx={116 + p * 40} cy={-520 - p * 130} r={16 + p * 26} fill="#fff" opacity={0.8 * (1 - p)} />; })}</g>
          <g transform="translate(910,-10)"><path d="M-16,0 L-10,-170 H12 L18,0 Z" fill="#8A5A34" stroke={INK} strokeWidth={7} /><circle cx={0} cy={-250} r={116} fill="#4F9A46" stroke={INK} strokeWidth={8} /><circle cx={-34} cy={-286} r={44} fill="#7CC25C" /></g>
        </g> : null}
        {vede(M.terra) ? <g><rect x={-60} y={0} width={1200} height={1200} fill="url(#b-terra)" /><path d="M-60,-14 C200,-30 400,4 640,-12 C860,-28 1000,2 1160,-14 V44 C1000,66 900,34 700,54 C480,74 300,30 -60,58 Z" fill="#5FA84C" stroke={INK} strokeWidth={7} />
          <Sassi y0={60} y1={1080} col="#8C8078" col2="#C9BDB2" n={26} seme={3} />
          {/* radici, osso, tubo, lombrico */}
          <path d="M910,30 C900,140 860,170 850,280 M910,60 C940,160 990,190 980,320" stroke="#5A371D" strokeWidth={14} fill="none" strokeLinecap="round" />
          <g transform="translate(210,420) rotate(-24)"><path d="M-70,0 H70" stroke={INK} strokeWidth={36} strokeLinecap="round" /><path d="M-70,0 H70" stroke="#FFF3DC" strokeWidth={24} />{[[-76, -16], [-76, 16], [76, -16], [76, 16]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={20} fill="#FFF3DC" stroke={INK} strokeWidth={6} />)}</g>
          <path d={`M780,700 q30,${-34 + Math.sin(t * 6) * 10} 60,0 t60,0 t60,0`} stroke={INK} strokeWidth={32} fill="none" strokeLinecap="round" /><path d={`M780,700 q30,${-34 + Math.sin(t * 6) * 10} 60,0 t60,0 t60,0`} stroke="#F29CA0" strokeWidth={20} fill="none" strokeLinecap="round" />
          <path d="M-60,230 H350 M730,230 H1140" stroke={INK} strokeWidth={48} /><path d="M-60,230 H350 M730,230 H1140" stroke="#93A7B5" strokeWidth={34} /></g> : null}
        {vede(M.grotta) ? <g><rect x={-60} y={1100} width={1200} height={1700} fill="url(#b-grotta)" /><Bordo y={1040} col="#4E6A8C" seme={11} />
          {/* caverna */}
          <path d="M-60,1620 C120,1440 380,1470 540,1460 C760,1440 980,1480 1140,1600 V2330 C960,2420 760,2360 540,2390 C320,2420 120,2360 -60,2400 Z" fill="#14233D" stroke={INK} strokeWidth={9} />
          <path d="M-60,2330 C200,2270 420,2320 1140,2280 V2330 C960,2420 760,2360 540,2390 C320,2420 120,2360 -60,2400 Z" fill="#2FA6C9" stroke={INK} strokeWidth={7} />
          {[60, 170, 300, 770, 890, 1010].map((x, i) => <g key={x}><path d={`M${x - 42},${1500 + (i % 3) * 14} L${x},${1690 + caso(i) * 130} L${x + 42},${1500 + (i % 3) * 14} Z`} fill="#7E9BBE" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d={`M${x - 24},${1520} L${x - 4},${1640}`} stroke="#B5CDE6" strokeWidth={8} strokeLinecap="round" /><Goccia t={t} x={x} y={1700 + caso(i) * 130} h={520} k={caso(i + 4)} /></g>)}
          {[110, 250, 840, 980].map((x, i) => <path key={x} d={`M${x - 52},2330 L${x},${2150 - caso(i + 9) * 90} L${x + 52},2330 Z`} fill="#5F7EA3" stroke={INK} strokeWidth={7} strokeLinejoin="round" />)}
          {[0, 1, 2, 3].map((i) => { const x = 200 + i * 230 + Math.sin(t * 1.6 + i * 2) * 60, y = 1800 + Math.cos(t * 1.9 + i) * 60, a = Math.sin(t * 18 + i) * 24; return <path key={i} d={`M${x},${y} q-16,${-a - 14} -46,${-a} q10,14 24,14 q12,-4 22,8 q10,-12 22,-8 q14,0 24,-14 q-30,${-14} -46,${a * 0.2} Z`} fill="#0B1220" stroke="#7E9BBE" strokeWidth={3} />; })}
          <Sassi y0={2400} y1={2700} col="#6F87A6" col2="#A9C0DA" n={14} seme={33} /></g> : null}
        {vede(M.miniera) ? <g><rect x={-60} y={2700} width={1200} height={1700} fill="url(#b-min)" /><Bordo y={2650} col="#7C4A3A" seme={21} />
          <path d="M-60,3130 H1140 V3760 H-60 Z" fill="#2B1517" stroke={INK} strokeWidth={9} />
          {[70, 290, 790, 1010].map((x) => <g key={x}><rect x={x - 22} y={3130} width={44} height={630} fill="#9C6B3C" stroke={INK} strokeWidth={7} /><path d={`M${x - 8},3150 V3740`} stroke="#6E4628" strokeWidth={5} /></g>)}
          <rect x={-60} y={3110} width={1200} height={46} fill="#B07D48" stroke={INK} strokeWidth={7} /><path d="M-60,3760 H1140" stroke="#AEB8C2" strokeWidth={14} /><path d="M-60,3776 H1140" stroke={INK} strokeWidth={6} />
          <Lampada x={180} y={3240} /><Lampada x={900} y={3240} />
          {[[40, 3560], [380, 3300], [700, 3330], [1050, 3500], [140, 3420], [930, 3640], [240, 2900], [860, 2980], [90, 4000], [960, 4040], [220, 4140], [800, 4180]].map(([x, y], i) => <Pepita key={i} x={x} y={y} k={0.7 + caso(i) * 0.7} t={t} />)}
          <Minatore t={t} x={200} y={3756} k={-0.92} /><Minatore t={t + 0.4} x={900} y={3756} k={0.92} />
          {Array.from({length: 9}).map((_, i) => { const p = (t * 0.35 + caso(i)) % 1; return <path key={i} d={`M${60 + i * 120},${3740 - p * 420} q18,-26 0,-52 t0,-52`} stroke="#FF8A5A" strokeWidth={9} fill="none" strokeLinecap="round" opacity={0.55 * (1 - p)} />; })}
          <Sassi y0={3790} y1={4300} col="#8A5548" col2="#C08A78" n={18} seme={53} /></g> : null}
        {vede(M.fossa) ? <g><rect x={-60} y={4300} width={1200} height={1700} fill="url(#b-mare)" />
          <Bordo y={4250} col="#1C5E8E" seme={27} />
          <path d="M-60,4300 L150,4480 L110,4800 L240,5080 L170,5400 L300,5720 L-60,5900 Z" fill="#4B4A66" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><path d="M1140,4300 L940,4520 L990,4840 L850,5130 L920,5440 L780,5740 L1140,5900 Z" fill="#413F5B" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
          <path d="M0,4420 L70,4500 L40,4780 M1070,4440 L1010,4540 L1050,4800" stroke="#7C7BA0" strokeWidth={9} fill="none" strokeLinecap="round" />
          <PesceLanterna t={t} x={262 + Math.sin(t * 0.8) * 24} y={5150} k={0.95} /><PesceLanterna t={t + 2} x={850} y={4760} k={-0.62} />
          {Array.from({length: 26}).map((_, i) => { const p = (t * 0.25 + caso(i)) % 1; return <circle key={i} cx={260 + caso(i + 5) * 560 + Math.sin(t * 3 + i) * 10} cy={5850 - p * 1500} r={6 + caso(i + 2) * 14} fill="none" stroke="#BDEBFA" strokeWidth={4} opacity={0.7} />; })}
          {[0, 1, 2].map((i) => { const x = 330 + i * 210, y = 4620 + i * 60 + Math.sin(t * 1.5 + i) * 30, s = 1 + 0.1 * Math.sin(t * 4 + i); return <g key={i} transform={`translate(${x},${y}) scale(${s},${2 - s})`} opacity={0.9}><path d="M-44,0 C-44,-62 44,-62 44,0 Q22,14 0,2 Q-22,14 -44,0 Z" fill="#FF9BD0" stroke={INK} strokeWidth={5} />{[-26, 0, 26].map((k) => <path key={k} d={`M${k},6 q${Math.sin(t * 4 + k) * 12},34 0,64 t0,50`} stroke="#FF9BD0" strokeWidth={7} fill="none" strokeLinecap="round" />)}</g>; })}
        </g> : null}
        {vede(M.kola) ? <g><rect x={-60} y={5900} width={1200} height={1700} fill="url(#b-kola)" /><Bordo y={5850} col="#6B5B73" seme={31} />
          <Sassi y0={5950} y1={7480} col="#857590" col2="#B7A8C2" n={46} seme={71} />
          {[6120, 6420, 6950, 7260].map((y, i) => <path key={y} d={`M-60,${y} C160,${y - 50} 260,${y + 40} 370,${y} M710,${y + 20} C860,${y - 30} 980,${y + 50} 1140,${y}`} stroke="#94829E" strokeWidth={12} fill="none" opacity={0.6} />)}
          {/* il pozzo di Kola: sottile, viene dall'alto e finisce */}
          <g><path d="M860,5880 V6690" stroke={INK} strokeWidth={40} strokeLinecap="round" /><path d="M860,5880 V6690" stroke="#0F0A10" strokeWidth={26} strokeLinecap="round" /><path d="M860,5880 V6640" stroke="#AEB8C2" strokeWidth={11} strokeDasharray="64 8" /><path d="M842,6640 h36 l-18,48 Z" fill="#FFC928" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          </g></g> : null}
        {vede(M.diamanti) ? <g><rect x={-60} y={7500} width={1200} height={2100} fill="url(#b-dia)" /><Bordo y={7450} col="#3C2C5C" seme={37} />
          <Sassi y0={7600} y1={9450} col="#57407C" col2="#8A6FB5" n={34} seme={91} />
          {Array.from({length: 26}).map((_, i) => { const x = caso(i + 400) * 1060 + 10, y = 8180 + caso(i + 430) * 1200; return Math.abs(x - PX) < 200 ? null : <Diamante key={i} x={x} y={y} k={(0.7 + caso(i + 2) * 1.0) * molla(t, T.nascono - 0.9 + caso(i + 8) * 0.9)} r={caso(i + 6) * 60 - 30} t={t} />; })}
        </g> : null}
        {vede(M.mantello) ? <g><rect x={-60} y={9500} width={1200} height={1900} fill="url(#b-man)" /><Bordo y={9450} col="#8E2B34" seme={43} />
          {Array.from({length: 12}).map((_, i) => { const y = 9640 + i * 145; return <path key={i} d={`M-60,${y} C140,${y - 70 + Math.sin(t * 2 + i) * 20} 300,${y + 70} 380,${y} M700,${y} C820,${y - 60} 960,${y + 60 + Math.sin(t * 2 + i) * 20} 1140,${y}`} stroke={i % 2 ? '#FF9A4A' : '#B53A2E'} strokeWidth={20} fill="none" strokeLinecap="round" opacity={0.75} />; })}
          <Sassi y0={9600} y1={11200} col="#A23A34" col2="#FF9A6A" n={26} seme={121} /></g> : null}
        {vede(M.ferro) ? <g><rect x={-60} y={11300} width={1200} height={4000} fill="url(#b-fer)" /><path d={`M-60,11420 V11300 ${Array.from({length: 12}).map((_, i) => `Q${-10 + i * 100},${11300 + Math.sin(t * 4 + i * 1.7) * 46} ${40 + i * 100},11300`).join(' ')} V11420 Z`} fill="#FFD45A" stroke={INK} strokeWidth={8} />
          {Array.from({length: 22}).map((_, i) => { const y = 11460 + i * 150; return <path key={i} d={`M${-200 + ((t * 120 * (i % 2 ? 1 : -1) + caso(i) * 400) % 260)},${y} q120,-56 240,0 t240,0 t240,0 t240,0 t240,0 t240,0`} stroke={i % 2 ? '#FFF0A0' : '#FF6A1F'} strokeWidth={22} fill="none" strokeLinecap="round" opacity={0.7} />; })}
          {Array.from({length: 26}).map((_, i) => { const p = (t * 0.4 + caso(i)) % 1; return <circle key={i} cx={caso(i + 61) * 1080} cy={13800 - p * 2400} r={14 + caso(i + 3) * 30} fill="#FFF3B0" stroke="#FF7A1F" strokeWidth={7} opacity={0.9} />; })}</g> : null}
        {/* pozzo scavato */}
        {Y > -100 && camY < 11300 ? <g>
          <path d={`M${PX - 158},-10 V${Math.min(11300, pozzoFine - 60)} H${PX + 158} V-10 Z`} fill="url(#b-pozzo)" stroke={INK} strokeWidth={9} />
          {Array.from({length: 16}).map((_, i) => { const y = Math.floor(camY / 150) * 150 + i * 150; return y > 0 && y < Math.min(11250, pozzoFine - 150) ? <g key={y}><path d={`M${PX - 154},${y} h22 M${PX + 154},${y} h-22`} stroke="#6E5148" strokeWidth={9} strokeLinecap="round" /></g> : null; })}
          <path d={`M${PX},0 V${Y - 160}`} stroke="#C9BDB2" strokeWidth={6} strokeDasharray="20 10" />
        </g> : null}
        {Y > -118 && Y < 11200 ? Array.from({length: 18}).map((_, i) => { const p = (t * 1.6 + caso(i)) % 1, a = (caso(i + 9) - 0.5) * 2; return <rect key={i} x={PX + a * (90 + 110 * p) - 12} y={Y + 250 - 130 * p + 240 * p * p} width={16 + caso(i) * 14} height={16 + caso(i + 1) * 12} transform={`rotate(${p * 300} ${PX + a * (90 + 110 * p)} ${Y + 250 - 130 * p + 240 * p * p})`} fill="#C9A27A" stroke={INK} strokeWidth={4} opacity={1 - p} />; }) : null}
        <circle cx={PX} cy={Y + 30} r={430} fill="url(#b-faro)" />
        <g transform={`translate(${PX},${Y + (t < T.oggi ? Math.sin(t * 3) * 3 : 0)}) rotate(${Y > 11300 ? Math.sin(t * 3) * 9 : 0})`}><Trivella t={t} giu={giu} /></g>
      </g>
    </svg> : null}
    {/* largo come un piatto */}
    {zoomPiatto > 0.01 ? <svg width={W} height={H} style={{position: 'absolute'}}><g transform={`translate(540,760) scale(${zoomPiatto})`}>
      <circle r={372} fill="#4A3348" stroke={INK} strokeWidth={12} /><circle r={352} fill="#857590" />{Array.from({length: 22}).map((_, i) => { const a = i / 22 * 6.283; return <circle key={i} cx={Math.cos(a) * 318} cy={Math.sin(a) * 318} r={14 + caso(i) * 16} fill="#A596B0" stroke={INK} strokeWidth={4} />; })}
      <circle r={236} fill="#0F0A10" stroke={INK} strokeWidth={12} />
      <g transform={`translate(${K(t, [[piatto + 0.1, 620], [piatto + 0.6, 0]])},0) rotate(${K(t, [[piatto + 0.1, 200], [piatto + 0.6, 0]])})`}><circle r={226} fill="#FDFBF5" stroke={INK} strokeWidth={9} /><circle r={152} fill="#F0EBE0" stroke="#C9BFAE" strokeWidth={7} /><path d="M-70,40 C-96,-40 -20,-76 10,-36 C44,-80 98,-24 66,26 C40,74 -40,76 -70,40 Z" fill="#FFD36A" stroke={INK} strokeWidth={6} /><path d="M-50,20 C-30,-20 0,30 24,-14 M-34,44 C-10,14 20,50 50,8" stroke="#D99A2B" strokeWidth={7} fill="none" strokeLinecap="round" /><circle cx={4} cy={-6} r={24} fill="#D93A2B" stroke={INK} strokeWidth={5} /></g>
      <path d="M-236,300 H236 M-236,276 V324 M236,276 V324" stroke={INK} strokeWidth={22} strokeLinecap="round" /><path d="M-236,300 H236 M-236,276 V324 M236,276 V324" stroke="#FFE54C" strokeWidth={10} strokeLinecap="round" />
    </g></svg> : null}
    {/* la Terra tagliata a metà */}
    {inSpaccato && !esce ? <AbsoluteFill style={{opacity: tra(t, T.s7 + 0.35, T.s7 + 0.75)}}><svg width={W} height={H} style={{position: 'absolute'}}>
      <defs><radialGradient id="b-spazio" cx="0.5" cy="0.35"><stop offset="0" stopColor="#2A3B78" /><stop offset="1" stopColor="#080B1E" /></radialGradient><radialGradient id="b-core"><stop offset="0" stopColor="#FFFFFF" /><stop offset="0.6" stopColor="#FFF0A0" /><stop offset="1" stopColor="#FFC24A" /></radialGradient>
        <radialGradient id="b-raggi"><stop offset="0" stopColor="#FFF6C0" stopOpacity="0.9" /><stop offset="1" stopColor="#FFB02E" stopOpacity="0" /></radialGradient></defs>
      <rect width={W} height={H} fill="url(#b-spazio)" />{Array.from({length: 120}).map((_, i) => <circle key={i} cx={caso(i) * 1080} cy={caso(i + 200) * 1920} r={1 + caso(i + 400) * 2.6} fill="#fff" opacity={0.3 + 0.5 * Math.abs(Math.sin(t * 2 + i))} />)}
      <g transform={`translate(540,${810 - Math.max(0, pTerra) * RT * 0 - K(t, [[T.parte + 0.2, 0], [T.sbuchi - 0.35, 870]])})`}>
        <circle r={RT * 1.05} fill="#63C4FF" opacity={0.35} />
        <circle r={RT} fill="#2F86C9" stroke={INK} strokeWidth={10} />
        {[[-70, 0.16], [-20, 0.2], [48, 0.17], [150, 0.22], [215, 0.15]].map(([a, l], i) => <path key={i} d={`M${Math.sin((a - l * 90) * Math.PI / 180) * RT},${-Math.cos((a - l * 90) * Math.PI / 180) * RT} A${RT},${RT} 0 0 1 ${Math.sin((a + l * 90) * Math.PI / 180) * RT},${-Math.cos((a + l * 90) * Math.PI / 180) * RT}`} stroke="#5FA84C" strokeWidth={RT * 0.05} fill="none" />)}
        {strati.map(([k, c], i) => <circle key={i} r={RT * (k as number) * 0.965} fill={i === 3 ? 'url(#b-core)' : c as string} stroke={INK} strokeWidth={i === 0 ? 4 : 7} />)}
        {Array.from({length: 14}).map((_, i) => { const a = i / 14 * 6.283 + t * 0.05, r = RT * 0.75; return <path key={i} transform={`translate(${Math.cos(a) * r},${Math.sin(a) * r}) rotate(${a * 57.3 + 90})`} d={`M${-RT * 0.09},0 q${RT * 0.045},${-RT * 0.05} ${RT * 0.09},0 t${RT * 0.09},0`} stroke="#FF8A5A" strokeWidth={RT * 0.022} fill="none" strokeLinecap="round" opacity={0.8} />; })}
        {Array.from({length: 9}).map((_, i) => { const a = i / 9 * 6.283 - t * 0.35, r = RT * 0.36; return <path key={i} transform={`translate(${Math.cos(a) * r},${Math.sin(a) * r}) rotate(${a * 57.3 + 90})`} d={`M${-RT * 0.08},0 q${RT * 0.04},${-RT * 0.05} ${RT * 0.08},0 t${RT * 0.08},0`} stroke="#FFE58A" strokeWidth={RT * 0.022} fill="none" strokeLinecap="round" />; })}
        <circle r={RT * (0.34 + 0.02 * Math.sin(t * 5))} fill="url(#b-raggi)" opacity={0.7} />
        {/* il buco: da casa al centro, poi fino all'altra parte */}
        <path d={`M0,${-RT * 1.0} V${Math.max(0, pTerra) * RT}`} stroke={INK} strokeWidth={RT * 0.055} /><path d={`M0,${-RT * 1.0} V${Math.max(0, pTerra) * RT}`} stroke="#3A2620" strokeWidth={RT * 0.034} />
        <g transform={`translate(0,${-RT}) scale(${RT / 455 * 0.2})`}><rect x={-150} y={-330} width={300} height={330} fill="#FFD9A0" stroke={INK} strokeWidth={26} /><path d="M-200,-320 L0,-500 L200,-320 Z" fill="#C9502F" stroke={INK} strokeWidth={26} strokeLinejoin="round" /></g>
        <g transform={`translate(0,${Math.max(0, pTerra) * RT}) scale(${K(t, [[T.s7 + 0.4, 1], [T.s7 + 1.9, 0.33], [T.centro + 0.7, 0.33], [T.sole - 0.5, 1.05], [T.s8 - 0.1, 1.05], [T.s8 + 0.8, 0.33], [T.parte, 0.33], [T.sbuchi - 0.35, 0.5]])}) rotate(${t > T.pesi - 0.4 && t < T.s8 ? (t - T.pesi + 0.4) * 62 * tra(t, T.pesi - 0.4, T.pesi + 0.3) * (1 - tra(t, T.s8 - 0.3, T.s8)) : 0})`}><Trivella t={t} giu={1} /></g>
      </g></svg>
    </AbsoluteFill> : null}
    {/* fuori: in mezzo al Pacifico */}
    {esce ? (() => { const u = t - T.sbuchi + 0.35, e = Math.min(1, u / 0.9), my = 930, salto = u < 1.5 ? -460 * Math.sin(Math.min(1, u / 1.5) * Math.PI) : 0, onde = (y: number, a: number, v: number, s: number) => `M-60,2000 V${y} ${Array.from({length: 9}).map((_, i) => `Q${-10 + i * 140},${y + Math.sin(t * v + i * s) * a} ${60 + i * 140},${y}`).join(' ')} V2000 Z`;
      return <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs><linearGradient id="b-tram" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2F8FE0" /><stop offset="0.55" stopColor="#BDEBFF" /></linearGradient><linearGradient id="b-pac" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2FA9D6" /><stop offset="1" stopColor="#0B3B70" /></linearGradient></defs>
        <rect width={W} height={H} fill="url(#b-tram)" /><circle cx={850} cy={620} r={80} fill="#FFE27A" /><circle cx={850} cy={620} r={150} fill="#FFE27A" opacity={0.3} />
        {[[200, 560, 1], [620, 470, 0.7]].map(([x, y, k], i) => <g key={i} transform={`translate(${x + t * 14 - 600 * 0},${y}) scale(${k})`} fill="#fff"><ellipse rx={110} ry={34} /><circle cx={-40} cy={-22} r={42} /><circle cx={26} cy={-34} r={54} /></g>)}
        {/* Nuova Zelanda lontana a ovest */}
        <g opacity={tra(t, T.nz - 0.5, T.nz)}><path d="M-40,880 L40,790 L90,830 L150,740 L230,850 L300,880 Z" fill="#6E9C7A" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><path d="M128,772 L150,740 L174,774 L152,784 Z" fill="#fff" stroke={INK} strokeWidth={4} /></g>
        <path d={onde(880, 26, 1.6, 1.3)} fill="#2C8FC0" stroke={INK} strokeWidth={7} />
        {u < 1.6 ? <g>{Array.from({length: 34}).map((_, i) => { const a = (caso(i) - 0.5) * 2.4, v = 700 + caso(i + 5) * 900, x = 540 + Math.sin(a) * v * u * 0.6, y = my - Math.cos(a) * v * u + 1150 * u * u; return <circle key={i} cx={x} cy={y} r={14 + caso(i + 2) * 30} fill={i % 3 ? '#BDEBFA' : '#fff'} stroke={INK} strokeWidth={5} />; })}<path d={`M${400 - 60 * e},${my + 40} C440,${my - 700 * Math.sin(e * 3)} 640,${my - 700 * Math.sin(e * 3)} ${680 + 60 * e},${my + 40} Z`} fill="#DDF7FF" stroke={INK} strokeWidth={6} opacity={1 - e * 0.6} /></g> : null}
        {/* trivella che galleggia, omino in salvagente, pinna curiosa */}
        <g transform={`translate(${540 + Math.sin(t * 1.4) * 10},${my + 6 + salto + Math.sin(t * 2.1) * 14}) rotate(${u < 1.5 ? 180 - 180 * Math.min(1, u / 1.3) : Math.sin(t * 1.7) * 6}) scale(1.12)`}><Trivella t={t} giu={0} /></g>
        <path d={onde(1010, 30, 2, 1.7)} fill="url(#b-pac)" stroke={INK} strokeWidth={8} opacity={0.96} />
        {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M${((i * 290 + t * 40) % 1300) - 140},${1090 + (i % 3) * 60} q40,-26 80,0 t80,0`} stroke="#8FE0F7" strokeWidth={10} fill="none" strokeLinecap="round" />)}
        <g transform={`translate(${K(t, [[T.sbuchi + 1, -140], [durata, 860]], Easing.linear)},${1012 + Math.sin(t * 3) * 6})`}><path d="M-60,20 C-30,-30 -6,-86 40,-96 C28,-50 40,-10 62,20 Z" fill="#6F8396" stroke={INK} strokeWidth={7} strokeLinejoin="round" /></g>
      </svg>; })() : null}
    {/* cruscotto: km e gradi */}
    {t > T.oggi - 0.2 ? <div style={{position: 'absolute', left: 0, right: 0, top: 150, display: 'flex', justifyContent: 'center', gap: 22, opacity: tra(t, T.oggi - 0.2, T.oggi + 0.1) * (1 - tra(t, T.s9 - 0.2, T.s9 + 0.1))}}>
      <div style={{background: '#FFC928', border: `8px solid ${INK}`, borderRadius: 26, padding: '6px 32px', fontFamily: 'Anton', fontSize: 92, color: INK, minWidth: 400, textAlign: 'center', whiteSpace: 'nowrap'}}>{testoKm} KM</div>
      {t < T.s8 + 0.1 ? <div style={{background: gradi > 1000 ? '#FF5A2B' : gradi > 60 ? '#FF9A3D' : '#CFEFFF', border: `8px solid ${INK}`, borderRadius: 26, padding: '6px 26px', fontFamily: 'Anton', fontSize: 92, color: INK, minWidth: 230, textAlign: 'center', whiteSpace: 'nowrap'}}>{Math.round(gradi > 1000 ? Math.round(gradi / 100) * 100 : gradi).toLocaleString('it-IT').replace(/^(\d)(\d{3})$/, '$1.$2')}°</div> : null}
    </div> : null}
    <Scritta p={(1 - tra(t, T.oggi - 0.2, T.oggi)) * molla(t, -0.4)} y={150} a="SCAVA SOTTO CASA" b="fino in fondo" size={104} />
    <Scritta p={molla(t, T.grotta - 0.1) * (1 - tra(t, T.s2 - 0.1, T.s2 + 0.2))} a="LA GROTTA PIÙ PROFONDA" />
    <Scritta p={molla(t, T.oro - 0.1) * (1 - tra(t, T.s3 - 0.1, T.s3 + 0.2))} a="MINIERA D'ORO" b="Sudafrica" />
    <Scritta p={molla(t, T.fossa - 0.1) * (1 - tra(t, T.s4 - 0.1, T.s4 + 0.2))} a="FOSSA DELLE MARIANNE" />
    <Scritta p={molla(t, T.buco - 0.1) * (1 - tra(t, T.s5 - 0.1, T.s5 + 0.2))} a={zoomPiatto > 0.5 ? 'LARGO 23 CM' : 'IL BUCO DI KOLA'} b={zoomPiatto > 0.5 ? undefined : t < T.venti - 0.9 ? 'Russia' : `anno ${Math.round(K(t, [[T.venti - 0.9, 1970], [T.venti + 0.7, 1989]], Easing.linear))}`} />
    <Scritta p={molla(t, T.nascono - 0.1) * (1 - tra(t, T.s6 - 0.1, T.s6 + 0.2))} a="QUI NASCONO I DIAMANTI" col="#9FF0FF" />
    <Scritta p={molla(t, T.nuoti - 0.1) * (1 - tra(t, T.s7, T.s7 + 0.3))} a="FERRO LIQUIDO" col="#FFE54C" />
    <Scritta y={1090} p={0} a="" />
    <Scritta p={molla(t, T.centro - 0.1) * (1 - tra(t, T.sole - 0.5, T.sole - 0.3))} y={300} a="CENTRO DELLA TERRA" size={70} />
    <Scritta p={molla(t, T.sole - 0.25) * (1 - tra(t, T.pesi - 0.4, T.pesi - 0.2))} y={300} a="CALDO COME IL SOLE" col="#FFE54C" size={70} />
    <Scritta p={molla(t, T.pesi - 0.1) * (1 - tra(t, T.s8, T.s8 + 0.2))} y={300} a="PESO: 0 KG" size={80} />
    <Scritta p={molla(t, T.nz - 0.1) * (1 - tra(t, T.s9 - 0.2, T.s9 + 0.1))} y={310} a="OCEANO PACIFICO" b="← Nuova Zelanda" />
    <Scritta p={molla(t, T.s9 + 0.05)} y={150} a="TU DOVE" size={120} /><Scritta p={molla(t, T.uscire - 0.2)} y={285} a="VORRESTI USCIRE?" col="#FFE54C" size={120} />
  </AbsoluteFill>;
};

// copertina disegnata: casa in cima, pozzo e trivella giganti, nucleo che brilla in fondo
export const Copertina: React.FC<CopertinaProps> = ({lines}) => {
  const cy = 1690, R = 960, onda = (r: number, n: number, col: string, w: number) => Array.from({length: n}).map((_, i) => { const a = (i + 0.5) / n * Math.PI * 2; return <path key={`${r}${i}`} transform={`translate(${540 + Math.cos(a) * r},${cy + Math.sin(a) * r}) rotate(${a * 57.3 + 90})`} d="M-66,0 q33,-40 66,0 t66,0" stroke={col} strokeWidth={w} fill="none" strokeLinecap="round" />; });
  return <AbsoluteFill style={{background: 'linear-gradient(180deg, #1E8BE0 0%, #A9E2FF 40%)', overflow: 'hidden'}}><svg width={W} height={H}>
    <defs><radialGradient id="cop-n"><stop offset="0" stopColor="#FFFFFF" /><stop offset="0.45" stopColor="#FFF3A0" /><stop offset="1" stopColor="#FFB020" /></radialGradient><radialGradient id="cop-l"><stop offset="0" stopColor="#FFF6C0" stopOpacity="0.85" /><stop offset="1" stopColor="#FFF6C0" stopOpacity="0" /></radialGradient></defs>
    {[[130, 560, 0.9], [960, 600, 1]].map(([x, y, k], i) => <g key={i} transform={`translate(${x},${y}) scale(${k})`} fill="#fff"><ellipse rx={110} ry={34} /><circle cx={-40} cy={-22} r={42} /><circle cx={26} cy={-34} r={54} /></g>)}
    <circle cx={540} cy={cy} r={R} fill="#5FB548" stroke={INK} strokeWidth={14} /><circle cx={540} cy={cy} r={R - 48} fill="#8A5530" stroke={INK} strokeWidth={9} />
    <circle cx={540} cy={cy} r={R - 210} fill="#C93A2A" stroke={INK} strokeWidth={10} /><circle cx={540} cy={cy} r={R - 460} fill="#FF8A1F" stroke={INK} strokeWidth={10} /><circle cx={540} cy={cy} r={270} fill="url(#cop-n)" stroke={INK} strokeWidth={10} />
    {onda(R - 330, 22, '#FF7A4A', 17)}{onda(R - 580, 13, '#FFE27A', 17)}
    {[[190, 960, 0], [860, 930, 20], [300, 880, 50], [780, 870, 10], [90, 1060, 30], [985, 1050, 0]].map(([x, y, r], i) => <path key={i} transform={`translate(${x},${y}) rotate(${r}) scale(1.3)`} d="M-26,8 L-14,-18 L14,-20 L28,4 L10,22 L-14,20 Z" fill="#C9BDB2" stroke={INK} strokeWidth={5} />)}
    <g transform="translate(250,1010) rotate(-24) scale(0.8)"><path d="M-70,0 H70" stroke={INK} strokeWidth={36} strokeLinecap="round" /><path d="M-70,0 H70" stroke="#FFF3DC" strokeWidth={24} />{[[-76, -16], [-76, 16], [76, -16], [76, 16]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={20} fill="#FFF3DC" stroke={INK} strokeWidth={6} />)}</g>
    <path d="M362,734 H718 V1320 H362 Z" fill="#1B0F0D" stroke={INK} strokeWidth={13} />
    <circle cx={540} cy={1010} r={430} fill="url(#cop-l)" />
    {/* casa sul bordo del buco */}
    <g transform="translate(195,795) rotate(-9) scale(0.84)"><rect x={-150} y={-280} width={300} height={290} fill="#FFD9A0" stroke={INK} strokeWidth={11} /><path d="M-196,-272 L0,-430 L196,-272 Z" fill="#D9482B" stroke={INK} strokeWidth={11} strokeLinejoin="round" /><rect x={-40} y={-140} width={80} height={150} fill="#3F7D6E" stroke={INK} strokeWidth={9} />{[-94, 94].map((x) => <g key={x} transform={`translate(${x},-190)`}><rect x={-36} y={-38} width={72} height={76} fill="#9ADCF5" stroke={INK} strokeWidth={8} /><path d="M0,-38 V38 M-36,0 H36" stroke={INK} strokeWidth={6} /></g>)}</g>
    <g transform="translate(900,790) rotate(10)"><path d="M-18,0 L-12,-150 H14 L20,0 Z" fill="#8A5A34" stroke={INK} strokeWidth={9} /><circle cx={0} cy={-215} r={112} fill="#4F9A46" stroke={INK} strokeWidth={10} /><circle cx={-34} cy={-250} r={42} fill="#7CC25C" /></g>
    <g transform="translate(540,955) scale(1.2)"><Trivella t={0.2} giu={1} /></g>
    <Titolone y={425} testo={lines[0]} largo={840} alto={195} />
    <Titolone y={1530} testo={lines[1]} largo={880} alto={190} fondo="#FFC928" col={INK} rot={-3} />
  </svg></AbsoluteFill>;
};

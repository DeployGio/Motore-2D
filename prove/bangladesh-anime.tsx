// PROVA stile anime (Gio 19/12): le frasi 7-9 del Bangladesh rifatte con personaggi anime, stanza dipinta in prospettiva,
// luce dalla finestra con le lamelle, oggetti con materiali e dettagli. Confronto con video_su_misura/bangladesh.tsx.
import React from 'react';
import {AbsoluteFill, Easing} from 'remotion';
import {SuMisuraProps, quando, tra, molla, useT, W, H} from './kit';
import {Materiali, Camera, Piano, Ombra, Particelle, Atmosfera, Lampo, ciglia, parla, transizione, caso} from './scena';
import {AnimeBusto} from './anime';

const L = '#2A1A18';
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const mixC = (c1: string, c2: string, p: number) => {
  const a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16);
  const ch = (sh: number) => Math.round(lerp((a >> sh) & 255, (b >> sh) & 255, p));
  return `rgb(${ch(16)},${ch(8)},${ch(0)})`;
};

// ------------------------------------------------------------------ stanza dell'ufficio (prospettiva centrale)
// m: 0 = notte (luce dei monitor), 1 = mattina (sole dalle lamelle)
const Ufficio: React.FC<{t: number; m: number}> = ({t, m}) => {
  const muro = mixC('#2B3350', '#E9DCC4', m), muroO = mixC('#1D2238', '#C9B79C', m);
  const pav = mixC('#1E2236', '#9C8F80', m), soff = mixC('#151829', '#D8CFC0', m);
  const cielo1 = mixC('#0B1030', '#8EC5F0', m), cielo2 = mixC('#26285A', '#FFE3B0', m);
  return (
    <g>
      <defs>
        <linearGradient id="u-cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={cielo1} /><stop offset="1" stopColor={cielo2} /></linearGradient>
        <linearGradient id="u-muro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={muroO} /><stop offset="0.5" stopColor={muro} /><stop offset="1" stopColor={muroO} /></linearGradient>
        <linearGradient id="u-pav" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={muroO} /><stop offset="1" stopColor={pav} /></linearGradient>
        <linearGradient id="u-raggio" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFF3D0" stopOpacity="0.55" /><stop offset="1" stopColor="#FFF3D0" stopOpacity="0" /></linearGradient>
        <clipPath id="u-fin"><rect x={330} y={420} width={420} height={420} /></clipPath>
      </defs>
      {/* soffitto con pannelli luminosi */}
      <path d="M-200,-200 H1280 L960,330 H120 Z" fill={soff} />
      {[[300, 120], [700, 120], [380, 260], [640, 260]].map(([x, y], i) => (
        <g key={i}><path d={`M${x - 90 + (y < 200 ? -20 : 0)},${y} h${180 + (y < 200 ? 40 : 0)} l-14,30 h${-152 - (y < 200 ? 40 : 0)} Z`} fill={mixC('#3A4060', '#FFFDF4', m)} stroke={L} strokeWidth={2} />
          <rect x={x - 70} y={y + 6} width={140} height={4} fill="#fff" opacity={0.5 * m} /></g>
      ))}
      {/* parete di fondo */}
      <rect x={120} y={330} width={840} height={750} fill="url(#u-muro)" />
      <rect x={120} y={330} width={840} height={750} fill="#000" filter="url(#k-usura)" opacity={0.6} />
      {[260, 400, 680, 820].map((x) => <path key={x} d={`M${x},330 V1080`} stroke={muroO} strokeWidth={3} opacity={0.6} />)}
      {/* finestra con città e lamelle */}
      <rect x={320} y={410} width={440} height={440} fill={mixC('#3A3A44', '#F4F1EA', m)} stroke={L} strokeWidth={4} />
      <g clipPath="url(#u-fin)">
        <rect x={330} y={420} width={420} height={420} fill="url(#u-cielo)" />
        {m > 0.3 ? <circle cx={640} cy={560} r={60} fill="#FFF6D8" opacity={m} /> : <circle cx={420} cy={500} r={28} fill="#F6F2D8" />}
        {Array.from({length: 11}).map((_, k) => {
          const h = 120 + caso(k + 3) * 220, x = 330 + k * 40;
          return <g key={k}>
            <rect x={x} y={840 - h} width={36} height={h} fill={mixC('#141832', '#9DB0C8', m)} opacity={0.9} />
            {Array.from({length: Math.floor(h / 26)}).map((__, r) => <rect key={r} x={x + 6 + (r % 2) * 14} y={846 - h + r * 26} width={8} height={10}
              fill={m < 0.5 ? (caso(k * 7 + r) > 0.55 ? '#FFD98A' : '#283050') : '#C6D3E2'} />)}
          </g>;
        })}
      </g>
      {/* lamelle della veneziana */}
      {Array.from({length: 18}).map((_, k) => <g key={k}>
        <rect x={326} y={418 + k * 23} width={428} height={11} fill={mixC('#5A5C66', '#F6F3EC', m)} stroke={L} strokeWidth={1.5} />
        <rect x={326} y={418 + k * 23} width={428} height={3} fill="#fff" opacity={0.5 * m} />
      </g>)}
      <path d="M540,400 V860" stroke={L} strokeWidth={2} opacity={0.5} />
      <rect x={300} y={846} width={480} height={20} fill={mixC('#3A3A44', '#E8E2D6', m)} stroke={L} strokeWidth={3} />
      {/* scaffale a sinistra con raccoglitori */}
      <g>
        <rect x={140} y={560} width={150} height={520} fill="#6E4A2E" stroke={L} strokeWidth={3} />
        <rect x={140} y={560} width={150} height={520} fill="url(#k-legno)" opacity={0.6} />
        {[0, 1, 2, 3].map((r) => <g key={r}>
          <rect x={146} y={570 + r * 128} width={138} height={112} fill={mixC('#141420', '#3A2A1E', m)} />
          {Array.from({length: 6}).map((_, k) => {
            const col = ['#2E5AA8', '#C23B3B', '#3E8E5A', '#D9A23A', '#6A4AA0', '#2E5AA8'][(k + r * 2) % 6];
            const hh = 92 + (k % 3) * 6;
            return <g key={k} transform={`translate(${150 + k * 22} ${682 + r * 128 - hh}) rotate(${k === 5 ? 8 : 0})`}>
              <rect width={20} height={hh} rx={2} fill={mixC(col, col, 0)} stroke={L} strokeWidth={1.5} />
              <rect x={3} y={14} width={14} height={22} fill="#F4F0E6" opacity={0.9} />
              <circle cx={10} cy={hh - 14} r={4} fill="#111" opacity={0.6} />
            </g>;
          })}
          <rect x={140} y={682 + r * 128} width={150} height={10} fill="#8A5E37" stroke={L} strokeWidth={2} />
        </g>)}
        <rect x={140} y={560} width={150} height={520} fill="#0A0E20" opacity={0.55 * (1 - m)} />
      </g>
      {/* orologio e calendario */}
      <g transform="translate(860 470)">
        <circle r={44} fill="#F7F5EF" stroke={L} strokeWidth={4} />
        {Array.from({length: 12}).map((_, k) => <path key={k} d={`M${Math.sin(k / 6 * Math.PI) * 36},${-Math.cos(k / 6 * Math.PI) * 36} l${Math.sin(k / 6 * Math.PI) * 5},${-Math.cos(k / 6 * Math.PI) * 5}`} stroke={L} strokeWidth={3} />)}
        <path d={`M0,0 L${Math.sin((m > 0.5 ? 9 : 23.6) / 6 * Math.PI) * 20},${-Math.cos((m > 0.5 ? 9 : 23.6) / 6 * Math.PI) * 20}`} stroke={L} strokeWidth={5} strokeLinecap="round" />
        <path d={`M0,0 L${Math.sin(t * 0.5) * 32},${-Math.cos(t * 0.5) * 32}`} stroke="#C23B3B" strokeWidth={2} />
        <circle r={4} fill={L} />
        <ellipse cx={-14} cy={-20} rx={18} ry={8} fill="#fff" opacity={0.6} transform="rotate(-30)" />
        <circle r={44} fill="#0A0E20" opacity={0.5 * (1 - m)} />
      </g>
      <g transform="translate(830 600)">
        <rect x={-50} y={0} width={100} height={120} fill="#FBF8F0" stroke={L} strokeWidth={3} />
        <rect x={-50} y={0} width={100} height={30} fill="#C23B3B" />
        <text x={0} y={22} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={18} fill="#fff">FEB 2016</text>
        <text x={0} y={82} textAnchor="middle" fontFamily="Anton" fontSize={52} fill={L}>5</text>
        <text x={0} y={108} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={16} fill="#666">VENERDÌ</text>
        <rect x={-50} y={0} width={100} height={120} fill="#0A0E20" opacity={0.5 * (1 - m)} />
      </g>
      {/* pavimento */}
      <path d="M120,1080 H960 L1500,2200 H-420 Z" fill="url(#u-pav)" />
      {Array.from({length: 9}).map((_, k) => <path key={k} d={`M${120 + k * 105},1080 L${-420 + k * 240},2200`} stroke={muroO} strokeWidth={2} opacity={0.5} />)}
      {[1130, 1210, 1330, 1500, 1750].map((y) => <path key={y} d={`M-400,${y} H1500`} stroke={muroO} strokeWidth={2} opacity={0.5} />)}
      {/* pareti laterali */}
      <path d="M-200,-200 L120,330 V1080 L-420,2200 H-600 V-200 Z" fill={muroO} />
      <path d="M1280,-200 L960,330 V1080 L1500,2200 H1700 V-200 Z" fill={muroO} />
      <path d="M120,330 V1080 M960,330 V1080" stroke={L} strokeWidth={2} opacity={0.4} />
      {/* raggi di sole dalle lamelle: strisce sul pavimento e nell'aria */}
      {m > 0.05 ? <g style={{mixBlendMode: 'screen'}} opacity={m}>
        <path d="M330,850 L750,850 L1200,1920 L-150,1920 Z" fill="url(#u-raggio)" opacity={0.5} />
        {Array.from({length: 9}).map((_, k) => <path key={k} d={`M${180 + k * 90},${1180 + k * 6} l${80},0 l${70},${46} l${-80},0 Z`} fill="#FFF3D0" opacity={0.28} transform={`skewX(-24)`} />)}
      </g> : null}
      {/* pianta vicino alla finestra */}
      <g transform="translate(250 1080)">
        <path d="M-40,0 L-32,-70 H32 L40,0 Z" fill="#B8643A" stroke={L} strokeWidth={3} />
        <path d="M-32,-70 H32 V-58 H-32 Z" fill="#9A4E2A" />
        {Array.from({length: 9}).map((_, k) => {
          const a = -70 + k * 17 + Math.sin(t * 1.3 + k) * 3;
          return <g key={k} transform={`translate(0 -66) rotate(${a})`}>
            <path d="M0,0 C-22,-50 -14,-110 0,-140 C14,-110 22,-50 0,0 Z" fill={k % 2 ? '#3E8E4A' : '#2F7A3C'} stroke={L} strokeWidth={2} />
            <path d="M0,-4 V-130" stroke="#1F5A2A" strokeWidth={2} /><path d="M0,0 C-10,-40 -8,-90 0,-130 C-4,-90 -2,-40 0,0 Z" fill="#5FB06A" opacity={0.6 * m} />
          </g>;
        })}
        <rect x={-80} y={-260} width={160} height={260} fill="#0A0E20" opacity={0.5 * (1 - m)} />
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ stampante laser d'ufficio, dettagliata
const Stampante: React.FC<{t: number; x: number; y: number; s?: number; m: number; err: number; esce: number; riparte: number}> = ({t, x, y, s = 1, m, err, esce, riparte}) => {
  const lampeggia = err > 0 && Math.floor(t * 3) % 2 === 0;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <Ombra x={0} y={330} larga={520} />
      {/* mobiletto */}
      <rect x={-210} y={120} width={420} height={210} rx={10} fill="#5A5F6A" stroke={L} strokeWidth={4} />
      <rect x={-196} y={134} width={190} height={84} rx={6} fill="#6A707C" stroke={L} strokeWidth={2.5} /><rect x={6} y={134} width={190} height={84} rx={6} fill="#6A707C" stroke={L} strokeWidth={2.5} />
      <rect x={-196} y={230} width={392} height={84} rx={6} fill="#6A707C" stroke={L} strokeWidth={2.5} />
      {[-100, 100].map((hx) => <rect key={hx} x={hx - 30} y={170} width={60} height={10} rx={5} fill="#C9CED6" stroke={L} strokeWidth={2} />)}
      <rect x={-30} y={266} width={60} height={10} rx={5} fill="#C9CED6" stroke={L} strokeWidth={2} />
      {/* corpo della stampante */}
      <path d="M-230,120 V-120 Q-230,-150 -200,-150 H200 Q230,-150 230,-120 V120 Z" fill="#E6E8EC" stroke={L} strokeWidth={4.5} strokeLinejoin="round" />
      <path d="M-230,120 V-120 Q-230,-150 -200,-150 H-150 Q-180,-150 -180,-120 V120 Z" fill="#C3C8D0" />
      <path d="M-200,-146 H200" stroke="#fff" strokeWidth={6} opacity={0.8} />
      {/* vassoi carta */}
      {[20, 70].map((ty) => <g key={ty}><rect x={-200} y={ty} width={330} height={42} rx={4} fill="#D3D7DD" stroke={L} strokeWidth={3} /><rect x={-60} y={ty + 14} width={80} height={12} rx={6} fill="#9AA2AE" stroke={L} strokeWidth={2} /></g>)}
      {/* uscita fogli e coperchio */}
      <path d="M-180,-150 L-160,-210 H170 L190,-150 Z" fill="#D7DBE1" stroke={L} strokeWidth={4} strokeLinejoin="round" />
      <path d="M-150,-200 H150" stroke="#2A2D34" strokeWidth={10} />
      {/* foglio che esce o inceppato */}
      {esce > 0 && err <= 0 ? <g transform={`translate(0 ${-200 - esce * 110})`}>
        <path d="M-120,0 L-116,-150 H116 L120,0 Z" fill="#FBFAF6" stroke={L} strokeWidth={3} />
        {[0, 1, 2, 3].map((k) => <rect key={k} x={-96} y={-130 + k * 24} width={150 - k * 24} height={8} rx={4} fill="#B9B2A2" />)}
        <text x={0} y={-24} textAnchor="middle" fontFamily="Anton" fontSize={26} fill="#2A2D34">$ 20.000.000</text>
      </g> : null}
      {err > 0 ? <g opacity={err}>
        <path d="M-110,-200 L-90,-262 L-40,-236 L-6,-280 L40,-240 L84,-272 L110,-200 Z" fill="#FBFAF6" stroke={L} strokeWidth={3} strokeLinejoin="round" />
        <path d="M-90,-262 L-60,-214 M-6,-280 L-14,-214 M84,-272 L60,-214" stroke="#C9C2B0" strokeWidth={3} />
        <path d="M-40,-236 L-30,-208" stroke={L} strokeWidth={2} opacity={0.5} />
      </g> : null}
      {/* pannello comandi */}
      <rect x={90} y={-120} width={124} height={110} rx={10} fill="#2E323A" stroke={L} strokeWidth={3.5} />
      <rect x={102} y={-108} width={100} height={52} rx={4} fill={err > 0 ? (lampeggia ? '#5A1210' : '#2A0A0A') : '#0F2A1E'} />
      <text x={152} y={-70} textAnchor="middle" fontFamily="Anton" fontSize={30} fill={err > 0 ? (lampeggia ? '#FF4A3D' : '#7A2A22') : '#5CFF9A'}>{err > 0 ? 'ERR' : riparte > 0 ? 'OK' : '...'}</text>
      {[0, 1, 2].map((k) => <circle key={k} cx={114 + k * 36} cy={-30} r={9} fill={k === 2 && err > 0 && lampeggia ? '#FF4A3D' : '#4A4F58'} stroke={L} strokeWidth={2} />)}
      {err > 0 && lampeggia ? <circle cx={186} cy={-30} r={40} fill="url(#k-luce-rossa)" style={{mixBlendMode: 'screen'}} /> : null}
      {/* griglia di aerazione e marca */}
      {Array.from({length: 6}).map((_, k) => <rect key={k} x={-200 + k * 14} y={-110} width={6} height={60} rx={3} fill="#B9BEC6" />)}
      <text x={-60} y={-70} fontFamily="Montserrat" fontWeight={800} fontSize={20} fill="#8A909A">LASERJET</text>
      <rect x={-230} y={-150} width={460} height={480} fill="#0A0E20" opacity={0.45 * (1 - m)} />
      {/* bagliore del monitor sulla stampante di notte */}
      {m < 0.5 ? <ellipse cx={-120} cy={-40} rx={160} ry={120} fill="url(#k-luce-fredda)" opacity={0.5 * (1 - m)} style={{mixBlendMode: 'screen'}} /> : null}
    </g>
  );
};

// ------------------------------------------------------------------ New York: scrivania vuota col telefono che squilla
const ScrivaniaNY: React.FC<{t: number; squilla: boolean}> = ({t, squilla}) => {
  const vib = squilla ? Math.sin(t * 60) * 4 : 0;
  return (
    <g>
      <rect x={-200} y={-200} width={1480} height={2400} fill="#2A3048" />
      {/* finestre di Manhattan, sabato mattina */}
      <rect x={60} y={260} width={960} height={720} fill="#9CC4E8" stroke={L} strokeWidth={4} />
      {Array.from({length: 14}).map((_, k) => {
        const h = 260 + caso(k) * 380, x = 60 + k * 70;
        return <g key={k}><rect x={x} y={980 - h} width={64} height={h} fill={k % 2 ? '#6F86A8' : '#8197B8'} />
          {Array.from({length: Math.floor(h / 30)}).map((__, r) => <rect key={r} x={x + 8} y={990 - h + r * 30} width={48} height={12} fill="#B9CCE4" opacity={0.7} />)}</g>;
      })}
      {[300, 540, 780].map((x) => <rect key={x} x={x - 6} y={260} width={12} height={720} fill="#3A4058" />)}
      <rect x={60} y={600} width={960} height={10} fill="#3A4058" />
      <rect x={-200} y={980} width={1480} height={1300} fill="#3A3E52" />
      {/* scrivania */}
      <path d="M-100,1040 H1180 L1260,1500 H-180 Z" fill="#7A5434" stroke={L} strokeWidth={4} />
      <path d="M-100,1040 H1180 L1260,1500 H-180 Z" fill="url(#k-legno)" opacity={0.5} />
      <path d="M-100,1040 H1180" stroke="#fff" strokeWidth={6} opacity={0.25} />
      {/* sedia vuota */}
      <g transform="translate(260 920)"><path d="M-110,-260 Q0,-300 110,-260 L96,60 H-96 Z" fill="#1E2230" stroke={L} strokeWidth={4} /><path d="M-90,-240 Q0,-270 60,-250 L40,40 H-80 Z" fill="#2C3244" /></g>
      {/* targhetta e tazza fredda */}
      <g transform="translate(820 1120)"><path d="M-110,0 L-90,-60 H90 L110,0 Z" fill="#C9A24A" stroke={L} strokeWidth={3} /><text x={0} y={-20} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={22} fill={L}>FEDERAL RESERVE</text></g>
      <g transform="translate(660 1130)"><path d="M-36,-70 H36 L30,0 H-30 Z" fill="#F4F0E6" stroke={L} strokeWidth={3} /><path d="M36,-56 q26,6 0,36" fill="none" stroke={L} strokeWidth={5} /></g>
      {/* telefono che squilla */}
      <g transform={`translate(${430 + vib} 1200) rotate(${vib * 0.6})`}>
        <Ombra x={0} y={40} larga={300} />
        <path d="M-130,30 L-110,-70 H110 L130,30 Z" fill="#1E2028" stroke={L} strokeWidth={4} />
        <path d="M-140,-80 Q-150,-130 -110,-130 H110 Q150,-130 140,-80 Q120,-60 100,-80 H-100 Q-120,-60 -140,-80 Z" fill="#2A2D36" stroke={L} strokeWidth={4} />
        {Array.from({length: 12}).map((_, k) => <rect key={k} x={-60 + (k % 3) * 44} y={-50 + Math.floor(k / 3) * 18} width={32} height={12} rx={3} fill="#4A4F5C" />)}
        <rect x={70} y={-54} width={40} height={20} rx={3} fill={squilla && Math.floor(t * 6) % 2 ? '#FF4A3D' : '#5A1A18'} />
      </g>
      {squilla ? [0, 1, 2].map((k) => {
        const q = ((t * 1.6) + k / 3) % 1;
        return <path key={k} d={`M${430 - 160 - q * 60},${1080 - q * 40} q-30,-50 0,-100 M${430 + 160 + q * 60},${1080 - q * 40} q30,-50 0,-100`} stroke="#FFD24A" strokeWidth={8} fill="none" opacity={1 - q} strokeLinecap="round" />;
      }) : null}
      <rect x={-200} y={-200} width={1480} height={2400} fill="#F4D9A8" opacity={0.08} style={{mixBlendMode: 'screen'}} />
    </g>
  );
};

export const Attuale: React.FC<SuMisuraProps> = ({parole, frasi}) => {
  const t = useT();
  const Q = (f: number, w?: string) => quando(frasi, parole, f, w);
  const f7 = frasi[7]?.s ?? 0, f8 = frasi[8]?.s ?? 0, f9 = frasi[9]?.s ?? 0, f10 = frasi[10]?.s ?? 999;
  const tBlocc = Q(7, 'bloccato'), tTrova = Q(8, 'trova'), tGuasto = Q(8, 'guasto'), tLascia = Q(8, 'lascia');
  const tRip = Q(9, 'ripartire'), tWeek = Q(9, 'weekend'), tNess = Q(9, 'nessuno');
  // mattina: la luce cambia all'inizio della frase 8
  const m = tra(t, f8 - 0.2, f8 + 1.2);
  const esce = t < tBlocc ? ((t - f7) * 0.7) % 1 : 0;
  const err = t >= tBlocc && t < tRip ? 1 : 0;
  // espressioni e pose dell'impiegato
  const esp = t < tTrova + 0.2 ? 'calmo' : t < tGuasto ? 'sorpreso' : t < tLascia ? 'perplesso' : 'sollevato';
  const posa = t < tGuasto ? 'giu' : t < tLascia ? 'grattatesta' : 'alza_spalle';
  const entra = molla(t, f8 + 0.4, 30, 14);
  const esceDx = tra(t, tLascia + 1.0, tLascia + 2.2, Easing.in(Easing.cubic));
  // camera: notte larga -> spinta sulla stampante su "bloccato"; mattina mezzo busto; "guasto" primo piano; poi largo
  const chiavi = [
    {t: f7, x: 540, y: 900, z: 1.0}, {t: tBlocc - 0.3, x: 620, y: 960, z: 1.15}, {t: tBlocc + 0.6, x: 720, y: 930, z: 1.65},
    {t: f8 + 0.2, x: 600, y: 920, z: 1.1}, {t: tTrova, x: 560, y: 900, z: 1.25}, {t: tGuasto, x: 460, y: 820, z: 1.6},
    {t: tLascia + 0.6, x: 540, y: 900, z: 1.15}, {t: tRip, x: 700, y: 930, z: 1.5},
  ];
  const tr = transizione(t, tWeek - 0.3, 'spinta', 0.5);
  if (t < f7 - 0.5 || t > f10 + 0.5) return <AbsoluteFill style={{background: '#111'}} />;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H}>
        <Materiali />
        <g transform={tr.esce.transform} opacity={tr.esce.opacity}>
          <Camera t={t} chiavi={chiavi} scosse={[tBlocc]}>
            <Piano profondita={0.25}><Ufficio t={t} m={m} /></Piano>
            {m > 0.3 ? <Particelle t={t} tipo="polvere" n={50} x={250} y={700} w={600} h={700} o={m} /> : null}
            <Stampante t={t} x={760} y={1010} s={0.85} m={m} err={err} esce={esce} riparte={t > tRip ? 1 : 0} />
            {t > tRip ? Array.from({length: 7}).map((_, k) => {
              const q = ((t - tRip) * 0.9 + k * 0.17) % 1;
              return <g key={k} transform={`translate(${760 + Math.sin(k * 2.1) * 260 * q} ${820 - q * 500 + q * q * 700}) rotate(${(k * 50 + q * 200) % 360})`} opacity={1 - q * 0.6}>
                <rect x={-60} y={-80} width={120} height={160} fill="#FBFAF6" stroke={L} strokeWidth={3} />
                {[0, 1, 2].map((r) => <rect key={r} x={-44} y={-60 + r * 24} width={80 - r * 14} height={7} rx={3} fill="#B9B2A2" />)}
              </g>;
            }) : null}
            {/* monitor acceso di notte sulla scrivania davanti */}
            <g transform="translate(250 1160)">
              <path d="M-280,40 H420 L460,320 H-320 Z" fill="#6E4A2E" stroke={L} strokeWidth={4} />
              <path d="M-280,40 H420 L460,320 H-320 Z" fill="url(#k-legno)" opacity={0.55} />
              <path d="M-280,40 H420" stroke="#fff" strokeWidth={5} opacity={0.3} />
              <g transform="translate(-40 -150)">
                <rect x={-150} y={-110} width={300} height={200} rx={10} fill="#22252C" stroke={L} strokeWidth={4} />
                <rect x={-136} y={-96} width={272} height={168} fill={m < 0.5 ? '#0B2A1A' : '#1C2A3A'} />
                {m < 0.5 ? Array.from({length: 8}).map((_, k) => <rect key={k} x={-120} y={-86 + k * 20} width={60 + ((k * 53 + Math.floor(t * 6) * 17) % 170)} height={8} fill={k % 3 ? '#39FF88' : '#F2C14E'} opacity={0.85} />) : <rect x={-110} y={-70} width={220} height={120} fill="#2E4A6A" />}
                <rect x={-20} y={90} width={40} height={40} fill="#3A3E46" stroke={L} strokeWidth={3} /><rect x={-70} y={126} width={140} height={14} rx={5} fill="#4A4F58" stroke={L} strokeWidth={3} />
                {m < 0.5 ? <ellipse cx={0} cy={0} rx={300} ry={240} fill="url(#k-luce-fredda)" opacity={0.6} style={{mixBlendMode: 'screen'}} /> : null}
              </g>
              <g transform="translate(220 10)"><path d="M-30,-60 H30 L26,10 H-26 Z" fill="#F4F0E6" stroke={L} strokeWidth={3} /><path d="M30,-48 q22,6 0,32" fill="none" stroke={L} strokeWidth={5} />
                {m > 0.5 ? [0, 1].map((k) => <path key={k} d={`M${-8 + k * 16},-70 q${10 * Math.sin(t * 2 + k)},-20 0,-40`} stroke="#fff" strokeWidth={4} fill="none" opacity={0.5} />) : null}</g>
              <rect x={-200} y={60} width={240} height={50} rx={6} fill="#D8DCE2" stroke={L} strokeWidth={3} transform="skewX(-10)" />
            </g>
            {/* l'impiegato (mattina) */}
            {t > f8 + 0.2 ? (
              <g transform={`translate(${(1 - entra) * -500 + esceDx * -700} 0)`}>
                <AnimeBusto t={t} x={420} y={1240} s={1.05} espressione={esp as any} posa={posa as any} gx={t < tLascia ? 0.9 : -0.6} gy={-0.1}
                  ciglia={ciglia(t, 3)} gira={t < tLascia ? 6 : -4}
                  aspetto={{pelle: '#C68B5E', pelleOmbra: '#9A6440', capelli: '#15131C', capelliLuce: '#3E4A66', badge: true, cravatta: '#24406E', camiciaOmbra: '#B4BCCB'}} />
              </g>
            ) : null}
          </Camera>
        </g>
        {t > tWeek - 0.4 ? <g transform={tr.entra.transform} opacity={tr.entra.opacity}>
          <Camera t={t} chiavi={[{t: tWeek, x: 540, y: 960, z: 1.0}, {t: tNess, x: 470, y: 1080, z: 1.35}]}><ScrivaniaNY t={t} squilla={t > tWeek + 0.2} /></Camera>
          <g transform="translate(540 330)" opacity={tra(t, tWeek, tWeek + 0.3)}>
            <rect x={-200} y={-60} width={400} height={110} rx={14} fill="#1E2A4A" stroke={L} strokeWidth={4} />
            <text x={0} y={-16} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={26} fill="#9FC4FF">NEW YORK</text>
            <text x={0} y={34} textAnchor="middle" fontFamily="Anton" fontSize={48} fill="#fff">SABATO, 9:00</text>
          </g>
        </g> : null}
        <Lampo t={t} da={tBlocc} d={0.2} col="#FF5A4A" />
        <Atmosfera tono={m < 0.5 ? 'notte' : null} vignetta={0.45} />
      </svg>
    </AbsoluteFill>
  );
};

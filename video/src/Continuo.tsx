// Animazioni CONTINUE (Gio 14/12 notte: "un'animazione adattata all'idea per tutto il video, più fluida").
// Un solo componente resta sullo schermo per tutto il video: niente tagli tra le scene, la camera si muove con
// molle da un'inquadratura all'altra e ogni frase aggiunge o toglie un pezzo allo stesso mondo.
// Short.tsx unisce i segmenti consecutivi dello stesso tipo continuo e passa al componente tutte le tappe
// (keys: start/end assoluti + stage), così ogni grandezza (colore, camera, anno) passa morbida da una tappa all'altra.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Segment, Theme} from './Short';
import {TordesillasStory} from './Geo';
import {OminiStory} from './Omini';

const W = 1080;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a: string, b: string, t: number) => {
  const pa = hex(a), pb = hex(b), k = Math.max(0, Math.min(1, t));
  return '#' + pa.map((v, i) => Math.round(v + (pb[i] - v) * k).toString(16).padStart(2, '0')).join('');
};
const rnd = (i: number, s = 1) => (((Math.sin(i * 12.9898 * s + 78.233) * 43758.5453) % 1) + 1) % 1;

export type ContinuousProps = {keys: Segment[]; theme: Theme; t0: number};

// Stato di una tappa -> valore numerico che si sposta morbido quando cambia la tappa.
// p = quanto siamo dentro la tappa corrente (secondi), dur = transizione.
export const useStageClock = (keys: Segment[], t0: number) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = t0 + frame / fps;
  let k = 0;
  for (let i = 0; i < keys.length; i++) if (t >= keys[i].start - 0.05) k = i;
  const cur = keys[k];
  const local = t - cur.start; // secondi da inizio tappa
  const len = Math.max(0.5, cur.end - cur.start);
  // valore che va dal valore della tappa precedente a quello attuale in `tr` secondi
  const blend = <T,>(get: (s: Segment, i: number) => number, tr = 1.1, ease = Easing.inOut(Easing.cubic)) => {
    const a = k > 0 ? get(keys[k - 1], k - 1) : get(cur, k);
    const b = get(cur, k);
    return a + (b - a) * interpolate(local, [0, tr], [0, 1], {...clamp, easing: ease});
  };
  const sp = (delay = 0, cfg: any = {damping: 14, stiffness: 120}) =>
    spring({frame: Math.round((local - delay) * fps), fps, config: cfg});
  return {t, k, cur, local, len, blend, sp, frame, fps};
};

// ------------------------------------------------------------------ STATUA DELLA LIBERTÀ, tutta la storia
// stage: 0 inaugurazione 1886 (rame lucido, fuochi) · 1 le 300 lastre · 2 pioggia, sale, fumo di carbone ·
// 3 diventa bruna · 4 secchio di vernice 1906 · 5 la protesta · 6 la domanda (buio) · 7 lente: la patina è uno scudo ·
// 8 tutta verde, 1920 · 9 "armatura": sotto c'è ancora il rame (chiude in loop col primo fotogramma).
const COPPER = '#E0904E', COPPER_HI = '#FFC58A', BROWN = '#5E3A26', VERD = '#5FA98C', VERD_HI = '#9AD9BE';
const GREEN_AT = [0, 0.02, 0.14, 0.34, 0.5, 0.6, 0.66, 0.82, 1, 1];
const YEAR_AT = [1886, 1886, 1890, 1900, 1906, 1906, 1906, 1910, 1920, 2026];
// camera: centro (in coordinate della statua) e zoom
const CAM: [number, number, number][] = [
  [540, 640, 0.86], [548, 760, 1.65], [540, 700, 0.8], [540, 470, 1.45], [600, 660, 0.9],
  [540, 720, 0.84], [540, 560, 1.05], [520, 700, 1.0], [540, 640, 0.86], [540, 640, 0.86],
];
const SKY_TOP = ['#1A1430', '#1A1D34', '#2A333D', '#2C3236', '#30363B', '#2E3236', '#0B0D12', '#33485A', '#3D6286', '#1A1430'];
const SKY_BOT = ['#C2654A', '#7A5260', '#5E6B72', '#6B6862', '#6E716F', '#5D5F60', '#1A1C22', '#7FA0B0', '#D8C39A', '#C2654A'];
const RAIN_AT = [0, 0, 1, 0.8, 0.35, 0.2, 0, 0.6, 0, 0];

const colorAt = (g: number) => (g < 0.34 ? mix(COPPER, BROWN, g / 0.34) : mix(BROWN, VERD, (g - 0.34) / 0.66));

const BODY = 'M430 985 C446 860 452 730 466 610 L486 528 C500 512 580 512 594 528 L614 610 C628 730 636 860 650 985 Z';
const SPOTS = Array.from({length: 170}, (_, i) => ({x: 410 + 270 * rnd(i, 1.3), y: 110 + 880 * rnd(i, 2.1), k: rnd(i, 3.7)}));

const Shapes: React.FC = () => (
  <>
    <path d={BODY} />
    <circle cx={540} cy={470} r={40} />
    <rect x={526} y={498} width={28} height={30} />
    <polygon points="498,540 530,524 490,300 456,310" />
    <polygon points="586,540 600,560 650,585 640,600 592,590" />
    <polygon points="575,560 650,578 634,705 560,688" />
    <rect x={460} y={238} width={18} height={66} />
    <polygon points="446,240 492,240 484,214 454,214" />
    {Array.from({length: 7}).map((_, i) => {
      const a = (-160 + i * (140 / 6)) * Math.PI / 180;
      const cx = 540 + 36 * Math.cos(a), cy = 462 + 36 * Math.sin(a);
      const tx = 540 + 100 * Math.cos(a), ty = 462 + 100 * Math.sin(a);
      const nx = -Math.sin(a) * 10, ny = Math.cos(a) * 10;
      return <polygon key={i} points={`${cx + nx},${cy + ny} ${cx - nx},${cy - ny} ${tx},${ty}`} />;
    })}
  </>
);

const Chip: React.FC<{text: string; x: number; y: number; s: number; color?: string; size?: number; rot?: number}> = ({text, x, y, s, color = '#F5E9D2', size = 54, rot = 0}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${0.4 + 0.6 * s}) rotate(${rot}deg)`, opacity: Math.min(1, s * 1.4),
    padding: '14px 30px', borderRadius: 18, background: 'rgba(12,14,18,0.82)', border: `4px solid ${color}`, color, fontFamily: 'Anton',
    fontSize: size, letterSpacing: 2, whiteSpace: 'nowrap', boxShadow: '0 12px 30px rgba(0,0,0,0.5)'}}>{text}</div>
);

export const LibertyStory: React.FC<ContinuousProps> = ({keys, theme, t0}) => {
  const c = useStageClock(keys, t0);
  const {frame, k, local, len, sp} = c;
  const st = (s: Segment) => Math.max(0, Math.min(9, s.stage ?? 0));
  const stage = st(c.cur);
  const total = keys[keys.length - 1].end - keys[0].start;

  // --- grandezze continue
  const gPrev = k > 0 ? GREEN_AT[st(keys[k - 1])] : GREEN_AT[stage];
  const g = gPrev + (GREEN_AT[stage] - gPrev) * interpolate(local, [0.1, Math.max(0.6, len * 0.85)], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
  const camX = c.blend((s) => CAM[st(s)][0], 1.3), camY = c.blend((s) => CAM[st(s)][1], 1.3), zoom = c.blend((s) => CAM[st(s)][2], 1.3);
  const year = c.blend((s) => YEAR_AT[st(s)], Math.max(0.8, len * 0.7), Easing.out(Easing.cubic));
  const rain = c.blend((s) => RAIN_AT[st(s)], 1.0);
  const skyK = interpolate(local, [0, 1.2], [0, 1], clamp);
  const prevSt = k > 0 ? st(keys[k - 1]) : stage;
  const skyTop = mix(SKY_TOP[prevSt], SKY_TOP[stage], skyK), skyBot = mix(SKY_BOT[prevSt], SKY_BOT[stage], skyK);
  const body = colorAt(g);
  const spread = Math.max(0, (g - 0.3) / 0.7);
  const drift = Math.sin(frame / 90) * 6; // respiro della camera: mai fermo del tutto
  const camT = `translate(540 ${770 + drift}) scale(${zoom}) translate(${-camX} ${-camY})`;
  const flick = 1 + 0.08 * Math.sin(frame / 2.3) + 0.05 * Math.sin(frame / 1.3);
  const on = (s: number) => (stage === s ? 1 : 0);
  const fade = (s: number, a = 0.15) => (stage === s ? interpolate(local, [0, 0.35], [0, 1], clamp) * interpolate(local, [len - a, len + 0.3], [1, 0], clamp) : 0);
  const glow = stage === 0 || stage === 9 ? 1 : 0;
  const shine = Math.max(0, 1 - g / 0.2);
  const sweep = ((frame % 80) / 80) * 900 - 250;

  // --- secchio di vernice (4) che vola via alla protesta (5)
  const bucketIn = stage === 4 ? sp(0.3, {damping: 11, stiffness: 90}) : stage === 5 ? 1 : 0;
  const bucketOut = stage === 5 ? sp(0.9, {damping: 20, stiffness: 60}) : 0;
  // --- lente (7)
  const lens = stage === 7 ? sp(0.2, {damping: 13, stiffness: 110}) * interpolate(local, [len - 0.35, len + 0.1], [1, 0], clamp) : 0;
  // --- armatura (9): sotto il verde riappare il rame, come al primo fotogramma
  const reveal = stage === 9 ? interpolate(local, [len * 0.45, len * 0.95], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)}) : 0;

  return (
    <AbsoluteFill style={{background: `linear-gradient(${skyTop} 0%, ${skyBot} 72%)`, overflow: 'hidden'}}>
      {/* sole / luna basso dietro la statua */}
      <div style={{position: 'absolute', left: 540 - 300, top: 760 - 300 + drift, width: 600, height: 600, borderRadius: 300,
        background: `radial-gradient(circle, ${mix('#FFD9A0', '#CFE7FF', g)}55 0%, rgba(0,0,0,0) 70%)`, opacity: 1 - rain * 0.7}} />
      {/* skyline lontano di Manhattan */}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
        {Array.from({length: 26}).map((_, i) => {
          const h = 40 + 120 * rnd(i, 5.1) + (i > 14 && i < 20 ? 60 : 0);
          return <rect key={i} x={i * 44 - 10} y={1238 - h} width={40} height={h} fill={mix(skyBot, '#000000', 0.55)} opacity={0.7} />;
        })}
      </svg>
      {/* nuvole */}
      {[0, 1, 2, 3].map((i) => (
        <div key={i} style={{position: 'absolute', top: 280 + i * 150, left: ((frame * (0.5 + i * 0.25) + i * 380) % 1700) - 450, width: 560, height: 100,
          borderRadius: 60, background: `rgba(255,255,255,${0.05 + 0.08 * rain})`, filter: 'blur(16px)'}} />
      ))}
      {/* fuochi d'artificio dell'inaugurazione (0) */}
      {stage === 0 ? [0, 1, 2, 3, 4].map((i) => {
        const t = local - 0.25 - i * 0.55;
        if (t < 0 || t > 1.4) return null;
        const x = [210, 860, 330, 760, 540][i], y = [430, 360, 290, 520, 250][i];
        const r = interpolate(t, [0, 0.9], [0, 170], {...clamp, easing: Easing.out(Easing.cubic)});
        const o = interpolate(t, [0.5, 1.4], [1, 0], clamp);
        const col = ['#FFD27A', '#FF8A5B', '#F5E9D2', '#FFB347', '#FFE6A8'][i];
        return (
          <svg key={i} width={W} height={1920} style={{position: 'absolute', top: 0, opacity: o}}>
            {Array.from({length: 18}).map((_, j) => {
              const a = (j / 18) * Math.PI * 2;
              return <line key={j} x1={x + Math.cos(a) * r * 0.55} y1={y + Math.sin(a) * r * 0.55 + t * 30} x2={x + Math.cos(a) * r} y2={y + Math.sin(a) * r + t * 40}
                stroke={col} strokeWidth={6} strokeLinecap="round" />;
            })}
          </svg>
        );
      }) : null}

      {/* LA STATUA, sempre la stessa: cambia solo colore, camera e ciò che le succede intorno */}
      <svg width={W} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', top: 0}}>
        <defs>
          <clipPath id="lib2"><Shapes /></clipPath>
          <filter id="soft2"><feGaussianBlur stdDeviation="5" /></filter>
          <linearGradient id="libshade2" x1="0" x2="1">
            <stop offset="0" stopColor="#000" stopOpacity="0.4" />
            <stop offset="0.42" stopColor="#fff" stopOpacity="0.16" />
            <stop offset="1" stopColor="#000" stopOpacity="0.5" />
          </linearGradient>
          <radialGradient id="flame2"><stop offset="0" stopColor="#FFF2C0" /><stop offset="1" stopColor="#F2A030" /></radialGradient>
        </defs>
        <g transform={camT}>
          {/* isola e piedistallo a stella */}
          <polygon points="250,1235 830,1235 900,1300 180,1300" fill="#3C3A35" />
          <polygon points="420,1000 660,1000 690,1190 390,1190" fill="#8E8576" />
          <rect x={380} y={985} width={320} height={22} fill="#A39A88" />
          <rect x={340} y={1185} width={400} height={50} fill="#7A7264" />
          {Array.from({length: 4}).map((_, i) => <rect key={i} x={440 + i * 56} y={1040} width={30} height={100} fill="#6F675A" opacity={0.6} />)}
          {/* fiaccola */}
          <ellipse cx={469} cy={190} rx={70 * flick} ry={80 * flick} fill="#FFD27A" opacity={0.22 + 0.15 * glow} />
          <path d={`M469 ${118 - 16 * flick} C503 170 497 206 469 215 C441 206 435 170 469 ${118 - 16 * flick} Z`} fill="url(#flame2)" />
          <g clipPath="url(#lib2)">
            <rect x={380} y={100} width={320} height={900} fill={body} />
            {/* macchie di verderame che si allargano */}
            {SPOTS.map((s, i) => (
              <circle key={i} cx={s.x} cy={s.y} r={Math.max(0, spread * 1.35 - s.k * 0.7) * 72} fill={i % 3 ? VERD : '#4C9479'} opacity={0.88} filter="url(#soft2)" />
            ))}
            {/* striature scure del primo ossido */}
            {g > 0.08 && g < 0.75 ? Array.from({length: 14}).map((_, i) => (
              <rect key={i} x={420 + i * 18} y={100} width={7} height={900} fill="#2A1A10" opacity={0.18 * Math.sin(Math.PI * Math.min(1, g / 0.75))} />
            )) : null}
            {/* pieghe della veste */}
            {Array.from({length: 6}).map((_, i) => <path key={i} d={`M${470 + i * 26} 600 C ${468 + i * 27} 760 ${462 + i * 30} 880 ${452 + i * 34} 985`} stroke="#000" strokeOpacity={0.2} strokeWidth={6} fill="none" />)}
            {/* le 300 lastre (1): griglia che si disegna, con i rivetti */}
            {stage <= 2 ? (() => {
              const d = stage === 1 ? interpolate(local, [0.2, 1.6], [0, 1], clamp) : stage === 2 ? interpolate(local, [0, 0.8], [1, 0], clamp) : 0;
              return (
                <g opacity={d}>
                  {Array.from({length: 22}).map((_, i) => <line key={'h' + i} x1={380} x2={380 + 320 * d} y1={130 + i * 40} y2={130 + i * 40} stroke="#3A2010" strokeWidth={3} />)}
                  {Array.from({length: 8}).map((_, i) => <line key={'v' + i} y1={100} y2={100 + 900 * d} x1={420 + i * 34 + (i % 2) * 6} x2={420 + i * 34} stroke="#3A2010" strokeWidth={3} />)}
                  {Array.from({length: 60}).map((_, i) => <circle key={'r' + i} cx={420 + (i % 8) * 34} cy={150 + Math.floor(i / 8) * 120} r={3.5} fill={COPPER_HI} opacity={d} />)}
                </g>
              );
            })() : null}
            {/* (9) sotto il verde c'è ancora il rame: una fascia che lo scopre e poi lo lascia lucido come all'inizio */}
            {reveal > 0 ? <rect x={380} y={1000 - 900 * reveal} width={320} height={900 * reveal} fill={COPPER} opacity={0.96} /> : null}
            <rect x={380} y={100} width={320} height={900} fill="url(#libshade2)" />
            <rect x={sweep} y={100} width={70} height={900} fill="#FFF3D8" opacity={0.55 * Math.max(shine, reveal)} transform="skewX(-15)" />
          </g>
        </g>
      </svg>

      {/* fumo di carbone dei piroscafi (2-5) che passa davanti */}
      {[2, 3, 4, 5].includes(stage) || (stage === 6 && local < 0.6) ? (
        <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
          {(() => {
            const sx = ((c.t - keys[0].start) * 70) % 1500 - 300;
            const o = stage === 2 ? interpolate(local, [0, 0.6], [0, 1], clamp) : stage === 6 ? 1 - local / 0.6 : 0.7;
            return (
              <g opacity={o}>
                {/* piroscafo */}
                <rect x={sx} y={1268} width={230} height={38} rx={10} fill="#1C1A18" />
                <rect x={sx + 60} y={1238} width={110} height={32} fill="#2A2724" />
                <rect x={sx + 120} y={1176} width={26} height={64} fill="#7A2A1E" />
                {Array.from({length: 9}).map((_, i) => {
                  const a = ((frame * 0.9 + i * 22) % 200) / 200;
                  return <circle key={i} cx={sx + 133 - a * 420} cy={1170 - a * 520} r={24 + a * 110} fill="#2B2B2D" opacity={0.42 * (1 - a)} />;
                })}
              </g>
            );
          })()}
        </svg>
      ) : null}

      {/* pioggia e salsedine */}
      {rain > 0.02 ? Array.from({length: 70}).map((_, i) => {
        const x = (i * 131 + frame * 6) % W, y = ((i * 211 + frame * 34) % 1500) - 100;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 3, height: 50, background: 'rgba(205,228,240,0.38)', transform: 'rotate(14deg)', opacity: rain}} />;
      }) : null}

      {/* acqua del porto */}
      <div style={{position: 'absolute', top: 1300, left: 0, width: W, height: 700, background: `linear-gradient(${mix(skyBot, '#10202A', 0.6)}, #0B151C)`}} />
      {Array.from({length: 9}).map((_, i) => (
        <div key={i} style={{position: 'absolute', top: 1312 + i * 28, left: -100 + 34 * Math.sin(frame / 12 + i), width: W + 200, height: 3, background: `rgba(255,255,255,${0.07 + 0.05 * (1 - rain)})`}} />
      ))}
      {/* riflesso della statua nell'acqua */}
      <div style={{position: 'absolute', left: 470, top: 1320, width: 140, height: 260, background: `linear-gradient(${body}66, rgba(0,0,0,0))`, filter: 'blur(8px)', transform: `skewX(${Math.sin(frame / 15) * 3}deg)`}} />

      {/* (1) le lastre: quante e quanto sottili */}
      {stage === 1 ? (
        <>
          <Chip text={c.cur.title || '300 LASTRE'} x={820} y={430} s={sp(0.5)} color={COPPER_HI} size={70} />
          <div style={{position: 'absolute', left: 700, top: 560, opacity: sp(1.1), transform: `scale(${0.6 + 0.4 * sp(1.1)})`}}>
            {[0, 1].map((i) => <div key={i} style={{width: 170, height: 30, borderRadius: '50%', background: `linear-gradient(${COPPER_HI}, #9A5A2A)`, border: '3px solid #5A3418', marginTop: i ? -16 : 0}} />)}
            <div style={{fontFamily: 'Anton', fontSize: 46, color: '#F5E9D2', marginTop: 10, textShadow: '0 4px 12px #000'}}>= 2,4 MM</div>
          </div>
        </>
      ) : null}
      {/* (2) cosa la attacca */}
      {stage === 2 ? ['PIOGGIA', 'SALE', 'CARBONE'].map((w, i) => (
        <Chip key={w} text={w} x={[230, 850, 250][i]} y={[470, 620, 780][i]} s={sp(0.25 + i * 0.55)} color="#BFD8E6" rot={[-4, 3, -2][i]} />
      )) : null}
      {/* (3) sembra rovinata */}
      {stage === 3 ? <Chip text={c.cur.title || 'SEMBRA ROVINATA'} x={540} y={980} s={sp(0.6)} color="#D9A066" rot={-3} /> : null}

      {/* (4-5) il secchio di vernice e il prezzo */}
      {bucketIn > 0 && bucketOut < 0.99 ? (
        <div style={{position: 'absolute', left: 760 + (1 - bucketIn) * 500 + bucketOut * 600, top: 520 - bucketOut * 500,
          transform: `rotate(${-18 + 18 * bucketIn + bucketOut * 140}deg)`, opacity: 1 - bucketOut}}>
          <svg width={260} height={300}>
            <path d="M40 60 Q130 -20 220 60" stroke="#555" strokeWidth={8} fill="none" />
            <polygon points="40,60 220,60 200,250 60,250" fill="#9AA3A8" stroke="#4A5156" strokeWidth={6} />
            <ellipse cx={130} cy={60} rx={90} ry={22} fill={COPPER} stroke="#4A5156" strokeWidth={6} />
            <path d="M60 70 Q70 150 64 190 Q74 196 78 150 Q84 110 90 72 Z" fill={COPPER} />
            <rect x={70} y={120} width={120} height={70} rx={8} fill="#F5E9D2" />
            <text x={130} y={168} textAnchor="middle" fontFamily="Anton" fontSize={40} fill="#2A2A2A">PAINT</text>
          </svg>
        </div>
      ) : null}
      {stage === 4 ? <Chip text={c.cur.title || '$ 62.000'} x={300} y={500} s={sp(1.0)} color="#7EE08A" size={78} rot={-5} /> : null}
      {/* (5) la protesta: cartelli che salgono dal basso */}
      {stage === 5 ? [0, 1, 2, 3, 4].map((i) => {
        const s = sp(0.1 + i * 0.18, {damping: 10, stiffness: 140});
        const x = [150, 270, 930, 800, 880][i];
        const y0 = [560, 860, 900, 1000, 230][i];
        const txt = ['NO!', 'GIÙ LE MANI', 'SACRILEGIO!', 'NO!', 'LASCIATELA'][i];
        const sway = Math.sin(frame / 6 + i) * 6;
        return (
          <div key={i} style={{position: 'absolute', left: x - 120, top: y0 + (1 - s) * 1400 + Math.sin(frame / 4 + i * 2) * 8, width: 240, transform: `rotate(${sway + (i % 2 ? 5 : -5)}deg)`}}>
            <div style={{background: '#F2E6CC', border: '5px solid #3A2A1A', padding: '14px 6px', textAlign: 'center', fontFamily: 'Anton', fontSize: txt.length > 6 ? 40 : 64, color: '#B3261E'}}>{txt}</div>
            <div style={{width: 14, height: 200, background: '#6B4A2A', margin: '0 auto'}} />
          </div>
        );
      }) : null}
      {stage === 5 ? (
        <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
          {(() => {
            const x = sp(0.7, {damping: 12, stiffness: 200});
            return <g opacity={x * (1 - bucketOut)} stroke="#E53935" strokeWidth={26} strokeLinecap="round">
              <line x1={760} y1={540} x2={760 + 260 * x} y2={540 + 300 * x} /><line x1={1020} y1={540} x2={1020 - 260 * x} y2={540 + 300 * x} />
            </g>;
          })()}
        </svg>
      ) : null}

      {/* (6) la domanda: buio e un punto interrogativo che pulsa */}
      <AbsoluteFill style={{background: 'rgba(0,0,0,0.55)', opacity: fade(6)}} />
      {stage === 6 ? (
        <div style={{position: 'absolute', width: '100%', top: 380, textAlign: 'center', fontFamily: 'Anton', fontSize: 420, color: VERD_HI,
          opacity: sp(0.15), transform: `scale(${(0.5 + 0.5 * sp(0.15)) * (1 + 0.04 * Math.sin(frame / 5))})`, textShadow: '0 0 60px rgba(95,169,140,0.7)'}}>?</div>
      ) : null}

      {/* (7) la lente: sezione del metallo, il verde fa da scudo alle gocce */}
      {lens > 0.01 ? (
        <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
          <defs><clipPath id="lensclip"><circle cx={540} cy={720} r={300} /></clipPath></defs>
          <line x1={560} y1={760} x2={540} y2={720} stroke="#F5E9D2" strokeWidth={5} opacity={lens} />
          <g transform={`translate(540 720) scale(${lens}) translate(-540 -720)`}>
            <circle cx={540} cy={720} r={310} fill="#0D1418" stroke="#F5E9D2" strokeWidth={14} />
            <g clipPath="url(#lensclip)">
              <rect x={240} y={420} width={600} height={600} fill="#1E2C36" />
              {/* rame spesso sotto, patina sottile sopra */}
              <rect x={240} y={790} width={600} height={240} fill={COPPER} />
              {Array.from({length: 10}).map((_, i) => <rect key={i} x={240} y={810 + i * 22} width={600} height={4} fill={COPPER_HI} opacity={0.35} />)}
              <rect x={240} y={756} width={600} height={36} fill={VERD} />
              <rect x={240} y={756} width={600} height={6} fill={VERD_HI} />
              {/* gocce che cadono e rimbalzano sul verde */}
              {Array.from({length: 12}).map((_, i) => {
                const per = 28, a = ((frame + i * 9) % per) / per;
                const x = 280 + i * 48;
                const fall = a < 0.7;
                const y = fall ? 440 + (a / 0.7) * 312 : 752 - Math.sin(((a - 0.7) / 0.3) * Math.PI) * 50;
                return <ellipse key={i} cx={x + (fall ? 0 : (a - 0.7) * 120 * (i % 2 ? 1 : -1))} cy={y} rx={fall ? 7 : 6} ry={fall ? 16 : 6} fill="#BFE4F5" opacity={0.85} />;
              })}
              {/* scudo */}
              <g transform={`translate(540 560) scale(${sp(0.9, {damping: 9, stiffness: 160})})`}>
                <path d="M0 -80 L70 -55 L62 30 Q40 80 0 100 Q-40 80 -62 30 L-70 -55 Z" fill={VERD} stroke="#F5E9D2" strokeWidth={8} />
                <path d="M-24 4 L-4 26 L30 -22" stroke="#F5E9D2" strokeWidth={12} fill="none" strokeLinecap="round" />
              </g>
            </g>
          </g>
          <g opacity={sp(0.7)}>
            <text x={968} y={790} fontFamily="Anton" fontSize={40} fill={VERD_HI} textAnchor="middle">PATINA</text>
            <text x={968} y={930} fontFamily="Anton" fontSize={40} fill={COPPER_HI} textAnchor="middle">RAME</text>
          </g>
        </svg>
      ) : null}
      {stage === 8 ? <Chip text={c.cur.title || 'TUTTA VERDE'} x={540} y={1040} s={sp(0.5)} color={VERD_HI} size={66} /> : null}
      {stage === 9 ? <Chip text={c.cur.title || 'SOTTO, È ANCORA RAME'} x={540} y={1040} s={sp(0.3) * interpolate(local, [len * 0.4, len * 0.55], [1, 0], clamp)} color={VERD_HI} size={56} /> : null}

      {/* intestazione fissa: anno che scorre + barra rame -> verde + avanzamento del video */}
      <div style={{position: 'absolute', top: 0, left: 0, height: 10, width: W * Math.min(1, (c.t - keys[0].start) / total), background: theme.gold}} />
      <div style={{position: 'absolute', top: 1490, width: '100%', textAlign: 'center'}}>
        <div style={{fontFamily: 'Anton', fontSize: 132, lineHeight: 1, color: '#F5E9D2', textShadow: '0 8px 30px rgba(0,0,0,0.7)', letterSpacing: 4}}>
          {year > 2000 ? 'OGGI' : Math.round(year)}
        </div>
        <div style={{position: 'relative', margin: '18px auto 0', width: 620}}>
          <div style={{height: 20, borderRadius: 10, background: `linear-gradient(to right, ${COPPER}, ${BROWN} 34%, ${VERD})`, boxShadow: '0 6px 18px rgba(0,0,0,0.5)'}} />
          <div style={{position: 'absolute', top: -13, left: g * 620 - 23, width: 46, height: 46, borderRadius: 23, background: reveal > 0.5 ? COPPER : body, border: '6px solid #F5E9D2'}} />
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 10, fontSize: 28, fontWeight: 800, color: '#F5E9D2', textShadow: '0 3px 8px #000'}}><span>RAME</span><span>VERDE</span></div>
        </div>
      </div>
    </AbsoluteFill>
  );
};


// ------------------------------------------------------------------ TORRE DI PISA, tutta la storia
// stage: 0 oggi, pende: "perché?" · 1 1173 si costruisce · 2 1178 al secondo piano inclina, terra morbida ·
// 3 guerra: lavori fermi quasi 100 anni · 4 il terreno si assesta · 5 piani alti più alti da un lato (curva) ·
// 6 1372 cella campanaria, finita · 7 1990 oltre 5 gradi, chiusa · 8 piombo da un lato, terra tolta dall'altro ·
// 9 2001 raddrizzata di quasi 40 cm, riapre · 10 oggi, stabile (come il primo fotogramma: loop)
const P_ANGLE = [3.97, 0, 0.6, 0.6, 0.6, 1.0, 1.6, 5.5, 5.3, 3.97, 3.97];
const P_FLOORS = [8, 1, 3, 3, 3, 7, 8, 8, 8, 8, 8];
const P_YEAR = [2026, 1173, 1178, 1272, 1272, 1300, 1372, 1990, 1993, 2001, 2026];
const P_CURVE = [1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1];
const P_CAM: [number, number, number][] = [
  [540, 820, 1.25], [540, 1000, 1.6], [560, 1040, 1.7], [540, 900, 1.2], [560, 1080, 1.8], [520, 820, 1.25],
  [540, 820, 1.25], [560, 840, 1.25], [490, 880, 1.25], [540, 820, 1.25], [540, 820, 1.25],
];
const P_SKY: [string, string][] = [
  ['#3E7CB8', '#BFD9EA'], ['#4C86BE', '#E9D9B0'], ['#4C7FAE', '#D9CDB0'], ['#6B5A44', '#C9B08A'], ['#5E7F9E', '#D7CDB6'],
  ['#4D86C0', '#E2D6B5'], ['#3F78B5', '#F0C98A'], ['#5A2E2E', '#C98A6A'], ['#55708A', '#CBD3D6'], ['#3E7CB8', '#CFE3EE'], ['#3E7CB8', '#BFD9EA'],
];
const MARBLE = '#EFE8D8', MARBLE_SH = '#C9BFA8';
const GROUND = 1120, TIER = 84, TW = 210;

const Tier: React.FC<{i: number; vis: number; bell?: boolean; hi: number}> = ({i, vis, bell, hi}) => {
  if (vis <= 0.001) return null;
  const w = bell ? 150 : TW;
  const h = (bell ? 70 : i === 0 ? 110 : TIER) * vis;
  const y = -(i === 0 ? 0 : 110 + (i - 1) * TIER) - h;
  const arches = bell ? 4 : i === 0 ? 5 : 6;
  const aw = w / arches;
  return (
    <g opacity={Math.min(1, vis * 2)}>
      <rect x={-w / 2} y={y} width={w} height={h} fill="url(#marble)" />
      {/* cornicione */}
      <rect x={-w / 2 - 8} y={y - 6} width={w + 16} height={10} fill={MARBLE} stroke={MARBLE_SH} strokeWidth={2} />
      {/* archi della loggia: colonne e ombre */}
      {Array.from({length: arches}).map((_, k) => {
        const x = -w / 2 + k * aw;
        const top = y + h * 0.22, bot = y + h - 4;
        return (
          <g key={k}>
            <path d={`M${x + 6} ${bot} L${x + 6} ${top + aw * 0.35} A ${aw / 2 - 6} ${aw / 2 - 6} 0 0 1 ${x + aw - 6} ${top + aw * 0.35} L${x + aw - 6} ${bot} Z`}
              fill={i === 0 ? '#D8CFBA' : '#5F5A52'} opacity={i === 0 ? 0.8 : 0.55} />
            <rect x={x - 3} y={top} width={6} height={bot - top} fill={MARBLE} />
          </g>
        );
      })}
      {/* lato più alto (5): evidenziato in giallo */}
      {hi > 0 && i >= 3 && !bell ? <rect x={-w / 2 - 10} y={y - 8} width={14} height={h + 8} fill="#FFD54A" opacity={hi} /> : null}
    </g>
  );
};

export const PisaStory: React.FC<ContinuousProps> = ({keys, theme, t0}) => {
  const c = useStageClock(keys, t0);
  const {frame, k, local, len, sp} = c;
  const st = (s: Segment) => Math.max(0, Math.min(10, s.stage ?? 0));
  const stage = st(c.cur);
  const prev = k > 0 ? st(keys[k - 1]) : stage;
  const total = keys[keys.length - 1].end - keys[0].start;
  const slow = Math.max(0.8, len * 0.8);
  const angle = c.blend((s) => P_ANGLE[st(s)], stage === 7 ? slow : 1.4);
  const floors = c.blend((s) => P_FLOORS[st(s)], stage === 1 || stage === 5 ? slow : 1.0, Easing.inOut(Easing.quad));
  const year = c.blend((s) => P_YEAR[st(s)], stage === 3 ? slow : 1.0, Easing.out(Easing.cubic));
  const curve = c.blend((s) => P_CURVE[st(s)], 1.2);
  const camX = c.blend((s) => P_CAM[st(s)][0], 1.2), camY = c.blend((s) => P_CAM[st(s)][1], 1.2), zoom = c.blend((s) => P_CAM[st(s)][2], 1.2);
  const skyK = interpolate(local, [0, 1.2], [0, 1], clamp);
  const skyA = mix(P_SKY[prev][0], P_SKY[stage][0], skyK), skyB = mix(P_SKY[prev][1], P_SKY[stage][1], skyK);
  const sepia = c.blend((s) => (st(s) === 3 ? 1 : 0), 0.8);
  const shake = stage === 7 ? Math.sin(frame * 1.7) * 3 * interpolate(local, [0.5, 1.2], [0, 1], clamp) : 0;
  const drift = Math.sin(frame / 90) * 5;
  const camT = `translate(540 ${820 + drift}) scale(${zoom}) translate(${-camX} ${-camY})`;
  const squeeze = c.blend((s) => (st(s) >= 4 ? 1 : 0), 1.5); // il terreno compresso dopo la pausa
  const lead = stage === 8 ? interpolate(local, [0.2, len * 0.6], [0, 6], clamp) : stage > 8 ? 6 : 0;
  const drill = stage === 8 ? interpolate(local, [len * 0.4, len * 0.8], [0, 1], clamp) : 0;
  const hi = stage === 5 ? interpolate(local, [len * 0.3, len * 0.5], [0, 0.9], clamp) * interpolate(local, [len - 0.3, len], [1, 0], clamp) : 0;
  const building = stage === 1 || stage === 2 || stage === 5;
  const topY = -(110 + Math.max(0, floors - 1) * TIER);
  const fmtAngle = angle.toFixed(1).replace('.', ',');

  return (
    <AbsoluteFill style={{background: `linear-gradient(${skyA} 0%, ${skyB} 70%)`, overflow: 'hidden', filter: `sepia(${0.6 * sepia}) saturate(${1 - 0.3 * sepia})`}}>
      {/* sole */}
      <div style={{position: 'absolute', left: 760, top: 250 + drift, width: 220, height: 220, borderRadius: 110, background: 'radial-gradient(circle, #FFF6D8 0%, rgba(255,240,200,0) 70%)', opacity: stage === 7 ? 0.3 : 0.9}} />
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: 'absolute', top: 260 + i * 160, left: ((frame * (0.4 + i * 0.2) + i * 420) % 1700) - 450, width: 480, height: 90,
          borderRadius: 60, background: 'rgba(255,255,255,0.35)', filter: 'blur(14px)'}} />
      ))}
      <svg width={W} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', top: 0}}>
        <defs>
          <linearGradient id="marble" x1="0" x2="1">
            <stop offset="0" stopColor={MARBLE_SH} />
            <stop offset="0.4" stopColor="#FFFDF6" />
            <stop offset="1" stopColor="#B8AD95" />
          </linearGradient>
          <pattern id="clay" width="40" height="14" patternUnits="userSpaceOnUse">
            <path d="M0 7 Q10 2 20 7 T40 7" stroke="#5E4E40" strokeWidth={2} fill="none" />
          </pattern>
        </defs>
        <g transform={camT}>
          {/* colline e Duomo lontano */}
          <path d={`M-400 ${GROUND - 40} Q 0 ${GROUND - 150} 300 ${GROUND - 60} T 1500 ${GROUND - 50} L1500 ${GROUND} L-400 ${GROUND} Z`} fill="#8FA27A" opacity={0.6} />
          <g opacity={0.85}>
            <rect x={-20} y={GROUND - 170} width={300} height={170} fill="#E6DDCB" />
            <polygon points={`-20,${GROUND - 170} 130,${GROUND - 240} 280,${GROUND - 170}`} fill="#D8CDB6" />
            <ellipse cx={200} cy={GROUND - 200} rx={50} ry={36} fill="#CFC3A8" />
            {Array.from({length: 6}).map((_, i) => <rect key={i} x={0 + i * 46} y={GROUND - 120} width={22} height={60} rx={11} fill="#A99E86" />)}
          </g>
          {/* LA TORRE */}
          <g transform={`translate(${540 + shake} ${GROUND}) rotate(${angle})`}>
            {Array.from({length: 8}).map((_, i) => {
              const vis = Math.max(0, Math.min(1, floors - i));
              // piani alti costruiti "storti" al contrario: ogni piano dopo il terzo corregge un po' l'inclinazione
              const corr = i >= 3 ? -curve * (i - 2) * 0.45 : 0;
              const yb = -(i === 0 ? 0 : 110 + (i - 1) * TIER);
              return (
                <g key={i} transform={`rotate(${corr} 0 ${yb})`}>
                  <Tier i={i} vis={vis} bell={i === 7} hi={hi} />
                </g>
              );
            })}
            {/* impalcatura in legno mentre si costruisce */}
            {building ? (
              <g opacity={0.9}>
                {[-TW / 2 - 24, TW / 2 + 24].map((x) => <rect key={x} x={x - 4} y={topY - 60} width={8} height={-topY + 60} fill="#8A5A2E" />)}
                {Array.from({length: Math.ceil(floors) + 1}).map((_, i) => <rect key={i} x={-TW / 2 - 30} y={-i * 80 - 30} width={TW + 60} height={6} fill="#8A5A2E" />)}
                {/* argano che solleva una pietra */}
                <line x1={TW / 2 + 24} y1={topY - 60} x2={TW / 2 + 24} y2={topY - 60 + 140 + 60 * Math.sin(frame / 10)} stroke="#3A2A1A" strokeWidth={3} />
                <rect x={TW / 2 + 6} y={topY + 80 + 60 * Math.sin(frame / 10)} width={36} height={26} fill={MARBLE_SH} />
              </g>
            ) : null}
            {/* le campane (6) */}
            {stage === 6 || stage === 10 ? [-40, 0, 40].map((x, i) => (
              <path key={i} transform={`translate(${x} ${-(110 + 6 * TIER) - 30}) rotate(${Math.sin(frame / 6 + i) * 18})`} d="M-12 0 Q-12 -22 0 -24 Q12 -22 12 0 L16 8 L-16 8 Z" fill="#B88A2E" />
            )) : null}
          </g>
          {/* filo a piombo dalla cima: quanto pende */}
          {[0, 7, 9, 10].includes(stage) ? (() => {
            const H = 110 + 6 * TIER + 70;
            const tx = 540 + Math.sin(angle * Math.PI / 180) * H, ty = GROUND - Math.cos(angle * Math.PI / 180) * H;
            return <g opacity={sp(0.4)}>
              <line x1={540} y1={GROUND} x2={540} y2={ty} stroke="#FFFFFF" strokeWidth={4} strokeDasharray="14 10" />
              <line x1={540} y1={ty} x2={tx} y2={ty} stroke={stage === 7 ? '#FF5A4A' : '#FFD54A'} strokeWidth={6} />
              <circle cx={tx} cy={ty} r={10} fill={stage === 7 ? '#FF5A4A' : '#FFD54A'} />
            </g>;
          })() : null}
          {/* prato */}
          <rect x={-600} y={GROUND} width={2400} height={40} fill="#7FA35A" />
          {/* terreno in sezione: sabbia sopra, argilla molle sotto */}
          <rect x={-600} y={GROUND + 40} width={2400} height={70} fill="#C9A86A" />
          <rect x={-600} y={GROUND + 110 - 15 * squeeze} width={2400} height={1200} fill="#7D6A58" />
          <rect x={-600} y={GROUND + 110 - 15 * squeeze} width={2400} height={1200} fill="url(#clay)" opacity={0.6 + 0.3 * squeeze} />
          {/* (2) il lato sud affonda: freccia verso il basso nella terra morbida */}
          {stage === 2 || stage === 4 ? (
            <g opacity={sp(0.5)}>
              <ellipse cx={600} cy={GROUND + 60} rx={110} ry={30 + 8 * Math.sin(frame / 8)} fill="#3A2A1A" opacity={0.35} />
              {stage === 2 ? <path d={`M620 ${GROUND + 20 + 10 * ((frame % 30) / 30)} l0 70 l-20 -20 m20 20 l20 -20`} stroke="#FF5A4A" strokeWidth={10} fill="none" strokeLinecap="round" /> : null}
            </g>
          ) : null}
          {/* (8) lingotti di piombo a nord e trivelle che tolgono terra */}
          {lead > 0 ? Array.from({length: Math.ceil(lead)}).map((_, i) => (
            <rect key={i} x={340 + (i % 3) * 30} y={GROUND - 22 - Math.floor(i / 3) * 22 - (i === Math.ceil(lead) - 1 ? (1 - (lead % 1 || 1)) * 200 : 0)} width={28} height={20} fill="#5B6168" stroke="#2E3236" strokeWidth={2} />
          )) : null}
          {drill > 0 ? [0, 1, 2].map((i) => (
            <g key={i}>
              <line x1={260 - i * 30} y1={GROUND + 10 + i * 12} x2={260 - i * 30 + 200 * drill} y2={GROUND + 10 + i * 12 + 60 * drill} stroke="#9AA3A8" strokeWidth={8} />
              {Array.from({length: 4}).map((_, j) => {
                const a = ((frame + j * 8 + i * 5) % 32) / 32;
                return <circle key={j} cx={260 - i * 30 + 200 * drill * (1 - a)} cy={GROUND + 10 + i * 12 + 60 * drill * (1 - a)} r={6} fill="#C9A86A" opacity={drill} />;
              })}
            </g>
          )) : null}
          {/* turisti (0, 10): chi "regge" la torre */}
          {stage === 0 || stage === 10 ? [700, 760, 330].map((x, i) => (
            <g key={i} transform={`translate(${x} ${GROUND})`} fill="#2A2A2A">
              <circle cx={0} cy={-34} r={6} /><rect x={-5} y={-28} width={10} height={20} rx={4} />
              <line x1={0} y1={-24} x2={i === 2 ? 16 : -14} y2={-40 - (i === 2 ? 6 : 0)} stroke="#2A2A2A" strokeWidth={3} />
              <line x1={-3} y1={-8} x2={-5} y2={0} stroke="#2A2A2A" strokeWidth={3} /><line x1={3} y1={-8} x2={5} y2={0} stroke="#2A2A2A" strokeWidth={3} />
            </g>
          )) : null}
        </g>
      </svg>

      {/* (0) la domanda */}
      {stage === 0 ? <div style={{position: 'absolute', left: 800, top: 380, fontFamily: 'Anton', fontSize: 200, color: '#FFD54A', opacity: sp(0.6),
        transform: `scale(${0.5 + 0.5 * sp(0.6)}) rotate(${8 * Math.sin(frame / 10)}deg)`, textShadow: '0 8px 30px rgba(0,0,0,0.5)'}}>?</div> : null}
      {stage === 2 ? <Chip text={c.cur.title || 'TERRA MORBIDA'} x={540} y={300} s={sp(0.9)} color="#E8C27A" /> : null}
      {/* (3) la guerra: bandiere e spade, il cantiere si ferma */}
      {stage === 3 ? (
        <>
          <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            {[0, 1].map((side) => {
              const s = sp(0.2 + side * 0.2, {damping: 10, stiffness: 120});
              const x = side ? 860 : 220;
              return <g key={side} transform={`translate(${x} 520) scale(${s})`}>
                <rect x={-4} y={-10} width={8} height={260} fill="#5A3A1E" />
                <path d={`M4 -10 L${side ? -150 : 150} ${-10 + 8 * Math.sin(frame / 5)} L${side ? -150 : 150} ${90 + 8 * Math.sin(frame / 5)} L4 90 Z`} fill={side ? '#F2F2F2' : '#C8262C'} transform={side ? 'translate(-8 0)' : ''} />
                <path d={side ? 'M-80 0 v80 M-120 40 h80' : 'M78 10 v70 M48 45 h60'} stroke={side ? '#C8262C' : '#F2F2F2'} strokeWidth={14} />
              </g>;
            })}
            <g transform={`translate(540 470) scale(${sp(0.6, {damping: 8, stiffness: 180})})`} stroke="#E0E0E0" strokeWidth={14} strokeLinecap="round">
              <line x1={-90} y1={-90} x2={90} y2={90} /><line x1={90} y1={-90} x2={-90} y2={90} />
              <line x1={-55} y1={-20} x2={-20} y2={-55} stroke="#8A5A2E" /><line x1={55} y1={-20} x2={20} y2={-55} stroke="#8A5A2E" />
            </g>
          </svg>
          <Chip text={c.cur.title || 'LAVORI FERMI'} x={540} y={680} s={sp(1.0)} color="#FF8A6A" />
        </>
      ) : null}
      {stage === 4 ? <Chip text={c.cur.title || 'IL TERRENO SI ASSESTA'} x={540} y={300} s={sp(0.6)} color="#9EE08A" size={50} /> : null}
      {stage === 5 ? <Chip text={c.cur.title || 'PIANI CORRETTI'} x={540} y={250} s={sp(0.6)} color="#FFD54A" /> : null}
      {stage === 6 ? <Chip text={c.cur.title || 'FINITA'} x={860} y={560} s={sp(0.5)} color="#F5E9D2" /> : null}
      {/* (7) pericolo: rosso e nastro CHIUSA */}
      <AbsoluteFill style={{background: 'rgba(200,30,20,0.18)', opacity: stage === 7 ? (0.6 + 0.4 * Math.sin(frame / 4)) * interpolate(local, [0, 0.4], [0, 1], clamp) : 0}} />
      {stage === 7 ? (
        <div style={{position: 'absolute', left: -60, top: 1080, width: 1200, height: 70, transform: `rotate(-4deg) scaleX(${sp(0.9, {damping: 14, stiffness: 160})})`,
          background: 'repeating-linear-gradient(45deg, #FFD54A 0 50px, #1A1A1A 50px 100px)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <span style={{fontFamily: 'Anton', fontSize: 56, color: '#FFF', background: '#C8262C', padding: '0 24px'}}>CHIUSA</span>
        </div>
      ) : null}
      {stage === 8 ? <Chip text={c.cur.title || 'PIOMBO + TERRA TOLTA'} x={540} y={300} s={sp(0.5)} color="#BFD8E6" size={50} /> : null}
      {stage === 9 ? <Chip text={c.cur.title || '− 40 CM'} x={860} y={600} s={sp(0.4)} color="#9EE08A" size={80} /> : null}

      {/* barra di avanzamento + anno + goniometro, fissi in basso */}
      <div style={{position: 'absolute', top: 0, left: 0, height: 10, width: W * Math.min(1, (c.t - keys[0].start) / total), background: theme.gold}} />
      <div style={{position: 'absolute', top: 1420, left: 0, width: W, height: 500, background: 'linear-gradient(rgba(10,10,12,0), rgba(10,10,12,0.75) 30%, rgba(10,10,12,0.9))'}} />
      <div style={{position: 'absolute', top: 1520, left: 0, width: W, display: 'flex', justifyContent: 'center', gap: 90, alignItems: 'center'}}>
        <div style={{fontFamily: 'Anton', fontSize: 120, color: '#F5E9D2', textShadow: '0 8px 30px rgba(0,0,0,0.8)'}}>{year > 2020 ? 'OGGI' : Math.round(year)}</div>
        <svg width={260} height={170}>
          <path d="M20 150 A 110 110 0 0 1 240 150" stroke="#F5E9D2" strokeWidth={8} fill="none" opacity={0.6} />
          {Array.from({length: 7}).map((_, i) => {
            const a = (-90 + i * 3 * 5) * Math.PI / 180;
            return <line key={i} x1={130 + Math.sin(a + Math.PI / 2) * 0} x2={130} y1={150} y2={150} />;
          })}
          {/* lancetta: 1 grado = 5 gradi sul quadrante, così si vede */}
          <line x1={130} y1={150} x2={130 + Math.sin(angle * 5 * Math.PI / 180) * 100} y2={150 - Math.cos(angle * 5 * Math.PI / 180) * 100}
            stroke={angle > 5 ? '#FF5A4A' : '#FFD54A'} strokeWidth={10} strokeLinecap="round" />
          <line x1={130} y1={150} x2={130} y2={40} stroke="#F5E9D2" strokeWidth={3} strokeDasharray="8 6" />
          <circle cx={130} cy={150} r={12} fill="#F5E9D2" />
        </svg>
        <div style={{fontFamily: 'Anton', fontSize: 90, color: angle > 5 ? '#FF6A5A' : '#FFD54A', textShadow: '0 6px 20px rgba(0,0,0,0.8)', minWidth: 200}}>{fmtAngle}°</div>
      </div>
    </AbsoluteFill>
  );
};


// ------------------------------------------------------------------ GUERRA DEGLI EMÙ (1932), tutta la storia
// stage: 0 aggancio: soldati che sparano, emù che corrono via · 1 terre ai veterani, grano · 2 arrivano 20.000 emù,
// recinto sfondato · 3 arriva il camion con 3 soldati e 2 mitragliatrici · 4 si spara: gli emù si dividono in gruppetti ·
// 5 agguato alla pozza, la mitragliatrice si inceppa · 6 il camion insegue, gli emù corrono a 50 km/h ·
// 7 il giornale ride, soldati ritirati · 8 il conto: ~10.000 colpi, < 1.000 emù · 9 primo piano: "come carri armati" ·
// 10 gli emù corrono ancora nei campi (loop col primo fotogramma).
const E_CAM: [number, number, number][] = [
  [540, 900, 1.05], [520, 860, 1.0], [600, 840, 1.0], [480, 900, 1.05], [560, 900, 1.08], [660, 820, 1.35],
  [640, 900, 1.1], [540, 880, 1.0], [540, 880, 1.0], [540, 880, 1.0], [540, 900, 1.05],
];
const E_SKY: [string, string][] = [
  ['#3F7FC0', '#F2D49A'], ['#4C8CCB', '#F6E3B0'], ['#4A7DB5', '#EFC98E'], ['#3F78B5', '#F0C98A'], ['#3C70A8', '#EBBE80'],
  ['#4F6E95', '#E7B47C'], ['#3F78B5', '#F2CC8E'], ['#5C6F86', '#D8C29C'], ['#2E4A6E', '#D99A6A'], ['#2A2E3A', '#7A5A48'], ['#3F7FC0', '#F2D49A'],
];
const E_WHEAT = [0.55, 1, 0.75, 0.6, 0.55, 0.5, 0.45, 0.45, 0.4, 0.4, 0.55];
const E_COUNT = [20000, 0, 20000, 20000, 20000, 20000, 20000, 20000, 20000, 20000, 20000];
const E_DATE = ['1932', "ANNI '20", 'OTTOBRE 1932', 'NOVEMBRE 1932', '2 NOVEMBRE', '4 NOVEMBRE', 'NOVEMBRE 1932', '8 NOVEMBRE', 'DICEMBRE 1932', '1932', 'OGGI'];
const HZ = 640; // orizzonte
const depthY = (d: number) => HZ + 640 * Math.pow(d, 1.25);
const depthS = (d: number) => 0.28 + 1.0 * d;
const FLOCK = Array.from({length: 84}, (_, i) => ({d: 0.08 + 0.8 * rnd(i, 1.7), x: rnd(i, 2.9), ph: rnd(i, 4.1) * 6.28, sp: 0.7 + 0.6 * rnd(i, 5.3), g: i % 6}));
const STALKS = Array.from({length: 150}, (_, i) => ({d: 0.25 + 0.75 * rnd(i, 7.7), x: -80 + 1240 * rnd(i, 8.3), ph: rnd(i, 9.1) * 6.28}));
const FEATH = Array.from({length: 18}, (_, i) => ({x: rnd(i, 3.3), y: rnd(i, 6.6), ph: rnd(i, 2.2) * 6.28}));

// emù disegnato: origine ai piedi; run 0 = bruca (testa giù), 1 = corre (gambe che si alternano, testa avanti)
const Emu: React.FC<{x: number; y: number; s: number; ph: number; dir: number; run: number; dark?: number}> = ({x, y, s, ph, dir, run, dark = 0}) => {
  const sw = Math.sin(ph) * 0.55 * run;
  const bob = Math.abs(Math.cos(ph)) * 6 * run;
  const hx = 34 + 20 * run, hy = -150 + 110 * (1 - run) * (0.5 + 0.5 * Math.sin(ph * 0.3) ** 2);
  const leg = (a: number, k: number) => {
    const kx = Math.sin(a) * 40, ky = -70 + Math.cos(a) * 40;
    const fx = kx + Math.sin(a - 0.5 * run) * 36 - 6, fy = Math.min(0, ky + Math.cos(a - 0.5 * run) * 38);
    return <path key={k} d={`M${-4 + k * 8} -72 L${kx} ${ky} L${fx} ${fy} l10 0`} stroke="#3A3029" strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
  };
  const body = mix('#5A4636', '#1E1814', dark);
  return (
    <g transform={`translate(${x} ${y - bob * s}) scale(${s * dir} ${s})`}>
      <ellipse cx={0} cy={2} rx={42} ry={8} fill="#000" opacity={0.18} />
      {leg(sw, 0)}{leg(-sw, 1)}
      <path d={`M24 -104 Q ${30 + 10 * run} ${(hy - 104) / 2 - 10} ${hx} ${hy}`} stroke="#6E7C8C" strokeWidth={13} fill="none" strokeLinecap="round" />
      <ellipse cx={0} cy={-96} rx={48} ry={32} fill={body} />
      {[-30, -14, 2, 18].map((fx, i) => <path key={i} d={`M${fx} -118 q 6 18 -4 40`} stroke="#2E241C" strokeWidth={4} fill="none" opacity={0.6} />)}
      <path d="M-44 -92 q -14 10 -10 26" stroke={body} strokeWidth={10} fill="none" strokeLinecap="round" />
      <ellipse cx={hx + 4} cy={hy} rx={12} ry={9} fill="#4E5A66" />
      <path d={`M${hx + 14} ${hy - 3} l14 4 l-14 3 Z`} fill="#2A2420" />
      <circle cx={hx + 7} cy={hy - 2} r={2.6} fill="#F2C14E" />
    </g>
  );
};

const Soldier: React.FC<{x: number; y: number; s: number; lying?: boolean; arm?: number}> = ({x, y, s, lying, arm = 0}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {lying ? (
      <>
        <rect x={-70} y={-26} width={90} height={26} rx={12} fill="#7A7048" />
        <circle cx={30} cy={-28} r={14} fill="#E2B48C" />
        <path d="M8 -36 Q30 -60 54 -36 Z M0 -36 h62" stroke="#5E5434" strokeWidth={5} fill="#6E6440" />
      </>
    ) : (
      <>
        <rect x={-14} y={-70} width={28} height={44} rx={8} fill="#7A7048" />
        <line x1={-8} y1={-28} x2={-10} y2={0} stroke="#4E4630" strokeWidth={9} /><line x1={8} y1={-28} x2={10} y2={0} stroke="#4E4630" strokeWidth={9} />
        <line x1={10} y1={-62} x2={30} y2={-44 - arm * 26} stroke="#7A7048" strokeWidth={8} strokeLinecap="round" />
        <circle cx={0} cy={-84} r={13} fill="#E2B48C" />
        {/* cappello australiano con la falda alzata */}
        <path d="M-26 -92 h52 M-14 -92 Q0 -114 14 -92 Z" stroke="#5E5434" strokeWidth={6} fill="#6E6440" />
        <path d="M-26 -92 l-6 -14" stroke="#5E5434" strokeWidth={6} />
      </>
    )}
  </g>
);

const Truck: React.FC<{x: number; y: number; s: number; bump: number; gun?: boolean; frame: number}> = ({x, y, s, bump, gun, frame}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${bump * 4})`}>
    {[0, 1, 2, 3, 4].map((i) => <circle key={i} cx={-150 - i * 40 - ((frame * 4 + i * 23) % 60)} cy={-20 - i * 8} r={18 + i * 8} fill="#D8B888" opacity={0.45 - i * 0.07} />)}
    <rect x={-120} y={-70} width={150} height={44} rx={4} fill="#5B6B4A" />
    <rect x={30} y={-104} width={70} height={78} rx={8} fill="#4E5E3E" />
    <rect x={44} y={-94} width={42} height={30} rx={4} fill="#A9C6D8" />
    <rect x={98} y={-60} width={20} height={30} rx={4} fill="#3E4A32" />
    {[-80, 60].map((cx) => (
      <g key={cx} transform={`translate(${cx} -22) rotate(${frame * 18})`}>
        <circle r={22} fill="#222" /><circle r={9} fill="#888" /><line x1={-18} x2={18} stroke="#555" strokeWidth={4} />
      </g>
    ))}
    {gun ? <g transform="translate(-60 -70)"><rect x={-6} y={-30} width={10} height={30} fill="#333" /><rect x={-10} y={-40} width={80} height={14} rx={6} fill="#2A2A2A" /></g> : null}
    <Soldier x={-40} y={-66} s={0.7} arm={0.3} />
    <Soldier x={0} y={-66} s={0.7} />
  </g>
);

export const EmuStory: React.FC<ContinuousProps> = ({keys, theme, t0}) => {
  const c = useStageClock(keys, t0);
  const {frame, k, local, len, sp} = c;
  const st = (s: Segment) => Math.max(0, Math.min(10, s.stage ?? 0));
  const stage = st(c.cur);
  const prev = k > 0 ? st(keys[k - 1]) : stage;
  const total = keys[keys.length - 1].end - keys[0].start;
  const camX = c.blend((s) => E_CAM[st(s)][0], 1.2), camY = c.blend((s) => E_CAM[st(s)][1], 1.2), zoom = c.blend((s) => E_CAM[st(s)][2], 1.2);
  const skyK = interpolate(local, [0, 1.2], [0, 1], clamp);
  const skyA = mix(E_SKY[prev][0], E_SKY[stage][0], skyK), skyB = mix(E_SKY[prev][1], E_SKY[stage][1], skyK);
  const wheat = c.blend((s) => E_WHEAT[st(s)], 1.5);
  const drift = Math.sin(frame / 80) * 5;
  const camT = `translate(540 ${880 + drift}) scale(${zoom}) translate(${-camX} ${-camY})`;
  const t = frame / 30;
  const jamAt = len * 0.55;
  const firing = stage === 0 || stage === 4 || (stage === 5 && local > 0.6 && local < jamAt) || (stage === 6 && local > 0.8);
  const shot = firing && frame % 4 < 2;
  const jammed = stage === 5 && local >= jamAt;
  const nest = stage >= 3 && stage <= 8 && stage !== 6 || stage === 0;
  const broken = c.blend((s) => (st(s) >= 2 && st(s) <= 9 ? 1 : 0), 1.0);
  const newspaper = stage === 7 ? sp(0.3, {damping: 12, stiffness: 90}) : 0;
  const close = c.blend((s) => (st(s) === 9 ? 1 : 0), 0.9);
  const pond = c.blend((s) => (st(s) === 5 ? 1 : 0), 1.0);

  // posizione di ogni emù a seconda della tappa
  const emus = FLOCK.map((e, i) => {
    let x = 0, run = 1, dir = 1, vis = 1, d = e.d;
    const w = 1500;
    if (stage === 1) vis = 0;
    if (stage === 0 || stage === 10 || stage === 6) {
      const v = stage === 6 ? 260 : 170;
      x = ((e.x * w + (t * v * e.sp)) % w) - 210;
    } else if (stage === 2) {
      const arrive = interpolate(local, [i / FLOCK.length * len * 0.7, i / FLOCK.length * len * 0.7 + 1.2], [0, 1], clamp);
      x = 1250 - (1250 - (e.x * 1100 - 20)) * arrive;
      dir = -1; run = 1 - 0.8 * interpolate(local, [i / FLOCK.length * len * 0.7 + 1.2, i / FLOCK.length * len * 0.7 + 1.6], [0, 1], clamp);
      vis = arrive > 0 ? 1 : 0;
    } else if (stage === 4) {
      const ang = (e.g / 6) * Math.PI * 2 + 0.4;
      const go = interpolate(local, [0.5, len], [0, 1], clamp);
      x = e.x * 1100 - 20 + Math.cos(ang) * 520 * go;
      d = Math.max(0.05, Math.min(0.95, e.d + Math.sin(ang) * 0.35 * go));
      dir = Math.cos(ang) >= 0 ? 1 : -1; run = go > 0 ? 1 : 0.2;
    } else if (stage === 5) {
      const a = e.ph, r = 0.25 + 0.75 * rnd(i, 3.1);
      x = 700 + Math.cos(a) * 300 * r;
      d = 0.32 + Math.sin(a) * 0.14 * r;
      dir = Math.cos(a) > 0 ? -1 : 1; run = jammed ? interpolate(local, [jamAt + 0.4, jamAt + 0.8], [0, 1], clamp) : 0;
      if (jammed) x += (local - jamAt - 0.4 > 0 ? (local - jamAt - 0.4) * 200 * e.sp : 0) * (dir > 0 ? 1 : -1);
    } else {
      x = e.x * 1100 - 20 + Math.sin(t * 0.4 + e.ph) * 20;
      run = 0; dir = e.ph > 3.14 ? 1 : -1;
    }
    return {x, y: depthY(d), s: depthS(d) * 0.75, ph: e.ph + t * 9 * e.sp * (run > 0.2 ? 1 : 0.15), dir, run, vis};
  }).sort((a, b) => a.y - b.y);

  const GUN = {x: 210, y: 1190};
  return (
    <AbsoluteFill style={{background: `linear-gradient(${skyA} 0%, ${skyB} 62%)`, overflow: 'hidden'}}>
      {/* sole e nuvole */}
      <div style={{position: 'absolute', left: 740, top: 230 + drift, width: 240, height: 240, borderRadius: 120, background: 'radial-gradient(circle, #FFF3C8 0%, rgba(255,230,170,0) 70%)'}} />
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: 'absolute', top: 250 + i * 120, left: ((frame * (0.5 + i * 0.25) + i * 420) % 1700) - 450, width: 460, height: 80,
          borderRadius: 60, background: 'rgba(255,255,255,0.4)', filter: 'blur(12px)'}} />
      ))}
      <svg width={W} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', top: 0}}>
        <defs>
          <linearGradient id="emuField" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#D8B25A" /><stop offset="1" stopColor="#9C7A2E" />
          </linearGradient>
        </defs>
        <g transform={camT}>
          {/* colline lontane, alberi di eucalipto */}
          <path d={`M-400 ${HZ} Q 100 ${HZ - 70} 500 ${HZ - 20} T 1500 ${HZ - 30} L1500 ${HZ + 10} L-400 ${HZ + 10} Z`} fill="#9AA07A" opacity={0.7} />
          {[60, 130, 900, 980, 1040].map((x, i) => (
            <g key={i} transform={`translate(${x} ${HZ - 4})`}>
              <rect x={-3} y={-60} width={6} height={60} fill="#6A5A4A" />
              <ellipse cx={0} cy={-70} rx={26 + 4 * Math.sin(frame / 40 + i)} ry={22} fill="#6F8A62" />
            </g>
          ))}
          {/* fattoria col mulino a vento che gira */}
          <g transform={`translate(220 ${HZ + 6})`}>
            <rect x={-60} y={-50} width={90} height={50} fill="#B8A07A" /><polygon points="-68,-50 -15,-84 38,-50" fill="#8A4A32" />
            <rect x={-30} y={-30} width={18} height={30} fill="#5A4030" />
            <line x1={70} y1={0} x2={70} y2={-120} stroke="#8A8A8A" strokeWidth={5} />
            <g transform={`translate(70 -120) rotate(${frame * 6})`}>
              {Array.from({length: 8}).map((_, i) => <rect key={i} x={-3} y={-34} width={6} height={34} fill="#C9C9C9" transform={`rotate(${i * 45})`} />)}
            </g>
          </g>
          {/* campo di grano */}
          <rect x={-600} y={HZ} width={2400} height={1400} fill="url(#emuField)" />
          {Array.from({length: 14}).map((_, i) => {
            const d = i / 14, y = depthY(d);
            return <line key={i} x1={-600} x2={1800} y1={y} y2={y} stroke="#B58F3E" strokeWidth={2 + 6 * d} opacity={0.5} />;
          })}
          {/* pozza (5) */}
          {pond > 0.01 ? <ellipse cx={700} cy={depthY(0.33)} rx={330 * pond} ry={70 * pond} fill="#5D8FA8" opacity={0.9} /> : null}
          {/* recinto: sfondato dagli emù dalla tappa 2 */}
          {Array.from({length: 16}).map((_, i) => {
            const x = -60 + i * 80, y = depthY(0.22);
            const fall = i >= 6 && i <= 9 ? broken : 0;
            return <g key={i} transform={`translate(${x} ${y}) rotate(${fall * (i % 2 ? 60 : -55)})`}>
              <rect x={-4} y={-46} width={8} height={46} fill="#6A4E32" />
              {i < 15 && !(i >= 5 && i <= 9 && broken > 0.5) ? <><line x1={0} y1={-36} x2={80} y2={-36} stroke="#8A8A8A" strokeWidth={2} /><line x1={0} y1={-18} x2={80} y2={-18} stroke="#8A8A8A" strokeWidth={2} /></> : null}
            </g>;
          })}
          {/* emù */}
          {emus.map((e, i) => e.vis > 0 ? <Emu key={i} x={e.x} y={e.y} s={e.s} ph={e.ph} dir={e.dir} run={e.run} /> : null)}
          {/* spighe davanti, mosse dal vento (mangiate dopo l'arrivo degli emù) */}
          {STALKS.map((s, i) => {
            const y = depthY(s.d), h = (40 + 90 * s.d) * wheat * (0.6 + 0.4 * rnd(i, 1.1));
            const bend = Math.sin(frame / 18 + s.ph) * 10 * s.d;
            return <g key={i}><path d={`M${s.x} ${y} q ${bend / 2} ${-h / 2} ${bend} ${-h}`} stroke="#C9A04A" strokeWidth={2 + 3 * s.d} fill="none" />
              <ellipse cx={s.x + bend} cy={y - h} rx={3 + 4 * s.d} ry={8 + 10 * s.d} fill="#E8C468" transform={`rotate(${bend} ${s.x + bend} ${y - h})`} /></g>;
          })}
          {/* (1) il veterano diventato contadino */}
          {stage === 1 ? <g opacity={sp(0.3)}>
            <Soldier x={560 + local * 30} y={depthY(0.55)} s={2.6} arm={0.5 + 0.5 * Math.sin(frame / 6)} />
            <line x1={630 + local * 30} y1={depthY(0.55) - 170} x2={700 + local * 30} y2={depthY(0.55) + 10} stroke="#6A4E32" strokeWidth={8} />
            <path d={`M690 ${depthY(0.55) + 10} l40 0 l-10 -22 Z`} fill="#888" transform={`translate(${local * 30} 0)`} />
          </g> : null}
          {/* camion: arriva (3), insegue e resta indietro (6) */}
          {stage === 3 ? <Truck x={interpolate(local, [0, 2], [-300, 420], {...clamp, easing: Easing.out(Easing.cubic)})} y={depthY(0.6)} s={1.1} bump={Math.sin(frame / 3) * 0.4} gun frame={frame} /> : null}
          {stage === 6 ? <Truck x={80 + local * 90} y={depthY(0.62)} s={1.15} bump={Math.sin(frame / 2.2) * 1.8} gun frame={frame} /> : null}
          {/* nido della mitragliatrice in primo piano */}
          {nest ? <g opacity={stage === 3 ? interpolate(local, [1.6, 2.3], [0, 1], clamp) : 1}>
            {[0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={GUN.x - 120 + i * 60} cy={GUN.y + 10 - (i % 2) * 6} rx={40} ry={22} fill="#A08A62" stroke="#7A6644" strokeWidth={3} />)}
            <Soldier x={GUN.x - 70} y={GUN.y - 10} s={1.3} lying />
            <Soldier x={GUN.x + 160} y={GUN.y + 20} s={1.2} arm={stage === 5 && jammed ? 1 : 0.2} />
            {/* mitragliatrice Lewis: canna con manicotto, caricatore a disco */}
            <g transform={`translate(${GUN.x} ${GUN.y - 40}) rotate(${-8 + (shot ? -1.5 : 0)})`}>
              <rect x={0} y={-12} width={150} height={24} rx={8} fill="#2E2E2E" />
              <rect x={150} y={-5} width={50} height={10} fill="#1E1E1E" />
              <ellipse cx={40} cy={-22} rx={34} ry={9} fill="#3A3A3A" />
              <line x1={120} y1={10} x2={100} y2={50} stroke="#2E2E2E" strokeWidth={6} /><line x1={120} y1={10} x2={140} y2={50} stroke="#2E2E2E" strokeWidth={6} />
              {shot ? <polygon points="200,0 250,-18 236,0 250,18" fill="#FFD54A" /> : null}
            </g>
            {/* traccianti verso gli emù */}
            {firing ? [0, 1, 2].map((i) => {
              const a = ((frame + i * 5) % 15) / 15;
              const tx = 420 + 520 * a + 60 * Math.sin(i * 2 + frame / 9), ty = GUN.y - 80 - 360 * a;
              return <line key={i} x1={tx} y1={ty} x2={tx - 40} y2={ty + 28} stroke="#FFE38A" strokeWidth={4} opacity={1 - a} />;
            }) : null}
            {/* bossoli espulsi */}
            {firing ? [0, 1, 2, 3].map((i) => {
              const a = ((frame + i * 4) % 16) / 16;
              return <rect key={i} x={GUN.x + 60 - 40 * a} y={GUN.y - 60 - 70 * a + 140 * a * a} width={6} height={12} fill="#D9A84A" transform={`rotate(${a * 400} ${GUN.x + 60 - 40 * a} ${GUN.y - 60})`} />;
            }) : null}
            {/* fumo (inceppata) */}
            {jammed || firing ? [0, 1, 2, 3].map((i) => {
              const a = ((frame + i * 9) % 36) / 36;
              return <circle key={i} cx={GUN.x + (jammed ? 60 : 200) + 30 * a} cy={GUN.y - 50 - 120 * a} r={14 + 30 * a} fill={jammed ? '#555' : '#DDD'} opacity={(jammed ? 0.7 : 0.4) * (1 - a)} />;
            }) : null}
          </g> : null}
          {/* piume e polvere che volano */}
          {[0, 4, 5, 6, 10].includes(stage) ? FEATH.map((f, i) => {
            const a = ((t * 0.35 + f.x) % 1);
            return <path key={i} d="M0 0 q8 -10 18 -2 q-8 4 -18 2" fill="#4A3A2E" opacity={0.7 * (1 - a)}
              transform={`translate(${200 + 900 * f.y + 60 * Math.sin(f.ph + t)} ${700 + 600 * a}) rotate(${a * 300 + f.ph * 50})`} />;
          }) : null}
          {Array.from({length: 24}).map((_, i) => {
            const a = ((t * 0.12 + rnd(i, 4.4)) % 1);
            return <circle key={i} cx={-100 + 1300 * a} cy={depthY(rnd(i, 5.5)) - 20 - 40 * Math.sin(a * 9 + i)} r={3 + 4 * rnd(i, 6.6)} fill="#F4DFA8" opacity={0.35} />;
          })}
        </g>
      </svg>

      {/* (9) primo piano: l'emù corazzato come un carro armato, i colpi rimbalzano */}
      {close > 0.01 ? (
        <AbsoluteFill style={{opacity: close}}>
          <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, rgba(90,60,40,0.92), rgba(10,8,8,0.97) 70%)'}} />
          <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            <g transform="translate(470 1120)">
              {/* cingoli fantasma sotto l'emù */}
              <g opacity={0.35 + 0.25 * Math.sin(frame / 8)}>
                <rect x={-260} y={-30} width={520} height={80} rx={40} fill="none" stroke="#9AA3A8" strokeWidth={10} strokeDasharray="30 14" strokeDashoffset={-frame * 4} />
                {[-200, -100, 0, 100, 200].map((x) => <circle key={x} cx={x} cy={10} r={24} fill="none" stroke="#9AA3A8" strokeWidth={8} />)}
              </g>
              <Emu x={0} y={-40} s={3.6} ph={frame / 4} dir={1} run={0.8} />
            </g>
            {[0, 1, 2, 3, 4].map((i) => {
              const a = ((frame + i * 7) % 20) / 20;
              const hx = 420 + 140 * rnd(i, 2.2), hy = 640 + 200 * rnd(i, 3.3);
              return <g key={i} opacity={a < 0.5 ? 1 - a * 2 : 0}>
                {Array.from({length: 6}).map((_, j) => <line key={j} x1={hx} y1={hy} x2={hx + Math.cos(j) * 40 * a * 2} y2={hy + Math.sin(j) * 40 * a * 2} stroke="#FFE38A" strokeWidth={4} />)}
              </g>;
            })}
          </svg>
          <Chip text={c.cur.title || 'COME CARRI ARMATI'} x={540} y={330} s={sp(0.5)} color="#FFB35A" size={64} />
        </AbsoluteFill>
      ) : null}

      {/* scritte che entrano sul posto */}
      {stage === 0 ? <Chip text={c.cur.title || 'ESERCITO vs EMÙ'} x={540} y={330} s={sp(0.4)} color="#FFD54A" size={70} rot={-3} /> : null}
      {stage === 1 ? <Chip text={c.cur.title || 'TERRE AI VETERANI'} x={540} y={330} s={sp(0.6)} color="#F5E9D2" /> : null}
      {stage === 2 ? <Chip text={c.cur.title || '20.000 EMÙ'} x={540} y={330} s={sp(len * 0.45)} color="#FF8A6A" size={74} /> : null}
      {stage === 3 ? <Chip text={c.cur.title || '3 SOLDATI · 2 MITRAGLIATRICI'} x={540} y={330} s={sp(1.2)} color="#BFD8A6" size={46} /> : null}
      {stage === 4 ? <Chip text={c.cur.title || 'SI DIVIDONO'} x={700} y={330} s={sp(0.9)} color="#FFD54A" /> : null}
      {stage === 5 && local < jamAt ? <Chip text="1.000 EMÙ ALLA POZZA" x={540} y={330} s={sp(0.3)} color="#9FD3EA" size={48} /> : null}
      {jammed ? <Chip text={c.cur.title || 'INCEPPATA!'} x={540} y={330} s={sp(jamAt)} color="#FF5A4A" size={80} rot={-4} /> : null}
      {stage === 6 ? <Chip text={c.cur.title || '50 KM/H'} x={800} y={420} s={sp(0.8)} color="#FFD54A" size={80} rot={4} /> : null}
      {stage === 8 ? <>
        <Chip text="≈ 10.000 COLPI" x={540} y={330} s={sp(0.3)} color="#FFE38A" size={72} />
        <Chip text={c.cur.title || '< 1.000 EMÙ'} x={540} y={480} s={sp(len * 0.5)} color="#FF8A6A" size={72} rot={-2} />
      </> : null}
      {stage === 10 ? <Chip text={c.cur.title || 'HANNO VINTO LORO'} x={540} y={330} s={sp(len * 0.35)} color="#FFD54A" size={66} rot={-3} /> : null}
      {/* (7) il giornale che arriva girando */}
      {newspaper > 0.01 ? (
        <div style={{position: 'absolute', left: 540, top: 640, width: 700, height: 520, transform: `translate(-50%, -50%) rotate(${(1 - newspaper) * 540 - 4}deg) scale(${newspaper})`,
          background: '#EFE6D2', boxShadow: '0 20px 50px rgba(0,0,0,0.5)', padding: 30, fontFamily: 'Georgia, serif', color: '#1A1A1A'}}>
          <div style={{fontSize: 34, textAlign: 'center', borderBottom: '4px double #1A1A1A', paddingBottom: 8, letterSpacing: 3}}>THE WEST AUSTRALIAN · 1932</div>
          <div style={{fontFamily: 'Anton', fontSize: 92, lineHeight: 1.05, textAlign: 'center', marginTop: 18}}>{c.cur.title || 'GLI EMÙ VINCONO'}</div>
          <div style={{fontSize: 34, textAlign: 'center', marginTop: 12}}>{c.cur.sub || 'Ritirati i soldati'}</div>
          <div style={{display: 'flex', gap: 14, marginTop: 20}}>{[0, 1, 2].map((i) => <div key={i} style={{flex: 1, height: 110, background: 'repeating-linear-gradient(#999 0 3px, transparent 3px 14px)', opacity: 0.6}} />)}</div>
        </div>
      ) : null}

      {/* barra di avanzamento + contatori fissi in basso */}
      <div style={{position: 'absolute', top: 0, left: 0, height: 10, width: W * Math.min(1, (c.t - keys[0].start) / total), background: theme.gold}} />
      <div style={{position: 'absolute', top: 1420, left: 0, width: W, height: 500, background: 'linear-gradient(rgba(10,10,12,0), rgba(10,10,12,0.75) 30%, rgba(10,10,12,0.9))'}} />
      <div style={{position: 'absolute', top: 1530, left: 0, width: W, display: 'flex', justifyContent: 'center', gap: 60, alignItems: 'center', fontFamily: 'Anton'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, opacity: E_COUNT[stage] ? 1 : 0.25}}>
          <svg width={80} height={100} viewBox="-60 -170 140 180"><Emu x={0} y={0} s={1} ph={frame / 3} dir={1} run={stage === 4 || stage === 6 ? 1 : 0.3} /></svg>
          <span style={{fontSize: 84, color: '#FF9A6A'}}>{Math.round(c.blend((s) => E_COUNT[st(s)], stage === 2 ? len * 0.7 : 0.6)).toLocaleString('it-IT')}</span>
        </div>
        <div style={{fontSize: 52, color: '#F5E9D2', minWidth: 220, textAlign: 'center'}}>{E_DATE[stage]}</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 10, opacity: stage >= 3 || stage === 0 ? 1 : 0.25}}>
          <svg width={60} height={100} viewBox="-30 -110 60 115"><Soldier x={0} y={0} s={1} /></svg>
          <span style={{fontSize: 84, color: '#BFD8A6'}}>3</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const CONTINUOUS: Record<string, React.FC<ContinuousProps>> = {liberty: LibertyStory, pisa: PisaStory, emu: EmuStory, tordesillas: TordesillasStory, omini: OminiStory};

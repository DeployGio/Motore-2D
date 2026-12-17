// Animazioni nate per storie precise (notte del 14/12): statua che cambia colore, elmo vichingo, schieramento a Nagashino.
// Ognuna ha una "tappa" (seg.stage) così lo stesso disegno torna in più scene e si trasforma insieme alla voce.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Segment, Theme} from './Short';

const W = 1080;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const mix = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return '#' + pa.map((v, i) => Math.round(v + (pb[i] - v) * Math.max(0, Math.min(1, t))).toString(16).padStart(2, '0')).join('');
};

const Header: React.FC<{title?: string; sub?: string; color: string; sub2?: string}> = ({title, sub, color, sub2}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - 3, fps, config: {damping: 13, stiffness: 130}});
  if (!title && !sub) return null;
  return (
    <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * -30}px)`}}>
      {title ? <div style={{fontFamily: 'Anton', fontSize: 120, color, letterSpacing: 4, lineHeight: 1.05, textShadow: '0 8px 30px rgba(0,0,0,0.7)'}}>{title}</div> : null}
      {sub ? <div style={{fontSize: 44, fontWeight: 800, color: sub2 ?? '#F5E9D2', marginTop: 8, textShadow: '0 4px 16px rgba(0,0,0,0.8)'}}>{sub}</div> : null}
    </div>
  );
};

// ---------------------------------------------------------------- STATUA (rame -> verde)
// seg.stage = percentuale di verde a fine scena (0 = rame lucido appena montato, 100 = tutta verde).
// La scena parte da stage-35 e arriva a stage, con macchie di verderame che si allargano.
const COPPER = '#D9894A', BROWN = '#6E4127', GREEN = '#6FB59A';
const statueColor = (g: number) => (g < 0.35 ? mix(COPPER, BROWN, g / 0.35) : mix(BROWN, '#5C8F74', (g - 0.35) / 0.4));

const LIBERTY = 'M430 985 C446 860 452 730 466 610 L486 528 C500 512 580 512 594 528 L614 610 C628 730 636 860 650 985 Z';
const SPOTS = Array.from({length: 140}, (_, i) => ({x: 400 + 290 * ((Math.sin(i * 12.9898) * 43758.5453) % 1 + 1) % 1, y: 110 + 880 * ((Math.sin(i * 78.233) * 12345.678) % 1 + 1) % 1, k: ((Math.sin(i * 3.7) * 9876.5) % 1 + 1) % 1}));

export const StatueScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const to = Math.max(0, Math.min(100, seg.stage ?? 0)) / 100;
  const from = Math.max(0, to - 0.35);
  const g = interpolate(frame, [dur * 0.15, dur * 0.85], [from, to], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const body = statueColor(g);
  const spread = Math.max(0, (g - 0.3) / 0.7);
  const shine = g < 0.25 ? (1 - g / 0.25) : 0;
  const sweep = ((frame % 70) / 70) * 900 - 200;
  const flick = 1 + 0.08 * Math.sin(frame / 2.3) + 0.05 * Math.sin(frame / 1.3);
  const bar = spring({frame: frame - 8, fps, config: {damping: 15}});
  const rain = g > 0.05;
  return (
    <AbsoluteFill style={{background: `linear-gradient(#1B2B3A 0%, #3E5568 55%, #6C7F88 100%)`, overflow: 'hidden'}}>
      {/* nuvole che scorrono */}
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: 'absolute', top: 300 + i * 170, left: ((frame * (0.6 + i * 0.3) + i * 400) % 1600) - 400, width: 520, height: 90,
          borderRadius: 60, background: 'rgba(255,255,255,0.08)', filter: 'blur(14px)'}} />
      ))}
      {/* pioggia e salsedine: ciò che fa diventare verde il rame */}
      {rain ? Array.from({length: 40}).map((_, i) => {
        const x = (i * 131) % W, y = ((i * 211 + frame * 28) % 1300) - 100;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 3, height: 46, background: 'rgba(200,225,240,0.35)', transform: 'rotate(12deg)'}} />;
      }) : null}
      <svg width={W} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', top: 170}}>
        <defs>
          <clipPath id="lib">
            <path d={LIBERTY} />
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
          </clipPath>
          <filter id="soft"><feGaussianBlur stdDeviation="5" /></filter>
          <linearGradient id="libshade" x1="0" x2="1">
            <stop offset="0" stopColor="#000" stopOpacity="0.35" />
            <stop offset="0.45" stopColor="#fff" stopOpacity="0.12" />
            <stop offset="1" stopColor="#000" stopOpacity="0.45" />
          </linearGradient>
        </defs>
        {/* fiamma dorata della fiaccola */}
        <ellipse cx={469} cy={190} rx={60 * flick} ry={70 * flick} fill="#FFD27A" opacity={0.25} />
        <path d={`M469 ${120 - 14 * flick} C500 170 494 205 469 214 C444 205 438 170 469 ${120 - 14 * flick} Z`} fill="#F2B640" />
        {/* piedistallo */}
        <polygon points="420,1000 660,1000 690,1190 390,1190" fill="#8E8576" />
        <rect x={380} y={985} width={320} height={22} fill="#A39A88" />
        <rect x={350} y={1185} width={380} height={40} fill="#7A7264" />
        {Array.from({length: 4}).map((_, i) => <rect key={i} x={440 + i * 56} y={1040} width={30} height={100} fill="#6F675A" opacity={0.6} />)}
        <g clipPath="url(#lib)">
          <rect x={380} y={100} width={320} height={900} fill={body} />
          {SPOTS.map((s, i) => (
            <circle key={i} cx={s.x} cy={s.y} r={Math.max(0, (spread * 1.3 - s.k * 0.7)) * 70} fill={i % 3 ? GREEN : '#4F9A80'} opacity={0.85} filter="url(#soft)" />
          ))}
          {/* pieghe della veste */}
          {Array.from({length: 6}).map((_, i) => <path key={i} d={`M${470 + i * 26} 600 C ${468 + i * 27} 760 ${462 + i * 30} 880 ${452 + i * 34} 985`} stroke="#000" strokeOpacity={0.18} strokeWidth={6} fill="none" />)}
          <rect x={380} y={100} width={320} height={900} fill="url(#libshade)" />
          <rect x={sweep} y={100} width={60} height={900} fill="#FFF3D8" opacity={0.5 * shine} transform="skewX(-15)" />
        </g>
      </svg>
      {/* acqua del porto */}
      <div style={{position: 'absolute', top: 1375, left: 0, width: W, height: 700, background: 'linear-gradient(#2C4250, #15232C)'}} />
      {Array.from({length: 7}).map((_, i) => (
        <div key={i} style={{position: 'absolute', top: 1390 + i * 26, left: -100 + 30 * Math.sin(frame / 12 + i), width: W + 200, height: 3, background: 'rgba(255,255,255,0.12)'}} />
      ))}
      <Header title={seg.title} sub={seg.sub} color={theme.gold} />
      {/* barra del colore: rame -> verde, con il cursore dove siamo */}
      <div style={{position: 'absolute', left: 140, top: 1600, width: 800, opacity: bar}}>
        <div style={{height: 26, borderRadius: 13, background: `linear-gradient(to right, ${COPPER}, ${BROWN} 35%, ${GREEN})`, boxShadow: '0 6px 20px rgba(0,0,0,0.5)'}} />
        <div style={{position: 'absolute', top: -14, left: g * 800 - 27, width: 54, height: 54, borderRadius: 27, background: body, border: '6px solid #F5E9D2'}} />
        <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 12, fontSize: 32, fontWeight: 800, color: '#F5E9D2'}}><span>RAME</span><span>VERDE</span></div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- ELMO VICHINGO
// seg.stage: 0 = l'elmo vero (Gjermundbu: calotta tonda e "occhiali" di ferro), 1 = a teatro crescono le corna,
// 2 = le corna vengono barrate (mito).
export const HelmetScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = seg.stage ?? 0;
  const horns = st === 0 ? 0 : st === 1 ? spring({frame: frame - dur * 0.25, fps, config: {damping: 9, stiffness: 90}}) : 1;
  const cross = st === 2 ? spring({frame: frame - dur * 0.35, fps, config: {damping: 10, stiffness: 160}}) : 0;
  const rise = spring({frame, fps, config: {damping: 14}});
  const bob = 6 * Math.sin(frame / 14);
  const stage = st >= 1;
  const spot = 0.75 + 0.1 * Math.sin(frame / 5);
  const cx = W / 2, cy = 700 + bob + (1 - rise) * 80;
  const horn = (side: number) => {
    const s = horns;
    const bx = cx + side * 190, by = cy - 40;
    return (
      <g transform={`translate(${bx} ${by}) scale(${side * s} ${s})`} opacity={s > 0.02 ? 1 : 0}>
        <path d="M0 0 C 60 -10 120 -60 130 -200 C 100 -120 50 -70 -10 -60 Z" fill="url(#bone)" stroke="#5A4A30" strokeWidth={4} />
        {[0.25, 0.5, 0.75].map((t) => <path key={t} d={`M${10 + t * 100} ${-20 - t * 120} l -18 ${-10 + t * 4}`} stroke="#8A7550" strokeWidth={4} />)}
      </g>
    );
  };
  return (
    <AbsoluteFill style={{background: stage ? 'radial-gradient(circle at 50% 30%, #5A1414 0%, #2A0808 60%, #120404 100%)' : 'radial-gradient(circle at 50% 35%, #3A3A3C 0%, #1A1A1C 60%, #0A0A0B 100%)', overflow: 'hidden'}}>
      {stage ? (
        <>
          {/* sipario del teatro */}
          {Array.from({length: 9}).map((_, i) => (
            <div key={i} style={{position: 'absolute', top: 0, left: i * 125 - 20, width: 140, height: 1920,
              background: 'linear-gradient(to right, #4A0A0A, #8E1C1C 45%, #3A0606)', opacity: i === 0 || i === 8 ? 1 : 0.35}} />
          ))}
          <div style={{position: 'absolute', left: cx - 380, top: -100, width: 760, height: 1300, opacity: 0.35 * spot,
            background: 'linear-gradient(rgba(255,230,160,0.9), rgba(255,230,160,0))', clipPath: 'polygon(42% 0, 58% 0, 100% 100%, 0 100%)'}} />
        </>
      ) : (
        Array.from({length: 22}).map((_, i) => {
          const x = (i * 173) % W, y = 260 + ((i * 331 + frame * (1 + (i % 3))) % 1000);
          return <div key={i} style={{position: 'absolute', left: x, top: y, width: 6, height: 6, borderRadius: 3, background: '#DDD', opacity: 0.1 + 0.15 * Math.abs(Math.sin(frame / 9 + i))}} />;
        })
      )}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
        <defs>
          <radialGradient id="iron" cx="40%" cy="30%" r="80%">
            <stop offset="0" stopColor="#B9BCC0" />
            <stop offset="0.45" stopColor="#6C7074" />
            <stop offset="1" stopColor="#2C2E31" />
          </radialGradient>
          <linearGradient id="bone" x1="0" x2="1" y1="1" y2="0">
            <stop offset="0" stopColor="#E9DDBD" />
            <stop offset="1" stopColor="#B49A68" />
          </linearGradient>
        </defs>
        <ellipse cx={cx} cy={cy + 330} rx={260} ry={30} fill="#000" opacity={0.5} />
        {horn(-1)}
        {horn(1)}
        {/* calotta */}
        <path d={`M${cx - 230} ${cy + 60} C ${cx - 230} ${cy - 260} ${cx + 230} ${cy - 260} ${cx + 230} ${cy + 60} Z`} fill="url(#iron)" stroke="#1E1F21" strokeWidth={6} />
        {/* fasce e cresta (le quattro piastre unite dell'elmo di Gjermundbu) */}
        <path d={`M${cx} ${cy - 190} L ${cx} ${cy + 60}`} stroke="#3A3C3F" strokeWidth={26} />
        <path d={`M${cx - 230} ${cy + 40} L ${cx + 230} ${cy + 40}`} stroke="#3A3C3F" strokeWidth={30} />
        <path d={`M${cx - 200} ${cy - 70} C ${cx - 80} ${cy - 130} ${cx + 80} ${cy - 130} ${cx + 200} ${cy - 70}`} stroke="#3A3C3F" strokeWidth={20} fill="none" />
        <circle cx={cx} cy={cy - 196} r={18} fill="#4A4C50" />
        {Array.from({length: 11}).map((_, i) => <circle key={i} cx={cx - 200 + i * 40} cy={cy + 40} r={6} fill="#C9CCD0" />)}
        {/* "occhiali" di ferro che proteggono occhi e naso */}
        <path d={`M${cx - 170} ${cy + 50} C ${cx - 170} ${cy + 170} ${cx - 20} ${cy + 170} ${cx - 14} ${cy + 60} L ${cx - 14} ${cy + 200} L ${cx + 14} ${cy + 200} L ${cx + 14} ${cy + 60} C ${cx + 20} ${cy + 170} ${cx + 170} ${cy + 170} ${cx + 170} ${cy + 50} Z`}
          fill="#55585C" stroke="#1E1F21" strokeWidth={5} />
        <ellipse cx={cx - 88} cy={cy + 100} rx={56} ry={36} fill="#0C0C0D" />
        <ellipse cx={cx + 88} cy={cy + 100} rx={56} ry={36} fill="#0C0C0D" />
        {/* cotta di maglia */}
        {Array.from({length: 5}).map((_, r) => Array.from({length: 14}).map((_, c) => (
          <circle key={`${r}-${c}`} cx={cx - 220 + c * 34 + (r % 2) * 17} cy={cy + 70 + r * 24} r={11} fill="none" stroke="#7D8185" strokeWidth={4} opacity={c > 2 && c < 11 ? 0 : 0.9} />
        )))}
        {/* il mito barrato */}
        {cross > 0.01 ? (
          <g opacity={cross} transform={`translate(${cx} ${cy - 120}) scale(${0.6 + 0.4 * cross})`}>
            <line x1={-300} y1={-180} x2={300} y2={120} stroke={theme.red} strokeWidth={34} strokeLinecap="round" />
            <line x1={300} y1={-180} x2={-300} y2={120} stroke={theme.red} strokeWidth={34} strokeLinecap="round" />
          </g>
        ) : null}
      </svg>
      {cross > 0.3 ? (
        <div style={{position: 'absolute', top: 1060, width: '100%', textAlign: 'center'}}>
          <span style={{display: 'inline-block', fontFamily: 'Anton', fontSize: 84, color: theme.red, border: `8px solid ${theme.red}`, padding: '0 30px', borderRadius: 12,
            transform: `rotate(-6deg) scale(${1.6 - 0.6 * cross})`, background: 'rgba(0,0,0,0.35)'}}>{seg.stamp || 'MITO'}</span>
        </div>
      ) : null}
      <Header title={seg.title} sub={seg.sub} color={stage ? '#FFD27A' : '#E6E6E6'} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- SCHIERAMENTO (Nagashino 1575)
// seg.stage: 1 = file di archibugieri pronti dietro la palizzata, micce accese; 2 = le file sparano a turno (lampi e fumo);
// 3 = arriva la carica di cavalleria da sinistra e si ferma contro la palizzata.
const Gunner: React.FC<{x: number; y: number; fire: number; s?: number}> = ({x, y, fire, s = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <polygon points="-26,-92 26,-92 0,-116" fill="#2B2620" />
    <circle cx={0} cy={-80} r={14} fill="#E2B98A" />
    <rect x={-16} y={-66} width={32} height={56} rx={8} fill="#2E3A55" />
    <rect x={-14} y={-10} width={10} height={44} fill="#1E2433" />
    <rect x={4} y={-10} width={10} height={44} fill="#1E2433" />
    <line x1={10} y1={-52} x2={-74} y2={-62} stroke="#4A2E18" strokeWidth={8} strokeLinecap="round" />
    <line x1={-40} y1={-58} x2={-76} y2={-62} stroke="#2A2A2A" strokeWidth={6} />
    {fire > 0 ? <circle cx={-86} cy={-63} r={24 * fire} fill="#FFD36A" opacity={fire} /> : null}
  </g>
);

const Rider: React.FC<{x: number; y: number; leg: number; fall: number}> = ({x, y, leg, fall}) => (
  <g transform={`translate(${x} ${y}) rotate(${fall * 70} 0 30)`} opacity={1 - fall * 0.5}>
    {[-36, -16, 18, 38].map((lx, i) => (
      <line key={i} x1={lx} y1={10} x2={lx + 16 * Math.sin(leg + i * 1.7)} y2={52} stroke="#3B2A1C" strokeWidth={9} strokeLinecap="round" />
    ))}
    <ellipse cx={0} cy={0} rx={56} ry={26} fill="#5A3A22" />
    <path d="M44 -8 L78 -44 L92 -36 L66 4 Z" fill="#5A3A22" />
    <rect x={-14} y={-58} width={24} height={44} rx={6} fill="#8C1C1C" />
    <circle cx={-2} cy={-70} r={12} fill="#E2B98A" />
    <line x1={-6} y1={-112} x2={-6} y2={-58} stroke="#222" strokeWidth={4} />
    <rect x={-6} y={-112} width={22} height={30} fill="#C9A227" />
  </g>
);

export const BattleScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = seg.stage ?? 1;
  const ground = 1010;
  const fenceX = 560;
  const rowX = [650, 780, 910];
  const period = 18;
  const firing = (r: number) => {
    if (st < 2) return 0;
    const t = (frame - 6 - r * period / 3 * 1) % period;
    return t >= 0 && t < 5 ? 1 - t / 5 : 0;
  };
  const front = st >= 2 ? Math.floor(((frame - 6) / (period / 3))) % 3 : -1;
  const charge = st >= 3 ? interpolate(frame, [0, dur * 0.6], [-420, fenceX - 140], {...clamp, easing: Easing.out(Easing.quad)}) : -999;
  const fall = st >= 3 ? interpolate(frame, [dur * 0.55, dur * 0.75], [0, 1], clamp) : 0;
  const cam = 1.75 + 0.08 * frame / dur;
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#C9B07A 0%, #E3CFA0 40%, #B8A06C 62%)', overflow: 'hidden'}}>
      {/* sole e monti lontani in stile stampa giapponese */}
      <div style={{position: 'absolute', left: 700, top: 330, width: 210, height: 210, borderRadius: 105, background: '#C23B22', opacity: 0.85}} />
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0, transform: `scale(${cam})`, transformOrigin: '66% 52%'}}>
        <path d="M0 760 L140 610 L260 700 L420 560 L600 720 L760 600 L940 690 L1080 620 L1080 900 L0 900 Z" fill="#7E8C7A" opacity={0.55} />
        <path d="M0 860 L200 760 L380 830 L560 750 L760 840 L1080 770 L1080 960 L0 960 Z" fill="#5E6E58" opacity={0.7} />
        <rect x={0} y={ground} width={W} height={900} fill="#6E7C45" />
        <rect x={0} y={ground} width={W} height={10} fill="#4E5A30" />
        {/* il fiume davanti allo schieramento */}
        <path d={`M0 ${ground + 70} C 300 ${ground + 40} 600 ${ground + 110} 1080 ${ground + 70} L1080 ${ground + 110} C 600 ${ground + 150} 300 ${ground + 80} 0 ${ground + 110} Z`} fill="#4F7FA0" opacity={0.9} />
        {/* stendardi (nobori) */}
        {[700, 830, 960].map((x, i) => (
          <g key={i}>
            <line x1={x + 40} y1={ground - 260} x2={x + 40} y2={ground} stroke="#3A2A1A" strokeWidth={6} />
            <path d={`M${x + 43} ${ground - 255} L ${x + 95 + 6 * Math.sin(frame / 6 + i)} ${ground - 250} L ${x + 92 + 8 * Math.sin(frame / 6 + i + 1)} ${ground - 130} L ${x + 43} ${ground - 135} Z`} fill="#F2EBDD" stroke="#2A2A2A" strokeWidth={3} />
            <circle cx={x + 68} cy={ground - 195} r={14} fill="#1A1A1A" />
          </g>
        ))}
        {/* file di archibugieri */}
        {rowX.map((x, r) => Array.from({length: 3}).map((_, k) => (
          <Gunner key={`${r}-${k}`} x={x + k * 26} y={ground - 10 - k * 30} s={1 - k * 0.12} fire={firing(r) * (front === r ? 1 : 0.8)} />
        )))}
        {/* micce accese: filo di fumo */}
        {st >= 1 ? rowX.map((x, r) => (
          <path key={r} d={`M${x - 30} ${ground - 70} q 10 -30 0 -60 q -10 -30 4 -60`} stroke="#EEE" strokeOpacity={0.4} strokeWidth={4} fill="none"
            transform={`translate(${4 * Math.sin(frame / 7 + r)} 0)`} />
        )) : null}
        {/* fumo delle salve */}
        {st >= 2 ? Array.from({length: 14}).map((_, i) => {
          const age = (frame + i * 7) % 60;
          return <circle key={i} cx={fenceX + 20 - age * 1.6 + (i % 3) * 30} cy={ground - 70 - age * 0.9 - (i % 4) * 14} r={30 + age * 0.9} fill="#F4F1EA" opacity={0.55 * (1 - age / 60)} />;
        }) : null}
        {/* palizzata */}
        {Array.from({length: 9}).map((_, i) => (
          <g key={i}>
            <rect x={fenceX - 8 + (i % 2) * 6} y={ground - 150 - (i % 3) * 8} width={16} height={150 + (i % 3) * 8} fill="#7A5230" transform={`translate(${-i * 7} ${i * 4})`} />
          </g>
        ))}
        <line x1={fenceX - 50} y1={ground - 110} x2={fenceX + 20} y2={ground - 150} stroke="#5E3E22" strokeWidth={10} />
        <line x1={fenceX - 50} y1={ground - 40} x2={fenceX + 20} y2={ground - 80} stroke="#5E3E22" strokeWidth={10} />
        {/* carica dei cavalieri */}
        {st >= 3 ? [0, 1, 2, 3].map((i) => (
          <Rider key={i} x={charge - i * 150 - (i % 2) * 40} y={ground - 56 + (i % 2) * 30} leg={frame / 1.8 + i} fall={i < 2 ? fall : fall * 0.4} />
        )) : null}
        {st >= 3 ? Array.from({length: 8}).map((_, i) => (
          <circle key={i} cx={charge - 60 - i * 70} cy={ground - 6 + (i % 3) * 8} r={20 + (i % 3) * 10} fill="#C8B488" opacity={0.5} />
        )) : null}
      </svg>
      <Header title={seg.title} sub={seg.sub} color={theme.red} sub2="#2A1E12" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- ARCHIBUGIO (samurai, rifatto il 14/12 su richiesta di Gio)
// seg.stage: 0 = katana che luccica (cosa immagini); 1 = l'archibugio spara (lampo, fumo, rinculo);
// 2 = il fabbro lo copia: sotto l'originale si disegna la copia a linee di progetto; 3 = zoom sul fondo della canna,
// la vite gira dentro un cerchio rosso; 4 = gli archibugi si moltiplicano a file sulla rastrelliera.
const GunShape: React.FC<{x: number; y: number; s?: number; draw?: number; dashed?: boolean; frame: number; smoke?: boolean}> = ({x, y, s = 1, draw = 1, dashed, frame, smoke = true}) => {
  const st = dashed ? {strokeDasharray: 2600, strokeDashoffset: 2600 * (1 - draw)} : {};
  const fill = (c: string) => (dashed ? (draw > 0.85 ? c : 'none') : c);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {/* calcio di legno */}
      <path d="M-420 -10 L-200 -34 L-120 -30 L-120 26 L-210 30 L-420 64 Z" fill={fill('#7A4A22')} stroke="#3A2210" strokeWidth={5} {...st} />
      <path d="M-400 6 L-210 -16" stroke="#A8743E" strokeWidth={6} opacity={dashed && draw < 0.85 ? 0 : 0.7} />
      {/* canna */}
      <rect x={-130} y={-24} width={560} height={30} rx={6} fill={fill('#3C3C40')} stroke="#141416" strokeWidth={5} {...st} />
      {[-60, 80, 220, 360].map((bx) => <rect key={bx} x={bx} y={-28} width={16} height={38} fill={fill('#C9A227')} stroke="#5A4510" strokeWidth={3} {...st} />)}
      <rect x={420} y={-30} width={22} height={42} rx={4} fill={fill('#2A2A2E')} stroke="#141416" strokeWidth={4} {...st} />
      {/* serpentina con la miccia */}
      <path d="M-150 26 C-170 60 -120 70 -110 40 C-100 10 -140 -10 -120 -46" stroke={dashed && draw < 0.85 ? '#9EE7FF' : '#C9A227'} strokeWidth={10} fill="none" strokeLinecap="round" {...st} />
      <circle cx={-120} cy={-50} r={7} fill={dashed ? 'none' : '#FF8A3A'} />
      {smoke && !dashed ? Array.from({length: 6}).map((_, i) => {
        const a = (frame + i * 9) % 54;
        return <circle key={i} cx={-120 + 10 * Math.sin(a / 6 + i)} cy={-60 - a * 2.4} r={6 + a * 0.35} fill="#DDD" opacity={0.35 * (1 - a / 54)} />;
      }) : null}
    </g>
  );
};

export const MatchlockScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = seg.stage ?? 1;
  const enter = spring({frame, fps, config: {damping: 14}});
  const fireAt = dur * 0.35;
  const f = frame - fireAt;
  const flash = st === 1 && f >= 0 && f < 6 ? 1 - f / 6 : 0;
  const recoil = st === 1 && f >= 0 ? 24 * Math.exp(-f / 4) : 0;
  const shake = flash * 12 * Math.sin(frame * 3);
  const cy = 700;
  const zoom = st === 3 ? interpolate(frame, [dur * 0.05, dur * 0.5], [1, 2.6], {...clamp, easing: Easing.inOut(Easing.cubic)}) : 1;
  const ring = st === 3 ? spring({frame: frame - dur * 0.5, fps, config: {damping: 11}}) : 0;
  const copy = st === 2 ? interpolate(frame, [dur * 0.15, dur * 0.85], [0, 1], clamp) : 0;
  const nGuns = st === 4 ? Math.floor(interpolate(frame, [4, dur * 0.8], [1, 30], clamp)) : 0;
  const forge = 0.55 + 0.2 * Math.sin(frame / 4) + 0.1 * Math.sin(frame / 1.7);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 95%, #8A3A12 0%, #3A1A0C 35%, #140A06 75%)', overflow: 'hidden',
      transform: `translate(${shake}px, ${shake * 0.5}px)`}}>
      {/* parete di legno della bottega */}
      {Array.from({length: 9}).map((_, i) => (
        <div key={i} style={{position: 'absolute', left: i * 124, top: 0, width: 118, height: 1920, background: 'linear-gradient(#2A1A10, #1A0F08)', opacity: 0.6}} />
      ))}
      <div style={{position: 'absolute', left: -100, top: 1000, width: 1280, height: 900, opacity: forge * 0.6,
        background: 'radial-gradient(ellipse at 50% 70%, rgba(255,140,40,0.55), rgba(255,90,20,0) 60%)'}} />
      {/* scintille della forgia */}
      {Array.from({length: 26}).map((_, i) => {
        const a = (frame * (1 + (i % 3) * 0.4) + i * 37) % 90;
        return <div key={i} style={{position: 'absolute', left: 540 + ((i * 97) % 600) - 300 + Math.sin(a / 9 + i) * 40, top: 1300 - a * 9, width: 5, height: 5,
          borderRadius: 3, background: '#FFB347', opacity: (1 - a / 90) * 0.8}} />;
      })}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
        <g transform={`translate(${540 - 540 * zoom + (st === 3 ? (540 - 370) * (zoom - 1) : 0)} ${cy - cy * zoom}) scale(${zoom})`}>
          {st === 0 ? (
            <g transform={`translate(540 ${cy}) rotate(-8) scale(${0.9 + 0.1 * enter})`}>
              <path d="M-140 -8 C 100 -30 330 -40 470 -70 L 480 -58 C 340 -22 110 -6 -140 14 Z" fill="#D9DEE4" stroke="#6A7078" strokeWidth={4} />
              <path d="M-140 4 C 100 -14 330 -26 472 -62" stroke="#FFFFFF" strokeWidth={3} opacity={0.8} />
              <ellipse cx={-150} cy={3} rx={18} ry={48} fill="#8A6A2A" stroke="#3A2A10" strokeWidth={4} />
              <rect x={-420} y={-14} width={262} height={34} rx={12} fill="#1E1E24" />
              {Array.from({length: 9}).map((_, i) => <path key={i} d={`M${-410 + i * 28} -14 l14 34 l14 -34`} stroke="#D6B46A" strokeWidth={4} fill="none" />)}
              {/* riflesso che corre sulla lama */}
              <rect x={-120 + ((frame * 16) % 700)} y={-60} width={40} height={90} fill="#FFFFFF" opacity={0.5} transform="skewX(-25)" />
            </g>
          ) : null}
          {st === 1 ? <g transform={`rotate(-10 480 ${cy})`}><GunShape x={480 - recoil} y={cy} s={1.15} frame={frame} /></g> : null}
          {st === 3 ? <GunShape x={560} y={cy} frame={frame} /> : null}
          {st === 2 ? (
            <>
              <GunShape x={560} y={cy - 170} frame={frame} />
              <GunShape x={560} y={cy + 170} frame={frame} dashed draw={copy} smoke={false} />
              <line x1={120} y1={cy} x2={960} y2={cy} stroke="#9EE7FF" strokeWidth={3} strokeDasharray="14 12" opacity={0.5} />
            </>
          ) : null}
          {st === 3 ? (
            <g opacity={ring}>
              <circle cx={430} cy={cy - 9} r={60 / zoom * 1.6} fill="none" stroke={theme.red} strokeWidth={10 / zoom} />
              <g transform={`translate(430 ${cy - 9}) rotate(${frame * 8})`}>
                {Array.from({length: 6}).map((_, i) => <line key={i} x1={0} y1={0} x2={22 / zoom * 1.6 * Math.cos(i)} y2={22 / zoom * 1.6 * Math.sin(i)} stroke="#FFE2A0" strokeWidth={4 / zoom} />)}
              </g>
            </g>
          ) : null}
          {st === 4 ? Array.from({length: nGuns}).map((_, i) => {
            const r = Math.floor(i / 3), c = i % 3;
            const p = spring({frame: frame - i * 2, fps, config: {damping: 14}});
            return <GunShape key={i} x={200 + c * 340} y={330 + r * 95} s={0.36 * p} frame={frame + i * 5} smoke={false} />;
          }) : null}
        </g>
        {flash > 0 ? (
          <g transform={`translate(${978 - recoil} ${cy - 97})`} opacity={flash}>
            <polygon points="0,-70 30,-20 90,-30 40,0 90,30 30,20 0,70 -10,0" fill="#FFE07A" />
            <circle r={40} fill="#FFFFFF" />
          </g>
        ) : null}
        {st === 1 && f > 0 ? Array.from({length: 10}).map((_, i) => {
          const a = Math.min(60, f) + i * 3;
          return <circle key={i} cx={975 + a * 2 - i * 14} cy={cy - 100 - a * 1.2 + (i % 3) * 18} r={20 + a * 1.2} fill="#EEE" opacity={0.5 * Math.max(0, 1 - a / 70)} />;
        }) : null}
      </svg>
      {st === 2 ? (
        <>
          <div style={{position: 'absolute', left: 90, top: cy - 300, fontSize: 40, fontWeight: 800, color: '#FFE2A0'}}>ORIGINALE</div>
          <div style={{position: 'absolute', left: 90, top: cy + 40, fontSize: 40, fontWeight: 800, color: '#9EE7FF', opacity: copy}}>COPIA</div>
        </>
      ) : null}
      <Header title={seg.title} sub={seg.sub} color={theme.gold} />
    </AbsoluteFill>
  );
};

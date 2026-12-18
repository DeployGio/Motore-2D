// Sfondi disegnati per le tappe "omini" che NON stanno sulla mappa (Gio 17/12: "non per forza sulla mappa, fai delle
// buone animazioni"). Una tappa con  "sfondo": "strada"  (o {"tipo": "citta", "fuoco": true}) copre la mappa con una
// scena illustrata viva (palme che ondeggiano, luci che tremano, coriandoli...). Gli omini, i fumetti, gli oggetti, i
// numeri e i cartelli della tappa restano sopra, posizionati con "schermo" [x, y]. Piedi degli omini a y ~1120.
// Tipi: strada (notte a Los Angeles), case (case popolari al tramonto), sala (sala con archi e tappeto, per firme e
// riunioni), festa (notte con lucine, fari e coriandoli), citta (skyline; "fuoco": true = rivolta lontana col fumo).
import React from 'react';
import {INK} from './Geo';

const W = 1080, H = 1920;
const rnd = (i: number, s = 1) => (((Math.sin(i * 12.9898 * s + 78.233) * 43758.5453) % 1) + 1) % 1;

export type SfondoSpec = string | {tipo: string; fuoco?: boolean; colori?: string[]; testo?: string};
export const sfondoTipo = (s: SfondoSpec | undefined | null) => (s ? (typeof s === 'string' ? s : s.tipo) : '');
const opt = (s: SfondoSpec) => (typeof s === 'string' ? {tipo: s} as {tipo: string; fuoco?: boolean; colori?: string[]; testo?: string} : s);

// ------------------------------------------------------------------ pezzi riutilizzati
const Palma: React.FC<{x: number; y: number; h: number; frame: number; i: number; col?: string}> = ({x, y, h, frame, i, col = '#120C22'}) => {
  const sway = Math.sin(frame / 38 + i * 1.7) * 6;
  const tx = x + h * 0.12 + sway, ty = y - h;
  return (
    <g>
      <path d={`M${x - 9},${y} Q${x + h * 0.02},${y - h * 0.5} ${tx - 6},${ty} L${tx + 6},${ty} Q${x + h * 0.06},${y - h * 0.5} ${x + 9},${y} Z`} fill={col} />
      {Array.from({length: 8}).map((_, j) => {
        const a = -Math.PI + (j / 7) * Math.PI + Math.sin(frame / 30 + j + i) * 0.06;
        const L = 95 + (j % 3) * 22;
        const ex = tx + Math.cos(a) * L, ey = ty + Math.sin(a) * L * 0.55 + 40;
        const mx = tx + Math.cos(a) * L * 0.55, my = ty + Math.sin(a) * L * 0.55 - 26;
        return <path key={j} d={`M${tx},${ty} Q${mx},${my} ${ex},${ey} Q${mx + 6},${my + 16} ${tx},${ty + 6}`} fill={col} />;
      })}
    </g>
  );
};

const Skyline: React.FC<{base: number; col: string; seed: number; lit?: string; frame: number; scale?: number}> = ({base, col, seed, lit, frame, scale = 1}) => {
  const out: React.ReactNode[] = [];
  let x = -40, i = 0;
  while (x < W + 40) {
    const w = (60 + rnd(i, seed) * 90) * scale;
    const h = (120 + rnd(i, seed * 2.3) * 300 * (Math.abs(x - 560) < 260 ? 1.6 : 0.8)) * scale;
    out.push(<rect key={`b${i}`} x={x} y={base - h} width={w} height={h + 2} fill={col} />);
    if (rnd(i, seed * 3.1) > 0.7) out.push(<rect key={`a${i}`} x={x + w / 2 - 3} y={base - h - 40 * scale} width={6} height={40 * scale} fill={col} />);
    if (lit) {
      for (let r = 0; r < Math.floor(h / (26 * scale)) - 1; r++) for (let q = 0; q < Math.floor(w / (22 * scale)) - 1; q++) {
        const k = i * 97 + r * 13 + q;
        if (rnd(k, seed * 1.7) > 0.78) {
          const on = rnd(k + Math.floor(frame / 50), 5.3) > 0.08;
          out.push(<rect key={`w${k}`} x={x + 10 * scale + q * 22 * scale} y={base - h + 14 * scale + r * 26 * scale} width={9 * scale} height={12 * scale} fill={lit} opacity={on ? 0.85 : 0.25} />);
        }
      }
    }
    x += w + 4; i++;
  }
  return <g>{out}</g>;
};

const Lampione: React.FC<{x: number; y: number; frame: number; i: number}> = ({x, y, frame, i}) => {
  const fl = 0.75 + 0.18 * Math.sin(frame / 3.1 + i) * (rnd(Math.floor(frame / 9) + i, 2) > 0.93 ? 2.5 : 0.3);
  return (
    <g>
      <path d={`M${x - 120},${y} L${x + 18},${y - 390} L${x + 36},${y - 390} L${x + 170},${y} Z`} fill="url(#scLamp)" opacity={fl} />
      <ellipse cx={x + 26} cy={y + 4} rx={170} ry={26} fill="#FFE3A0" opacity={0.18 * fl} />
      <path d={`M${x},${y} V${y - 420} Q${x},${y - 450} ${x + 30},${y - 446}`} fill="none" stroke="#1B1726" strokeWidth={12} strokeLinecap="round" />
      <path d={`M${x + 6},${y - 400} h44 l-8,-24 h-28 Z`} fill="#2B2536" stroke={INK} strokeWidth={4} />
      <ellipse cx={x + 28} cy={y - 398} rx={18} ry={7} fill="#FFF1C2" opacity={fl} />
    </g>
  );
};

const Casetta: React.FC<{x: number; y: number; w: number; col: string; roof: string; frame: number; i: number; night?: boolean}> = ({x, y, w, col, roof, frame, i, night}) => {
  const h = w * 0.55;
  const win = night ? (rnd(i + Math.floor(frame / 70), 4) > 0.15 ? '#FFD27A' : '#5A4A6A') : '#9FD3F0';
  return (
    <g>
      <rect x={x} y={y - h} width={w} height={h} fill={col} stroke={INK} strokeWidth={5} />
      <path d={`M${x - 18},${y - h + 4} L${x + w / 2},${y - h - w * 0.28} L${x + w + 18},${y - h + 4} Z`} fill={roof} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <rect x={x + w * 0.14} y={y - h * 0.68} width={w * 0.26} height={h * 0.34} fill={win} stroke={INK} strokeWidth={4} />
      <path d={`M${x + w * 0.27},${y - h * 0.68} V${y - h * 0.34}`} stroke={INK} strokeWidth={3} />
      <rect x={x + w * 0.6} y={y - h * 0.62} width={w * 0.22} height={h * 0.62} fill="#4A2E22" stroke={INK} strokeWidth={4} />
      <circle cx={x + w * 0.78} cy={y - h * 0.3} r={4} fill="#E8C14A" />
      {night ? <rect x={x + w * 0.14} y={y - h * 0.68} width={w * 0.26} height={h * 0.34} fill="#FFD27A" opacity={0.25} filter="url(#scBlur)" /> : null}
    </g>
  );
};

const Rete: React.FC<{x0: number; x1: number; y0: number; y1: number}> = ({x0, x1, y0, y1}) => (
  <g opacity={0.55}>
    <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill="url(#scRete)" />
    <path d={`M${x0},${y0} H${x1}`} stroke="#8D8AA0" strokeWidth={6} />
    {Array.from({length: Math.floor((x1 - x0) / 180) + 1}).map((_, i) => <path key={i} d={`M${x0 + i * 180},${y0 - 6} V${y1}`} stroke="#8D8AA0" strokeWidth={8} />)}
  </g>
);

const Strada: React.FC<{y: number; night?: boolean}> = ({y, night}) => (
  <g>
    <rect x={0} y={y} width={W} height={80} fill={night ? '#5E586C' : '#B8B0A2'} />
    {Array.from({length: 9}).map((_, i) => <path key={i} d={`M${i * 130 + 20},${y} v80`} stroke="black" strokeOpacity={0.18} strokeWidth={4} />)}
    <rect x={0} y={y + 80} width={W} height={18} fill={night ? '#3C3748' : '#8E877A'} />
    <rect x={0} y={y + 98} width={W} height={H - y - 98} fill={night ? '#24212C' : '#4A4650'} />
    {Array.from({length: 7}).map((_, i) => <rect key={i} x={i * 170 - 20} y={y + 330} width={100} height={14} rx={4} fill="#E8C14A" opacity={0.75} />)}
  </g>
);

// ------------------------------------------------------------------ le scene
const SceneStrada: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="url(#scSkyNight)" />
    {Array.from({length: 60}).map((_, i) => <circle key={i} cx={rnd(i, 1.1) * W} cy={rnd(i, 2.7) * 560} r={1.5 + rnd(i, 3) * 2.5} fill="white" opacity={0.35 + 0.5 * Math.abs(Math.sin(frame / 20 + i))} />)}
    <circle cx={830} cy={270} r={120} fill="#FFF6D8" opacity={0.12} />
    <circle cx={830} cy={270} r={62} fill="#FFF3CC" />
    <circle cx={808} cy={256} r={12} fill="#E8DDB4" /><circle cx={846} cy={290} r={8} fill="#E8DDB4" />
    <Skyline base={900} col="#2A2148" seed={1.3} lit="#FFCF6B" frame={frame} scale={0.8} />
    {[[90, 1000, 560], [330, 990, 470], [770, 995, 520], [1000, 1005, 600]].map(([x, y, h], i) => <Palma key={i} x={x} y={y} h={h} frame={frame} i={i} />)}
    {[[20, '#5B4A7A', '#3A2E52'], [300, '#6E5470', '#46324A'], [580, '#4F5B7E', '#2E3A5A'], [850, '#6A5A60', '#463A40']].map(([x, c, r], i) => (
      <Casetta key={i} x={x as number} y={1082} w={220} col={c as string} roof={r as string} frame={frame} i={i} night />
    ))}
    <Rete x0={0} x1={W} y0={1000} y1={1082} />
    <Strada y={1082} night />
    <Lampione x={210} y={1100} frame={frame} i={0} />
    <Lampione x={860} y={1100} frame={frame} i={1} />
  </g>
);

const SceneCase: React.FC<{frame: number; colori?: string[]}> = ({frame, colori}) => {
  const tints = colori && colori.length ? colori : ['#D9C3A0', '#D2B48C', '#DCC7A6'];
  return (
    <g>
      <rect width={W} height={H} fill="url(#scSkyDusk)" />
      <circle cx={540} cy={760} r={190} fill="#FFD07A" opacity={0.5} filter="url(#scBlur)" />
      <circle cx={540} cy={760} r={110} fill="#FFC15E" />
      {Array.from({length: 5}).map((_, i) => { // uccelli
        const x = ((frame * (1.6 + i * 0.2) + i * 230) % (W + 200)) - 100, y = 260 + i * 46 + Math.sin(frame / 10 + i) * 10;
        const f = Math.sin(frame / 4 + i) * 10;
        return <path key={i} d={`M${x - 18},${y - f} Q${x - 8},${y - 6} ${x},${y} Q${x + 8},${y - 6} ${x + 18},${y - f}`} fill="none" stroke="#2A1E2E" strokeWidth={4} strokeLinecap="round" />;
      })}
      <Skyline base={800} col="#B86A5E" seed={2.1} frame={frame} scale={0.55} />
      {/* pali della luce con i fili */}
      {[60, 540, 1020].map((x, i) => <path key={i} d={`M${x},1000 V460 M${x - 40},480 H${x + 40}`} stroke="#3A2A2A" strokeWidth={9} />)}
      <path d={`M60,480 Q300,${540 + Math.sin(frame / 40) * 6} 540,480 Q780,${540 + Math.sin(frame / 40 + 1) * 6} 1020,480`} fill="none" stroke="#3A2A2A" strokeWidth={3} />
      <path d={`M20,480 Q300,${560 + Math.sin(frame / 44) * 6} 580,480 Q800,${556 + Math.sin(frame / 44 + 1) * 6} 1060,480`} fill="none" stroke="#3A2A2A" strokeWidth={3} />
      {[[250, 1000, 520], [820, 1000, 560]].map(([x, y, h], i) => <Palma key={i} x={x} y={y} h={h} frame={frame} i={i + 3} col="#3A2433" />)}
      {[0, 1, 2].map((b) => {
        const x = 30 + b * 345, w = 330, top = 800 + (b % 2) * 30, y = 1070;
        return (
          <g key={b}>
            <rect x={x} y={top} width={w} height={y - top} fill={tints[b % tints.length]} stroke={INK} strokeWidth={6} />
            <rect x={x - 12} y={top - 20} width={w + 24} height={24} fill="#5A3E36" stroke={INK} strokeWidth={5} />
            {[0, 1].map((r) => [0, 1, 2, 3].map((q) => (
              <rect key={`${r}${q}`} x={x + 26 + q * 76} y={top + 26 + r * 104} width={46} height={52} fill={rnd(b * 10 + r * 4 + q, 3) > 0.35 ? '#FFE2A6' : '#6C5A52'} stroke={INK} strokeWidth={4} />
            )))}
            <rect x={x + w / 2 - 28} y={y - 82} width={56} height={82} fill="#4A2E22" stroke={INK} strokeWidth={4} />
            <path d={`M${x + 10},${top + 98} H${x + w - 10}`} stroke="#5A3E36" strokeWidth={8} />
          </g>
        );
      })}
      <rect x={0} y={1040} width={W} height={40} fill="#7E9A4E" />
      <Strada y={1080} />
    </g>
  );
};

const SceneSala: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="#E9D9B6" />
    <rect x={0} y={0} width={W} height={160} fill="#2F6B5E" />
    <path d={`M0,160 ${Array.from({length: 19}).map((_, i) => `L${i * 60 + 30},190 L${i * 60 + 60},160`).join(' ')}`} fill="#2F6B5E" stroke="#C9A44C" strokeWidth={5} />
    {[180, 540, 900].map((x, i) => (
      <g key={i}>
        <path d={`M${x - 120},1000 V520 Q${x - 120},380 ${x},330 Q${x + 120},380 ${x + 120},520 V1000 Z`} fill="#C9B38A" stroke={INK} strokeWidth={6} />
        <path d={`M${x - 92},990 V530 Q${x - 92},410 ${x},366 Q${x + 92},410 ${x + 92},530 V990 Z`} fill="url(#scVetro)" stroke="#8A6D45" strokeWidth={5} />
        {[0, 1, 2].map((r) => <path key={r} d={`M${x - 92},${560 + r * 150} H${x + 92}`} stroke="#8A6D45" strokeWidth={4} />)}
        <path d={`M${x},366 V990`} stroke="#8A6D45" strokeWidth={4} />
        {[0, 1, 2, 3].map((s) => <circle key={s} cx={x + (s % 2 ? 46 : -46)} cy={480 + Math.floor(s / 2) * 300} r={6} fill="#FFF3B0" opacity={0.5 + 0.5 * Math.sin(frame / 14 + s + i)} />)}
      </g>
    ))}
    {[360, 720].map((x, i) => { // lampade appese che dondolano
      const a = Math.sin(frame / 34 + i * 2) * 5;
      return (
        <g key={i} transform={`rotate(${a} ${x} 160)`}>
          <path d={`M${x},160 V360`} stroke="#5A4A2E" strokeWidth={4} />
          <path d={`M${x - 40},360 Q${x},300 ${x + 40},360 L${x + 26},420 Q${x},436 ${x - 26},420 Z`} fill="#C9A44C" stroke={INK} strokeWidth={5} />
          <circle cx={x} cy={430} r={70} fill="#FFE7A0" opacity={0.35} filter="url(#scBlur)" />
        </g>
      );
    })}
    <rect x={0} y={1000} width={W} height={H - 1000} fill="#8E2B2B" />
    <rect x={60} y={1030} width={W - 120} height={600} rx={12} fill="none" stroke="#E8C14A" strokeWidth={10} />
    {Array.from({length: 8}).map((_, i) => <path key={i} d={`M${100 + i * 125},1070 l30,30 l-30,30 l-30,-30 Z`} fill="#E8C14A" opacity={0.6} />)}
    {/* tavolo */}
    <rect x={330} y={1010} width={420} height={36} rx={8} fill="#7A4A2A" stroke={INK} strokeWidth={6} />
    <path d="M360,1046 V1150 M720,1046 V1150" stroke="#5A3420" strokeWidth={18} />
  </g>
);

const SceneFesta: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="url(#scSkyParty)" />
    {[{x: 200, c: '#2F7BFF', p: 0}, {x: 880, c: '#FF3B3B', p: 2}].map((b, i) => {
      const a = Math.sin(frame / 22 + b.p) * 24 + (i ? -14 : 14);
      return <path key={i} d={`M${b.x},1100 L${b.x - 140},0 L${b.x + 140},0 Z`} fill={b.c} opacity={0.28} transform={`rotate(${a} ${b.x} 1100)`} style={{mixBlendMode: 'screen'}} />;
    })}
    <Skyline base={1000} col="#1A1236" seed={3.7} lit="#FFCF6B" frame={frame} scale={0.7} />
    {[[110, 1010, 480], [960, 1010, 520]].map(([x, y, h], i) => <Palma key={i} x={x} y={y} h={h} frame={frame} i={i + 6} />)}
    {[0, 1, 2].map((r) => {
      const y0 = 300 + r * 140, sag = 90;
      return (
        <g key={r}>
          <path d={`M-20,${y0} Q540,${y0 + sag * 2} 1100,${y0}`} fill="none" stroke="#111" strokeWidth={4} />
          {Array.from({length: 13}).map((_, j) => {
            const t = (j + 0.5) / 13, x = -20 + t * 1120, y = y0 + 2 * sag * 2 * t * (1 - t);
            const cols = ['#2F7BFF', '#FF3B3B', '#FFD23F', '#3DDC84'];
            const on = Math.sin(frame / 6 + j * 1.3 + r) > -0.3;
            return <g key={j}><circle cx={x} cy={y + 14} r={on ? 22 : 12} fill={cols[(j + r) % 4]} opacity={on ? 0.35 : 0} /><circle cx={x} cy={y + 14} r={10} fill={cols[(j + r) % 4]} opacity={on ? 1 : 0.4} stroke={INK} strokeWidth={2} /></g>;
          })}
        </g>
      );
    })}
    {Array.from({length: 70}).map((_, i) => { // coriandoli
      const y = ((frame * (3 + rnd(i, 2) * 4) + rnd(i, 7) * 1300) % 1300) - 60;
      const x = rnd(i, 3) * W + Math.sin(frame / 15 + i) * 30;
      const cols = ['#2F7BFF', '#FF3B3B', '#FFD23F', '#FFFFFF'];
      return <rect key={i} x={x} y={y} width={14} height={8} fill={cols[i % 4]} transform={`rotate(${frame * 6 + i * 40} ${x + 7} ${y + 4})`} />;
    })}
    {Array.from({length: 6}).map((_, i) => { // note musicali
      const t = ((frame + i * 40) % 240) / 240;
      const x = 160 + i * 150 + Math.sin(t * 8 + i) * 30, y = 1000 - t * 600;
      return <text key={i} x={x} y={y} fontSize={70} fill="white" opacity={Math.sin(t * Math.PI)} fontFamily="serif">{i % 2 ? '♪' : '♫'}</text>;
    })}
    <rect x={0} y={1080} width={W} height={H - 1080} fill="#2A2238" />
    <rect x={0} y={1080} width={W} height={16} fill="#4A3E5C" />
    {/* barbecue col fumo */}
    <g transform="translate(940 1090)">
      {Array.from({length: 5}).map((_, i) => { const t = ((frame + i * 18) % 90) / 90; return <circle key={i} cx={Math.sin(t * 6 + i) * 16} cy={-130 - t * 260} r={20 + t * 40} fill="#D8D0E0" opacity={0.45 * (1 - t)} />; })}
      <path d="M-70,-120 Q0,-40 70,-120 Z" fill="#1A1A1A" stroke={INK} strokeWidth={5} />
      <path d="M-50,-110 L-60,0 M50,-110 L60,0" stroke="#1A1A1A" strokeWidth={8} />
      <rect x={-64} y={-128} width={128} height={10} fill="#FF7A2F" opacity={0.6 + 0.4 * Math.sin(frame / 3)} />
    </g>
  </g>
);

const SceneCitta: React.FC<{frame: number; fuoco?: boolean}> = ({frame, fuoco}) => (
  <g>
    <rect width={W} height={H} fill={fuoco ? 'url(#scSkyFire)' : 'url(#scSkyDusk)'} />
    {fuoco ? Array.from({length: 7}).map((_, i) => { // colonne di fumo
      const bx = 120 + i * 140 + rnd(i, 2) * 60;
      return <g key={i}>{Array.from({length: 7}).map((_, j) => {
        const t = ((frame * 0.7 + j * 26 + i * 13) % 180) / 180;
        return <circle key={j} cx={bx + Math.sin(t * 5 + i) * 40 + t * 120} cy={880 - t * 760} r={40 + t * 120} fill="#4A3438" opacity={0.6 * (1 - t)} />;
      })}</g>;
    }) : null}
    {fuoco ? <rect x={0} y={700} width={W} height={260} fill="#FF7A2F" opacity={0.5 + 0.12 * Math.sin(frame / 5)} filter="url(#scBlur)" /> : null}
    <Skyline base={980} col={fuoco ? '#2A1620' : '#3A2A4A'} seed={4.4} lit="#FFCF6B" frame={frame} scale={1.1} />
    {fuoco ? Array.from({length: 30}).map((_, i) => { // braci
      const t = ((frame * (1 + rnd(i, 2)) + rnd(i, 4) * 200) % 200) / 200;
      return <circle key={i} cx={rnd(i, 5) * W + Math.sin(t * 9 + i) * 20} cy={990 - t * 700} r={3 + rnd(i, 8) * 3} fill="#FFB347" opacity={1 - t} />;
    }) : null}
    {fuoco ? (() => { // elicottero col faro
      const x = ((frame * 2.2) % (W + 400)) - 200, y = 300 + Math.sin(frame / 25) * 20;
      return (
        <g>
          <path d={`M${x},${y + 20} L${x - 160},1000 L${x + 120},1000 Z`} fill="#FFF3C4" opacity={0.18} />
          <ellipse cx={x} cy={y} rx={46} ry={22} fill="#111" />
          <path d={`M${x + 30},${y - 4} H${x + 110} l12,-14`} stroke="#111" strokeWidth={8} fill="none" />
          <path d={`M${x - 80},${y - 30} H${x + 80}`} stroke="#111" strokeWidth={5} transform={`rotate(${(frame * 37) % 20 - 10} ${x} ${y - 30})`} />
          <circle cx={x - 10} cy={y + 18} r={6} fill="#FF3B3B" opacity={frame % 20 < 10 ? 1 : 0.2} />
        </g>
      );
    })() : null}
    <rect x={0} y={980} width={W} height={H - 980} fill={fuoco ? '#1E1218' : '#2E2638'} />
    <rect x={0} y={1080} width={W} height={18} fill="#4A3A48" />
  </g>
);

const SceneUfficio: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="#141B2E" />
    <rect x={0} y={0} width={W} height={1000} fill="url(#scUff)" />
    {/* tapparelle */}
    <rect x={40} y={180} width={200} height={300} fill="#0B1020" stroke={INK} strokeWidth={5} />
    {Array.from({length: 14}).map((_, i) => <rect key={i} x={40} y={184 + i * 21} width={200} height={9} fill="#3A4A6A" opacity={0.8} />)}
    {/* schermi grandi */}
    {[[290, 170, 360, 230], [680, 170, 360, 230], [290, 430, 750, 300]].map(([x, y, w, h], i) => (
      <g key={i}>
        <rect x={x} y={y} width={w} height={h} rx={10} fill="#07140E" stroke="#2A3346" strokeWidth={10} />
        {i < 2 ? Array.from({length: 7}).map((_, j) => {
          const yy = y + h - ((frame * 1.4 + j * 38 + i * 17) % (h - 20)) - 14;
          const right = (j + i) % 2 === 0;
          const bw = 80 + ((j * 53 + i * 31) % 140);
          return <rect key={j} x={right ? x + w - bw - 16 : x + 16} y={yy} width={bw} height={22} rx={10} fill={right ? '#2E8B57' : '#3A5A7A'} opacity={0.9} />;
        }) : (
          <g>
            <path d={`M${x + 60},${y + 120} q60,-60 140,-20 t160,10 t200,-30 t120,40 M${x + 120},${y + 200} q80,30 160,0 t180,20 t150,-10`} fill="none" stroke="#2E8B57" strokeWidth={6} opacity={0.5} />
            {Array.from({length: 14}).map((_, j) => <circle key={j} cx={x + 50 + ((j * 137) % (w - 100))} cy={y + 50 + ((j * 71) % (h - 100))} r={6 + 4 * Math.abs(Math.sin(frame / 10 + j))} fill="#FF3B3B" opacity={0.5 + 0.5 * Math.abs(Math.sin(frame / 10 + j))} />)}
          </g>
        )}
      </g>
    ))}
    <rect x={0} y={1000} width={W} height={H - 1000} fill="#20283C" />
    {/* scrivania con tastiere e monitor piccoli */}
    <rect x={120} y={960} width={840} height={40} rx={8} fill="#3A2E28" stroke={INK} strokeWidth={6} />
    {[230, 540, 850].map((x, i) => <g key={i}><rect x={x - 70} y={860} width={140} height={90} rx={6} fill="#0E1A12" stroke="#2A3346" strokeWidth={8} /><rect x={x - 10} y={950} width={20} height={12} fill="#2A3346" />
      {[0, 1, 2].map((j) => <rect key={j} x={x - 56} y={872 + j * 24} width={40 + ((frame * 2 + j * 23 + i * 9) % 70)} height={10} fill="#39FF88" opacity={0.8} />)}</g>)}
  </g>
);

const ScenePorto: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="url(#scSkyNight)" />
    <circle cx={200} cy={260} r={56} fill="#FFF3CC" />
    {/* gru */}
    {[[760, 360], [980, 300]].map(([x, top], i) => <g key={i} stroke="#C9432A" strokeWidth={14} fill="none"><path d={`M${x},1000 V${top} M${x - 260},${top + 20} H${x + 90} M${x},${top} L${x - 200},${top + 20} M${x - 140},${top + 20} V${top + 160 + Math.sin(frame / 30 + i) * 20}`} /><rect x={x - 170} y={top + 160 + Math.sin(frame / 30 + i) * 20} width={60} height={30} fill="#2E6FBF" stroke={INK} strokeWidth={4} /></g>)}
    {/* nave */}
    <path d={`M-20,${900 + Math.sin(frame / 25) * 4} H620 L580,1000 H20 Z`} fill="#2A2A3A" stroke={INK} strokeWidth={6} />
    {Array.from({length: 12}).map((_, i) => <rect key={i} x={20 + (i % 6) * 90} y={(i < 6 ? 840 : 780) + Math.sin(frame / 25) * 4} width={84} height={58} fill={['#C9432A', '#2E6FBF', '#E8B04A', '#3F8F5A', '#8E5BE8', '#D9D9D9'][(i * 5) % 6]} stroke={INK} strokeWidth={4} />)}
    <rect x={0} y={1000} width={W} height={120} fill="#1B2A44" />
    {Array.from({length: 10}).map((_, i) => <path key={i} d={`M${((i * 140 + frame * 2) % (W + 100)) - 60},${1020 + (i % 3) * 30} q20,-8 40,0`} stroke="#5B7FB0" strokeWidth={4} fill="none" />)}
    {/* banchina con container */}
    <rect x={0} y={1080} width={W} height={H - 1080} fill="#3A3A44" />
    {[[640, '#C9432A'], [800, '#2E6FBF'], [720, '#E8B04A']].map(([x, c], i) => <g key={i}><rect x={(x as number) - 10 + (i === 2 ? 0 : 0)} y={i === 2 ? 882 : 960} width={170} height={i === 2 ? 76 : 120} fill={c as string} stroke={INK} strokeWidth={5} opacity={i === 2 ? 0 : 1} />
      {i < 2 ? Array.from({length: 8}).map((_, j) => <path key={j} d={`M${(x as number) + j * 20},966 V1074`} stroke="black" strokeOpacity={0.2} strokeWidth={4} />) : null}</g>)}
    <rect x={0} y={1078} width={W} height={10} fill="#E8C14A" opacity={0.7} />
  </g>
);

// Camera d'albergo: finestra sulla città di notte, letto, comodino con lampada, TV accesa su un mobile con chiavetta.
// opzione testo = scritta sullo schermo della TV (es. "GTA 6"); senza testo la TV mostra righe di codice che scorrono.
const SceneHotel: React.FC<{frame: number; testo?: string}> = ({frame, testo}) => {
  const flick = 0.85 + 0.15 * Math.abs(Math.sin(frame / 3.3) * Math.sin(frame / 7.1));
  return (
    <g>
      <rect width={W} height={H} fill="#2B2238" />
      {/* carta da parati a righe */}
      {Array.from({length: 18}).map((_, i) => <rect key={i} x={i * 64} y={0} width={30} height={1000} fill="#3A2E4A" opacity={0.6} />)}
      <rect x={0} y={960} width={W} height={40} fill="#4A3A2E" stroke={INK} strokeWidth={5} />
      {/* finestra con città */}
      <rect x={70} y={170} width={420} height={420} fill="#0B0E2A" stroke="#E8DCC0" strokeWidth={14} />
      {Array.from({length: 9}).map((_, i) => {
        const x = 84 + i * 46, h = 120 + ((i * 73) % 200);
        return <g key={i}><rect x={x} y={590 - h} width={40} height={h} fill="#1B1E40" />
          {Array.from({length: Math.floor(h / 30)}).map((_, j) => <rect key={j} x={x + 8 + (j % 2) * 16} y={598 - h + j * 30} width={9} height={12} fill="#FFD97A" opacity={((i * 7 + j * 3 + Math.floor(frame / 40)) % 5) ? 0.9 : 0.15} />)}</g>;
      })}
      <path d="M280,170 V590 M70,380 H490" stroke="#E8DCC0" strokeWidth={10} />
      {/* tende */}
      <path d={`M40,150 h90 q-${20 + Math.sin(frame / 40) * 6},220 10,470 h-100 Z`} fill="#8E2F3A" stroke={INK} strokeWidth={5} />
      <path d={`M520,150 h-90 q${20 + Math.sin(frame / 40 + 1) * 6},220 -10,470 h100 Z`} fill="#8E2F3A" stroke={INK} strokeWidth={5} />
      <rect x={20} y={140} width={520} height={20} rx={8} fill="#B8962E" stroke={INK} strokeWidth={4} />
      {/* quadro */}
      <rect x={600} y={190} width={220} height={150} fill="#D9C9A0" stroke="#8A6A2E" strokeWidth={10} />
      <path d="M612,320 l60,-70 l40,40 l50,-60 l50,90 Z" fill="#5B8F6A" />
      {/* pavimento moquette */}
      <rect x={0} y={1000} width={W} height={H - 1000} fill="#5A3E4A" />
      {Array.from({length: 40}).map((_, i) => <circle key={i} cx={(i * 97) % W} cy={1030 + ((i * 53) % 700)} r={5} fill="#6E4E5A" />)}
      {/* letto (a sinistra, dietro ai personaggi) */}
      <rect x={-20} y={700} width={60} height={320} rx={10} fill="#5A3A22" stroke={INK} strokeWidth={6} />
      <rect x={20} y={820} width={420} height={150} rx={18} fill="#F2EEE6" stroke={INK} strokeWidth={6} />
      <rect x={160} y={800} width={290} height={190} rx={16} fill="#3E5E9E" stroke={INK} strokeWidth={6} />
      <path d="M170,860 h270" stroke="#2E4A80" strokeWidth={6} />
      <ellipse cx={95} cy={815} rx={70} ry={34} fill="#FFFFFF" stroke={INK} strokeWidth={5} />
      <rect x={20} y={970} width={430} height={40} fill="#5A3A22" stroke={INK} strokeWidth={6} />
      {/* comodino e lampada */}
      <rect x={470} y={860} width={110} height={140} fill="#6A4A2E" stroke={INK} strokeWidth={5} />
      <path d="M525,860 v-60" stroke="#B8962E" strokeWidth={8} />
      <path d="M485,800 h80 l-18,-60 h-44 Z" fill="#F2D27A" stroke={INK} strokeWidth={5} />
      <ellipse cx={525} cy={800} rx={90} ry={40} fill="#FFE9A8" opacity={0.18} />
      {/* mobile TV */}
      <rect x={640} y={860} width={420} height={150} fill="#6A4A2E" stroke={INK} strokeWidth={6} />
      <path d="M850,870 v130" stroke={INK} strokeWidth={4} />
      {/* TV */}
      <rect x={830} y={820} width={60} height={40} fill="#222" stroke={INK} strokeWidth={4} />
      <rect x={660} y={520} width={400} height={300} rx={12} fill="#111" stroke={INK} strokeWidth={8} />
      <rect x={678} y={538} width={364} height={248} fill="#0A1E14" opacity={flick} />
      {testo ? (
        <text x={860} y={680} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={testo.length > 8 ? 56 : 84} fill="#FFFFFF" opacity={flick}>{testo}</text>
      ) : Array.from({length: 8}).map((_, j) => {
        const yy = 770 - ((frame * 1.6 + j * 30) % 230);
        return <rect key={j} x={694} y={yy} width={60 + ((j * 67) % 240)} height={12} fill="#39FF88" opacity={0.85 * flick} />;
      })}
      <ellipse cx={860} cy={660} rx={300} ry={220} fill="#7FFFC0" opacity={0.06 * flick} />
      {/* chiavetta attaccata di lato */}
      <rect x={1040} y={760} width={34} height={14} rx={4} fill="#1A1A1A" stroke="#FF9900" strokeWidth={3} />
      {/* tastiera sul mobile */}
      <rect x={690} y={838} width={130} height={22} rx={4} fill="#2A2A2A" stroke={INK} strokeWidth={3} />
    </g>
  );
};

// Gio 18/12 notte: luoghi veri per la fine delle storie (tribunale, ospedale sorvegliato, cella)
const SceneTribunale: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="#3A2A1E" />
    {Array.from({length: 9}).map((_, i) => <rect key={i} x={i * 124} y={0} width={110} height={1000} fill="#4E3826" stroke="#2A1E14" strokeWidth={4} />)}
    {/* stemma con la bilancia */}
    <circle cx={540} cy={250} r={120} fill="#B8962E" stroke={INK} strokeWidth={6} />
    <path d="M540,170 v150 M470,200 h140 M470,200 l-30,60 h60 Z M610,200 l-30,60 h60 Z" stroke={INK} strokeWidth={6} fill="#F2D27A" />
    <rect x={470} y={315} width={140} height={14} fill={INK} />
    {/* banco del giudice */}
    <rect x={260} y={560} width={560} height={300} fill="#6A4A2E" stroke={INK} strokeWidth={7} />
    <rect x={240} y={540} width={600} height={34} fill="#8A6A44" stroke={INK} strokeWidth={6} />
    <rect x={380} y={640} width={320} height={140} fill="#5A3E26" stroke={INK} strokeWidth={4} />
    {/* bandiere */}
    <path d="M150,300 v560" stroke="#B8962E" strokeWidth={8} />
    <path d={`M150,310 q60,${18 + Math.sin(frame / 25) * 8} 120,0 v120 q-60,${18 + Math.sin(frame / 25) * 8} -120,0 Z`} fill="#1F3A68" stroke={INK} strokeWidth={4} />
    <path d="M930,300 v560" stroke="#B8962E" strokeWidth={8} />
    <path d={`M930,310 q-60,${18 + Math.sin(frame / 25 + 1) * 8} -120,0 v120 q60,${18 + Math.sin(frame / 25 + 1) * 8} 120,0 Z`} fill="#B3261E" stroke={INK} strokeWidth={4} />
    <rect x={0} y={960} width={W} height={40} fill="#2A1E14" />
    <rect x={0} y={1000} width={W} height={H - 1000} fill="#5A2A22" />
    {Array.from({length: 12}).map((_, i) => <path key={i} d={`M${i * 100},1000 l60,920`} stroke="#4A2018" strokeWidth={6} />)}
  </g>
);

const SceneOspedale: React.FC<{frame: number}> = ({frame}) => {
  const t = frame % 60;
  const ecg = Array.from({length: 24}).map((_, i) => {
    const x = 700 + i * 12, k = (i * 4 + Math.floor(frame / 2)) % 24;
    const y = k === 10 ? 280 : k === 11 ? 380 : k === 12 ? 300 : 330;
    return `${i ? 'L' : 'M'}${x},${y}`;
  }).join(' ');
  return (
    <g>
      <rect width={W} height={H} fill="#DCE6E4" />
      <rect x={0} y={0} width={W} height={120} fill="#C9D6D3" />
      {/* finestra con le sbarre */}
      <rect x={90} y={190} width={380} height={340} fill="#8FB4D8" stroke="#7A8A88" strokeWidth={14} />
      {Array.from({length: 6}).map((_, i) => <rect key={i} x={120 + i * 60} y={190} width={12} height={340} fill="#5A6462" />)}
      {/* monitor del cuore */}
      <rect x={680} y={220} width={320} height={200} rx={14} fill="#121A1C" stroke={INK} strokeWidth={7} />
      <path d={ecg} stroke="#39FF88" strokeWidth={5} fill="none" />
      <circle cx={975} cy={245} r={9} fill={t < 10 ? '#FF4D4D' : '#5A1E1E'} />
      <path d="M840,420 v140" stroke="#7A8A88" strokeWidth={10} />
      {/* letto */}
      <rect x={560} y={760} width={480} height={120} rx={16} fill="#F7FAFA" stroke={INK} strokeWidth={6} />
      <rect x={720} y={740} width={320} height={110} rx={14} fill="#7FB8C8" stroke={INK} strokeWidth={6} />
      <ellipse cx={630} cy={760} rx={70} ry={30} fill="#FFFFFF" stroke={INK} strokeWidth={5} />
      <path d="M560,700 v300 M1040,740 v260" stroke="#9AA8A6" strokeWidth={12} />
      {/* croce */}
      <rect x={250} y={620} width={60} height={180} fill="#E0352B" /><rect x={190} y={680} width={180} height={60} fill="#E0352B" />
      <rect x={0} y={960} width={W} height={40} fill="#B7C4C1" />
      <rect x={0} y={1000} width={W} height={H - 1000} fill="#A9B9B6" />
      {Array.from({length: 10}).map((_, i) => <path key={i} d={`M0,${1000 + i * 100} H${W}`} stroke="#98A9A6" strokeWidth={4} />)}
    </g>
  );
};

const SceneCella: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect width={W} height={H} fill="#5E6264" />
    {Array.from({length: 14}).map((_, j) => Array.from({length: 7}).map((_, i) => (
      <rect key={`${i}-${j}`} x={(j % 2 ? -80 : 0) + i * 170} y={j * 70} width={164} height={64} fill="#6C7173" />
    )))}
    {/* finestrella con luce */}
    <rect x={640} y={180} width={200} height={140} fill="#AFC8E0" stroke="#3A3E40" strokeWidth={10} />
    {Array.from({length: 4}).map((_, i) => <rect key={i} x={660 + i * 50} y={180} width={10} height={140} fill="#3A3E40" />)}
    <path d={`M640,320 L${420 + Math.sin(frame / 60) * 10},1000 H${900 + Math.sin(frame / 60) * 10} L840,320 Z`} fill="#FFF6D0" opacity={0.12} />
    {/* branda */}
    <rect x={60} y={800} width={420} height={70} rx={10} fill="#6E7E5A" stroke={INK} strokeWidth={6} />
    <path d="M80,870 v120 M460,870 v120" stroke="#3A3E40" strokeWidth={10} />
    <rect x={0} y={960} width={W} height={40} fill="#4A4E50" />
    <rect x={0} y={1000} width={W} height={H - 1000} fill="#55595B" />
  </g>
);

export const Sfondo: React.FC<{spec: SfondoSpec; frame: number; zoom?: number}> = ({spec, frame, zoom = 1}) => {
  const o = opt(spec);
  const dx = Math.sin(frame / 120) * 10;
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <defs>
        <linearGradient id="scSkyNight" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0B0E2A" /><stop offset="0.35" stopColor="#2A1F55" /><stop offset="0.5" stopColor="#7A3F78" /><stop offset="0.56" stopColor="#D0607A" /><stop offset="1" stopColor="#24212C" /></linearGradient>
        <linearGradient id="scSkyDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3B5BA9" /><stop offset="0.3" stopColor="#B86FA0" /><stop offset="0.45" stopColor="#F6A86B" /><stop offset="0.6" stopColor="#FFD9A0" /><stop offset="1" stopColor="#4A4650" /></linearGradient>
        <linearGradient id="scSkyParty" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#090A24" /><stop offset="0.55" stopColor="#2B1650" /><stop offset="1" stopColor="#2A2238" /></linearGradient>
        <linearGradient id="scSkyFire" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#140C1E" /><stop offset="0.35" stopColor="#4A1E2A" /><stop offset="0.48" stopColor="#B8432A" /><stop offset="0.52" stopColor="#FF8A3D" /><stop offset="1" stopColor="#1E1218" /></linearGradient>
        <linearGradient id="scLamp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFE9A8" stopOpacity="0.55" /><stop offset="1" stopColor="#FFE9A8" stopOpacity="0" /></linearGradient>
        <linearGradient id="scVetro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1C2E5A" /><stop offset="1" stopColor="#3E5E8E" /></linearGradient>
        <pattern id="scRete" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M0,0 L28,28 M28,0 L0,28" stroke="#8D8AA0" strokeWidth={2.5} /></pattern>
        <linearGradient id="scUff" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1C2540" /><stop offset="1" stopColor="#2A3550" /></linearGradient>
        <filter id="scBlur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30" /></filter>
      </defs>
      <g transform={`translate(${540 + dx} 1000) scale(${zoom}) translate(-540 -1000)`}>
        {o.tipo === 'strada' ? <SceneStrada frame={frame} /> : null}
        {o.tipo === 'case' ? <SceneCase frame={frame} colori={o.colori} /> : null}
        {o.tipo === 'sala' ? <SceneSala frame={frame} /> : null}
        {o.tipo === 'festa' ? <SceneFesta frame={frame} /> : null}
        {o.tipo === 'citta' ? <SceneCitta frame={frame} fuoco={o.fuoco} /> : null}
        {o.tipo === 'ufficio' ? <SceneUfficio frame={frame} /> : null}
        {o.tipo === 'porto' ? <ScenePorto frame={frame} /> : null}
        {o.tipo === 'hotel' ? <SceneHotel frame={frame} testo={o.testo} /> : null}
        {o.tipo === 'tribunale' ? <SceneTribunale frame={frame} /> : null}
        {o.tipo === 'ospedale' ? <SceneOspedale frame={frame} /> : null}
        {o.tipo === 'cella' ? <SceneCella frame={frame} /> : null}
      </g>
    </svg>
  );
};

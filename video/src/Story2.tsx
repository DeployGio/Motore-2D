// Animazioni a tappe (notte del 14/12, seconda parte): ingranaggi di bronzo (Anticitera), macchina analitica
// con schede perforate (Babbage e Ada Lovelace), calendario di ottobre 1582 con i dieci giorni che spariscono.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Segment, Theme} from './Short';

const W = 1080;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Head: React.FC<{title?: string; sub?: string; color: string; subColor?: string}> = ({title, sub, color, subColor}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - 3, fps, config: {damping: 13, stiffness: 130}});
  if (!title && !sub) return null;
  return (
    <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * -30}px)`}}>
      {title ? <div style={{fontFamily: 'Anton', fontSize: 112, color, letterSpacing: 4, lineHeight: 1.05, textShadow: '0 8px 30px rgba(0,0,0,0.7)'}}>{title}</div> : null}
      {sub ? <div style={{fontSize: 44, fontWeight: 800, color: subColor ?? '#F5E9D2', marginTop: 8, textShadow: '0 4px 16px rgba(0,0,0,0.8)'}}>{sub}</div> : null}
    </div>
  );
};

// percorso SVG di una ruota dentata centrata in 0,0
const gearPath = (r: number, teeth: number, depth = 14) => {
  const pts: string[] = [];
  for (let i = 0; i < teeth; i++) {
    const a0 = (i / teeth) * Math.PI * 2, step = (Math.PI * 2) / teeth;
    const seq = [[a0, r - depth], [a0 + step * 0.15, r], [a0 + step * 0.45, r], [a0 + step * 0.6, r - depth]];
    for (const [a, rr] of seq) pts.push(`${(rr * Math.cos(a)).toFixed(1)},${(rr * Math.sin(a)).toFixed(1)}`);
  }
  return `M${pts.join(' L')} Z`;
};

const Gear: React.FC<{x: number; y: number; r: number; teeth: number; rot: number; fill: string; stroke: string; spokes?: number; opacity?: number}> = ({x, y, r, teeth, rot, fill, stroke, spokes = 4, opacity = 1}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`} opacity={opacity}>
    <path d={gearPath(r, teeth, Math.max(8, r * 0.09))} fill={fill} stroke={stroke} strokeWidth={4} />
    <circle r={r * 0.72} fill="none" stroke={stroke} strokeWidth={3} opacity={0.6} />
    {Array.from({length: spokes}).map((_, i) => {
      const a = (i / spokes) * 360;
      return <rect key={i} x={-r * 0.06} y={-r * 0.7} width={r * 0.12} height={r * 0.7} fill={stroke} opacity={0.55} transform={`rotate(${a})`} />;
    })}
    <circle r={r * 0.16} fill={stroke} />
    <circle r={r * 0.07} fill="#1A120A" />
  </g>
);

// ---------------------------------------------------------------- INGRANAGGI (Anticitera)
// seg.stage: 0 = blocco di bronzo corroso, come uscito dal mare; 1 = i raggi X lo attraversano e dentro compaiono le ruote;
// 2 = le ruote ricostruite girano insieme; 3 = il quadrante: Sole e Luna che girano, la Luna cambia fase, eclissi segnata.
export const GearsScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = seg.stage ?? 2;
  const t = frame / fps;
  const cx = W / 2, cy = 720;
  const scan = st === 1 ? interpolate(frame, [dur * 0.1, dur * 0.8], [cy - 380, cy + 380], clamp) : -9999;
  const build = st >= 2 ? spring({frame, fps, config: {damping: 16}}) : 0;
  const bronze = st >= 2 ? '#C9963F' : '#3F6E5C';
  const edge = st >= 2 ? '#6B4A1C' : '#23453A';
  const spin = st >= 2 ? t * 40 : st === 1 ? 0 : 0;
  const gears = [
    {x: cx, y: cy, r: 230, n: 64, k: 1},
    {x: cx + 300, y: cy - 190, r: 110, n: 32, k: -2},
    {x: cx - 290, y: cy + 210, r: 120, n: 34, k: -1.9},
    {x: cx - 250, y: cy - 250, r: 80, n: 24, k: -2.9},
    {x: cx + 260, y: cy + 250, r: 90, n: 26, k: -2.6},
  ];
  const dial = st >= 3 ? spring({frame, fps, config: {damping: 14}}) : 0;
  const moonA = t * 70, sunA = t * 12;
  const phase = (Math.sin(t * 1.6) + 1) / 2;
  return (
    <AbsoluteFill style={{background: st === 1 ? 'radial-gradient(circle at 50% 38%, #0F2A3A 0%, #06121A 70%)' : 'radial-gradient(circle at 50% 38%, #3A2A16 0%, #150E07 70%)', overflow: 'hidden'}}>
      {/* polvere / bolle d'acqua */}
      {Array.from({length: 24}).map((_, i) => {
        const x = (i * 173) % W, y = 1250 - ((i * 211 + frame * (1.5 + (i % 3))) % 1150);
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 8, height: 8, borderRadius: 4,
          background: st === 0 ? '#9FD3C8' : '#FFE2A8', opacity: 0.12 + 0.18 * Math.abs(Math.sin(frame / 9 + i))}} />;
      })}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
        <defs>
          <clipPath id="scanclip"><rect x={0} y={0} width={W} height={Math.max(0, scan - (cy - 420))} transform={`translate(0 ${cy - 420})`} /></clipPath>
          <radialGradient id="rock" cx="40%" cy="35%" r="70%">
            <stop offset="0" stopColor="#6E8C6A" />
            <stop offset="0.6" stopColor="#3D5A48" />
            <stop offset="1" stopColor="#1E2E26" />
          </radialGradient>
        </defs>
        {st <= 1 ? (
          <g>
            {/* il blocco corroso */}
            <path d={`M${cx - 300} ${cy - 120} C ${cx - 330} ${cy - 330} ${cx - 60} ${cy - 400} ${cx + 120} ${cy - 330} C ${cx + 330} ${cy - 280} ${cx + 340} ${cy - 40} ${cx + 290} ${cy + 140} C ${cx + 250} ${cy + 330} ${cx + 20} ${cy + 380} ${cx - 160} ${cy + 320} C ${cx - 320} ${cy + 260} ${cx - 290} ${cy + 60} ${cx - 300} ${cy - 120} Z`}
              fill="url(#rock)" stroke="#16241D" strokeWidth={6} />
            {Array.from({length: 30}).map((_, i) => (
              <circle key={i} cx={cx - 250 + ((i * 97) % 500)} cy={cy - 280 + ((i * 151) % 560)} r={6 + (i % 5) * 4} fill="#22382D" opacity={0.5} />
            ))}
            {/* una ruota che affiora (come la vide Stais nel 1902) */}
            <g opacity={0.8}><Gear x={cx + 60} y={cy - 30} r={120} teeth={36} rot={8} fill="#55755E" stroke="#2C4436" /></g>
            {st === 1 ? (
              <g clipPath="url(#scanclip)">
                <rect x={cx - 360} y={cy - 420} width={720} height={840} fill="#0B1E2A" opacity={0.85} />
                {gears.map((g, i) => <Gear key={i} x={g.x} y={g.y} r={g.r} teeth={g.n} rot={0} fill="none" stroke="#9EE7FF" spokes={4} />)}
              </g>
            ) : null}
            {st === 1 ? <rect x={cx - 380} y={scan - 4} width={760} height={8} fill="#9EE7FF" opacity={0.9} /> : null}
          </g>
        ) : (
          <g opacity={build} transform={`translate(${cx} ${cy}) scale(${0.85 + 0.15 * build}) translate(${-cx} ${-cy})`}>
            {gears.map((g, i) => <Gear key={i} x={g.x} y={g.y} r={g.r} teeth={g.n} rot={spin * g.k + i * 7} fill={bronze} stroke={edge} spokes={i === 0 ? 4 : 3} />)}
          </g>
        )}
        {dial > 0.01 ? (
          <g opacity={dial} transform={`translate(${cx} ${cy})`}>
            <circle r={240} fill="#2A1C0E" opacity={0.92} stroke="#E8C67A" strokeWidth={8} />
            {Array.from({length: 12}).map((_, i) => (
              <line key={i} x1={0} y1={-200} x2={0} y2={-230} stroke="#E8C67A" strokeWidth={6} transform={`rotate(${i * 30})`} />
            ))}
            <circle r={150} fill="none" stroke="#E8C67A" strokeOpacity={0.4} strokeWidth={3} />
            <g transform={`rotate(${sunA})`}>
              <line x1={0} y1={0} x2={0} y2={-200} stroke="#FFC24A" strokeWidth={8} />
              <circle cy={-200} r={26} fill="#FFC24A" />
            </g>
            <g transform={`rotate(${moonA})`}>
              <line x1={0} y1={0} x2={0} y2={-150} stroke="#DDE3EA" strokeWidth={6} />
              <circle cy={-150} r={24} fill="#DDE3EA" />
              <ellipse cy={-150} cx={(phase - 0.5) * 40} rx={24 * Math.abs(1 - 2 * phase) + 4} ry={24} fill="#2A1C0E" />
            </g>
            <circle r={18} fill="#E8C67A" />
          </g>
        ) : null}
      </svg>
      <Head title={seg.title} sub={seg.sub} color={st === 1 ? '#9EE7FF' : theme.gold} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- MACCHINA ANALITICA (Babbage, Ada Lovelace)
// seg.stage: 1 = colonne di ruote numerate che girano; 2 = la catena di schede perforate entra nella macchina;
// 3 = escono i risultati (seg.notes = note musicali invece dei numeri, per "potrebbe comporre musica").
export const EngineScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const st: number = seg.stage ?? 1;
  const t = frame / fps;
  const cols = 5, rows = 7, x0 = 230, y0 = 400, dx = 120, dy = 100;
  const cardShift = st >= 2 ? (frame * 5) % 130 : 0;
  const out = st >= 3;
  const results = seg.notes ? ['♪', '♫', '♩', '♬', '♪', '♫'] : ['1/6', '−1/30', '1/42', '−1/30', '5/66', '691'];
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 55% 35%, #3B2C18 0%, #17100A 70%)', overflow: 'hidden'}}>
      {/* luce di lampada a gas */}
      <div style={{position: 'absolute', left: 300, top: 200, width: 700, height: 700, borderRadius: 350, background: 'radial-gradient(circle, rgba(255,200,120,0.18), rgba(255,200,120,0))'}} />
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
        {/* telaio di ottone */}
        <rect x={x0 - 70} y={y0 - 60} width={cols * dx + 80} height={rows * dy + 60} rx={10} fill="none" stroke="#8A6A30" strokeWidth={10} />
        <rect x={x0 - 80} y={y0 + rows * dy} width={cols * dx + 100} height={40} fill="#6E5424" />
        <rect x={x0 - 80} y={y0 - 80} width={cols * dx + 100} height={30} fill="#6E5424" />
        {Array.from({length: cols}).map((_, c) => (
          <g key={c}>
            <rect x={x0 + c * dx - 6} y={y0 - 50} width={12} height={rows * dy + 40} fill="#B8913E" />
            {Array.from({length: rows}).map((_, r) => {
              const digit = Math.floor((t * (1.5 + c * 0.7 + r * 0.3) + c * 3 + r) % 10);
              const turning = st >= 1 && (r + c + Math.floor(t * 3)) % 4 === 0;
              return (
                <g key={r}>
                  <ellipse cx={x0 + c * dx} cy={y0 + r * dy} rx={50} ry={20} fill="#D8B060" stroke="#7A5A22" strokeWidth={3} />
                  <rect x={x0 + c * dx - 50} y={y0 + r * dy} width={100} height={28} fill="#B48A3C" />
                  <ellipse cx={x0 + c * dx} cy={y0 + r * dy + 28} rx={50} ry={18} fill="#8E6A2C" />
                  <text x={x0 + c * dx} y={y0 + r * dy + 24} textAnchor="middle" fontSize={24} fontWeight={800} fill={turning ? '#FFF2C8' : '#3A2810'}>{digit}</text>
                </g>
              );
            })}
          </g>
        ))}
        {/* catena di schede perforate (come quelle del telaio Jacquard) */}
        {st >= 2 ? Array.from({length: 9}).map((_, i) => {
          const x = -120 + i * 130 - 130 + cardShift;
          const enter = Math.min(1, Math.max(0, (x0 - 90 - x) / 120));
          return (
            <g key={i} transform={`translate(${x} 1130) rotate(${(i % 2) * 6 - 3})`} opacity={enter}>
              <rect width={120} height={170} rx={6} fill="#E9DDBD" stroke="#8A7550" strokeWidth={3} />
              {Array.from({length: 12}).map((_, h) => (
                ((h * 7 + i * 3) % 5 < 2) ? <circle key={h} cx={22 + (h % 4) * 26} cy={26 + Math.floor(h / 4) * 50} r={8} fill="#2A1E12" /> : null
              ))}
            </g>
          );
        }) : null}
        {st >= 2 ? <path d={`M${x0 - 90} 1210 C ${x0 - 40} 1210 ${x0 - 60} ${y0 + rows * dy + 20} ${x0} ${y0 + rows * dy + 20}`} stroke="#E8C67A" strokeWidth={4} strokeDasharray="12 10" fill="none" strokeDashoffset={-frame * 3} /> : null}
      </svg>
      {out ? results.map((r, i) => {
        const p = spring({frame: frame - 6 - i * 7, fps, config: {damping: 12}});
        return (
          <div key={i} style={{position: 'absolute', left: 850 + (i % 2) * 30, top: 420 + i * 110, opacity: p, transform: `translateX(${(1 - p) * -120}px) scale(${0.6 + 0.4 * p})`,
            fontFamily: seg.notes ? 'serif' : 'Montserrat', fontSize: seg.notes ? 80 : 46, fontWeight: 800, color: '#FFE2A0', textShadow: '0 0 18px rgba(255,200,90,0.7)'}}>{r}</div>
        );
      }) : null}
      <Head title={seg.title} sub={seg.sub} color={theme.gold} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- CALENDARIO (ottobre 1582)
// seg.stage: 1 = il mese normale, 1-31; 2 = i giorni dal 5 al 14 vengono barrati uno a uno e cadono;
// 3 = il calendario vero del 1582: giovedì 4, poi venerdì 15.
const DAYS = ['LUN', 'MAR', 'MER', 'GIO', 'VEN', 'SAB', 'DOM'];
export const CalendarScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = seg.stage ?? 1;
  const cw = 124, ch = 120, gx = (W - 7 * cw) / 2, gy = 560;
  const page = spring({frame, fps, config: {damping: 14}});
  const cells: React.ReactNode[] = [];
  for (let d = 1; d <= 31; d++) {
    const gone = d >= 5 && d <= 14;
    let idx = d - 1; // l'1 ottobre 1582 era lunedì
    let opacity = 1, dy = 0, rot = 0, cross = 0;
    if (st === 2 && gone) {
      const k = d - 5;
      cross = interpolate(frame, [dur * 0.1 + k * dur * 0.05, dur * 0.1 + k * dur * 0.05 + 6], [0, 1], clamp);
      const fall = interpolate(frame, [dur * 0.62 + k * 2, dur * 0.62 + k * 2 + 18], [0, 1], {...clamp, easing: Easing.in(Easing.quad)});
      dy = fall * 900; rot = fall * (k % 2 ? 40 : -40); opacity = 1 - fall;
    }
    if (st === 3) {
      if (gone) continue;
      const target = d <= 4 ? d - 1 : d - 11;
      const move = interpolate(frame, [dur * 0.1, dur * 0.55], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
      idx = idx + (target - idx) * move;
    }
    const col = ((idx % 7) + 7) % 7, row = Math.floor(idx / 7 + 1e-6);
    const x = gx + (st === 3 ? (idx - 7 * Math.floor(idx / 7)) : col) * cw, y = gy + (st === 3 ? Math.floor(idx / 7) : row) * ch;
    const hl = st === 3 && (d === 4 || d === 15);
    cells.push(
      <div key={d} style={{position: 'absolute', left: x + 6, top: y + 6 + dy, width: cw - 12, height: ch - 12, borderRadius: 10, opacity,
        transform: `rotate(${rot}deg)`, background: hl ? theme.gold : '#F3E7CC', border: `3px solid ${hl ? '#7A4F12' : '#C8B48C'}`,
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 58, color: (d === 7 || d === 14 || d === 21 || d === 28) && st < 3 ? theme.red : '#2A1E12'}}>
        {d}
        {cross > 0 ? (
          <svg width={cw - 12} height={ch - 12} style={{position: 'absolute', left: 0, top: 0}}>
            <line x1={10} y1={10} x2={10 + (cw - 32) * cross} y2={10 + (ch - 32) * cross} stroke={theme.red} strokeWidth={10} strokeLinecap="round" />
            {cross > 0.5 ? <line x1={cw - 22} y1={10} x2={cw - 22 - (cw - 32) * (cross - 0.5) * 2} y2={10 + (ch - 32) * (cross - 0.5) * 2} stroke={theme.red} strokeWidth={10} strokeLinecap="round" /> : null}
          </svg>
        ) : null}
      </div>,
    );
  }
  const arrow = st === 3 ? spring({frame: frame - dur * 0.6, fps, config: {damping: 12}}) : 0;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 35%, #4A3520 0%, #1C130B 75%)', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: gx - 40, top: 330, width: 7 * cw + 80, height: 900, borderRadius: 18, background: '#E8D9B5',
        boxShadow: '0 30px 80px rgba(0,0,0,0.6)', transform: `translateY(${(1 - page) * 120}px) rotate(${(1 - page) * -3}deg)`, opacity: page}}>
        <div style={{height: 120, borderRadius: '18px 18px 0 0', background: theme.red, color: '#FFF3DA', fontFamily: 'Anton', fontSize: 78, textAlign: 'center', lineHeight: '120px', letterSpacing: 6}}>OTTOBRE 1582</div>
        <div style={{display: 'flex', marginLeft: 40, marginTop: 30}}>
          {DAYS.map((d) => <div key={d} style={{width: cw, textAlign: 'center', fontSize: 30, fontWeight: 800, color: '#6A5434'}}>{d}</div>)}
        </div>
        {/* anelli della pagina */}
        {[0.25, 0.5, 0.75].map((p) => <div key={p} style={{position: 'absolute', top: -26, left: `${p * 100}%`, width: 26, height: 60, borderRadius: 13, background: '#8A8A8A', border: '4px solid #555'}} />)}
      </div>
      <AbsoluteFill style={{opacity: page}}>{cells}</AbsoluteFill>
      {arrow > 0.01 ? (
        <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}} opacity={arrow}>
          <path d={`M${gx + 3 * cw + cw / 2} ${gy - 8} C ${gx + 3 * cw + cw} ${gy - 90} ${gx + 4 * cw} ${gy - 90} ${gx + 4 * cw + cw / 2} ${gy - 14}`} stroke={theme.gold} strokeWidth={10} fill="none" strokeLinecap="round" />
          <polygon points={`${gx + 4 * cw + cw / 2 - 18},${gy - 34} ${gx + 4 * cw + cw / 2 + 16},${gy - 36} ${gx + 4 * cw + cw / 2},${gy - 4}`} fill={theme.gold} />
        </svg>
      ) : null}
      <Head title={seg.title} sub={seg.sub} color={theme.gold} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- CORONA (rifatta il 14/12 su richiesta di Gio)
// Sala del trono al buio: tende di velluto, raggi di luce, polvere. La corona d'oro scende dall'alto ruotando piano,
// si posa su un cuscino rosso con nappe, le gemme scintillano e una lama di luce la attraversa; sotto, il nome su un nastro.
export const CrownScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const land = spring({frame: frame - 4, fps, config: {damping: 11, stiffness: 70}});
  const turn = Math.sin(frame / 22) * 0.18;          // la corona gira un poco su se stessa
  const cx = W / 2, cy = 690 + (1 - land) * -460;
  const sweep = interpolate(frame, [dur * 0.35, dur * 0.75], [-260, 260], clamp);
  const ribbon = spring({frame: frame - 14, fps, config: {damping: 14}});
  const glow = 0.6 + 0.25 * Math.sin(frame / 7);
  const gems = [{x: -150, y: -30, c: '#D6283A'}, {x: 0, y: -40, c: '#2A6BD6'}, {x: 150, y: -30, c: '#1E9E5A'}, {x: -75, y: -32, c: '#E8E0FF'}, {x: 75, y: -32, c: '#E8E0FF'}];
  const pts = [-210, -105, 0, 105, 210];
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 38%, #3A1626 0%, #1A0A12 55%, #0B0408 100%)', overflow: 'hidden'}}>
      {/* tende di velluto ai lati */}
      {[0, 1].map((side) => Array.from({length: 4}).map((_, i) => (
        <div key={`${side}-${i}`} style={{position: 'absolute', top: 0, height: 1920, width: 90, left: side ? W - 90 * (i + 1) + 20 * i : 90 * i - 20 * i,
          background: 'linear-gradient(to right, #3A0612, #7A1428 50%, #2A040C)', opacity: 1 - i * 0.22,
          transform: `skewX(${(side ? -1 : 1) * (2 + Math.sin(frame / 30 + i) * 0.6)}deg)`}} />
      )))}
      {/* raggi di luce dall'alto */}
      {[-1, 0, 1].map((k) => (
        <div key={k} style={{position: 'absolute', left: cx - 160 + k * 170, top: -100, width: 320, height: 1300, opacity: 0.1 + 0.05 * Math.sin(frame / 11 + k),
          background: 'linear-gradient(rgba(255,226,150,0.9), rgba(255,226,150,0))', transform: `rotate(${k * 9}deg)`, transformOrigin: '50% 0'}} />
      ))}
      {/* polvere dorata */}
      {Array.from({length: 30}).map((_, i) => {
        const x = (i * 157) % W, y = 200 + ((i * 263 + frame * (0.8 + (i % 3) * 0.5)) % 1000);
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 5, height: 5, borderRadius: 3, background: '#FFE3A0', opacity: 0.15 + 0.25 * Math.abs(Math.sin(frame / 8 + i))}} />;
      })}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
        <defs>
          <linearGradient id="gold" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#FFF1B8" />
            <stop offset="0.35" stopColor="#F2C14E" />
            <stop offset="0.7" stopColor="#B07A1E" />
            <stop offset="1" stopColor="#6E4810" />
          </linearGradient>
          <linearGradient id="velvet" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#B0203A" />
            <stop offset="1" stopColor="#5A0A1A" />
          </linearGradient>
          <clipPath id="crownclip">
            <path d="M-230 60 L-250 -120 L-165 -40 L-105 -170 L-40 -50 L0 -200 L40 -50 L105 -170 L165 -40 L250 -120 L230 60 Z" />
          </clipPath>
        </defs>
        {/* cuscino */}
        <ellipse cx={cx} cy={930} rx={330} ry={40} fill="#000" opacity={0.45} />
        <path d={`M${cx - 320} 860 C ${cx - 340} 790 ${cx - 200} 760 ${cx} 762 C ${cx + 200} 760 ${cx + 340} 790 ${cx + 320} 860 C ${cx + 300} 920 ${cx - 300} 920 ${cx - 320} 860 Z`} fill="url(#velvet)" />
        <path d={`M${cx - 300} 815 C ${cx - 100} 790 ${cx + 100} 790 ${cx + 300} 815`} stroke="#E8B24A" strokeWidth={6} fill="none" opacity={0.7} />
        {[-1, 1].map((s) => (
          <g key={s} transform={`translate(${cx + s * 318} 850) rotate(${Math.sin(frame / 15 + s) * 6})`}>
            <line x1={0} y1={0} x2={0} y2={60} stroke="#E8B24A" strokeWidth={6} />
            <path d="M-16 60 L16 60 L22 110 L-22 110 Z" fill="#E8B24A" />
          </g>
        ))}
        {/* alone */}
        <ellipse cx={cx} cy={cy - 40} rx={300} ry={220} fill="#FFD27A" opacity={0.07 * glow * land} style={{filter: "blur(30px)"}} />
        {/* corona */}
        <g transform={`translate(${cx} ${cy}) scale(${1 - Math.abs(turn) * 0.5} 1)`}>
          <path d="M-230 60 L-250 -120 L-165 -40 L-105 -170 L-40 -50 L0 -200 L40 -50 L105 -170 L165 -40 L250 -120 L230 60 Z"
            fill="url(#gold)" stroke="#5A3A08" strokeWidth={6} strokeLinejoin="round" />
          <rect x={-236} y={20} width={472} height={70} rx={12} fill="url(#gold)" stroke="#5A3A08" strokeWidth={6} />
          {Array.from({length: 9}).map((_, i) => <circle key={i} cx={-200 + i * 50} cy={55} r={9} fill="#FFF6D0" stroke="#8A5E14" strokeWidth={3} />)}
          {pts.map((x, i) => {
            const y = i % 2 ? -170 : i === 2 ? -200 : -120;
            return <circle key={i} cx={x * (i === 0 || i === 4 ? 1.19 : 1)} cy={y} r={16} fill="#FFF1B8" stroke="#8A5E14" strokeWidth={4} />;
          })}
          {gems.map((g, i) => (
            <g key={i}>
              <path d={`M${g.x} ${g.y - 26} L${g.x + 20} ${g.y} L${g.x} ${g.y + 26} L${g.x - 20} ${g.y} Z`} fill={g.c} stroke="#5A3A08" strokeWidth={4} />
              <path d={`M${g.x - 6} ${g.y - 12} L${g.x + 4} ${g.y - 4}`} stroke="#FFF" strokeWidth={4} opacity={0.8} />
            </g>
          ))}
          {/* lama di luce che attraversa l'oro */}
          <g clipPath="url(#crownclip)">
            <rect x={sweep} y={-220} width={60} height={320} fill="#FFFFFF" opacity={0.55} transform="skewX(-20)" />
          </g>
          {/* scintille sulle gemme */}
          {gems.map((g, i) => {
            const tw = Math.max(0, Math.sin(frame / 5 + i * 1.9));
            return <path key={i} d={`M${g.x + 14} ${g.y - 40 - 22 * tw} L${g.x + 18} ${g.y - 44} L${g.x + 14 + 22 * tw} ${g.y - 40} L${g.x + 18} ${g.y - 36} Z`} fill="#FFF" opacity={tw * land} />;
          })}
        </g>
      </svg>
      {/* nastro col nome */}
      {seg.title ? (
        <div style={{position: 'absolute', top: 1010, width: '100%', textAlign: 'center', opacity: ribbon, transform: `scaleX(${0.4 + 0.6 * ribbon})`}}>
          <span style={{display: 'inline-block', fontFamily: 'Anton', fontSize: 86, letterSpacing: 4, color: '#FFF3DA', padding: '6px 60px',
            background: 'linear-gradient(#B0203A, #6A0C1E)', clipPath: 'polygon(0 0, 100% 0, 96% 50%, 100% 100%, 0 100%, 4% 50%)', textShadow: '0 4px 12px #000'}}>{seg.title}</span>
          {seg.sub ? <div style={{fontSize: 42, fontWeight: 800, color: theme.gold, marginTop: 14, textShadow: '0 4px 14px #000'}}>{seg.sub}</div> : null}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ STATURA DI NAPOLEONE (15/12)
// stage: 1 Napoleone accanto al righello in piedi e pollici francesi · 2 pollice francese vs inglese: il "fantasma" da
// 5 piedi 2 inglesi (più basso) viene barrato · 3 accanto al francese medio del suo tempo, ≈ 1,68 m ·
// 4 in mezzo ai granatieri della Guardia con il colbacco: sembra piccolo · 5 la vignetta inglese: si rimpicciolisce a bambino.
const PX = 5; // pixel per centimetro
const FLOOR = 1240;
const rndH = (i: number, s = 1) => (((Math.sin(i * 12.9898 * s + 78.233) * 43758.5453) % 1) + 1) % 1;

const Bonaparte: React.FC<{x: number; h: number; s?: number; ghost?: boolean; civil?: boolean; shake?: number; frame: number}> = ({x, h, s = 1, ghost, civil, shake = 0, frame}) => {
  // disegnato alto 170 unità (cm) con origine ai piedi; il cappello sporge sopra la testa
  const k = (h * PX) / 170 * s;
  const breath = Math.sin(frame / 14) * 1.2;
  return (
    <g transform={`translate(${x + shake} ${FLOOR}) scale(${k * 0.8} ${k}) translate(0 ${breath * 0.3})`} opacity={ghost ? 0.45 : 1}>
      <ellipse cx={0} cy={0} rx={34} ry={5} fill="#000" opacity={ghost ? 0 : 0.3} />
      {/* stivali e calzoni bianchi */}
      <rect x={-17} y={-48} width={13} height={48} rx={3} fill={ghost ? 'none' : '#1A1414'} stroke={ghost ? '#FF6A5A' : 'none'} strokeDasharray="4 3" />
      <rect x={4} y={-48} width={13} height={48} rx={3} fill={ghost ? 'none' : '#1A1414'} stroke={ghost ? '#FF6A5A' : 'none'} strokeDasharray="4 3" />
      <rect x={-17} y={-82} width={34} height={36} rx={4} fill={ghost ? 'none' : '#EDE6D6'} stroke={ghost ? '#FF6A5A' : 'none'} strokeDasharray="4 3" />
      {/* redingote grigia */}
      <path d="M-24 -138 L24 -138 L30 -66 L8 -60 L0 -100 L-8 -60 L-30 -66 Z" fill={ghost ? 'none' : civil ? '#7A5A3A' : '#6F7378'} stroke={ghost ? '#FF6A5A' : '#4E5258'} strokeWidth={ghost ? 1.5 : 1} strokeDasharray={ghost ? '4 3' : ''} />
      {/* panciotto e mano nel panciotto */}
      {!ghost ? <path d="M-8 -136 L8 -136 L6 -104 L-6 -104 Z" fill="#EDE6D6" /> : null}
      {!ghost ? <path d="M-22 -132 Q-30 -112 -6 -114" stroke="#5E6268" strokeWidth={8} fill="none" strokeLinecap="round" /> : null}
      {!ghost ? <path d="M22 -132 Q32 -104 22 -86" stroke="#5E6268" strokeWidth={8} fill="none" strokeLinecap="round" /> : null}
      {/* testa */}
      <ellipse cx={0} cy={-148} rx={10} ry={12} fill={ghost ? 'none' : '#E8C4A0'} stroke={ghost ? '#FF6A5A' : 'none'} strokeDasharray="4 3" />
      {/* bicorno */}
      {civil ? <path d="M-16 -156 h32 M-10 -156 Q0 -172 10 -156 Z" stroke="#3A2A1E" strokeWidth={4} fill="#3A2A1E" /> : <>
      <path d="M-26 -156 Q0 -186 26 -156 Q0 -164 -26 -156 Z" fill={ghost ? 'none' : '#151313'} stroke={ghost ? '#FF6A5A' : 'none'} strokeDasharray="4 3" />
      {!ghost ? <circle cx={6} cy={-166} r={3} fill="#C8262C" /> : null}</>}
    </g>
  );
};

const Grenadier: React.FC<{x: number; frame: number; i: number}> = ({x, frame, i}) => {
  const k = (186 * PX) / 230; // 186 cm + colbacco
  return (
    <g transform={`translate(${x} ${FLOOR}) scale(${k}) translate(0 ${Math.sin(frame / 16 + i) * 0.6})`}>
      <ellipse cx={0} cy={0} rx={36} ry={5} fill="#000" opacity={0.3} />
      <rect x={-18} y={-60} width={14} height={60} fill="#EDE6D6" /><rect x={4} y={-60} width={14} height={60} fill="#EDE6D6" />
      <rect x={-18} y={-22} width={14} height={22} fill="#1A1414" /><rect x={4} y={-22} width={14} height={22} fill="#1A1414" />
      <path d="M-26 -150 L26 -150 L30 -58 L-30 -58 Z" fill="#1E2E6A" />
      <path d="M-10 -150 L10 -150 L8 -70 L-8 -70 Z" fill="#EDE6D6" />
      <rect x={-30} y={-150} width={10} height={10} fill="#C8262C" /><rect x={20} y={-150} width={10} height={10} fill="#C8262C" />
      <line x1={30} y1={-140} x2={34} y2={-230} stroke="#5A3A1E" strokeWidth={5} />
      <path d="M31 -238 l3 -22 l3 22 Z" fill="#C9CED6" />
      <ellipse cx={0} cy={-162} rx={11} ry={13} fill="#E8C4A0" />
      {/* colbacco di pelo d'orso */}
      <path d="M-20 -168 Q-24 -222 0 -226 Q24 -222 20 -168 Z" fill="#141010" />
      <path d="M-6 -224 q6 -4 12 0" stroke="#C8262C" strokeWidth={4} fill="none" />
    </g>
  );
};

export const HeightScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = Math.max(1, Math.min(5, seg.stage || 1));
  const sp = (d = 0, cfg: any = {damping: 13, stiffness: 120}) => spring({frame: frame - d, fps, config: cfg});
  const enter = sp(2);
  const NX = st === 4 ? 540 : 600;
  const shrink = st === 5 ? interpolate(frame, [dur * 0.15, dur * 0.55], [1, 0.5], {...clamp, easing: Easing.inOut(Easing.cubic)}) : 1;
  const tantrum = st === 5 ? Math.sin(frame * 1.3) * 6 * interpolate(frame, [dur * 0.5, dur * 0.6], [0, 1], clamp) : 0;
  const nTop = FLOOR - 168 * PX * shrink;
  const print = st === 5 ? interpolate(frame, [0, 12], [0, 1], clamp) : 0;
  const ruler = (cmPerTick: number, x: number, side: number, label: (i: number) => string, color: string, every: number) => {
    const n = Math.floor(185 / cmPerTick);
    return Array.from({length: n + 1}).map((_, i) => {
      const y = FLOOR - i * cmPerTick * PX;
      const big = i % every === 0;
      return <g key={i} opacity={interpolate(frame, [i * 0.6, i * 0.6 + 6], [0, 1], clamp)}>
        <line x1={x} x2={x + side * (big ? 46 : 20)} y1={y} y2={y} stroke={color} strokeWidth={big ? 5 : 3} />
        {big && i > 0 ? <text x={x + side * 58} y={y + 12} fill={color} fontSize={34} fontFamily="Anton" textAnchor={side > 0 ? 'start' : 'end'}>{label(i)}</text> : null}
      </g>;
    });
  };
  const PIED = 32.48, POUCE = 2.707;
  return (
    <AbsoluteFill style={{background: st === 5 ? '#E9DDC0' : 'linear-gradient(#3A2E4A 0%, #5A4636 60%, #3A2A1E 100%)', overflow: 'hidden'}}>
      {/* parete con carta da parati, finestra e lama di luce */}
      {st !== 5 ? <>
        <AbsoluteFill style={{background: 'repeating-linear-gradient(90deg, rgba(255,240,210,0.05) 0 40px, rgba(0,0,0,0.06) 40px 80px)'}} />
        <div style={{position: 'absolute', left: 700, top: 300, width: 260, height: 420, background: 'linear-gradient(#9EC3E0, #DDEAF2)', border: '14px solid #6A4E32', opacity: 0.85}} />
        <div style={{position: 'absolute', left: 560, top: 300, width: 520, height: 1000, background: 'linear-gradient(200deg, rgba(255,240,200,0.28), rgba(255,240,200,0) 70%)',
          transform: `skewX(-18deg)`, opacity: 0.7 + 0.2 * Math.sin(frame / 20)}} />
        {/* tricolore che sventola */}
        <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
          <line x1={980} y1={760} x2={980} y2={1240} stroke="#8A6A3A" strokeWidth={8} />
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M${980 - 150 + i * 50} ${770 + 6 * Math.sin(frame / 8 + i)} l50 ${3 * Math.sin(frame / 8 + i + 1)} l0 110 l-50 ${-3 * Math.sin(frame / 8 + i + 1)} Z`}
              fill={['#1E3A8A', '#F2F2F2', '#C8262C'][i]} transform="scale(1 1)" />
          ))}
        </svg>
        {/* pavimento in legno */}
        <div style={{position: 'absolute', left: 0, top: FLOOR, width: W, height: 700, background: 'repeating-linear-gradient(90deg, #6A4A2E 0 120px, #5A3E26 120px 240px)'}} />
      </> : (
        <AbsoluteFill style={{opacity: print, background: 'repeating-linear-gradient(45deg, rgba(90,70,40,0.10) 0 3px, transparent 3px 9px)'}} />
      )}
      {/* polvere nella luce */}
      {Array.from({length: 26}).map((_, i) => {
        const a = ((frame / 240 + rndH(i, 2.3)) % 1);
        return <div key={i} style={{position: 'absolute', left: 560 + 420 * rndH(i, 3.1) + 40 * Math.sin(frame / 30 + i), top: 1240 - 900 * a, width: 6, height: 6, borderRadius: 3,
          background: st === 5 ? '#8A6A3A' : '#FFF0C8', opacity: 0.5 * Math.sin(a * Math.PI)}} />;
      })}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
        {/* righello: piedi e pollici francesi a sinistra, centimetri a destra */}
        <rect x={150} y={FLOOR - 190 * PX} width={36} height={190 * PX} fill={st === 5 ? '#D8C8A0' : '#E8D9B5'} opacity={0.95} />
        {ruler(POUCE, 150, -1, (i) => (i % 12 === 0 ? `${i / 12} P` : `${Math.floor(i / 12)}'${i % 12}`), '#F5E9D2', 12)}
        {st >= 2 ? ruler(10, 186, 1, (i) => `${i * 10}`, '#9FD3EA', 5) : null}
        {/* (2) il "fantasma": 5 piedi 2 letti in pollici inglesi = 157 cm */}
        {st === 2 ? <g opacity={sp(dur * 0.35)}>
          <Bonaparte x={380} h={157} ghost frame={frame} />
          <g transform={`translate(380 ${FLOOR - 100 * PX}) scale(${sp(dur * 0.65, {damping: 9, stiffness: 160})})`}>
            <line x1={-120} y1={-120} x2={120} y2={120} stroke="#FF4A3A" strokeWidth={22} strokeLinecap="round" />
            <line x1={120} y1={-120} x2={-120} y2={120} stroke="#FF4A3A" strokeWidth={22} strokeLinecap="round" />
          </g>
        </g> : null}
        {/* (3) il francese medio */}
        {st === 3 ? <g opacity={sp(6)} transform={`translate(${(1 - sp(6)) * -200} 0)`}>
          <Bonaparte x={330} h={165} civil frame={frame + 7} />
        </g> : null}
        {/* (4) i granatieri della Guardia */}
        {st === 4 ? [230, 400, 690, 860].map((x, i) => (
          <g key={i} opacity={sp(4 + i * 5)} transform={`translate(0 ${(1 - sp(4 + i * 5)) * 120})`}><Grenadier x={x} frame={frame} i={i} /></g>
        )) : null}
        {/* NAPOLEONE */}
        <g opacity={enter} transform={`translate(${(1 - enter) * 160} 0)`}>
          <Bonaparte x={NX} h={168} s={shrink} shake={tantrum} frame={frame} />
        </g>
        {st === 5 ? <g opacity={print} stroke="#2A1E12" strokeWidth={6} fill="none">
          <ellipse cx={NX} cy={FLOOR + 10} rx={240} ry={50} fill="#E8C4A0" />
          {[0, 1, 2, 3].map((i) => <path key={i} d={`M${NX - 200 + i * 60} ${FLOOR - 10} q 20 -${60 + 20 * (i % 2)} 40 0`} fill="#E8C4A0" />)}
          <g transform={`translate(${interpolate(frame, [0, dur * 0.4], [1200, 0], {...clamp, easing: Easing.out(Easing.cubic)})} 0)`}>
            <path d={`M${NX + 160} ${FLOOR - 520} L1180 ${FLOOR - 700} L1180 ${FLOOR - 560} L${NX + 160} ${FLOOR - 400} Z`} fill="#B08A5A" />
            <ellipse cx={NX + 160} cy={FLOOR - 460} rx={30} ry={64} fill="#2A1E12" />
            <circle cx={NX + 160} cy={FLOOR - 460} r={14 + 4 * Math.sin(frame / 5)} fill="#5E8FC8" stroke="none" />
          </g>
          <text x={540} y={FLOOR + 160} fill="#2A1E12" stroke="none" fontFamily="Georgia, serif" fontStyle="italic" fontSize={44} textAnchor="middle">{seg.sub || 'vignetta inglese, 1803'}</text>
        </g> : null}
        {/* (5) i segni del capriccio */}
        {st === 5 && tantrum ? [0, 1, 2].map((i) => (
          <path key={i} d={`M${NX - 60 + i * 60} ${nTop - 40 - 10 * Math.sin(frame / 3 + i)} l10 -30 l10 30`} stroke="#C8262C" strokeWidth={8} fill="none" />
        )) : null}
        {/* linea dell'altezza dalla testa al righello */}
        {st <= 3 ? <g opacity={sp(dur * 0.25)}>
          <line x1={150} x2={NX + 40} y1={FLOOR - 168 * PX} y2={FLOOR - 168 * PX} stroke={theme.gold} strokeWidth={6} strokeDasharray="18 10" strokeDashoffset={-frame * 2} />
          <circle cx={150} cy={FLOOR - 168 * PX} r={12} fill={theme.gold} />
        </g> : null}
        {/* (2) lente: un pollice francese contro un pollice inglese */}
        {st === 2 ? <g transform={`translate(700 560) scale(${sp(dur * 0.1)})`}>
          <circle r={190} fill="rgba(20,18,24,0.88)" stroke="#F5E9D2" strokeWidth={10} />
          <text x={0} y={-110} fill="#F5E9D2" fontFamily="Anton" fontSize={40} textAnchor="middle">UN POLLICE</text>
          <rect x={-150} y={-60} width={300 * interpolate(frame, [dur * 0.15, dur * 0.4], [0, 1], clamp)} height={44} fill="#3E6BD8" />
          <text x={-150} y={20} fill="#9FB8F0" fontFamily="Anton" fontSize={34}>FRANCESE</text>
          <rect x={-150} y={50} width={300 * 2.54 / 2.707 * interpolate(frame, [dur * 0.2, dur * 0.45], [0, 1], clamp)} height={44} fill="#C8262C" />
          <text x={-150} y={130} fill="#F09A9A" fontFamily="Anton" fontSize={34}>INGLESE</text>
        </g> : null}
      </svg>
      {/* cartellini che entrano sul posto */}
      {st === 1 ? <Tag text={seg.title || '5 PIEDI E 2 POLLICI'} x={540} y={300} s={sp(dur * 0.3)} color={theme.gold} /> : null}
      {st === 3 ? <Tag text={seg.title || '≈ 1,68 M'} x={NX + 40} y={FLOOR - 168 * PX - 90} s={sp(dur * 0.35)} color="#9FD3EA" size={84} /> : null}
      {st === 4 ? <Tag text={seg.title || 'LA GUARDIA'} x={540} y={300} s={sp(dur * 0.4)} color="#F5E9D2" /> : null}
      {st === 5 ? <Tag text={seg.title || 'LITTLE BONEY'} x={540} y={330} s={sp(dur * 0.5)} color="#C8262C" size={86} rot={-4} /> : null}
      {st === 3 ? <div style={{position: 'absolute', left: 300, top: FLOOR + 30, fontFamily: 'Anton', fontSize: 34, color: '#F5E9D2', opacity: sp(12)}}>{seg.sub || 'FRANCESE MEDIO'}</div> : null}
    </AbsoluteFill>
  );
};

const Tag: React.FC<{text: string; x: number; y: number; s: number; color: string; size?: number; rot?: number}> = ({text, x, y, s, color, size = 60, rot = 0}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${0.4 + 0.6 * s}) rotate(${rot}deg)`, opacity: Math.min(1, s * 1.4),
    padding: '14px 30px', borderRadius: 18, background: 'rgba(12,14,18,0.85)', border: `4px solid ${color}`, color, fontFamily: 'Anton',
    fontSize: size, letterSpacing: 2, whiteSpace: 'nowrap', boxShadow: '0 12px 30px rgba(0,0,0,0.5)'}}>{text}</div>
);

// ------------------------------------------------------------------ ESERCITO DI TERRACOTTA (15/12)
// stage: 0 campo largo: l'esercito schierato davanti al tumulo dell'imperatore · 1 siccità, contadini che scavano il pozzo ·
// 2 la pala colpisce: esce una testa d'argilla e brilla una punta di freccia di bronzo · 3 la fossa si apre: file di
// soldati a perdita d'occhio · 4 cavalli e carri · 5 primo piano di volti tutti diversi · 6 soldato dipinto a colori:
// la vernice si stacca e cade · 7 il tumulo mai aperto, sotto brillano fiumi di mercurio.
const CLAY = '#B98A62', CLAY_SH = '#8A6244', CLAY_HI = '#D8AC84';
const Warrior: React.FC<{x: number; y: number; s: number; i: number; frame: number; paint?: number}> = ({x, y, s, i, frame, paint = 0}) => {
  const hair = i % 3, beard = i % 4;
  const c = (a: string, b: string) => (paint > 0 ? b : a);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={0} rx={30} ry={6} fill="#000" opacity={0.25} />
      <rect x={-16} y={-44} width={12} height={44} fill={c(CLAY_SH, '#3A3A6A')} /><rect x={4} y={-44} width={12} height={44} fill={c(CLAY_SH, '#3A3A6A')} />
      <path d="M-24 -108 L24 -108 L28 -40 L-28 -40 Z" fill={c(CLAY, '#2E7D5A')} />
      {/* corazza a placchette */}
      {Array.from({length: 12}).map((_, k) => <rect key={k} x={-20 + (k % 4) * 10} y={-104 + Math.floor(k / 4) * 12} width={9} height={10} rx={2} fill={c(CLAY_SH, '#8A2A2A')} opacity={0.8} />)}
      <path d="M24 -100 Q36 -80 30 -60" stroke={c(CLAY, '#E8B48A')} strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d="M-24 -100 Q-34 -80 -28 -62" stroke={c(CLAY, '#E8B48A')} strokeWidth={9} fill="none" strokeLinecap="round" />
      <ellipse cx={0} cy={-124} rx={13} ry={16} fill={c(CLAY_HI, '#EEC29A')} />
      {/* capelli: crocchia di lato, in alto o berretto */}
      {hair === 0 ? <circle cx={8} cy={-140} r={7} fill={c(CLAY_SH, '#1A1A1A')} /> : hair === 1 ? <rect x={-12} y={-146} width={24} height={10} rx={4} fill={c(CLAY_SH, '#1A1A1A')} /> : <path d="M-13 -134 Q0 -152 13 -134 Z" fill={c(CLAY_SH, '#1A1A1A')} />}
      {beard === 1 ? <path d="M-6 -116 q6 4 12 0" stroke={c(CLAY_SH, '#1A1A1A')} strokeWidth={3} fill="none" /> : beard === 2 ? <path d="M-4 -112 l4 8 l4 -8" fill={c(CLAY_SH, '#1A1A1A')} /> : null}
      <circle cx={-4} cy={-126} r={1.6} fill="#3A2A1E" /><circle cx={4} cy={-126} r={1.6} fill="#3A2A1E" />
    </g>
  );
};
const Horse: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={CLAY}>
    <ellipse cx={0} cy={0} rx={40} ry={6} fill="#000" opacity={0.25} />
    {[-28, -16, 16, 28].map((lx) => <rect key={lx} x={lx - 4} y={-46} width={8} height={46} fill={CLAY_SH} />)}
    <ellipse cx={0} cy={-58} rx={40} ry={20} />
    <path d="M30 -66 L52 -104 L66 -98 L50 -60 Z" />
    <path d="M52 -104 l-4 -12 l8 8 Z" fill={CLAY_SH} />
  </g>
);

export const TerracottaScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = Math.max(0, Math.min(7, seg.stage ?? 1));
  const sp = (d = 0, cfg: any = {damping: 13, stiffness: 120}) => spring({frame: frame - d, fps, config: cfg});
  const push = interpolate(frame, [0, dur], [1, 1.08]);
  const pit = st === 3 || st === 4 || st === 0;
  const GROUND = 820;
  return (
    <AbsoluteFill style={{background: st === 1 || st === 2 ? 'linear-gradient(#E9B26A 0%, #F3D9A4 45%, #C9A070 46%, #8E6A48 100%)'
      : st === 7 ? 'linear-gradient(#1C1A2E 0%, #4A3A4E 45%, #3A2A20 46%, #1E140E 100%)' : 'linear-gradient(#5A4A3A 0%, #8A7058 40%, #6E5440 100%)', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${push})`}}>
        {/* (1, 2) siccità: sole che scotta, terra crepata, contadini che scavano */}
        {st === 1 || st === 2 ? (
          <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            <circle cx={820} cy={300} r={110 + 6 * Math.sin(frame / 10)} fill="#FFF1C2" opacity={0.9} />
            {Array.from({length: 12}).map((_, i) => <line key={i} x1={820} y1={300} x2={820 + Math.cos(i / 12 * 6.28 + frame / 90) * 220} y2={300 + Math.sin(i / 12 * 6.28 + frame / 90) * 220} stroke="#FFE7A0" strokeWidth={6} opacity={0.4} />)}
            {Array.from({length: 7}).map((_, i) => <g key={i} transform={`translate(${80 + i * 150} ${GROUND + 10})`}><rect x={-2} y={-40} width={4} height={40} fill="#7A6A3A" /><path d="M0 -40 l-14 -10 M0 -30 l12 -12" stroke="#9A8A4A" strokeWidth={3} /></g>)}
            {Array.from({length: 22}).map((_, i) => <path key={i} d={`M${(i * 97) % 1080} ${880 + (i * 53) % 400} l${30 + (i % 3) * 20} ${12 - (i % 5) * 6} l${20} ${-14}`} stroke="#6A4A30" strokeWidth={4} fill="none" />)}
            {/* il pozzo */}
            <ellipse cx={540} cy={1080} rx={300} ry={80} fill="#3A2614" />
            <ellipse cx={540} cy={1080} rx={300} ry={80} fill="none" stroke="#5A3A22" strokeWidth={14} />
            {/* contadini con le pale */}
            {[0, 1, 2].map((i) => {
              const dig = Math.sin(frame / 7 + i * 2);
              const x = [270, 810, 560][i], y = [1110, 1110, 990][i];
              return <g key={i} transform={`translate(${x} ${y}) scale(2.4)`}>
                <rect x={-12} y={-70} width={24} height={40} rx={8} fill={['#3E5A8A', '#5A6A4A', '#7A4A3A'][i]} />
                <line x1={-6} y1={-30} x2={-8} y2={0} stroke="#2A2A2A" strokeWidth={8} /><line x1={6} y1={-30} x2={8} y2={0} stroke="#2A2A2A" strokeWidth={8} />
                <circle cx={0} cy={-82} r={12} fill="#D8A878" />
                <path d="M-20 -88 Q0 -106 20 -88 Z" fill="#C9B07A" />
                <g transform={`rotate(${dig * 25 + (i === 1 ? 180 : 0)} 0 -60)`}>
                  <line x1={0} y1={-60} x2={0} y2={10} stroke="#6A4A2A" strokeWidth={5} />
                  <path d="M-10 10 h20 l-4 20 h-12 Z" fill="#8A8A8A" />
                </g>
                {/* terra che vola */}
                {[0, 1, 2].map((k) => {
                  const a = ((frame + k * 6 + i * 4) % 18) / 18;
                  return <circle key={k} cx={(i === 1 ? -1 : 1) * (20 + 60 * a)} cy={-10 - 80 * a + 120 * a * a} r={5} fill="#7A5A3A" opacity={1 - a} />;
                })}
              </g>;
            })}
            {/* (2) la testa d'argilla e la punta di freccia */}
            {st === 2 ? <g>
              <g transform={`translate(540 ${1070 - 90 * sp(dur * 0.15, {damping: 10, stiffness: 80})}) scale(3)`}>
                <ellipse cx={0} cy={0} rx={16} ry={20} fill={CLAY_HI} />
                <circle cx={8} cy={-20} r={8} fill={CLAY_SH} />
                <circle cx={-5} cy={-2} r={2} fill="#3A2A1E" /><circle cx={5} cy={-2} r={2} fill="#3A2A1E" />
                <path d="M-5 9 q5 3 10 0" stroke={CLAY_SH} strokeWidth={2} fill="none" />
                <path d="M-14 -6 l8 4 l-4 8" stroke="#5A3A22" strokeWidth={1.5} fill="none" />
              </g>
              <g transform={`translate(760 1130) rotate(-30) scale(${sp(dur * 0.5)})`}>
                <path d="M0 -40 L14 0 L4 0 L4 40 L-4 40 L-4 0 L-14 0 Z" fill="#7A8A5A" stroke="#C9D69A" strokeWidth={3} />
                <circle cx={0} cy={-20} r={40 + 10 * Math.sin(frame / 4)} fill="#FFF3B0" opacity={0.25} />
              </g>
            </g> : null}
          </svg>
        ) : null}
        {/* (0, 3, 4) la fossa con le file di soldati e cavalli */}
        {pit ? (
          <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            {st === 0 ? <g>
              <path d={`M60 520 Q540 ${300 - 10 * Math.sin(frame / 30)} 1020 520 Z`} fill="#5E7A4A" />
              <path d="M200 520 Q540 380 880 520 Z" fill="#6E8A56" opacity={0.7} />
              <text x={540} y={470} fill="#F5E9D2" fontFamily="Anton" fontSize={40} textAnchor="middle" opacity={0.8}>TOMBA DELL'IMPERATORE</text>
            </g> : null}
            <rect x={0} y={560} width={W} height={900} fill="#7A5E44" />
            {/* muri di terra battuta tra i corridoi */}
            {Array.from({length: 6}).map((_, r) => {
              const y = 600 + r * r * 22 + r * 40;
              return <rect key={r} x={0} y={y - 10} width={W} height={10 + r * 3} fill="#9A7A58" />;
            })}
            {Array.from({length: 6}).map((_, r) => {
              const s = 0.45 + r * 0.22, y = 640 + r * r * 22 + r * 50, n = Math.round(9 - r);
              const appear = interpolate(frame, [r * 5, r * 5 + 14], [0, 1], clamp);
              return <g key={r} opacity={appear} transform={`translate(0 ${(1 - appear) * 40})`}>
                {Array.from({length: n}).map((_, k) => {
                  const x = (k + 0.5) * (W / n) + (r % 2) * 20;
                  if (st === 4 && r >= 3 && k % 3 === 1) return <Horse key={k} x={x} y={y} s={s * 1.5} />;
                  return <Warrior key={k} x={x} y={y} s={s} i={k + r * 7} frame={frame} />;
                })}
              </g>;
            })}
            {/* (4) un carro con le ruote */}
            {st === 4 ? <g transform={`translate(540 ${1260}) scale(${sp(8)})`}>
              <rect x={-120} y={-90} width={240} height={60} fill={CLAY_SH} />
              {[-90, 90].map((x) => <g key={x} transform={`translate(${x} -30)`}><circle r={60} fill="none" stroke="#6A4A30" strokeWidth={12} />{Array.from({length: 8}).map((_, k) => <line key={k} x1={0} y1={0} x2={Math.cos(k * 0.785) * 60} y2={Math.sin(k * 0.785) * 60} stroke="#6A4A30" strokeWidth={5} />)}</g>)}
            </g> : null}
            {/* archeologi con pennelli e polvere */}
            {[180, 900].map((x, i) => (
              <g key={i} transform={`translate(${x} 1380) scale(1.6)`}>
                <rect x={-12} y={-60} width={24} height={36} rx={8} fill="#E8E0CC" />
                <circle cx={0} cy={-72} r={11} fill="#D8A878" />
                <path d="M-18 -78 Q0 -96 18 -78 Z" fill="#F0E6C8" />
                <line x1={10} y1={-50} x2={30 + 6 * Math.sin(frame / 3 + i)} y2={-70} stroke="#D8A878" strokeWidth={6} strokeLinecap="round" />
              </g>
            ))}
          </svg>
        ) : null}
        {/* (5) i volti, tutti diversi */}
        {st === 5 ? (
          <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            {Array.from({length: 6}).map((_, k) => {
              const x = 180 + (k % 3) * 360, y = 760 + Math.floor(k / 3) * 460, s = sp(k * 5);
              return <g key={k} transform={`translate(${x} ${y}) scale(${2.6 * s})`}>
                <circle r={86} fill="#6E5440" opacity={0.5} />
                <ellipse cx={0} cy={8} rx={48} ry={60} fill={CLAY_HI} />
                {k % 3 === 0 ? <circle cx={26} cy={-50} r={22} fill={CLAY_SH} /> : k % 3 === 1 ? <rect x={-40} y={-66} width={80} height={26} rx={10} fill={CLAY_SH} /> : <path d="M-48 -30 Q0 -90 48 -30 Z" fill={CLAY_SH} />}
                <path d={`M-28 ${-6 + (k % 2) * 4} q10 -6 20 0 M8 ${-6 + (k % 2) * 4} q10 -6 20 0`} stroke="#5A3A22" strokeWidth={4} fill="none" />
                <circle cx={-18} cy={4} r={4} fill="#3A2A1E" /><circle cx={18} cy={4} r={4} fill="#3A2A1E" />
                <path d={`M0 6 l${-6 + k} 18 h12`} stroke={CLAY_SH} strokeWidth={3} fill="none" />
                {k % 4 === 1 ? <path d="M-20 34 q20 -12 40 0" stroke="#5A3A22" strokeWidth={6} fill="none" /> : k % 4 === 2 ? <path d="M-10 44 l10 22 l10 -22 Z" fill="#5A3A22" /> : k % 4 === 3 ? <path d="M-22 30 q22 14 44 0 q-22 30 -44 0" fill="#5A3A22" /> : <path d="M-12 38 q12 6 24 0" stroke="#5A3A22" strokeWidth={3} fill="none" />}
              </g>;
            })}
          </svg>
        ) : null}
        {/* (6) il soldato dipinto che perde i colori */}
        {st === 6 ? (() => {
          const flake = interpolate(frame, [dur * 0.4, dur * 0.85], [0, 1], clamp);
          return <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            <g opacity={1}><Warrior x={540} y={1320} s={5.4} i={1} frame={frame} /></g>
            <g opacity={1 - flake}><Warrior x={540} y={1320} s={5.4} i={1} frame={frame} paint={1} /></g>
            {flake > 0 ? Array.from({length: 40}).map((_, k) => {
              const a = Math.min(1, flake * 1.4 - rndH(k, 2) * 0.4);
              if (a <= 0) return null;
              return <rect key={k} x={420 + 240 * rndH(k, 3) + 40 * Math.sin(k + frame / 6) * a} y={620 + 500 * rndH(k, 4) + 500 * a * a} width={14} height={10}
                fill={['#2E7D5A', '#8A2A2A', '#3A3A6A', '#EEC29A'][k % 4]} transform={`rotate(${a * 300 + k * 20} ${430 + 240 * rndH(k, 3)} ${640 + 500 * rndH(k, 4)})`} opacity={1 - a * 0.7} />;
            }) : null}
          </svg>;
        })() : null}
        {/* (7) il tumulo mai aperto e i fiumi di mercurio */}
        {st === 7 ? (
          <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
            {Array.from({length: 40}).map((_, k) => <circle key={k} cx={(k * 137) % 1080} cy={(k * 71) % 700} r={2} fill="#FFF" opacity={0.3 + 0.5 * Math.abs(Math.sin(frame / 20 + k))} />)}
            <path d="M-40 870 Q540 420 1120 870 Z" fill="#3E5A34" />
            <path d="M120 870 Q540 560 960 870 Z" fill="#4E6A3E" opacity={0.8} />
            {/* sezione: la camera sepolta */}
            <g opacity={interpolate(frame, [dur * 0.35, dur * 0.6], [0, 1], clamp)}>
              <rect x={200} y={960} width={680} height={320} rx={20} fill="#1A120C" stroke="#6A4A30" strokeWidth={8} />
              {[0, 1, 2].map((i) => (
                <path key={i} d={`M220 ${1020 + i * 90} ${Array.from({length: 8}).map((_, k) => `Q ${260 + k * 80} ${1000 + i * 90 + 20 * Math.sin(frame / 8 + k + i)} ${300 + k * 80} ${1020 + i * 90}`).join(' ')}`}
                  stroke="#D8E4F0" strokeWidth={14} fill="none" opacity={0.85} />
              ))}
              <rect x={490} y={1100} width={100} height={60} fill="#5A3A22" />
            </g>
            <text x={540} y={760} fill="#F5E9D2" fontFamily="Anton" fontSize={200} textAnchor="middle" opacity={sp(6) * (0.7 + 0.3 * Math.sin(frame / 8))}>?</text>
          </svg>
        ) : null}
        {/* polvere nell'aria */}
        {Array.from({length: 30}).map((_, i) => {
          const a = ((frame / 200 + rndH(i, 7)) % 1);
          return <div key={i} style={{position: 'absolute', left: 1080 * rndH(i, 8) + 30 * Math.sin(frame / 25 + i), top: 1400 - 1100 * a, width: 7, height: 7, borderRadius: 4, background: '#F3D9A4', opacity: 0.4 * Math.sin(a * Math.PI)}} />;
        })}
      </AbsoluteFill>
      <Head title={seg.title} sub={seg.sub} color={theme.gold} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ LA TERRA ROTONDA NEL MEDIOEVO (15/12)
// stage: 0 il mito: Terra piatta con il mare che cade dal bordo, timbro FALSO · 1 il libro "De sphaera" (1230) che si apre
// con la sfera disegnata che gira · 2 la prova della nave: sparisce prima lo scafo, poi l'albero · 3 la mano del re col globo
// e la croce · 4 il libro del 1828 che esce dal torchio · 5 la rotta: il Giappone di Colombo (vicino) contro quello vero (lontano).
export const SphereScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = Math.max(0, Math.min(5, seg.stage ?? 1));
  const sp = (d = 0, cfg: any = {damping: 13, stiffness: 120}) => spring({frame: frame - d, fps, config: cfg});
  const bg = ['radial-gradient(circle at 50% 45%, #1E3A5A, #070B14 75%)', 'radial-gradient(circle at 50% 40%, #5A3A22, #1A100A 75%)',
    'linear-gradient(#F2C98A 0%, #E8A86A 40%, #3E6E8E 41%, #1E3E5E 100%)', 'radial-gradient(circle at 50% 40%, #6A1A2A, #1A060A 75%)',
    'radial-gradient(circle at 50% 40%, #4A4036, #14100C 75%)', 'radial-gradient(circle at 50% 45%, #1E3A5A, #070B14 75%)'][st];
  const globe = (cx: number, cy: number, r: number, ink: string, fill: string) => (
    <g>
      <circle cx={cx} cy={cy} r={r} fill={fill} stroke={ink} strokeWidth={6} />
      {[-0.6, -0.3, 0, 0.3, 0.6].map((k) => <ellipse key={k} cx={cx} cy={cy + k * r} rx={r * Math.sqrt(1 - k * k)} ry={r * 0.12 * Math.sqrt(1 - k * k)} fill="none" stroke={ink} strokeWidth={3} opacity={0.7} />)}
      {[0, 1, 2, 3].map((k) => {
        const a = ((frame / 60 + k / 4) % 1) * Math.PI;
        return <ellipse key={k} cx={cx} cy={cy} rx={Math.abs(Math.cos(a)) * r} ry={r} fill="none" stroke={ink} strokeWidth={3} opacity={0.7} />;
      })}
    </g>
  );
  return (
    <AbsoluteFill style={{background: bg, overflow: 'hidden'}}>
      {/* stelle o polvere */}
      {Array.from({length: 36}).map((_, i) => (
        <div key={i} style={{position: 'absolute', left: (i * 137) % 1080, top: 200 + ((i * 251) % 1200) + 10 * Math.sin(frame / 30 + i), width: 5, height: 5, borderRadius: 3,
          background: '#FFF3D0', opacity: (st === 2 ? 0 : 0.25) + 0.25 * Math.abs(Math.sin(frame / 18 + i))}} />
      ))}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
        {st === 0 ? (() => {
          const tilt = 0.35;
          return <g>
            <ellipse cx={540} cy={820} rx={420} ry={420 * tilt} fill="#2E6A9A" />
            <ellipse cx={540} cy={800} rx={330} ry={330 * tilt} fill="#6E9A5A" />
            <ellipse cx={500} cy={790} rx={120} ry={30} fill="#8AAA6A" />
            {/* il mare che cade dal bordo */}
            {Array.from({length: 16}).map((_, k) => {
              const a = (k / 16) * Math.PI;
              const x = 540 + Math.cos(a) * 420, y = 820 + Math.sin(a) * 420 * tilt;
              const fl = ((frame + k * 5) % 30) / 30;
              return <line key={k} x1={x} y1={y} x2={x} y2={y + 80 + 260 * fl} stroke="#7FB8E0" strokeWidth={10} opacity={0.8 - fl * 0.6} />;
            })}
            <ellipse cx={540} cy={820} rx={420} ry={420 * tilt} fill="none" stroke="#BFE0F5" strokeWidth={6} />
            {/* nave sul bordo */}
            <g transform={`translate(${880 + 10 * Math.sin(frame / 10)} ${830}) rotate(${12 + 6 * Math.sin(frame / 8)})`}>
              <path d="M-40 0 h80 l-14 22 h-52 Z" fill="#6A4A2A" /><line x1={0} y1={0} x2={0} y2={-70} stroke="#4A3A2A" strokeWidth={5} /><path d="M2 -66 l34 24 l-34 18 Z" fill="#F0E6C8" />
            </g>
            <g transform={`translate(540 860) rotate(-12) scale(${sp(dur * 0.45, {damping: 8, stiffness: 200}) * 1})`} opacity={sp(dur * 0.45)}>
              <rect x={-250} y={-80} width={500} height={160} rx={20} fill="none" stroke="#E0302A" strokeWidth={16} />
              <text x={0} y={50} fill="#E0302A" fontFamily="Anton" fontSize={140} textAnchor="middle">FALSO</text>
            </g>
          </g>;
        })() : null}
        {st === 1 ? (() => {
          const open = sp(4, {damping: 16, stiffness: 70});
          return <g>
            {/* candela */}
            <rect x={880} y={1000} width={40} height={140} fill="#EFE6CF" />
            <path d={`M900 ${985 - 6 * Math.sin(frame / 3)} q-14 -26 0 -50 q14 24 0 50`} fill="#FFC24A" />
            <circle cx={900} cy={960} r={120} fill="#FFC24A" opacity={0.12 + 0.04 * Math.sin(frame / 4)} />
            {/* libro aperto */}
            <g transform={`translate(520 820)`}>
              <path d="M-400 -300 Q-200 -330 0 -290 L0 330 Q-200 290 -400 320 Z" fill="#EADBB8" stroke="#8A6A3A" strokeWidth={6} />
              <g transform={`scale(${open} 1)`}>
                <path d="M0 -290 Q200 -330 400 -300 L400 320 Q200 290 0 330 Z" fill="#F2E6C8" stroke="#8A6A3A" strokeWidth={6} />
              </g>
              <text x={-200} y={-200} fill="#7A2A1A" fontFamily="Georgia, serif" fontStyle="italic" fontSize={52} textAnchor="middle">De sphaera</text>
              <text x={-200} y={-140} fill="#5A4A3A" fontFamily="Georgia, serif" fontSize={32} textAnchor="middle">Parigi, circa 1230</text>
              {Array.from({length: 9}).map((_, k) => <line key={k} x1={-360} x2={-360 + 320 * interpolate(frame, [10 + k * 4, 22 + k * 4], [0, 1], clamp)} y1={-80 + k * 40} y2={-80 + k * 40} stroke="#6A5A4A" strokeWidth={4} opacity={0.6} />)}
              <g opacity={open}>{globe(200, 0, 150, '#7A2A1A', '#E6D3A6')}</g>
              <text x={200} y={230} fill="#7A2A1A" fontFamily="Georgia, serif" fontStyle="italic" fontSize={40} textAnchor="middle" opacity={open}>terra rotunda</text>
            </g>
          </g>;
        })() : null}
        {st === 2 ? (() => {
          const go = interpolate(frame, [0, dur * 0.9], [0, 1], clamp);
          const R = 2400, cx = 540, cy = 980 + R;
          const ang = -0.12 + 0.36 * go;
          const sx = cx + Math.sin(ang) * R, sy = cy - Math.cos(ang) * R;
          return <g>
            <circle cx={880} cy={420} r={90} fill="#FFF0C8" opacity={0.9} />
            {Array.from({length: 4}).map((_, i) => <ellipse key={i} cx={((frame * (0.6 + i * 0.2) + i * 300) % 1400) - 200} cy={300 + i * 90} rx={150} ry={26} fill="#FFFFFF" opacity={0.35} />)}
            <g transform={`translate(${660 + 120 * go} ${930 + 360 * go * go}) scale(${1 - 0.35 * go}) rotate(${4 * go})`}>
              <path d="M-90 -10 h180 l-30 50 h-120 Z" fill="#6A4A2A" />
              <line x1={0} y1={-10} x2={0} y2={-260} stroke="#4A3A2A" strokeWidth={10} />
              <path d="M6 -250 q100 70 0 160 Z" fill="#F0E6C8" /><path d="M-6 -240 q-80 60 0 140 Z" fill="#E8DAB8" />
              <path d="M0 -260 l40 12 l-40 12 Z" fill="#C8262C" />
            </g>
            {/* la curva del mare copre lo scafo */}
            <path d={`M-200 1920 L-200 ${cy - Math.sqrt(R * R - 740 * 740)} A ${R} ${R} 0 0 1 1280 ${cy - Math.sqrt(R * R - 740 * 740)} L1280 1920 Z`} fill="#2E5E80" />
            {Array.from({length: 10}).map((_, i) => <path key={i} d={`M${(i * 130 + frame * 2) % 1200 - 60} ${1040 + (i % 3) * 60} q20 -12 40 0`} stroke="#9FD3EA" strokeWidth={4} fill="none" />)}
            {/* chi guarda dalla riva */}
            <g transform="translate(160 1240) scale(2)">
              <rect x={-12} y={-60} width={24} height={40} rx={8} fill="#5A3A6A" /><circle cx={0} cy={-72} r={11} fill="#E0B48A" />
              <line x1={8} y1={-52} x2={30} y2={-74} stroke="#E0B48A" strokeWidth={6} strokeLinecap="round" />
              <line x1={-6} y1={-20} x2={-8} y2={0} stroke="#2A2A2A" strokeWidth={7} /><line x1={6} y1={-20} x2={8} y2={0} stroke="#2A2A2A" strokeWidth={7} />
            </g>
            <path d="M-20 1250 Q300 1210 520 1300 L520 1920 L-20 1920 Z" fill="#C9A86A" />
          </g>;
        })() : null}
        {st === 3 ? (() => {
          const up = sp(4, {damping: 14, stiffness: 80});
          return <g>
            {Array.from({length: 10}).map((_, k) => <polygon key={k} points={`540,700 ${540 + Math.cos(k * 0.628 + frame / 120) * 900},${700 + Math.sin(k * 0.628 + frame / 120) * 900} ${540 + Math.cos(k * 0.628 + 0.2 + frame / 120) * 900},${700 + Math.sin(k * 0.628 + 0.2 + frame / 120) * 900}`} fill="#FFD98A" opacity={0.08} />)}
            {/* tende di velluto */}
            <path d={`M0 200 Q${120 + 10 * Math.sin(frame / 20)} 700 60 1400 L0 1400 Z`} fill="#8A1A2A" /><path d={`M1080 200 Q${960 - 10 * Math.sin(frame / 20)} 700 1020 1400 L1080 1400 Z`} fill="#8A1A2A" />
            <g transform={`translate(540 ${760 + (1 - up) * 400})`}>
              {/* mano e manica */}
              <path d="M-160 420 Q-140 200 -60 150 L60 150 Q140 200 160 420 Z" fill="#5A1A6A" />
              <path d="M-90 170 Q0 120 90 170 Q80 220 -80 220 Z" fill="#E8C4A0" />
              {/* globo crucigero */}
              <circle cx={0} cy={0} r={150} fill="url(#gold)" />
              <path d="M-150 0 h300 M0 -150 v150" stroke="#8A5A12" strokeWidth={22} />
              {[[-60, 50], [60, 50], [0, -70]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={14} fill={['#C8262C', '#2E6ACF', '#2E9A5A'][i]} />)}
              <rect x={-14} y={-290} width={28} height={140} fill="#D8A83A" /><rect x={-60} y={-250} width={120} height={28} fill="#D8A83A" />
              {[0, 1, 2].map((i) => {
                const a = ((frame + i * 20) % 60) / 60;
                return <path key={i} d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4 Z" fill="#FFF" opacity={Math.sin(a * Math.PI)} transform={`translate(${[-90, 80, 20][i]} ${[-60, -20, 90][i]}) scale(${1 + a})`} />;
              })}
            </g>
            <defs><radialGradient id="gold" cx="35%" cy="30%"><stop offset="0" stopColor="#FFF0A8" /><stop offset="0.5" stopColor="#E0B040" /><stop offset="1" stopColor="#8A5A12" /></radialGradient></defs>
          </g>;
        })() : null}
        {st === 4 ? (() => {
          const press = Math.min(1, Math.abs(Math.sin(frame / 10)));
          const out = sp(dur * 0.35, {damping: 12, stiffness: 90});
          return <g>
            {/* torchio */}
            <rect x={300} y={360} width={40} height={700} fill="#5A3A22" /><rect x={740} y={360} width={40} height={700} fill="#5A3A22" />
            <rect x={280} y={340} width={520} height={50} fill="#6A4A2A" />
            <rect x={380} y={420 + 120 * press * (1 - out)} width={320} height={60} fill="#7A5A3A" />
            <line x1={540} y1={390} x2={540} y2={420 + 120 * press * (1 - out)} stroke="#3A2A1A" strokeWidth={16} />
            <rect x={340} y={1000} width={400} height={50} fill="#6A4A2A" />
            {/* il libro che esce */}
            <g transform={`translate(${540 + out * 0} ${980 - out * 260}) rotate(${-6 * out}) scale(${0.6 + 0.6 * out})`}>
              <rect x={-170} y={-230} width={340} height={460} rx={10} fill="#2A3A6A" stroke="#C9A64A" strokeWidth={8} />
              <text x={0} y={-120} fill="#E8D49A" fontFamily="Georgia, serif" fontSize={36} textAnchor="middle">THE LIFE</text>
              <text x={0} y={-75} fill="#E8D49A" fontFamily="Georgia, serif" fontSize={30} textAnchor="middle">AND VOYAGES OF</text>
              <text x={0} y={-15} fill="#E8D49A" fontFamily="Georgia, serif" fontSize={40} textAnchor="middle">COLUMBUS</text>
              <text x={0} y={60} fill="#E8D49A" fontFamily="Georgia, serif" fontStyle="italic" fontSize={30} textAnchor="middle">W. Irving</text>
              <text x={0} y={180} fill="#E8D49A" fontFamily="Anton" fontSize={64} textAnchor="middle">1828</text>
            </g>
            {/* fogli che volano */}
            {Array.from({length: 8}).map((_, k) => {
              const a = ((frame / 50 + k / 8) % 1);
              return <rect key={k} x={200 + 700 * rndH(k, 5) + 60 * Math.sin(frame / 15 + k)} y={1300 - 1000 * a} width={60} height={80} fill="#F2E6C8" opacity={0.5 * Math.sin(a * Math.PI)} transform={`rotate(${a * 200 + k * 40} ${230 + 700 * rndH(k, 5)} ${1300 - 1000 * a})`} />;
            })}
          </g>;
        })() : null}
        {st === 5 ? (() => {
          const short = interpolate(frame, [dur * 0.1, dur * 0.4], [0, 1], clamp), long = interpolate(frame, [dur * 0.45, dur * 0.9], [0, 1], clamp);
          const y = 860, x0 = 140, xs = 140 + 300, xl = 140 + 820;
          return <g transform="translate(540 900) scale(1.12 1.6) translate(-540 -900)">
            <rect x={60} y={700} width={960} height={340} rx={30} fill="#1E4E7A" opacity={0.8} />
            {Array.from({length: 12}).map((_, i) => <path key={i} d={`M${(i * 90 + frame * 1.5) % 980 + 60} ${740 + (i % 4) * 80} q15 -10 30 0`} stroke="#7FB8E0" strokeWidth={4} fill="none" />)}
            <path d="M60 720 Q120 760 100 860 Q90 960 60 1020 Z" fill="#7A9A5A" />
            <text x={110} y={690} fill="#F5E9D2" fontFamily="Anton" fontSize={42}>SPAGNA</text>
            {/* il Giappone di Colombo */}
            <line x1={x0} y1={y} x2={x0 + (xs - x0) * short} y2={y} stroke={theme.gold} strokeWidth={10} strokeDasharray="20 12" />
            <g opacity={short}><circle cx={xs} cy={y} r={20} fill={theme.gold} /><text x={xs} y={y - 40} fill={theme.gold} fontFamily="Anton" fontSize={40} textAnchor="middle">GIAPPONE DI COLOMBO</text></g>
            {/* il Giappone vero */}
            <line x1={x0} y1={y + 80} x2={x0 + (xl - x0) * long} y2={y + 80} stroke="#FF6A5A" strokeWidth={10} />
            <g opacity={long}><path d={`M${xl - 20} ${y + 60} q30 20 10 60 q30 -10 40 -50 Z`} fill="#9AAA6A" /><text x={xl - 40} y={y + 160} fill="#FF8A7A" fontFamily="Anton" fontSize={40} textAnchor="end">GIAPPONE VERO</text></g>
            <text x={540} y={y + 260} fill="#F5E9D2" fontFamily="Anton" fontSize={70} textAnchor="middle" opacity={long}>× 4</text>
            {/* la nave */}
            <g transform={`translate(${x0 + (xs - x0) * short + (xl - xs) * long * 0.5} ${y - 30 + 6 * Math.sin(frame / 6)}) scale(0.9)`}>
              <path d="M-40 0 h80 l-14 22 h-52 Z" fill="#6A4A2A" /><line x1={0} y1={0} x2={0} y2={-70} stroke="#4A3A2A" strokeWidth={5} /><path d="M2 -66 q40 30 0 60 Z" fill="#F0E6C8" />
              <path d="M0 -70 l18 6 l-18 6 Z" fill="#C8262C" />
            </g>
          </g>;
        })() : null}
      </svg>
      <Head title={seg.title} sub={seg.sub} color={theme.gold} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ DAL MEDICO NELL'ANTICO EGITTO (15/12)
// stage: 1 papiro che si srotola per quasi 5 metri con le colonne di geroglifici · 2 visita: il medico ascolta il polso
// (cerchi che pulsano), occhio/naso/mano che si accendono · 3 i tre verdetti in tre cartigli che si accendono uno alla volta ·
// 4 ferita cucita, vasetto di miele che cola, api · 5 il cervello descritto per la prima volta, disegnato sul papiro.
const PAPY = '#E6D2A0', PAPY_SH = '#C9AE74', INK = '#3A2A1A';
const Glyphs: React.FC<{x: number; y: number; n: number; seed: number; o?: number}> = ({x, y, n, seed, o = 1}) => (
  <g opacity={o}>
    {Array.from({length: n}).map((_, k) => {
      const t = Math.floor(rndH(k, seed) * 5), yy = y + k * 46;
      return t === 0 ? <path key={k} d={`M${x - 14} ${yy + 10} q14 -22 28 0`} stroke={INK} strokeWidth={4} fill="none" />
        : t === 1 ? <circle key={k} cx={x} cy={yy} r={10} fill="none" stroke={INK} strokeWidth={4} />
        : t === 2 ? <path key={k} d={`M${x - 14} ${yy} h28 M${x} ${yy - 12} v24`} stroke={INK} strokeWidth={4} />
        : t === 3 ? <path key={k} d={`M${x - 16} ${yy + 8} l8 -16 l8 16 l8 -16 l8 16`} stroke={INK} strokeWidth={4} fill="none" />
        : <ellipse key={k} cx={x} cy={yy} rx={16} ry={7} fill={INK} />;
    })}
  </g>
);

export const PhysicianScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.max(1, (seg.end - seg.start) * fps);
  const st: number = Math.max(1, Math.min(5, seg.stage || 1));
  const sp = (d = 0, cfg: any = {damping: 13, stiffness: 120}) => spring({frame: frame - d, fps, config: cfg});
  const room = st === 2 || st === 4;
  return (
    <AbsoluteFill style={{background: room ? 'linear-gradient(#3A2414 0%, #8A5A2E 55%, #5A3A1E 100%)' : 'radial-gradient(circle at 50% 45%, #6A4A24, #1E120A 75%)', overflow: 'hidden'}}>
      {/* lame di luce e pulviscolo */}
      <div style={{position: 'absolute', left: 620, top: 0, width: 260, height: 1600, background: 'linear-gradient(rgba(255,220,150,0.25), rgba(255,220,150,0))', transform: 'skewX(-14deg)', opacity: 0.6 + 0.2 * Math.sin(frame / 25)}} />
      {Array.from({length: 26}).map((_, i) => {
        const a = ((frame / 260 + rndH(i, 9)) % 1);
        return <div key={i} style={{position: 'absolute', left: 560 + 380 * rndH(i, 4) + 30 * Math.sin(frame / 30 + i), top: 1300 - 1000 * a, width: 6, height: 6, borderRadius: 3, background: '#FFE6B0', opacity: 0.45 * Math.sin(a * Math.PI)}} />;
      })}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0}}>
        {room ? <g>
          {/* colonne con fasce di geroglifici e torce */}
          {[90, 990].map((x, i) => <g key={i}>
            <rect x={x - 60} y={200} width={120} height={1100} fill="#C9A46A" />
            {[0, 1, 2].map((b) => <rect key={b} x={x - 60} y={300 + b * 320} width={120} height={20} fill="#2E6A8A" />)}
            <Glyphs x={x} y={360} n={5} seed={i + 2} o={0.6} />
            <path d={`M${x + (i ? -80 : 80)} ${520 - 8 * Math.sin(frame / 3 + i)} q-14 -30 0 -60 q14 30 0 60`} fill="#FFB43A" />
            <circle cx={x + (i ? -80 : 80)} cy={500} r={80} fill="#FFB43A" opacity={0.12 + 0.05 * Math.sin(frame / 4 + i)} />
          </g>)}
          {/* letto del paziente */}
          <rect x={220} y={1010} width={640} height={36} rx={10} fill="#8A5A2E" />
          {[250, 830].map((x) => <path key={x} d={`M${x} 1046 l-10 120 h30 Z`} fill="#6A4220" />)}
          {/* paziente sdraiato */}
          <g transform={`translate(0 ${Math.sin(frame / 18) * 2})`}>
            <ellipse cx={330} cy={970} rx={50} ry={44} fill="#A8704A" />
            <rect x={370} y={940} width={420} height={70} rx={30} fill="#EFE6D0" />
          </g>
          {/* il medico, testa rasata e veste di lino */}
          <g transform="translate(560 1000)">
            <path d="M-60 0 L-40 -260 L40 -260 L60 0 Z" fill="#F2EBDA" />
            <rect x={-44} y={-270} width={88} height={30} fill="#D8B44A" />
            <ellipse cx={0} cy={-310} rx={40} ry={46} fill="#9A6A42" />
            <circle cx={14} cy={-316} r={5} fill="#1A1A1A" />
            <path d="M12 -318 l26 -4" stroke="#1A1A1A" strokeWidth={4} />
            <path d={st === 2 ? `M-30 -230 Q-140 -150 -200 -40` : `M30 -230 Q140 -160 ${110 + 10 * Math.sin(frame / 6)} -70`} stroke="#9A6A42" strokeWidth={22} fill="none" strokeLinecap="round" />
          </g>
        </g> : null}
        {/* (1) il papiro lungo */}
        {st === 1 ? (() => {
          const open = interpolate(frame, [0, dur * 0.7], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
          const w = 120 + 840 * open;
          return <g>
            <rect x={60} y={520} width={w} height={640} fill={PAPY} />
            {Array.from({length: 30}).map((_, k) => <line key={k} x1={60} x2={60 + w} y1={540 + k * 21} y2={540 + k * 21} stroke={PAPY_SH} strokeWidth={2} opacity={0.4} />)}
            {Array.from({length: 14}).map((_, c) => 90 + c * 64 < 60 + w - 30 ? <Glyphs key={c} x={100 + c * 64} y={570} n={12} seed={c + 1} o={0.85} /> : null)}
            <rect x={60 + w - 30} y={500} width={60} height={680} rx={30} fill={PAPY_SH} />
            {/* metro */}
            <g opacity={sp(dur * 0.6)}>
              <line x1={60} x2={60 + w} y1={1240} y2={1240} stroke={theme.gold} strokeWidth={6} />
              <line x1={60} x2={60} y1={1220} y2={1260} stroke={theme.gold} strokeWidth={6} /><line x1={60 + w} x2={60 + w} y1={1220} y2={1260} stroke={theme.gold} strokeWidth={6} />
              <text x={60 + w / 2} y={1320} fill={theme.gold} fontFamily="Anton" fontSize={64} textAnchor="middle">{seg.sub || 'QUASI 5 METRI'}</text>
            </g>
          </g>;
        })() : null}
        {/* (2) la visita: polso che pulsa e i sensi */}
        {st === 2 ? <g>
          {[0, 1, 2].map((i) => {
            const a = ((frame + i * 10) % 30) / 30;
            return <circle key={i} cx={360} cy={960} r={20 + 90 * a} fill="none" stroke="#FF6A5A" strokeWidth={6} opacity={1 - a} />;
          })}
          {['GUARDA', 'TOCCA', 'ANNUSA', 'POLSO'].map((t, i) => {
            const s = sp(dur * 0.12 + i * dur * 0.18);
            return <g key={t} transform={`translate(${200 + i * 228} 640) scale(${s})`}>
              <circle r={86} fill="rgba(20,12,6,0.8)" stroke={theme.gold} strokeWidth={6} />
              {i === 0 ? <><ellipse rx={44} ry={22} fill="none" stroke="#FFF" strokeWidth={6} /><circle r={12} fill="#FFF" /></>
                : i === 1 ? <path d="M-20 30 v-50 m14 50 v-60 m14 60 v-55 m14 55 v-40" stroke="#FFF" strokeWidth={10} strokeLinecap="round" />
                : i === 2 ? <path d="M0 -40 q-14 40 -24 50 q24 10 48 0 q-10 -10 -24 -50" stroke="#FFF" strokeWidth={6} fill="none" />
                : <path d="M-50 0 h24 l10 -30 l14 60 l10 -30 h42" stroke="#FF6A5A" strokeWidth={8} fill="none" />}
              <text y={130} fill="#F5E9D2" fontFamily="Anton" fontSize={36} textAnchor="middle">{t}</text>
            </g>;
          })}
        </g> : null}
        {/* (3) i tre verdetti */}
        {st === 3 ? ['LO CURO', 'LOTTERÒ', 'NON SI CURA'].map((t, i) => {
          const on = frame > dur * (0.15 + i * 0.25);
          const s = sp(dur * (0.15 + i * 0.25));
          return <g key={t} transform={`translate(540 ${560 + i * 260}) scale(${0.85 + 0.15 * s})`}>
            <rect x={-360} y={-95} width={720} height={190} rx={95} fill={on ? (i === 2 ? '#8A2A1A' : i === 1 ? '#8A6A1A' : '#2A6A3A') : '#3A2A1A'} stroke={on ? theme.gold : '#6A5A3A'} strokeWidth={10} />
            <rect x={-330} y={-70} width={660} height={140} rx={70} fill="none" stroke={on ? '#FFE6A0' : '#5A4A2A'} strokeWidth={3} />
            <text y={28} fill={on ? '#FFF3D0' : '#8A7A5A'} fontFamily="Anton" fontSize={84} textAnchor="middle">{t}</text>
          </g>;
        }) : null}
        {/* (4) punti e miele */}
        {st === 4 ? (() => {
          const pour = interpolate(frame, [dur * 0.3, dur * 0.8], [0, 1], clamp);
          return <g>
            <g transform="translate(560 860)">
              <ellipse rx={200} ry={70} fill="#C98A5A" />
              <path d="M-140 0 Q0 -20 140 0" stroke="#7A1A1A" strokeWidth={10} fill="none" />
              {Array.from({length: 7}).map((_, k) => <path key={k} d={`M${-120 + k * 40} -24 l0 40`} stroke="#2A1A0A" strokeWidth={6} opacity={interpolate(frame, [k * 4, k * 4 + 6], [0, 1], clamp)} />)}
              <ellipse rx={150 * pour} ry={30 * pour} fill="#F2B23A" opacity={0.85} />
            </g>
            <g transform={`translate(760 ${540 - 40 * pour}) rotate(${-50 * pour})`}>
              <path d="M-60 -80 h120 l-14 160 h-92 Z" fill="#D8C8A0" stroke="#8A6A3A" strokeWidth={6} />
              <rect x={-60} y={-40} width={120} height={30} fill="#2E6A8A" />
            </g>
            {pour > 0.05 ? <path d={`M${700 - 60 * pour} ${560} Q${640} 700 ${600} ${860}`} stroke="#F2B23A" strokeWidth={18} fill="none" opacity={0.9} /> : null}
            {[0, 1, 2].map((i) => {
              const a = frame / 20 + i * 2;
              return <g key={i} transform={`translate(${620 + Math.cos(a) * 180} ${600 + Math.sin(a * 1.3) * 90})`}>
                <ellipse rx={14} ry={10} fill="#F2B23A" /><path d="M-6 -6 v12 M2 -8 v16" stroke="#1A1A1A" strokeWidth={3} />
                <ellipse cx={-4} cy={-12} rx={8} ry={5} fill="#FFF" opacity={0.7} />
              </g>;
            })}
          </g>;
        })() : null}
        {/* (5) il cervello sul papiro */}
        {st === 5 ? (() => {
          const draw = interpolate(frame, [0, dur * 0.6], [0, 1], clamp);
          return <g>
            <rect x={110} y={460} width={860} height={760} fill={PAPY} />
            <Glyphs x={170} y={520} n={14} seed={11} o={0.7} /><Glyphs x={910} y={520} n={14} seed={13} o={0.7} />
            <g transform="translate(540 840)">
              <path d="M-230 40 C-260 -120 -120 -220 0 -200 C140 -220 260 -120 230 40 C200 160 -200 160 -230 40 Z" fill="#E8A0A0" opacity={0.85 * draw} stroke={INK} strokeWidth={8} strokeDasharray="2000" strokeDashoffset={2000 * (1 - draw)} />
              {Array.from({length: 9}).map((_, k) => <path key={k} d={`M${-190 + k * 46} ${-120 + (k % 2) * 30} q30 40 0 80 q-30 40 0 80`} stroke="#B05A5A" strokeWidth={6} fill="none" opacity={draw} />)}
              <circle r={240 + 20 * Math.sin(frame / 5)} fill="none" stroke={theme.gold} strokeWidth={6} opacity={0.4 * draw} />
            </g>
          </g>;
        })() : null}
      </svg>
      <Head title={seg.title} sub={st === 1 ? '' : seg.sub} color={theme.gold} />
    </AbsoluteFill>
  );
};

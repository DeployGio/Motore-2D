import React from 'react';
import {
  AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import type {Segment, Theme} from './Short';
import {PhotoCard} from './MapScene';

const W = 1080;

// Sfondo vivo (14/12, Gio: "animazioni più dettagliate"): luce che si muove, griglia da carta nautica che ruota piano,
// raggi di luce, polvere che fluttua, vignetta. Lo usano titolo, contatore, telegramma, linea del tempo, confronto, pergamena.
const Backdrop: React.FC<{theme: Theme}> = ({theme}) => {
  const frame = useCurrentFrame();
  const x = 50 + 12 * Math.sin(frame / 50);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at ${x}% 30%, ${theme.gold}2E 0%, ${theme.bg} 58%), ${theme.bg}`}} />
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0, opacity: 0.09}}>
        <g transform={`rotate(${frame * 0.04} 540 760)`} stroke={theme.ink} fill="none">
          {[160, 300, 440, 580, 720].map((r) => <circle key={r} cx={540} cy={760} r={r} strokeWidth={2} />)}
          {Array.from({length: 16}).map((_, i) => {
            const a = (i * 22.5 * Math.PI) / 180;
            return <line key={i} x1={540} y1={760} x2={540 + 900 * Math.cos(a)} y2={760 + 900 * Math.sin(a)} strokeWidth={i % 4 === 0 ? 3 : 1} />;
          })}
        </g>
      </svg>
      {[-1, 0, 1].map((k) => (
        <div key={k} style={{position: 'absolute', left: 380 + k * 260 + 40 * Math.sin(frame / 40 + k), top: -200, width: 260, height: 1500,
          background: `linear-gradient(${theme.gold}22, ${theme.gold}00)`, transform: `rotate(${k * 14 + 3 * Math.sin(frame / 60)}deg)`, transformOrigin: '50% 0'}} />
      ))}
      {Array.from({length: 34}).map((_, i) => {
        const px = (i * 157 + 20 * Math.sin(frame / 30 + i)) % W, py = 1500 - ((i * 263 + frame * (0.6 + (i % 4) * 0.35)) % 1600);
        const sz = 3 + (i % 4) * 2;
        return <div key={i} style={{position: 'absolute', left: px, top: py, width: sz, height: sz, borderRadius: sz, background: theme.gold,
          opacity: 0.1 + 0.25 * Math.abs(Math.sin(frame / 10 + i))}} />;
      })}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.5) 100%)'}} />
    </AbsoluteFill>
  );
};

// scintille che esplodono da un punto (titoli e contatori quando arrivano)
const Burst: React.FC<{x: number; y: number; at: number; color: string; n?: number}> = ({x, y, at, color, n = 18}) => {
  const frame = useCurrentFrame();
  const t = frame - at;
  if (t < 0 || t > 28) return null;
  const p = t / 28;
  return (
    <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
      {Array.from({length: n}).map((_, i) => {
        const a = (i / n) * Math.PI * 2 + i;
        const d = (120 + (i % 5) * 50) * Easing.out(Easing.cubic)(p);
        return <circle key={i} cx={x + Math.cos(a) * d * 1.6} cy={y + Math.sin(a) * d} r={(6 - 5 * p) + (i % 3)} fill={color} opacity={1 - p} />;
      })}
    </svg>
  );
};

// Immagine d'epoca: effetto documentario (zoom e spostamento lenti) oppure cartolina che salta fuori.
export const PhotoScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const p = interpolate(frame, [0, dur], [0, 1], {extrapolateRight: 'clamp'});
  const src = staticFile(seg.src);
  if (seg.variant === 'card') {
    const pop = spring({frame: frame - 4, fps, config: {damping: 12, stiffness: 120}});
    return (
      <AbsoluteFill>
        <Img src={src} style={{position: 'absolute', width: '120%', height: '120%', left: `${-10 - 6 * p}%`, top: '-10%', objectFit: 'cover', filter: 'blur(30px) brightness(0.45)'}} />
        <PhotoCard src={seg.src} caption={seg.caption} p={pop} top={260} width={900} />
      </AbsoluteFill>
    );
  }
  if (seg.variant === 'panorama') return <PanoramaPhoto seg={seg} theme={theme} p={p} />;
  const zoomIn = (seg.seed ?? 0) % 2 === 0;
  const scale = zoomIn ? 1 + 0.14 * p : 1.14 - 0.14 * p;
  const pan = ((seg.seed ?? 0) % 3 - 1) * 40 * p;
  const capP = interpolate(frame, [6, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Img src={src} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(36px) brightness(0.5)', transform: 'scale(1.2)'}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translateY(-180px)`}}>
        <Img src={src} style={{width: W + 40, maxHeight: 1250, objectFit: 'contain', transform: `scale(${scale}) translateX(${pan}px)`, boxShadow: '0 30px 60px rgba(0,0,0,0.6)'}} />
      </AbsoluteFill>
      {seg.caption ? (
        <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', opacity: capP, transform: `translateY(${(1 - capP) * 20}px)`}}>
          <span style={{background: theme.bg + 'DD', color: theme.gold, fontSize: 48, fontWeight: 800, padding: '10px 26px', borderRadius: 16, letterSpacing: 1}}>{seg.caption}</span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// Immagine molto larga (papiro, battaglia, panorama): a tutta altezza, scorre lentamente da un lato all'altro
// come una telecamera da documentario, con bordi sfumati. Così non resta una striscia minuscola.
const PanoramaPhoto: React.FC<{seg: Segment; theme: Theme; p: number}> = ({seg, theme, p}) => {
  const frame = useCurrentFrame();
  const src = staticFile(seg.src);
  const H = 980, TOP = 170;
  const w = Math.max(W, H * (seg.aspect ?? 2));
  const travel = Math.min(w - W, 1400); // non correre troppo su immagini lunghissime
  const ease = Easing.inOut(Easing.sin)(p);
  const ltr = (seg.seed ?? 0) % 2 === 0;
  const startX = ltr ? 0 : -travel;
  const x = startX + (ltr ? -travel : travel) * ease;
  const centerShift = -(w - W - travel) / 2; // se l'immagine è più lunga del percorso, resta centrata
  const capP = interpolate(frame, [6, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const fade = 'linear-gradient(to right, transparent 0, #000 9%, #000 91%, transparent 100%)';
  return (
    <AbsoluteFill>
      <Img src={src} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.4)', transform: 'scale(1.25)'}} />
      <div style={{position: 'absolute', top: TOP, left: 0, width: W, height: H, overflow: 'hidden',
        WebkitMaskImage: fade, maskImage: fade}}>
        <Img src={src} style={{position: 'absolute', top: 0, left: centerShift + x, height: H, width: w,
          transform: `scale(${1.04 + 0.04 * p})`, transformOrigin: '50% 50%'}} />
      </div>
      <div style={{position: 'absolute', top: TOP - 6, left: 0, width: W, height: 6, background: theme.gold, opacity: 0.8}} />
      <div style={{position: 'absolute', top: TOP + H, left: 0, width: W, height: 6, background: theme.gold, opacity: 0.8}} />
      {seg.caption ? (
        <div style={{position: 'absolute', top: TOP + 40, width: '100%', textAlign: 'center', opacity: capP, transform: `translateY(${(1 - capP) * 20}px)`}}>
          <span style={{background: theme.bg + 'DD', color: theme.gold, fontSize: 48, fontWeight: 800, padding: '10px 26px', borderRadius: 16, letterSpacing: 1}}>{seg.caption}</span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// Quadrante per i contatori di tempo/misure (anni, minuti, km...): un anello che si riempie con tacche,
// al posto degli "omini" che servono solo per persone, animali o oggetti.
const Dial: React.FC<{theme: Theme; p: number}> = ({theme, p}) => {
  const frame = useCurrentFrame();
  const cx = W / 2, cy = 880, r = 200;
  const circ = 2 * Math.PI * r;
  const ang = -90 + 360 * p;
  const hx = cx + (r - 40) * Math.cos(ang * Math.PI / 180), hy = cy + (r - 40) * Math.sin(ang * Math.PI / 180);
  return (
    <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
      <circle cx={cx} cy={cy} r={r + 40} fill={theme.gold} opacity={0.06 + 0.03 * Math.sin(frame / 6)} />
      {Array.from({length: 60}, (_, i) => {
        const a = (i * 6 - 90) * Math.PI / 180;
        const big = i % 5 === 0;
        const on = i / 60 <= p;
        const r0 = r + 18, r1 = r + (big ? 44 : 30);
        return <line key={i} x1={cx + r0 * Math.cos(a)} y1={cy + r0 * Math.sin(a)} x2={cx + r1 * Math.cos(a)} y2={cy + r1 * Math.sin(a)}
          stroke={on ? theme.gold : theme.ink} strokeOpacity={on ? 1 : 0.25} strokeWidth={big ? 6 : 3} strokeLinecap="round" />;
      })}
      <circle cx={cx} cy={cy} r={r} fill="none" stroke={theme.ink} strokeOpacity={0.15} strokeWidth={22} />
      <circle cx={cx} cy={cy} r={r} fill="none" stroke={theme.gold} strokeWidth={22} strokeLinecap="round"
        strokeDasharray={`${circ * p} ${circ}`} transform={`rotate(-90 ${cx} ${cy})`} />
      <line x1={cx} y1={cy} x2={hx} y2={hy} stroke={theme.ink} strokeWidth={10} strokeLinecap="round" />
      <circle cx={cx} cy={cy} r={16} fill={theme.gold} stroke={theme.bg} strokeWidth={5} />
    </svg>
  );
};

// Clip video (stock o animazione pre-renderizzata), riempie il 9:16.
export const VideoScene: React.FC<{seg: Segment}> = ({seg}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill>
      <OffthreadVideo src={staticFile(seg.src)} muted startFrom={Math.round((seg.offset ?? 0) * fps)}
        style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </AbsoluteFill>
  );
};

// cornice del titolo: due filetti d'oro che si allungano con un rombo al centro, angoli che si chiudono, lama di luce
const TitleOrnament: React.FC<{theme: Theme; top: number; h: number}> = ({theme, top, h}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - 2, fps, config: {damping: 18, stiffness: 90}});
  const y0 = top - 70, y1 = top + h + 40;
  const half = 430 * s;
  const sweep = ((frame * 14) % 1800) - 400;
  return (
    <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
      {[y0, y1].map((y, k) => (
        <g key={k} opacity={s}>
          <line x1={W / 2 - half} y1={y} x2={W / 2 + half} y2={y} stroke={theme.gold} strokeWidth={4} />
          <rect x={W / 2 - 13} y={y - 13} width={26} height={26} fill={theme.gold} transform={`rotate(45 ${W / 2} ${y})`} />
          <circle cx={W / 2 - half} cy={y} r={7} fill={theme.gold} />
          <circle cx={W / 2 + half} cy={y} r={7} fill={theme.gold} />
        </g>
      ))}
      <rect x={sweep} y={y0} width={90} height={y1 - y0} fill="#FFFFFF" opacity={0.06} transform={`skewX(-20)`} />
    </svg>
  );
};

export const TitleScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const lines: string[] = seg.lines?.length ? seg.lines : [''];
  const size = Math.max(...lines.map((l) => l.length)) <= 9 ? 150 : 112;
  return (
    <AbsoluteFill>
      <Backdrop theme={theme} />
      <TitleOrnament theme={theme} top={430 - 90 * (lines.length - 1)} h={lines.length * size * 1.15 + (seg.sub ? 120 : 0)} />
      <Burst x={W / 2} y={430 - 90 * (lines.length - 1) + size * 0.6} at={(lines.length - 1) * 6 + 6} color={theme.gold} />
      <div style={{position: 'absolute', top: 430 - 90 * (lines.length - 1), width: '100%', textAlign: 'center'}}>
        {lines.map((l, i) => {
          const s = spring({frame: frame - i * 6, fps, config: {damping: 13, stiffness: 140}});
          return (
            <div key={i} style={{
              fontSize: size, fontWeight: 800, lineHeight: 1.15, color: i === lines.length - 1 ? theme.gold : theme.ink,
              transform: `translateY(${(1 - s) * 60}px) scale(${0.9 + 0.1 * s})`, opacity: s, letterSpacing: 2,
              textShadow: '0 10px 30px rgba(0,0,0,0.5)',
            }}>{l}</div>
          );
        })}
        {seg.sub ? (() => {
          const s = spring({frame: frame - lines.length * 6 - 4, fps, config: {damping: 16}});
          return (
            <div style={{marginTop: 24, opacity: s}}>
              <div style={{width: 520 * s, height: 5, background: theme.gold, margin: '0 auto 22px'}} />
              <div style={{fontSize: 50, fontWeight: 800, color: theme.ink, opacity: 0.85}}>{seg.sub}</div>
            </div>
          );
        })() : null}
      </div>
    </AbsoluteFill>
  );
};

export const CounterScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const p = interpolate(frame, [0, dur * 0.7], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const target = seg.value ?? 0;
  // un anno (es. 1947) non è una quantità: niente punto delle migliaia, niente omini, conta dagli ultimi 50 anni
  const isYear = target >= 1000 && target <= 2100 && target % 100 !== 0;
  const v = isYear ? Math.round(target - 50 * (1 - p)) : Math.round(target * p);
  const icons = seg.icons && !isYear ? Math.round(120 * p) : 0;
  const done = dur * 0.7;
  const pulse = frame > done ? spring({frame: frame - done, fps, config: {damping: 8, stiffness: 160}}) : 0;
  return (
    <AbsoluteFill>
      <Backdrop theme={theme} />
      <div style={{position: 'absolute', left: W / 2 - 380, top: 230, width: 760, height: 330, borderRadius: 40,
        background: `radial-gradient(ellipse, ${theme.gold}33 0%, ${theme.gold}00 70%)`, transform: `scale(${1 + 0.15 * pulse})`}} />
      <Burst x={W / 2} y={350} at={Math.round(done)} color={theme.gold} n={24} />
      <div style={{position: 'absolute', top: 230, width: '100%', textAlign: 'center'}}>
        <div style={{fontSize: 230, fontWeight: 800, color: theme.gold, textShadow: `0 12px 30px rgba(0,0,0,0.5), 0 0 ${30 * pulse}px ${theme.gold}`, transform: `scale(${1 + 0.08 * Math.sin(Math.PI * Math.min(1, pulse))})`}}>{isYear ? String(v) : String(v).replace(/\B(?=(\d{3})+(?!\d))/g, '.')}</div>
        <div style={{fontSize: 76, fontWeight: 800, color: theme.ink, marginTop: -10}}>{seg.label}</div>
      </div>
      {icons > 0 ? (
        <div style={{position: 'absolute', top: 640, left: 90, width: 900, display: 'flex', flexWrap: 'wrap', gap: 14}}>
          {Array.from({length: icons}, (_, i) => (
            <svg key={i} width={46} height={58} viewBox="0 0 46 58">
              <circle cx={23} cy={13} r={11} fill={theme.ink} />
              <rect x={9} y={28} width={28} height={30} rx={8} fill={theme.ink} />
            </svg>
          ))}
        </div>
      ) : <Dial theme={theme} p={p} />}
    </AbsoluteFill>
  );
};

export const TelegramScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const lines: string[] = seg.lines ?? [];
  const total = lines.reduce((a, l) => a + l.length, 0);
  let chars = Math.round(total * interpolate(frame, [4, dur * 0.75], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const enter = spring({frame, fps, config: {damping: 14}});
  return (
    <AbsoluteFill>
      <Backdrop theme={theme} />
      <div style={{
        position: 'absolute', left: 90, right: 90, top: 200, minHeight: 820, background: '#EDE3C8', borderRadius: 8,
        boxShadow: '0 30px 60px rgba(0,0,0,0.55)', transform: `translateY(${(1 - enter) * 120}px) rotate(${-1.5 * enter}deg)`,
        overflow: 'hidden',
      }}>
        <div style={{background: '#A8352A', color: '#FBF3E2', fontSize: 52, fontWeight: 800, padding: '26px 40px', letterSpacing: 2}}>{seg.header}</div>
        <div style={{padding: '40px 50px', fontFamily: 'Courier New, monospace', fontWeight: 700, fontSize: 56, color: '#2A221B', lineHeight: 1.6}}>
          {lines.map((l, i) => {
            const part = l.slice(0, Math.max(0, chars));
            chars -= l.length;
            return <div key={i}>{part}{chars < 0 && chars > -l.length - 1 && frame % 16 < 8 ? '▌' : ''}</div>;
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Linea del tempo: due date agli estremi, un punto che viaggia e "brucia" gli anni.
export const TimelineScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const [a, b] = [seg.from ?? '', seg.to ?? ''];
  const enter = spring({frame, fps, config: {damping: 15}});
  const p = interpolate(frame, [8, dur * 0.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const x0 = 140, x1 = 940, y = 760;
  const x = x0 + (x1 - x0) * p;
  const ticks = 24;
  return (
    <AbsoluteFill>
      <Backdrop theme={theme} />
      {seg.title ? <div style={{position: 'absolute', top: 300, width: '100%', textAlign: 'center', fontSize: 64, fontWeight: 800, color: theme.ink, opacity: enter}}>{seg.title}</div> : null}
      <svg width={W} height={1920} style={{position: 'absolute'}}>
        <line x1={x0} y1={y} x2={x0 + (x1 - x0) * enter} y2={y} stroke={theme.ink} strokeOpacity={0.35} strokeWidth={10} strokeLinecap="round" />
        <line x1={x0} y1={y} x2={x} y2={y} stroke={theme.gold} strokeWidth={12} strokeLinecap="round" />
        {Array.from({length: ticks + 1}, (_, i) => {
          const tx = x0 + (x1 - x0) * i / ticks;
          const on = tx <= x;
          return <line key={i} x1={tx} y1={y - (i % 6 === 0 ? 34 : 18)} x2={tx} y2={y + (i % 6 === 0 ? 34 : 18)}
            stroke={on ? theme.gold : theme.ink} strokeOpacity={on ? 1 : 0.3 * enter} strokeWidth={i % 6 === 0 ? 6 : 3} />;
        })}
        {Array.from({length: 12}).map((_, i) => (
          <circle key={`t${i}`} cx={x - i * 14 - 4 * Math.sin(frame / 3 + i)} cy={y + 10 * Math.sin(frame / 4 + i * 1.3)} r={8 - i * 0.5} fill={theme.gold} opacity={(1 - i / 12) * 0.5 * (p > 0.01 && p < 0.99 ? 1 : 0)} />
        ))}
        <circle cx={x} cy={y} r={30 + 6 * Math.sin(frame / 4)} fill={theme.gold} opacity={0.25} />
        <circle cx={x} cy={y} r={20} fill={theme.gold} stroke={theme.bg} strokeWidth={6} />
      </svg>
      {[[a, x0, 0], [b, x1, 1]].map(([txt, px, i]) => {
        const s = spring({frame: frame - (i ? dur * 0.7 : 4), fps, config: {damping: 11, stiffness: 140}});
        return (
          <div key={String(i)} style={{position: 'absolute', top: y + 70, left: i ? W - 60 - 520 : 60, width: 520, textAlign: i ? 'right' : 'left',
            fontSize: 70, fontWeight: 800, color: i ? theme.gold : theme.ink, opacity: s, transform: `translateY(${(1 - s) * 40}px) scale(${0.8 + 0.2 * s})`}}>{txt}</div>
        );
      })}
    </AbsoluteFill>
  );
};

// Confronto: due metà che entrano dai lati, "VS" che pulsa al centro.
export const CompareScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const l = spring({frame, fps, config: {damping: 14}});
  const r = spring({frame: frame - 8, fps, config: {damping: 14}});
  const vs = spring({frame: frame - 16, fps, config: {damping: 8, stiffness: 200}});
  const [left, right] = [seg.left ?? '', seg.right ?? ''];
  const box = (txt: string, color: string, p: number, side: number): React.ReactNode => (
    <div style={{position: 'absolute', top: 360, height: 760, width: 470, left: side ? 560 : 50,
      transform: `translateX(${(1 - p) * (side ? 600 : -600)}px) rotate(${(side ? 2 : -2) * p}deg)`,
      background: `repeating-linear-gradient(135deg, rgba(255,255,255,0.06) 0 18px, rgba(0,0,0,0) 18px 36px), linear-gradient(160deg, ${color} 0%, ${color} 55%, rgba(0,0,0,0.35) 140%), ${color}`,
      borderRadius: 30, boxShadow: `0 30px 60px rgba(0,0,0,0.5), inset 0 0 0 10px rgba(255,255,255,0.12), inset 0 -120px 120px rgba(0,0,0,0.25)`,
      display: 'flex', alignItems: 'flex-start', justifyContent: 'center', padding: '120px 24px 30px'}}>
      <div style={{fontSize: Math.min(88, Math.floor(640 / Math.max(txt.length, 1))), fontWeight: 800, color: '#FFFFFF', textAlign: 'center', lineHeight: 1.1,
        textShadow: '0 6px 20px rgba(0,0,0,0.4)'}}>{txt}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <Backdrop theme={theme} />
      {seg.title ? <div style={{position: 'absolute', top: 210, width: '100%', textAlign: 'center', fontSize: 60, fontWeight: 800, color: theme.ink, opacity: l}}>{seg.title}</div> : null}
      {box(left, seg.leftColor ?? '#6B3FA0', l, 0)}
      {box(right, seg.rightColor ?? theme.red, r, 1)}
      <svg width={W} height={1920} style={{position: 'absolute', top: 0, left: 0}} opacity={vs}>
        <path d={`M560 360 L500 620 L585 640 L505 1120`} stroke="#FFF6D0" strokeWidth={10 + 4 * Math.sin(frame / 2)} fill="none" strokeLinejoin="bevel"
          strokeDasharray="1600" strokeDashoffset={1600 * (1 - vs)} style={{filter: `drop-shadow(0 0 18px ${theme.gold})`}} />
      </svg>
      <Burst x={540} y={750} at={22} color="#FFF6D0" n={22} />
      <div style={{position: 'absolute', top: 650, left: 440, width: 200, height: 200, borderRadius: 100, background: theme.bg,
        border: `8px solid ${theme.gold}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        transform: `scale(${vs * (1 + 0.05 * Math.sin(frame / 5))})`, fontSize: 84, fontWeight: 800, color: theme.gold}}>VS</div>
    </AbsoluteFill>
  );
};

// Pergamena: si srotola, il testo appare scritto a mano, poi arriva il sigillo di ceralacca.
export const ScrollScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const open = spring({frame, fps, config: {damping: 16, stiffness: 90}});
  const lines: string[] = seg.lines ?? [];
  const total = lines.reduce((a, x) => a + x.length, 0) || 1;
  let chars = Math.round(total * interpolate(frame, [10, dur * 0.7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const seal = spring({frame: frame - dur * 0.72, fps, config: {damping: 9, stiffness: 180}});
  const h = 980 * open;
  return (
    <AbsoluteFill>
      <Backdrop theme={theme} />
      <div style={{position: 'absolute', left: 110, right: 110, top: 220 + (980 - h) / 2, height: h, overflow: 'hidden',
        background: 'radial-gradient(ellipse at 50% 40%, #F3E6C4 0%, #E2CC98 70%, #C9A96B 100%)',
        boxShadow: '0 30px 70px rgba(0,0,0,0.6), inset 0 0 80px rgba(120,80,30,0.45)', borderRadius: 10}}>
        {seg.header ? <div style={{marginTop: 60, textAlign: 'center', fontFamily: 'Caveat', fontSize: 84, fontWeight: 700, color: '#5A2E14'}}>{seg.header}</div> : null}
        <div style={{padding: '30px 70px', fontFamily: 'Caveat', fontSize: 74, lineHeight: 1.25, color: '#3B2414'}}>
          {lines.map((x, i) => {
            const part = x.slice(0, Math.max(0, chars));
            chars -= x.length;
            return <div key={i}>{part}</div>;
          })}
        </div>
        {seg.sign ? <div style={{position: 'absolute', right: 80, bottom: 70, fontFamily: 'Caveat', fontSize: 64, color: '#3B2414', opacity: seal}}>{seg.sign}</div> : null}
      </div>
      {[0, 1].map((i) => (
        <div key={i} style={{position: 'absolute', left: 80, right: 80, height: 54, borderRadius: 27, top: i ? 220 + (980 + h) / 2 - 27 : 220 + (980 - h) / 2 - 27,
          background: 'linear-gradient(#8B5A2B, #C99A5B 50%, #6E4420)', boxShadow: '0 10px 20px rgba(0,0,0,0.5)'}} />
      ))}
      <div style={{position: 'absolute', left: 150, top: 1020, width: 170, height: 170, borderRadius: 85, background: 'radial-gradient(circle at 40% 35%, #D9473A, #8E1C14)',
        transform: `scale(${seal}) rotate(${-15 * seal}deg)`, boxShadow: '0 8px 20px rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontSize: 70, fontWeight: 800, color: '#F5C9B8', opacity: seal > 0.01 ? 1 : 0}}>{(seg.seal ?? '★').slice(0, 2)}</div>
    </AbsoluteFill>
  );
};

// ---------- Insetto disegnato (falena): ali che battono, usato dentro il pannello ----------
const Moth: React.FC<{size: number; flap: number; color?: string}> = ({size, flap, color = '#8A6A45'}) => {
  const w = 0.55 + 0.45 * Math.abs(Math.cos(flap));
  return (
    <svg width={size} height={size} viewBox="-100 -100 200 200" style={{overflow: 'visible', filter: 'drop-shadow(0 8px 10px rgba(0,0,0,0.6))'}}>
      {[-1, 1].map((s) => (
        <g key={s} transform={`scale(${s * w}, 1)`}>
          <path d="M6,-8 C40,-70 95,-60 92,-20 C90,10 50,18 8,6 Z" fill={color} stroke="#3B2A1A" strokeWidth={3} />
          <path d="M6,6 C40,20 70,40 58,70 C46,92 18,60 6,18 Z" fill={color} stroke="#3B2A1A" strokeWidth={3} opacity={0.92} />
          <circle cx={55} cy={-28} r={11} fill="#3B2A1A" opacity={0.55} />
          <path d="M20,-14 C45,-40 70,-42 80,-28" stroke="#3B2A1A" strokeWidth={2} fill="none" opacity={0.5} />
        </g>
      ))}
      <ellipse cx={0} cy={4} rx={9} ry={34} fill="#4A3622" />
      <circle cx={0} cy={-30} r={9} fill="#4A3622" />
      <path d="M-3,-36 C-14,-60 -24,-66 -32,-70 M3,-36 C14,-60 24,-66 32,-70" stroke="#4A3622" strokeWidth={3} fill="none" />
    </svg>
  );
};

// ---------- "pannello": armadio di un calcolatore antico (relè, lampadine, cavi) ----------
// seg.title = nome della macchina, seg.n = numero del relè da evidenziare (0 = nessuno), seg.bug = insetto dentro.
export const PanelScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const cols = 8, rows = 10;
  const n: number = seg.n ?? 0;
  const target = n > 0 ? (n - 1) % (cols * rows) : -1;
  const tr = Math.floor(target / cols), tc = target % cols;
  const zoom = n > 0 ? interpolate(frame, [dur * 0.25, dur * 0.7], [1, 2.1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)}) : 1 + 0.05 * frame / dur;
  const cellW = 96, cellH = 104, gx = 150, gy = 420;
  const cx = gx + tc * cellW + cellW / 2, cy = gy + tr * cellH + cellH / 2;
  const ox = n > 0 ? (W / 2 - cx) * (zoom - 1) / 1.1 : 0, oy = n > 0 ? (960 - cy) * (zoom - 1) / 1.1 : 0;
  const ring = spring({frame: frame - dur * 0.55, fps, config: {damping: 10, stiffness: 120}});
  const bug = spring({frame: frame - dur * 0.62, fps, config: {damping: 12}});
  const head = spring({frame, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{background: '#14110E', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${ox}px, ${oy}px) scale(${zoom})`, transformOrigin: `${cx}px ${cy}px`}}>
        {/* armadio metallico */}
        <div style={{position: 'absolute', left: 110, top: 360, width: cols * cellW + 80, height: rows * cellH + 120, borderRadius: 14,
          background: 'linear-gradient(135deg, #5E6A66 0%, #3E4744 50%, #2C3330 100%)', boxShadow: 'inset 0 0 40px rgba(0,0,0,0.6), 0 30px 60px rgba(0,0,0,0.7)'}} />
        {Array.from({length: cols * rows}).map((_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          const on = Math.sin(frame / 3 + i * 1.7) > 0.55 && !(seg.stopped && frame > dur * 0.4);
          const click = Math.sin(frame / 2 + i) > 0.8 ? 3 : 0;
          const isT = i === target;
          return (
            <div key={i} style={{position: 'absolute', left: gx + c * cellW + 8, top: gy + r * cellH + 8, width: cellW - 16, height: cellH - 16,
              borderRadius: 6, background: 'linear-gradient(#2A2420, #191512)', border: `2px solid ${isT && ring > 0.1 ? theme.gold : '#55504A'}`}}>
              <div style={{position: 'absolute', left: 10, top: 10 + click, width: cellW - 36, height: 26, borderRadius: 4, background: 'linear-gradient(#C08A4A, #7A4F22)'}} />
              <div style={{position: 'absolute', left: 14, top: 46, width: cellW - 44, height: 14, background: '#9AA3A0', borderRadius: 3}} />
              <div style={{position: 'absolute', right: 10, bottom: 10, width: 16, height: 16, borderRadius: 8,
                background: on ? '#FFC94D' : '#4A3B22', boxShadow: on ? '0 0 16px #FFC94D' : 'none'}} />
              <div style={{position: 'absolute', left: 10, bottom: 6, fontSize: 15, color: '#CFC6B6', fontWeight: 800}}>{i + 1}</div>
            </div>
          );
        })}
        {/* cavi */}
        <svg width={W} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          {[0, 1, 2, 3, 4].map((k) => (
            <path key={k} d={`M ${180 + k * 170} ${gy + rows * cellH + 40} C ${220 + k * 150} ${1600}, ${120 + k * 200} ${1700}, ${200 + k * 160} 1920`}
              stroke={['#8E2B22', '#2C4E7A', '#B08A2E', '#3B6B3B', '#6A3A6A'][k]} strokeWidth={10} fill="none" opacity={0.85} />
          ))}
        </svg>
        {target >= 0 ? (
          <>
            <div style={{position: 'absolute', left: cx - 75, top: cy - 75, width: 150, height: 150, borderRadius: 75,
              border: `8px solid ${theme.red}`, transform: `scale(${ring * (1 + 0.04 * Math.sin(frame / 4))})`, opacity: ring, boxShadow: `0 0 30px ${theme.red}`}} />
            {seg.bug ? <div style={{position: 'absolute', left: cx - 70, top: cy - 80, transform: `scale(${bug})`, opacity: bug}}><Moth size={140} flap={frame / 2.5} /></div> : null}
          </>
        ) : null}
      </AbsoluteFill>
      {/* targhetta */}
      <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', opacity: head, transform: `translateY(${(1 - head) * -30}px)`}}>
        <div style={{display: 'inline-block', background: '#C9B48A', color: '#2A2016', fontSize: 74, fontWeight: 800, padding: '14px 40px', borderRadius: 10,
          border: '4px solid #6E5A3A', boxShadow: '0 12px 30px rgba(0,0,0,0.6)', letterSpacing: 4}}>{seg.title}</div>
        {seg.sub ? <div style={{marginTop: 18, fontSize: 46, fontWeight: 800, color: theme.ink, textShadow: '0 4px 14px #000'}}>{seg.sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

// ---------- "dettaglio": foto d'epoca con un cerchio e una freccia che indicano un punto preciso ----------
// seg.x, seg.y = posizione del dettaglio in % dell'immagine; seg.label = etichetta.
export const DetailScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const aspect: number = seg.aspect || 1;
  const w = aspect >= 0.6 ? 1000 : 1250 * aspect, h = w / aspect;
  const left = (W - w) / 2, top = 860 - h / 2;
  const px = left + w * (seg.x ?? 50) / 100, py = top + h * (seg.y ?? 50) / 100;
  const zoom = interpolate(frame, [dur * 0.15, dur * 0.8], [aspect > 1.2 ? 1.25 : 1, aspect > 1.2 ? 2.3 : 1.35], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const ring = spring({frame: frame - 8, fps, config: {damping: 11, stiffness: 120}});
  const arrow = spring({frame: frame - 16, fps, config: {damping: 13}});
  const lab = spring({frame: frame - 22, fps, config: {damping: 14}});
  const R = 110;
  const ay = py < 960 ? py + R + 40 : py - R - 260;
  return (
    <AbsoluteFill style={{background: '#100D0B', overflow: 'hidden'}}>
      <Img src={staticFile(seg.src)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(36px) brightness(0.4)', transform: 'scale(1.2)'}} />
      <AbsoluteFill style={{transform: `scale(${zoom})`, transformOrigin: `${px}px ${py}px`}}>
        <Img src={staticFile(seg.src)} style={{position: 'absolute', left, top, width: w, height: h, objectFit: 'cover', boxShadow: '0 30px 70px rgba(0,0,0,0.7)'}} />
        {/* tutto più scuro tranne il dettaglio */}
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 1920, opacity: 0.55 * ring,
          background: `radial-gradient(circle at ${px}px ${py}px, transparent ${R}px, rgba(0,0,0,0.85) ${R + 40}px)`}} />
        <div style={{position: 'absolute', left: px - R, top: py - R, width: 2 * R, height: 2 * R, borderRadius: R,
          border: `9px solid ${theme.red}`, transform: `scale(${ring})`, boxShadow: `0 0 24px ${theme.red}`}} />
        <svg width={W} height={1920} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          {(() => {
            const y0 = py < 960 ? ay + 200 : ay + 20, y1 = py < 960 ? py + R + 14 : py - R - 14;
            const yy = y0 + (y1 - y0) * arrow;
            const dir = py < 960 ? -1 : 1;
            return arrow > 0.02 ? (
              <g>
                <line x1={px + 90} y1={y0} x2={px + (yy - y0) * 0 + 12} y2={yy} stroke={theme.red} strokeWidth={14} strokeLinecap="round" />
                <polygon points={`${px + 12},${yy} ${px - 22},${yy - dir * 40} ${px + 46},${yy - dir * 34}`} fill={theme.red} />
              </g>
            ) : null;
          })()}
        </svg>
      </AbsoluteFill>
      {seg.label ? (
        <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', opacity: lab, transform: `scale(${0.8 + 0.2 * lab})`}}>
          <span style={{background: theme.red, color: '#FFF', fontSize: 64, fontWeight: 800, padding: '12px 34px', borderRadius: 14, boxShadow: '0 10px 30px rgba(0,0,0,0.6)'}}>{seg.label}</span>
        </div>
      ) : null}
      {seg.caption ? <div style={{position: 'absolute', top: 260, width: '100%', textAlign: 'center', fontSize: 40, fontWeight: 800, color: theme.ink, opacity: lab * 0.9}}>{seg.caption}</div> : null}
    </AbsoluteFill>
  );
};

// ---------- "vetrina": un oggetto (foto) dentro una teca da museo con faretto e targhetta ----------
export const ShowcaseScene: React.FC<{seg: Segment; theme: Theme}> = ({seg, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const light = spring({frame: frame - 4, fps, config: {damping: 20, stiffness: 60}});
  const plate = spring({frame: frame - 18, fps, config: {damping: 14}});
  const aspect: number = seg.aspect || 1;
  const iw = Math.min(760, 700 * aspect), ih = iw / aspect;
  const drift = interpolate(frame, [0, dur], [0, -20]);
  const shine = interpolate(frame, [10, dur], [-400, 900], {extrapolateLeft: 'clamp'});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 20%, #2B2520 0%, #0E0B09 70%)', overflow: 'hidden'}}>
      {/* parete e pavimento */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1350, bottom: 0, background: 'linear-gradient(#2A1E14, #120C08)'}} />
      {/* fascio di luce */}
      <div style={{position: 'absolute', left: W / 2 - 420, top: -100, width: 840, height: 1500, opacity: 0.35 * light,
        background: 'linear-gradient(rgba(255,230,170,0.9), rgba(255,230,170,0))', clipPath: 'polygon(42% 0, 58% 0, 100% 100%, 0 100%)'}} />
      {/* piedistallo */}
      <div style={{position: 'absolute', left: W / 2 - 360, top: 1150, width: 720, height: 300, background: 'linear-gradient(#3A2E24, #1E1712)', borderRadius: 6, boxShadow: '0 30px 60px rgba(0,0,0,0.8)'}} />
      {/* oggetto */}
      <div style={{position: 'absolute', left: W / 2 - iw / 2, top: 1120 - ih + drift, width: iw, height: ih, filter: `brightness(${0.5 + 0.5 * light})`}}>
        <Img src={staticFile(seg.src)} style={{width: '100%', height: '100%', objectFit: 'cover', boxShadow: '0 20px 50px rgba(0,0,0,0.8)', border: '10px solid #E8DDC8'}} />
      </div>
      {/* teca di vetro */}
      <div style={{position: 'absolute', left: W / 2 - 400, top: 1080 - ih - 120, width: 800, height: ih + 200, border: '4px solid rgba(220,235,255,0.35)',
        background: 'linear-gradient(120deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02))', borderRadius: 4, overflow: 'hidden'}}>
        <div style={{position: 'absolute', top: -200, left: shine, width: 120, height: 2000, transform: 'rotate(25deg)', background: 'rgba(255,255,255,0.12)'}} />
      </div>
      {/* targhetta */}
      <div style={{position: 'absolute', left: W / 2 - 300, top: 1230, width: 600, textAlign: 'center', opacity: plate, transform: `translateY(${(1 - plate) * 30}px)`,
        background: 'linear-gradient(#D8C08A, #A88A4E)', borderRadius: 8, padding: '18px 10px', boxShadow: '0 8px 20px rgba(0,0,0,0.6)'}}>
        <div style={{fontSize: 46, fontWeight: 800, color: '#2A1E10'}}>{seg.title}</div>
        {seg.sub ? <div style={{fontSize: 32, fontWeight: 800, color: '#4A3A20', marginTop: 4}}>{seg.sub}</div> : null}
      </div>
      {seg.museum ? (
        <div style={{position: 'absolute', top: 140, width: '100%', textAlign: 'center', fontSize: 58, fontWeight: 800, color: '#E8C877', letterSpacing: 3, opacity: light,
          textShadow: '0 6px 20px #000'}}>{seg.museum}</div>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------- "falena": una falena disegnata vola verso una lampada accesa (insetti, "con le ali") ----------
export const MothScene: React.FC<{seg: Segment; theme: Theme}> = ({seg}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const p = interpolate(frame, [0, dur], [0, 1], {extrapolateRight: 'clamp'});
  const a = p * Math.PI * 3.2, rad = 330 * (1 - 0.55 * p);
  const x = W / 2 + Math.cos(a) * rad, y = 760 + Math.sin(a) * rad * 0.7 + 120 * (1 - p);
  const rot = (a * 180) / Math.PI + 90;
  const glow = 0.85 + 0.15 * Math.sin(frame / 3);
  const lab = spring({frame: frame - 10, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 38%, #3A2C14 0%, #120D08 60%, #070504 100%)', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: W / 2 - 450, top: 310, width: 900, height: 900, borderRadius: 450, opacity: 0.55 * glow,
        background: 'radial-gradient(circle, rgba(255,214,120,0.9) 0%, rgba(255,190,80,0.25) 35%, rgba(255,190,80,0) 70%)'}} />
      {/* lampadina */}
      <div style={{position: 'absolute', left: W / 2 - 8, top: 0, width: 16, height: 620, background: '#2A221A'}} />
      <div style={{position: 'absolute', left: W / 2 - 60, top: 600, width: 120, height: 80, background: 'linear-gradient(#8A7A5A, #4A4030)', borderRadius: 8}} />
      <div style={{position: 'absolute', left: W / 2 - 95, top: 665, width: 190, height: 220, borderRadius: '45% 45% 50% 50%',
        background: `radial-gradient(circle at 50% 45%, #FFF6D8 0%, #FFD46A 45%, #E09A2A 100%)`, boxShadow: `0 0 ${120 * glow}px ${50 * glow}px rgba(255,200,90,0.75)`}} />
      {/* polvere nella luce */}
      {Array.from({length: 26}).map((_, i) => {
        const px = (i * 173) % W, py = 300 + ((i * 331 + frame * (1 + (i % 3))) % 1100);
        return <div key={i} style={{position: 'absolute', left: px, top: py, width: 6, height: 6, borderRadius: 3, background: '#FFE7A8', opacity: 0.12 + 0.2 * Math.abs(Math.sin(frame / 9 + i))}} />;
      })}
      <div style={{position: 'absolute', left: x - 170, top: y - 170, transform: `rotate(${rot}deg)`}}><Moth size={340} flap={frame / 1.6} color="#A8845A" /></div>
      {seg.title ? (
        <div style={{position: 'absolute', top: 1090, width: '100%', textAlign: 'center', fontSize: 92, fontWeight: 800, color: '#FFE2A0', letterSpacing: 3,
          opacity: lab, transform: `translateY(${(1 - lab) * 30}px)`, textShadow: '0 8px 30px #000'}}>{seg.title}</div>
      ) : null}
    </AbsoluteFill>
  );
};

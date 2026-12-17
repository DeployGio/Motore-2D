import React, {useEffect, useMemo, useState} from 'react';
import {geoMercator, geoPath, geoInterpolate, geoContains, geoArea, geoBounds} from 'd3-geo';
import {
  AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, spring, staticFile,
  useCurrentFrame, useVideoConfig,
} from 'remotion';
import type {Segment, Theme} from './Short';

const W = 1080;
const H = 1920;

export type Feature = {type: 'Feature'; properties: {n: string; lx: number; ly: number}; geometry: any};
let cache: Promise<Feature[]> | null = null;

export const useCountries = (file: string): Feature[] | null => {
  const [data, setData] = useState<Feature[] | null>(null);
  const [handle] = useState(() => delayRender('countries'));
  useEffect(() => {
    if (!cache) cache = fetch(staticFile(file)).then((r) => r.json()).then((j) => j.features);
    cache.then((f) => { setData(f); continueRender(handle); }).catch(() => continueRender(handle));
  }, [file, handle]);
  return data;
};

const DEG = Math.PI / 180;

// Proiezione di Mercatore centrata su (lon, lat) con `span` gradi visibili in larghezza;
// il punto centrale sta a `cy` pixel dall'alto (la parte bassa resta per i sottotitoli).
const projection = (lon: number, lat: number, span: number, cy: number) =>
  geoMercator().center([lon, lat]).scale(W / (span * DEG)).translate([W / 2, cy]).clipExtent([[-20, -20], [W + 20, H + 20]]);

// Fondo: rilievo ombreggiato Natural Earth II (pubblico dominio), già in proiezione di Mercatore
// (scripts/rilievo_mappa.py). Mercatore cambia solo per scala e spostamento, quindi l'immagine segue la camera.
const RW = 6000, RH = 3409, RTOP = 78;
const K0 = RW / (2 * Math.PI);
const merc = (latDeg: number) => Math.log(Math.tan(Math.PI / 4 + (latDeg * DEG) / 2));

export const BRIGHT = ['#FF3B30', '#FFCC00', '#34C759', '#0A84FF', '#FF9F0A', '#BF5AF2', '#FF375F', '#64D2FF'];

export type Hl = {name: string; color: string; amount: number; nameP?: number; note?: string; noteP?: number};

const World: React.FC<{
  features: Feature[]; lon: number; lat: number; span: number; cy: number; theme: Theme; hls: Hl[];
}> = ({features, lon, lat, span, cy, hls}) => {
  const proj = projection(lon, lat, span, cy);
  const path = geoPath(proj);
  const k = W / (span * DEG);
  const s = k / K0;
  const tx = W / 2 - k * lon * DEG;
  const ty = cy + k * merc(lat);
  const byName = new Map(hls.map((h) => [h.name, h]));
  const labelSize = span > 30 ? 28 : 38;
  return (
    <AbsoluteFill style={{backgroundColor: '#1F5F8F'}}>
      <Img src={staticFile('relief.jpg')} style={{
        position: 'absolute', left: 0, top: 0, width: RW, height: RH, maxWidth: 'none', transformOrigin: '0 0',
        transform: `translate(${tx - (RW / 2) * s}px, ${ty - K0 * merc(RTOP) * s}px) scale(${s})`,
      }} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0.05) 30%, rgba(0,0,0,0.55) 100%)'}} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <filter id="hlShadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="14" stdDeviation="14" floodColor="#000" floodOpacity="0.6" />
          </filter>
        </defs>
        {features.map((f, i) => (byName.has(f.properties.n) ? null : (
          <path key={`b${i}`} d={path(f) || ''} fill="none" stroke="white" strokeOpacity={0.4} strokeWidth={1.6} strokeLinejoin="round" />
        )))}
        {features.map((f, i) => {
          if (byName.has(f.properties.n) || f.properties.lx == null) return null;
          const b = path.bounds(f);
          if (b[1][0] - b[0][0] < 200) return null;
          const p = proj([f.properties.lx, f.properties.ly]);
          if (!p || p[0] < 60 || p[0] > W - 60 || p[1] < 60 || p[1] > H * 0.58) return null;
          return (
            <text key={`l${i}`} x={p[0]} y={p[1]} textAnchor="middle" fontSize={labelSize} fontWeight={800}
              fill="white" fillOpacity={0.55} stroke="black" strokeOpacity={0.35} strokeWidth={5} paintOrder="stroke"
              letterSpacing={3}>{f.properties.n.toUpperCase()}</text>
          );
        })}
        {features.filter((f) => byName.has(f.properties.n)).map((f, i) => {
          const h = byName.get(f.properties.n)!;
          if (h.amount <= 0) return null;
          const d = path(f) || '';
          return (
            <g key={`h${i}`} filter="url(#hlShadow)">
              <path d={d} fill={h.color} fillOpacity={0.9 * h.amount} stroke="white" strokeOpacity={h.amount}
                strokeWidth={5} strokeLinejoin="round" />
            </g>
          );
        })}
        {features.filter((f) => byName.has(f.properties.n)).map((f, i) => {
          const h = byName.get(f.properties.n)!;
          const np = h.nameP ?? 0;
          if (np <= 0.01) return null;
          const main = mainPart(f);
          const b = path.bounds(main as any);
          const c = path.centroid(main as any);
          const name = shortName(f.properties.n).toUpperCase();
          const bw = Math.min(b[1][0] - b[0][0], W * 0.9);
          const size = Math.max(54, Math.min(190, (bw * 0.82) / (name.length * 0.47)));
          const x = Math.max(size * name.length * 0.24 + 20, Math.min(W - size * name.length * 0.24 - 20, c[0]));
          if (!(c[0] > 0 && c[0] < W && c[1] > 100 && c[1] < H * 0.68)) return null;
          const y = Math.max(160, Math.min(H * 0.62, c[1]));
          const nP = h.noteP ?? 0;
          return (
            <g key={`n${i}`} transform={`translate(${x},${y}) scale(${0.5 + 0.5 * np})`} opacity={Math.min(1, np * 1.5)}>
              <text textAnchor="middle" dominantBaseline="central" fontFamily="Anton, Montserrat" fontSize={size}
                fill="white" stroke="rgba(0,0,0,0.75)" strokeWidth={size * 0.09} paintOrder="stroke"
                strokeLinejoin="round" letterSpacing={size * 0.03}>{name}</text>
              {h.note && nP > 0.01 ? (
                <g transform={`translate(0,${size * 0.62 + 64}) scale(${nP}) rotate(${-4 * (1 - nP)})`} opacity={Math.min(1, nP * 2)}>
                  <rect x={-(h.note.length * 21 + 44)} y={-52} width={h.note.length * 42 + 88} height={104} rx={52}
                    fill="#14110F" stroke={h.color} strokeWidth={6} />
                  <text textAnchor="middle" dominantBaseline="central" fontSize={62} fontWeight={800} fill="white">{h.note}</text>
                </g>
              ) : null}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

const SHORT: Record<string, string> = {"Stati Uniti d'America": 'Stati Uniti', 'Repubblica Democratica del Congo': 'RD Congo', 'Emirati Arabi Uniti': 'Emirati'};
export const shortName = (n: string) => SHORT[n] || n;

// Il pezzo più grande di un paese (Francia senza Guyana, Stati Uniti senza Alaska): serve per inquadrare e scrivere il nome.
const partCache = new Map<string, any>();
export const mainPart = (f: Feature) => {
  const hit = partCache.get(f.properties.n);
  if (hit) return hit;
  let out: any = f;
  if (f.geometry.type === 'MultiPolygon') {
    let best = -1;
    for (const coords of f.geometry.coordinates) {
      const g = {type: 'Polygon', coordinates: coords};
      const a = geoArea(g as any);
      if (a > best && a < 2 * Math.PI) { best = a; out = g; }
    }
  }
  partCache.set(f.properties.n, out);
  return out;
};

// Inquadratura che fa stare il paese nello schermo (centro e gradi visibili in larghezza).
export const frameOf = (f: Feature): {lon: number; lat: number; span: number} => {
  const g = mainPart(f);
  const [[w, s], [e, n]] = geoBounds(g as any);
  const dlon = e >= w ? e - w : 360 - w + e;
  const lon = w + dlon / 2;
  const mid = (merc(Math.min(80, n)) + merc(Math.max(-70, s))) / 2;
  const lat = (2 * Math.atan(Math.exp(mid)) - Math.PI / 2) / DEG;
  const tall = ((merc(Math.min(80, n)) - merc(Math.max(-70, s))) / DEG) * (W / 1000);
  return {lon, lat, span: Math.max(7, Math.min(130, Math.max(dlon * 1.3, tall)))};
};

const Pin: React.FC<{x: number; y: number; drop: number; color: string}> = ({x, y, drop, color}) => {
  const yy = y - (1 - drop) * 300;
  return (
    <svg width={W} height={H} style={{position: 'absolute', overflow: 'visible'}}>
      <ellipse cx={x} cy={y + 4} rx={26 * drop} ry={8 * drop} fill="black" opacity={0.45} />
      <g transform={`translate(${x},${yy})`} opacity={Math.min(1, drop * 3)}>
        <path d="M0,0 C-10,-26 -38,-46 -38,-78 A38,38 0 1 1 38,-78 C38,-46 10,-26 0,0Z" fill={color} />
        <circle cx={0} cy={-78} r={15} fill="white" />
      </g>
    </svg>
  );
};

const Pill: React.FC<{x: number; y: number; text: string; theme: Theme; p: number}> = ({x, y, text, theme, p}) => (
  <div style={{
    position: 'absolute', left: Math.max(30, Math.min(W - 30, x)), top: y, transform: `translate(-50%, 0) scale(${0.6 + 0.4 * p})`,
    opacity: p, background: theme.bg, border: `5px solid ${theme.gold}`, borderRadius: 28, padding: '10px 30px',
    color: theme.ink, fontSize: 60, fontWeight: 800, letterSpacing: 2, whiteSpace: 'nowrap',
    boxShadow: '0 10px 24px rgba(0,0,0,0.45)',
  }}>{text}</div>
);

export const PhotoCard: React.FC<{src: string; caption?: string; p: number; top: number; width: number}> = ({src, caption, p, top, width}) => (
  <div style={{
    position: 'absolute', left: '50%', top, width, transform: `translate(-50%, 0) scale(${p}) rotate(${-3 + 3 * (1 - p)}deg)`,
    background: '#FAF7F0', padding: 16, paddingBottom: caption ? 70 : 16, borderRadius: 6,
    boxShadow: '0 24px 50px rgba(0,0,0,0.55)', opacity: Math.min(1, p * 2),
  }}>
    <Img src={staticFile(src)} style={{width: '100%', maxHeight: 640, objectFit: 'cover', display: 'block'}} />
    {caption ? <div style={{position: 'absolute', bottom: 14, left: 0, right: 0, textAlign: 'center', fontSize: 36, fontWeight: 800, color: '#2A2420'}}>{caption}</div> : null}
  </div>
);

export const MapScene: React.FC<{seg: Segment; theme: Theme; countries: string}> = ({seg, theme, countries}) => {
  const features = useCountries(countries);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (seg.end - seg.start) * fps;
  const country = useMemo(() => features?.find((f) => geoContains(f as any, [seg.lon, seg.lat]))?.properties.n, [features, seg.lon, seg.lat]);
  if (!features) return null;
  const s0 = seg.spanStart ?? 70;
  const s1 = seg.spanEnd ?? (seg.photo ? 12 : 9);
  const zp = interpolate(frame, [0, dur * 0.6], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const span = s0 * Math.pow(s1 / s0, zp);
  const drift = 0.02 * span * Math.sin(frame / fps * 0.6);
  const cy = seg.photo ? 1000 : 820;
  // la camera parte un po' spostata e arriva sul luogo
  const lon = seg.lon + (1 - zp) * span * 0.15 + drift;
  const lat = seg.lat - (1 - zp) * span * 0.05;
  const proj = projection(lon, lat, span, cy);
  const [px, py] = proj([seg.lon, seg.lat]) as [number, number];
  const tPin = dur * 0.45;
  const drop = spring({frame: frame - tPin, fps, config: {damping: 11, stiffness: 140}});
  const pill = spring({frame: frame - tPin - 8, fps, config: {damping: 14}});
  const photoP = spring({frame: frame - dur * 0.5, fps, config: {damping: 12, stiffness: 120}});
  const hl = interpolate(frame, [dur * 0.25, dur * 0.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <World features={features} lon={lon} lat={lat} span={span} cy={cy} theme={theme}
        hls={country ? [{name: country, color: seg.color || BRIGHT[Math.round(Math.abs(seg.lon * 7 + seg.lat * 3)) % BRIGHT.length], amount: hl,
          nameP: spring({frame: frame - dur * 0.22, fps, config: {damping: 13}}) * interpolate(frame, [tPin - 8, tPin], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}] : []} />
      {frame >= tPin ? <Pin x={px} y={py} drop={drop} color={theme.red} /> : null}
      {seg.label ? <Pill x={px} y={py + 30} text={seg.label} theme={theme} p={frame >= tPin + 8 ? pill : 0} /> : null}
      {seg.photo ? <PhotoCard src={seg.photo} caption={seg.caption} p={frame >= dur * 0.5 ? photoP : 0} top={150} width={600} /> : null}
    </AbsoluteFill>
  );
};

export const RouteScene: React.FC<{seg: Segment; theme: Theme; countries: string}> = ({seg, theme, countries}) => {
  const features = useCountries(countries);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (!features) return null;
  const dur = (seg.end - seg.start) * fps;
  const a = seg.a, b = seg.b;
  const lon0 = (a.lon + b.lon) / 2, lat0 = (a.lat + b.lat) / 2;
  const base = Math.max(Math.abs(a.lon - b.lon) * 1.5, Math.abs(a.lat - b.lat) * 1.2, 10);
  const span = base * (1.1 - 0.1 * interpolate(frame, [0, dur], [0, 1]));
  const cy = 820;
  const proj = projection(lon0, lat0, span, cy);
  const path = geoPath(proj);
  const interp = geoInterpolate([a.lon, a.lat], [b.lon, b.lat]);
  const prog = interpolate(frame, [dur * 0.15, dur * 0.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
  const pts = Array.from({length: 60}, (_, i) => interp((i / 59) * Math.max(prog, 0.001)));
  const line = path({type: 'LineString', coordinates: pts} as any) || '';
  const head = proj(interp(Math.max(prog, 0.001))) as [number, number];
  const pa = proj([a.lon, a.lat]) as [number, number];
  const pb = proj([b.lon, b.lat]) as [number, number];
  const names = [features.find((f) => geoContains(f as any, [a.lon, a.lat]))?.properties.n,
    features.find((f) => geoContains(f as any, [b.lon, b.lat]))?.properties.n].filter(Boolean) as string[];
  const endP = spring({frame: frame - dur * 0.8, fps, config: {damping: 11}});
  return (
    <AbsoluteFill>
      <World features={features} lon={lon0} lat={lat0} span={span} cy={cy} theme={theme}
        hls={names.map((n, i) => ({name: n, color: BRIGHT[i === 0 ? 3 : 0], amount: i === 0 ? 1 : interpolate(prog, [0.6, 1], [0, 1], {extrapolateLeft: 'clamp'})}))} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <path d={line} stroke={theme.red} strokeWidth={10} fill="none" strokeDasharray="26 14" strokeLinecap="round" />
        {prog > 0 && prog < 1 ? <circle cx={head[0]} cy={head[1]} r={18} fill={theme.ink} stroke={theme.red} strokeWidth={6} /> : null}
      </svg>
      <Pin x={pa[0]} y={pa[1]} drop={spring({frame, fps, config: {damping: 11}})} color={theme.red} />
      <Pill x={pa[0]} y={pa[1] + 30} text={a.label} theme={theme} p={1} />
      {frame >= dur * 0.8 ? <Pin x={pb[0]} y={pb[1]} drop={endP} color={theme.red} /> : null}
      {frame >= dur * 0.8 ? <Pill x={pb[0]} y={pb[1] + 30} text={b.label} theme={theme} p={endP} /> : null}
    </AbsoluteFill>
  );
};

// Giro: la camera vola senza stacchi da un paese all'altro; ogni paese si accende di un colore vivo,
// il nome compare scritto sul paese e sotto salta fuori una nota (data, numero, parola chiave).
export const TourScene: React.FC<{seg: Segment; theme: Theme; countries: string}> = ({seg, theme, countries}) => {
  const features = useCountries(countries);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const stops = useMemo(() => {
    if (!features) return [];
    const norm = (x: string) => x.trim().toLowerCase();
    return (seg.stops as {name: string; note?: string}[]).map((st) => {
      const f = features.find((x) => norm(x.properties.n) === norm(st.name) || norm(shortName(x.properties.n)) === norm(st.name));
      return f ? {f, note: st.note || '', cam: frameOf(f)} : null;
    }).filter(Boolean) as {f: Feature; note: string; cam: {lon: number; lat: number; span: number}}[];
  }, [features, seg.stops]);
  if (!features || !stops.length) return null;
  const dur = (seg.end - seg.start) * fps;
  const L = dur / stops.length;
  const i = Math.min(stops.length - 1, Math.floor(frame / L));
  const u = (frame - i * L) / L;
  const cur = stops[i].cam;
  const prev = i > 0 ? {...stops[i - 1].cam, span: stops[i - 1].cam.span * 0.94} : {lon: cur.lon + cur.span * 0.25, lat: cur.lat, span: Math.min(150, cur.span * 2.6)};
  const FLY = 0.42;
  const e = Easing.inOut(Easing.cubic)(Math.min(1, u / FLY));
  const dist = Math.hypot(cur.lon - prev.lon, cur.lat - prev.lat);
  const bump = i > 0 ? 1 + 0.7 * Math.sin(Math.PI * e) * Math.min(1, dist / 45) : 1;
  const hold = Math.max(0, (u - FLY) / (1 - FLY));
  const span = Math.min(160, prev.span * Math.pow(cur.span / prev.span, e) * bump * (1 - 0.06 * hold));
  const lon = prev.lon + (cur.lon - prev.lon) * e;
  const lat = prev.lat + (cur.lat - prev.lat) * e;
  const hls: Hl[] = stops.map((st, j) => {
    const local = frame - j * L;
    const color = BRIGHT[((seg.seed || 0) + j) % BRIGHT.length];
    if (j > i) return {name: st.f.properties.n, color, amount: 0};
    return {
      name: st.f.properties.n, color, note: st.note,
      amount: interpolate(local, [L * 0.28, L * 0.42], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
      nameP: j < i ? 0 : spring({frame: local - L * 0.4, fps, config: {damping: 11, stiffness: 150}}),
      noteP: j < i ? 0 : spring({frame: local - L * 0.4 - 9, fps, config: {damping: 10, stiffness: 160}}),
    };
  });
  // scia del volo: una linea tratteggiata che parte dal paese precedente e arriva su quello nuovo
  const proj = projection(lon, lat, span, 820);
  const gp = geoPath(proj);
  const trails = stops.slice(1, i + 1).map((st, jj) => {
    const j = jj + 1;
    const a = stops[j - 1].cam, b = st.cam;
    const t = j < i ? 1 : e;
    const ip = geoInterpolate([a.lon, a.lat], [b.lon, b.lat]);
    const pts = Array.from({length: 40}, (_, q) => ip((q / 39) * Math.max(t, 0.001)));
    return {d: gp({type: 'LineString', coordinates: pts} as any) || '', head: proj(ip(Math.max(t, 0.001))) as [number, number], live: j === i && t < 1, o: j < i ? 0 : 1 - Math.min(1, Math.max(0, (u - FLY) / 0.1))};
  });
  return (
    <AbsoluteFill>
      <World features={features} lon={lon} lat={lat} span={span} cy={820} theme={theme} hls={hls} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        {trails.map((t, q) => (
          <g key={q} opacity={t.o}>
            <path d={t.d} stroke="rgba(0,0,0,0.45)" strokeWidth={14} fill="none" strokeLinecap="round" />
            <path d={t.d} stroke="white" strokeWidth={7} fill="none" strokeDasharray="22 16" strokeLinecap="round" />
            {t.live ? <circle cx={t.head[0]} cy={t.head[1]} r={16} fill="white" stroke="rgba(0,0,0,0.5)" strokeWidth={5} /> : null}
          </g>
        ))}
      </svg>
    </AbsoluteFill>
  );
};

// Atlante (Mappamondo, 14/12): UNA sola camera per tutto il video. Ogni tappa (paese) ha i suoi tempi
// (t0-t1, secondi dall'inizio del segmento): la camera vola sul paese, il paese si colora, il nome compare
// grande e poi lascia il posto agli "adesivi" (foto rotonde con etichetta) che saltano fuori sul posto
// nel momento in cui la voce li nomina. Gli adesivi delle tappe passate restano attaccati alla mappa.
type AtlasItem = {label: string; src?: string; t: number};
type AtlasStop = {name: string; t0: number; t1: number; items: AtlasItem[]; lon?: number; lat?: number; span?: number};

export const OFFS: [number, number][][] = [
  [[0, 0]],
  [[-175, -70], [175, 70]],
  [[0, -190], [-190, 120], [190, 120]],
  [[-175, -175], [175, -175], [-175, 175], [175, 175]],
];

export const Sticker: React.FC<{x: number; y: number; src?: string; label: string; p: number; size: number; tilt: number; color: string}> = ({x, y, src, label, p, size, tilt, color}) => {
  if (p <= 0.01) return null;
  const fs = Math.max(30, Math.min(58, (size * 1.5) / Math.max(6, label.length) * 1.1));
  return (
    <div style={{position: 'absolute', left: x, top: y, width: 0, height: 0}}>
      <div style={{
        position: 'absolute', left: -size / 2, top: -size / 2, width: size, height: size,
        transform: `scale(${p}) rotate(${tilt * (2 - p)}deg)`, opacity: Math.min(1, p * 2),
      }}>
        <div style={{
          width: size, height: size, borderRadius: '50%', overflow: 'hidden', background: color,
          border: `${Math.round(size * 0.045)}px solid white`, boxShadow: '0 18px 34px rgba(0,0,0,0.55)', boxSizing: 'border-box',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          {src ? <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> :
            <span style={{fontFamily: 'Anton, Montserrat', fontSize: size * 0.42, color: 'white'}}>{label.slice(0, 1)}</span>}
        </div>
        <div style={{
          position: 'absolute', left: '50%', top: size * 0.86, transform: 'translate(-50%, 0)', whiteSpace: 'nowrap',
          background: '#111', color: 'white', fontFamily: 'Anton, Montserrat', fontSize: fs, letterSpacing: 1.5,
          padding: `${fs * 0.08}px ${fs * 0.45}px`, borderRadius: fs * 0.3, border: `4px solid ${color}`,
          boxShadow: '0 8px 18px rgba(0,0,0,0.5)',
        }}>{label.toUpperCase()}</div>
      </div>
    </div>
  );
};

export const AtlasScene: React.FC<{seg: Segment; theme: Theme; countries: string}> = ({seg, theme, countries}) => {
  const features = useCountries(countries);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const stops = useMemo(() => {
    if (!features) return [];
    const norm = (x: string) => x.trim().toLowerCase();
    return (seg.stops as AtlasStop[]).map((st) => {
      const f = features.find((x) => norm(x.properties.n) === norm(st.name) || norm(shortName(x.properties.n)) === norm(st.name))
        || (st.lon != null ? features.find((x) => geoContains(x as any, [st.lon!, st.lat!])) : undefined);
      const cam = f ? frameOf(f) : {lon: st.lon || 0, lat: st.lat || 0, span: 20};
      if (st.span) cam.span = st.span;
      const anchor: [number, number] = f ? (geoPath().centroid(mainPart(f) as any) as [number, number]) : [cam.lon, cam.lat];
      return {...st, f, cam, anchor};
    });
  }, [features, seg.stops]);
  if (!features || !stops.length) return null;
  const t = frame / fps;
  let i = 0;
  while (i + 1 < stops.length && t >= stops[i + 1].t0) i++;
  const st = stops[i];
  // la camera tiene il paese nella metà alta (sotto ci sono i sottotitoli) e lascia spazio agli adesivi
  const camOf = (c: {lon: number; lat: number; span: number}) => ({...c, span: c.span * 1.25});
  const cur = camOf(st.cam);
  const prev = i > 0 ? camOf(stops[i - 1].cam) : {lon: cur.lon + 25, lat: cur.lat + 5, span: 150};
  const fly = Math.min(0.75, (st.t1 - st.t0) * 0.4);
  const u = Math.max(0, Math.min(1, (t - st.t0) / fly));
  const e = Easing.inOut(Easing.cubic)(u);
  const dist = Math.hypot(cur.lon - prev.lon, cur.lat - prev.lat);
  const bump = 1 + 0.8 * Math.sin(Math.PI * e) * Math.min(1, dist / 40);
  const hold = Math.max(0, t - st.t0 - fly);
  const span = Math.min(170, prev.span * Math.pow(cur.span / prev.span, e) * bump * (1 - Math.min(0.08, hold * 0.02)));
  const lon = prev.lon + (cur.lon - prev.lon) * e;
  const lat = prev.lat + (cur.lat - prev.lat) * e;
  const cy = 760;
  const proj = projection(lon, lat, span, cy);
  const hls: Hl[] = stops.map((s, j) => ({s, j})).filter(({s}) => s.f && t >= s.t0).map(({s, j}) => {
    const color = BRIGHT[((seg.seed || 0) + j) % BRIGHT.length];
    const lt = (t - s.t0 - fly * 0.6) * fps;
    const firstItem = s.items.length ? Math.max(s.t0 + fly, s.items[0].t) : s.t1;
    const out = interpolate(t, [firstItem - 0.05, firstItem + 0.25], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return {name: s.f!.properties.n, color, amount: interpolate(lt, [0, 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) * (s === st ? 1 : 0.55),
      // tappa che torna su un paese già visto (finale in loop): niente nome gigante sopra gli adesivi
      nameP: s === st && !stops.slice(0, j).some((p) => p.name === s.name) ? spring({frame: lt, fps, config: {damping: 11, stiffness: 160}}) * out : 0};
  });
  const zoomK = (s: typeof stops[number]) => Math.max(0.45, Math.min(1.25, (s.cam.span * 1.25) / span));
  return (
    <AbsoluteFill>
      <World features={features} lon={lon} lat={lat} span={span} cy={cy} theme={theme} hls={hls} />
      {stops.flatMap((s, j) => {
        if (t < s.t0) return [];
        const [ax, ay] = proj(s.anchor) as [number, number];
        const k = zoomK(s);
        const offs = OFFS[Math.min(OFFS.length - 1, s.items.length - 1)] || [];
        const color = BRIGHT[((seg.seed || 0) + j) % BRIGHT.length];
        return s.items.slice(0, 4).map((it, q) => {
          const p = spring({frame: (t - it.t) * fps, fps, config: {damping: 9, stiffness: 170}});
          const bob = Math.sin(t * 2.2 + q * 1.7 + j) * 6;
          const size = (s === st ? 340 : 190) * k;
          return <Sticker key={`${j}-${q}`} x={ax + offs[q][0] * k} y={(s === st ? Math.max(220, Math.min(1180, ay + offs[q][1] * k)) : ay + offs[q][1] * k) + bob}
            src={it.src} label={it.label} p={t >= it.t ? p : 0} size={size} tilt={q % 2 ? 4 : -4} color={color} />;
        });
      })}
    </AbsoluteFill>
  );
};

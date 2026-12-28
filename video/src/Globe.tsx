import React, {useEffect, useLayoutEffect, useMemo, useRef, useState} from 'react';
import {geoOrthographic, geoPath, geoInterpolate, geoDistance, geoCentroid, geoGraticule10, geoContains, geoBounds, geoArea, geoCircle} from 'd3-geo';
import {AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Segment, Theme} from './Short';
import {useCountries, shortName, mainPart, frameOf, OFFS, BRIGHT} from './MapScene';

// Mappamondo (Gio 14/12): l'atlante si svolge su un GLOBO 3D. Il rilievo (globe.jpg, equirettangolare,
// scripts/texture_globo.py) è proiettato pixel per pixel in proiezione ortografica su un canvas a metà
// risoluzione; sopra, in SVG con la stessa proiezione d3: reticolo, confini, paesi accesi, nomi e adesivi.
const W = 1080;
const H = 1920;
const CW = 810, CH = 1440; // canvas a 3/4 di risoluzione (15/12: a metà il globo sembrava sfocato)
const DEG = Math.PI / 180;

type Tex = {w: number; h: number; d: Uint8ClampedArray};
let texCache: Promise<Tex> | null = null;
const loadTex = () => {
  if (!texCache) {
    texCache = new Promise((res, rej) => {
      const img = new Image();
      img.crossOrigin = 'anonymous';
      img.onload = () => {
        const c = document.createElement('canvas');
        c.width = img.width; c.height = img.height;
        const g = c.getContext('2d')!;
        g.drawImage(img, 0, 0);
        res({w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data});
      };
      img.onerror = rej;
      img.src = staticFile('globe.jpg');
    });
  }
  return texCache;
};

const useTex = () => {
  const [tex, setTex] = useState<Tex | null>(null);
  const [handle] = useState(() => delayRender('globe texture'));
  useEffect(() => {
    loadTex().then((t) => { setTex(t); continueRender(handle); }).catch(() => continueRender(handle));
  }, [handle]);
  return tex;
};

const GlobeRaster: React.FC<{tex: Tex; lon: number; lat: number; R: number; cy: number}> = ({tex, lon, lat, R, cy}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c) return;
    const g = c.getContext('2d')!;
    const img = g.createImageData(CW, CH);
    const o = img.data;
    const SC = CW / W, r = R * SC, cx = CW / 2, cyy = cy * SC;
    const s0 = Math.sin(lat * DEG), c0 = Math.cos(lat * DEG);
    const {w, h, d} = tex;
    const y0 = Math.max(0, Math.floor(cyy - r)), y1 = Math.min(CH, Math.ceil(cyy + r));
    for (let Y = y0; Y < y1; Y++) {
      const py = (cyy - (Y + 0.5)) / r;
      const span = Math.sqrt(Math.max(0, 1 - py * py));
      const x0 = Math.max(0, Math.floor(cx - span * r)), x1 = Math.min(CW, Math.ceil(cx + span * r));
      for (let X = x0; X < x1; X++) {
        const px = ((X + 0.5) - cx) / r;
        const q = 1 - px * px - py * py;
        if (q <= 0) continue;
        const z = Math.sqrt(q);
        const phi = Math.asin(Math.max(-1, Math.min(1, z * s0 + py * c0)));
        let lam = lon * DEG + Math.atan2(px, z * c0 - py * s0);
        // coordinate nella texture (bilineare)
        let u = ((lam / (2 * Math.PI)) + 0.5) * w;
        u = ((u % w) + w) % w;
        const v = (0.5 - phi / Math.PI) * h - 0.5;
        const ui = Math.floor(u), vi = Math.max(0, Math.min(h - 2, Math.floor(v)));
        const fu = u - ui, fv = Math.max(0, Math.min(1, v - vi));
        const u2 = (ui + 1) % w;
        const i00 = (vi * w + ui) * 4, i10 = (vi * w + u2) * 4, i01 = ((vi + 1) * w + ui) * 4, i11 = ((vi + 1) * w + u2) * 4;
        // luce: bordo più scuro + un po' di luce da sinistra in alto
        const light = Math.min(1.08, 0.55 + 0.45 * z + 0.12 * (-px * 0.6 + py * 0.4));
        const k = (Y * CW + X) * 4;
        for (let ch = 0; ch < 3; ch++) {
          const a = d[i00 + ch] * (1 - fu) + d[i10 + ch] * fu;
          const b = d[i01 + ch] * (1 - fu) + d[i11 + ch] * fu;
          o[k + ch] = (a * (1 - fv) + b * fv) * light;
        }
        // bordo antialias
        const edge = Math.min(1, (1 - Math.sqrt(px * px + py * py)) * r * 1.5);
        o[k + 3] = 255 * Math.max(0, edge);
      }
    }
    g.putImageData(img, 0, 0);
  }, [tex, lon, lat, R, cy]);
  return <canvas ref={ref} width={CW} height={CH} style={{position: 'absolute', left: 0, top: 0, width: W, height: H}} />;
};

// cielo stellato fisso (deterministico)
const STARS = Array.from({length: 160}, (_, i) => {
  const a = Math.sin(i * 12.9898) * 43758.5453;
  const b = Math.sin(i * 78.233) * 12345.678;
  return {x: (a - Math.floor(a)) * W, y: (b - Math.floor(b)) * H, r: 1 + ((i * 7) % 3), o: 0.3 + ((i * 13) % 7) / 10};
});

type GItem = {label: string; src?: string; t: number; anim?: string; nota?: string; nota_t?: number; cut?: boolean; dove?: [number, number]};
// Gio 27/12 format "Grande davvero": la sagoma vera di un paese portata sopra un altro sul globo (dimensioni vere)
type GPorta = {paese: string; a: [number, number]; t?: number; dur?: number; rot?: number; nome?: string; colore?: string};
type GStop = {name: string; t0: number; t1: number; items: GItem[]; lon?: number; lat?: number; span?: number; timer?: any[][]; porta?: GPorta[]; riempi?: GRiempi; colora?: GColora[]; impatto?: GImpatto; cerchi?: GCerchio[]};
// Gio 28/12 format "spettacolo" (es. "Un asteroide cade su Roma"): l'asteroide arriva dallo spazio, flash, scossa,
// cratere che brucia; poi cerchi che si allargano dal punto d'impatto (cosa succede a ogni distanza, con scritta)
type GImpatto = {a: [number, number]; t?: number};
type GCerchio = {km: number; testo: string; colore: string; t?: number; centro?: [number, number]};
// Gio 28/12 format "mappa a colori" (es. "Dove è vietato X?"): gruppi di paesi colorati insieme, con legenda.
// I colori restano accesi fino alla fine del video (si sommano tappa dopo tappa); la legenda conta i paesi.
type GColora = {nome: string; colore: string; paesi: string[]; t?: number};
// Gio 27/12 format "Quante Italie ci stanno?": tante sagome vere di un paese che riempiono il paese della tappa, col contatore
type GRiempi = {paese: string; t?: number; dur?: number; n?: number; scritta?: string; colore?: string};
const tileCache = new Map<string, [number, number][]>();
// la sagoma da ripetere: il paese intero con le sue isole vicine (l'Italia con Sicilia e Sardegna), solo il pezzo grande se è sparso nel mondo
const sagomaDi = (f: any) => {
  const [[w], [e]] = geoBounds(f);
  return (e >= w ? e - w : 360 - w + e) < 30 ? f : mainPart(f);
};
// griglia di celle grandi quanto il paese piccolo (area vera sulla sfera): i centri che cadono dentro il paese grande,
// dal centro verso fuori. Così il numero di sagome è circa il rapporto vero delle aree.
const tilesFor = (big: any, small: any, key: string) => {
  const hit = tileCache.get(key);
  if (hit) return hit;
  const side = Math.sqrt(geoArea(small)) / DEG;  // lato della cella in gradi (all'equatore)
  const [[w, so], [e, no]] = geoBounds(big);
  const c = geoCentroid(big) as [number, number];
  const pts: [number, number][] = [];
  const e2 = e >= w ? e : e + 360;
  for (let la = so + side / 2, r = 0; la < no; la += side, r++) {
    const dlo = side / Math.max(0.15, Math.cos(la * DEG));
    for (let lo = w + dlo / 2 + (r % 2 ? dlo / 2 : 0); lo < e2; lo += dlo) {
      const p: [number, number] = [lo > 180 ? lo - 360 : lo, la];
      if (geoContains(big, p)) pts.push(p);
    }
  }
  pts.sort((a, b) => geoDistance(a, c) - geoDistance(b, c));
  const out = pts.slice(0, 140);
  tileCache.set(key, out);
  return out;
};

// rotazione sulla sfera: la sagoma si sposta lungo il cerchio massimo senza deformarsi (come prenderla e trascinarla sul mappamondo)
const v3 = ([lo, la]: number[]) => [Math.cos(la * DEG) * Math.cos(lo * DEG), Math.cos(la * DEG) * Math.sin(lo * DEG), Math.sin(la * DEG)];
const ll = (v: number[]) => [Math.atan2(v[1], v[0]) / DEG, Math.asin(Math.max(-1, Math.min(1, v[2]))) / DEG];
const rodr = (v: number[], k: number[], th: number) => {
  const c = Math.cos(th), s = Math.sin(th), d = k[0] * v[0] + k[1] * v[1] + k[2] * v[2];
  const x = [k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0]];
  return [0, 1, 2].map((q) => v[q] * c + x[q] * s + k[q] * d * (1 - c));
};
export const portaSagoma = (geom: any, from: [number, number], to: [number, number], e: number, rot = 0) => {
  const A = v3(from), Bv = v3(to);
  let ax = [A[1] * Bv[2] - A[2] * Bv[1], A[2] * Bv[0] - A[0] * Bv[2], A[0] * Bv[1] - A[1] * Bv[0]];
  const n = Math.hypot(ax[0], ax[1], ax[2]);
  const ang = Math.acos(Math.max(-1, Math.min(1, A[0] * Bv[0] + A[1] * Bv[1] + A[2] * Bv[2])));
  ax = n < 1e-9 ? [0, 0, 1] : ax.map((x) => x / n);
  const C = rodr(A, ax, ang * e);
  const tr = (p: number[]) => ll(rot ? rodr(rodr(v3(p), ax, ang * e), C, rot * e * DEG) : rodr(v3(p), ax, ang * e));
  const ring = (r: number[][]) => r.map(tr);
  const g = geom.type === 'Polygon' ? {type: 'Polygon', coordinates: geom.coordinates.map(ring)}
    : {type: 'MultiPolygon', coordinates: geom.coordinates.map((pl: number[][][]) => pl.map(ring))};
  return {type: 'Feature', properties: {}, geometry: g, centro: ll(C) as [number, number]};
};

// Gio 15/12: nei quiz un orologio lascia il tempo di rispondere prima che compaia la risposta
// Gio 15/12: nel vero o falso, alla risposta un velo verde (vero) o rosso (falso) che lascia vedere il video
const Verdict: React.FC<{b: number; t: number; fps: number; ver: string}> = ({b, t, fps, ver}) => {
  const d = t - b;
  if (d < 0 || d > 1.1) return null;
  const vero = ver === 'vero';
  const col = vero ? '34,197,94' : '239,68,68';
  const op = d < 0.08 ? d / 0.08 : Math.max(0, 1 - (d - 0.08) / 1.0);
  const st = spring({frame: d * fps, fps, config: {damping: 9, stiffness: 200}});
  const shake = vero ? 0 : Math.sin(d * 60) * 14 * Math.max(0, 1 - d * 3);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, rgba(${col},${0.18 * op}) 0%, rgba(${col},${0.42 * op}) 100%)`,
        boxShadow: `inset 0 0 0 ${18 * op}px rgba(${col},${0.9 * op})`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', opacity: Math.min(1, op * 1.6),
        transform: `translateX(${shake}px) scale(${0.4 + 0.6 * st}) rotate(${vero ? -6 : 6}deg)`}}>
        <span style={{display: 'inline-block', padding: '10px 44px', borderRadius: 28, background: `rgb(${col})`, border: '8px solid white',
          fontFamily: 'Anton, Impact, sans-serif', fontSize: 120, color: 'white', letterSpacing: 4, boxShadow: '0 12px 30px rgba(0,0,0,0.5)'}}>
          {vero ? 'VERO ✓' : 'FALSO ✗'}</span>
      </div>
    </AbsoluteFill>
  );
};

// Pannello finale degli indovina (Gio 16/12: "qualcosa di veloce"): "quante ne hai indovinate? ?/N".
// Il numero NON si dice: il "?" lampeggia, così la risposta la scrivono loro nei commenti (senza chiederlo a voce).
const SCORE_DUR = 1.8;
const ScoreCard: React.FC<{n: number; age: number; fps: number}> = ({n, age, fps}) => {
  const inS = spring({frame: age * fps, fps, config: {damping: 10, stiffness: 220}});
  const blink = 0.55 + 0.45 * Math.cos(age * 2 * Math.PI * 2.2);
  const wob = Math.sin(age * 2 * Math.PI * 1.6) * 6;
  return (
    <div style={{position: 'absolute', left: 110, right: 110, top: 380, transform: `scale(${inS}) rotate(-3deg)`, transformOrigin: '50% 40%',
      background: '#FFE54C', borderRadius: 44, border: '8px solid #111', boxShadow: '0 24px 60px rgba(0,0,0,0.6)', padding: '30px 20px 10px',
      textAlign: 'center', fontFamily: 'Anton, Impact, sans-serif', color: '#111'}}>
      <div style={{fontSize: 74, lineHeight: 1.05}}>QUANTE NE HAI<br />INDOVINATE?</div>
      <div style={{fontSize: 220, lineHeight: 1.1}}>
        <span style={{display: 'inline-block', color: '#DC2626', opacity: blink, transform: `rotate(${wob}deg)`}}>?</span>
        <span style={{fontSize: 130}}>/{n}</span>
      </div>
      <div style={{fontSize: 50, marginBottom: 10, color: '#1D4ED8'}}>SCRIVILO NEI COMMENTI!</div>
    </div>
  );
};

const QuizClock: React.FC<{a: number; b: number; t: number; fps: number; color: string; ver?: string}> = ({a, b, t, fps, color, ver}) => {
  const p = Math.min(1, Math.max(0, (t - a) / (b - a)));
  const inS = spring({frame: (t - a) * fps, fps, config: {damping: 10, stiffness: 180}});
  const out = t > b ? Math.max(0, 1 - (t - b) / 0.25) : 1;
  const sc = inS * out * (1 + 0.06 * Math.sin(t * 2 * Math.PI * 2.5));
  const r = 92, c = 2 * Math.PI * r;
  const left = Math.max(1, Math.ceil((b - t) / ((b - a) / 3)));
  return (
    <div style={{position: 'absolute', left: 475 - 130, top: 110, width: 260, height: 340, transform: `scale(${sc * 1.15})`, transformOrigin: '50% 40%'}}>
      <svg width={260} height={260}>
        <circle cx={130} cy={130} r={112} fill="white" stroke="#111" strokeWidth={6} />
        <circle cx={130} cy={130} r={r} fill="none" stroke="#E5E7EB" strokeWidth={26} />
        <circle cx={130} cy={130} r={r} fill="none" stroke={p > 0.66 ? '#EF4444' : color} strokeWidth={26} strokeLinecap="round"
          strokeDasharray={`${c * (1 - p)} ${c}`} transform="rotate(-90 130 130)" />
        <text x={130} y={162} textAnchor="middle" fontSize={96} fontWeight={900} fontFamily="Anton, Impact, sans-serif" fill="#111">{t < b ? left : '!'}</text>
      </svg>
      <div style={{position: 'absolute', left: '50%', top: 254, transform: 'translateX(-50%)', whiteSpace: 'nowrap', fontFamily: 'Anton, Impact, sans-serif', fontSize: 64, letterSpacing: 2, color: 'white',
        WebkitTextStroke: '3px #111', textShadow: '0 4px 10px rgba(0,0,0,0.6)'}}>{ver ? 'VERO O FALSO?' : 'INDOVINA!'}</div>
    </div>
  );
};

// Quanto prima della parola parte l'entrata (la caduta deve TOCCARE terra quando la voce dice il nome)
// Gio 15/12 sera, "formula B" (video test): fino a 5 cose per paese, più grandi e più sparse, come un album di figurine
const OFFS_B: [number, number][][] = [
  [[0, 0]],
  [[-210, -90], [210, 90]],
  [[0, -270], [-250, 160], [250, 160]],
  [[-230, -230], [230, -230], [-230, 230], [230, 230]],
  [[0, -400], [-290, -70], [290, -70], [-190, 320], [190, 320]],
];

// adesivo senza foto: la parola intera su 1-2 righe, grande quanto ci sta (prima: solo l'iniziale, "f" per farina colorata)
const NoPhoto: React.FC<{label: string; size: number}> = ({label, size}) => {
  const words = label.toUpperCase().split(/\s+/).filter(Boolean);
  const half = Math.ceil(words.length / 2);
  const lines = words.length > 1 && label.length > 9 ? [words.slice(0, half).join(' '), words.slice(half).join(' ')] : [words.join(' ')];
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const fs = Math.min(size * 0.3, (size * 0.82) / (longest * 0.5));
  return (
    <div style={{width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
      fontFamily: 'Anton, Montserrat', fontSize: fs, lineHeight: 1.05, color: 'white', textAlign: 'center',
      textShadow: '0 3px 8px rgba(0,0,0,0.45)'}}>
      {lines.map((l, i) => <div key={i}>{l}</div>)}
    </div>
  );
};

// Gio 17/12 — REGOLA FISSA per tutti i video: le immagini NON si sovrappongono mai.
// 1) dentro una tappa le distanze tra gli adesivi si allargano finché gli ingombri (foto + etichetta) non si toccano;
// 2) il gruppo intero si rimpicciolisce (foto e distanze insieme) se non sta nella zona sicura, poi si sposta dentro;
// 3) quando la camera va al paese successivo gli adesivi vecchi spariscono (niente collage che si accumula).
const SAFE_N = {x0: 50, x1: 900, y0: 200, y1: 1450};
const GAP = 26;
// Gio 19/12 (atlante_centrato): zona più stretta, sopra i sottotitoli e lontana dai bordi, così si vede tutto
const SAFE_C = {x0: 70, x1: 890, y0: 330, y1: 1170};
// cartografo: un solo disegno, grande e al centro dello schermo
const SAFE_K = {x0: 40, x1: 1040, y0: 300, y1: 1340};
export const layoutNoOverlap = (offs: [number, number][], size: number, ax: number, ay: number, forma: string, SAFE = SAFE_N) => {
  const fwOf = (sz: number) => sz * (forma === 'ritaglio' ? 1.3 : 1.06) + GAP;
  const fhOf = (sz: number) => sz * (forma === 'ritaglio' ? 1.32 : forma === 'cartolina' ? 1.2 : 1.16) + GAP;
  let fw = fwOf(size), fh = fhOf(size);
  // 1) allarga le distanze: per ogni coppia basta essere separati in x OPPURE in y
  let g = 1;
  for (let a = 0; a < offs.length; a++) for (let b = a + 1; b < offs.length; b++) {
    const dx = Math.abs(offs[a][0] - offs[b][0]), dy = Math.abs(offs[a][1] - offs[b][1]);
    g = Math.max(g, Math.min(dx > 0 ? fw / dx : Infinity, dy > 0 ? fh / dy : Infinity));
  }
  let pts = offs.map(([x, y]) => [x * g, y * g]);
  // 2) se il gruppo non sta nella zona sicura, rimpicciolisce tutto in proporzione (così resta senza sovrapposizioni)
  const bw = Math.max(...pts.map((p) => p[0])) - Math.min(...pts.map((p) => p[0])) + fw;
  const bh = Math.max(...pts.map((p) => p[1])) - Math.min(...pts.map((p) => p[1])) + fh;
  const f = Math.min(1, (SAFE.x1 - SAFE.x0) / bw, (SAFE.y1 - SAFE.y0) / bh);
  pts = pts.map(([x, y]) => [x * f, y * f]);
  const sz = size * f;
  fw = fwOf(sz) - GAP; fh = fhOf(sz) - GAP;
  // 3) sposta il gruppo intero (non il singolo adesivo) dentro la zona sicura
  const minx = Math.min(...pts.map((p) => p[0])) - fw / 2, maxx = Math.max(...pts.map((p) => p[0])) + fw / 2;
  const miny = Math.min(...pts.map((p) => p[1])) - fh / 2, maxy = Math.max(...pts.map((p) => p[1])) + fh / 2;
  const cx = Math.max(SAFE.x0 - minx, Math.min(SAFE.x1 - maxx, ax));
  const cy = Math.max(SAFE.y0 - miny, Math.min(SAFE.y1 - maxy, ay));
  return {size: sz, pos: pts.map(([x, y]) => [cx + x, cy + y] as [number, number])};
};

export const PRE: Record<string, number> = {pop: 0, drop: 0.38, spin: 0.1, zoom: 0.15, grande: 0.05, vietato: 0, corre: 0.1, costruisci: 0, ciak: 0, galoppo: 0.1};

// Gio 14/12: pop-up vari che "compaiono dal nulla" o "cadono dal cielo", ognuno col suo suono (clipping/sfx.py).
const PopSticker: React.FC<{x: number; y: number; it: GItem; age: number; size: number; color: string; tilt: number; fps: number;
  forma?: string; sx0?: number; sy0?: number}> = ({x, y, it, age, size, color, tilt, fps, forma = 'cerchio', sx0 = 540, sy0 = 820}) => {
  // 17/12: senza foto (Commons non l'ha trovata) niente entrata "grande": un cartellino gigante con una lettera
  // copriva mezzo schermo (feste d'Europa, sec. 22). Entra piccolo e mostra la parola intera, non solo l'iniziale.
  const anim = !it.src && it.anim === 'grande' ? 'pop' : (it.anim || 'pop');
  const pre = PRE[anim] ?? 0;
  const a = age + pre; // secondi dall'inizio dell'entrata
  if (a < 0) return null;
  let dx = 0, dy = 0, sc = 1, rot = tilt, sx = 1, op = 1, blur = 0;
  const sp = (f: number, d = 9, k = 170) => spring({frame: f * fps, fps, config: {damping: d, stiffness: k}});
  const extras: React.ReactNode[] = [];
  if (anim === 'pop') {
    sc = sp(a, 8, 220);
    // lampo ad anello + scintille
    const r = interpolate(a, [0, 0.35], [0.3, 1.25], {extrapolateRight: 'clamp'});
    const o = interpolate(a, [0, 0.35], [0.9, 0], {extrapolateRight: 'clamp'});
    extras.push(<div key="ring" style={{position: 'absolute', left: -size * r / 2 * 1.3, top: -size * r / 2 * 1.3, width: size * r * 1.3, height: size * r * 1.3,
      borderRadius: '50%', border: `${Math.max(4, size * 0.05)}px solid white`, opacity: o, boxShadow: `0 0 30px ${color}`}} />);
    for (let q = 0; q < 8; q++) {
      const ang = (q / 8) * Math.PI * 2 + 0.3;
      const dist = size * interpolate(a, [0, 0.4], [0.35, 0.95], {extrapolateRight: 'clamp'});
      extras.push(<div key={`s${q}`} style={{position: 'absolute', left: Math.cos(ang) * dist - 7, top: Math.sin(ang) * dist - 7, width: 14, height: 14,
        borderRadius: '50%', background: q % 2 ? 'white' : color, opacity: o}} />);
    }
  } else if (anim === 'drop') {
    const fall = Math.min(1, a / pre);
    dy = -(1 - fall * fall) * 1100; // gravità
    const land = a - pre;
    if (land >= 0) {
      const b = sp(land, 6, 260);
      sx = 1 + 0.18 * Math.sin(Math.min(1, land / 0.25) * Math.PI) * (1 - b * 0.5);
      sc = 1;
      dy = -Math.abs(Math.sin(land * 14)) * 40 * Math.exp(-land * 9);
      const po = interpolate(land, [0, 0.4], [0.8, 0], {extrapolateRight: 'clamp'});
      for (let q = 0; q < 6; q++) {
        const ang = Math.PI * (0.05 + 0.9 * q / 5);
        const dd = size * (0.45 + land * 1.6);
        extras.push(<div key={`d${q}`} style={{position: 'absolute', left: -Math.cos(ang) * dd - 16, top: size * 0.42 - Math.sin(ang) * dd * 0.25 - 10,
          width: 32, height: 20, borderRadius: '50%', background: 'rgba(255,255,255,0.85)', opacity: po}} />);
      }
    }
    rot = tilt + (1 - fall) * 12;
    const sh = interpolate(fall, [0, 1], [0.2, 1]);
    extras.push(<div key="sh" style={{position: 'absolute', left: -size * 0.42 * sh, top: size * 0.5 - 10, width: size * 0.84 * sh, height: 26,
      borderRadius: '50%', background: 'rgba(0,0,0,0.45)', filter: 'blur(6px)'}} />);
    blur = (1 - fall) * 4;
  } else if (anim === 'spin') {
    const p = sp(a, 10, 150);
    sc = p;
    sx = Math.cos((1 - Math.min(1, a / 0.45)) * Math.PI * 4);
    rot = tilt;
  } else if (anim === 'grande') {
    // Gio 15/12: entra ENORME al centro dello schermo, si ferma un attimo e poi vola a posarsi sul paese
    const p1 = sp(a, 11, 210);
    const fl = Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, (a - 0.5) / 0.35)));
    dx = (sx0 - x) * (1 - fl);
    dy = (sy0 - y) * (1 - fl);
    sc = p1 * (1 + 1.25 * (1 - fl));
    rot = tilt * fl;
    blur = fl > 0.15 && fl < 0.85 ? 3 : 0;
  } else if (anim === 'vietato') {
    // Gio 19/12 entrate a tema (solo se il copione le chiede): la cosa arriva, poi il cartello di divieto si disegna sopra e il timbro VIETATO cade
    sc = sp(a, 9, 220);
    const d = Math.max(0, Math.min(1, (a - 0.45) / 0.35));
    const st = a - 0.8;
    extras.push(<svg key="divieto" width={size * 1.24} height={size * 1.24} style={{position: 'absolute', left: -size * 0.62, top: -size * 0.62, overflow: 'visible', zIndex: 3}}>
      <circle cx={size * 0.62} cy={size * 0.62} r={size * 0.56} fill="none" stroke="#E53935" strokeWidth={size * 0.05} strokeOpacity={0.92} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d}
        style={{filter: 'drop-shadow(0 0 4px white)'}} />
      <line x1={size * 0.62 - size * 0.4} y1={size * 0.62 - size * 0.4} x2={size * 0.62 + size * 0.4} y2={size * 0.62 + size * 0.4} stroke="#E53935" strokeWidth={size * 0.05} strokeOpacity={0.92}
        pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - Math.max(0, Math.min(1, (a - 0.7) / 0.15))} strokeLinecap="round" />
    </svg>);
    if (st > 0) {
      const ss = 1 + 1.6 * Math.exp(-st * 14) * (st < 0.12 ? 1 : 0.4);
      extras.push(<div key="timbro" style={{position: 'absolute', left: size * 0.32, top: -size * 0.52, transform: `translate(-50%, -50%) rotate(-12deg) scale(${ss})`, zIndex: 4,
        border: `${Math.max(5, size * 0.035)}px solid #E53935`, color: '#E53935', background: 'rgba(255,255,255,0.92)', fontFamily: 'Anton, Montserrat',
        fontSize: Math.max(28, size * 0.14), letterSpacing: 3, padding: '0 16px', borderRadius: 10, opacity: Math.min(1, st / 0.06), whiteSpace: 'nowrap',
        boxShadow: '0 10px 20px rgba(0,0,0,0.45)'}}>VIETATO</div>);
    }
  } else if (anim === 'ciak') {
    // film: il riquadro entra, l'asta del ciak si chiude sopra con un colpo secco e tutto vibra
    sc = sp(a, 10, 230);
    const close = Math.min(1, Math.max(0, (a - 0.05) / 0.23));
    const ang = -38 * (1 - close * close);
    const hit = a - 0.28;
    if (hit > 0) { const sh = Math.exp(-hit * 18); dy = Math.sin(hit * 70) * 7 * sh; rot = tilt + Math.sin(hit * 55) * 1.5 * sh; }
    const fade = 1 - Math.max(0, Math.min(1, (a - 0.9) / 0.3));
    if (fade > 0) {
      const bw = size * 1.02, bh = size * 0.12;
      const stripes = Array.from({length: 7}, (_, q) => <div key={q} style={{position: 'absolute', left: q * bw / 6 - bw / 12, top: 0, width: bw / 12, height: bh,
        background: '#fff', transform: 'skewX(-30deg)'}} />);
      extras.push(<div key="ciak" style={{position: 'absolute', left: -bw / 2, top: -size * 0.5 - bh * 1.05, width: bw, height: bh, zIndex: 4, opacity: fade,
        transform: `scale(${sc})`, transformOrigin: `${bw / 2}px ${size * 0.5 + bh}px`}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: bw, height: bh, background: '#111', overflow: 'hidden', borderRadius: 4,
          transform: `rotate(${ang}deg)`, transformOrigin: '0% 100%', boxShadow: '0 6px 10px rgba(0,0,0,0.4)'}}>{stripes}</div>
      </div>);
      if (hit > 0 && hit < 0.3) extras.push(<div key="flash" style={{position: 'absolute', left: -size * 0.6, top: -size * 0.6, width: size * 1.2, height: size * 1.2,
        borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0) 60%)', opacity: 1 - hit / 0.3, zIndex: 2}} />);
    }
  } else if (anim === 'corre' || anim === 'galoppo') {
    // arriva correndo da un lato a passetti, con la polvere dietro (animali, veicoli, persone)
    const run = Easing.out(Easing.cubic)(Math.min(1, a / 0.75));
    const side = tilt >= 0 ? 1 : -1;
    dx = side * -760 * (1 - run);
    dy = -Math.abs(Math.sin(a * 22)) * 34 * (1 - run * 0.85);
    rot = tilt + Math.sin(a * 22) * 7 * (1 - run);
    sc = 1;
    op = Math.min(1, a / 0.08);
    for (let q = 0; q < 5; q++) {
      const age = a - q * 0.09;
      if (age < 0 || age > 0.9) continue;
      extras.push(<div key={`p${q}`} style={{position: 'absolute', left: -side * (size * 0.45 + q * 34 + age * 40) - 22, top: size * 0.38 - dy, width: 44 + age * 60, height: 30 + age * 30,
        borderRadius: '50%', background: 'rgba(235,225,205,0.8)', opacity: Math.max(0, 0.8 - age) * (1 - run * 0.6), filter: 'blur(3px)'}} />);
    }
  } else if (anim === 'costruisci') {
    // si costruisce a blocchi dal basso verso l'alto (case, ponti, materiali, monumenti)
    const steps = 5;
    const k = Math.min(steps, Math.floor(a / 0.11) + 1);
    const frac = Math.min(1, (a % 0.11) / 0.06);
    sc = 1 + 0.03 * Math.sin(frac * Math.PI) * (k < steps ? 1 : 0);
  } else { // zoom: arriva dalla camera
    const p = sp(a, 12, 140);
    sc = 3.2 - 2.2 * p;
    op = Math.min(1, a / 0.15);
    blur = (1 - p) * 10;
  }
  const lab = sp(a - (anim === 'grande' ? 0.85 : 0.12 + pre), 12, 200);
  // Gio 19/12: nel vero o falso la nota esce solo dopo il verdetto (nota_t), altrimenti insieme all'etichetta
  const notaLab = it.nota_t != null ? sp(a - (it.nota_t - it.t), 12, 200) : lab;
  const fs = Math.max(30, Math.min(58, (size * 1.5) / Math.max(6, it.label.length) * 1.1));
  return (
    <div style={{position: 'absolute', left: x + dx, top: y, width: 0, height: 0}}>
      {anim === 'drop' ? extras.filter((e: any) => e.key === 'sh') : null}
      <div style={{position: 'absolute', left: 0, top: dy, width: 0, height: 0}}>
        {extras.filter((e: any) => e.key !== 'sh')}
        <div style={{position: 'absolute', left: -size / 2, top: -size / 2, width: size, height: size, opacity: op,
          transform: `scale(${sc}) scaleX(${sx}) rotate(${rot}deg)`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined,
          clipPath: anim === 'costruisci' ? `inset(${(1 - Math.min(1, (Math.floor(a / 0.11) + 1) / 5)) * 100}% 0 0 0)` : undefined}}>
          {forma === 'bolla' ? <div style={{position: 'absolute', left: size / 2 - size * 0.11, top: size * 0.965, width: 0, height: 0,
            borderLeft: `${size * 0.11}px solid transparent`, borderRight: `${size * 0.11}px solid transparent`, borderTop: `${size * 0.2}px solid white`,
            filter: 'drop-shadow(0 8px 8px rgba(0,0,0,0.4))'}} /> : null}
          {forma === 'ritaglio' && it.cut && it.src ? (
            // Gio 15/12: niente adesivo, solo il soggetto scontornato con un bordo bianco da sticker e l'ombra
            <Img src={staticFile(it.src)} style={{position: 'absolute', left: -size * 0.15, top: -size * 0.25, width: size * 1.3, height: size * 1.3,
              objectFit: 'contain', filter: 'drop-shadow(0 0 3px white) drop-shadow(0 0 3px white) drop-shadow(0 0 2px white) drop-shadow(0 16px 14px rgba(0,0,0,0.6))'}} />
          ) : forma === 'pellicola' ? (
            // Gio 19/12 riquadro a tema film: fotogramma di pellicola con i fori, foto intera e centrata
            <div style={{position: 'absolute', left: -size * 0.04, top: size * 0.06, width: size * 1.08, height: size * 0.88, background: '#111', borderRadius: size * 0.04,
              boxShadow: '0 18px 34px rgba(0,0,0,0.6)', border: `${Math.round(size * 0.012)}px solid #fff`}}>
              {[0, 1].map((r) => <div key={r} style={{position: 'absolute', left: size * 0.04, right: size * 0.04, top: r ? undefined : size * 0.025, bottom: r ? size * 0.025 : undefined,
                height: size * 0.06, display: 'flex', justifyContent: 'space-between'}}>
                {Array.from({length: 9}, (_, q) => <div key={q} style={{width: size * 0.065, height: size * 0.06, background: '#f2f2f2', borderRadius: size * 0.012}} />)}
              </div>)}
              <div style={{position: 'absolute', left: size * 0.04, right: size * 0.04, top: size * 0.11, bottom: size * 0.11, overflow: 'hidden', background: color, borderRadius: size * 0.015}}>
                {it.src ? <Img src={staticFile(it.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : <NoPhoto label={it.label} size={size * 0.9} />}
              </div>
            </div>
          ) : forma === 'cartolina' ? (
            // cartolina/polaroid: foto con bordo bianco largo sotto e il nome scritto sulla carta
            <div style={{position: 'absolute', left: size * 0.02, top: -size * 0.06, width: size * 0.96, height: size * 1.14, background: '#fbf8f1',
              borderRadius: 8, boxShadow: '0 20px 36px rgba(0,0,0,0.55)', padding: size * 0.05, boxSizing: 'border-box'}}>
              <div style={{width: '100%', height: size * 0.8, overflow: 'hidden', background: color, borderRadius: 3}}>
                {it.src ? <Img src={staticFile(it.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> :
                  <NoPhoto label={it.label} size={size * 0.9} />}
              </div>
              <div style={{textAlign: 'center', fontFamily: 'Anton, Montserrat', color: '#222', fontSize: Math.min(size * 0.13, size * 1.4 / Math.max(6, it.label.length)),
                marginTop: size * 0.025, opacity: Math.min(1, lab)}}>{it.label.toUpperCase()}</div>
            </div>
          ) : (
          <div style={{width: size, height: size, borderRadius: forma === 'quadrato' ? size * 0.2 : '50%', overflow: 'hidden', background: color,
            border: forma === 'quadrato' ? `${Math.round(size * 0.06)}px solid ${color}` : `${Math.round(size * 0.045)}px solid white`,
            outline: forma === 'quadrato' ? `${Math.round(size * 0.025)}px solid white` : undefined,
            boxShadow: '0 18px 34px rgba(0,0,0,0.55)', boxSizing: 'border-box',
            display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            {it.src ? <Img src={staticFile(it.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> :
              <NoPhoto label={it.label} size={size} />}
          </div>)}
        </div>
        {it.nota && notaLab > 0.01 ? <div style={{position: 'absolute', left: size * 0.18, top: -size * 0.62, transform: `scale(${notaLab}) rotate(8deg)`,
          background: '#FFD23F', color: '#111', fontFamily: 'Anton, Montserrat', fontSize: Math.max(28, size * 0.12), padding: '4px 14px',
          borderRadius: 40, border: '4px solid white', boxShadow: '0 8px 16px rgba(0,0,0,0.45)', whiteSpace: 'nowrap'}}>{it.nota.toUpperCase()}</div> : null}
        {lab > 0.01 && forma !== 'cartolina' ? <div style={{position: 'absolute', left: 0, top: size * (forma === 'pellicola' ? 0.5 : 0.36), transform: `translate(-50%, 0) scale(${lab})`, whiteSpace: 'nowrap',
          background: '#111', color: 'white', fontFamily: 'Anton, Montserrat', fontSize: fs, letterSpacing: 1.5,
          padding: `${fs * 0.08}px ${fs * 0.45}px`, borderRadius: fs * 0.3, border: `4px solid ${color}`,
          boxShadow: '0 8px 18px rgba(0,0,0,0.5)'}}>{it.label.toUpperCase()}</div> : null}
      </div>
    </div>
  );
};

// Gio 19/12 "devi delineare la regione": inquadratura che fa stare tutta la regione nello schermo
const regionFrame = (f: any): {lon: number; lat: number; span: number} => {
  const [[w, s], [e, n]] = geoBounds(f);
  const dlon = e >= w ? e - w : 360 - w + e;
  return {lon: w + dlon / 2, lat: (s + n) / 2, span: Math.max(2.2, Math.min(30, Math.max(dlon * 1.5, (n - s) * 1.15)))};
};

// Gio 20/12: la domanda finale a tema, scritta grande parola per parola sopra lo spazio, con un piccolo rimbalzo
const DomandaFinale: React.FC<{testo: string; age: number; fps: number}> = ({testo, age, fps}) => {
  const parole = testo.split(/\s+/);
  const box = spring({frame: (age - 0.5) * fps, fps, config: {damping: 13, stiffness: 120}});
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 110, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 22px',
      opacity: Math.min(1, box * 1.4), transform: `scale(${0.7 + 0.3 * box})`}}>
      {parole.map((w, k) => {
        const p = spring({frame: (age - 0.6 - k * 0.12) * fps, fps, config: {damping: 10, stiffness: 180}});
        return <span key={k} style={{fontFamily: 'Anton, Montserrat', fontSize: 100, color: k === parole.length - 1 || /\?$/.test(w) ? '#FFD84D' : 'white',
          WebkitTextStroke: '6px rgba(0,0,0,0.75)', paintOrder: 'stroke fill', textShadow: '0 10px 24px rgba(0,0,0,0.6)', lineHeight: 1.05,
          display: 'inline-block', opacity: Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * 60}px) scale(${0.6 + 0.4 * p})`}}>{w}</span>;
      })}
    </div>
  );
};

export const GlobeScene: React.FC<{seg: Segment; theme: Theme; countries: string}> = ({seg, theme, countries}) => {
  const features = useCountries(countries);
  const tex = useTex();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const stops = useMemo(() => {
    if (!features) return [];
    const norm = (x: string) => x.trim().toLowerCase();
    return (seg.stops as GStop[]).map((st) => {
      const byName = features.find((x) => norm(x.properties.n) === norm(st.name) || norm(shortName(x.properties.n)) === norm(st.name));
      const f = byName || (st.lon != null ? features.find((x) => geoContains(x as any, [st.lon!, st.lat!])) : undefined);
      // scala "paese" (Gio 15/12): una città/regione dentro un paese -> la camera punta le sue coordinate, non il centro del paese
      const local = !byName && st.lon != null;
      const cam = f && !local ? frameOf(f) : {lon: st.lon || 0, lat: st.lat || 0, span: f ? Math.min(12, frameOf(f).span) : 20};
      if (st.span) cam.span = st.span;
      const anchor = (f && !local ? geoCentroid(mainPart(f) as any) : [cam.lon, cam.lat]) as [number, number];
      cam.lon = anchor[0]; cam.lat = anchor[1];
      // regioni delineate (interruttore montaggio.regioni_delineate): la camera inquadra tutta la regione
      const rf = local && (st as any).regione && !(seg.stops as GStop[]).some((x) => x.impatto || x.cerchi) ? ((seg.regioni || []) as any[]).find((x) => x.properties.n === (st as any).regione) : undefined;
      if (rf) {
        const fr = regionFrame(rf);
        cam.lon = fr.lon; cam.lat = fr.lat; cam.span = fr.span;
      }
      return {...st, f, cam, anchor, local, rf};
    });
  }, [features, seg.stops]);
  if (!features || !stops.length) return null;
  const t = frame / fps;
  const B = seg.formula === 'B';
  // Gio 19/12 Mappamondo: "centra le cose, che si vede tutto, non andare di fretta" (interruttore montaggio.atlante_centrato)
  const C = !!seg.centrato;
  let i = 0;
  const LEAD = 0.18; // Gio 14/12 "più fluido": la camera parte un attimo PRIMA che la voce dica il paese
  while (i + 1 < stops.length && t >= stops[i + 1].t0 - ((seg as any).fluida ? 0.45 : LEAD)) i++;
  const st = stops[i];
  // 15/12 notte: tetto a 75 gradi, se no i paesi enormi (Russia, Canada) fanno rimpicciolire il globo a una pallina
  const K = !!(seg as any).carto; // Gio 19/12 copione "cartografo": il paese riempie lo schermo, nome gigante, una immagine grande
  // Gio 27/12 riempi/porta: il paese intero deve stare tra il contatore in alto e i sottotitoli in basso (camera più lontana)
  const ATT = stops.some((s2) => s2.riempi || s2.porta);
  const IMP = stops.some((s2) => s2.impatto || s2.cerchi);  // impatto: dal cratere (pochi gradi) al pianeta intero
  const spanOf = (s: number) => IMP ? Math.min(140, Math.max(2.5, s)) : ATT ? Math.min(85, Math.max(12, s * 1.45)) : K ? Math.min(75, Math.max(9, s * 1.15)) : B ? Math.min(42, Math.max(11, s * 0.95)) : Math.min(75, Math.max(seg.regioni ? 2.5 : 14, s * 1.35));  // formula B: camera più vicina; regioni delineate: si può stare vicini alla regione
  // tempi di ogni tappa: partenza del volo (un attimo prima della voce), durata del volo, pausa
  // cartografo/controlli: la prima tappa parte quando la voce dice il paese (prima si vede il globo che gira col titolo)
  const FL = !!(seg as any).fluida;  // Gio 21/12: camera più fluida, voli morbidi e camera FERMA sul paese mentre escono gli elementi
  const tvOf = (j: number) => ((K || seg.controlli) && (stops[j] as any).tv != null ? (stops[j] as any).tv as number : null);
  const t0cOf = (j: number) => (j > 0 ? stops[j].t0 - (FL ? 0.45 : LEAD) : tvOf(0) != null ? Math.max(stops[0].t0, tvOf(0)! - 0.6) : stops[j].t0);
  const flyOf = (j: number) => FL ? (j === 0 ? Math.min(1.1, (stops[j].t1 - stops[j].t0) * 0.4) : Math.min(1.05, Math.max(0.7, (stops[j].t1 - stops[j].t0) * 0.4))) : (j === 0 ? Math.min(C ? 1.3 : 1.0, (stops[j].t1 - stops[j].t0) * 0.4) : Math.min(C ? 0.95 : 0.55, (stops[j].t1 - stops[j].t0) * 0.35)); // transizioni rapide (più calme se centrato)
  const holdOf = (j: number, tt: number) => Math.max(0, tt - t0cOf(j) - flyOf(j));
  // mai ferma: nella pausa sul paese la camera scivola piano (il globo gira) e si avvicina un po'
  // Gio 16/12: "deve sembrare casuale, si deve muovere": ogni video e ogni tappa hanno direzioni diverse
  // (numeri pseudo-casuali ma fissi per video, così ogni fotogramma del render è coerente)
  const seed = stops.reduce((a, s2) => a + [...(s2.name || '')].reduce((b, ch) => (b * 31 + ch.charCodeAt(0)) % 9973, 7), 0);
  const rnd = (k: number) => {const x = Math.sin((k + 1) * 12.9898 + seed * 78.233) * 43758.5453; return x - Math.floor(x);};
  // Gio 21/12 (regia, copione con "dove" negli elementi): nei paesi grandi la camera va da un elemento all'altro,
  // sul punto vero dove si trova, con un carrello morbido che parte un attimo prima che la voce lo nomini
  const focusOf = (j: number, tt: number) => {
    const its = (stops[j].items || []).filter((it) => it.dove);
    if (!FL || its.length < 2) return null;
    const tg = [{lon: stops[j].cam.lon, lat: stops[j].cam.lat}, ...its.map((it) => ({lon: it.dove![0], lat: it.dove![1]}))];
    let q = 0;
    its.forEach((it, n) => { if (tt >= it.t - 0.35) q = n + 1; });
    const from = tg[Math.max(0, q - 1)], to = tg[q];
    const k = q === 0 ? 1 : Math.min(1, (tt - (its[q - 1].t - 0.35)) / 0.75);
    const e = Easing.bezier(0.45, 0, 0.2, 1)(k);
    return {lon: from.lon + (to.lon - from.lon) * e, lat: from.lat + (to.lat - from.lat) * e, on: q === 0 ? 0 : q === 1 ? e : 1};
  };
  const restOf = (j: number, tt: number) => {
    const h = holdOf(j, tt);
    const sp0 = spanOf(stops[j].cam.span);
    const fo = focusOf(j, tt);
    const sp = fo ? sp0 * (1 - 0.38 * fo.on) : sp0;  // sul singolo elemento la camera si avvicina
    if (fo) return {lon: fo.lon, lat: fo.lat, span: sp * (1 - 0.04 * Easing.out(Easing.cubic)(Math.min(1, h / 0.8)))};
    const d = FL ? 0 : Math.min(1, h / 0.6) * h * sp * 0.035;  // fluida: niente scivolata, la camera si ferma sul paese
    const a = rnd(j) * 2 * Math.PI;  // direzione della scivolata, diversa a ogni tappa
    const zin = FL ? 0.04 : 0.06 + rnd(j + 50) * 0.1;  // quanto si avvicina, diverso a ogni tappa
    return {lon: stops[j].cam.lon + d * Math.cos(a), lat: stops[j].cam.lat + d * 0.6 * Math.sin(a), span: sp * (1 - Math.min(zin, FL ? Easing.out(Easing.cubic)(Math.min(1, h / 0.8)) * zin : h * 0.05))};
  };
  const cur = {lon: st.cam.lon, lat: st.cam.lat, span: spanOf(st.cam.span)};
  // si parte dal globo intero, che gira piano verso la prima tappa; il volo parte da dove la camera era davvero
  // Gio 16/12 00:12: l'animazione iniziale del globo ci deve essere SEMPRE, anche nella formula B
  const prev = i > 0 ? restOf(i - 1, t0cOf(i)) : {lon: cur.lon + 38 * Math.cos(rnd(99) * 2 * Math.PI), lat: cur.lat + 22 * Math.sin(rnd(99) * 2 * Math.PI), span: 100}  // Gio 15/12: l'intro parte SEMPRE dal globo intero nello spazio e si tuffa sul primo paese (entro 1 s)
  const fly = flyOf(i);
  const t0c = t0cOf(i);
  const u = Math.max(0, Math.min(1, (t - t0c) / fly));
  const e = FL ? Easing.bezier(0.45, 0, 0.2, 1)(u) : Easing.inOut(Easing.cubic)(u);  // fluida: partenza morbida, arrivo che rallenta piano
  const speed = i > 0 ? Math.sin(Math.PI * u) * (u < 1 ? 1 : 0) : 0; // mosso nel momento più veloce del volo
  const ip = geoInterpolate([prev.lon, prev.lat], [cur.lon, cur.lat]);
  const hold = holdOf(i, t);
  const rest = restOf(i, t);
  // Gio 20/12: nell'intro il globo non sta fermo, gira piano finché la voce non dice il primo paese
  const spinIntro = i === 0 && (K || seg.controlli) && t < t0c ? (t0c - t) * 60 : 0;  // Gio 21/12: gira più veloce (era 24 gradi/s)
  const [lon0a, lat0] = ip(e);
  const lon0 = lon0a - spinIntro;
  const dist = geoDistance([prev.lon, prev.lat], [cur.lon, cur.lat]) / DEG; // gradi di arco
  // il volo non è una linea dritta: curva un po' a destra o a sinistra (a caso), come un aereo che vira
  const curva = Math.sin(Math.PI * e) * (rnd(i + 200) < 0.5 ? -1 : 1) * Math.min(14, dist * 0.18) * (i === 0 ? 0.5 : 1);
  const lon = lon0 + (rest.lon - cur.lon) + curva * 0.5, lat = lat0 + (rest.lat - cur.lat) + curva;
  // durante il volo la camera si allontana tanto più quanto è lungo il viaggio: si vede il globo girare
  const out = Math.min(130, Math.max(prev.span, cur.span, dist * 1.5));
  const base = prev.span * Math.pow(cur.span / prev.span, e);
  const bump = Math.sin(Math.PI * e);
  const span = (base + (out - Math.max(base, 0)) * bump * (i === 0 ? 0 : 1)) * (rest.span / cur.span);
  // Gio 20/12 domanda finale: il mappamondo si allontana sempre di più e si vede lo spazio attorno
  const DQ = (seg as any).domanda as {testo: string; t: number} | undefined;
  const dq = DQ ? Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, (t - DQ.t) / 2.4))) : 0;
  const R0 = Math.min(2600000, W / (Math.max(span, 1) * DEG) * 0.95);
  const R = dq > 0 ? R0 * Math.pow(Math.min(1, 230 / R0), dq) : R0;
  const cy = C ? 600 : 760; // centrato: il paese sta più in alto, le foto al centro sotto di lui
  const proj = geoOrthographic().rotate([-lon, -lat]).scale(R).translate([W / 2, cy]).clipAngle(90).precision(0.3);
  const path = geoPath(proj);
  const center: [number, number] = [lon, lat];
  const visible = (p: [number, number]) => geoDistance(p, center) < Math.PI / 2 - 0.05;
  const zoomedOut = Math.max(dq, Math.max(0, Math.min(1, (span - 60) / 60)));
  const hl = new Map<string, {color: string; amount: number; nameP: number}>();
  stops.forEach((s, j) => {
    if (!s.f || t < s.t0 || IMP) return;  // impatto: nessun paese colorato, parlano i cerchi
    const color = s.riempi ? '#CBD5E1' : BRIGHT[((seg.seed || 0) + j) % BRIGHT.length];  // riempi: paese grigio chiaro, le sagome colorate spiccano
    const tvj = tvOf(j);
    const lt = (tvj != null ? t - tvj : t - s.t0 - fly * 0.7) * fps;
    const firstItem = s.items.length ? Math.max(s.t0 + fly, s.items[0].t) : s.t1;
    const fade = interpolate(t, [firstItem - 0.05, firstItem + 0.25], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const seen = stops.slice(0, j).some((p) => p.name === s.name);
    hl.set(s.f.properties.n, {
      color, amount: interpolate(lt, [0, 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
        // 15/12 notte: i paesi già visitati si spengono (quelli enormi di più), così il colore resta sul paese di cui si parla
        (s.local ? (s.rf ? 0.12 : 0.3) : 1) * (s === st ? (s.riempi ? 0.5 : 1) : K ? 0 : s.cam.span > 25 ? 0.22 : 0.45) * (s.riempi && s !== st ? 0 : 1),  // riempi: il paese si vede appena, le sagome spiccano // cartografo: resta colorato solo il paese di cui si parla
      nameP: s === st && !seen && (!B || K) && !s.rf ? spring({frame: lt, fps, config: {damping: 11, stiffness: 160}}) * fade : 0,
    });
  });
  // mappa a colori: paese -> colore e momento in cui si accende
  const colori = new Map<string, {col: string; t: number}>();
  const legenda: {nome: string; colore: string; n: number; t: number}[] = [];
  stops.forEach((s, j) => (s.colora || []).forEach((g) => {
    const ts = g.t != null ? g.t : t0cOf(j) + flyOf(j);
    let L = legenda.find((x) => x.nome === g.nome);
    if (!L) { L = {nome: g.nome, colore: g.colore, n: 0, t: ts}; legenda.push(L); }
    g.paesi.forEach((nm, q) => {
      const f = features.find((x) => x.properties.n.toLowerCase() === nm.toLowerCase() || shortName(x.properties.n).toLowerCase() === nm.toLowerCase());
      if (!f || colori.has(f.properties.n)) return;
      const tq = ts + q * Math.min(0.18, 1.6 / Math.max(1, g.paesi.length));  // uno dopo l'altro, a raffica
      colori.set(f.properties.n, {col: g.colore, t: tq});
      if (t >= tq) L!.n++;
    });
  }));
  const IJ = stops.findIndex((s2) => s2.impatto);
  const IMPA = IJ >= 0 ? {a: stops[IJ].impatto!.a, t: stops[IJ].impatto!.t != null ? stops[IJ].impatto!.t! : t0cOf(IJ) + flyOf(IJ) + 0.8} : null;
  const cerchi: (GCerchio & {ts: number})[] = [];
  stops.forEach((s2, j) => (s2.cerchi || []).forEach((c) => cerchi.push({...c, ts: c.t != null ? c.t : t0cOf(j) + flyOf(j), centro: c.centro || IMPA?.a})));
  const dI = IMPA ? t - IMPA.t : -1;  // secondi dall'impatto
  const scossa = IMPA && dI > 0 && dI < 0.9 ? (1 - dI / 0.9) * 26 : 0;
  const grat = path(geoGraticule10()) || '';
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #13233F 0%, #070B16 70%)', transform: scossa ? `translate(${Math.sin(t * 90) * scossa}px, ${Math.cos(t * 77) * scossa}px)` : undefined}}>
      <svg width={W} height={H} style={{position: 'absolute', opacity: 0.4 + 0.6 * zoomedOut}}>
        {STARS.map((s, k) => <circle key={k} cx={s.x} cy={s.y} r={s.r} fill="white" opacity={s.o} />)}
      </svg>
      {/* alone dell'atmosfera */}
      <div style={{position: 'absolute', left: W / 2 - R * 1.08, top: cy - R * 1.08, width: R * 2.16, height: R * 2.16, borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(120,190,255,0) 88%, rgba(120,190,255,0.45) 92.5%, rgba(120,190,255,0) 100%)'}} />
      <div style={{position: 'absolute', inset: 0, filter: speed > 0.35 && !FL ? `blur(${(speed - 0.35) * 5}px)` : undefined}}>{tex ? <GlobeRaster tex={tex} lon={lon} lat={lat} R={R} cy={cy} /> : null}</div>
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <linearGradient id="gShine" x1="0" y1="0" x2="0.4" y2="1">
            <stop offset="0" stopColor="white" stopOpacity="0.38" />
            <stop offset="0.45" stopColor="white" stopOpacity="0.05" />
            <stop offset="1" stopColor="black" stopOpacity="0.18" />
          </linearGradient>
          <filter id="gShadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="10" stdDeviation="10" floodColor="#000" floodOpacity="0.55" />
          </filter>
        </defs>
        {K ? <rect x={0} y={0} width={W} height={H} fill="#050814" fillOpacity={0.38} /> /* cartografo: il resto del mondo si abbassa, il paese spicca */ : null}
        <path d={grat} fill="none" stroke="white" strokeOpacity={0.12 + 0.1 * zoomedOut} strokeWidth={1.2} />
        {features.map((f, k) => (hl.has(f.properties.n) ? null :
          <path key={`b${k}`} d={path(f) || ''} fill="none" stroke="white" strokeOpacity={0.35} strokeWidth={1.4} strokeLinejoin="round" />))}
        {features.filter((f) => hl.has(f.properties.n)).map((f, k) => {
          const h = hl.get(f.properties.n)!;
          if (h.amount <= 0) return null;
          // Gio 15/12 "mappe troppo basiche": il paese si SOLLEVA dal globo (spessore + ombra) e il colore lascia vedere il rilievo
          const d = path(f) || '';
          const lift = 14 * h.amount;
          return <g key={`h${k}`}>
            <path d={d} transform={`translate(0, ${lift * 0.6})`} fill="#000" fillOpacity={0.35 * h.amount} style={{filter: 'blur(8px)'}} />
            <path d={d} transform={`translate(0, ${lift * 0.25})`} fill={h.color} fillOpacity={h.amount} stroke={h.color} strokeWidth={6} strokeLinejoin="round"
              style={{filter: 'brightness(0.55)'}} />
            <path d={d} transform={`translate(0, ${-lift * 0.25})`} fill={h.color} fillOpacity={0.72 * h.amount} stroke="white" strokeOpacity={h.amount}
              strokeWidth={4.5} strokeLinejoin="round" />
            <path d={d} transform={`translate(0, ${-lift * 0.25})`} fill="url(#gShine)" fillOpacity={h.amount} stroke="none" />
          </g>;
        })}
        {/* Gio 19/12: regioni delineate. Tutti i confini delle regioni del paese, e la regione di cui si parla colorata e sollevata */}
        {seg.regioni ? (seg.regioni as any[]).map((rf, k) =>
          <path key={`rb${k}`} d={path(rf) || ''} fill="none" stroke="white" strokeOpacity={0.6} strokeWidth={2.2} strokeLinejoin="round" />) : null}
        {stops.map((s, j) => {
          if (!s.rf || t < s.t0) return null;
          const color = BRIGHT[((seg.seed || 0) + j) % BRIGHT.length];
          const lt = (t - s.t0 - fly * 0.7) * fps;
          const amount = interpolate(lt, [0, 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) * (s === st ? 1 : 0.35);
          if (amount <= 0) return null;
          const d = path(s.rf) || '';
          const lift = 12 * amount * (s === st ? 1 : 0.3);
          return <g key={`rh${j}`}>
            <path d={d} transform={`translate(0, ${lift * 0.6})`} fill="#000" fillOpacity={0.35 * amount} style={{filter: 'blur(8px)'}} />
            <path d={d} transform={`translate(0, ${lift * 0.25})`} fill={color} fillOpacity={amount} stroke={color} strokeWidth={6} strokeLinejoin="round"
              style={{filter: 'brightness(0.55)'}} />
            <path d={d} transform={`translate(0, ${-lift * 0.25})`} fill={color} fillOpacity={0.72 * amount} stroke="white" strokeOpacity={amount}
              strokeWidth={4.5} strokeLinejoin="round" />
            <path d={d} transform={`translate(0, ${-lift * 0.25})`} fill="url(#gShine)" fillOpacity={amount} stroke="none" />
          </g>;
        })}
        {features.filter((f) => hl.has(f.properties.n)).map((f, k) => {
          const h = hl.get(f.properties.n)!;
          if (h.nameP <= 0.01) return null;
          const main = mainPart(f);
          const c = geoCentroid(main as any) as [number, number];
          if (!visible(c)) return null;
          const p = proj(c) as [number, number];
          const b = path.bounds(main as any);
          const name = K ? shortName(f.properties.n) : shortName(f.properties.n).toUpperCase();
          const size = K ? Math.min(230, 860 / (name.length * 0.52 * 1.3)) : Math.max(60, Math.min(170, (Math.min(b[1][0] - b[0][0], 850) * 0.85) / (name.length * 0.47)));
          // zona sicura (Gio 16/12 "centra bene le cose"): il nome sta tra x 50 e 900 e sotto la barra in alto
          const x = K ? W / 2 : Math.max(size * name.length * 0.24 + 50, Math.min(900 - size * name.length * 0.24, p[0]));
          const y = Math.max(250, Math.min(H * 0.6, p[1]));
          return (
            <g key={`n${k}`} transform={`translate(${x},${y}) scale(${K ? 1.3 - 0.3 * Math.min(1.05, h.nameP) : 0.5 + 0.5 * h.nameP})`} opacity={Math.min(1, h.nameP * 1.5)}
              style={K ? {filter: `drop-shadow(0 10px 18px rgba(0,0,0,0.6))`} : undefined}>
              <text textAnchor="middle" dominantBaseline="central" fontFamily="Anton, Montserrat" fontSize={size} fill="white"
                stroke="rgba(0,0,0,0.75)" strokeWidth={size * 0.09} paintOrder="stroke" strokeLinejoin="round" letterSpacing={size * 0.03}>{name}</text>
            </g>
          );
        })}
        {cerchi.filter((c) => c.centro && t >= c.ts).map((c, k) => {
          const e = Easing.out(Easing.cubic)(Math.min(1, (t - c.ts) / 1.1));
          const deg = (c.km / 6371) / DEG * e;
          const g = geoCircle().center(c.centro!).radius(Math.max(0.01, Math.min(179, deg))).precision(2)();
          const d = path(g as any) || '';
          const pul = 0.5 + 0.5 * Math.sin((t - c.ts) * 4);
          return <g key={`ce${k}`}>
            <path d={d} fill={c.colore} fillOpacity={0.22 + 0.06 * pul} stroke={c.colore} strokeWidth={6} strokeOpacity={0.95} strokeDasharray={e < 1 ? undefined : '18 10'} />
          </g>;
        })}
        {IMPA && dI > 0 && visible(IMPA.a) ? (() => {
          const [x, y] = proj(IMPA.a) as [number, number];
          const r = Math.max(14, 30 * Math.min(1, dI / 0.3)) * (1 + 0.15 * Math.sin(t * 9));
          return <g>
            <circle cx={x} cy={y} r={r * 3.2} fill="#FF7A1A" fillOpacity={0.25} style={{filter: 'blur(14px)'}} />
            <circle cx={x} cy={y} r={r} fill="#FFD84D" stroke="#FF4500" strokeWidth={8} />
          </g>;
        })() : null}
        {colori.size ? features.filter((f) => colori.has(f.properties.n) && t >= colori.get(f.properties.n)!.t).map((f, k) => {
          const c = colori.get(f.properties.n)!;
          const a = Math.min(1, (t - c.t) / 0.25);
          const d = path(f) || '';
          if (!d) return null;
          const lift = 10 * a;
          return <g key={`co${k}`}>
            <path d={d} transform={`translate(0, ${lift * 0.6})`} fill="#000" fillOpacity={0.3 * a} />
            <path d={d} transform={`translate(0, ${-lift * 0.3})`} fill={c.col} fillOpacity={0.88 * a} stroke="white" strokeOpacity={a} strokeWidth={2.5} strokeLinejoin="round" />
            <path d={d} transform={`translate(0, ${-lift * 0.3})`} fill="url(#gShine)" fillOpacity={a} stroke="none" />
          </g>;
        }) : null}
        {stops.map((s, j) => {
          const R1 = s.riempi;
          if (!R1 || !s.f) return null;
          const src = features.find((x) => x.properties.n.toLowerCase() === R1.paese.toLowerCase() || shortName(x.properties.n).toLowerCase() === R1.paese.toLowerCase());
          if (!src) return null;
          const small = sagomaDi(src) as any, big = mainPart(s.f) as any;
          const home = geoCentroid(small) as [number, number];
          const tiles = tilesFor(big, small, `${s.f.properties.n}|${src.properties.n}`);
          const ts = R1.t != null ? R1.t : t0cOf(j) + flyOf(j);
          const du = R1.dur || 2.6;
          const nx = stops[j + 1];
          const fine = nx ? t0cOf(j + 1) + 0.1 : 1e9;
          const op = 1 - Math.min(1, Math.max(0, (t - fine) / 0.3));
          if (t < ts || op <= 0) return null;
          const col = R1.colore || '#FF3B5C';
          return <g key={`ri${j}`} opacity={op}>
            {tiles.map((p, q) => {
              // le prime arrivano piano, poi sempre più veloci (accelera come un contatore)
              const tq = ts + du * Math.pow(q / Math.max(1, tiles.length), 0.6);
              const a = Math.min(1, Math.max(0, (t - tq) / 0.22));
              if (a <= 0) return null;
              const g = portaSagoma(small.geometry, home, p, 1);
              const d = path(g as any) || '';
              const up = (1 - Easing.out(Easing.back(2))(a)) * 40;
              return <path key={q} d={d} transform={`translate(0, ${up})`} fill={col} fillOpacity={0.85 * a} stroke="white" strokeOpacity={a} strokeWidth={2.5} strokeLinejoin="round" />;
            })}
          </g>;
        })}
        {stops.flatMap((s, j) => (s.porta || []).map((p, q) => {
          // Gio 27/12 "Grande davvero": la sagoma parte da casa sua e vola sopra il posto della tappa, con le misure vere
          const src = features.find((x) => x.properties.n.toLowerCase() === p.paese.toLowerCase() || shortName(x.properties.n).toLowerCase() === p.paese.toLowerCase());
          if (!src) return null;
          const main = mainPart(src) as any;
          const home = geoCentroid(main) as [number, number];
          const ts = p.t != null ? p.t : t0cOf(j);
          const du = p.dur || (p.t != null ? 1.3 : flyOf(j));
          const nx = stops[j + 1];
          const fine = nx ? t0cOf(j + 1) + 0.15 : 1e9;
          const op = Math.min(1, Math.max(0, (t - (ts - 0.45)) / 0.3)) * (1 - Math.min(1, Math.max(0, (t - fine) / 0.35)));
          if (op <= 0) return null;
          const e = Easing.bezier(0.45, 0, 0.2, 1)(Math.max(0, Math.min(1, (t - ts) / du)));
          const g = portaSagoma(main.geometry, home, p.a, e, p.rot || 0);
          const d = path(g as any) || '';
          if (!d) return null;
          const col = p.colore || '#FF3B5C';
          const volo = Math.sin(Math.PI * e);  // mentre vola si alza di più (ombra più lontana)
          const lift = 16 + 26 * volo;
          const c = visible(g.centro) ? (proj(g.centro) as [number, number]) : null;
          const bb = path.bounds(g as any);
          const nome = (p.nome || shortName(src.properties.n)).toUpperCase();
          const fs = Math.max(48, Math.min(120, (bb[1][0] - bb[0][0]) * 0.9 / (nome.length * 0.5)));
          const lp = spring({frame: (t - ts - du * 0.85) * fps, fps, config: {damping: 11, stiffness: 160}});
          return <g key={`po${j}-${q}`} opacity={op}>
            <path d={d} transform={`translate(0, ${lift * 0.7})`} fill="#000" fillOpacity={0.4} style={{filter: 'blur(10px)'}} />
            <path d={d} transform={`translate(0, ${-lift * 0.15})`} fill={col} stroke={col} strokeWidth={7} strokeLinejoin="round" style={{filter: 'brightness(0.5)'}} />
            <path d={d} transform={`translate(0, ${-lift * 0.5})`} fill={col} fillOpacity={0.82} stroke="white" strokeWidth={5} strokeLinejoin="round" />
            <path d={d} transform={`translate(0, ${-lift * 0.5})`} fill="url(#gShine)" stroke="none" />
            {c && lp > 0.01 ? <text x={Math.max(80, Math.min(1000, c[0]))} y={Math.max(260, Math.min(1250, c[1] - lift * 0.5))} textAnchor="middle" dominantBaseline="central"
              fontFamily="Anton, Montserrat" fontSize={fs * (0.6 + 0.4 * lp)} opacity={Math.min(1, lp * 1.5)} fill="white" stroke="rgba(0,0,0,0.75)"
              strokeWidth={fs * 0.09} paintOrder="stroke" strokeLinejoin="round" letterSpacing={fs * 0.03}>{nome}</text> : null}
          </g>;
        }))}
        {/* 15/12 notte: scala "paese" -> il nome della regione/città in alto e un punto sul posto (prima non si vedeva) */}
        {st.local && !IMP && t >= st.t0 ? (() => {
          const lp = spring({frame: (t - st.t0 - fly * 0.6) * fps, fps, config: {damping: 12, stiffness: 150}});
          const p = visible(st.anchor) ? (proj(st.anchor) as [number, number]) : null;
          const name = st.name.toUpperCase();
          const size = Math.min(120, 820 / (name.length * 0.5));
          return <g opacity={Math.min(1, lp * 1.5)}>
            {p ? <circle cx={p[0]} cy={p[1]} r={16 * lp} fill="white" stroke={BRIGHT[((seg.seed || 0) + i) % BRIGHT.length]} strokeWidth={7} /> : null}
            <text x={475} y={250} textAnchor="middle" dominantBaseline="central" fontFamily="Anton, Montserrat" fontSize={size * (0.6 + 0.4 * lp)}
              fill="white" stroke="rgba(0,0,0,0.75)" strokeWidth={size * 0.09} paintOrder="stroke" strokeLinejoin="round" letterSpacing={size * 0.03}>{name}</text>
          </g>;
        })() : null}
      </svg>
      {cerchi.filter((c) => t >= c.ts && t < c.ts + 99).map((c, k) => {
        // scritta del cerchio: in alto, una sotto l'altra, l'ultima più grande
        const ult = cerchi.filter((x) => t >= x.ts).length - 1 === k;
        const p = spring({frame: (t - c.ts - 0.3) * fps, fps, config: {damping: 12, stiffness: 160}});
        if (DQ && t > DQ.t + 0.3) return null;
        if (!ult) return null;
        return <div key={`ct${k}`} style={{position: 'absolute', left: 0, right: 0, top: 205, textAlign: 'center', opacity: Math.min(1, p * 1.5), transform: `scale(${0.6 + 0.4 * p})`}}>
          <span style={{display: 'inline-block', padding: '12px 34px', borderRadius: 26, background: 'rgba(5,10,25,0.75)', border: `5px solid ${c.colore}`,
            fontFamily: 'Anton, Montserrat', color: 'white', fontSize: 62, letterSpacing: 2}}>
            <span style={{color: '#FFD84D'}}>{Math.round(c.km).toLocaleString('it-IT')} KM</span>  {c.testo.toUpperCase()}
          </span>
        </div>;
      })}
      {IMPA && dI > -Math.min(4, IMPA.t) && dI < 0 && visible(IMPA.a) ? (() => {
        // l'asteroide si vede da subito (aggancio): lontano e piccolo, poi sempre più grande e veloce fino all'impatto
        const [x, y] = proj(IMPA.a) as [number, number];
        const AP = Math.min(4, IMPA.t);
        const k = 1 + dI / AP;  // 0 -> 1
        const e = Easing.in(Easing.cubic)(k);
        // parte DENTRO lo schermo, in alto a destra (si vede da subito), e scende verso il punto d'impatto
        const sx = W * 0.84, sy = 170;
        const ax = sx + (x - sx) * e, ay = sy + (y - sy) * e;
        const sz = 16 + 84 * e;
        return <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          <defs><linearGradient id="scia" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stopColor="#FFD84D" stopOpacity="0.95" /><stop offset="1" stopColor="#FF4500" stopOpacity="0" /></linearGradient></defs>
          <line x1={ax} y1={ay} x2={ax + (sx - x) * 0.35 + 60} y2={ay + (sy - y) * 0.35 - 90} stroke="url(#scia)" strokeWidth={sz * 1.3} strokeLinecap="round" style={{filter: 'blur(6px)'}} />
          <circle cx={ax} cy={ay} r={sz * 1.6} fill="#FF7A1A" fillOpacity={0.45} style={{filter: 'blur(12px)'}} />
          <circle cx={ax} cy={ay} r={sz} fill="#5A4A42" stroke="#FFB347" strokeWidth={6} />
          <circle cx={ax - sz * 0.3} cy={ay + sz * 0.2} r={sz * 0.25} fill="#3B302B" />
          <circle cx={ax + sz * 0.25} cy={ay - sz * 0.3} r={sz * 0.18} fill="#3B302B" />
        </svg>;
      })() : null}
      {IMPA && dI >= 0 && dI < 0.7 ? <AbsoluteFill style={{background: 'white', opacity: Math.max(0, 1 - dI / 0.7) * (dI < 0.06 ? dI / 0.06 : 1)}} /> : null}
      {legenda.length && !(DQ && t > DQ.t + 0.3) ? <div style={{position: 'absolute', left: 0, right: 0, top: 200, display: 'flex', justifyContent: 'center', gap: 22, flexWrap: 'wrap', padding: '0 60px'}}>
        {legenda.filter((L) => t >= L.t - 0.2).map((L, k) => {
          const p = spring({frame: (t - L.t + 0.2) * fps, fps, config: {damping: 12, stiffness: 170}});
          return <div key={k} style={{display: 'flex', alignItems: 'center', gap: 14, padding: '10px 24px', borderRadius: 22, background: 'rgba(5,10,25,0.72)',
            border: `4px solid ${L.colore}`, transform: `scale(${0.5 + 0.5 * p})`, opacity: Math.min(1, p * 1.5), fontFamily: 'Anton, Montserrat', color: 'white'}}>
            <div style={{width: 34, height: 34, borderRadius: 8, background: L.colore, border: '3px solid white'}} />
            <div style={{fontSize: 50, letterSpacing: 2}}>{L.nome}</div>
            <div style={{fontSize: 58, color: '#FFD84D', minWidth: 40, textAlign: 'right'}}>{L.n}</div>
          </div>;
        })}
      </div> : null}
      {stops.map((s, j) => {
        const R1 = s.riempi;
        if (!R1 || !s.f) return null;
        const src = features.find((x) => x.properties.n.toLowerCase() === R1.paese.toLowerCase() || shortName(x.properties.n).toLowerCase() === R1.paese.toLowerCase());
        if (!src) return null;
        const ts = R1.t != null ? R1.t : t0cOf(j) + flyOf(j);
        const du = R1.dur || 2.6;
        const nx = stops[j + 1];
        const fine = nx ? t0cOf(j + 1) + 0.1 : 1e9;
        if (t < ts - 0.1 || t > fine + 0.3 || (DQ && t > DQ.t + 0.3)) return null;  // alla domanda finale il contatore lascia il posto
        const tot = R1.n != null ? R1.n : Math.round(geoArea(mainPart(s.f) as any) / geoArea(sagomaDi(src) as any));
        const k = Math.min(1, Math.max(0, (t - ts) / du));
        const val = Math.round(tot * Math.pow(k, 1 / 0.6));  // stesso ritmo delle sagome che arrivano
        const done = t - (ts + du);
        const pop = done > 0 ? 1 + 0.25 * Math.exp(-done * 6) * Math.cos(done * 20) : 1;
        const out = Math.min(1, Math.max(0, (t - fine) / 0.3));
        const scr = (R1.scritta || shortName(src.properties.n)).toUpperCase();
        return <div key={`cnt${j}`} style={{position: 'absolute', left: 0, right: 0, top: 215, textAlign: 'center', opacity: 1 - out,
          transform: `scale(${pop})`, fontFamily: 'Anton, Montserrat', color: 'white', WebkitTextStroke: '7px rgba(0,0,0,0.8)', paintOrder: 'stroke fill',
          textShadow: '0 10px 24px rgba(0,0,0,0.6)', lineHeight: 1}}>
          <div style={{fontSize: 170, color: done > 0 ? '#FFD84D' : 'white'}}>{val}</div>
          <div style={{fontSize: 64, letterSpacing: 3}}>{scr}</div>
        </div>;
      })}
      {stops.flatMap((s, j) => {
        if (t < s.t0 || (!C && !visible(s.anchor))) return [];
        // 15/12 notte: al ritorno sullo stesso paese (loop) l'adesivo vecchio sparisce quando esce quello nuovo, niente doppioni
        const again = stops.slice(j + 1).find((p) => p.name === s.name);
        if (again && t >= (again.items[0]?.t ?? again.t0) - 0.1) return [];
        let [ax, ay] = proj(s.anchor) as [number, number];
        // paese piccolo (Corea, Bhutan...): l'adesivo non lo copre, sta sopra con una linea che lo indica
        let pin: [number, number] | null = null;
        if (C) {
          ax = 480; ay = 860; // tutte le foto della tappa al centro dello schermo, sempre intere
        } else if (s.f) {
          const bb = path.bounds(mainPart(s.f) as any);
          const bw = bb[1][0] - bb[0][0], bh = bb[1][1] - bb[0][1];
          if (s === st && bw < 300 && bh < 420) {
            pin = [ax, ay];
            ay = ay - bh / 2 - 260;
          }
        }
        // gli adesivi seguono lo zoom (più piccoli quando la camera si allontana) e si inclinano verso il bordo del globo
        const k = C ? 1 : Math.max(0.35, Math.min(1.2, spanOf(s.cam.span) / span));
        const depth = C ? 1 : Math.cos(geoDistance(s.anchor, center));
        const OF = B ? OFFS_B : OFFS;
        const nAll = Math.min(B ? 5 : 4, s.items.length);
        // Gio 19/12 (copione "una_alla_volta"): una sola foto per volta, grande al centro; la successiva prende il suo posto
        const UNO = !!(seg as any).uno;
        const curQ = UNO ? Math.max(0, s.items.slice(0, nAll).reduce((m, it, q) => (t >= it.t - 0.05 ? q : m), 0)) : -1;
        const nIt = UNO ? 1 : nAll;
        const offs = OF[Math.min(OF.length - 1, nIt - 1)] || [];
        const color = BRIGHT[((seg.seed || 0) + j) % BRIGHT.length];
        const lines = pin && s.items.length && t >= s.items[0].t - 0.4 ? [<svg key={`pin${j}`} width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          <line x1={pin[0]} y1={pin[1]} x2={ax} y2={ay} stroke="white" strokeWidth={6} strokeDasharray="14 10" strokeLinecap="round" />
          <circle cx={pin[0]} cy={pin[1]} r={14} fill={color} stroke="white" strokeWidth={5} />
        </svg>] : [];
        // Gio 17/12: gli adesivi della tappa precedente escono (si rimpiccioliscono e svaniscono) appena la camera riparte
        const nxt = stops[j + 1];
        const leave = s === st || !nxt ? 0 : Math.max(0, Math.min(1, (t - (nxt.t0 - LEAD - 0.1)) / 0.3));
        if (s !== st && (leave >= 1 || stops.indexOf(st) < j)) return lines;
        if (DQ && t >= DQ.t + 0.6) return lines;  // domanda finale: le immagini lasciano il posto alla scritta
        const big = K ? (nIt <= 1 ? 760 : nIt === 2 ? 540 : nIt === 3 ? 440 : 380) : C ?  // Gio 21/12: più elementi insieme = più piccoli, tutti interi
          (nIt <= 1 ? 520 : nIt === 2 ? 430 : nIt === 3 ? 380 : 340) : (B ? (nIt <= 2 ? 480 : nIt === 3 ? 420 : nIt === 4 ? 360 : 320) : 340) * k * (0.6 + 0.4 * depth);
        let lay = layoutNoOverlap(offs.slice(0, nIt).map(([x, y]) => [x * k, y * k] as [number, number]), big, K ? W / 2 : ax, K ? 820 : ay, seg.stile || 'cerchio', K ? SAFE_K : C ? SAFE_C : SAFE_N);
        // Gio 21/12 (regia, elementi con "dove"): ogni adesivo sta vicino al suo posto vero (spillo tratteggiato),
        // senza sovrapporsi agli altri; la camera intanto va da un elemento all'altro (focusOf)
        const dv = FL && !UNO && !K && !C && s.items.slice(0, nIt).filter((x) => x.dove).length >= 2 && s.items.slice(0, nIt).every((x) => !x.dove || visible(x.dove));
        const pts = dv ? s.items.slice(0, nIt).map((x) => (x.dove ? proj(x.dove) as [number, number] : [ax, ay] as [number, number])) : [];
        if (dv) {
          // in fila sopra i punti (ordinati da ovest a est), mai sotto: sotto ci sono i sottotitoli
          const ord = pts.map((p, q) => [p[0], q] as [number, number]).sort((a, b) => a[0] - b[0]).map(([, q]) => q);
          const rank = pts.map((_, q) => ord.indexOf(q));
          const mx = pts.reduce((m, p) => m + p[0], 0) / pts.length, top = Math.min(...pts.map((p) => p[1]));
          lay = layoutNoOverlap(rank.map((r) => [(r - (pts.length - 1) / 2) * big * 1.2, 0] as [number, number]), big, mx, top - big * 0.85, seg.stile || 'cerchio', {x0: 95, x1: 950, y0: 230, y1: 1180});
        }
        const spilli = dv ? [<svg key={`dv${j}`} width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          {s.items.slice(0, nIt).map((x, q) => t >= x.t && x.dove ? <g key={q} opacity={Math.min(1, (t - x.t) / 0.25) * (1 - Math.min(1, leave * 3))}>
            <line x1={pts[q][0]} y1={pts[q][1]} x2={lay.pos[q][0]} y2={lay.pos[q][1] + lay.size * 0.5} stroke="white" strokeWidth={5} strokeDasharray="12 9" strokeLinecap="round" />
            <circle cx={pts[q][0]} cy={pts[q][1]} r={12} fill={color} stroke="white" strokeWidth={5} />
          </g> : null)}
        </svg>] : [];
        const ex = Easing.in(Easing.cubic)(leave);
        const shown = UNO ? [[s.items[curQ], curQ] as [GItem, number]] : s.items.slice(0, nIt).map((it, q) => [it, q] as [GItem, number]);
        return [...lines, ...spilli, ...shown.map(([it, qq], q) => {
          const bob = Math.sin(t * 2.2 + q * 1.7 + j) * 6;
          const [px, py] = lay.pos[q];
          // cartografo: dietro al disegno un alone del colore del paese e un'ombra morbida a terra che segue il galleggiare
          const ga = K ? Math.min(1, Math.max(0, (t - it.t) / 0.3)) : 0;
          return <div key={`${j}-${qq}`} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity: 1 - ex,
            transform: `scale(${1 - 0.6 * ex})`, transformOrigin: `${px}px ${py}px`}}>
            {ga > 0 ? <div style={{position: 'absolute', left: px - lay.size * 0.75, top: py - lay.size * 0.75, width: lay.size * 1.5, height: lay.size * 1.5, borderRadius: '50%',
              background: `radial-gradient(circle, ${color}AA 0%, ${color}44 38%, rgba(0,0,0,0) 68%)`, opacity: ga, transform: `scale(${0.7 + 0.3 * ga})`}} /> : null}
            {ga > 0 ? <div style={{position: 'absolute', left: px - lay.size * 0.34, top: py + lay.size * 0.56, width: lay.size * 0.68, height: lay.size * 0.1, borderRadius: '50%',
              background: 'rgba(0,0,0,0.55)', filter: 'blur(12px)', opacity: ga * (1 - bob / 30), transform: `scaleX(${1 - bob / 40})`}} /> : null}
            <PopSticker x={px} y={py + bob}
              it={it} age={t - it.t} size={lay.size} tilt={(q % 2 ? 4 : -4) * (seg.stile === 'cartolina' ? 2 : 1)} color={color} fps={fps}
              forma={seg.stile || 'cerchio'} sx0={W / 2} sy0={H * 0.42} />
          </div>;
        })];
      })}
      {(seg as any).intro && t < (seg as any).intro.t1 + 0.35 ? (() => {  // Gio 20/12: il titolo dell'intro scritto animato sullo schermo
        const IN = (seg as any).intro as {testo: string; t1: number};
        const out = Math.max(0, Math.min(1, (t - IN.t1) / 0.35));
        return <div style={{position: 'absolute', inset: 0, opacity: 1 - out, transform: `scale(${1 + 0.25 * out})`}}><DomandaFinale testo={IN.testo} age={t + 0.45} fps={fps} /></div>;
      })() : null}
      {DQ && t >= DQ.t ? <DomandaFinale testo={DQ.testo} age={t - DQ.t} fps={fps} /> : null}
      {stops.flatMap((s, j) => (s.timer || []).filter(([a, b]) => t >= a && t <= b + 0.3).map(([a, b, ver], q) =>
        <QuizClock key={`clk${j}-${q}`} a={a} b={b} t={t} fps={fps} color="#22C55E" ver={ver} />))}
      {stops.flatMap((s, j) => (s.timer || []).filter((x) => x[2] && t >= x[1] && t <= x[1] + 1.1).map(([, b, ver], q) =>
        <Verdict key={`ver${j}-${q}`} b={b} t={t} fps={fps} ver={ver} />))}
      {(() => {  // Gio 16/12: negli indovina, alla fine "quante ne hai indovinate?"
        const nq = stops.reduce((a, s2) => a + (s2.timer || []).filter((x) => !x[2]).length, 0);
        const dur = seg.end - seg.start;
        return nq >= 2 && t >= dur - SCORE_DUR ? <ScoreCard n={nq} age={t - (dur - SCORE_DUR)} fps={fps} /> : null;
      })()}
    </AbsoluteFill>
  );
};

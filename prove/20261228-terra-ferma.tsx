// "E se la Terra smettesse di girare?" (Mappamondo, notte 28/12). Globo vero disegnato pixel per pixel: colore NASA +
// rilievo e fondali veri (rilievo-mondo.png, rilievo-italia.png). Il mare è una superficie: livello = s * (C - A cos²lat),
// cioè gli oceani che scivolano ai poli quando la rotazione finisce (simulazione Esri, W. Fraczek 2010).
import React, {useEffect, useLayoutEffect, useMemo, useRef, useState} from 'react';
import {AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile} from 'remotion';
import {geoOrthographic, geoPath} from 'd3-geo';
import {SuMisuraProps, W, H, useT, tra, molla, quando} from './kit';
import {caso} from './scena';
import {CopertinaProps, Titolone} from './copertina';
import {Omino} from './omino';

const CW = 810, CH = 1440, DEG = Math.PI / 180, CX = 540;
const C0 = 11685, A0 = 21385; // costanti della simulazione: stesso volume d'acqua di oggi
type Tex = {w: number; h: number; d: Uint8ClampedArray};
type Dati = {c: Tex; c2: Tex; e: Tex; it: Tex; paesi: any[]};
const IT = {lon0: 5.7, lon1: 22, lat0: 33, lat1: 48.9};

const img = (src: string, w?: number) => new Promise<Tex>((ok, no) => {
  const i = new Image();
  i.onload = () => {
    const c = document.createElement('canvas'); c.width = w || i.width; c.height = w ? Math.round(i.height * w / i.width) : i.height;
    const g = c.getContext('2d', {willReadFrequently: true})!; g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, c.width, c.height);
    ok({w: c.width, h: c.height, d: g.getImageData(0, 0, c.width, c.height).data});
  };
  i.onerror = no; i.src = staticFile(src);
});
let cache: Promise<Dati> | null = null;
const carica = () => cache || (cache = Promise.all([img('globe.jpg', 4096), img('globe.jpg'), img('rilievo-mondo.png'), img('rilievo-italia.png'),
  fetch(staticFile('countries.json')).then((r) => r.json())]).then(([c, c2, e, it, p]) => ({c, c2, e, it, paesi: p.features})));

type Cam = {lon: number; lat: number; R: number; cy: number};
type Sole = [number, number, number];

const Globo: React.FC<{d: Dati; cam: Cam; s: number; sole: Sole; notte: number; onda: number}> = ({d, cam, s, sole, notte, onda}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const cv = ref.current; if (!cv) return;
    const g = cv.getContext('2d')!; const im = g.createImageData(CW, CH), o = im.data;
    const SC = CW / W, r = cam.R * SC, cx = CX * SC, cy = cam.cy * SC, s0 = Math.sin(cam.lat * DEG), c0 = Math.cos(cam.lat * DEG);
    const vicino = cam.R > 1300, T = vicino ? d.c2 : d.c, E = d.e, I = d.it;
    const y0 = Math.max(0, Math.floor(cy - r)), y1 = Math.min(CH, Math.ceil(cy + r));
    for (let Y = y0; Y < y1; Y++) {
      const py = (cy - Y - 0.5) / r, sp = Math.sqrt(Math.max(0, 1 - py * py));
      const x0 = Math.max(0, Math.floor(cx - sp * r)), x1 = Math.min(CW, Math.ceil(cx + sp * r));
      for (let X = x0; X < x1; X++) {
        const px = (X + 0.5 - cx) / r, q = 1 - px * px - py * py; if (q <= 0) continue;
        const z = Math.sqrt(q), sf = z * s0 + py * c0, phi = Math.asin(sf < -1 ? -1 : sf > 1 ? 1 : sf);
        let lam = cam.lon + Math.atan2(px, z * c0 - py * s0) / DEG; lam = ((lam + 180) % 360 + 360) % 360 - 180;
        const la = phi / DEG;
        // colore (bilineare)
        let u = (lam + 180) / 360 * T.w - 0.5, v = (90 - la) / 180 * T.h - 0.5; if (u < 0) u += T.w;
        let ui = u | 0, vi = v < 0 ? 0 : v > T.h - 2 ? T.h - 2 : v | 0, fu = u - ui, fv = v - vi; if (fv < 0) fv = 0;
        let u2 = ui + 1 >= T.w ? 0 : ui + 1, td = T.d, a = (vi * T.w + ui) * 4, b = (vi * T.w + u2) * 4, c = a + T.w * 4, e = b + T.w * 4;
        const w1 = (1 - fu) * (1 - fv), w2 = fu * (1 - fv), w3 = (1 - fu) * fv, w4 = fu * fv;
        let R_ = td[a] * w1 + td[b] * w2 + td[c] * w3 + td[e] * w4, G_ = td[a + 1] * w1 + td[b + 1] * w2 + td[c + 1] * w3 + td[e + 1] * w4, B_ = td[a + 2] * w1 + td[b + 2] * w2 + td[c + 2] * w3 + td[e + 2] * w4;
        const blu = B_ > R_ * 1.18 + 3;
        let spec = 0;
        {
          // rilievo: tabella dell'Italia se siamo vicini, altrimenti il mondo
          const dentro = vicino && lam > IT.lon0 + 0.05 && lam < IT.lon1 - 0.05 && la > IT.lat0 + 0.05 && la < IT.lat1 - 0.05;
          const M = dentro ? I : E;
          let uu = dentro ? (lam - IT.lon0) / (IT.lon1 - IT.lon0) * M.w - 0.5 : (lam + 180) / 360 * M.w - 0.5;
          const vv = dentro ? (IT.lat1 - la) / (IT.lat1 - IT.lat0) * M.h - 0.5 : (90 - la) / 180 * M.h - 0.5; if (uu < 0) uu += M.w;
          const i0 = uu | 0, j0 = vv < 0 ? 0 : vv > M.h - 2 ? M.h - 2 : vv | 0, gx = uu - i0, gy = vv - j0 < 0 ? 0 : vv - j0, i1 = i0 + 1 >= M.w ? 0 : i0 + 1, m = M.d;
          const p = (j0 * M.w + i0) * 4, p2 = (j0 * M.w + i1) * 4, p3 = p + M.w * 4, p4 = p2 + M.w * 4;
          const q1 = (1 - gx) * (1 - gy), q2 = gx * (1 - gy), q3 = (1 - gx) * gy, q4 = gx * gy;
          let el = (m[p] * 256 + m[p + 1]) * q1 + (m[p2] * 256 + m[p2 + 1]) * q2 + (m[p3] * 256 + m[p3 + 1]) * q3 + (m[p4] * 256 + m[p4 + 1]) * q4 - 12000;
          const sh = (m[p + 2] * q1 + m[p2 + 2] * q2 + m[p3 + 2] * q3 + m[p4 + 2] * q4) / 128;
          const mare0 = blu && el < 25; if (!mare0 && el < 5) el = 5;
          const cl = Math.cos(phi), D = s * (C0 - A0 * cl * cl), dd = D - el;
          if (s > 0 && dd > 0 || s <= 0 && mare0) {
            const k = Math.min(1, Math.log(1 + Math.max(0, dd) / 90) / 4.1);
            const mr = 62 * (1 - k) + 9 * k, mg = 158 * (1 - k) + 46 * k, mb = 196 * (1 - k) + 112 * k, mix = mare0 ? 0.62 : 0.93;
            // la terra appena sommersa si intravede ancora
            R_ = R_ * (1 - mix) + mr * mix; G_ = G_ * (1 - mix) + mg * mix; B_ = B_ * (1 - mix) + mb * mix;
            if (s > 0 && dd < 45 + 260 * onda) { const h = (1 - dd / (45 + 260 * onda)) * (0.25 + 0.6 * onda); R_ += (235 - R_) * h; G_ += (248 - G_) * h; B_ += (252 - B_) * h; }
            spec = 1;
          } else if (mare0) {
            // fondale all'asciutto: sabbia chiara sulle piattaforme, bruno nelle pianure profonde
            const k = Math.min(1, -el / 6200), um = Math.max(0, 1 + dd / 500) * 0.35, sm = 0.42 + 0.58 * sh;
            R_ = (226 * (1 - k) + 150 * k) * sm * (1 - um); G_ = (196 * (1 - k) + 108 * k) * sm * (1 - um); B_ = (138 * (1 - k) + 74 * k) * sm * (1 - um * 0.7);
          } else { const sm = 0.7 + 0.34 * sh; R_ = R_ * sm * 0.98; G_ = G_ * sm * 0.98; B_ = B_ * sm * 0.95; }
        }
        // luce: sole in coordinate della camera
        const nl = px * sole[0] + py * sole[1] + z * sole[2];
        let L = notte > 0 ? (1 - notte) * (0.5 + 0.62 * Math.max(0, nl)) + notte * (0.13 + 1.05 * Math.max(0, Math.min(1, nl * 1.6 + 0.1))) : 0.5 + 0.62 * Math.max(0, nl);
        if (spec) { const h = Math.max(0, 2 * nl * z - sole[2]); spec = Math.pow(h, 26) * 95 * (nl > 0 ? 1 : 0); }
        const rim = Math.pow(1 - z, 3.2) * (notte > 0 ? Math.max(0.12, Math.min(1, nl * 2 + 0.3)) : 1);
        const k = (Y * CW + X) * 4;
        o[k] = R_ * L + spec + (120 - R_ * L) * rim * 0.85; o[k + 1] = G_ * L + spec + (185 - G_ * L) * rim * 0.85; o[k + 2] = B_ * L + spec + (255 - B_ * L) * rim * 0.85;
        o[k + 3] = 255 * Math.max(0, Math.min(1, (1 - Math.sqrt(px * px + py * py)) * r));
      }
    }
    g.putImageData(im, 0, 0);
  });
  return <canvas ref={ref} width={CW} height={CH} style={{position: 'absolute', left: 0, top: 0, width: W, height: H}} />;
};

const io = Easing.inOut(Easing.cubic);
/** valore tra chiavi [secondo, valore], morbido */
const K = (t: number, k: [number, number][], e = io) => interpolate(t, k.map((x) => x[0]), k.map((x) => x[1]), {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

const Etichetta: React.FC<{x: number; y: number; p: number; testo: string; col?: string; size?: number; sotto?: string}> = ({x, y, p, testo, col = '#FFE54C', size = 64, sotto}) =>
  p <= 0.01 ? null : <div style={{position: 'absolute', left: x - 500, top: y, width: 1000, textAlign: 'center', transform: `scale(${0.5 + 0.5 * p})`, opacity: Math.min(1, p * 1.6)}}>
    <span style={{fontFamily: 'Anton', fontSize: size, color: col, letterSpacing: 2, WebkitTextStroke: '12px #07101F', paintOrder: 'stroke fill', textShadow: '0 8px 20px rgba(0,0,0,.6)', lineHeight: 1.1, whiteSpace: 'nowrap'}}>{testo}</span>
    {sotto ? <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size * 0.5, color: '#fff', WebkitTextStroke: '9px #07101F', paintOrder: 'stroke fill'}}>{sotto}</div> : null}
  </div>;

// ------------------------------------------------------------------------------------------------ la strada di Roma
const Casa: React.FC<{c: string; w: number; h: number; tetto: string}> = ({c, w, h, tetto}) => <g>
  <rect x={-w / 2} y={-h} width={w} height={h} fill={c} stroke="#2B1B17" strokeWidth={6} />
  <rect x={-w / 2} y={-h} width={w * 0.2} height={h} fill="#7A3A1C" opacity={0.18} />
  <path d={`M${-w / 2 - 14},${-h} L${-w / 2 + 16},${-h - 44} L${w / 2 - 16},${-h - 44} L${w / 2 + 14},${-h} Z`} fill={tetto} stroke="#2B1B17" strokeWidth={6} strokeLinejoin="round" />
  {Array.from({length: Math.floor(h / 95)}).flatMap((_, r) => [-1, 0, 1].map((k) => <g key={`${r}${k}`} transform={`translate(${k * w * 0.29},${-h + 40 + r * 92})`}>
    <rect x={-17} y={-14} width={34} height={50} fill={(r + k) % 2 ? '#FFE9A8' : '#7EA7C4'} stroke="#2B1B17" strokeWidth={4} />
    <rect x={-31} y={-14} width={14} height={50} fill="#4F7A4C" stroke="#2B1B17" strokeWidth={3} /><rect x={17} y={-14} width={14} height={50} fill="#4F7A4C" stroke="#2B1B17" strokeWidth={3} />
  </g>))}
  <rect x={-20} y={-60} width={40} height={60} fill="#6B3F26" stroke="#2B1B17" strokeWidth={5} />
</g>;
const Pino: React.FC<{k?: number}> = ({k = 1}) => <g transform={`scale(${k})`}>
  <path d="M-10,0 C-6,-90 -8,-150 -4,-210 L10,-210 C8,-150 12,-90 14,0 Z" fill="#7A4E2E" stroke="#2B1B17" strokeWidth={6} />
  <path d="M0,-190 L-60,-240 M4,-190 L62,-244" stroke="#2B1B17" strokeWidth={10} strokeLinecap="round" />
  <path d="M-140,-232 C-150,-290 -80,-318 -40,-306 C-10,-340 60,-336 76,-304 C130,-312 156,-268 138,-234 C90,-222 -90,-220 -140,-232 Z" fill="#3F7D3C" stroke="#2B1B17" strokeWidth={6} strokeLinejoin="round" />
  <path d="M-110,-262 C-90,-292 -50,-296 -30,-284 M10,-300 C40,-314 64,-300 70,-288" stroke="#77B255" strokeWidth={12} strokeLinecap="round" fill="none" />
</g>;
const Colosseo: React.FC = () => <g>
  <path d="M-330,0 L-318,-300 C-200,-330 -60,-338 20,-330 L40,-250 L150,-240 L170,-160 L330,-150 L336,0 Z" fill="#E0BC8C" stroke="#2B1B17" strokeWidth={7} strokeLinejoin="round" />
  <path d="M-330,0 L-318,-300 L-262,-312 L-268,0 Z" fill="#A66A3C" opacity={0.35} />
  {[0, 1, 2].map((r) => Array.from({length: 11}).map((_, i) => {
    const x = -290 + i * 57, y = -30 - r * 92; if (r === 2 && x > 0 || r === 1 && x > 140) return null;
    return <path key={`${r}-${i}`} d={`M${x - 17},${y + 22} V${y - 22} A17,17 0 0 1 ${x + 17},${y - 22} V${y + 22} Z`} fill="#6E4028" stroke="#2B1B17" strokeWidth={4} />;
  }))}
  <path d="M-326,-92 H334 M-322,-184 H168" stroke="#2B1B17" strokeWidth={5} />
</g>;

const Strada: React.FC<{t: number; a: number; tc: number; ta: number; tm: number}> = ({t, a, tc, ta, tm}) => {
  // oggetto che si stacca da terra al secondo `da` e parte verso est (destra), ruotando
  const vola = (da: number, x: number, y: number, seme: number, el: React.ReactNode, forza = 1) => {
    const q = Math.max(0, t - da), trema = q <= 0 && t > da - 0.5 ? Math.sin(t * 70 + seme) * 4 : 0;
    const vx = (300 * q * q + 130 * q) * forza, vy = -170 * q * (0.6 + caso(seme)) - 40 * q * q;
    return <g key={seme} transform={`translate(${x + vx + trema},${y + vy}) rotate(${q * q * 16 * (0.5 + caso(seme + 3)) + q * 14})`}>{el}</g>;
  };
  const G = 1130, om = tc - 0.15, q = Math.max(0, t - om);
  const onda = tra(t, tm - 0.1, tm + 1.7, Easing.in(Easing.quad));
  const vento = t > tc - 0.2 ? 1 : 0.0;
  const sc = 1.1 - 0.1 * tra(t, a, a + 2.5);
  const scossa = t > tc ? 9 : 0;
  return <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute'}}>
    <defs>
      <linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2E7FD0" /><stop offset="0.6" stopColor="#A9DBF7" /><stop offset="1" stopColor="#FFE8BE" /></linearGradient>
      <linearGradient id="mr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5CC7E8" /><stop offset="1" stopColor="#0C4C86" /></linearGradient>
      <linearGradient id="tr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#D9B98A" /><stop offset="1" stopColor="#8C6239" /></linearGradient>
    </defs>
    <g transform={`translate(540,1000) scale(${sc}) translate(${-540 + Math.sin(t * 61) * scossa},${-1000 + Math.cos(t * 53) * scossa})`}>
      <rect x={-200} y={-200} width={1500} height={1500} fill="url(#ci)" />
      <circle cx={860} cy={260} r={150} fill="#FFF3B0" opacity={0.35} /><circle cx={860} cy={260} r={84} fill="#FFF3B0" />
      {[[120, 300, 1], [620, 430, 0.8], [330, 170, 0.7]].map(([x, y, k], i) => <g key={i} transform={`translate(${x + Math.max(0, t - tc) * 900 * k + (t - a) * 14},${y}) scale(${k})`} fill="#fff" opacity={0.95}>
        <ellipse rx={110} ry={34} /><circle cx={-40} cy={-22} r={42} /><circle cx={26} cy={-34} r={54} /></g>)}
      <path d="M-200,960 C60,880 200,930 420,890 C700,850 900,930 1300,880 L1300,1200 L-200,1200 Z" fill="#8FB36A" />
      {vola(tc + 0.55, 660, G - 60, 1, <Colosseo />, 0.55)}
      <rect x={-200} y={G - 62} width={1500} height={900} fill="url(#tr)" /><path d={`M-200,${G - 62} H1300`} stroke="#2B1B17" strokeWidth={6} />
      {Array.from({length: 26}).map((_, i) => <ellipse key={i} cx={caso(i) * 1300 - 100} cy={G + 10 + caso(i + 50) * 420} rx={34 + caso(i + 9) * 26} ry={9} fill="#7A5330" opacity={0.35} />)}
      {vola(ta + 0.1, 985, G - 40, 2, <Pino k={1.25} />)}
      {vola(tc, 170, G - 50, 3, <Casa c="#F0A868" w={250} h={420} tetto="#B5482E" />)}
      {vola(tc + 0.28, 420, G - 50, 4, <Casa c="#F6D9A2" w={200} h={310} tetto="#C65A3A" />)}
      {vola(ta, 50, G - 20, 5, <Pino k={1.1} />)}
      {vola(ta + 0.25, 560, G - 10, 6, <Pino k={0.8} />)}
      <g transform={`translate(${600 + 60 * q + 14 * q * q},${G + 20 - 190 * q + 26 * q * q + Math.sin(t * 5) * 14 * Math.min(1, q)}) rotate(${Math.min(1, q) * 42 + Math.sin(t * 6) * 9 * Math.min(1, q)}) scale(1.05)`}>
        <Omino t={t} posa={q > 0 ? 'vola' : 'fermo'} umore={q > 0 ? 'spavento' : 'felice'} aspetto={{maglia: '#E5533D', capelli: '#3A2318'}} /></g>
      {/* linee di velocità: la Terra corre già adesso */}
      {Array.from({length: 22}).map((_, i) => { const v = 1500 + caso(i) * 1300, x = ((caso(i + 7) * 1700 + (t - a) * v) % 1900) - 400;
        return <rect key={i} x={x} y={180 + caso(i + 20) * 1000} width={150 + caso(i + 30) * 260} height={6} rx={3} fill="#fff" opacity={(0.18 + 0.5 * vento) * Math.min(1, (t - a) * 2)} />; })}
      {/* roba leggera che vola: tegole, foglie, ombrelloni, sedie */}
      {t > tc - 0.1 ? Array.from({length: 34}).map((_, i) => { const v = 620 + caso(i + 3) * 700, x = ((caso(i + 11) * 1500 + (t - tc) * v) % 1500) - 200, y = 330 + caso(i + 21) * 830 + Math.sin(t * 5 + i) * 26, o = Math.min(1, (t - tc + 0.1) * 2);
        return <g key={i} transform={`translate(${x},${y}) rotate(${t * (160 + 300 * caso(i)) + i * 40}) scale(${0.8 + caso(i + 40)})`} opacity={o} stroke="#2B1B17" strokeWidth={4} strokeLinejoin="round">
          {i % 4 === 0 ? <path d="M-22,-9 C-10,-20 10,-20 22,-9 L22,7 C10,-4 -10,-4 -22,7 Z" fill="#C65A3A" /> : i % 4 === 1 ? <path d="M-20,0 Q0,-18 20,0 Q0,18 -20,0 Z" fill="#6BAA46" /> : i % 8 === 2 ? <g><path d="M0,0 V44" strokeWidth={6} /><path d="M-44,4 A44,36 0 0 1 44,4 Z" fill="#F4F1E8" /><path d="M-15,4 C-14,-14 -6,-30 0,-32 C6,-30 14,-14 15,4 Z" fill="#E5533D" /></g>
            : i % 8 === 6 ? <g><path d="M-18,-30 V30 M-18,2 H18 V30" fill="none" strokeWidth={11} /><path d="M-18,-30 V30 M-18,2 H18 V30" fill="none" stroke="#E8B24A" strokeWidth={5} /></g> : <rect x={-13} y={-17} width={26} height={34} fill="#fff" />}
        </g>; }) : null}
      {/* il mare che arriva da ovest */}
      {onda > 0 ? <g transform={`translate(${-1300 + 1500 * onda},0)`}>
        <path d={`M-900,2000 L-900,560 C-300,540 ${200 + Math.sin(t * 6) * 20},470 620,520 C900,560 1010,720 900,860 C860,780 770,770 720,840 C800,960 900,1080 1300,1240 C1700,1330 2400,1330 3200,1330 L3200,2000 Z`} fill="url(#mr)" stroke="#0B3A66" strokeWidth={8} />
        <path d="M560,520 C880,545 1010,720 900,860 C860,780 780,770 720,840 C735,720 690,600 560,520 Z" fill="#EFFBFF" stroke="#0B3A66" strokeWidth={6} />
        {Array.from({length: 26}).map((_, i) => <circle key={i} cx={620 + caso(i) * 470 + Math.sin(t * 9 + i) * 18} cy={470 + caso(i + 5) * 420 + Math.cos(t * 8 + i) * 18} r={8 + caso(i + 8) * 20} fill="#fff" opacity={0.85} />)}
        {[640, 760, 900].map((y, i) => <path key={i} d={`M-800,${y} C-400,${y - 40} 0,${y + 40} ${460 - i * 30},${y + 10}`} stroke="#BDEBFA" strokeWidth={12} fill="none" opacity={0.6} strokeLinecap="round" />)}
      </g> : null}
    </g>
  </svg>;
};

// ------------------------------------------------------------------------------------------------ video
export const Attuale: React.FC<SuMisuraProps> = ({parole, frasi, durata}) => {
  const t = useT();
  const [d, setD] = useState<Dati | null>(null);
  const [h] = useState(() => delayRender('dati del globo', {timeoutInMilliseconds: 120000}));
  useEffect(() => { carica().then((x) => { setD(x); continueRender(h); }); }, [h]);
  const q = (f: number, p?: string) => quando(frasi, parole, f, p);
  const T = useMemo(() => ({ferma: q(0, 'fermasse'), via: q(0, 'voleresti'), vel: q(0, '1.200'), s1: frasi[1].s, case_: q(1, 'case'), alberi: q(1, 'alberi'), mare: q(1, 'mare'),
    s2: frasi[2].s, rot: q(2, 'rotazione'), otto: q(2, '8'), senza: frasi[3].s, sciv: q(3, 'scivolerebbe'), canada: q(4, 'canada'), russia: q(4, 'russia'), europa: q(4, 'europa'), leuropa: q(4, "l'europa"),
    s5: frasi[5].s, fondo: q(5, 'fondo'), giro: q(5, 'giro'), s6: frasi[6].s, sole: q(6, 'sole'), buio: q(6, 'buio'), s7: frasi[7].s, milano: q(7, 'milano'), sicilia: q(7, 'sicilia'), africa: q(7, 'africa'), piedi: q(7, 'piedi'), s8: frasi[8].s, dove: q(8, 'dove')}), [frasi, parole]);
  if (!d) return <AbsoluteFill style={{background: '#050914'}} />;
  const eu = T.leuropa > frasi[4].s + 0.1 ? T.leuropa : T.europa;

  // giro veloce e frenata sull'Italia
  const fr = T.ferma + 0.3, lonIniz = 12 - 150 * Math.max(0, fr - t) + (t < fr ? -8 * Math.max(0, 1 - Math.max(0, fr - t) * 4) : 0);
  const rimb = t >= fr ? 7 * Math.exp(-(t - fr) * 5) * Math.sin((t - fr) * 17) : 0;
  const fase2 = t >= T.s2 - 0.3;
  const giroLon = T.s5 + 0.6, fineGiro = T.s6 + 0.2;
  const cam: Cam = !fase2 ? {
    lon: lonIniz + rimb, lat: 30, R: K(t, [[0, 560], [fr, 470], [T.via, 480], [T.via + 1.2, 440], [T.s1, 430]]), cy: 660} : {
    lon: K(t, [[T.s2 - 0.3, -60], [T.senza, -30], [T.senza + 1.6, -40], [T.canada - 0.4, -95], [T.canada + 1, -95], [T.russia - 0.1, -265 + 360 - 0], [T.russia + 0.9, 95], [eu - 0.2, 14], [giroLon, 14], [fineGiro, -346], [T.s7 - 0.4, -348], [T.s7 + 1.1, -348.2], [T.s8, -348.2], [durata, -320]]),
    lat: K(t, [[T.s2 - 0.3, 8], [T.sciv, 6], [T.canada - 0.4, 52], [T.russia + 0.9, 54], [eu - 0.2, 48], [giroLon - 0.2, 40], [giroLon + 1, 3], [fineGiro, 8], [T.s7 - 0.4, 18], [T.s7 + 1.1, 41.4], [T.sicilia - 0.7, 41.2], [T.sicilia + 0.3, 38.6], [T.s8, 38.6], [T.s8 + 1.4, 18]]),
    R: K(t, [[T.s2 - 0.3, 380], [T.s2 + 0.6, 405], [T.sciv, 405], [T.canada - 0.4, 640], [T.canada + 0.9, 660], [T.canada + 1.5, 560], [T.russia, 640], [T.russia + 0.9, 660], [eu, 900], [T.s5 - 0.1, 940], [T.s5 + 1, 455], [T.s6, 455], [T.s7 - 0.4, 430], [T.s7 + 1.2, 3000], [T.sicilia - 0.7, 3150], [T.sicilia + 0.4, 4600], [T.s8, 4750], [T.s8 + 1.4, 430]]),
    cy: 640};
  // il mare: s = quanto si è spostata l'acqua (0 = oggi, 1 = tutta ai poli)
  const s = !fase2 ? 0 : K(t, [[T.senza + 0.5, 0], [T.sciv + 1.2, 0.02], [T.canada - 0.35, 0.04], [T.canada + 0.7, 0.2], [T.russia - 0.2, 0.21], [T.russia + 0.8, 0.42], [eu, 0.44], [eu + 1.3, 0.64], [giroLon, 0.68], [T.fondo + 1.2, 1]], Easing.inOut(Easing.quad));
  const muove = fase2 && t > T.senza + 0.5 && t < T.fondo + 1.4 ? 1 : 0;
  // giorno di un anno: il sole gira attorno
  const notte = tra(t, T.s6 - 0.2, T.s6 + 0.6) * (1 - tra(t, T.s7 - 0.5, T.s7 + 0.4));
  const az = K(t, [[T.s6 - 0.2, -35], [T.sole - 0.3, -20], [T.sole + 0.4, 5], [T.buio - 0.3, 150], [T.s7 - 0.5, 190], [T.s7 + 0.4, 325]]) * DEG;
  const sole: Sole = notte > 0 ? [Math.sin(az) * 0.95, 0.25, Math.cos(az) * 0.95] : [-0.42, 0.42, 0.8];
  const flash = t >= fr - 0.05 ? Math.exp(-(t - fr + 0.05) * 7) : 0;
  const scossa = flash * 30;
  const proj = geoOrthographic().rotate([-cam.lon, -cam.lat]).scale(cam.R).translate([CX, cam.cy]).clipAngle(90).precision(0.4);
  const path = geoPath(proj);
  const paese = (n: string) => d.paesi.find((x) => x.properties.n === n);
  const sporge = (nomi: string[], ini: number, fine: number, col = '#FFE54C') => t > ini && t < fine ? nomi.map((n) => { const f = paese(n); return f ? <path key={n} d={path(f) || ''} fill={col} fillOpacity={0.1 * (1 - tra(t, ini + 0.8, ini + 1.6))} stroke={col} strokeWidth={6} strokeDasharray="18 12" strokeLinejoin="round" opacity={tra(t, ini, ini + 0.3) * (1 - tra(t, fine - 0.3, fine))} /> : null; }) : null;
  const pt = (lo: number, la: number) => (proj([lo, la]) || [0, 0]) as [number, number];
  const inStrada = t >= T.s1 - 0.12 && t < T.s2 - 0.1;
  const gonfio = fase2 ? tra(t, T.rot - 0.3, T.rot + 0.7) * (1 - tra(t, T.sciv - 0.2, T.sciv + 1.1)) : 0;
  // volo dell'omino verso la camera
  const v = (t - T.via + 0.1) / (T.s1 - T.via), vp = Math.max(0, Math.min(1, v)), sv = 0.22 + 2.3 * Math.pow(vp, 1.9);
  const volo = (k: number): [number, number] => [575 + 60 * Math.sin(k * 5) + 760 * Math.pow(k, 6), 585 + 150 * k - 330 * Math.pow(k, 5)];
  const [vx, vy] = volo(vp);
  const giri = 1670 * (t < T.ferma ? 1 : Math.max(0, 1 - (t - T.ferma) / 0.35));
  const cammino = tra(t, T.sicilia + 0.5, T.s8 - 0.2, Easing.linear);
  const pSic = pt(12.6, 37.75), pTun = pt(11.0, 36.95), ox = pSic[0] + (pTun[0] - pSic[0]) * cammino, oy = pSic[1] + (pTun[1] - pSic[1]) * cammino;
  const pMi = pt(9.19, 45.46);
  const calmaVelo = t > T.s1 - 0.35 && t < T.s1 + 0.25 ? 1 - Math.abs(t - T.s1 + 0.12) / 0.3 : t > T.s2 - 0.4 && t < T.s2 + 0.25 ? 1 - Math.abs(t - T.s2 + 0.1) / 0.3 : 0;
  return <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 34%, #16305C 0%, #060B1A 62%, #03050D 100%)', overflow: 'hidden'}}>
    {inStrada ? <Strada t={t} a={T.s1} tc={T.case_} ta={T.alberi} tm={T.mare} /> : <AbsoluteFill style={{transform: `translate(${Math.sin(t * 83) * scossa}px,${Math.cos(t * 71) * scossa}px)`}}>
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <radialGradient id="alone"><stop offset="0.86" stopColor="#5DB4FF" stopOpacity="0.75" /><stop offset="0.93" stopColor="#3B8BFF" stopOpacity="0.26" /><stop offset="1" stopColor="#3B8BFF" stopOpacity="0" /></radialGradient>
          <radialGradient id="sol"><stop offset="0" stopColor="#FFFBE0" /><stop offset="0.25" stopColor="#FFE68A" /><stop offset="0.45" stopColor="#FFB63D" stopOpacity="0.45" /><stop offset="1" stopColor="#FF9B2B" stopOpacity="0" /></radialGradient>
          <radialGradient id="acq"><stop offset="0.8" stopColor="#3BB7F0" stopOpacity="0.95" /><stop offset="1" stopColor="#8BE3FF" stopOpacity="0.85" /></radialGradient>
        </defs>
        {Array.from({length: 190}).map((_, i) => <circle key={i} cx={(caso(i) * 1300 - cam.lon * 1.2 % 1300 + 2600) % 1300 - 100} cy={caso(i + 300) * 1920} r={0.8 + caso(i + 600) * 2.2} fill="#fff" opacity={0.25 + 0.6 * caso(i + 900) * (0.7 + 0.3 * Math.sin(t * 3 + i))} />)}
        {notte > 0 ? <circle cx={CX + Math.sin(az) * 760} cy={cam.cy - 330} r={260} fill="url(#sol)" opacity={notte} /> : null}
        <circle cx={CX} cy={cam.cy} r={cam.R * 1.16} fill="url(#alone)" opacity={(1 - 0.6 * notte) * (cam.R > 1300 ? 0 : 1)} />
        {gonfio > 0 ? <ellipse cx={CX} cy={cam.cy} rx={cam.R * (1 + 0.13 * gonfio)} ry={cam.R * 0.985} fill="url(#acq)" opacity={gonfio} /> : null}
      </svg>
      <Globo d={d} cam={cam} s={s} sole={sole} notte={notte} onda={muove} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        {/* linee del giro veloce */}
        {t < fr + 0.1 ? [-0.62, -0.35, -0.05, 0.28, 0.56].map((k, i) => { const w = cam.R * Math.sqrt(1 - k * k), o = 0.75 * (1 - tra(t, fr - 0.15, fr + 0.1));
          return <path key={i} d={`M${CX - w},${cam.cy + k * cam.R} Q${CX},${cam.cy + k * cam.R + 70} ${CX + w},${cam.cy + k * cam.R}`} fill="none" stroke="#fff" strokeWidth={7} strokeLinecap="round" strokeDasharray="170 330" strokeDashoffset={-t * 3200 - i * 140} opacity={o} />; }) : null}
        {flash > 0.02 && t < T.via + 0.6 ? <circle cx={CX} cy={cam.cy} r={cam.R * (1 + (t - fr + 0.05) * 1.5)} fill="none" stroke="#fff" strokeWidth={26 * flash} opacity={flash} /> : null}
        {/* rotazione che gonfia il mare */}
        {gonfio > 0 ? <g opacity={gonfio}>
          <path d={`M${CX - cam.R * 0.9},${cam.cy + 40} Q${CX},${cam.cy + 210} ${CX + cam.R * 0.9},${cam.cy + 40}`} fill="none" stroke="#07101F" strokeWidth={30} strokeLinecap="round" />
          <path d={`M${CX - cam.R * 0.9},${cam.cy + 40} Q${CX},${cam.cy + 210} ${CX + cam.R * 0.9},${cam.cy + 40}`} fill="none" stroke="#FFE54C" strokeWidth={16} strokeLinecap="round" strokeDasharray="60 34" strokeDashoffset={-t * 260} />
          {[-1, 1].map((k) => <path key={k} transform={`translate(${CX + k * cam.R * (1.13)},${cam.cy}) scale(${k},1)`} d="M-42,-26 H-8 V-52 L46,0 L-8,52 V26 H-42 Z" fill="#fff" stroke="#07101F" strokeWidth={8} strokeLinejoin="round" opacity={tra(t, T.otto - 0.3, T.otto) * (1 - tra(t, T.senza - 0.2, T.senza + 0.2))} />)}
        </g> : null}
        {/* acqua che scivola ai poli */}
        {fase2 && t > T.sciv - 0.3 && t < T.canada - 0.35 ? [-0.6, -0.2, 0.2, 0.6].flatMap((k, i) => [-1, 1].map((vv) => { const p = ((t - T.sciv) * 0.9 + i * 0.21) % 1, x = CX + k * cam.R, y = cam.cy - vv * cam.R * (0.05 + 0.75 * Math.abs(p));
          return <path key={`${i}${vv}`} transform={`translate(${x * (1 - 0.35 * p) + CX * 0.35 * p},${y}) scale(${1.1},${vv * 1.1})`} d="M0,-44 L38,4 H15 V44 H-15 V4 H-38 Z" fill="#CFF3FF" stroke="#07101F" strokeWidth={7} strokeLinejoin="round" opacity={Math.sin(Math.PI * Math.max(0, p)) * 0.95 * (1 - tra(t, T.canada - 0.7, T.canada - 0.4))} />; })) : null}
        {sporge(['Canada'], T.canada - 0.5, T.russia - 0.7)}
        {sporge(['Russia'], T.russia - 0.4, eu - 0.5)}
        {sporge(['Italia', 'Francia', 'Germania', 'Regno Unito', 'Polonia', 'Svezia', 'Ucraina', 'Spagna'], eu - 0.4, T.s5 + 0.2, '#FFFFFF')}
        {/* equatore: il continente che fa il giro */}
        {t > T.giro - 1.6 && t < T.s6 + 0.3 ? <path d={path({type: 'LineString', coordinates: Array.from({length: 121}).map((_, i) => [cam.lon - 90 + i * 1.5, 0])} as any) || ''} fill="none" stroke="#FFE54C" strokeWidth={12} strokeLinecap="round" strokeDasharray="30 24" strokeDashoffset={-t * 120} opacity={tra(t, T.giro - 1.6, T.giro - 1.1) * (1 - tra(t, T.s6, T.s6 + 0.3))} /> : null}
        {/* Italia da vicino */}
        {t > T.s7 + 0.4 && t < T.s8 + 0.7 ? <g opacity={tra(t, T.s7 + 0.4, T.s7 + 1) * (1 - tra(t, T.s8 + 0.1, T.s8 + 0.7))}>
          {['Italia', 'Tunisia'].map((n) => <path key={n} d={path(paese(n)) || ''} fill="none" stroke="#fff" strokeWidth={5} strokeLinejoin="round" strokeDasharray={n === 'Tunisia' ? '14 10' : undefined} opacity={0.95} />)}
          {t < T.sicilia ? <g transform={`translate(${pMi[0]},${pMi[1]}) scale(${molla(t, T.milano)})`} opacity={1 - tra(t, T.sicilia - 0.3, T.sicilia)}>
            {[0, 1, 2].map((i) => { const p = ((t - T.milano) * 0.7 + i / 3) % 1; return <circle key={i} r={20 + 110 * Math.max(0, p)} fill="none" stroke="#CFF3FF" strokeWidth={7} opacity={1 - p} />; })}
            <circle r={18} fill="#FF4B3A" stroke="#fff" strokeWidth={7} />
          </g> : null}
          {t > T.sicilia ? <g>
            <path d={`M${pSic[0]},${pSic[1]} L${ox},${oy}`} stroke="#07101F" strokeWidth={22} strokeLinecap="round" /><path d={`M${pSic[0]},${pSic[1]} L${ox},${oy}`} stroke="#FFE54C" strokeWidth={12} strokeLinecap="round" strokeDasharray="4 24" />
            <g transform={`translate(${ox},${oy + 8}) scale(${-0.62 * molla(t, T.sicilia + 0.1)},${0.62 * molla(t, T.sicilia + 0.1)})`}><Omino t={t} posa="cammina" velocita={1.3} aspetto={{zaino: '#2F6FB0', cappello: 'esploratore'}} /></g>
          </g> : null}
        </g> : null}
        {/* tu che voli via */}
        {t > T.via - 0.1 && t < T.s1 ? <g>
          {Array.from({length: 9}).map((_, i) => { const p2 = Math.max(0, vp - 0.035 * (i + 1)); return <circle key={i} cx={volo(p2)[0]} cy={volo(p2)[1]} r={46 * (0.22 + 2.3 * Math.pow(p2, 1.9)) * (1 - i / 10)} fill="#fff" opacity={0.3 * (1 - i / 9)} />; })}
          <g transform={`translate(${vx},${vy}) rotate(${Math.sin(vp * 7) * 34 + vp * 20}) scale(${sv})`}><g transform="translate(0,165)"><Omino t={t} posa="vola" umore="spavento" /></g></g>
        </g> : null}
      </svg>
      <AbsoluteFill style={{background: '#fff', opacity: flash * 0.55}} />
    </AbsoluteFill>}
    <AbsoluteFill style={{background: '#fff', opacity: Math.max(0, calmaVelo)}} />
    {/* scritte */}
    {t < T.via + 0.2 ? <Etichetta x={540} y={96} p={1 - tra(t, T.via - 0.1, T.via + 0.2)} testo={`${Math.round(giri / 10) * 10 >= 1000 ? '1.' + String(Math.round(giri / 10) * 10 % 1000).padStart(3, '0') : Math.round(giri)} KM/H`} size={104} col={t > T.ferma ? '#FF5A47' : '#FFE54C'} /> : null}
    <Etichetta x={540} y={110} p={molla(t, T.vel - 0.1) * (1 - tra(t, T.s1 - 0.3, T.s1 - 0.1))} testo="1.200 KM/H" size={120} />
    {inStrada ? <Etichetta x={540} y={120} p={molla(t, T.s1 + 0.5)} testo="ROMA  1.200 KM/H  →" size={78} /> : null}
    <Etichetta x={540} y={120} p={fase2 ? molla(t, T.otto - 0.1) * (1 - tra(t, T.senza, T.senza + 0.3)) : 0} testo="+8 KM D'ACQUA" size={96} sotto="all'equatore" />
    <Etichetta x={540} y={120} p={molla(t, T.canada - 0.05) * (1 - tra(t, T.russia - 0.8, T.russia - 0.6))} testo="CANADA" size={120} sotto="sparito" col="#FF6A56" />
    <Etichetta x={540} y={120} p={molla(t, T.russia - 0.05) * (1 - tra(t, eu - 0.9, eu - 0.7))} testo="RUSSIA" size={120} sotto="sparita" col="#FF6A56" />
    <Etichetta x={540} y={120} p={molla(t, eu - 0.05) * (1 - tra(t, T.s5, T.s5 + 0.3))} testo="EUROPA" size={120} sotto="quasi tutta sott'acqua" col="#FF6A56" />
    <Etichetta x={540} y={120} p={molla(t, T.fondo - 0.1) * (1 - tra(t, T.s6 - 0.1, T.s6 + 0.2))} testo="UN SOLO CONTINENTE" size={92} />
    <Etichetta x={540} y={120} p={molla(t, T.sole - 0.5) * (1 - tra(t, T.buio - 0.9, T.buio - 0.7))} testo="6 MESI DI SOLE" size={100} />
    <Etichetta x={540} y={120} p={molla(t, T.buio - 0.55) * (1 - tra(t, T.s7 - 0.1, T.s7 + 0.2))} testo="6 MESI DI BUIO" size={100} col="#9CC3FF" />
    {t > T.milano && t < T.sicilia ? <Etichetta x={pMi[0]} y={pMi[1] - 210} p={molla(t, T.milano)} testo="MILANO" size={84} sotto="1 km sott'acqua" col="#9FE6FF" /> : null}
    <Etichetta x={540} y={120} p={molla(t, T.africa - 0.1) * (1 - tra(t, T.s8, T.s8 + 0.3))} testo="IN AFRICA A PIEDI" size={96} />
    <Etichetta x={540} y={150} p={molla(t, T.s8 + 0.35)} testo="TU DOVE" size={130} col="#fff" /><Etichetta x={540} y={290} p={molla(t, T.dove + 0.15)} testo="SCAPPERESTI?" size={150} />
  </AbsoluteFill>;
};

// ------------------------------------------------------------------------------------------------ copertina disegnata
export const Copertina: React.FC<CopertinaProps> = ({lines}) => {
  const [d, setD] = useState<Dati | null>(null);
  const [h] = useState(() => delayRender('dati copertina', {timeoutInMilliseconds: 120000}));
  useEffect(() => { carica().then((x) => { setD(x); continueRender(h); }); }, [h]);
  if (!d) return null;
  const cam: Cam = {lon: 16, lat: 30, R: 490, cy: 880}, via = (x: number, y: number, r: number, k: number, el: React.ReactNode) => <g transform={`translate(${x},${y}) rotate(${r}) scale(${k})`}>{el}</g>;
  return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 46%, #2B62C4 0%, #102654 48%, #050A1C 100%)', overflow: 'hidden'}}>
    <svg width={W} height={H} style={{position: 'absolute'}}>
      <defs><radialGradient id="cop-al"><stop offset="0.84" stopColor="#8AD0FF" stopOpacity="0.95" /><stop offset="1" stopColor="#3B8BFF" stopOpacity="0" /></radialGradient></defs>
      {Array.from({length: 150}).map((_, i) => <circle key={i} cx={caso(i) * W} cy={caso(i + 300) * H} r={1 + caso(i + 600) * 3} fill="#fff" opacity={0.7} />)}
      <circle cx={CX} cy={cam.cy} r={cam.R * 1.17} fill="url(#cop-al)" />
    </svg>
    <Globo d={d} cam={cam} s={0} sole={[-0.3, 0.4, 0.87]} notte={0} onda={0} />
    <svg width={W} height={H} style={{position: 'absolute'}}>
      {/* scia del lancio verso l'alto a destra */}
      {Array.from({length: 16}).map((_, i) => { const x = 40 + caso(i) * 640, y = 700 + caso(i + 20) * 640, l = 130 + caso(i + 40) * 210; return <path key={i} d={`M${x},${y} l${l},${-l * 0.42}`} stroke="#fff" strokeWidth={9 + caso(i + 60) * 7} strokeLinecap="round" opacity={0.8} />; })}
      {via(235, 830, -24, 0.95, <Casa c="#F0A868" w={250} h={330} tetto="#B5482E" />)}
      {via(170, 1190, -38, 0.85, <Pino k={1} />)}
      {via(905, 690, 26, 0.5, <Colosseo />)}
      {via(935, 1130, 34, 0.8, <Casa c="#F6D9A2" w={200} h={250} tetto="#C65A3A" />)}
      <g transform="translate(545,1190) rotate(20) scale(2.05)"><g><Omino t={0.35} posa="vola" umore="spavento" aspetto={{maglia: '#E5533D', capelli: '#3A2318'}} /></g></g>
      <Titolone y={440} testo={lines[0]} largo={880} alto={205} />
      <Titolone y={1490} testo={lines[1] + '!'} largo={860} alto={205} fondo="#E5301F" rot={-3} />
    </svg>
  </AbsoluteFill>;
};

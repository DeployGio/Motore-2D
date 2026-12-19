// Attrezzi di GRAFICA e REGIA per i video "su misura" (Gio 19/12 mattina: "migliora ancora di più grafica e animazioni").
// Si importano dal file del video come il kit:  import {Camera, Piano, Materiali, Luce, Particelle, ...} from './scena';
// Sono tutti facoltativi: servono a dare a ogni scena luce, profondità, materiali e movimento senza riscriverli ogni volta.
// Nessun attrezzo decide il disegno: lo stile resta quello scelto per la singola storia.
import React, {createContext, useContext} from 'react';
import {Easing, interpolate} from 'remotion';
import {Parola, W, H, tra} from './kit';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
/** Numero pseudo-casuale stabile (0-1) da un seme: stesso seme = stesso numero in ogni fotogramma. */
export const caso = (seme: number) => {
  const x = Math.sin(seme * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

// ------------------------------------------------------------------------------------------------ zona sicura
/** Dove può stare l'azione principale: i sottotitoli occupano y 1150-1610, sopra e sotto c'è l'interfaccia di YouTube. */
export const ZONA = {x0: 60, x1: 960, y0: 170, y1: 1120, cx: 510, cy: 640};

// ------------------------------------------------------------------------------------------------ materiali
/** Gradienti, motivi e filtri pronti (id con prefisso "k-"). Mettilo UNA volta dentro l'<svg>.
 *  Uso: fill="url(#k-legno)", fill="url(#k-mattoni)", filter="url(#k-ombra)", ecc. */
export const Materiali: React.FC = () => (
  <defs>
    {/* filtri */}
    <filter id="k-ombra" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="14" stdDeviation="12" floodColor="#000" floodOpacity="0.38" /></filter>
    <filter id="k-ombra-lieve" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="6" stdDeviation="5" floodColor="#000" floodOpacity="0.28" /></filter>
    <filter id="k-sfoca-lontano"><feGaussianBlur stdDeviation="6" /></filter>
    <filter id="k-sfoca-medio"><feGaussianBlur stdDeviation="2.5" /></filter>
    <filter id="k-bagliore" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="18" /></filter>
    <filter id="k-grana" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4" />
      <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.09 0" /><feComposite in2="SourceGraphic" operator="in" />
    </filter>
    <filter id="k-usura" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.025" numOctaves="4" seed="9" />
      <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.2 0" /><feComposite in2="SourceGraphic" operator="in" />
    </filter>
    {/* luci */}
    <radialGradient id="k-luce-calda" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#FFE7B0" stopOpacity="0.75" /><stop offset="1" stopColor="#FFE7B0" stopOpacity="0" /></radialGradient>
    <radialGradient id="k-luce-fredda" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#BFE3FF" stopOpacity="0.65" /><stop offset="1" stopColor="#BFE3FF" stopOpacity="0" /></radialGradient>
    <radialGradient id="k-luce-rossa" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#FF4A3D" stopOpacity="0.7" /><stop offset="1" stopColor="#FF4A3D" stopOpacity="0" /></radialGradient>
    <linearGradient id="k-cono" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFF4D2" stopOpacity="0.55" /><stop offset="1" stopColor="#FFF4D2" stopOpacity="0" /></linearGradient>
    {/* superfici */}
    <linearGradient id="k-metallo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#F2F5F7" /><stop offset="0.42" stopColor="#AEB8C2" /><stop offset="0.52" stopColor="#DCE2E7" /><stop offset="1" stopColor="#7E8893" /></linearGradient>
    <linearGradient id="k-oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFF0B0" /><stop offset="0.45" stopColor="#E2AE38" /><stop offset="0.55" stopColor="#FFD86A" /><stop offset="1" stopColor="#9C6A12" /></linearGradient>
    <linearGradient id="k-vetro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#E8F6FF" stopOpacity="0.55" /><stop offset="0.5" stopColor="#9CC8E6" stopOpacity="0.25" /><stop offset="1" stopColor="#5E8FB5" stopOpacity="0.45" /></linearGradient>
    <linearGradient id="k-cielo-giorno" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3F82D0" /><stop offset="0.7" stopColor="#9FCDF2" /><stop offset="1" stopColor="#E6F3FF" /></linearGradient>
    <linearGradient id="k-cielo-tramonto" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3B2A6B" /><stop offset="0.45" stopColor="#E0716A" /><stop offset="1" stopColor="#FFC98A" /></linearGradient>
    <linearGradient id="k-cielo-notte" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#050A22" /><stop offset="0.7" stopColor="#18224E" /><stop offset="1" stopColor="#2C2954" /></linearGradient>
    <pattern id="k-legno" width="240" height="60" patternUnits="userSpaceOnUse">
      <rect width="240" height="60" fill="#8A5E37" />
      <path d="M0,14 C60,8 120,22 240,12 M0,34 C80,28 150,42 240,32 M0,50 C70,46 170,56 240,50" stroke="#6E4628" strokeWidth="3" fill="none" opacity="0.7" />
      <ellipse cx="170" cy="30" rx="12" ry="5" fill="none" stroke="#5E3A20" strokeWidth="2.5" opacity="0.6" />
      <rect y="58" width="240" height="2" fill="#4A2E18" opacity="0.6" />
    </pattern>
    <pattern id="k-parquet" width="120" height="240" patternUnits="userSpaceOnUse">
      <rect width="120" height="240" fill="#B5814E" />
      <rect width="58" height="240" fill="#A8743F" /><path d="M58,0 V240 M118,0 V240 M0,90 H58 M60,170 H120" stroke="#6B4524" strokeWidth="2.5" />
    </pattern>
    <pattern id="k-mattoni" width="160" height="80" patternUnits="userSpaceOnUse">
      <rect width="160" height="80" fill="#C9C2B8" />
      <rect x="3" y="3" width="74" height="34" rx="3" fill="#A9533C" /><rect x="83" y="3" width="74" height="34" rx="3" fill="#B35E45" />
      <rect x="-37" y="43" width="74" height="34" rx="3" fill="#9E4A35" /><rect x="43" y="43" width="74" height="34" rx="3" fill="#B05A40" />
      <rect x="123" y="43" width="74" height="34" rx="3" fill="#A34F39" />
      <path d="M6,8 H70 M86,8 H150" stroke="#fff" strokeWidth="3" opacity="0.12" />
    </pattern>
    <pattern id="k-piastrelle" width="120" height="120" patternUnits="userSpaceOnUse">
      <rect width="120" height="120" fill="#D9DEE2" /><rect x="3" y="3" width="114" height="114" rx="4" fill="#EEF1F3" />
      <path d="M10,12 L40,12" stroke="#fff" strokeWidth="6" opacity="0.8" />
    </pattern>
    <pattern id="k-moquette" width="24" height="24" patternUnits="userSpaceOnUse">
      <rect width="24" height="24" fill="#5A6E7F" /><circle cx="6" cy="6" r="2" fill="#4D6070" /><circle cx="18" cy="16" r="2" fill="#667B8C" />
    </pattern>
    <pattern id="k-cemento" width="200" height="200" patternUnits="userSpaceOnUse">
      <rect width="200" height="200" fill="#9DA1A3" />
      {[[20, 30], [140, 60], [80, 150], [170, 170], [40, 110]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={3 + (i % 3)} fill="#878B8D" />)}
      <path d="M0,100 H200 M100,0 V200" stroke="#808486" strokeWidth="2" opacity="0.6" />
    </pattern>
    <pattern id="k-erba" width="60" height="40" patternUnits="userSpaceOnUse">
      <rect width="60" height="40" fill="#5E9E45" />
      <path d="M5,40 l4,-14 l3,14 M22,40 l5,-18 l2,18 M40,40 l3,-12 l4,12 M52,40 l4,-16 l2,16" fill="#4C8A37" />
    </pattern>
    <pattern id="k-carta" width="300" height="300" patternUnits="userSpaceOnUse">
      <rect width="300" height="300" fill="#F6F0E2" /><rect width="300" height="300" fill="#C9B998" filter="url(#k-usura)" />
    </pattern>
  </defs>
);

// ------------------------------------------------------------------------------------------------ camera
/** Una posizione della camera: al secondo t guarda il punto (x, y) con zoom z (1 = tutto il quadro) e rotazione r gradi. */
export type Inquadratura = {t: number; x?: number; y?: number; z?: number; r?: number};
type CamStato = {x: number; y: number; z: number; r: number};
const CamCtx = createContext<CamStato>({x: W / 2, y: H / 2, z: 1, r: 0});

/** Stato della camera al secondo t: interpola le inquadrature con movimenti morbidi (mai scatti, salvo `taglio`). */
export const statoCamera = (t: number, chiavi: Inquadratura[]): CamStato => {
  const k = [...chiavi].sort((a, b) => a.t - b.t);
  const full = (q: Inquadratura, prev?: CamStato): CamStato => ({x: q.x ?? prev?.x ?? W / 2, y: q.y ?? prev?.y ?? H / 2, z: q.z ?? prev?.z ?? 1, r: q.r ?? prev?.r ?? 0});
  const st: CamStato[] = [];
  k.forEach((q, i) => st.push(full(q, st[i - 1])));
  if (!k.length) return {x: W / 2, y: H / 2, z: 1, r: 0};
  if (t <= k[0].t) return st[0];
  for (let i = 0; i < k.length - 1; i++) {
    if (t < k[i + 1].t) {
      const p = interpolate(t, [k[i].t, k[i + 1].t], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
      const a = st[i], b = st[i + 1];
      return {x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p, z: a.z + (b.z - a.z) * p, r: a.r + (b.r - a.r) * p};
    }
  }
  return st[st.length - 1];
};

/** Camera virtuale: tutto ciò che sta dentro si sposta/ingrandisce insieme. Va dentro l'<svg viewBox="0 0 1080 1920">.
 *  - chiavi: inquadrature nel tempo (usa i secondi da `quando(...)` per agganciarle alle parole).
 *  - respiro: piccolo movimento continuo (0 = fermo, 1 = normale) così il quadro non è mai immobile.
 *  - scosse: secondi in cui la camera trema (colpo, esplosione, porta sfondata). */
export const Camera: React.FC<{t: number; chiavi: Inquadratura[]; respiro?: number; scosse?: number[]; children: React.ReactNode}> =
  ({t, chiavi, respiro = 1, scosse = [], children}) => {
  const c = statoCamera(t, chiavi);
  let sx = Math.sin(t * 0.9) * 6 * respiro, sy = Math.cos(t * 0.7) * 5 * respiro;
  for (const s of scosse) {
    const d = t - s;
    if (d >= 0 && d < 0.5) {
      const f = (1 - d / 0.5) * 22;
      sx += Math.sin(d * 90) * f; sy += Math.cos(d * 77) * f;
    }
  }
  const z = c.z * (1 + Math.sin(t * 0.5) * 0.006 * respiro);
  return (
    <CamCtx.Provider value={c}>
      <g transform={`translate(${W / 2 + sx} ${H / 2 + sy}) rotate(${c.r}) scale(${z}) translate(${-c.x} ${-c.y})`}>{children}</g>
    </CamCtx.Provider>
  );
};

/** Piano di profondità dentro <Camera>: profondita 0 = attaccato al soggetto, 0.5 = a metà strada, 1 = lontanissimo (cielo).
 *  I piani lontani si muovono meno e si ingrandiscono meno: è questo che dà la sensazione di spazio (parallasse). */
export const Piano: React.FC<{profondita: number; sfoca?: boolean; children: React.ReactNode}> = ({profondita, sfoca, children}) => {
  const c = useContext(CamCtx);
  const k = Math.max(0, Math.min(1, profondita));
  // compensa una parte del movimento della camera: il piano "resta indietro"
  const z = 1 / (1 + (c.z - 1) * k);
  const dx = (c.x - W / 2) * k, dy = (c.y - H / 2) * k;
  return (
    <g transform={`translate(${c.x} ${c.y}) scale(${z}) translate(${-c.x + dx} ${-c.y + dy})`} filter={sfoca ? (k > 0.6 ? 'url(#k-sfoca-lontano)' : 'url(#k-sfoca-medio)') : undefined}>
      {children}
    </g>
  );
};

// ------------------------------------------------------------------------------------------------ transizioni
/** Passaggio da una scena all'altra al secondo `a` (dura `d`). Restituisce opacità/trasformazioni per la scena che ENTRA
 *  (p 0->1) e per quella che ESCE. tipo: 'dissolvenza' | 'spinta' (la nuova spinge via la vecchia) | 'zoom' (si entra
 *  dentro un oggetto) | 'taglio'. Uso: const tr = transizione(t, 12.4, 'spinta'). */
export const transizione = (t: number, a: number, tipo: 'dissolvenza' | 'spinta' | 'zoom' | 'taglio' = 'dissolvenza', d = 0.45) => {
  const p = tipo === 'taglio' ? (t >= a ? 1 : 0) : interpolate(t, [a, a + d], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const entra: {opacity: number; transform: string} = {opacity: 1, transform: ''};
  const esce: {opacity: number; transform: string} = {opacity: 1, transform: ''};
  if (tipo === 'dissolvenza') { entra.opacity = p; esce.opacity = 1 - p; }
  if (tipo === 'spinta') { entra.transform = `translate(${(1 - p) * W} 0)`; esce.transform = `translate(${-p * W * 0.6} 0)`; esce.opacity = 1 - p * 0.6; }
  if (tipo === 'zoom') {
    entra.opacity = p; entra.transform = `translate(${W / 2} ${H / 2}) scale(${0.7 + 0.3 * p}) translate(${-W / 2} ${-H / 2})`;
    esce.opacity = 1 - p; esce.transform = `translate(${W / 2} ${H / 2}) scale(${1 + 1.6 * p}) translate(${-W / 2} ${-H / 2})`;
  }
  if (tipo === 'taglio') { entra.opacity = p; esce.opacity = 1 - p; }
  return {p, entra, esce};
};

// ------------------------------------------------------------------------------------------------ principi dell'animazione
/** Anticipazione: prima di partire l'oggetto arretra un poco (0 -> -0.15 -> 1). Da usare per salti, lanci, pugni, porte. */
export const anticipa = (t: number, da: number, durata = 0.6) => {
  const a = durata * 0.3;
  if (t < da) return 0;
  if (t < da + a) return -0.15 * Math.sin(((t - da) / a) * Math.PI / 2);
  return interpolate(t, [da + a, da + durata], [-0.15, 1], {...clamp, easing: Easing.out(Easing.back(1.6))});
};

/** Schiaccia e allunga all'atterraggio (al secondo `tocco`): restituisce [scalaX, scalaY]. Rende "vivo" ciò che cade o rimbalza. */
export const schiaccia = (t: number, tocco: number, forza = 0.25): [number, number] => {
  const d = t - tocco;
  if (d < -0.12 || d > 0.5) return [1, 1];
  if (d < 0) return [1 - forza * 0.4, 1 + forza * 0.6];          // in caduta: allungato
  const k = Math.exp(-d * 9) * Math.cos(d * 28) * forza;            // a terra: schiacciato, poi oscilla
  return [1 + k, 1 - k];
};

/** Oscillazione che si smorza (capelli, insegne, antenne, un oggetto appena colpito): gradi da usare in rotate(). */
export const oscilla = (t: number, da: number, ampiezza = 12, freq = 7, smorza = 3) =>
  t < da ? 0 : Math.sin((t - da) * freq) * ampiezza * Math.exp(-(t - da) * smorza);

/** Movimento ad arco da (x0,y0) a (x1,y1), alto `h`: gli oggetti lanciati non vanno mai in linea retta. */
export const arco = (p: number, x0: number, y0: number, x1: number, y1: number, h = 200): [number, number] =>
  [x0 + (x1 - x0) * p, y0 + (y1 - y0) * p - Math.sin(p * Math.PI) * h];

// ------------------------------------------------------------------------------------------------ personaggi vivi
/** Battito di ciglia (0 = aperti, 1 = chiusi): ogni 2.5-5 s, diverso per ogni personaggio (seme). */
export const ciglia = (t: number, seme = 1) => {
  const periodo = 2.5 + caso(seme) * 2.5;
  const fase = (t + caso(seme + 7) * periodo) % periodo;
  return fase < 0.14 ? Math.sin((fase / 0.14) * Math.PI) : 0;
};

/** Bocca che parla (0 chiusa - 1 aperta) mentre la voce dice parole tra a e b (es. la frase di quel personaggio). */
export const parla = (t: number, parole: Parola[], a = 0, b = Infinity) => {
  const w = parole.find((p) => p.s <= t && t <= p.e && p.s >= a - 0.05 && p.e <= b + 0.05);
  if (!w) return 0;
  const k = (t - w.s) / Math.max(0.08, w.e - w.s);
  return 0.35 + 0.65 * Math.abs(Math.sin(k * Math.PI * Math.max(1, Math.round(w.w.length / 3))));
};

/** Respiro del corpo: piccola scala verticale continua (personaggi fermi non devono sembrare statue). */
export const respira = (t: number, seme = 1) => 1 + Math.sin(t * 2.2 + seme * 2) * 0.012;

// ------------------------------------------------------------------------------------------------ luce e atmosfera
/** Ombra di contatto sotto persone e oggetti. `alto` = quanto l'oggetto è sollevato da terra (l'ombra si stringe e sbiadisce). */
export const Ombra: React.FC<{x: number; y: number; larga: number; alto?: number; o?: number}> = ({x, y, larga, alto = 0, o = 0.32}) => {
  const k = 1 / (1 + alto / 220);
  return <ellipse cx={x} cy={y} rx={(larga / 2) * k} ry={(larga / 9) * k} fill="#000" opacity={o * k} filter="url(#k-sfoca-medio)" />;
};

/** Pozza di luce (lampada, finestra, sirena): tipo 'calda' | 'fredda' | 'rossa'. `tremola` per neon e fuoco, `lampeggia` per sirene. */
export const Luce: React.FC<{t: number; x: number; y: number; r: number; tipo?: 'calda' | 'fredda' | 'rossa'; tremola?: boolean; lampeggia?: number; o?: number}> =
  ({t, x, y, r, tipo = 'calda', tremola, lampeggia, o = 1}) => {
  let k = o;
  if (tremola) k *= 0.85 + 0.15 * Math.sin(t * 23 + Math.sin(t * 7) * 3);
  if (lampeggia) k *= 0.25 + 0.75 * Math.max(0, Math.sin(t * Math.PI * 2 * lampeggia));
  return <circle cx={x} cy={y} r={r} fill={`url(#k-luce-${tipo})`} opacity={k} style={{mixBlendMode: 'screen'}} />;
};

/** Cono di luce dall'alto (lampione, faro, raggio dalla finestra) con polvere che ci galleggia dentro. */
export const Cono: React.FC<{t: number; x: number; y: number; alto: number; largo: number; o?: number; polvere?: boolean}> =
  ({t, x, y, alto, largo, o = 0.8, polvere = true}) => (
  <g style={{mixBlendMode: 'screen'}} opacity={o}>
    <path d={`M${x - 30},${y} L${x + 30},${y} L${x + largo / 2},${y + alto} L${x - largo / 2},${y + alto} Z`} fill="url(#k-cono)" />
    {polvere ? Array.from({length: 18}).map((_, i) => {
      const py = y + ((caso(i) * alto + t * (12 + caso(i + 3) * 18)) % alto);
      const spread = 30 + (largo / 2 - 30) * ((py - y) / alto);
      const px = x + (caso(i + 9) * 2 - 1) * spread * 0.85 + Math.sin(t + i) * 8;
      return <circle key={i} cx={px} cy={py} r={2 + caso(i + 5) * 3} fill="#FFF8E0" opacity={0.35 + caso(i + 2) * 0.4} />;
    }) : null}
  </g>
);

/** Particelle d'atmosfera su tutta un'area: 'polvere' | 'pioggia' | 'neve' | 'scintille' | 'coriandoli' | 'foglie' | 'fumo' | 'banconote'. */
export const Particelle: React.FC<{t: number; tipo: 'polvere' | 'pioggia' | 'neve' | 'scintille' | 'coriandoli' | 'foglie' | 'fumo' | 'banconote';
  n?: number; x?: number; y?: number; w?: number; h?: number; da?: number; seme?: number; o?: number}> =
  ({t, tipo, n = 40, x = 0, y = 0, w = W, h = H, da = -999, seme = 1, o = 1}) => {
  if (t < da) return null;
  const tt = t - Math.max(0, da);
  const vel = {polvere: 10, pioggia: 1400, neve: 90, scintille: 600, coriandoli: 260, foglie: 120, fumo: 60, banconote: 180}[tipo];
  return (
    <g opacity={o}>
      {Array.from({length: n}).map((_, i) => {
        const r1 = caso(seme * 31 + i), r2 = caso(seme * 17 + i * 3), r3 = caso(seme * 7 + i * 5);
        const su = tipo === 'fumo' || tipo === 'scintille';
        let py = (r2 * h + tt * vel * (0.6 + r3 * 0.8)) % h;
        if (su) py = h - py;
        const px = x + ((r1 * w + Math.sin(tt * (0.6 + r3) + i) * (tipo === 'pioggia' ? 0 : 30)) % w);
        const Y = y + py;
        const rot = (tt * 200 * (r3 - 0.5) + i * 40) % 360;
        if (tipo === 'pioggia') return <line key={i} x1={px} y1={Y} x2={px - 6} y2={Y + 38} stroke="#BFD9F2" strokeWidth={2.5} opacity={0.5} />;
        if (tipo === 'neve') return <circle key={i} cx={px} cy={Y} r={3 + r3 * 5} fill="#fff" opacity={0.85} />;
        if (tipo === 'polvere') return <circle key={i} cx={px} cy={Y} r={1.5 + r3 * 3} fill="#FFF6DC" opacity={0.25 + r1 * 0.35} />;
        if (tipo === 'scintille') return <circle key={i} cx={px} cy={Y} r={2 + r3 * 3} fill="#FFD25A" opacity={Math.max(0, 1 - (h - py) / h * 1.4)} />;
        if (tipo === 'fumo') return <circle key={i} cx={px} cy={Y} r={30 + (h - py) / h * 90} fill="#9AA0A6" opacity={0.18 * (py / h)} filter="url(#k-sfoca-lontano)" />;
        if (tipo === 'coriandoli') return <rect key={i} x={px} y={Y} width={14} height={8} fill={['#F2C14E', '#E0352B', '#2FB57A', '#3D7BE0', '#B05AE0'][i % 5]} transform={`rotate(${rot} ${px} ${Y})`} />;
        if (tipo === 'foglie') return <ellipse key={i} cx={px} cy={Y} rx={14} ry={7} fill={['#D98B2B', '#B8562A', '#8FA33A'][i % 3]} transform={`rotate(${rot} ${px} ${Y})`} />;
        return <g key={i} transform={`translate(${px} ${Y}) rotate(${rot}) scale(${0.6 + r3 * 0.5})`}>
          <rect x={-40} y={-18} width={80} height={36} rx={3} fill="#8CCB8C" stroke="#2F6B3A" strokeWidth={2.5} /><circle r={9} fill="#CDEBC5" stroke="#2F6B3A" strokeWidth={2} />
        </g>;
      })}
    </g>
  );
};

/** Ultimo strato del video (fuori dalla <Camera>): vignetta ai bordi, grana leggera e, se serve, una dominante di colore
 *  per l'umore della scena ('notte' blu, 'tensione' rossa, 'ricordo' seppia, 'caldo' arancio). */
export const Atmosfera: React.FC<{tono?: 'notte' | 'tensione' | 'ricordo' | 'caldo' | null; vignetta?: number; grana?: boolean; forza?: number}> =
  ({tono = null, vignetta = 0.5, grana = true, forza = 1}) => {
  const col = {notte: '#1A3A8A', tensione: '#B0201A', ricordo: '#8A6A3A', caldo: '#E07A2A'};
  return (
    <g pointerEvents="none">
      {tono ? <rect width={W} height={H} fill={col[tono]} opacity={0.14 * forza} style={{mixBlendMode: 'multiply'}} /> : null}
      <radialGradient id="k-vignetta" cx="0.5" cy="0.38" r="0.78"><stop offset="0.55" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity={vignetta} /></radialGradient>
      <rect width={W} height={H} fill="url(#k-vignetta)" />
      {grana ? <rect width={W} height={H} fill="#fff" filter="url(#k-grana)" /> : null}
    </g>
  );
};

// ------------------------------------------------------------------------------------------------ evidenziare
/** Richiamo d'attenzione su un dettaglio al secondo `da`: cerchio che si disegna + piccolo scatto. Per "guarda qui". */
export const Cerchia: React.FC<{t: number; da: number; x: number; y: number; r: number; col?: string}> = ({t, da, x, y, r, col = '#FF3B30'}) => {
  const p = tra(t, da, da + 0.45, Easing.out(Easing.cubic));
  if (p <= 0) return null;
  const L = 2 * Math.PI * r * 1.08;
  return <ellipse cx={x} cy={y} rx={r * 1.08} ry={r * 0.92} fill="none" stroke={col} strokeWidth={10} strokeLinecap="round"
    strokeDasharray={L} strokeDashoffset={L * (1 - p)} transform={`rotate(-12 ${x} ${y})`} filter="url(#k-ombra-lieve)" />;
};

/** Lampo bianco breve (scatto di una foto, colpo, rivelazione) al secondo `da`. Fuori dalla camera, sopra tutto. */
export const Lampo: React.FC<{t: number; da: number; d?: number; col?: string}> = ({t, da, d = 0.25, col = '#fff'}) => {
  if (t < da || t > da + d) return null;
  return <rect width={W} height={H} fill={col} opacity={0.8 * (1 - (t - da) / d)} />;
};

// Personaggio a figura intera per i video "su misura" (notte 28/12): tre quarti verso destra, giunture vere (spalla, gomito,
// anca, ginocchio), pose che si animano da sole e vestiti che cambiano con la storia. Coordinate: (0,0) = terra tra i piedi,
// altezza circa 330. Uso: <g transform="translate(500,900) scale(1.2)"><Omino t={t} posa="cammina" aspetto={{...}} /></g>
import React from 'react';

export type PosaOmino = 'fermo' | 'cammina' | 'vola' | 'cade' | 'nuota' | 'galleggia' | 'guida';
export type UmoreOmino = 'felice' | 'calmo' | 'spavento' | 'stanco' | 'freddo';
export type AspettoOmino = {
  pelle?: string; capelli?: string; maglia?: string; maglia2?: string; pantaloni?: string; scarpe?: string;
  cappello?: 'nessuno' | 'esploratore' | 'casco' | 'colbacco' | 'turbante'; coloreCappello?: string;
  zaino?: string | null; cappotto?: boolean; sciarpa?: string | null; bastone?: boolean;
};
const INK = '#2B1B17';
const rad = (g: number) => (g * Math.PI) / 180;
/** punto a distanza l dall'origine, angolo in gradi: 0 = giù, positivo = avanti (destra) */
const giu = (x: number, y: number, g: number, l: number): [number, number] => [x + Math.sin(rad(g)) * l, y + Math.cos(rad(g)) * l];

const Arto: React.FC<{a: [number, number]; b: [number, number]; c: [number, number]; w: number; col: string; w2?: number; col2?: string; scuro?: boolean}> =
  ({a, b, c, w, col, w2, col2, scuro}) => {
    const d1 = `M${a[0]},${a[1]} L${b[0]},${b[1]}`, d2 = `M${b[0]},${b[1]} L${c[0]},${c[1]}`;
    const k = {strokeLinecap: 'round', strokeLinejoin: 'round', fill: 'none'} as const;
    return <g>
      <path d={`${d1} L${c[0]},${c[1]}`} stroke={INK} strokeWidth={w + 9} {...k} />
      <path d={d2} stroke={col2 || col} strokeWidth={w2 || w} {...k} />
      <path d={d1} stroke={col} strokeWidth={w} {...k} />
      {scuro ? <path d={`${d1} L${c[0]},${c[1]}`} stroke="#1A0F2A" strokeOpacity={0.22} strokeWidth={w} {...k} /> : null}
    </g>;
  };

export const Omino: React.FC<{t: number; posa?: PosaOmino; umore?: UmoreOmino; aspetto?: AspettoOmino; velocita?: number; parla?: number}> =
  ({t, posa = 'fermo', umore = 'felice', aspetto = {}, velocita = 1, parla = 0}) => {
    const A = {pelle: '#F2B98F', capelli: '#4A2C1D', maglia: '#E5533D', maglia2: '#C43F2C', pantaloni: '#3E5C8A', scarpe: '#6B3F26',
      cappello: 'nessuno', coloreCappello: '#C89B5A', zaino: null, cappotto: false, sciarpa: null, bastone: false, ...aspetto} as Required<AspettoOmino>;
    const f = t * 6.4 * velocita, s = Math.sin(f);
    // angoli: gamba vicina/lontana (coscia, stinco), braccio vicino/lontano (alto, basso)
    let g1 = [4, 0], g2 = [-6, -2], b1 = [8, 22], b2 = [-10, 10], tronco = 0, su = Math.sin(t * 2.4) * 1.5;
    if (posa === 'cammina') {
      const gamba = (p: number) => { const q = Math.sin(p); return [q * 30, q * 30 - Math.max(0, Math.cos(p)) * 46 - 4]; };
      g1 = gamba(f); g2 = gamba(f + Math.PI);
      b1 = [-s * 30 + 4, -s * 26 + 34]; b2 = [s * 30 + 4, s * 26 + 34];
      tronco = 5; su = -Math.abs(Math.cos(f)) * 7 + 5;
    } else if (posa === 'vola') {
      const k = Math.sin(t * 17);
      g1 = [-24 + k * 16, -60 + k * 12]; g2 = [20 - k * 16, -14 - k * 14]; b1 = [98 + k * 14, 132 + k * 18]; b2 = [-112 - k * 14, -150 - k * 18];
    } else if (posa === 'cade') {
      const k = Math.sin(t * 9);
      g1 = [28 + k * 10, -8 + k * 12]; g2 = [-30 - k * 10, -52]; b1 = [118 + k * 14, 160 + k * 16]; b2 = [-122 - k * 14, -160 - k * 14];
    } else if (posa === 'galleggia') {
      const k = Math.sin(t * 1.8);
      g1 = [40 + k * 8, -20 + k * 6]; g2 = [12 - k * 8, -52]; b1 = [74 + k * 10, 104 + k * 12]; b2 = [-78 - k * 10, -104]; su = k * 8;
    } else if (posa === 'nuota') {
      const k = Math.sin(t * 5);
      g1 = [k * 22, k * 22 - 14]; g2 = [-k * 22, -k * 22 - 14]; b1 = [108 + k * 22, 128 + k * 26]; b2 = [-108 - k * 22, -128 - k * 26];
    } else if (posa === 'guida') {
      g1 = [72, 4]; g2 = [60, -4]; b1 = [48, 88 + Math.sin(t * 20) * 2]; b2 = [42, 84];
    }
    const anca: [number, number] = [0, -128];
    const arto = (o: [number, number], ang: number[], l1: number, l2: number) => { const p = giu(o[0], o[1], ang[0], l1); return [p, giu(p[0], p[1], ang[1], l2)] as [[number, number], [number, number]]; };
    const [k1, p1] = arto([anca[0] + 5, anca[1]], g1, 58, 58), [k2, p2] = arto([anca[0] - 7, anca[1]], g2, 58, 58);
    const sp: [number, number] = [0, -218];
    const [e1, m1] = arto([sp[0] - 4, sp[1] + 6], b1, 42, 40), [e2, m2] = arto([sp[0] + 10, sp[1] + 6], b2, 42, 40);
    const scarpa = (p: [number, number], ang: number) => (
      <g transform={`translate(${p[0]},${p[1]}) rotate(${Math.max(-60, Math.min(35, -ang * 0.9))})`}>
        <path d="M-14,-10 C-14,-18 12,-18 14,-8 C24,-6 36,-2 36,9 L-14,9 Z" fill={A.scarpe} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        <path d="M-14,9 L36,9" stroke="#F4E6CF" strokeWidth={5} strokeLinecap="round" />
      </g>);
    const batte = (t % 3.3) < 0.12 ? 0.1 : 1;
    const paura = umore === 'spavento';
    const lar = A.cappotto ? 8 : 0;
    const mano = (m: [number, number]) => <circle cx={m[0]} cy={m[1]} r={13} fill={A.cappotto ? '#7A3B2E' : A.pelle} stroke={INK} strokeWidth={5} />;
    return (
      <g transform={`translate(0,${su})`}>
        {/* parte lontana */}
        <Arto a={[sp[0] + 10, sp[1] + 6]} b={e2} c={m2} w={22 + lar} col={A.maglia2} col2={A.cappotto ? A.maglia2 : A.pelle} w2={A.cappotto ? 28 : 17} scuro />
        {mano(m2)}
        <Arto a={[anca[0] - 7, anca[1]]} b={k2} c={p2} w={27} col={A.pantaloni} scuro />
        {scarpa(p2, g2[1])}
        <Arto a={[anca[0] + 5, anca[1]]} b={k1} c={p1} w={27} col={A.pantaloni} />
        {scarpa(p1, g1[1])}
        <g transform={`rotate(${tronco} 0 -128)`}>
          {A.zaino ? <g>
            <rect x={-72} y={-232} width={52} height={96} rx={20} fill={A.zaino} stroke={INK} strokeWidth={6} />
            <rect x={-80} y={-184} width={30} height={40} rx={10} fill={A.zaino} stroke={INK} strokeWidth={5} />
            <rect x={-74} y={-254} width={62} height={24} rx={12} fill="#7FB069" stroke={INK} strokeWidth={5} />
            <path d="M-62,-216 h28" stroke="#fff" strokeOpacity={0.35} strokeWidth={6} strokeLinecap="round" />
          </g> : null}
          {/* busto */}
          <path d={`M${-29 - lar},-120 C${-33 - lar},-160 ${-30 - lar},-214 -14,-226 L16,-226 C${31 + lar},-214 ${33 + lar},-160 ${29 + lar},-120 ${A.cappotto ? 'L38,-84 L-40,-84' : ''} Z`} fill={A.maglia} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d={`M${-26 - lar},-124 C${-30 - lar},-160 ${-27 - lar},-208 -13,-221 L-4,-221 C-17,-190 -16,-150 -12,-124 Z`} fill={A.maglia2} opacity={0.85} />
          {A.cappotto ? <path d="M12,-222 V-86" stroke={INK} strokeWidth={4} /> : <path d="M-28,-126 H28" stroke={INK} strokeWidth={7} strokeLinecap="round" />}
          {A.zaino ? <path d="M-10,-224 C6,-204 4,-168 -16,-150" fill="none" stroke={INK} strokeWidth={12} strokeLinecap="round" /> : null}
          {A.zaino ? <path d="M-10,-224 C6,-204 4,-168 -16,-150" fill="none" stroke={A.zaino} strokeWidth={6} strokeLinecap="round" /> : null}
        </g>
        {/* testa */}
        <g transform={`translate(${tronco * 1.4},0) rotate(${posa === 'vola' || posa === 'cade' ? Math.sin(t * 9) * 5 : Math.sin(t * 2) * 1.5} 4 -232)`}>
          <rect x={-6} y={-240} width={20} height={22} fill={A.pelle} stroke={INK} strokeWidth={5} />
          <path d="M-36,-276 C-40,-318 -8,-334 14,-330 C44,-326 52,-298 49,-272 C47,-246 28,-232 8,-233 C-16,-234 -33,-250 -36,-276 Z" fill={A.pelle} stroke={INK} strokeWidth={6} />
          <path d="M-32,-272 C-30,-250 -14,-238 6,-237 C-8,-246 -18,-262 -18,-282 Z" fill="#B5603F" opacity={0.28} />
          <ellipse cx={-24} cy={-272} rx={8} ry={11} fill={A.pelle} stroke={INK} strokeWidth={5} />
          <path d="M-40,-280 C-52,-330 -8,-352 18,-342 C44,-342 56,-318 50,-300 C40,-314 26,-314 14,-312 C-2,-308 -14,-300 -16,-284 L-26,-286 C-30,-290 -36,-288 -40,-280 Z" fill={A.capelli} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          {/* occhi */}
          {[[12, 1], [36, 0.86]].map(([x, k], i) => <g key={i} transform={`translate(${x},-280) scale(${k},${batte})`}>
            <ellipse rx={paura ? 11 : 8.5} ry={paura ? 14 : 12} fill="#fff" stroke={INK} strokeWidth={3.5} />
            <circle cx={2.5} cy={1} r={paura ? 4.2 : 6} fill={INK} /><circle cx={4.5} cy={-2} r={2.2} fill="#fff" />
          </g>)}
          <path d={paura ? 'M2,-302 Q12,-310 21,-302 M29,-303 Q37,-310 45,-301' : umore === 'stanco' ? 'M2,-294 L21,-299 M29,-299 L45,-294' : umore === 'freddo' ? 'M2,-300 L20,-295 M30,-295 L45,-300' : 'M2,-298 Q12,-304 21,-299 M29,-300 Q38,-304 45,-298'} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
          <path d="M29,-272 Q38,-266 29,-262" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />
          {paura || parla > 0.4 ? <ellipse cx={24} cy={-249} rx={paura ? 10 : 8} ry={paura ? 9 : 5} fill="#7A1F22" stroke={INK} strokeWidth={4} />
            : umore === 'stanco' ? <path d="M12,-247 Q22,-254 34,-248" fill="none" stroke={INK} strokeWidth={4.5} strokeLinecap="round" />
            : umore === 'freddo' ? <path d="M12,-249 l6,-4 l6,5 l6,-5 l5,4" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" />
            : <path d="M10,-254 Q22,-240 36,-253 Q24,-248 10,-254 Z" fill="#fff" stroke={INK} strokeWidth={4} strokeLinejoin="round" />}
          <ellipse cx={4} cy={-260} rx={8} ry={5} fill="#E8765C" opacity={umore === 'freddo' ? 0.75 : 0.4} />
          {A.cappello === 'esploratore' ? <g>
            <path d="M-38,-316 C-34,-366 44,-368 48,-318 Z" fill={A.coloreCappello} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M-38,-318 C-10,-328 24,-328 48,-320 L48,-330 C24,-338 -10,-338 -36,-328 Z" fill="#7A4A25" />
            <path d="M-62,-308 C-30,-330 44,-332 76,-308 C46,-302 -30,-300 -62,-308 Z" fill={A.coloreCappello} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          </g> : null}
          {A.cappello === 'casco' ? <g>
            <path d="M-44,-304 C-46,-372 56,-374 56,-306 Z" fill={A.coloreCappello} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M-34,-316 C-32,-348 -12,-356 0,-358" stroke="#fff" strokeOpacity={0.7} strokeWidth={7} fill="none" strokeLinecap="round" />
            <path d="M-50,-303 H70" stroke={INK} strokeWidth={15} strokeLinecap="round" /><path d="M-50,-303 H70" stroke={A.coloreCappello} strokeWidth={6} strokeLinecap="round" />
            <circle cx={36} cy={-334} r={14} fill="#FFF7C2" stroke={INK} strokeWidth={5} />
          </g> : null}
          {A.cappello === 'colbacco' ? <g>
            <path d="M-46,-300 C-56,-364 66,-368 58,-302 C40,-312 -26,-312 -46,-300 Z" fill="#8A6A4F" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M-46,-304 C-58,-280 -50,-246 -30,-244 C-14,-250 -14,-284 -20,-304 Z" fill="#8A6A4F" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
            <path d="M-34,-322 l8,-10 m10,4 l8,-10 m12,8 l8,-10 m10,12 l8,-10" stroke="#B8977A" strokeWidth={5} strokeLinecap="round" />
          </g> : null}
          {A.cappello === 'turbante' ? <g>
            <path d="M-42,-298 C-54,-364 62,-366 54,-302 C30,-316 -12,-314 -42,-298 Z" fill={A.coloreCappello} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <path d="M-38,-316 C-4,-340 30,-340 52,-322 M-20,-344 C6,-352 30,-348 44,-338" stroke={INK} strokeOpacity={0.45} strokeWidth={4} fill="none" />
            <path d="M-40,-304 C-62,-282 -58,-250 -44,-232 C-34,-250 -32,-280 -24,-300 Z" fill={A.coloreCappello} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          </g> : null}
        </g>
        {A.sciarpa ? <g>
          <path d={`M-24,-236 C-6,-222 20,-222 34,-236 L34,-220 C18,-206 -10,-206 -26,-220 Z`} fill={A.sciarpa} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <path d={`M-22,-226 C-50,${-226 + Math.sin(t * 7) * 8} -62,${-210 + Math.sin(t * 7 + 1) * 14} -88,${-218 + Math.sin(t * 7 + 2) * 18}`} stroke={INK} strokeWidth={23} fill="none" strokeLinecap="round" />
          <path d={`M-22,-226 C-50,${-226 + Math.sin(t * 7) * 8} -62,${-210 + Math.sin(t * 7 + 1) * 14} -88,${-218 + Math.sin(t * 7 + 2) * 18}`} stroke={A.sciarpa} strokeWidth={14} fill="none" strokeLinecap="round" />
        </g> : null}
        {/* braccio vicino */}
        {A.bastone ? <path d={`M${m1[0]},${m1[1] - 34} L${m1[0] + 14 - s * 10},0`} stroke={INK} strokeWidth={13} strokeLinecap="round" /> : null}
        {A.bastone ? <path d={`M${m1[0]},${m1[1] - 34} L${m1[0] + 14 - s * 10},0`} stroke="#9C6B3C" strokeWidth={6} strokeLinecap="round" /> : null}
        <Arto a={[sp[0] - 4, sp[1] + 6]} b={e1} c={m1} w={23 + lar} col={A.maglia} col2={A.cappotto ? A.maglia : A.pelle} w2={A.cappotto ? 28 : 17} />
        {mano(m1)}
      </g>
    );
  };

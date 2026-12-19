// Personaggi in STILE ANIME (Gio 19/12: "come in un anime: disegni fatti bene, dettagli, non omini tondi tipo Paint").
// Proporzioni vere, linee sottili scure (non nere), ombre a zone nette (cel shading) con luce da un lato, capelli a ciocche
// appuntite con riflesso, occhi grandi con iride sfumata e due luci, vestiti con pieghe.
// Inquadrature tipiche: mezzo busto (AnimeBusto) per dialoghi e reazioni, primo piano = stesso busto con più zoom.
// Uso:  import {AnimeBusto} from './anime';   <AnimeBusto t={t} x={540} y={900} s={1.4} espressione="perplesso" posa="grattatesta" />
import React from 'react';

export type Espressione = 'calmo' | 'sorpreso' | 'perplesso' | 'preoccupato' | 'arrabbiato' | 'sollevato' | 'scioccato';
export type PosaBusto = 'giu' | 'grattatesta' | 'alza_spalle' | 'indica' | 'telefono' | 'braccia_conserte';

export type Aspetto = {
  pelle?: string; pelleOmbra?: string; capelli?: string; capelliLuce?: string; occhi?: string;
  camicia?: string; camiciaOmbra?: string; giacca?: string | null; cravatta?: string | null; badge?: boolean;
  occhiali?: boolean; barba?: boolean; taglio?: 'corto' | 'spettinato' | 'lungo' | 'pettinato';
};

const LINEA = '#2A1A18';
const ombraDi = (hex: string, k = 0.78) => {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.round(((n >> 16) & 255) * k), g = Math.round(((n >> 8) & 255) * k), b = Math.round((n & 255) * (k + 0.08));
  return `rgb(${r},${g},${Math.min(255, b)})`;
};

// ------------------------------------------------------------------------------------------------ occhio
const Occhio: React.FC<{x: number; y: number; lato: 1 | -1; col: string; chiuso: number; apertura: number; gx: number; gy: number; w?: number}> =
  ({x, y, lato, col, chiuso, apertura, gx, gy, w = 1}) => {
  const a = Math.max(0.06, apertura * (1 - chiuso));     // 0 chiuso - 1 aperto - 1.3 sbarrato
  const L = 34 * w, Hh = 26 * a;
  const id = `iride${lato}`;
  // forma dell'occhio (palpebra superiore più spessa, angolo esterno affilato)
  const occhio = `M${x - L},${y + 4} C${x - L * 0.7},${y - Hh} ${x + L * 0.6},${y - Hh - 2} ${x + L},${y - 4} C${x + L * 0.7},${y + Hh * 0.75} ${x - L * 0.6},${y + Hh * 0.8} ${x - L},${y + 4} Z`;
  return (
    <g>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={ombraDi(col, 0.35)} /><stop offset="0.55" stopColor={col} /><stop offset="1" stopColor={ombraDi(col, 1.25)} />
        </linearGradient>
        <clipPath id={`clip-occhio${lato}`}><path d={occhio} /></clipPath>
      </defs>
      <path d={occhio} fill="#FBFAF7" />
      <g clipPath={`url(#clip-occhio${lato})`}>
        {/* ombra della palpebra sul bianco */}
        <path d={`M${x - L},${y - 30} H${x + L} V${y - Hh * 0.35} Q${x},${y - Hh * 0.6} ${x - L},${y - Hh * 0.35} Z`} fill="#C9C2D6" />
        <ellipse cx={x + gx * 8} cy={y + gy * 5 + 2} rx={17 * w} ry={22} fill={`url(#${id})`} stroke={LINEA} strokeWidth={2.5} />
        <ellipse cx={x + gx * 8} cy={y + gy * 5 + 4} rx={8 * w} ry={11} fill="#120A0A" />
        <ellipse cx={x + gx * 8 + 6} cy={y + gy * 5 - 8} rx={6} ry={7} fill="#fff" />
        <circle cx={x + gx * 8 - 7} cy={y + gy * 5 + 12} r={3} fill="#fff" opacity={0.85} />
        <path d={`M${x - 14 * w + gx * 8},${y + 14} Q${x + gx * 8},${y + 22} ${x + 14 * w + gx * 8},${y + 14}`} stroke={ombraDi(col, 1.5)} strokeWidth={3} fill="none" opacity={0.7} />
      </g>
      {/* linea superiore spessa con ciglia */}
      <path d={`M${x - L - 4},${y + 6} C${x - L * 0.7},${y - Hh - 3} ${x + L * 0.6},${y - Hh - 5} ${x + L + 6},${y - 6} L${x + L + 2},${y - 1} C${x + L * 0.5},${y - Hh + 2} ${x - L * 0.6},${y - Hh + 4} ${x - L},${y + 6} Z`}
        fill={LINEA} />
      <path d={`M${x + L * lato + 4 * lato},${y - 5} l${10 * lato},-6`} stroke={LINEA} strokeWidth={4} strokeLinecap="round" />
      {/* linea inferiore sottile */}
      <path d={`M${x - L * 0.75},${y + Hh * 0.72 + 2} Q${x},${y + Hh * 0.95 + 2} ${x + L * 0.8},${y + Hh * 0.55}`} stroke={LINEA} strokeWidth={2} fill="none" opacity={0.75} />
      {chiuso > 0.7 ? <path d={`M${x - L},${y + 2} Q${x},${y + 10} ${x + L},${y + 2}`} stroke={LINEA} strokeWidth={4} fill="none" /> : null}
    </g>
  );
};

// ------------------------------------------------------------------------------------------------ espressioni
const VOLTO: Record<Espressione, {sop: [number, number, number]; ap: number; bocca: string; rossore?: boolean; sudore?: boolean}> = {
  // sopracciglia: [inclinazione interna (gradi, + = arrabbiato), alzata (px), curva]
  calmo: {sop: [0, 0, 4], ap: 0.95, bocca: 'neutra'},
  sorpreso: {sop: [-10, -16, 8], ap: 1.25, bocca: 'o'},
  perplesso: {sop: [-6, -6, 2], ap: 0.9, bocca: 'storta', sudore: true},
  preoccupato: {sop: [-16, -6, 6], ap: 1.0, bocca: 'giu', sudore: true},
  arrabbiato: {sop: [18, 6, 0], ap: 0.8, bocca: 'denti'},
  sollevato: {sop: [-4, -4, 6], ap: 0.55, bocca: 'sorriso', rossore: true},
  scioccato: {sop: [-14, -20, 10], ap: 1.35, bocca: 'aperta', sudore: true},
};

// ------------------------------------------------------------------------------------------------ testa
export const AnimeTesta: React.FC<{t: number; a: Required<Aspetto>; esp: Espressione; parla?: number; gx?: number; gy?: number; ciglia?: number}> =
  ({t, a, esp, parla = 0, gx = 0.3, gy = 0, ciglia = 0}) => {
  const v = VOLTO[esp];
  const ombra = a.pelleOmbra;
  const bocca = parla > 0.05 ? 'parla' : v.bocca;
  const sop = (lato: 1 | -1) => {
    const [inc, alza, curva] = v.sop;
    const cx = lato * 42 + 2, cy = -18 + alza;
    const x0 = cx - 30 * lato, x1 = cx + 30 * lato;
    const yIn = cy + (inc * 0.9), yOut = cy - inc * 0.25;
    return <path d={`M${x0},${yIn} Q${cx},${cy - curva - 6} ${x1},${yOut + 2} L${x1},${yOut + 9} Q${cx},${cy - curva + 4} ${x0},${yIn + 8} Z`} fill={a.capelli} stroke={LINEA} strokeWidth={1.5} />;
  };
  return (
    <g>
      {/* capelli dietro (massa) */}
      {a.taglio === 'pettinato' || a.taglio === 'lungo' ? <path d="M-102,-40 C-112,-120 -60,-176 6,-178 C78,-180 118,-124 108,-40 C104,10 96,40 88,60 L-92,60 C-100,20 -104,-10 -102,-40 Z" fill={ombraDi(a.capelli, 0.8)} stroke={LINEA} strokeWidth={3} /> : <path d="M-108,-30 L-128,-60 L-112,-84 L-138,-120 L-104,-130 L-116,-176 L-70,-168 L-60,-214 L-20,-190 L8,-232 L34,-192 L74,-216 L80,-170 L124,-178 L110,-130 L140,-112 L112,-80 L126,-50 L104,-30 C104,10 96,40 88,60 L-92,60 C-100,20 -106,0 -108,-30 Z" fill={ombraDi(a.capelli, 0.8)} stroke={LINEA} strokeWidth={3} strokeLinejoin="round" />}
      {a.taglio === 'lungo' ? <path d="M-104,-20 C-120,80 -110,170 -70,220 L-40,120 Z M100,-20 C116,80 110,170 70,220 L50,110 Z" fill={a.capelli} stroke={LINEA} strokeWidth={3} /> : null}
      {/* orecchio */}
      <path d="M-92,6 C-112,-6 -118,22 -110,40 C-104,56 -92,60 -86,52 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3} />
      <path d="M-100,18 C-106,26 -102,40 -94,44" stroke={ombra} strokeWidth={5} fill="none" />
      {/* viso */}
      <path d="M-90,-40 C-92,20 -78,70 -40,108 C-18,128 4,138 20,134 C52,118 80,80 90,26 C94,-4 94,-30 92,-44 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
      {/* ombra a zona sul lato in ombra + sotto la frangia */}
      <path d="M-90,-40 C-92,20 -78,70 -40,108 C-18,128 0,136 14,134 C-10,120 -40,90 -56,50 C-66,20 -66,-10 -60,-40 Z" fill={ombra} opacity={0.9} />
      <path d="M-90,-44 L92,-44 C94,-30 94,-20 93,-14 C60,-24 30,-10 0,-20 C-30,-8 -60,-26 -90,-16 Z" fill={ombra} opacity={0.85} />
      {/* guance */}
      {v.rossore ? <><ellipse cx={-48} cy={58} rx={22} ry={8} fill="#E8837A" opacity={0.45} /><ellipse cx={58} cy={56} rx={20} ry={7} fill="#E8837A" opacity={0.45} /></> : null}
      {a.barba ? <path d="M-74,62 C-60,104 -20,134 18,132 C50,120 76,90 84,54 C70,80 50,96 20,104 C-12,104 -50,90 -74,62 Z" fill={a.capelli} opacity={0.35} /> : null}
      {/* occhi */}
      <Occhio x={-40} y={22} lato={-1} col={a.occhi} chiuso={ciglia} apertura={v.ap} gx={gx} gy={gy} w={0.95} />
      <Occhio x={44} y={20} lato={1} col={a.occhi} chiuso={ciglia} apertura={v.ap} gx={gx} gy={gy} w={0.9} />
      {sop(-1)}{sop(1)}
      {a.occhiali ? <g fill="none" stroke="#3A2A24" strokeWidth={4}><rect x={-82} y={-6} width={78} height={56} rx={14} /><rect x={6} y={-8} width={76} height={56} rx={14} /><path d="M-4,14 Q2,8 6,14" /><path d="M-82,12 L-96,6" />
        <path d="M-70,4 L-50,30 M16,2 L36,28" stroke="#fff" strokeWidth={4} opacity={0.5} /></g> : null}
      {/* naso: una linea e una piccola ombra, come negli anime */}
      <path d="M8,48 L16,72 L6,76" stroke={LINEA} strokeWidth={2.5} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M8,50 L15,71 L4,74 Z" fill={ombra} opacity={0.8} />
      {/* bocca */}
      <g transform="translate(14 100)">
        {bocca === 'neutra' ? <path d="M-22,0 Q0,3 20,-1" stroke={LINEA} strokeWidth={3} fill="none" strokeLinecap="round" /> : null}
        {bocca === 'storta' ? <path d="M-20,4 Q-4,-2 6,0 Q14,2 22,-6" stroke={LINEA} strokeWidth={3} fill="none" strokeLinecap="round" /> : null}
        {bocca === 'giu' ? <path d="M-20,4 Q0,-6 20,4" stroke={LINEA} strokeWidth={3} fill="none" strokeLinecap="round" /> : null}
        {bocca === 'sorriso' ? <path d="M-22,-4 Q0,12 22,-4" stroke={LINEA} strokeWidth={3} fill="none" strokeLinecap="round" /> : null}
        {bocca === 'o' ? <ellipse cx={0} cy={2} rx={9} ry={12} fill="#6B2626" stroke={LINEA} strokeWidth={3} /> : null}
        {bocca === 'aperta' || bocca === 'denti' || bocca === 'parla' ? (() => {
          const h = bocca === 'parla' ? 4 + parla * 16 : bocca === 'aperta' ? 22 : 14;
          return <g>
            <path d={`M-22,-2 Q0,${-6} 22,-2 Q14,${h + 4} 0,${h + 6} Q-14,${h + 4} -22,-2 Z`} fill="#5A1E22" stroke={LINEA} strokeWidth={3} strokeLinejoin="round" />
            <path d={`M-18,0 Q0,-3 18,0 L16,5 Q0,3 -16,5 Z`} fill="#fff" />
            {h > 10 ? <ellipse cx={2} cy={h} rx={10} ry={4} fill="#C8575A" /> : null}
          </g>;
        })() : null}
      </g>
      {v.sudore ? <path d={`M96,${-30 + (t * 30) % 20} q8,14 0,22 q-8,-8 0,-22 Z`} fill="#BFE6FF" stroke="#4A8AB8" strokeWidth={2.5} /> : null}
      {/* frangia a ciocche appuntite */}
      <path d={a.taglio === 'pettinato'
        ? 'M-104,-40 C-110,-130 -50,-182 10,-180 C80,-178 120,-120 106,-36 C96,-70 80,-96 50,-108 C30,-80 -10,-66 -46,-62 C-70,-60 -90,-52 -104,-40 Z'
        : 'M-110,40 L-112,-40 C-124,-130 -60,-190 8,-190 C86,-188 128,-128 110,-36 L102,30 L92,-30 L88,-6 L72,-64 L54,-14 L38,-72 L16,-22 L2,-82 L-20,-18 L-36,-74 L-58,-24 L-70,-64 L-86,-10 L-90,-40 L-96,20 Z'}
        fill={a.capelli} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
      {/* ciocche sopra e riflesso a fascia (tipico anime) */}
      {a.taglio !== 'pettinato' ? <path d="M-60,-150 L-96,-120 L-70,-136 Z M40,-170 L84,-176 L60,-160 Z M-10,-182 L-30,-206 L6,-184 Z" fill={a.capelli} stroke={LINEA} strokeWidth={3} strokeLinejoin="round" /> : null}
      <path d="M-74,-126 C-40,-146 20,-150 70,-128 L62,-116 L48,-132 L36,-112 L20,-136 L4,-114 L-12,-138 L-26,-114 L-42,-134 L-56,-112 Z" fill={a.capelliLuce} opacity={0.85} />
      <path d="M-70,-50 L-62,-74 M28,-44 L40,-70" stroke={ombraDi(a.capelli, 0.6)} strokeWidth={3} />
    </g>
  );
};

// ------------------------------------------------------------------------------------------------ busto
/** Personaggio a mezzo busto in stile anime. Origine = centro del collo alla base; testa ~200 px di larghezza a s=1.
 *  t: secondi; espressione e posa cambiano con la storia; parla 0-1 (usa parla() di scena.tsx); ciglia 0-1 (ciglia()).
 *  gira: rotazione della testa (gradi); gx/gy: dove guardano gli occhi (-1..1). */
export const AnimeBusto: React.FC<{t: number; x: number; y: number; s?: number; aspetto?: Aspetto; espressione?: Espressione; posa?: PosaBusto;
  parla?: number; ciglia?: number; gira?: number; gx?: number; gy?: number; flip?: boolean; respiro?: boolean}> =
  ({t, x, y, s = 1, aspetto = {}, espressione = 'calmo', posa = 'giu', parla = 0, ciglia = 0, gira = 0, gx = 0.3, gy = 0, flip, respiro = true}) => {
  const a: Required<Aspetto> = {
    pelle: '#E9B98F', pelleOmbra: '#C98E6A', capelli: '#1C1A24', capelliLuce: '#4A5470', occhi: '#5A3A22',
    camicia: '#F3F5F7', camiciaOmbra: '#B9C3D3', giacca: null, cravatta: '#7A1F2B', badge: false, occhiali: false, barba: false, taglio: 'spettinato',
    ...aspetto,
  } as Required<Aspetto>;
  const br = respiro ? Math.sin(t * 2.1) * 3 : 0;
  const spalle = posa === 'alza_spalle' ? -26 : 0;
  const cam = a.camicia, camO = a.camiciaOmbra;
  const giacca = a.giacca;
  const manica = giacca || cam, manicaO = giacca ? ombraDi(giacca, 0.72) : camO;

  // braccio: spalla -> gomito -> polso con mano. Angoli in gradi da "giù".
  const braccio = (lato: 1 | -1, a1: number, a2: number, mano: 'aperta' | 'pugno' | 'dito' | 'palmo' = 'aperta', dietro = false) => {
    const sx = lato * 168, sy = 66 + spalle;
    const r = (d: number) => (d * Math.PI) / 180;
    const ex = sx + Math.sin(r(a1)) * 215 * lato, ey = sy + Math.cos(r(a1)) * 215;
    const wx = ex + Math.sin(r(a2)) * 190 * lato, wy = ey + Math.cos(r(a2)) * 190;
    const seg = (x0: number, y0: number, x1: number, y1: number, w0: number, w1: number) => {
      const ang = Math.atan2(y1 - y0, x1 - x0) + Math.PI / 2;
      const c = Math.cos(ang), sn = Math.sin(ang);
      return `M${x0 + c * w0},${y0 + sn * w0} L${x1 + c * w1},${y1 + sn * w1} L${x1 - c * w1},${y1 - sn * w1} L${x0 - c * w0},${y0 - sn * w0} Z`;
    };
    const angM = (Math.atan2(wy - ey, wx - ex) * 180) / Math.PI - 90;
    return (
      <g opacity={dietro ? 1 : 1}>
        <path d={seg(sx, sy, ex, ey, 44, 34)} fill={manica} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
        <path d={seg(sx - lato * 14, sy, ex - lato * 10, ey, 20, 14)} fill={manicaO} opacity={0.9} />
        <circle cx={ex} cy={ey} r={33} fill={manica} />
        <path d={seg(ex, ey, wx, wy, 33, 26)} fill={manica} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
        <path d={seg(ex - lato * 10, ey, wx - lato * 8, wy, 14, 11)} fill={manicaO} opacity={0.9} />
        <path d={`M${ex - 20},${ey + 10} q14,-8 28,4 M${(ex + wx) / 2},${(ey + wy) / 2 - 10} q10,6 22,0`} stroke={manicaO} strokeWidth={4} fill="none" />
        {/* polsino */}
        <g transform={`translate(${wx} ${wy}) rotate(${angM})`}>
          <rect x={-30} y={-12} width={60} height={22} rx={5} fill={cam} stroke={LINEA} strokeWidth={3} />
          {/* mano */}
          <g transform={`translate(0 ${12}) scale(${lato * 0.82} 0.82)`}>
            {mano === 'pugno' ? <path d="M-34,0 C-40,30 -34,62 0,66 C30,66 40,40 36,6 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3} /> : (
              <g>
                <path d="M-34,0 C-38,26 -34,50 -20,60 L22,60 C34,46 38,24 34,0 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3} strokeLinejoin="round" />
                {mano === 'dito'
                  ? <path d="M-8,56 L-10,118 C-10,128 4,128 4,118 L8,58 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3} />
                  : [-24, -8, 8, 22].map((fx, i) => <path key={i} d={`M${fx - 7},56 L${fx - 8},${96 - Math.abs(i - 1.5) * 8} C${fx - 8},${104 - Math.abs(i - 1.5) * 8} ${fx + 6},${104 - Math.abs(i - 1.5) * 8} ${fx + 6},${96 - Math.abs(i - 1.5) * 8} L${fx + 7},56 Z`} fill={a.pelle} stroke={LINEA} strokeWidth={2.5} />)}
                <path d="M30,10 C52,20 56,40 44,52 C40,56 34,52 34,46 L28,24 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3} />
                <path d="M-34,4 C-36,24 -32,44 -22,56 L-10,56 C-20,40 -22,22 -20,4 Z" fill={a.pelleOmbra} opacity={0.8} />
              </g>
            )}
          </g>
        </g>
      </g>
    );
  };

  // pose delle braccia: [spalla, gomito, mano] per lato sinistro (-1) e destro (1)
  const P: Record<PosaBusto, [[number, number, any], [number, number, any]]> = {
    giu: [[8, -4, 'aperta'], [8, -4, 'aperta']],
    grattatesta: [[8, -4, 'aperta'], [150, 248 + Math.sin(t * 9) * 5, 'aperta']],
    alza_spalle: [[16, 70, 'palmo'], [16, 70, 'palmo']],
    indica: [[8, -4, 'aperta'], [70, 85, 'dito']],
    telefono: [[8, -4, 'aperta'], [20, 170, 'pugno']],
    braccia_conserte: [[20, 120, 'pugno'], [24, 110, 'pugno']],
  };
  const [bs, bd] = P[posa];
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {/* corpo */}
      <g transform={`translate(0 ${br})`}>
        {posa !== 'braccia_conserte' ? braccio(-1, bs[0], bs[1], bs[2], true) : null}
        {/* busto con camicia (spalle larghe, vita più stretta) */}
        <path d={`M-52,0 C-90,${14 + spalle * 0.4} -140,${24 + spalle} -172,${52 + spalle} C-196,${74 + spalle} -200,${130 + spalle} -196,200 C-190,330 -176,480 -166,700 L166,700 C176,480 190,330 196,200 C200,${130 + spalle} 196,${74 + spalle} 172,${52 + spalle} C140,${24 + spalle} 90,${14 + spalle * 0.4} 52,0 Z`}
          fill={giacca || cam} stroke={LINEA} strokeWidth={4} strokeLinejoin="round" />
        {/* ombra a zona: lato lontano dalla luce */}
        <path d={`M-52,0 C-90,${14 + spalle * 0.4} -140,${24 + spalle} -172,${52 + spalle} C-196,${74 + spalle} -200,${130 + spalle} -196,200 C-190,330 -176,480 -166,700 L-96,700 C-100,480 -96,250 -60,90 C-50,50 -46,20 -40,4 Z`} fill={giacca ? ombraDi(giacca, 0.72) : camO} />
        <path d="M-60,4 L60,4 C50,40 20,64 0,66 C-22,64 -50,40 -60,4 Z" fill={camO} opacity={0.9} />
        {giacca ? (
          <g>
            {/* camicia e risvolti della giacca */}
            <path d="M-70,6 L0,250 L70,6 Z" fill={cam} stroke={LINEA} strokeWidth={3} />
            <path d="M-70,6 L-110,90 L-60,120 L-20,330 L0,250 Z" fill={ombraDi(giacca, 0.85)} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
            <path d="M70,6 L110,90 L62,120 L22,330 L0,250 Z" fill={giacca} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
            <circle cx={10} cy={420} r={9} fill={ombraDi(giacca, 0.6)} stroke={LINEA} strokeWidth={2.5} />
            <path d="M120,340 L190,330" stroke={LINEA} strokeWidth={3} />
          </g>
        ) : (
          <g>
            {/* abbottonatura e pieghe della camicia */}
            <path d="M4,60 L8,700" stroke={camO} strokeWidth={10} />
            <path d="M4,60 L8,700" stroke={LINEA} strokeWidth={2} opacity={0.6} />
            {[140, 250, 360, 470].map((by) => <circle key={by} cx={6 + by * 0.004} cy={by} r={6} fill="#E8ECF2" stroke={LINEA} strokeWidth={2} />)}
            <path d="M-150,300 Q-110,330 -70,316 M110,260 Q140,300 170,296 M-60,520 Q-20,500 20,530 M80,600 Q120,580 160,610" stroke={camO} strokeWidth={6} fill="none" strokeLinecap="round" />
            <path d="M150,120 C160,200 170,300 180,380" stroke="#fff" strokeWidth={10} opacity={0.6} strokeLinecap="round" />
            {/* taschino */}
            <path d="M60,170 H140 V250 Q100,262 60,250 Z" fill="none" stroke={camO} strokeWidth={4} />
            <rect x={100} y={150} width={10} height={48} rx={3} fill="#2A4A8A" stroke={LINEA} strokeWidth={2} />
          </g>
        )}
        {/* collo */}
        <path d="M-40,-80 L-44,30 C-26,56 26,56 44,30 L40,-80 Z" fill={a.pelle} stroke={LINEA} strokeWidth={3.5} />
        <path d="M-40,-80 L-44,30 C-34,42 -18,50 0,52 C-10,20 -14,-30 -12,-80 Z" fill={a.pelleOmbra} />
        <path d="M-40,-60 Q0,-20 44,-64 L46,-40 Q0,0 -44,-34 Z" fill={a.pelleOmbra} opacity={0.9} />
        {/* colletto */}
        <path d="M-66,0 L-50,-20 L0,60 L-36,90 Z" fill={cam} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
        <path d="M66,0 L50,-20 L0,60 L38,92 Z" fill={cam} stroke={LINEA} strokeWidth={3.5} strokeLinejoin="round" />
        <path d="M-60,-2 L-40,74 L-30,80 L-52,0 Z" fill={camO} />
        {a.cravatta ? (
          <g>
            <path d="M-16,52 L16,52 L22,82 L0,94 L-22,82 Z" fill={a.cravatta} stroke={LINEA} strokeWidth={3} strokeLinejoin="round" />
            <path d="M-14,90 L14,90 L34,380 L0,430 L-34,380 Z" fill={a.cravatta} stroke={LINEA} strokeWidth={3} strokeLinejoin="round" />
            <path d="M-14,90 L0,90 L0,430 L-34,380 Z" fill={ombraDi(a.cravatta, 0.7)} />
            {[150, 220, 290].map((sy) => <path key={sy} d={`M-24,${sy} L26,${sy - 30}`} stroke={ombraDi(a.cravatta, 1.4)} strokeWidth={6} opacity={0.5} />)}
          </g>
        ) : null}
        {a.badge ? (
          <g>
            <path d="M-50,10 L-80,330 M50,10 L-50,330" stroke="#2B5BA8" strokeWidth={7} fill="none" />
            <g transform="translate(-66 330) rotate(4)">
              <rect x={-50} y={0} width={100} height={130} rx={8} fill="#FAFAFA" stroke={LINEA} strokeWidth={3} />
              <rect x={-50} y={0} width={100} height={30} rx={8} fill="#006A4E" />
              <circle cx={0} cy={15} r={8} fill="#F42A41" />
              <rect x={-34} y={42} width={36} height={44} rx={4} fill="#C9B7A2" />
              <rect x={10} y={48} width={30} height={6} rx={3} fill="#999" /><rect x={10} y={62} width={24} height={6} rx={3} fill="#bbb" />
              <rect x={-34} y={98} width={68} height={14} fill="#1A1A1A" opacity={0.7} />
              <path d="M-44,6 L-20,6" stroke="#fff" strokeWidth={4} opacity={0.5} />
            </g>
          </g>
        ) : null}
        {posa === 'braccia_conserte' ? (
          <g>
            <path d="M-210,90 C-240,260 -150,360 0,350 C150,360 240,260 212,90 L200,420 L-200,420 Z" fill={manica} stroke={LINEA} strokeWidth={4} />
            <path d="M-170,300 C-80,250 80,250 170,300 C120,350 -120,350 -170,300 Z" fill={manicaO} stroke={LINEA} strokeWidth={3.5} />
            <path d="M-150,290 C-60,240 60,250 140,270" stroke={LINEA} strokeWidth={3} fill="none" />
          </g>
        ) : braccio(1, bd[0], bd[1], bd[2])}
      </g>
      {/* testa */}
      <g transform={`translate(${gira * 0.8} ${-176 + br * 0.6}) rotate(${gira})`}>
        <AnimeTesta t={t} a={a} esp={espressione} parla={parla} gx={gx} gy={gy} ciglia={ciglia} />
      </g>
    </g>
  );
};

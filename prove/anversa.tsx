// Video su misura: il colpo di Anversa (2003). Un solo mondo disegnato: lo spaccato del Centro dei Diamanti,
// la camera scende, entra, si avvicina agli oggetti. Ogni frase ha la sua azione, sincronizzata sulle parole.
import React from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {SuMisuraProps, quando, tra, molla, Tra, useT, fraseOra, W, INK} from './kit';
import {Persona, posaC} from '../Persone';

const ORO = '#F2C14E', ROSSO = '#E0352B', BLU = '#1B2A4A', CARTA = '#F4ECD8', VERDE = '#2FB57A';

// ---------------------------------------------------------------- pezzi disegnati
const Diamante: React.FC<{x: number; y: number; s?: number; t: number; k?: number}> = ({x, y, s = 1, t, k = 0}) => {
  const g = 0.5 + 0.5 * Math.sin(t * 5 + k * 1.7);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={46} rx={34} ry={7} fill="black" opacity={0.3} />
      <path d="M-40,-14 L-24,-34 H24 L40,-14 L0,40 Z" fill="#BFEFFF" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <path d="M-40,-14 L-24,-34 H-10 L-10,-14 Z" fill="#E8FBFF" /><path d="M10,-14 L24,-34 L40,-14 L0,40 Z" fill="#8FD3EC" opacity={0.7} />
      <path d="M-40,-14 H40 M-24,-34 L-10,-14 L0,40 L10,-14 L24,-34 M-10,-14 L0,-34 L10,-14" stroke="#5AB8D8" strokeWidth={3} fill="none" />
      <path d={`M28,-44 l4,10 l10,4 l-10,4 l-4,10 l-4,-10 l-10,-4 l10,-4 Z`} fill="white" opacity={g} />
    </g>
  );
};

const Panino: React.FC<{x: number; y: number; s?: number; morso?: boolean}> = ({x, y, s = 1, morso = true}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <defs><clipPath id="morso"><path d="M-170,-80 H170 V80 H-170 Z M120,-90 a40,40 0 1,0 0.1,0 Z M150,-20 a38,38 0 1,0 0.1,0 Z" clipRule="evenodd" /></clipPath></defs>
    <g clipPath={morso ? 'url(#morso)' : undefined}>
      <path d="M-160,10 Q-160,-60 0,-64 Q160,-60 160,10 Z" fill="#E0A55A" stroke={INK} strokeWidth={6} />
      {[-90, -30, 30, 90].map((sx) => <ellipse key={sx} cx={sx} cy={-36} rx={8} ry={4} fill="#F6E3B4" />)}
      <path d="M-166,10 Q-120,30 -80,12 Q-40,32 0,12 Q40,32 80,12 Q120,30 166,10 L166,22 H-166 Z" fill="#6DBE45" stroke={INK} strokeWidth={4} />
      <rect x={-162} y={20} width={324} height={22} rx={8} fill="#D9534F" stroke={INK} strokeWidth={4} />
      {[-110, -40, 30, 100].map((sx) => <circle key={sx} cx={sx} cy={31} r={5} fill="#F7C6C0" />)}
      <path d="M-160,40 Q0,52 160,40 Q160,70 0,72 Q-160,70 -160,40 Z" fill="#D8964A" stroke={INK} strokeWidth={6} />
    </g>
  </g>
);

const Cifra: React.FC<{x: number; y: number; testo: string; size?: number; col?: string; o?: number}> = ({x, y, testo, size = 90, col = 'white', o = 1}) => (
  <text x={x} y={y} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={size} fill={col} stroke={INK} strokeWidth={size / 14}
    paintOrder="stroke" opacity={o}>{testo}</text>
);

const Etichetta: React.FC<{x: number; y: number; sopra?: string; testo: string; col?: string; p: number}> = ({x, y, sopra, testo, col = ROSSO, p}) => {
  const w = Math.max(300, testo.length * 38 + 80);
  return (
    <g transform={`translate(${x} ${y}) scale(${p}) rotate(${(1 - p) * -8})`} opacity={Math.min(1, p * 2)}>
      <rect x={-w / 2} y={-54} width={w} height={108} rx={14} fill={col} stroke={INK} strokeWidth={6} />
      {sopra ? <text x={0} y={-22} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={26} fill="white" opacity={0.85}>{sopra}</text> : null}
      <text x={0} y={sopra ? 34 : 22} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={sopra ? 58 : 66} fill="white">{testo}</text>
    </g>
  );
};

// porta blindata rotonda vista di fronte: angolo della manopola, apertura 0-1
const Porta: React.FC<{x: number; y: number; s?: number; giro: number; apre: number; t: number}> = ({x, y, s = 1, giro, apre, t}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle r={262} fill="#1A1C22" opacity={0.5} transform="translate(10 16)" />
    <circle r={250} fill="#2A2E36" stroke={INK} strokeWidth={8} />
    {apre > 0 ? <circle r={232} fill="#FFE9A8" opacity={0.25 + 0.6 * apre} /> : null}
    <g transform={`translate(${-apre * 330} 0) scale(${1 - apre * 0.55} 1)`}>
      <circle r={232} fill="url(#metallo)" stroke={INK} strokeWidth={8} />
      <path d="M-200,-110 A232,232 0 0 1 -60,-224" stroke="white" strokeWidth={14} opacity={0.5} fill="none" strokeLinecap="round" />
      <circle r={190} fill="#B8C0C8" stroke="#6E7781" strokeWidth={6} />
      {Array.from({length: 12}).map((_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return <circle key={i} cx={Math.cos(a) * 210} cy={Math.sin(a) * 210} r={9} fill="#6E7781" />;
      })}
      <g transform={`rotate(${giro})`}>
        <circle r={78} fill="#5A626C" stroke={INK} strokeWidth={6} />
        {Array.from({length: 20}).map((_, i) => <rect key={i} x={-3} y={-74} width={6} height={i % 5 ? 12 : 22} fill="white" transform={`rotate(${i * 18})`} />)}
        <path d="M0,-40 V40 M-40,0 H40" stroke="#2A2E36" strokeWidth={14} strokeLinecap="round" />
      </g>
      <rect x={110} y={-20} width={70} height={40} rx={8} fill="#2A2E36" />
    </g>
    {apre > 0.6 ? <path d={`M-200,-150 L-560,${-420 - Math.sin(t * 3) * 10} L-560,${420 + Math.sin(t * 3) * 10} L-200,150 Z`} fill="#FFE9A8" opacity={0.18 * apre} /> : null}
  </g>
);

const Estintore: React.FC<{x: number; y: number; s?: number; spaccato: number; rec: boolean}> = ({x, y, s = 1, spaccato, rec}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-40} y={-120} width={80} height={220} rx={36} fill={ROSSO} stroke={INK} strokeWidth={6} />
    <rect x={-20} y={-150} width={40} height={36} fill="#333" stroke={INK} strokeWidth={5} />
    <path d="M18,-140 q60,0 50,60" fill="none" stroke="#222" strokeWidth={10} />
    <rect x={-30} y={-40} width={60} height={50} rx={6} fill="white" stroke={INK} strokeWidth={4} />
    {spaccato > 0 ? (
      <g opacity={spaccato}>
        <rect x={-34} y={-110} width={68} height={70} rx={10} fill="#1A1A1A" stroke="white" strokeWidth={4} strokeDasharray="10 6" />
        <rect x={-22} y={-96} width={44} height={30} rx={6} fill="#333" />
        <circle cx={0} cy={-81} r={12} fill="#5AB8D8" stroke="white" strokeWidth={3} />
        {rec ? <g><circle cx={56} cy={-130} r={12} fill={ROSSO} /><text x={74} y={-120} fontFamily="Anton" fontSize={30} fill={ROSSO}>REC</text></g> : null}
      </g>
    ) : null}
  </g>
);

const Sensore: React.FC<{x: number; y: number; s?: number; cieco: number; t: number}> = ({x, y, s = 1, cieco, t}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-70} y={-50} width={140} height={100} rx={20} fill="#E8E8E8" stroke={INK} strokeWidth={6} />
    <circle r={32} fill={cieco > 0.5 ? '#9A9A9A' : '#B3261E'} stroke={INK} strokeWidth={5} />
    {cieco < 0.5 ? [0, 1, 2].map((k) => {
      const r = 40 + ((t * 120 + k * 50) % 150);
      return <path key={k} d={`M${-r * 0.7},${r * 0.7} A${r},${r} 0 0 0 ${r * 0.7},${r * 0.7}`} fill="none" stroke={ROSSO} strokeWidth={5} opacity={1 - (r - 40) / 150} />;
    }) : null}
    {cieco > 0 ? <ellipse cx={0} cy={0} rx={90 * cieco} ry={60 * cieco} fill="white" opacity={0.55 * cieco} /> : null}
  </g>
);

const Bomboletta: React.FC<{x: number; y: number; s?: number; spruzzo: number}> = ({x, y, s = 1, spruzzo}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-34} y={-20} width={68} height={170} rx={14} fill="#E86AA6" stroke={INK} strokeWidth={6} />
    <rect x={-22} y={-44} width={44} height={26} rx={6} fill="#DDD" stroke={INK} strokeWidth={5} />
    <text x={0} y={80} textAnchor="middle" fontFamily="Anton" fontSize={34} fill="white" transform="rotate(-90 0 80)">LACCA</text>
    {spruzzo > 0 ? Array.from({length: 18}).map((_, i) => {
      const a = -2.4 + (i % 6) * 0.12, d = 30 + ((spruzzo * 600 + i * 37) % 220);
      return <circle key={i} cx={-20 + Math.cos(a) * d} cy={-40 + Math.sin(a) * d} r={5 + (i % 3) * 3} fill="white" opacity={0.7 * (1 - d / 260)} />;
    }) : null}
  </g>
);

const Cassette: React.FC<{x: number; y: number; aperte: number; t: number}> = ({x, y, aperte, t}) => {
  const col = 14, rig = 9, cw = 58, ch = 46;
  return (
    <g transform={`translate(${x - (col * cw) / 2} ${y})`}>
      <rect x={-14} y={-14} width={col * cw + 28} height={rig * ch + 28} rx={10} fill="#5A626C" stroke={INK} strokeWidth={6} />
      {Array.from({length: col * rig}).map((_, i) => {
        const c = i % col, r = Math.floor(i / col);
        const ord = (i * 53) % (col * rig);
        const open = ord < aperte;
        return (
          <g key={i} transform={`translate(${c * cw} ${r * ch})`}>
            <rect width={cw - 6} height={ch - 6} rx={4} fill={open ? '#1A1A1A' : '#B8C0C8'} stroke={INK} strokeWidth={2.5} />
            {open ? <path d={`M0,0 L${-14} ${-8} L${-14} ${ch - 14} L0,${ch - 6} Z`} fill="#D6DCE2" stroke={INK} strokeWidth={2} />
              : <circle cx={(cw - 6) / 2} cy={(ch - 6) / 2} r={5} fill="#6E7781" />}
            {open && (ord % 3 === 0) ? <circle cx={20} cy={18} r={4} fill="white" opacity={0.5 + 0.5 * Math.sin(t * 6 + i)} /> : null}
          </g>
        );
      })}
    </g>
  );
};

const Sacco: React.FC<{x: number; y: number; s?: number; r?: number; label?: string}> = ({x, y, s = 1, r = 0, label}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${r})`}>
    <path d="M-110,60 Q-140,-60 -40,-100 Q0,-130 40,-100 Q140,-60 110,60 Q0,110 -110,60 Z" fill="#2A2D34" stroke={INK} strokeWidth={6} />
    <path d="M-20,-112 q20,-40 40,0" fill="none" stroke={ORO} strokeWidth={10} />
    <path d="M-60,-40 q20,40 0,80 M40,-60 q30,50 10,100" stroke="#4A4E58" strokeWidth={6} fill="none" />
    {label ? <text x={0} y={20} textAnchor="middle" fontFamily="Anton" fontSize={44} fill={ORO}>{label}</text> : null}
  </g>
);

// edificio in spaccato: 3 piani sopra, 2 sotto terra; luci accese o notte
const Palazzo: React.FC<{t: number; notte: number; caveau: number}> = ({t, notte, caveau}) => (
  <g>
    {/* cielo */}
    <rect x={0} y={-1200} width={W} height={1800} fill={notte > 0.5 ? 'url(#notteG)' : 'url(#cieloG)'} />
    {notte > 0.5 ? Array.from({length: 40}).map((_, k) => <circle key={k} cx={(k * 211) % W} cy={-1150 + ((k * 137) % 700)} r={1.5 + (k % 3)} fill="white" opacity={0.4 + 0.6 * Math.abs(Math.sin(t * 2 + k))} />) : <Nuvole t={t} y={-900} />}
    {[0, 1, 2, 3, 4, 5].map((k) => <rect key={k} x={-40 + k * 200} y={260 - ((k * 53) % 140)} width={150} height={360} fill={notte > 0.5 ? '#141A38' : '#9FB6CC'} opacity={0.8} />)}
    {notte > 0.5 ? <circle cx={880} cy={-80} r={50} fill="#FFF3C4" /> : <circle cx={880} cy={-80} r={60} fill="#FFE58A" />}
    {/* terra */}
    <rect x={0} y={600} width={W} height={1400} fill="#6B4E36" />
    {Array.from({length: 30}).map((_, i) => <circle key={i} cx={(i * 137) % W} cy={640 + ((i * 89) % 1100)} r={8 + (i % 4) * 3} fill="#5A3F2A" />)}
    <rect x={0} y={588} width={W} height={24} fill="#555" />
    {[100, 980].map((lx) => <g key={lx}><rect x={lx - 6} y={400} width={12} height={190} fill="#333" /><circle cx={lx} cy={396} r={16} fill={notte > 0.5 ? '#FFE9A8' : '#DDD'} />{notte > 0.5 ? <circle cx={lx} cy={396} r={60} fill="#FFE9A8" opacity={0.25} filter="url(#bagliore)" /> : null}</g>)}
    {[250, 830].map((fx) => <g key={fx}><rect x={fx - 3} y={-150} width={6} height={110} fill="#555" /><path d={`M${fx},-150 q40,${10 + Math.sin(t * 3 + fx) * 8} 80,0 v50 q-40,${10 + Math.sin(t * 3 + fx) * 8} -80,0 Z`} fill={fx < 500 ? '#E0352B' : '#F2C14E'} stroke={INK} strokeWidth={3} /></g>)}
    {/* palazzo sopra */}
    <rect x={190} y={0} width={700} height={600} fill="#C9B79A" stroke={INK} strokeWidth={8} />
    <rect x={190} y={0} width={700} height={600} fill="#888" filter="url(#cemento)" />
    {[0, 1, 2].map((r) => <rect key={r} x={180} y={176 + r * 190} width={720} height={14} fill="#A8957A" stroke={INK} strokeWidth={3} />)}
    <rect x={470} y={470} width={140} height={130} fill="#3A2A1E" stroke={INK} strokeWidth={6} />
    <rect x={478} y={478} width={58} height={114} fill="#5A7A9A" opacity={0.7} /><rect x={544} y={478} width={58} height={114} fill="#5A7A9A" opacity={0.7} />
    <rect x={190} y={-40} width={700} height={50} fill="#A8957A" stroke={INK} strokeWidth={8} />
    <text x={540} y={-2} textAnchor="middle" fontFamily="Anton" fontSize={40} fill={INK}>DIAMOND CENTER</text>
    {[0, 1, 2].map((r) => [0, 1, 2, 3].map((c) => (
      <rect key={`${r}${c}`} x={230 + c * 165} y={40 + r * 190} width={130} height={130} fill={notte > 0.5 ? (r === 1 && c === 1 ? '#FFD97A' : '#1C2540') : '#9CC9F0'} stroke={INK} strokeWidth={5} />
    )))}
    {/* piani sotto terra */}
    <rect x={190} y={612} width={700} height={560} fill="#8A8A8A" stroke={INK} strokeWidth={8} />
    <rect x={190} y={612} width={700} height={560} fill="#888" filter="url(#cemento)" />
    <path d="M200,700 H880 M200,720 H880" stroke="#5E646E" strokeWidth={8} />
    {[260, 820].map((x) => <rect key={x} x={x} y={640} width={14} height={240} fill="#6E7781" />)}
    <path d="M190,890 H890" stroke={INK} strokeWidth={8} />
    <text x={230} y={660} fontFamily="Montserrat" fontWeight={800} fontSize={30} fill="#333">-1</text>
    <text x={230} y={940} fontFamily="Montserrat" fontWeight={800} fontSize={30} fill="#333">-2</text>
    {/* caveau */}
    <rect x={330} y={920} width={420} height={230} rx={12} fill="#3A3E46" stroke={INK} strokeWidth={8} />
    <rect x={330} y={920} width={420} height={230} rx={12} fill={ORO} opacity={caveau * (0.35 + 0.15 * Math.sin(t * 4))} />
    <text x={540} y={1050} textAnchor="middle" fontFamily="Anton" fontSize={56} fill={caveau > 0.3 ? ORO : '#777'}>CAVEAU</text>
  </g>
);

const ICONE = ['COMBINAZIONE', 'CHIAVE', 'CALORE', 'RADAR', 'MAGNETE', 'SISMICO', 'LUCE', 'TELECAMERE', 'GUARDIE', 'PORTA'];
const Icona: React.FC<{k: number}> = ({k}) => {
  const g: Record<number, React.ReactNode> = {
    0: <g><circle r={26} fill="none" stroke={INK} strokeWidth={6} /><path d="M0,-26 V-12" stroke={INK} strokeWidth={6} /></g>,
    1: <g><circle cx={-12} r={14} fill="none" stroke={INK} strokeWidth={6} /><path d="M2,0 H30 M22,0 V12" stroke={INK} strokeWidth={6} /></g>,
    2: <g><rect x={-7} y={-28} width={14} height={40} rx={7} fill="none" stroke={INK} strokeWidth={5} /><circle cy={18} r={12} fill={ROSSO} stroke={INK} strokeWidth={4} /></g>,
    3: <g>{[12, 22, 32].map((r) => <path key={r} d={`M${-r * 0.7},${-r * 0.7 + 10} A${r},${r} 0 0 1 ${r * 0.7},${-r * 0.7 + 10}`} fill="none" stroke={INK} strokeWidth={5} />)}</g>,
    4: <path d="M-22,-24 V4 a22,22 0 0 0 44,0 V-24 H10 V4 a10,10 0 0 1 -20,0 V-24 Z" fill={ROSSO} stroke={INK} strokeWidth={4} />,
    5: <path d="M-30,0 L-18,0 L-10,-22 L0,22 L10,-14 L18,0 L30,0" fill="none" stroke={INK} strokeWidth={5} />,
    6: <g><circle cy={-6} r={16} fill={ORO} stroke={INK} strokeWidth={4} /><path d="M-8,12 H8 M-6,20 H6" stroke={INK} strokeWidth={5} /></g>,
    7: <g><rect x={-26} y={-14} width={38} height={28} rx={5} fill="#444" stroke={INK} strokeWidth={4} /><path d="M12,-6 L28,-14 V14 L12,6 Z" fill="#444" stroke={INK} strokeWidth={4} /></g>,
    8: <g><circle cy={-12} r={12} fill="#F1C9A5" stroke={INK} strokeWidth={4} /><path d="M-20,26 Q-20,2 0,2 Q20,2 20,26 Z" fill="#1F3A68" stroke={INK} strokeWidth={4} /><rect x={-14} y={-28} width={28} height={8} fill="#1F3A68" /></g>,
    9: <g><circle r={26} fill="#9AA3AD" stroke={INK} strokeWidth={5} /><circle r={9} fill="#5A626C" /></g>,
  };
  return <>{g[k]}</>;
};


// ---------------------------------------------------------------- grafica curata (Gio 19/12): luci, ombre, materiali
const Defs: React.FC = () => (
  <defs>
    <filter id="ombra" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="10" floodColor="#000" floodOpacity="0.35" /></filter>
    <filter id="grana" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="3" /><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.10 0" /><feComposite in2="SourceGraphic" operator="in" /></filter>
    <filter id="cemento" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="4" seed="8" /><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.22 0" /><feComposite in2="SourceGraphic" operator="in" /></filter>
    <filter id="sfoca"><feGaussianBlur stdDeviation="6" /></filter>
    <filter id="bagliore" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18" /></filter>
    <radialGradient id="faro" cx="0.5" cy="0.38" r="0.6"><stop offset="0" stopColor="#3E5A92" /><stop offset="0.55" stopColor="#1B2A4A" /><stop offset="1" stopColor="#0B1226" /></radialGradient>
    <linearGradient id="muroG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2B2F38" /><stop offset="0.55" stopColor="#4A505C" /><stop offset="1" stopColor="#30343C" /></linearGradient>
    <linearGradient id="pavG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3A3E46" /><stop offset="1" stopColor="#16181D" /></linearGradient>
    <linearGradient id="cieloG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#4F8FD6" /><stop offset="0.7" stopColor="#A8D4F5" /><stop offset="1" stopColor="#E8F4FF" /></linearGradient>
    <linearGradient id="notteG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#060A24" /><stop offset="0.7" stopColor="#1A2350" /><stop offset="1" stopColor="#3A2E5A" /></linearGradient>
    <linearGradient id="erbaG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6FB352" /><stop offset="1" stopColor="#3E7A34" /></linearGradient>
    <linearGradient id="metallo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#E4E9EE" /><stop offset="0.45" stopColor="#A9B2BC" /><stop offset="0.55" stopColor="#C8D0D8" /><stop offset="1" stopColor="#7C8691" /></linearGradient>
    <linearGradient id="legno" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#6E4A2C" /><stop offset="0.5" stopColor="#8A5E38" /><stop offset="1" stopColor="#6A4428" /></linearGradient>
    <linearGradient id="carta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#F2E6CC" /><stop offset="1" stopColor="#D9C8A4" /></linearGradient>
    <radialGradient id="cono" cx="0.5" cy="0" r="1"><stop offset="0" stopColor="#FFF1C4" stopOpacity="0.55" /><stop offset="1" stopColor="#FFF1C4" stopOpacity="0" /></radialGradient>
  </defs>
);

// muro del sotterraneo: cemento con grana, pannelli rivettati, tubi, lampade con coni di luce, pavimento lucido
const Sotterraneo: React.FC<{t: number; w?: number; x0?: number}> = ({t, w = 1080, x0 = 0}) => (
  <g>
    <rect x={x0} width={w} height={1140} fill="url(#muroG)" />
    <rect x={x0} width={w} height={1140} fill="#888" filter="url(#cemento)" />
    {Array.from({length: Math.ceil(w / 270)}).map((_, k) => (
      <g key={k} transform={`translate(${x0 + k * 270} 0)`}>
        <rect x={10} y={640} width={250} height={480} rx={6} fill="#3E434D" stroke="#2A2D34" strokeWidth={4} />
        {[0, 1, 2, 3].map((j) => <circle key={j} cx={j % 2 ? 248 : 22} cy={j < 2 ? 652 : 1108} r={5} fill="#7C8691" />)}
        <path d="M40,700 H230 M40,1060 H230" stroke="#4E5460" strokeWidth={3} />
      </g>
    ))}
    <rect x={x0} y={70} width={w} height={22} fill="#5E646E" stroke="#2A2D34" strokeWidth={3} />
    <rect x={x0} y={104} width={w} height={12} fill="#8A6A2E" stroke="#2A2D34" strokeWidth={2} />
    {Array.from({length: Math.ceil(w / 360)}).map((_, k) => {
      const lx = x0 + 180 + k * 360, fl = 0.85 + 0.15 * Math.sin(t * 9 + k * 3) * Math.sin(t * 2.3 + k);
      return (
        <g key={k}>
          <path d={`M${lx - 40},150 L${lx - 260},1140 H${lx + 260} L${lx + 40},150 Z`} fill="url(#cono)" opacity={0.55 * fl} />
          <rect x={lx - 50} y={120} width={100} height={30} rx={8} fill="#2A2D34" />
          <ellipse cx={lx} cy={152} rx={44} ry={10} fill="#FFF1C4" opacity={fl} />
          <ellipse cx={lx} cy={160} rx={90} ry={40} fill="#FFF1C4" opacity={0.25 * fl} filter="url(#bagliore)" />
        </g>
      );
    })}
    <rect x={x0} y={1130} width={w} height={800} fill="url(#pavG)" />
    <rect x={x0} y={1130} width={w} height={8} fill="#5E646E" />
    {Array.from({length: 12}).map((_, k) => <path key={k} d={`M${x0 + k * 110},1138 L${x0 + k * 110 - 240},1920`} stroke="#2A2D34" strokeWidth={3} opacity={0.6} />)}
    {Array.from({length: 18}).map((_, k) => {
      const px = x0 + ((k * 173 + t * 14) % w), py = 300 + ((k * 97 + t * 9) % 800);
      return <circle key={k} cx={px} cy={py} r={2 + (k % 3)} fill="#FFF1C4" opacity={0.35} />;
    })}
  </g>
);

// panno di velluto con faro dall'alto (aggancio e finale)
const Velluto: React.FC<{t: number}> = ({t}) => (
  <g>
    <rect width={1080} height={1920} fill="url(#faro)" />
    {Array.from({length: 9}).map((_, k) => <path key={k} d={`M${k * 135 - 40},0 Q${k * 135 + 30 + Math.sin(t + k) * 12},600 ${k * 135 - 20},1300`} stroke="#0B1226" strokeWidth={34} opacity={0.35} fill="none" />)}
    <path d="M540,-40 L120,1180 H960 Z" fill="url(#cono)" opacity={0.45} />
    <ellipse cx={540} cy={1060} rx={460} ry={90} fill="#0B1226" opacity={0.6} />
    <rect width={1080} height={1920} fill="#888" filter="url(#grana)" />
  </g>
);

const Nuvole: React.FC<{t: number; y?: number}> = ({t, y = 120}) => (
  <g>
    {[0, 1, 2, 3].map((k) => {
      const x = ((k * 330 + t * (14 + k * 4)) % 1500) - 200;
      return (
        <g key={k} transform={`translate(${x} ${y + (k % 2) * 90}) scale(${0.8 + (k % 3) * 0.25})`} opacity={0.92}>
          <ellipse cx={0} cy={0} rx={90} ry={40} fill="white" /><ellipse cx={60} cy={-20} rx={60} ry={42} fill="white" /><ellipse cx={-50} cy={-14} rx={50} ry={34} fill="white" />
          <ellipse cx={10} cy={16} rx={110} ry={18} fill="#D8E8F5" />
        </g>
      );
    })}
  </g>
);

// ---------------------------------------------------------------- il video
export const Attuale: React.FC<SuMisuraProps> = ({parole, frasi}) => {
  const t = useT();
  const Q = (f: number, w?: string) => quando(frasi, parole, f, w);
  const F = (f: number) => frasi[f] ?? {s: 999, e: 999, testo: ''};
  const {i: fi} = fraseOra(frasi, t);

  // stanze: gruppi di frasi che restano nello stesso posto (dentro una stanza la camera si muove senza tagli)
  const stanze: [number, number][] = [[0, 0], [1, 3], [4, 5], [6, 9], [10, 15], [16, 16], [17, 19], [20, 21], [22, 23], [24, 25]];
  const si = stanze.findIndex(([a, b]) => fi >= a && fi <= b);
  const inizio = F(stanze[si][0]).s;
  // passaggio tra stanze: la nuova entra scivolando da destra in 0,35 s, con una piccola sfocatura di velocità
  const pIn = si === 0 ? 1 : tra(t, inizio, inizio + 0.35, Easing.out(Easing.cubic));

  const Notar = (x: number, y: number, s: number, az?: string, r = 0, mood: any = 'calm', flip = false, prop?: string, walking = false) => (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <Persona tipo="politico" colori={['#3A3F4A', '#B3261E', '#2A2D34']} pelle="#E8C09A" capelli="#2A2A2A" baffi mood={mood} flip={flip}
        posa={posaC(az, t, r, 3, walking)} frame={t * 30} prop={prop} />
    </g>
  );
  const Poliziotto = (x: number, y: number, s: number, az?: string, r = 0, flip = false, mood: any = 'angry') => (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <Persona tipo="poliziotto" pelle="#E0B48C" capelli="#8A5A2B" mood={mood} flip={flip} posa={posaC(az, t, r, 3, false)} frame={t * 30} />
    </g>
  );

  let scena: React.ReactNode = null;

  if (si === 0) {
    // AGGANCIO: un mucchio di diamanti che luccica, il contatore dei milioni; su "panino" il panino cade sopra
    const m = tra(t, 0.2, Q(0, 'diamanti') + 0.4, Easing.out(Easing.cubic));
    const tp = Q(0, 'panino');
    const cade = molla(t, tp - 0.25, 30, 9);
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <Velluto t={t} />
        {Array.from({length: 22}).map((_, k) => <Diamante key={k} x={540 + ((k * 97) % 640) - 320} y={1000 - Math.floor(k / 6) * 80 - ((k * 31) % 50)} s={1.5 + (k % 3) * 0.25} t={t} k={k} />)}
        <Cifra x={540} y={400} testo={`$ ${Math.round(100 * m)} MILIONI`} size={110} col={ORO} />
        <g transform={`translate(0 ${(1 - cade) * -900})`}><Panino x={540} y={820} s={1.9} /></g>
        {t > tp ? <g opacity={tra(t, tp, tp + 0.2)}><Cifra x={540} y={560} testo="TRADITI DA UN PANINO?!" size={64} col="white" /></g> : null}
      </svg>
    );
  } else if (si === 1) {
    // ANVERSA 2003 -> il palazzo in spaccato, la camera scende al caveau -> 10 sicurezze intorno
    const giu = tra(t, Q(2, 'sotto'), Q(2, 'sotto') + 1.2);
    const zoom = 1.35;
    const camY = interpolate(giu, [0, 1], [80, 560]);
    const notteSi = 0;
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <g transform={`translate(540 700) scale(${zoom}) translate(-540 ${-camY})`}>
          <Palazzo t={t} notte={notteSi} caveau={tra(t, Q(2, 'caveau'), Q(2, 'caveau') + 0.5)} />
          {/* cartolina di Anversa nella prima frase: la cattedrale e il porto */}
          <g opacity={1 - tra(t, F(2).s, F(2).s + 0.4)}>
            <rect x={0} y={-1200} width={1080} height={1790} fill="#7FB6E8" />
            <path d="M540,-560 l-30,140 h60 Z" fill="#C9B79A" stroke={INK} strokeWidth={6} />
            <rect x={500} y={-420} width={80} height={400} fill="#C9B79A" stroke={INK} strokeWidth={6} />
            {[0, 1, 2, 3, 4, 5, 6].map((k) => <rect key={k} x={60 + k * 140} y={-140 - ((k * 61) % 160)} width={110} height={760} fill={['#B86F50', '#D9A066', '#8E5B4A', '#C98E62'][k % 4]} stroke={INK} strokeWidth={5} />)}
            <rect x={500} y={-420} width={80} height={1010} fill="#C9B79A" stroke={INK} strokeWidth={6} />
            <path d="M0,590 H1080" stroke="#555" strokeWidth={24} />
          </g>
        </g>
        {/* frase 1: luogo e data */}
        <Tra t={t} a={F(1).s} b={F(2).s}>
          <Etichetta x={540} y={300} sopra="BELGIO" testo="ANVERSA" col={ROSSO} p={molla(t, Q(1, 'anversa'))} />
          <Etichetta x={540} y={450} sopra="FEBBRAIO" testo="2003" col={BLU} p={molla(t, Q(1, '2003'))} />
        </Tra>
        {/* frase 3: dieci sicurezze */}
        <Tra t={t} a={F(3).s} b={F(4).s}>
          <rect width={1080} height={1920} fill="#1E2026" opacity={0.92} />
          <Porta x={540} y={720} s={0.75} giro={t * 20} apre={0} t={t} />
          {ICONE.map((nome, k) => {
            const a = (k / 10) * Math.PI * 2 - Math.PI / 2;
            const x = 540 + Math.cos(a) * 400, y = 720 + Math.sin(a) * 420;
            const p = molla(t, F(3).s + 0.35 + k * 0.32);
            return (
              <g key={k} transform={`translate(${x} ${y}) scale(${p})`}>
                <circle r={62} fill="white" stroke={INK} strokeWidth={6} />
                <g transform="scale(1.2)"><Icona k={k} /></g>
                <text y={96} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={26} fill="white" stroke={INK} strokeWidth={5} paintOrder="stroke">{nome}</text>
              </g>
            );
          })}
          <Cifra x={540} y={1180} testo={`${Math.min(10, Math.max(0, Math.floor((t - F(3).s - 0.35) / 0.32) + 1))}`} size={150} col={ORO} />
        </Tra>
      </svg>
    );
  } else if (si === 2) {
    // L'ITALIANO: affitta l'ufficio (targhetta col nome), poi va e viene ogni giorno: i giorni del calendario scorrono
    const arriva = tra(t, F(4).s, Q(4, 'affitta'), Easing.out(Easing.quad));
    const targa = molla(t, Q(4, 'ufficio'));
    const giorni = Math.floor(interpolate(t, [Q(5, 'mesi'), F(5).e], [1, 600], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
    const vaivieni = t > Q(5, 'entra') ? Math.sin((t - Q(5, 'entra')) * 2.4) : 0;
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <rect width={1080} height={1920} fill="url(#carta)" />
        {Array.from({length: 14}).map((_, k) => <rect key={k} x={k * 80} y={0} width={34} height={1130} fill="#E6D6B4" opacity={0.6} />)}
        <rect width={1080} height={1130} fill="#888" filter="url(#grana)" />
        <rect y={1040} width={1080} height={90} fill="#8A6A44" stroke={INK} strokeWidth={4} />
        <rect y={1130} width={1080} height={800} fill="url(#legno)" />
        {Array.from({length: 9}).map((_, k) => <path key={k} d={`M0,${1160 + k * 80} H1080`} stroke="#5A3E26" strokeWidth={4} />)}
        {Array.from({length: 20}).map((_, k) => <path key={k} d={`M${(k * 131) % 1080},${1140 + Math.floor(k / 3) * 80} q40,10 80,0`} stroke="#7A5434" strokeWidth={2} fill="none" />)}
        <g transform="translate(110 380)" filter="url(#ombra)"><rect x={-90} y={-70} width={180} height={140} fill="#5B8F6A" stroke="#8A6A2E" strokeWidth={12} /><path d="M-78,58 l50,-60 l30,30 l40,-50 l44,80 Z" fill="#3E6E4A" /><circle cx={50} cy={-30} r={16} fill="#F2D27A" /></g>
        <g transform="translate(980 1130)"><rect x={-50} y={-110} width={100} height={110} rx={10} fill="#B86F50" stroke={INK} strokeWidth={5} />{[0, 1, 2, 3, 4].map((k) => <path key={k} d={`M0,-110 q${-60 + k * 30},${-120 - (k % 2) * 40} ${-40 + k * 20},-230`} stroke="#2E6B3A" strokeWidth={14} fill="none" strokeLinecap="round" />)}</g>
        <path d="M540,0 v80" stroke="#333" strokeWidth={4} /><path d="M480,80 h120 l-20,40 h-80 Z" fill="#F2D27A" stroke={INK} strokeWidth={4} /><path d="M500,120 L300,1130 H780 L580,120 Z" fill="url(#cono)" opacity={0.35} />
        {/* porta dell'ufficio */}
        <rect x={590} y={470} width={320} height={662} fill="#4A3220" stroke={INK} strokeWidth={8} />
        <rect x={600} y={480} width={300} height={650} fill="url(#legno)" stroke={INK} strokeWidth={6} />
        <rect x={630} y={680} width={240} height={180} fill="none" stroke="#5A3E26" strokeWidth={6} /><rect x={630} y={890} width={240} height={200} fill="none" stroke="#5A3E26" strokeWidth={6} />
        <circle cx={860} cy={820} r={14} fill={ORO} stroke={INK} strokeWidth={4} />
        <g transform={`translate(750 600) scale(${targa})`}>
          <rect x={-130} y={-50} width={260} height={100} rx={8} fill={ORO} stroke={INK} strokeWidth={5} />
          <text y={-8} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={22} fill={INK}>UFFICIO</text>
          <text y={30} textAnchor="middle" fontFamily="Anton" fontSize={36} fill={INK}>NOTARBARTOLO</text>
        </g>
        {Notar(interpolate(arriva, [0, 1], [-200, 330]) + vaivieni * 90, 1150, 1.35, t < Q(4, 'affitta') || vaivieni ? 'cammina' : 'parla', F(4).s, 'sly', vaivieni < 0, 'valigetta')}
        {/* chiavi che passano di mano */}
        <Tra t={t} a={Q(4, 'affitta')} b={F(5).s}>
          <g transform={`translate(520 ${560 - 30 * Math.sin(t * 6)})`}><circle r={26} fill="none" stroke={ORO} strokeWidth={10} /><path d="M24,0 H90 M70,0 V22 M84,0 V18" stroke={ORO} strokeWidth={10} /></g>
        </Tra>
        <Tra t={t} a={F(5).s} b={F(6).s}>
          <Etichetta x={300} y={330} sopra="SI FINGE" testo="COMMERCIANTE" col={BLU} p={molla(t, Q(5, 'commerciante'))} />
          <g transform="translate(830 270)">
            <rect x={-120} y={-90} width={240} height={190} rx={10} fill="white" stroke={INK} strokeWidth={6} />
            <rect x={-120} y={-90} width={240} height={52} fill={ROSSO} stroke={INK} strokeWidth={6} />
            <text y={-52} textAnchor="middle" fontFamily="Anton" fontSize={32} fill="white">GIORNI</text>
            <text y={60} textAnchor="middle" fontFamily="Anton" fontSize={96} fill={INK}>{t > Q(5, 'mesi') ? giorni : 1}</text>
          </g>
        </Tra>
      </svg>
    );
  } else if (si === 3) {
    // LA PORTA DEL CAVEAU: lui la guarda; estintore sopra -> si apre in spaccato e c'è la telecamera;
    // la manopola gira e i numeri si scrivono su un registratore; poi la lacca sul sensore di calore
    const tCam = Q(7, 'telecamera');
    const tComb = Q(8, 'combinazione');
    const nCifre = Math.max(0, Math.min(6, Math.floor((t - tComb) / 0.35) + 1));
    const giro = t > tComb ? Math.sin((t - tComb) * 3) * 140 : 0;
    const tLacca = Q(9, 'lacca');
    const panX = 280 * tra(t, F(9).s, F(9).s + 0.6);  // la camera si sposta verso il sensore
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <g transform={`translate(${-panX} 0)`}>
          <Sotterraneo t={t} w={1700} x0={-200} />
          <Porta x={480} y={720} s={1} giro={giro} apre={0} t={t} />
          <Estintore x={480} y={300} s={0.9} spaccato={tra(t, tCam, tCam + 0.5)} rec={t > tCam + 0.4 && t < F(10).s} />
          {t > tCam + 0.4 && t < F(9).s ? <path d={`M480,${290} L${300 + giro * 0.3},700 L${660 + giro * 0.3},700 Z`} fill="#5AB8D8" opacity={0.12} /> : null}
          {/* sensore di calore a destra */}
          <Sensore x={1180} y={360} s={1.2} cieco={tra(t, Q(9, 'cieco') - 0.3, Q(9, 'cieco') + 0.4)} t={t} />
          <Tra t={t} a={tLacca - 0.3} b={F(10).s}>
            <Bomboletta x={1080} y={620} s={1.3} spruzzo={t > tLacca ? (t - tLacca) : 0} />
          </Tra>
          {Notar(t < F(9).s ? 150 : 960, 1150, 1.25, t > tLacca && t < F(10).s ? 'indica' : 'parla', t < F(9).s ? F(6).s : tLacca, 'sly', false)}
        </g>
        {/* il registratore con le cifre */}
        <Tra t={t} a={tComb - 0.1} b={F(9).s}>
          <g transform="translate(540 160)">
            <rect x={-300} y={-70} width={600} height={140} rx={16} fill="#111" stroke={INK} strokeWidth={6} />
            <circle cx={-260} cy={-40} r={10} fill={ROSSO} opacity={Math.floor(t * 3) % 2} />
            <text x={0} y={30} textAnchor="middle" fontFamily="Anton" fontSize={86} fill="#39FF88" letterSpacing={18}>{'274913'.slice(0, nCifre).padEnd(6, '_')}</text>
          </g>
        </Tra>
        <Tra t={t} a={Q(6, 'porta')} b={tCam}>
          <Etichetta x={540} y={180} sopra="DUE PIANI SOTTO TERRA" testo="LA PORTA" col={BLU} p={molla(t, Q(6, 'porta'))} />
        </Tra>
        <Tra t={t} a={Q(9, 'cieco')} b={F(10).s}>
          <Etichetta x={540} y={180} sopra="SENSORE DI CALORE" testo="CIECO" col={ROSSO} p={molla(t, Q(9, 'cieco'))} />
        </Tra>
      </svg>
    );
  } else if (si === 4) {
    // LA NOTTE DEL COLPO: palazzo di notte, 4 ombre entrano; giù alla porta: piastra d'alluminio + nastro,
    // combinazione e chiave, la porta si apre; le cassette si aprono a decine; i sacchi si riempiono
    const tNotte = F(10).s;
    const dentro = tra(t, F(11).s, F(11).s + 0.6);
    const tAll = Q(11, 'alluminio'), tNastro = Q(11, 'nastro');
    const tComb = Q(12, 'combinazione'), tChiave = Q(12, 'chiave');
    const apre = tra(t, Q(13, 'apre') - 0.2, Q(13, 'apre') + 1.1, Easing.inOut(Easing.cubic));
    const tCass = F(14).s;
    const aperte = Math.round(interpolate(t, [Q(14, 'aprono'), Q(14, 'aprono') + 2.2], [0, 109], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
    const tBott = F(15).s;
    const giro = t > tComb && t < tChiave ? (t - tComb) * 400 : t >= tChiave ? 360 : 0;
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        {t < F(11).s ? (
          <g>
            <g transform="translate(540 760) scale(0.95) translate(-540 -420)"><Palazzo t={t} notte={1} caveau={0} /></g>
            {[0, 1, 2, 3].map((k) => {
              const x = interpolate(t, [tNotte + k * 0.25, tNotte + 2 + k * 0.25], [-120, 420 + k * 30], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
              return <g key={k} transform={`translate(${x} 772) scale(0.42)`} opacity={x > 400 ? 0.3 : 1}><Persona tipo="hacker" colori={['#111', '#111', '#111']} pelle="#333" mood="sly" posa={posaC('cammina', t + k, 0, 3, true)} frame={t * 30} /></g>;
            })}
            <Etichetta x={540} y={230} sopra="SABATO NOTTE" testo="15 FEBBRAIO" col={BLU} p={molla(t, Q(10, 'quindici'))} />
          </g>
        ) : t < tCass ? (
          <g opacity={dentro}>
            <Sotterraneo t={t} />
            <rect width={1080} height={1920} fill="#05070E" opacity={0.45} />
            <path d={`M${540 + Math.sin(t * 1.3) * 160},-40 L${380 + Math.sin(t * 1.3) * 200},1150 H${700 + Math.sin(t * 1.3) * 200} Z`} fill="url(#cono)" opacity={0.6} />
            <Porta x={540} y={700} s={1.05} giro={giro} apre={apre} t={t} />
            {/* sensore magnetico sul bordo della porta: due blocchi, poi piastra e nastro */}
            <g transform="translate(540 250) scale(1.7)" opacity={(1 - apre) * (1 - tra(t, tComb - 0.3, tComb))}>
              <rect x={-40} y={-60} width={50} height={120} fill={ROSSO} stroke={INK} strokeWidth={5} />
              <rect x={14} y={-60} width={50} height={120} fill={ROSSO} stroke={INK} strokeWidth={5} />
              <text x={10} y={-80} textAnchor="middle" fontFamily="Anton" fontSize={34} fill="white">MAGNETE</text>
              <g transform={`translate(${(1 - tra(t, tAll - 0.2, tAll + 0.4)) * 400} 0)`}><rect x={-50} y={-70} width={124} height={140} fill="#D6DCE2" stroke={INK} strokeWidth={5} opacity={0.95} /><text x={12} y={10} textAnchor="middle" fontFamily="Anton" fontSize={26} fill="#555">ALLUMINIO</text></g>
              {[0, 1].map((k) => <rect key={k} x={-60} y={-40 + k * 60} width={144 * tra(t, tNastro + k * 0.25, tNastro + k * 0.25 + 0.3)} height={26} fill="#E8D9A0" opacity={0.9} stroke={INK} strokeWidth={2} />)}
            </g>
            {/* la chiave lunga entra e gira */}
            <Tra t={t} a={tChiave - 0.2} b={Q(13, 'apre')}>
              <g transform={`translate(${540 + 120 + (1 - tra(t, tChiave - 0.2, tChiave + 0.4)) * 500} 700) rotate(${tra(t, tChiave + 0.4, tChiave + 0.9) * 90})`}>
                <rect x={0} y={-10} width={260} height={20} fill={ORO} stroke={INK} strokeWidth={4} />
                <rect x={240} y={-40} width={60} height={80} rx={14} fill={ORO} stroke={INK} strokeWidth={5} />
                <path d="M0,-10 v-24 h24 v24 M40,10 v20 h20 v-20" fill={ORO} stroke={INK} strokeWidth={4} />
              </g>
            </Tra>
            {/* due uomini della banda ai lati */}
            <g transform="translate(150 1130) scale(0.9)"><Persona tipo="hacker" colori={['#111', '#111', '#111']} pelle="#E0B48C" mood="sly" posa={posaC(t > tAll ? 'costruisce' : undefined, t, tAll, 3, false)} frame={t * 30} /></g>
            <g transform="translate(930 1130) scale(0.9)"><Persona tipo="hacker" colori={['#111', '#111', '#111']} pelle="#C98E62" mood={apre > 0.5 ? 'happy' : 'calm'} flip posa={posaC(apre > 0.5 ? 'esulta' : undefined, t, Q(13, 'apre'), 3, false)} frame={t * 30} /></g>
          </g>
        ) : (
          <g>
            <Sotterraneo t={t} />
            <g transform={`translate(0 ${-80 * tra(t, tBott, tBott + 0.5)}) scale(${1 - 0.12 * tra(t, tBott, tBott + 0.5)})`}><Cassette x={540} y={220} aperte={aperte} t={t} /></g>
            <Tra t={t} a={F(14).s} b={tBott}>
              <g transform="translate(540 760)">
                <rect x={-260} y={-70} width={520} height={140} rx={20} fill={INK} opacity={0.75} />
                <text y={30} textAnchor="middle" fontFamily="Anton" fontSize={84} fill="white">{t < Q(14, 'aprono') ? '189 CASSETTE' : `${aperte} APERTE`}</text>
              </g>
            </Tra>
            <Tra t={t} a={tBott} b={F(16).s}>
              {[0, 1, 2].map((k) => (
                <g key={k}>
                  <Sacco x={250 + k * 290} y={930} s={0.9} />
                  {Array.from({length: 4}).map((_, j) => {
                    const d = tra(t, tBott + 0.2 + j * 0.3 + k * 0.15, tBott + 0.6 + j * 0.3 + k * 0.15);
                    return d < 1 ? <g key={j} transform={`translate(${250 + k * 290} ${560 + d * 320})`}>{k === 1 ? <rect x={-50} y={-20} width={100} height={40} fill={ORO} stroke={INK} strokeWidth={4} /> : <Diamante x={0} y={0} s={0.8} t={t} k={j} />}</g> : null;
                  })}
                </g>
              ))}
              <Cifra x={540} y={720} testo={`+ ${Math.round(100 * tra(t, tBott + 0.3, Q(15, 'cento') + 0.4))} MILIONI $`} size={96} col={ORO} />
            </Tra>
          </g>
        )}
      </svg>
    );
  } else if (si === 5) {
    // LUNEDÌ MATTINA: commercianti scendono, caveau vuoto, cassette aperte, facce sconvolte
    const tv = Q(16, 'svuotato');
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <Sotterraneo t={t} />
        <g transform="scale(0.88) translate(74 40)"><Cassette x={540} y={180} aperte={109} t={t} /></g>
        {Array.from({length: 26}).map((_, k) => <rect key={k} x={60 + ((k * 151) % 960)} y={1110 + ((k * 37) % 40)} width={40} height={10} fill="#C9C2B2" transform={`rotate(${(k * 47) % 90} ${80 + ((k * 151) % 960)} 1115)`} />)}
        <Etichetta x={540} y={150} sopra="LUNEDÌ MATTINA" testo="17 FEBBRAIO" col={BLU} p={molla(t, F(16).s + 0.1)} />
        {[0, 1, 2].map((k) => (
          <g key={k} transform={`translate(${interpolate(t, [F(16).s, F(16).s + 1.2], [-200 - k * 120, 260 + k * 270], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} 1130) scale(0.9)`}>
            <Persona tipo={k === 1 ? 'donna' : 'generico'} colori={[['#3D7BE0', '#E8C14A', '#2A2A30'], ['#6A2E8E', '#E8C14A', '#2A2A30'], ['#2F6E4A', '#E8C14A', '#2A2A30']][k]} pelle="#F1C9A5" barba={k === 2} mood={t > tv ? 'shock' : 'calm'}
              posa={posaC(t > tv ? 'braccia_su' : 'cammina', t + k * 0.3, t > tv ? tv : F(16).s, 3, t < tv)} frame={t * 30} />
          </g>
        ))}
        {t > tv ? <g transform={`translate(540 700) scale(${molla(t, tv)})`}><Cifra x={0} y={0} testo="VUOTO!" size={170} col={ROSSO} /></g> : null}
      </svg>
    );
  } else if (si === 6) {
    // IL SACCO: sacco con le prove -> buttato dall'auto in un bosco vicino al cartello E19 -> il contadino lo trova e telefona
    const tB = Q(18, 'buttano');
    const vola = tra(t, tB, tB + 0.9, Easing.in(Easing.quad));
    const tTrova = Q(19, 'trova');
    const strada = (t - F(17).s) * 900;
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <rect width={1080} height={1920} fill="url(#cieloG)" />
        <Nuvole t={t} y={160} />
        <path d="M0,760 Q200,600 420,720 T860,680 T1080,700 V900 H0 Z" fill="#9CC79A" opacity={0.8} />
        <path d="M0,820 Q260,700 520,800 T1080,780 V900 H0 Z" fill="#7DB36A" />
        <rect y={880} width={1080} height={1040} fill="url(#erbaG)" />
        {Array.from({length: 60}).map((_, k) => <path key={k} d={`M${(k * 97) % 1080},${900 + ((k * 61) % 120)} l6,-18 l6,18`} stroke="#3E7A34" strokeWidth={3} fill="none" />)}
        {/* bosco */}
        {Array.from({length: 9}).map((_, k) => (
          <g key={k} transform={`translate(${((k * 160 - (t < tTrova ? strada * 0.2 : 0)) % 1300 + 1300) % 1300 - 100} ${880 - (k % 3) * 30})`}>
            <rect x={-12} y={-40} width={24} height={80} fill="#6B4E36" />
            <path d="M0,-260 L90,-40 H-90 Z" fill={['#2E6B3A', '#3C7D45', '#285E33'][k % 3]} stroke={INK} strokeWidth={5} />
          </g>
        ))}
        {/* autostrada */}
        <rect y={1020} width={1080} height={110} fill="#444" />
        {Array.from({length: 8}).map((_, k) => <rect key={k} x={((k * 200 - strada) % 1600 + 1600) % 1600 - 200} y={1070} width={110} height={12} fill="white" />)}
        <g transform="translate(820 560)">
          <rect x={-8} y={0} width={16} height={340} fill="#777" />
          <rect x={-180} y={-130} width={360} height={150} rx={10} fill="#1F5FAD" stroke="white" strokeWidth={6} />
          <rect x={-160} y={-112} width={90} height={56} rx={6} fill={VERDE} stroke="white" strokeWidth={4} />
          <text x={-115} y={-72} textAnchor="middle" fontFamily="Anton" fontSize={38} fill="white">E19</text>
          <text x={40} y={-80} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={30} fill="white">ANVERSA</text>
          <text x={40} y={-26} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={30} fill="white">BRUXELLES</text>
        </g>
        {/* auto */}
        {t < tTrova ? (
          <g transform={`translate(${t < tB ? 330 : 330 + (t - tB) * 600} 1010)`}>
            <path d="M-170,0 V-60 Q-150,-70 -90,-72 L-50,-120 H80 L130,-72 Q170,-66 175,-40 V0 Z" fill="#3A3F4A" stroke={INK} strokeWidth={6} />
            <rect x={-40} y={-110} width={70} height={36} fill="#8EC5E8" stroke={INK} strokeWidth={4} />
            {[-100, 110].map((x) => <circle key={x} cx={x} cy={4} r={30} fill="#222" stroke={INK} strokeWidth={5} />)}
          </g>
        ) : null}
        {/* il sacco: prima grande con "PROVE", poi vola nel bosco */}
        {t < tB ? (
          <g transform={`translate(0 ${-40 * tra(t, F(17).s, F(17).s + 0.4)})`}><Sacco x={540} y={560} s={1.5 * molla(t, Q(17, 'sacco'))} label="PROVE" /></g>
        ) : (
          <Sacco x={330 - 220 * vola} y={900 - 260 * Math.sin(vola * Math.PI) + 40 * vola} s={0.7} r={vola * 260} />
        )}
        {/* il proprietario del terreno */}
        {t > F(19).s ? (
          <g>
            <g transform={`translate(${interpolate(t, [F(19).s, tTrova], [-150, 300], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} 1000) scale(0.8)`}>
              <Persona tipo="generico" colori={['#7A5A2E', '#2F6E4A', '#2F3E5C']} pelle="#E8C09A" capelli="#BBBBBB" baffi cappello="berretto" mood={t > tTrova ? 'shock' : 'calm'}
                posa={posaC(t > Q(19, 'chiama') ? 'telefono' : t > tTrova ? 'indica' : 'cammina', t, t > Q(19, 'chiama') ? Q(19, 'chiama') : tTrova, 3, t < tTrova)} frame={t * 30} prop={t > Q(19, 'chiama') ? 'telefono' : undefined} />
            </g>
            {t > Q(19, 'chiama') ? <g transform={`translate(460 560) scale(${molla(t, Q(19, 'chiama'))})`}><rect x={-150} y={-60} width={300} height={110} rx={30} fill="white" stroke={INK} strokeWidth={5} /><text y={14} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={56} fill={INK}>Polizia?!</text></g> : null}
          </g>
        ) : null}
      </svg>
    );
  } else if (si === 7) {
    // COSA C'È NEL SACCO: buste, videocassetta, panino col morso -> la lente, le prove portano a lui
    const tB = Q(20, 'buste'), tV = Q(20, 'videocassetta'), tP = Q(20, 'panino');
    const lente = tra(t, F(21).s, F(21).s + 0.8);
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <rect width={1080} height={1920} fill="url(#erbaG)" />
        <rect width={1080} height={1920} fill="#888" filter="url(#grana)" />
        {Array.from({length: 24}).map((_, k) => <ellipse key={k} cx={(k * 149) % 1080} cy={(k * 233) % 1200} rx={16} ry={8} fill={['#C9822E', '#B85A2E', '#E0A53A'][k % 3]} transform={`rotate(${k * 37} ${(k * 149) % 1080} ${(k * 233) % 1200})`} />)}
        {Array.from({length: 40}).map((_, k) => <path key={k} d={`M${(k * 113) % 1080},${(k * 71) % 1200} l10,-24 l10,24`} stroke="#4C8A3C" strokeWidth={5} fill="none" />)}
        <Sacco x={540} y={1080} s={1.5} r={-10} />
        <g transform={`translate(${230} ${420 + (1 - molla(t, tB)) * 600}) rotate(-8)`} opacity={tra(t, tB - 0.1, tB + 0.1)}>
          <rect x={-120} y={-80} width={240} height={160} fill="white" stroke={INK} strokeWidth={6} />
          <path d="M-120,-80 L0,10 L120,-80" fill="none" stroke={INK} strokeWidth={5} />
          <text y={60} textAnchor="middle" fontFamily="Anton" fontSize={30} fill={ROSSO}>DIAMANTI</text>
        </g>
        <g transform={`translate(${820} ${430 + (1 - molla(t, tV)) * 600}) rotate(6)`} opacity={tra(t, tV - 0.1, tV + 0.1)}>
          <rect x={-130} y={-80} width={260} height={160} rx={10} fill="#222" stroke={INK} strokeWidth={6} />
          <circle cx={-55} cy={0} r={34} fill="#EEE" /><circle cx={55} cy={0} r={34} fill="#EEE" />
          <rect x={-90} y={44} width={180} height={24} fill="#F2C14E" />
        </g>
        <g transform={`translate(0 ${(1 - molla(t, tP)) * 700})`} opacity={tra(t, tP - 0.1, tP + 0.1)}>
          <Panino x={540} y={760} s={1.25} />
          <text x={540} y={620} textAnchor="middle" fontFamily="Caveat" fontWeight={700} fontSize={60} fill="white" stroke={INK} strokeWidth={4} paintOrder="stroke">al salame</text>
        </g>
        {lente > 0 ? (
          <g>
            <rect width={1080} height={1920} fill="black" opacity={0.45 * lente} />
            <g transform={`translate(${540 + Math.sin(t * 2) * 40} ${700}) scale(${lente})`}>
              <circle r={230} fill="#DDEFFF" stroke={INK} strokeWidth={14} />
              <rect x={150} y={150} width={60} height={240} rx={20} fill="#6B4E36" stroke={INK} strokeWidth={8} transform="rotate(-45 180 270)" />
              <text y={-30} textAnchor="middle" fontFamily="Montserrat" fontWeight={800} fontSize={30} fill="#555">IL NOME</text>
              <text y={40} textAnchor="middle" fontFamily="Anton" fontSize={64} fill={ROSSO}>NOTARBARTOLO</text>
            </g>
          </g>
        ) : null}
      </svg>
    );
  } else if (si === 8) {
    // L'ARRESTO: torna al palazzo, la polizia lo aspetta, manette -> 10 anni, sbarre che scendono
    const tA = Q(22, 'arrestano');
    const tD = F(23).s;
    const sbarre = tra(t, tD, tD + 0.6, Easing.out(Easing.bounce));
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <rect width={1080} height={1920} fill="#C9B79A" />
        <rect width={1080} height={1130} fill="#888" filter="url(#cemento)" />
        {Array.from({length: 18}).map((_, k) => <path key={k} d={`M0,${k * 62} H1080`} stroke="#B3A084" strokeWidth={3} />)}
        <rect x={0} y={60} width={1080} height={60} fill="#1B2A4A" /><text x={540} y={106} textAnchor="middle" fontFamily="Anton" fontSize={46} fill={ORO}>ANTWERP DIAMOND CENTER</text>
        {[0, 1, 2].map((c) => <rect key={c} x={90 + c * 330} y={140} width={240} height={300} fill="#9CC9F0" stroke={INK} strokeWidth={6} />)}
        <rect y={1130} width={1080} height={800} fill="#8A8A8A" />
        <rect y={1130} width={1080} height={800} fill="#888" filter="url(#cemento)" />
        {Array.from({length: 8}).map((_, k) => <path key={k} d={`M${k * 160},1138 V1920`} stroke="#6E6E6E" strokeWidth={4} />)}
        <rect x={0} y={1118} width={1080} height={20} fill="#555" />
        <Etichetta x={540} y={560} sopra="21 FEBBRAIO" testo="TORNA" col={BLU} p={molla(t, Q(22, 'ventuno')) * (1 - tra(t, tA, tA + 0.3))} />
        {Notar(interpolate(t, [F(22).s, tA], [-160, 330], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), 1150, 1.3, t > tA ? 'ammanettato' : 'cammina', t > tA ? tA : F(22).s, t > tA ? 'sad' : 'calm', false)}
        {Poliziotto(interpolate(t, [tA - 0.8, tA], [1250, 680], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), 1150, 1.3, t < tA ? 'corre' : 'indica', tA - 0.8, true)}
        {t > tD ? (
          <g>
            <g transform={`translate(0 ${(sbarre - 1) * 1300})`}>
              {Array.from({length: 9}).map((_, k) => <rect key={k} x={40 + k * 125} y={0} width={30} height={1140} fill="#3A3E46" stroke={INK} strokeWidth={4} />)}
              <rect x={0} y={300} width={1080} height={30} fill="#3A3E46" stroke={INK} strokeWidth={4} />
            </g>
            <g transform={`translate(540 230) scale(${molla(t, Q(23, 'dieci'))})`}><Cifra x={0} y={0} testo="10 ANNI" size={170} col={ORO} /></g>
          </g>
        ) : null}
      </svg>
    );
  } else {
    // FINALE: i diamanti spariti (sagome tratteggiate e punto interrogativo), poi si torna all'aggancio: diamanti e panino
    const tF = F(25).s;
    const spariti = tra(t, Q(24, 'mai'), Q(24, 'mai') + 0.8);
    scena = (
      <svg width={1080} height={1920}>
        <Defs />
        <Velluto t={t} />
        {t < tF ? (
          <g>
            {Array.from({length: 22}).map((_, k) => (
              <g key={k} opacity={1 - spariti}><Diamante x={540 + ((k * 97) % 640) - 320} y={1000 - Math.floor(k / 6) * 80 - ((k * 31) % 50)} s={1.5 + (k % 3) * 0.25} t={t} k={k} /></g>
            ))}
            {spariti > 0 ? <g transform={`translate(540 700) scale(${molla(t, Q(24, 'mai'))})`}><Cifra x={0} y={60} testo="?" size={340} col="white" /></g> : null}
            <Etichetta x={540} y={300} sopra="I DIAMANTI" testo="MAI TROVATI" col={ROSSO} p={molla(t, Q(24, 'trovati'))} />
          </g>
        ) : (
          <g>
            {Array.from({length: 22}).map((_, k) => <Diamante key={k} x={540 + ((k * 97) % 640) - 320} y={1000 - Math.floor(k / 6) * 80 - ((k * 31) % 50)} s={1.5 + (k % 3) * 0.25} t={t} k={k} />)}
            <Cifra x={540} y={400} testo="$ 100 MILIONI" size={110} col={ORO} o={tra(t, tF, tF + 0.4)} />
            <g transform={`translate(0 ${(1 - molla(t, Q(25, 'panino') - 0.25, 30, 9)) * -900})`}><Panino x={540} y={820} s={1.9} /></g>
          </g>
        )}
      </svg>
    );
  }

  return (
    <AbsoluteFill style={{background: '#111'}}>
      <AbsoluteFill style={{transform: `translateX(${(1 - pIn) * 1080}px)`, filter: pIn < 1 ? `blur(${(1 - pIn) * 6}px)` : undefined}}>
        {scena}
      </AbsoluteFill>
      <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at 50% 38%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}} />
    </AbsoluteFill>
  );
};

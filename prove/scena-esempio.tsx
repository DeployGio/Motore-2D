// ESEMPIO degli attrezzi di scena.tsx (Gio 19/12): vicolo di notte con camera, piani, cono di luce, pioggia, personaggi vivi,
// lancio ad arco con schiacciamento, cerchio di richiamo e transizione "zoom" verso una seconda scena. Solo dimostrazione tecnica:
// non è uno stile da copiare.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {SuMisuraProps, useT, W, H, INK} from './kit';
import {Materiali, Camera, Piano, Ombra, Luce, Cono, Particelle, Atmosfera, Cerchia, ciglia, parla, respira, schiaccia, arco, oscilla, transizione} from './scena';

const Persona: React.FC<{x: number; y: number; t: number; bocca: number; seme: number; col: string}> = ({x, y, t, bocca, seme, col}) => {
  const b = ciglia(t, seme);
  return (
    <g transform={`translate(${x} ${y}) scale(1 ${respira(t, seme)})`}>
      <Ombra x={0} y={0} larga={200} />
      <path d="M-70,0 L-60,-260 Q0,-300 60,-260 L70,0 Z" fill={col} stroke={INK} strokeWidth={6} filter="url(#k-ombra)" />
      <path d="M-60,-260 Q-20,-280 0,-276 L-10,0 L-70,0 Z" fill="#fff" opacity={0.12} />
      <circle cx={0} cy={-340} r={70} fill="#F1C7A0" stroke={INK} strokeWidth={6} />
      <ellipse cx={-24} cy={-350} rx={9} ry={9 * (1 - b) + 1} fill={INK} />
      <ellipse cx={24} cy={-350} rx={9} ry={9 * (1 - b) + 1} fill={INK} />
      <ellipse cx={0} cy={-310} rx={18} ry={3 + bocca * 14} fill="#7A2A20" stroke={INK} strokeWidth={4} />
    </g>
  );
};

export const Attuale: React.FC<SuMisuraProps> = ({parole}) => {
  const t = useT();
  const p = Math.min(1, Math.max(0, (t - 1) / 1.2));
  const [bx, by] = arco(p, 380, 1000, 760, 1040, 260);
  const [sx, sy] = schiaccia(t, 2.2);
  const tr = transizione(t, 4, 'zoom');
  return (
    <AbsoluteFill style={{background: '#0B0F24'}}>
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H}>
        <Materiali />
        <g opacity={tr.esce.opacity} transform={tr.esce.transform}>
          <Camera t={t} chiavi={[{t: 0, z: 1, x: 540, y: 900}, {t: 2, z: 1.35, x: 600, y: 860}, {t: 3.5, z: 1.1, x: 540, y: 900}]} scosse={[2.2]}>
            <Piano profondita={0.9} sfoca><rect x={-300} y={-200} width={W + 600} height={1300} fill="url(#k-cielo-notte)" />
              {Array.from({length: 9}).map((_, i) => <rect key={i} x={-200 + i * 170} y={500 - (i % 3) * 120} width={140} height={700} fill="#1E2547" />)}</Piano>
            <Piano profondita={0.4}>
              <rect x={-200} y={300} width={420} height={900} fill="url(#k-mattoni)" /><rect x={-200} y={300} width={420} height={900} fill="#000" opacity={0.35} />
              <rect x={860} y={300} width={420} height={900} fill="url(#k-mattoni)" /><rect x={860} y={300} width={420} height={900} fill="#000" opacity={0.45} />
            </Piano>
            <rect x={-200} y={1080} width={W + 400} height={900} fill="url(#k-cemento)" /><rect x={-200} y={1080} width={W + 400} height={60} fill="#000" opacity={0.25} />
            <Cono t={t} x={540} y={420} alto={720} largo={560} />
            <g transform={`translate(540 420) rotate(${oscilla(t, 2.2, 10)})`}><rect x={-40} y={-20} width={80} height={30} rx={8} fill="url(#k-metallo)" stroke={INK} strokeWidth={4} /></g>
            <Luce t={t} x={540} y={420} r={160} tremola />
            <Persona x={380} y={1100} t={t} bocca={parla(t, parole)} seme={1} col="#3A4B7A" />
            <Persona x={760} y={1120} t={t} bocca={0} seme={2} col="#7A3A3A" />
            <g transform={`translate(${bx} ${by}) scale(${sx} ${sy})`}><Ombra x={0} y={1080 - by + 40} larga={120} alto={1040 - by} />
              <rect x={-50} y={-40} width={100} height={80} rx={12} fill="url(#k-oro)" stroke={INK} strokeWidth={5} /></g>
            <Cerchia t={t} da={2.6} x={760} y={1040} r={110} />
            <Particelle t={t} tipo="pioggia" n={60} />
          </Camera>
        </g>
        <g opacity={tr.entra.opacity} transform={tr.entra.transform}>
          <rect width={W} height={H} fill="url(#k-parquet)" />
          <Particelle t={t} tipo="banconote" n={25} da={4} />
          <Luce t={t} x={540} y={700} r={500} tipo="rossa" lampeggia={1.5} />
        </g>
        <Atmosfera tono={t < 4 ? 'notte' : 'tensione'} />
      </svg>
    </AbsoluteFill>
  );
};

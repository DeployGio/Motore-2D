// Attrezzi per le copertine dei video "su misura" (Gio 28/12: "le copertine sono importanti"). Se il file .tsx del copione
// esporta anche `Copertina`, il motore usa quel disegno al posto di un fotogramma del video: niente contatori o scritte sotto
// il titolo. Zona sicura: y tra 230 e 1560 (sopra e sotto ci sono i comandi di Shorts e TikTok).
import React from 'react';

export type CopertinaProps = {lines: string[]; tag: string};
const INK = '#160D0A';

/** Riga di titolo larga quanto serve: `largo` = larghezza finale in pixel, `fondo` = colore del nastro dietro (facoltativo) */
export const Titolone: React.FC<{x?: number; y: number; testo: string; largo: number; alto: number; col?: string; fondo?: string; rot?: number}> =
  ({x = 540, y, testo, largo, alto, col = '#FFFFFF', fondo, rot = 0}) => <g transform={`translate(${x},${y}) rotate(${rot})`}>
    {fondo ? <><rect x={-largo / 2 - 40} y={-alto * 1.02} width={largo + 80} height={alto * 1.24} rx={26} fill={INK} transform="translate(0,16)" /><rect x={-largo / 2 - 40} y={-alto * 1.02} width={largo + 80} height={alto * 1.24} rx={26} fill={fondo} stroke={INK} strokeWidth={14} /></> : null}
    <text textAnchor="middle" textLength={largo} lengthAdjust="spacingAndGlyphs" y={fondo ? alto * 0.1 : 0} fontFamily="Anton" fontSize={alto * 1.18} fill={col}
      stroke={INK} strokeWidth={fondo ? 0 : alto * 0.17} strokeLinejoin="round" paintOrder="stroke" style={fondo ? undefined : {filter: 'drop-shadow(0 14px 10px rgba(0,0,0,.55))'}}>{testo}</text>
  </g>;

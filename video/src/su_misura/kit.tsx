// Attrezzi per i video "su misura" (Gio 19/12: regia libera). Ogni video ha la SUA animazione, scritta apposta
// in un file .tsx del repo del canale (copione: "su_misura": {"file": "..."}) e sincronizzata con la voce parola per parola.
// Qui solo aiuti generici: tempi della voce, movimenti morbidi, testo che si scrive. Il disegno lo decide ogni video.
// Per grafica e regia (camera, profondità, luci, ombre, materiali, particelle, personaggi vivi): vedi ./scena.tsx (Gio 19/12).
import React from 'react';
import {Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export type Parola = {w: string; s: number; e: number};       // parola detta dalla voce, inizio e fine in secondi
export type Frase = {testo: string; s: number; e: number};    // frase (scena del copione), inizio e fine in secondi
export type SuMisuraProps = {parole: Parola[]; frasi: Frase[]; durata: number};

export const W = 1080, H = 1920, INK = '#1A1A1A';

/** Secondi dall'inizio del video. */
export const useT = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};

const norm = (s: string) => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]/g, '');

/** Secondo in cui la voce dice `parola` nella frase `f` (indice). Se non la trova: inizio della frase.
 *  Esempio: quando(frasi, parole, 3, 'lacca') -> l'oggetto compare esattamente sulla parola "lacca". */
export const quando = (frasi: Frase[], parole: Parola[], f: number, parola?: string): number => {
  const fr = frasi[Math.max(0, Math.min(frasi.length - 1, f))];
  if (!fr) return 0;
  if (!parola) return fr.s;
  const k = norm(parola);
  const p = parole.find((x) => x.s >= fr.s - 0.05 && x.s <= fr.e + 0.05 && norm(x.w).startsWith(k));
  return p ? p.s : fr.s;
};

/** 0 -> 1 tra a e b secondi (morbido). */
export const tra = (t: number, a: number, b: number, ease = Easing.inOut(Easing.cubic)) =>
  interpolate(t, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});

/** Molla che parte al secondo `da` (0 -> 1 con un piccolo rimbalzo). */
export const molla = (t: number, da: number, fps = 30, damping = 12) =>
  t < da ? 0 : spring({frame: (t - da) * fps, fps, config: {damping, stiffness: 140}});

/** Testo che si scrive lettera per lettera da `da`, `cps` lettere al secondo. */
export const Scrive: React.FC<{testo: string; t: number; da: number; cps?: number; style?: React.CSSProperties}> = ({testo, t, da, cps = 22, style}) => {
  const n = Math.max(0, Math.floor((t - da) * cps));
  return <span style={style}>{testo.slice(0, n)}{n < testo.length && t >= da && Math.floor(t * 3) % 2 ? '▌' : ''}</span>;
};

/** Visibile solo tra a e b, con dissolvenza breve. */
export const Tra: React.FC<{t: number; a: number; b: number; fade?: number; children: React.ReactNode}> = ({t, a, b, fade = 0.25, children}) => {
  if (t < a - 0.01 || t > b + fade) return null;
  const o = Math.min(tra(t, a, a + fade), 1 - tra(t, b, b + fade));
  return <g opacity={o}>{children}</g>;
};

/** Frase in corso (indice) e quanto è avanzata (0-1). */
export const fraseOra = (frasi: Frase[], t: number) => {
  let i = frasi.findIndex((f, k) => t < (frasi[k + 1]?.s ?? Infinity));
  if (i < 0) i = frasi.length - 1;
  const f = frasi[i];
  return {i, p: f ? tra(t, f.s, f.e, Easing.linear) : 0};
};

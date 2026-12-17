import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Theme} from './Short';

export type CaptionWord = {t: string; s: number; e: number};
export type CaptionGroup = {s: number; e: number; words: CaptionWord[]};

// Sottotitoli a gruppi di poche parole, parola corrente evidenziata con un piccolo "pop".
export const Captions: React.FC<{groups: CaptionGroup[]; theme: Theme}> = ({groups, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const g = groups.find((x) => t >= x.s && t < x.e);
  if (!g) return null;
  const enter = spring({frame: Math.round((t - g.s) * fps), fps, config: {damping: 14, stiffness: 180}});
  return (
    // Gio 16/12 (video sulla zona sicura): a destra ci sono i pulsanti like/commenti, in basso la descrizione:
    // le parole stanno in x 50-910, non sotto i pulsanti
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'flex-start'}}>
      {/* 16/12 (autocontrollo animali): sopra il Sahara, l'Arabia o i ghiacci le parole gialle e quelle che entrano
          si perdevano. Una fascia scura e morbida dietro i sottotitoli tiene il contrasto su qualsiasi terreno. */}
      <div style={{
        position: 'absolute', left: 0, right: 0, top: 1150, height: 460, opacity: Math.min(1, enter * 1.6),
        background: 'linear-gradient(to bottom, rgba(4,8,18,0) 0%, rgba(4,8,18,0.5) 28%, rgba(4,8,18,0.5) 72%, rgba(4,8,18,0) 100%)',
      }} />
      <div style={{
        position: 'absolute', top: 1250, left: 50, width: 860, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', rowGap: 4,
        transform: `scale(${0.85 + 0.15 * enter})`, opacity: Math.min(1, enter * 1.6), // piena prima: niente parole trasparenti sul terreno chiaro
      }}>
        {g.words.map((w, i) => {
          const active = t >= w.s && t < w.e;
          const pop = active ? spring({frame: Math.round((t - w.s) * fps), fps, config: {damping: 10, stiffness: 260}}) : 0;
          return (
            <span key={i} style={{
              display: 'inline-block', fontSize: 92, fontWeight: 800, margin: '0 24px',
              color: active ? '#FFE54C' : '#FFFFFF', textTransform: 'uppercase',
              transform: `translateY(${-12 * pop}px) scale(${1 + 0.04 * pop})`,
              WebkitTextStroke: '10px black', paintOrder: 'stroke fill',
              textShadow: '0 8px 18px rgba(0,0,0,0.55)',
            }}>{w.t}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

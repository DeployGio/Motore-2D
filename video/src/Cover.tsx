import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile} from 'remotion';
import type {Theme} from './Short';

// stile = fascia del video (Gio 15/12 notte: 3 copertine diverse, canale storia) · format = copertina per format (Gio 16/12, Mappamondo)
export type CoverProps = {image: string; lines: string[]; tag: string; theme: Theme; stile?: string; format?: 'classico' | 'vero_falso' | 'indovina' | string; adesivi?: string[]};

export const defaultCover: CoverProps = {
  image: '', lines: ['LE CAROTE', 'ERANO VIOLA'], tag: 'STORIA VERA',
  theme: {ink: '#F5E9D2', gold: '#E8B24A', red: '#D63A2E', sea: '#0E1B2A', land: '#C4A46C', landEdge: '#785C34', bg: '#181411'},
};

// Copertina 9:16: immagine d'epoca a tutto schermo, 2 righe enormi (l'ultima evidenziata), etichetta in alto.
export const Cover: React.FC<CoverProps> = (props) => {
  if (props.format) return <CoverAtlante {...props} />;  // Mappamondo: copertina per format
  if (props.stile === 'crimine') return <CoverCrimine {...props} />;
  if (props.stile === 'relax') return <CoverRelax {...props} />;
  return <CoverStoria {...props} />;
};

const useFont = () => {
  const [handle] = useState(() => delayRender('font-cover'));
  useEffect(() => {
    new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-ExtraBold.ttf')})`, {weight: '800'}).load()
      .then((f) => {(document.fonts as any).add(f); continueRender(handle);}).catch(() => continueRender(handle));
  }, [handle]);
};

// 18:30 crimine: "fascicolo" scuro, nastro giallo della polizia, timbro rosso, ultima riga rossa.
const CoverCrimine: React.FC<CoverProps> = ({image, lines, tag}) => {
  useFont();
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const size = Math.min(146, Math.floor(1320 / longest));
  const tape = (y: number, rot: number, txt: string) => (
    <div style={{position: 'absolute', left: -200, right: -200, top: y, height: 96, background: '#FFD60A', transform: `rotate(${rot}deg)`,
      borderTop: '8px solid #111', borderBottom: '8px solid #111', boxShadow: '0 12px 30px rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center',
      justifyContent: 'center', overflow: 'hidden', whiteSpace: 'nowrap'}}>
      <span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 50, color: '#111', letterSpacing: 6}}>{Array(6).fill(txt).join('   •   ')}</span>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#0B0B0D'}}>
      {image ? <Img src={staticFile(image)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(0.55) contrast(1.25) brightness(0.8)'}} /> : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,10,14,0.55) 0%, rgba(10,10,14,0.05) 30%, rgba(60,0,0,0.45) 60%, rgba(5,5,8,0.95) 100%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.75) 100%)'}} />
      {tape(150, -6, 'NON OLTREPASSARE')}
      <div style={{position: 'absolute', top: 330, right: 70, transform: 'rotate(8deg)', border: '10px solid #E5383B', borderRadius: 16,
        padding: '8px 28px', color: '#E5383B', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 64, letterSpacing: 4,
        background: 'rgba(0,0,0,0.35)'}}>{tag || 'CASO VERO'}</div>
      <div style={{position: 'absolute', bottom: 330, left: 50, right: 50, textAlign: 'center'}}>
        {lines.map((l, i) => (
          <div key={i} style={{
            fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.05, textTransform: 'uppercase',
            color: i === lines.length - 1 ? '#FF3B30' : '#FFFFFF',
            WebkitTextStroke: '14px black', paintOrder: 'stroke fill', textShadow: '0 14px 40px rgba(0,0,0,0.9)',
          }}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// 21:00 relax: colori caldi e allegri, adesivo giallo storto, stelline, ultima riga su un'etichetta.
const CoverRelax: React.FC<CoverProps> = ({image, lines, tag}) => {
  useFont();
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const size = Math.min(140, Math.floor(1260 / longest));
  const stars = [[90, 330, 54, '#FFD60A'], [960, 420, 44, '#FF70A6'], [140, 980, 36, '#70D6FF'], [930, 900, 50, '#FFD60A'], [520, 300, 30, '#FF70A6']];
  return (
    <AbsoluteFill style={{background: '#FFB86B'}}>
      {image ? <Img src={staticFile(image)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'saturate(1.35) brightness(1.05)'}} /> : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(255,214,10,0.18) 0%, rgba(255,255,255,0) 35%, rgba(255,112,166,0.35) 65%, rgba(90,40,120,0.85) 100%)'}} />
      {stars.map(([x, y, r, c], i) => (
        <svg key={i} style={{position: 'absolute', left: (x as number) - (r as number), top: (y as number) - (r as number)}} width={(r as number) * 2} height={(r as number) * 2} viewBox="-50 -50 100 100">
          <path d="M0,-46 L13,-14 L46,-12 L20,10 L29,44 L0,25 L-29,44 L-20,10 L-46,-12 L-13,-14 Z" fill={c as string} stroke="#2B2B2B" strokeWidth={6} strokeLinejoin="round" />
        </svg>
      ))}
      <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center'}}>
        <span style={{display: 'inline-block', background: '#FFD60A', color: '#2B2B2B', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 56,
          padding: '16px 40px', borderRadius: 60, border: '7px solid #2B2B2B', transform: 'rotate(-4deg)', boxShadow: '0 10px 0 #2B2B2B'}}>{tag || 'STORIA BUFFA'}</span>
      </div>
      <div style={{position: 'absolute', bottom: 320, left: 50, right: 50, textAlign: 'center'}}>
        {lines.map((l, i) => i === lines.length - 1 ? (
          <div key={i} style={{display: 'inline-block', marginTop: 18, background: '#FFFFFF', borderRadius: 28, border: '9px solid #2B2B2B',
            padding: '6px 30px', transform: 'rotate(-3deg)', boxShadow: '0 14px 0 #2B2B2B',
            fontFamily: 'Montserrat', fontWeight: 800, fontSize: size * 0.92, lineHeight: 1.08, textTransform: 'uppercase', color: '#E5383B'}}>{l}</div>
        ) : (
          <div key={i} style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.05, textTransform: 'uppercase',
            color: '#FFFFFF', WebkitTextStroke: '14px #2B2B2B', paintOrder: 'stroke fill', textShadow: '0 10px 0 rgba(43,43,43,0.6)'}}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// 12:30 storia: lo stile di sempre.
const CoverStoria: React.FC<CoverProps> = ({image, lines, tag, theme}) => {
  const [handle] = useState(() => delayRender('font-cover'));
  useEffect(() => {
    new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-ExtraBold.ttf')})`, {weight: '800'}).load()
      .then((f) => {(document.fonts as any).add(f); continueRender(handle);}).catch(() => continueRender(handle));
  }, [handle]);
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const size = Math.min(150, Math.floor(1350 / longest));
  return (
    <AbsoluteFill style={{background: theme.bg}}>
      {image ? <Img src={staticFile(image)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.1) saturate(1.15)'}} /> : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.15) 0%, rgba(0,0,0,0) 35%, rgba(0,0,0,0.55) 62%, rgba(0,0,0,0.92) 100%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
      {tag ? (
        <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center'}}>
          <span style={{background: theme.red, color: '#FFFFFF', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 54,
            padding: '14px 34px', borderRadius: 14, letterSpacing: 3, boxShadow: '0 10px 30px rgba(0,0,0,0.5)'}}>{tag}</span>
        </div>
      ) : null}
      <div style={{position: 'absolute', bottom: 330, left: 50, right: 50, textAlign: 'center'}}>
        {lines.map((l, i) => (
          <div key={i} style={{
            fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.05, textTransform: 'uppercase',
            color: i === lines.length - 1 ? '#FFE54C' : '#FFFFFF',
            WebkitTextStroke: '14px black', paintOrder: 'stroke fill', textShadow: '0 14px 40px rgba(0,0,0,0.8)',
            transform: `rotate(${i === lines.length - 1 ? -2 : 0}deg)`,
          }}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// Mappamondo (Gio 16/12): copertina per format (classico, vero o falso, indovina).
const CoverAtlante: React.FC<CoverProps> = ({image, lines, tag, theme, format = 'classico', adesivi}) => {
  const [handle] = useState(() => delayRender('font-cover'));
  useEffect(() => {
    new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-ExtraBold.ttf')})`, {weight: '800'}).load()
      .then((f) => {(document.fonts as any).add(f); continueRender(handle);}).catch(() => continueRender(handle));
  }, [handle]);
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const size = Math.min(150, Math.floor(1350 / longest));
  return (
    <AbsoluteFill style={{background: theme.bg}}>
      {image ? <Img src={staticFile(image)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.1) saturate(1.15)'}} /> : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.15) 0%, rgba(0,0,0,0) 35%, rgba(0,0,0,0.55) 62%, rgba(0,0,0,0.92) 100%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
      {format === 'vero_falso' ? (
        <>
          {/* due metà colorate: verde a sinistra, rosso a destra, e i due bottoni grandi */}
          <AbsoluteFill style={{background: 'linear-gradient(100deg, rgba(31,170,80,0.45) 0%, rgba(31,170,80,0.15) 48%, rgba(214,58,46,0.15) 52%, rgba(214,58,46,0.45) 100%)'}} />
          <div style={{position: 'absolute', top: 110, width: '100%', display: 'flex', justifyContent: 'center', gap: 40}}>
            {[['VERO', '#1FAA50', -6], ['FALSO', '#D63A2E', 6]].map(([w, c, r]) => (
              <span key={w as string} style={{background: c as string, color: '#FFFFFF', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 92,
                padding: '18px 44px', borderRadius: 26, border: '8px solid white', transform: `rotate(${r}deg)`,
                boxShadow: '0 16px 40px rgba(0,0,0,0.55)'}}>{w}</span>
            ))}
          </div>
        </>
      ) : format === 'indovina' ? (
        <>
          {/* un grande punto di domanda giallo con l'orologio: si capisce che è un quiz */}
          <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center'}}>
            <span style={{background: '#FFE54C', color: '#111111', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 80,
              padding: '16px 46px', borderRadius: 60, border: '8px solid black', letterSpacing: 2,
              boxShadow: '0 14px 36px rgba(0,0,0,0.55)', display: 'inline-block', transform: 'rotate(-3deg)'}}>⏱ INDOVINA!</span>
          </div>
          <div style={{position: 'absolute', top: 470, width: '100%', textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 800,
            fontSize: 520, lineHeight: 1, color: '#FFE54C', WebkitTextStroke: '22px black', paintOrder: 'stroke fill',
            textShadow: '0 20px 60px rgba(0,0,0,0.8)', transform: 'rotate(8deg)'}}>?</div>
        </>
      ) : tag ? (
        <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center'}}>
          <span style={{background: theme.red, color: '#FFFFFF', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 54,
            padding: '14px 34px', borderRadius: 14, letterSpacing: 3, boxShadow: '0 10px 30px rgba(0,0,0,0.5)'}}>{tag}</span>
        </div>
      ) : null}
      {adesivi && adesivi.length ? <CoverAdesivi adesivi={adesivi} /> : null}
      <div style={{position: 'absolute', bottom: 330, left: 50, right: 50, textAlign: 'center'}}>
        {lines.map((l, i) => (
          <div key={i} style={{
            fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.05, textTransform: 'uppercase',
            color: i === lines.length - 1 ? '#FFE54C' : '#FFFFFF',
            WebkitTextStroke: '14px black', paintOrder: 'stroke fill', textShadow: '0 14px 40px rgba(0,0,0,0.8)',
            transform: `rotate(${i === lines.length - 1 ? -2 : 0}deg)`,
          }}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// Gio 18/12 (attrezzo, config copertina_adesivi): in copertina si vedono i protagonisti del video (le foto degli
// adesivi, 1-4, in cerchi grandi), non solo la mappa. Senza "adesivi" nelle props la copertina resta com'era.
const CoverAdesivi: React.FC<{adesivi: string[]}> = ({adesivi}) => {
  const a = adesivi.slice(0, 4);
  const n = a.length;
  const S = n === 1 ? 640 : n === 2 ? 470 : 430;
  const pos: [number, number][] = n === 1 ? [[540, 760]] : n === 2 ? [[290, 720], [790, 800]]
    : n === 3 ? [[300, 520], [780, 520], [540, 990]] : [[300, 520], [780, 520], [300, 990], [780, 990]];
  const rot = [-5, 4, 3, -4];
  return (
    <>
      {a.map((src, i) => (
        <div key={i} style={{position: 'absolute', left: pos[i][0] - S / 2, top: pos[i][1] - S / 2, width: S, height: S,
          borderRadius: '50%', overflow: 'hidden', border: '14px solid white', boxShadow: '0 18px 46px rgba(0,0,0,0.6)',
          transform: `rotate(${rot[i]}deg)`, background: '#222'}}>
          <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
      ))}
    </>
  );
};

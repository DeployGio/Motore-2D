import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill, Audio, Sequence, continueRender, delayRender, interpolate, staticFile,
  useCurrentFrame, useVideoConfig, Easing, Freeze,
} from 'remotion';
import {Captions, CaptionGroup} from './Captions';
import {MapScene, RouteScene, TourScene, AtlasScene} from './MapScene';
import {GlobeScene} from './Globe';
import {StatueScene, HelmetScene, BattleScene, MatchlockScene} from './Story';
import {GearsScene, EngineScene, CalendarScene, CrownScene, HeightScene, TerracottaScene, SphereScene, PhysicianScene} from './Story2';
import {CONTINUOUS} from './Continuo';
import {Entrata} from './Entrata';
import {Attuale} from './su_misura/Attuale';
import {PhotoScene, VideoScene, TitleScene, CounterScene, TelegramScene, TimelineScene, CompareScene, ScrollScene, PanelScene, DetailScene, ShowcaseScene, MothScene} from './Scenes';

export type Theme = {ink: string; gold: string; red: string; sea: string; land: string; landEdge: string; bg: string};

export type Segment = {type: string; start: number; end: number; [k: string]: any};

export type ShortProps = {
  fps?: number;  // fotogrammi al secondo (30 se manca)
  duration: number;
  audio: string;
  theme: Theme;
  segments: Segment[];
  captions: CaptionGroup[];
  countries: string;
  // Gio 18/12: alla fine il video si riavvolge (animazione all'indietro) fino al primo fotogramma della storia
  riavvolgi?: {da: number; a: number; verso?: number} | null;
  senzaEntrata?: boolean; // Gio 18/12 (Storia): niente volo dal globo all'inizio
  // Gio 19/12 (regia libera): animazione scritta apposta per questo video, con i tempi della voce parola per parola
  suMisura?: {parole: {w: string; s: number; e: number}[]; frasi: {testo: string; s: number; e: number}[]} | null;
};

export const defaultProps: ShortProps = {
  duration: 10,
  audio: '',
  theme: {ink: '#F5E9D2', gold: '#E8B24A', red: '#D63A2E', sea: '#0E1B2A', land: '#C4A46C', landEdge: '#785C34', bg: '#181411'},
  segments: [
    {type: 'title', start: 0, end: 3, lines: ['AGOSTO', '1896'], sub: 'Zanzibar'},
    {type: 'map', start: 3, end: 7, lon: 39.3, lat: -6.1, label: 'ZANZIBAR'},
    {type: 'counter', start: 7, end: 10, value: 38, label: 'MINUTI'},
  ],
  captions: [],
  countries: 'countries.json',
};

export const XF = 0.4; // secondi di dissolvenza tra un visual e il successivo

const useFont = () => {
  const [handle] = useState(() => delayRender('font'));
  useEffect(() => {
    const fonts = [
      new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-ExtraBold.ttf')})`, {weight: '800'}),
      new FontFace('Anton', `url(${staticFile('fonts/Anton.ttf')})`, {weight: '400'}),
      new FontFace('Caveat', `url(${staticFile('fonts/Caveat.ttf')})`, {weight: '400 700'}),
    ];
    Promise.all(fonts.map((f) => f.load().then((l) => (document.fonts as any).add(l)))).then(() => continueRender(handle)).catch(() => continueRender(handle));
  }, [handle]);
};

const Transition: React.FC<{children: React.ReactNode; first: boolean; dur: number; kind: number; punchIn?: boolean}> = ({children, first, dur, kind, punchIn}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const xf = XF * fps;
  const p = first ? 1 : interpolate(frame, [0, xf], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  // Gio 15/12: "più movimento dall'inizio". Il primo fotogramma non è mai fermo: la scena parte già in volo
  // (zoom indietro e leggera rotazione nel primo secondo), così il pollice non scorre via.
  const punch = first && punchIn ? interpolate(frame, [0, 1.1 * fps], [1, 0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}) : 0;
  // varie entrate: dissolvenza, scivolata dal basso, zoom indietro
  const style: React.CSSProperties = {opacity: p};
  if (first) style.transform = `scale(${1 + 0.22 * punch}) rotate(${-1.5 * punch}deg)`;
  if (!first && kind % 3 === 1) style.transform = `translateY(${(1 - p) * 140}px)`;
  if (!first && kind % 3 === 2) style.transform = `scale(${1.12 - 0.12 * p})`;
  return <AbsoluteFill style={style}>{children}</AbsoluteFill>;
};

const Scene: React.FC<{seg: Segment; theme: Theme; countries: string}> = ({seg, theme, countries}) => {
  switch (seg.type) {
    case 'map': return <MapScene seg={seg} theme={theme} countries={countries} />;
    case 'route': return <RouteScene seg={seg} theme={theme} countries={countries} />;
    case 'tour': return <TourScene seg={seg} theme={theme} countries={countries} />;
    case 'atlas': return seg.flat ? <AtlasScene seg={seg} theme={theme} countries={countries} /> : <GlobeScene seg={seg} theme={theme} countries={countries} />;
    case 'photo': return <PhotoScene seg={seg} theme={theme} />;
    case 'video': return <VideoScene seg={seg} />;
    case 'counter': return <CounterScene seg={seg} theme={theme} />;
    case 'telegram': return <TelegramScene seg={seg} theme={theme} />;
    case 'timeline': return <TimelineScene seg={seg} theme={theme} />;
    case 'compare': return <CompareScene seg={seg} theme={theme} />;
    case 'scroll': return <ScrollScene seg={seg} theme={theme} />;
    case 'panel': return <PanelScene seg={seg} theme={theme} />;
    case 'detail': return <DetailScene seg={seg} theme={theme} />;
    case 'showcase': return <ShowcaseScene seg={seg} theme={theme} />;
    case 'moth': return <MothScene seg={seg} theme={theme} />;
    case 'statue': return <StatueScene seg={seg} theme={theme} />;
    case 'helmet': return <HelmetScene seg={seg} theme={theme} />;
    case 'matchlock': return <MatchlockScene seg={seg} theme={theme} />;
    case 'battle': return <BattleScene seg={seg} theme={theme} />;
    case 'gears': return <GearsScene seg={seg} theme={theme} />;
    case 'engine': return <EngineScene seg={seg} theme={theme} />;
    case 'crown': return <CrownScene seg={seg} theme={theme} />;
    case 'calendar': return <CalendarScene seg={seg} theme={theme} />;
    case 'height': return <HeightScene seg={seg} theme={theme} />;
    case 'terracotta': return <TerracottaScene seg={seg} theme={theme} />;
    case 'sphere': return <SphereScene seg={seg} theme={theme} />;
    case 'physician': return <PhysicianScene seg={seg} theme={theme} />;
    default: return <TitleScene seg={seg} theme={theme} />;
  }
};

const Overlay: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
      <svg width="1080" height="1920" style={{position: 'absolute', opacity: 0.07, mixBlendMode: 'overlay'}}>
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={frame % 7} />
        </filter>
        <rect width="1080" height="1920" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

// Segmenti consecutivi dello stesso tipo "continuo" diventano un solo blocco: un'unica animazione senza tagli.
type Block = {seg: Segment; keys?: Segment[]};
const blocks = (segments: Segment[]): Block[] => {
  const out: Block[] = [];
  for (const seg of segments) {
    const last = out[out.length - 1];
    if (CONTINUOUS[seg.type] && last?.keys && last.seg.type === seg.type) {
      last.keys.push(seg);
      last.seg = {...last.seg, end: seg.end};
    } else {
      out.push(CONTINUOUS[seg.type] ? {seg: {...seg}, keys: [seg]} : {seg});
    }
  }
  return out;
};

// Riavvolgimento finale: tra `da` e `a` (secondi) si rivede tutto il video all'indietro, sempre più veloce, fino a `verso`
// (il primo fotogramma della storia dopo l'entrata). Righe da videocassetta e il simbolo ◀◀ in alto.
const Rewind: React.FC<{r: NonNullable<ShortProps['riavvolgi']>; children: React.ReactNode}> = ({r, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const on = t >= r.da;
  const q = interpolate(t, [r.da, r.a - 0.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
  const target = (r.verso ?? 1.05) * fps;
  const f = Math.round(r.da * fps + (target - r.da * fps) * q);
  const band = (frame * 47) % 1920;
  return (
    <AbsoluteFill>
      <Freeze frame={f} active={on}>{children}</Freeze>
      {on && q < 1 ? (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          <svg width={1080} height={1920} style={{position: 'absolute'}}>
            {Array.from({length: 96}).map((_, i) => <rect key={i} x={0} y={i * 20} width={1080} height={3} fill="black" opacity={0.18} />)}
            <rect x={0} y={band} width={1080} height={70} fill="white" opacity={0.12} />
            <rect x={0} y={(band + 900) % 1920} width={1080} height={26} fill="white" opacity={0.1} />
          </svg>
          <div style={{position: 'absolute', left: 70, top: 90, fontFamily: 'Anton', fontSize: 92, color: 'white', letterSpacing: -14,
            textShadow: '4px 0 #FF2A4A, -4px 0 #2AD4FF, 0 8px 20px rgba(0,0,0,0.6)', opacity: frame % 16 < 11 ? 1 : 0.25}}>◀◀</div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const Short: React.FC<ShortProps> = ({audio, theme, segments, captions, countries, riavvolgi, senzaEntrata, suMisura, duration}) => {
  useFont();
  if (suMisura) {
    return (
      <AbsoluteFill style={{backgroundColor: theme.bg, fontFamily: 'Montserrat'}}>
        <Attuale parole={suMisura.parole} frasi={suMisura.frasi} durata={duration} />
        <Captions groups={captions} theme={theme} />
        {audio ? <Audio src={staticFile(audio)} /> : null}
      </AbsoluteFill>
    );
  }
  const {fps} = useVideoConfig();
  const bl = blocks(segments);
  // entrata dal globo e partenza "in volo" (Gio 15/12): solo nei video con gli omini / animazioni continue (canale storia)
  const omini = segments.some((s) => !!CONTINUOUS[s.type]);
  const body = (
    <>
      {bl.map(({seg, keys}, i) => {
        const from = Math.max(0, Math.round((seg.start - (i === 0 ? 0 : XF / 2)) * fps));
        const to = Math.round((seg.end + (i === bl.length - 1 ? 1 : XF / 2)) * fps);
        const C = keys ? CONTINUOUS[seg.type] : null;
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)}>
            <Transition first={i === 0} dur={seg.end - seg.start} kind={i} punchIn={omini}>
              {C && keys ? <C keys={keys} theme={theme} t0={from / fps} /> : <Scene seg={seg} theme={theme} countries={countries} />}
            </Transition>
          </Sequence>
        );
      })}
      {omini && !senzaEntrata ? <Entrata accent={theme.gold} accent2={theme.red} target={(segments[0] as any)?.spec?.camera || null} /> : null}
    </>
  );
  return (
    <AbsoluteFill style={{backgroundColor: theme.bg, fontFamily: 'Montserrat'}}>
      {riavvolgi ? <Rewind r={riavvolgi}>{body}</Rewind> : body}
      <Overlay />
      <Captions groups={captions} theme={theme} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};

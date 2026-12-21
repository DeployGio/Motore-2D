// Camera virtuale per video 2D in Remotion (skill regia-video): immagini, illustrazioni, mappe, grafiche,
// personaggi cut-out. Il "mondo" è un grande livello (es. 3000x3000 px); la camera decide cosa si vede.
// Stesse idee della camera 3D: piani (zoom), movimenti morbidi, push-in, whip pan con mosso, crash zoom,
// tremolio, inclinazione (dutch). Tutto è funzione del fotogramma: nessuno stato, render deterministico.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

/** inquadratura 2D: punto del mondo al centro dello schermo (px del mondo), zoom (1 = 1 px mondo = 1 px video), rotazione (gradi) */
export type Shot2D = { x: number; y: number; zoom: number; rot?: number };

/** piano 2D: inquadra un rettangolo del mondo (soggetto) con il "riempimento" voluto.
 *  fill = quanta parte dell'altezza dello schermo occupa il soggetto (0.3 campo lungo, 0.6 figura intera, 0.9 primo piano).
 *  eyeLine = dove mettere il "punto importante" (occhi, città sulla mappa) da 0 alto a 1 basso: default 0.38 (terzo alto). */
export function frame2D(subject: { x: number; y: number; w: number; h: number; focusY?: number }, fill: number, W = 1080, H = 1920, eyeLine = 0.38): Shot2D {
  const zoom = Math.min((H * fill) / subject.h, (W * 0.88) / subject.w);
  const fy = subject.focusY ?? subject.y + subject.h * 0.15; // punto importante (default: in alto nel soggetto)
  return { x: subject.x + subject.w / 2, y: fy + (0.5 - eyeLine) * (H / zoom), zoom };
}

const ease = Easing.bezier(0.45, 0, 0.2, 1);
/** passa da un'inquadratura all'altra (carrello/pan morbido). Lo zoom interpola in scala logaritmica: sembra naturale */
export function blend2D(a: Shot2D, b: Shot2D, k: number): Shot2D {
  const e = ease(Math.min(1, Math.max(0, k)));
  return { x: a.x + (b.x - a.x) * e, y: a.y + (b.y - a.y) * e, zoom: Math.exp(Math.log(a.zoom) + (Math.log(b.zoom) - Math.log(a.zoom)) * e), rot: (a.rot ?? 0) + ((b.rot ?? 0) - (a.rot ?? 0)) * e };
}
/** push in lento: +amount di zoom nell'arco dell'inquadratura (0.08 = 8%). Mai un'inquadratura ferma: sempre un minimo di vita */
export const push2D = (s: Shot2D, k: number, amount = 0.08): Shot2D => ({ ...s, zoom: s.zoom * (1 + amount * k) });
/** crash zoom: zoom enorme in 4-6 fotogrammi */
export const crash2D = (s: Shot2D, f: number, frames = 5, factor = 2.6): Shot2D => ({ ...s, zoom: s.zoom * interpolate(f, [0, frames], [1, factor], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) });
/** tremolio (camera a mano / impatto): ampiezza in px dello schermo, decay = quanto in fretta si calma */
export function shake2D(s: Shot2D, t: number, amp: number, decay = 0, seed = 1): Shot2D {
  const n = (x: number) => Math.sin(x * 37.1 + seed) * 0.5 + Math.sin(x * 23.7 + seed * 2.1) * 0.3 + Math.sin(x * 61.3 + seed * 3.7) * 0.2;
  const a = amp * (decay ? Math.exp(-t * decay) : 1);
  return { ...s, x: s.x + (n(t) * a) / s.zoom, y: s.y + (n(t + 3) * a) / s.zoom, rot: (s.rot ?? 0) + n(t + 9) * a * 0.03 };
}

/** Il mondo visto dalla camera. `blur` = mosso in px (whip pan): usa la velocità della camera, calcolata dal chiamante.
 *  `zoomBlur` simula il mosso radiale del crash zoom con un leggero ingrandimento sfocato sovrapposto. */
export const Camera2D: React.FC<{ shot: Shot2D; worldW: number; worldH: number; blur?: number; blurAngle?: number; zoomBlur?: number; children: React.ReactNode }> = ({ shot, worldW, worldH, blur = 0, blurAngle = 0, zoomBlur = 0, children }) => {
  const { width, height } = useVideoConfig();
  const tf = `translate(${width / 2}px, ${height / 2}px) rotate(${shot.rot ?? 0}deg) scale(${shot.zoom}) translate(${-shot.x}px, ${-shot.y}px)`;
  const layer = (extra: React.CSSProperties = {}) => (
    <div style={{ position: "absolute", left: 0, top: 0, width: worldW, height: worldH, transformOrigin: "0 0", transform: tf, ...extra }}>{children}</div>
  );
  // mosso direzionale: CSS non ha un blur direzionale, quindi si stira un blur gaussiano lungo la direzione del movimento
  const dirBlur: React.CSSProperties = blur > 0 ? { filter: `blur(${blur * 0.5}px)` } : {};
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={blur > 0 ? { transform: `rotate(${blurAngle}deg) scaleX(${1 + blur / 400}) rotate(${-blurAngle}deg)` } : {}}>{layer(dirBlur)}</AbsoluteFill>
      {zoomBlur > 0 && <AbsoluteFill style={{ opacity: Math.min(0.6, zoomBlur), transform: `scale(${1 + zoomBlur * 0.08})`, filter: `blur(${4 + zoomBlur * 6}px)` }}>{layer()}</AbsoluteFill>}
    </AbsoluteFill>
  );
};

/** Parallasse (2.5D): livelli a profondità diverse si muovono a velocità diverse. depth 0 = sfondo lontano (quasi fermo), 1 = piano del soggetto, >1 = primo piano */
export const Parallax: React.FC<{ shot: Shot2D; depth: number; children: React.ReactNode }> = ({ shot, depth, children }) => {
  const { width, height } = useVideoConfig(); const z = Math.pow(shot.zoom, depth);
  return <AbsoluteFill style={{ transformOrigin: "0 0", transform: `translate(${width / 2}px, ${height / 2}px) scale(${z}) translate(${-shot.x * depth}px, ${-shot.y * depth}px)` }}>{children}</AbsoluteFill>;
};

/** Effetti da montaggio in 2D, sopra tutto: flash (impact frame), bande nere cinema, iride, vignetta */
export const Overlays2D: React.FC<{ flash?: number; invert?: boolean; letterbox?: number; iris?: { x: number; y: number; r: number }; vignette?: number }> = ({ flash = 0, letterbox = 0, iris, vignette = 0.25 }) => {
  const { height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {vignette > 0 && <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,${vignette}) 100%)` }} />}
      {letterbox > 0 && <><div style={{ position: "absolute", left: 0, right: 0, top: 0, height: height * 0.11 * letterbox, background: "#000" }} /><div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: height * 0.11 * letterbox, background: "#000" }} /></>}
      {iris && <AbsoluteFill style={{ background: "#000", WebkitMaskImage: `radial-gradient(circle at ${iris.x * 100}% ${iris.y * 100}%, transparent ${iris.r * height}px, #000 ${iris.r * height + 1}px)`, maskImage: `radial-gradient(circle at ${iris.x * 100}% ${iris.y * 100}%, transparent ${iris.r * height}px, #000 ${iris.r * height + 1}px)` }} />}
      {flash > 0 && <AbsoluteFill style={{ background: "#fff", opacity: flash }} />}
    </AbsoluteFill>
  );
};

/** ESEMPIO (video tipo "Mappamondo"): campo lungo sul mondo -> push sul paese -> whip pan al paese dopo con mosso
 *  const f = useCurrentFrame(); const A = frame2D(italia, 0.6), B = frame2D(giappone, 0.6);
 *  const k = interpolate(f, [90, 100], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
 *  const shot = k > 0 ? blend2D(A, B, k) : push2D(A, f / 90);
 *  const blur = Math.sin(Math.PI * k) * 40; // mosso solo a metà del colpo di frusta
 *  <Camera2D shot={shot} worldW={4000} worldH={2000} blur={blur}><Mappa /></Camera2D>
 */
export const useT = () => { const f = useCurrentFrame(); const { fps } = useVideoConfig(); return f / fps; };

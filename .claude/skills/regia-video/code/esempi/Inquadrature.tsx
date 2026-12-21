// ESEMPIO dal repo blox-serie (progetti/serie/src/regia/Inquadrature.tsx): dipende dal mondo e dai personaggi di quel repo.
// Serve come modello di uso del kit camera.ts, non si copia così com'è in altri progetti.
// Catalogo di inquadrature (un fotogramma = un esempio) fatto col kit camera.ts: serve per le foto della guida
// e come prova che il kit inquadra da solo. Composizione "Inquadrature01".
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { World, SKY_HOR } from "../pallone/world";
import { ToonChar } from "../vetrina/toon";
import { box } from "../pallone/kit";
import { frame, twoShot, bestSide, overShoulder, pov, clearShot, apply, CamShot, Subject, SIZE_LABEL, ShotSize, dollyZoom } from "./camera";

type Ex = { code: string; name: string; note: string; ok?: boolean; cam: (s: Scene) => CamShot; setup?: (s: Scene) => void };
type Scene = { teo: ToonChar; nonna: ToonChar; T: Subject; N: Subject; wall: THREE.Mesh; root: THREE.Object3D };
const T0: Subject = { pos: [0, 0, 6], height: 4.5, width: 1.9, facing: 0, eye: 3.75 };
const sizes: [ShotSize, string][] = [["EWS", "Il luogo è il protagonista: apertura, fine, solitudine."], ["WS", "Si capisce dove siamo e chi c'è: inizio scena."], ["FS", "Tutto il corpo: azioni, corse, salti, balli."], ["MLS", "Dalle ginocchia in su: gesti + un po' di ambiente."], ["MS", "Dalla vita in su: il piano standard per parlare."], ["MCU", "Dal petto in su: dialogo più intimo, reazioni."], ["CU", "Faccia e spalle: emozione, battuta importante."], ["ECU", "Solo occhi o un dettaglio: tensione, shock."]];
const FACE_N = Math.atan2(4.2, 1.4 - 6);
const faceN = (s: Scene) => { s.nonna.root.visible = true; s.teo.root.rotation.y = FACE_N; };
const TN = (s: Scene): Subject => ({ ...s.T, facing: FACE_N });
const wallBetween = (s: Scene) => { const c = frame(s.T, { size: "MS", side: 0 }); s.wall.visible = true; s.wall.position.set(1.3, 3, 6 + c.dist * 0.3); };
export const EXAMPLES: Ex[] = [
  ...sizes.map(([z, n]) => ({ code: z, name: SIZE_LABEL[z], note: n, cam: (s: Scene) => clearShot(s.root, s.T, { size: z, angle: z === "EWS" ? "high" : "eye" }, [s.teo.root]) })),
  { code: "LOW ANGLE", name: "dal basso", note: "Il personaggio sembra forte, eroico, minaccioso.", cam: (s) => frame(s.T, { size: "MS", angle: "low", side: 0.3 }) },
  { code: "WORM'S EYE", name: "rasoterra", note: "Camera quasi a terra: gigante, epico, comico.", cam: (s) => frame(s.T, { size: "FS", angle: "worm", side: 0.2 }) },
  { code: "HIGH ANGLE", name: "dall'alto", note: "Il personaggio sembra piccolo, debole, in pericolo.", cam: (s) => frame(s.T, { size: "MS", angle: "high", side: -0.3 }) },
  { code: "BIRD'S EYE", name: "a piombo dall'alto", note: "Mappa della scena, folla, schemi, finali.", cam: (s) => frame(s.T, { size: "WS", angle: "bird" }) },
  { code: "DUTCH ANGLE", name: "camera inclinata", note: "Qualcosa non va: tensione, follia, sogno.", cam: (s) => frame(s.T, { size: "MCU", angle: "dutch", side: 0.4 }) },
  { code: "3/4 VIEW", name: "di tre quarti", note: "La più naturale: si vede faccia e volume. Meglio del frontale piatto.", cam: (s) => frame(s.T, { size: "MS", side: 0.6 }) },
  { code: "PROFILE", name: "di profilo", note: "Per camminate, inseguimenti, due che si fronteggiano.", cam: (s) => frame(s.T, { size: "MS", side: 1.57 }) },
  { code: "BACK SHOT", name: "da dietro", note: "Vediamo quello che vede lui: scoperta, arrivo, mistero.", cam: (s) => frame(s.T, { size: "MLS", side: 3.0, angle: "high" }) },
  { code: "TWO SHOT", name: "due personaggi", note: "Tutti e due nell'inquadratura, di sbieco: relazione, battuta e risposta.", setup: (s) => { s.nonna.root.visible = true; s.nonna.root.position.set(1.9, 0, 3.6); s.nonna.root.rotation.y = Math.atan2(-1.9, 2.4); s.teo.root.rotation.y = Math.atan2(1.9, -2.4); }, cam: (s) => { const t = { ...s.T, facing: Math.atan2(1.9, -2.4) }, n = { ...s.N, pos: [1.9, 0, 3.6] as [number, number, number] }; return twoShot(t, n, bestSide(s.root, t, n, [s.teo.root, s.nonna.root])); } },
  { code: "OTS", name: "da dietro la spalla", note: "Dialogo: spalla di chi ascolta in primo piano, faccia di chi parla.", setup: faceN, cam: (s) => overShoulder(s.N, TN(s), 1) },
  { code: "OTS (REVERSE)", name: "controcampo", note: "Stesso lato della linea dei 180°: lo spettatore non si confonde.", setup: faceN, cam: (s) => overShoulder(TN(s), s.N, -1) },
  { code: "POV", name: "soggettiva", note: "Quello che vedono i suoi occhi: scoperta, paura, prima persona.", setup: (s) => { s.nonna.root.visible = true; s.teo.root.visible = false; }, cam: (s) => pov(s.T, [4.2, 4.0, 6 - 4.6 + 0.5]) },
  { code: "LEAD ROOM", name: "spazio davanti allo sguardo", note: "Lascia aria dalla parte in cui guarda o cammina.", ok: true, setup: (s) => { s.teo.root.rotation.y = 1.2; }, cam: (s) => frame({ ...s.T, facing: 1.2 }, { size: "MS", side: -0.9, lead: 0.18 }) },
  { code: "TESTA TAGLIATA", name: "errore", note: "Troppo vicino e centrato in basso: la testa esce e i sottotitoli coprono la faccia.", ok: false, cam: (s) => frame(s.T, { size: "CU", eyeLine: 0.12 }) },
  { code: "SOGGETTO COPERTO", name: "errore", note: "Un oggetto tra camera e personaggio: va sempre controllato.", ok: false, setup: (s) => wallBetween(s), cam: (s) => frame(s.T, { size: "MS", side: 0 }) },
  { code: "CORRETTO DA SOLO", name: "clearShot()", note: "Il kit gira attorno al soggetto finché è libero.", ok: true, setup: (s) => wallBetween(s), cam: (s) => clearShot(s.root, s.T, { size: "MS", side: 0 }, [s.teo.root]) },
  { code: "WIDE LENS", name: "grandangolo (fov 80)", note: "Più spazio e profondità, distorce: azione, comicità, ambienti.", cam: (s) => frame(s.T, { size: "MS", fov: 80, side: 0.3 }) },
  { code: "TELEPHOTO", name: "teleobiettivo (fov 18)", note: "Sfondo schiacciato e grande: eleganza, ritratto, distanza.", cam: (s) => frame(s.T, { size: "MS", fov: 18, side: 0.3 }) },
  { code: "DOLLY ZOOM", name: "a fine movimento", note: "Stesso soggetto, sfondo enorme: rivelazione/vertigine.", cam: (s) => dollyZoom(frame(s.T, { size: "MS" }), 1, 3) },
];
export const INQ_TOTAL = EXAMPLES.length;

const Inner: React.FC = () => {
  const f = useCurrentFrame(); const { camera, scene, gl } = useThree();
  const S = useMemo(() => {
    gl.toneMapping = THREE.NeutralToneMapping; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; scene.fog = new THREE.Fog(SKY_HOR, 90, 420);
    const w = new World(); scene.add(w.root); w.rope.visible = false; w.knit.visible = false;
    Object.values(w.cast).forEach((c) => (c.root.visible = false)); w.extras.forEach((e, i) => { e.root.visible = i < 12; const a = (-60 + i * 11) * Math.PI / 180; e.root.position.set(Math.sin(a) * 15, 0, 6 - Math.cos(a) * 15); e.root.rotation.y = Math.atan2(-Math.sin(a), Math.cos(a)); e.setFace("smile"); }); w.kids.forEach((k) => (k.root.visible = false));
    const teo = new ToonChar({ skin: "#fdf3ea", shirt: "#ff6a2a", pants: "#2f4a86", hair: "#4a2a12", hairStyle: "spiky", shoes: "#ffffff", logo: "#ffe14a", blush: true, kid: true, cap: "#2f6fd8" });
    const nonna = new ToonChar({ skin: "#fbefe4", shirt: "#9a5ad8", pants: "#5a3a6a", hair: "#e8e8e8", hairStyle: "bun", glasses: "#c8a040", blush: true, shoes: "#6a3a2a", scarf: "#e84a6a" });
    scene.add(teo.root, nonna.root); teo.root.position.set(0, 0, 6); nonna.root.position.set(4.2, 0, 1.4); nonna.root.rotation.y = Math.atan2(-4.2, 4.6); teo.setFace("smile"); nonna.setFace("smile");
    const wall = box(w.root, 3.2, 6, 0.6, "#a8743f", 0, 3, 12, 0.06);
    const N: Subject = { pos: [4.2, 0, 1.4], height: 5.6, width: 2.0, facing: Math.atan2(-4.2, 4.6), eye: 4.7 };
    return { teo, nonna, T: T0, N, wall, root: w.root } as Scene;
  }, [gl, scene]);
  const ex = EXAMPLES[Math.min(f, EXAMPLES.length - 1)];
  S.wall.visible = false; S.nonna.root.visible = false; S.teo.root.visible = true; S.nonna.root.position.set(4.2, 0, 1.4); S.nonna.root.rotation.y = Math.atan2(-4.2, 4.6); S.teo.root.rotation.y = 0; S.teo.rest();
  ex.setup?.(S); S.teo.root.updateMatrixWorld(true); S.root.updateMatrixWorld(true);
  apply(camera as THREE.PerspectiveCamera, ex.cam(S));
  return null;
};

export const Inquadrature: React.FC = () => {
  const f = useCurrentFrame(); const ex = EXAMPLES[Math.min(f, EXAMPLES.length - 1)];
  const col = ex.ok === false ? "#ff4a4a" : ex.ok === true ? "#3adc6a" : "#ffd21f";
  return (
    <AbsoluteFill style={{ background: SKY_HOR }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 50, near: 0.2, far: 1500 }}><Inner /></ThreeCanvas>
      <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center", fontFamily: '"DejaVu Sans", Arial', fontWeight: 900 }}>
        <div style={{ display: "inline-block", background: col, border: "7px solid #0b0a0c", borderRadius: 18, padding: "6px 28px", fontSize: 70, color: "#0b0a0c" }}>{ex.ok === false ? "✗ " : ex.ok === true ? "✓ " : ""}{ex.code}</div>
        <div style={{ fontSize: 56, color: "#fff", WebkitTextStroke: "10px #0b0a0c", paintOrder: "stroke fill", marginTop: 10 }}>{ex.name}</div>
      </div>
      <div style={{ position: "absolute", bottom: 300, left: 70, right: 70, textAlign: "center", fontFamily: '"DejaVu Sans", Arial', fontWeight: 900, fontSize: 50, color: "#fff", WebkitTextStroke: "9px #0b0a0c", paintOrder: "stroke fill" }}>{ex.note}</div>
    </AbsoluteFill>
  );
};

// Kit camera per video verticali 9:16 (Three.js). Fa parte della skill "regia-video".
// Idea: non si scrivono più coordinate a mano. Si chiede un'INQUADRATURA (piano, angolo, lato) di un SOGGETTO
// e il kit calcola posizione, punto guardato e fov, rispettando le regole di composizione del verticale
// (occhi sul terzo alto, testa mai tagliata, spazio per titolo e sottotitoli) e controlla che niente copra il soggetto.
import * as THREE from "three";

/** soggetto da inquadrare: posizione dei piedi, altezza, larghezza, direzione in cui guarda (yaw, 0 = +z) */
export type Subject = { pos: THREE.Vector3 | [number, number, number]; height: number; width?: number; facing?: number; eye?: number };
/** piani (shot size), dal più largo al più stretto */
export type ShotSize = "EWS" | "WS" | "FS" | "MLS" | "MS" | "MCU" | "CU" | "ECU";
/** angoli di ripresa */
export type Angle = "eye" | "low" | "worm" | "high" | "bird" | "dutch";
export type ShotSpec = {
  size: ShotSize; angle?: Angle;
  side?: number;        // da che lato: 0 = davanti, ±0.6 = tre quarti, ±1.57 = profilo, 3.14 = da dietro (radianti rispetto a dove guarda il soggetto)
  fov?: number;         // fov verticale (gradi); default 50. Fov basso = teleobiettivo (sfondo schiacciato), alto = grandangolo
  aspect?: number;      // larghezza/altezza del fotogramma (9/16 per Shorts)
  eyeLine?: number;     // dove stanno gli occhi, da 0 (alto) a 1 (basso). Default 0.38: terzo alto, sotto il titolo
  lead?: number;        // "lead room": sposta il soggetto di lato per lasciare spazio dove guarda (0..0.3 della larghezza)
  roll?: number;        // inclinazione (dutch angle), radianti
};
export type CamShot = { p: THREE.Vector3; l: THREE.Vector3; fov: number; roll: number; dist: number };

const V = (v: THREE.Vector3 | [number, number, number]) => (Array.isArray(v) ? new THREE.Vector3(...v) : v.clone());

/** quanta parte del soggetto (dal basso, in frazione dell'altezza) deve stare nell'inquadratura e quanto deve occupare */
// w = quante "larghezze del soggetto" devono stare nella larghezza del quadro. In 9:16 è spesso la larghezza,
// non l'altezza, a decidere la distanza: senza questo i piani stretti escono tutti uguali o tagliano le spalle.
const SIZE: Record<ShotSize, { from: number; fill: number; w: number; label: string }> = {
  EWS: { from: 0, fill: 0.08, w: 1.25, label: "campo lunghissimo" },   // il personaggio è piccolissimo: conta il luogo
  WS: { from: 0, fill: 0.3, w: 1.25, label: "campo lungo" },           // persona intera piccola, si capisce dove siamo
  FS: { from: 0, fill: 0.62, w: 1.25, label: "figura intera" },        // dai piedi alla testa
  MLS: { from: 0.32, fill: 0.78, w: 1.8, label: "piano americano" },   // dalle ginocchia in su (braccia e un po' di ambiente)
  MS: { from: 0.5, fill: 0.82, w: 1.55, label: "piano medio" },        // dalla vita in su
  MCU: { from: 0.66, fill: 0.86, w: 1.3, label: "mezzo primo piano" }, // dal petto in su
  CU: { from: 0.8, fill: 0.92, w: 1.12, label: "primo piano" },        // testa e spalle
  ECU: { from: 0.88, fill: 1.6, w: 0, label: "primissimo piano" },     // solo occhi / dettaglio (la testa esce dal quadro di proposito)
};
const ELEV: Record<Angle, number> = { eye: 0, low: -0.32, worm: -0.75, high: 0.4, bird: 1.35, dutch: 0 };

/** Calcola l'inquadratura. Funziona con qualsiasi personaggio: servono solo piedi, altezza e larghezza. */
export function frame(s: Subject, spec: ShotSpec): CamShot {
  const fov = spec.fov ?? 50, aspect = spec.aspect ?? 9 / 16, ang = spec.angle ?? "eye";
  const H = s.height, Wd = s.width ?? H * 0.45, base = V(s.pos), eyeY = s.eye ?? H * 0.88;
  const sz = SIZE[spec.size];
  const span = H * (1 - sz.from) * 1.06;                 // parte da mostrare (con un filo di aria sopra la testa)
  let fh = span / sz.fill;                               // altezza del campo all'altezza del soggetto
  fh = Math.max(fh, (Wd * sz.w) / aspect);               // in verticale il limite vero è la LARGHEZZA
  if (spec.size === "ECU") fh = H * 0.38;
  let fov2 = fov, t = Math.tan(THREE.MathUtils.degToRad(fov / 2));
  let dist = fh / (2 * t);
  // la camera non deve mai entrare nel personaggio: se servirebbe stare troppo vicino, si resta a distanza e si stringe il fov
  const minD = Wd * 0.75 + 0.6;
  if (dist < minD) { dist = minD; fov2 = THREE.MathUtils.radToDeg(2 * Math.atan(fh / 2 / dist)); }
  const el = ELEV[ang];
  const yaw = (s.facing ?? 0) + (spec.side ?? 0);
  // punto guardato: gli occhi devono finire su eyeLine (0 = bordo alto). Centro schermo = 0.5
  const eyeLine = spec.eyeLine ?? (spec.size === "EWS" || spec.size === "WS" ? 0.5 : spec.size === "CU" ? 0.44 : spec.size === "ECU" ? 0.5 : 0.38);
  const lookY = eyeY - (0.5 - eyeLine) * fh * Math.cos(el);
  const look = base.clone().add(new THREE.Vector3(0, spec.size === "EWS" || spec.size === "WS" || spec.size === "FS" ? H * 0.5 : lookY, 0));
  const dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(el), Math.sin(el), Math.cos(yaw) * Math.cos(el));
  const p = look.clone().addScaledVector(dir, dist);
  if (spec.lead) { const right = new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw)); look.addScaledVector(right, -spec.lead * fh * aspect); }
  if (p.y < 0.3) p.y = 0.3;                              // mai sotto terra
  return { p, l: look, fov: fov2, roll: spec.roll ?? (ang === "dutch" ? 0.22 : 0), dist };
}

/** Due personaggi nella stessa inquadratura (two shot). La camera sta dalla parte `side` della linea dei 180°.
 *  In 9:16 due persone affiancate non entrano: la camera si mette DI SBIECO (skew, default 0.4 rad) così uno è un po'
 *  più vicino dell'altro e si sovrappongono in profondità. Più vicini sono i personaggi (1,5-3 m), meglio è. */
export function twoShot(a: Subject, b: Subject, side = 1, fov = 50, aspect = 9 / 16, skew = 0.4): CamShot {
  const A = V(a.pos), B = V(b.pos), mid = A.clone().add(B).multiplyScalar(0.5);
  const ab = B.clone().sub(A).setY(0); const L = ab.length();
  const n0 = new THREE.Vector3(-ab.z, 0, ab.x).normalize().multiplyScalar(side); // perpendicolare alla linea dei due
  const n = n0.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), skew * side);
  const wSeen = L * Math.abs(Math.cos(skew)) + Math.max(a.width ?? 1, b.width ?? 1) * 1.3;
  const H = Math.max(a.height, b.height);
  const fh = Math.max(H * 1.3, (wSeen * 1.1) / aspect);
  const dist = fh / (2 * Math.tan(THREE.MathUtils.degToRad(fov / 2)));
  const l = mid.clone().add(new THREE.Vector3(0, H * 0.6, 0));
  return { p: l.clone().addScaledVector(n, dist).add(new THREE.Vector3(0, H * 0.08, 0)), l, fov, roll: 0, dist };
}

/** Over the shoulder (dialogo): camera dietro la spalla di chi ascolta (A), guarda chi parla (B). Stesso side per tutto il dialogo = regola dei 180° */
export function overShoulder(listener: Subject, speaker: Subject, side = 1, fov = 50): CamShot {
  const A = V(listener.pos), B = V(speaker.pos); const ab = B.clone().sub(A).setY(0).normalize();
  const right = new THREE.Vector3(ab.z, 0, -ab.x).multiplyScalar(side);
  const p = A.clone().addScaledVector(ab, -1.9 * (listener.width ?? 1)).addScaledVector(right, 1.25 * (listener.width ?? 1)).add(new THREE.Vector3(0, listener.height * 0.92, 0));
  const l = B.clone().add(new THREE.Vector3(0, speaker.height * 0.82, 0));
  return { p, l, fov, roll: 0, dist: p.distanceTo(l) };
}

/** Soggettiva (POV): dagli occhi del personaggio verso un punto */
export function pov(s: Subject, target: THREE.Vector3 | [number, number, number], fov = 62): CamShot {
  const p = V(s.pos).add(new THREE.Vector3(0, s.eye ?? s.height * 0.88, 0)); const l = V(target);
  return { p, l, fov, roll: 0, dist: p.distanceTo(l) };
}

// ---------- controlli di qualità

const isVisible = (o: THREE.Object3D | null): boolean => { for (let x = o; x; x = x.parent) if (!x.visible) return false; return true; };

/** Quanto è coperto il soggetto (0 = libero, 1 = tutto coperto): raggi dalla camera a più punti del corpo */
export function occlusion(scene: THREE.Object3D, cam: CamShot, s: Subject, ignore: THREE.Object3D[] = []): number {
  const base = V(s.pos), H = s.height, W = s.width ?? H * 0.45;
  // punti di controllo: 4 altezze x 3 posizioni (centro e i due fianchi visti dalla camera)
  const side = new THREE.Vector3().subVectors(cam.p, base).setY(0).normalize(); const r = new THREE.Vector3(side.z, 0, -side.x);
  const pts: THREE.Vector3[] = [];
  for (const k of [0.92, 0.75, 0.55, 0.3]) for (const x of [0, -0.45, 0.45]) pts.push(base.clone().add(new THREE.Vector3(0, H * k, 0)).addScaledVector(r, W * x));
  const rc = new THREE.Raycaster(); let hit = 0;
  const ign = new Set<THREE.Object3D>(); ignore.forEach((o) => o.traverse((x) => ign.add(x)));
  for (const q of pts) {
    const d = q.clone().sub(cam.p); const L = d.length(); rc.set(cam.p, d.normalize()); rc.far = L - 0.3;
    const ok = (h: THREE.Intersection) => !ign.has(h.object) && (h.object as THREE.Mesh).isMesh && isVisible(h.object) && !((h.object as THREE.Mesh).material as THREE.Material).transparent;
    let blocked = !!rc.intersectObject(scene, true).find(ok);
    // anche al contrario (dal soggetto alla camera): così si scopre una camera finita DENTRO un muro o una casa
    if (!blocked) { rc.set(q, cam.p.clone().sub(q).normalize()); rc.far = L - 0.3; blocked = !!rc.intersectObject(scene, true).find(ok); }
    if (blocked) hit++;
  }
  return hit / pts.length;
}

/** Se qualcosa copre il soggetto o la camera è dentro un muro: gira attorno al soggetto (a passi di 12°) e poi si avvicina finché è libera */
export function clearShot(scene: THREE.Object3D, s: Subject, spec: ShotSpec, ignore: THREE.Object3D[] = []): CamShot {
  let best = frame(s, spec), bestOcc = occlusion(scene, best, s, ignore);
  if (bestOcc === 0) return best;
  for (let k = 1; k <= 12 && bestOcc > 0; k++) for (const sg of [1, -1]) {
    const c = frame(s, { ...spec, side: (spec.side ?? 0) + sg * k * 0.21 }); const o = occlusion(scene, c, s, ignore);
    if (o < bestOcc) { best = c; bestOcc = o; if (o === 0) return best; }
  }
  // ultima risorsa: piano più stretto (camera più vicina)
  const order: ShotSize[] = ["EWS", "WS", "FS", "MLS", "MS", "MCU", "CU"]; const i = order.indexOf(spec.size);
  if (i >= 0 && i < order.length - 1) return clearShot(scene, s, { ...spec, size: order[i + 1] }, ignore);
  return best;
}

/** Sceglie UNA volta per scena da che lato della linea dei 180° stare in un dialogo (il lato dove la camera è libera),
 *  poi si usa lo stesso side per twoShot e overShoulder di tutta la scena. */
export function bestSide(scene: THREE.Object3D, a: Subject, b: Subject, ignore: THREE.Object3D[] = []): 1 | -1 {
  const score = (sd: 1 | -1) => { const c = twoShot(a, b, sd); return occlusion(scene, c, a, ignore) + occlusion(scene, c, b, ignore); };
  return score(1) <= score(-1) ? 1 : -1;
}

// ---------- movimenti (tutti funzioni pure del tempo: vanno bene per il render fotogramma per fotogramma)

export const ease = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
export const easeOut = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
/** passa da un'inquadratura all'altra in modo morbido (dolly/carrello) */
export function blend(a: CamShot, b: CamShot, k: number): CamShot {
  const e = ease(k); return { p: a.p.clone().lerp(b.p, e), l: a.l.clone().lerp(b.l, e), fov: a.fov + (b.fov - a.fov) * e, roll: a.roll + (b.roll - a.roll) * e, dist: a.dist + (b.dist - a.dist) * e };
}
/** push in lento (tensione) o pull out (rivelazione): k da 0 a 1, amount = quanto avvicinarsi (0.25 = 25%) */
export function push(c: CamShot, k: number, amount = 0.2): CamShot { const p = c.l.clone().lerp(c.p, 1 - amount * ease(k)); return { ...c, p }; }
/** orbita attorno al punto guardato */
export function orbit(c: CamShot, angle: number): CamShot {
  const o = c.p.clone().sub(c.l); const r = Math.hypot(o.x, o.z), a = Math.atan2(o.x, o.z) + angle;
  return { ...c, p: new THREE.Vector3(c.l.x + Math.sin(a) * r, c.p.y, c.l.z + Math.cos(a) * r) };
}
/** gru: la camera sale (o scende) e guarda giù */
export function crane(c: CamShot, k: number, rise: number, back = 0): CamShot { const e = ease(k); const dir = c.p.clone().sub(c.l).setY(0).normalize(); return { ...c, p: c.p.clone().add(new THREE.Vector3(0, rise * e, 0)).addScaledVector(dir, back * e) }; }
/** dolly zoom (effetto Vertigo): la camera arretra mentre il fov stringe, il soggetto resta grande uguale */
export function dollyZoom(c: CamShot, k: number, factor = 3): CamShot {
  const e = ease(k); const d = c.dist * (1 + (factor - 1) * e); const fh = 2 * c.dist * Math.tan(THREE.MathUtils.degToRad(c.fov / 2));
  const dir = c.p.clone().sub(c.l).normalize(); return { ...c, p: c.l.clone().addScaledVector(dir, d), fov: THREE.MathUtils.radToDeg(2 * Math.atan(fh / 2 / d)), dist: d };
}
/** crash zoom: fov che stringe in pochi fotogrammi (f = fotogrammi dall'inizio) */
export function crashZoom(c: CamShot, f: number, frames = 5, toFov = 14): CamShot { const k = easeOut(f / frames); return { ...c, fov: c.fov + (toFov - c.fov) * k }; }
/** camera a mano / tremolio: amp in metri, decade nel tempo se decay > 0 */
export function shake(c: CamShot, t: number, amp: number, decay = 0, seed = 1): CamShot {
  const n = (x: number) => Math.sin(x * 37.1 + seed) * 0.5 + Math.sin(x * 23.7 + seed * 2.1) * 0.3 + Math.sin(x * 61.3 + seed * 3.7) * 0.2;
  const a = amp * (decay ? Math.exp(-t * decay) : 1);
  return { ...c, p: c.p.clone().add(new THREE.Vector3(n(t) * a, n(t + 3) * a, n(t + 7) * a * 0.5)), roll: c.roll + n(t + 11) * a * 0.04 };
}
/** applica alla camera Three.js */
export function apply(cam: THREE.PerspectiveCamera, c: CamShot) {
  cam.position.copy(c.p); cam.fov = c.fov; cam.up.set(0, 1, 0); cam.lookAt(c.l); if (c.roll) cam.rotateZ(c.roll); cam.updateProjectionMatrix();
}
export const SIZE_LABEL = Object.fromEntries(Object.entries(SIZE).map(([k, v]) => [k, v.label])) as Record<ShotSize, string>;

// "Tempo del mondo" per effetti di tempo (skill regia-video). Funziona in 3D e in 2D: qualsiasi cosa animata
// con una funzione del tempo può essere fermata, rallentata o riavvolta passando tau(u) al posto di u.
// REGOLA: la camera, i titoli e i sottotitoli usano il tempo VERO (u); solo il mondo usa tau.
// Così durante un freeze frame la camera può girare attorno alla scena ferma (effetto "bullet time").

export type Speed = (u: number) => number; // velocità del tempo del mondo (1 = normale, 0 = fermo, -1 = indietro)

/** integrale della velocità: tau(u) = ∫ v(x) dx da 0 a u (60 passi al secondo, deterministico) */
export function integrate(v: Speed, u: number): number {
  if (u <= 0) return u * v(0);
  const n = Math.max(1, Math.ceil(u * 60)); let s = 0;
  for (let i = 0; i < n; i++) s += v(((i + 0.5) / n) * u) * (u / n);
  return s;
}

const smooth = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

/** FREEZE FRAME: il mondo si ferma all'istante `at` per `hold` secondi, poi riparte */
export const freeze = (at: number, hold: number): Speed => (u) => (u >= at && u < at + hold ? 0 : 1);

/** SLOW MOTION: dal momento `a` al momento `b` il mondo va a velocità `k` (0.25 = 4 volte più lento) */
export const slowmo = (a: number, b: number, k = 0.25, ramp = 0.15): Speed => (u) => {
  const inn = smooth((u - a) / ramp), out = smooth((u - b) / ramp); const m = inn * (1 - out);
  return 1 + (k - 1) * m;
};

/** SPEED RAMP: veloce -> lentissimo nel momento clou -> veloce (tipico dei video d'azione e dei salti) */
export const speedRamp = (center: number, width = 0.8, fast = 2.2, slow = 0.08): Speed => (u) => {
  const d = Math.abs(u - center) / width; return d >= 1 ? fast : slow + (fast - slow) * smooth(d);
};

/** HIT STOP: al colpo il mondo si blocca per pochi fotogrammi (3-6 a 30 fps), dà peso all'impatto */
export const hitStop = (hits: number[], frames = 4, fps = 30): Speed => (u) => (hits.some((h) => u >= h && u < h + frames / fps) ? 0 : 1);

/** REWIND: dal momento `a` per `dur` secondi il mondo torna indietro di `back` secondi */
export const rewind = (a: number, dur: number, back: number): Speed => (u) => (u >= a && u < a + dur ? -back / dur : 1);

/** combina più effetti di tempo (le velocità si moltiplicano) */
export const combine = (...vs: Speed[]): Speed => (u) => vs.reduce((m, v) => m * v(u), 1);

/** ESEMPIO
 *  const v = combine(freeze(3.2, 1.5), hitStop([6.1, 6.9]));
 *  const tau = integrate(v, u);          // u = secondi del video
 *  esplosione.set(tau); personaggio.walk(tau); // il mondo usa tau
 *  camera = orbit(shot, (u - 3.2) * 0.4);      // la camera usa u: gira mentre tutto è fermo
 */

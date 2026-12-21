// Post-processing della vetrina effetti (Vetrina01): un solo passaggio con tutti gli effetti "da montaggio"
// (sfocatura direzionale e radiale, aberrazione cromatica, onda d'urto, negativo, colore, VHS, glitch, iride)
// + un passaggio di render che sa fare lo split screen (due camere, metà sopra e metà sotto).
import * as THREE from "three";
import { Pass, FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";

export type FxState = {
  dir: [number, number];   // sfocatura direzionale (uv): motion blur / whip pan
  zoom: number;            // sfocatura radiale (crash zoom, velocità)
  zc: [number, number];    // centro della sfocatura radiale (uv)
  ca: number;              // aberrazione cromatica (pixel)
  rip: [number, number, number, number]; // onda: cx, cy (uv), raggio (frazione dell'altezza), forza
  inv: number;             // negativo (impact frame)
  sat: number; con: number; bri: number; tint: [number, number, number];
  sepia: number; grain: number; vig: number; flicker: number;
  vhs: number; glitch: number;
  iris: [number, number, number]; // cx, cy (uv), raggio (frazione dell'altezza); raggio < 0 = spento
  t: number;
};
export const fxDefault = (): FxState => ({ dir: [0, 0], zoom: 0, zc: [0.5, 0.5], ca: 0, rip: [0.5, 0.5, 0, 0], inv: 0, sat: 1, con: 1, bri: 1, tint: [1, 1, 1], sepia: 0, grain: 0, vig: 0.18, flicker: 0, vhs: 0, glitch: 0, iris: [0.5, 0.5, -1], t: 0 });

const FRAG = /* glsl */ `
uniform sampler2D tDiffuse; uniform vec2 uRes;
uniform vec2 uDir; uniform float uZoom; uniform vec2 uZC; uniform float uCA; uniform vec4 uRip; uniform float uInv;
uniform float uSat; uniform float uCon; uniform float uBri; uniform vec3 uTint; uniform float uSepia; uniform float uGrain; uniform float uVig; uniform float uFlicker;
uniform float uVHS; uniform float uGlitch; uniform vec3 uIris; uniform float uT;
varying vec2 vUv;
float h1(float n){ return fract(sin(n*91.345)*47453.5453); }
float h2(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
vec3 samp(vec2 uv){
  vec3 c = vec3(0.0); float w = 0.0;
  // sfocatura direzionale + radiale insieme (16 campioni)
  for (int i = 0; i < 16; i++) {
    float k = (float(i) / 15.0) - 0.5;
    vec2 o = uDir * k + (uv - uZC) * uZoom * k;
    float wk = 1.0 - abs(k) * 0.8;
    c += texture2D(tDiffuse, clamp(uv + o, 0.001, 0.999)).rgb * wk; w += wk;
  }
  return c / w;
}
void main(){
  vec2 uv = vUv; float asp = uRes.x / uRes.y;
  // onda d'urto: anello che spinge i pixel verso l'esterno
  if (uRip.w > 0.0) {
    vec2 d = uv - uRip.xy; d.x *= asp; float r = length(d);
    float x = (r - uRip.z) / 0.045;
    float s = exp(-x * x) * uRip.w;
    uv -= normalize(d + 1e-5) * vec2(1.0 / asp, 1.0) * s * 0.035;
  }
  // VHS: righe che scorrono e tremolio orizzontale
  if (uVHS > 0.0) {
    float band = step(0.94, fract(uv.y * 3.0 - uT * 1.7));
    uv.x += (h1(floor(uv.y * 240.0) + floor(uT * 30.0)) - 0.5) * 0.006 * uVHS + band * 0.02 * uVHS;
  }
  // glitch: blocchi spostati
  if (uGlitch > 0.0) {
    float bl = floor(uv.y * 18.0); float r = h1(bl + floor(uT * 15.0) * 7.0);
    if (r > 1.0 - 0.35 * uGlitch) uv.x += (h1(bl * 3.1 + floor(uT * 15.0)) - 0.5) * 0.25 * uGlitch;
    vec2 bb = floor(uv * vec2(9.0, 16.0)); if (h2(bb + floor(uT * 12.0)) > 1.0 - 0.06 * uGlitch) uv = fract(uv + vec2(0.13, 0.07));
  }
  float ca = (uCA + uGlitch * 14.0 + uVHS * 4.0) / uRes.x;
  vec3 col;
  if (ca > 0.0) { col = vec3(samp(uv + vec2(ca, 0.0)).r, samp(uv).g, samp(uv - vec2(ca, 0.0)).b); }
  else col = samp(uv);
  // colore
  col *= uTint * uBri;
  float l = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(l), col, uSat);
  col = (col - 0.5) * uCon + 0.5;
  if (uSepia > 0.0) col = mix(col, vec3(l * 1.07, l * 0.88, l * 0.66) * 1.05, uSepia);
  if (uVHS > 0.0) { col.r += 0.04 * uVHS; col.b += 0.03 * uVHS; col *= 1.0 - 0.10 * uVHS * step(0.5, fract(gl_FragCoord.y * 0.5)); }
  if (uGlitch > 0.0 && h1(floor(uT * 20.0)) > 0.7) col = mix(col, col.gbr, 0.5 * uGlitch);
  col = mix(col, 1.0 - col, uInv);
  // grana, tremolio, vignetta
  col += (h2(uv * uRes + uT * 60.0) - 0.5) * uGrain;
  col *= 1.0 - uFlicker * h1(floor(uT * 24.0)) * 0.25;
  vec2 vc = vUv - 0.5; col *= 1.0 - uVig * dot(vc * vec2(1.4, 1.0), vc * vec2(1.4, 1.0)) * 2.2;
  if (uSepia > 0.0) { float sc = step(0.997, h2(vec2(floor(vUv.x * 300.0), floor(uT * 24.0)))); col = mix(col, vec3(0.9, 0.85, 0.7), sc * 0.6); }
  // iride (chiusura a cerchio dei cartoni): nero fuori dal cerchio, bordo netto
  if (uIris.z >= 0.0) { vec2 d = vUv - uIris.xy; d.x *= asp; if (length(d) > uIris.z) col = vec3(0.0); }
  gl_FragColor = vec4(max(col, 0.0), 1.0);
}`;

export class FxPass extends Pass {
  q: FullScreenQuad; m: THREE.ShaderMaterial;
  constructor(w: number, h: number) {
    super();
    this.m = new THREE.ShaderMaterial({
      uniforms: {
        tDiffuse: { value: null }, uRes: { value: new THREE.Vector2(w, h) }, uDir: { value: new THREE.Vector2() }, uZoom: { value: 0 }, uZC: { value: new THREE.Vector2(0.5, 0.5) },
        uCA: { value: 0 }, uRip: { value: new THREE.Vector4() }, uInv: { value: 0 }, uSat: { value: 1 }, uCon: { value: 1 }, uBri: { value: 1 }, uTint: { value: new THREE.Vector3(1, 1, 1) },
        uSepia: { value: 0 }, uGrain: { value: 0 }, uVig: { value: 0 }, uFlicker: { value: 0 }, uVHS: { value: 0 }, uGlitch: { value: 0 }, uIris: { value: new THREE.Vector3(0.5, 0.5, -1) }, uT: { value: 0 },
      },
      vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
      fragmentShader: FRAG, depthTest: false, depthWrite: false,
    });
    this.q = new FullScreenQuad(this.m);
  }
  set(s: FxState) {
    const u = this.m.uniforms;
    u.uDir.value.set(...s.dir); u.uZoom.value = s.zoom; u.uZC.value.set(...s.zc); u.uCA.value = s.ca; u.uRip.value.set(...s.rip); u.uInv.value = s.inv;
    u.uSat.value = s.sat; u.uCon.value = s.con; u.uBri.value = s.bri; u.uTint.value.set(...s.tint); u.uSepia.value = s.sepia; u.uGrain.value = s.grain; u.uVig.value = s.vig;
    u.uFlicker.value = s.flicker; u.uVHS.value = s.vhs; u.uGlitch.value = s.glitch; u.uIris.value.set(...s.iris); u.uT.value = s.t;
  }
  render(renderer: THREE.WebGLRenderer, writeBuffer: THREE.WebGLRenderTarget, readBuffer: THREE.WebGLRenderTarget) {
    this.m.uniforms.tDiffuse.value = readBuffer.texture;
    renderer.setRenderTarget(this.renderToScreen ? null : writeBuffer);
    this.q.render(renderer);
  }
}

/** render della scena: una camera a tutto schermo, oppure due (split screen: A sopra, B sotto) */
export class SceneRender extends Pass {
  split = false; camA: THREE.PerspectiveCamera; camB: THREE.PerspectiveCamera;
  constructor(public scene: THREE.Scene, public cam: THREE.Camera) {
    super(); this.needsSwap = false;
    this.camA = new THREE.PerspectiveCamera(50, 1080 / 960, 0.2, 1500); this.camB = new THREE.PerspectiveCamera(50, 1080 / 960, 0.2, 1500);
  }
  render(renderer: THREE.WebGLRenderer, _w: THREE.WebGLRenderTarget, readBuffer: THREE.WebGLRenderTarget) {
    const W = readBuffer.width, H = readBuffer.height;
    readBuffer.viewport.set(0, 0, W, H); readBuffer.scissor.set(0, 0, W, H); readBuffer.scissorTest = false;
    renderer.setRenderTarget(readBuffer); renderer.clear();
    if (!this.split) { renderer.render(this.scene, this.cam); return; }
    const half = Math.floor(H / 2), gap = 6;
    for (const [c, y, hh] of [[this.camA, half + gap, H - half - gap], [this.camB, 0, half - gap]] as const) {
      readBuffer.viewport.set(0, y, W, hh); readBuffer.scissor.set(0, y, W, hh); readBuffer.scissorTest = true;
      renderer.setRenderTarget(readBuffer); renderer.render(this.scene, c);
    }
    readBuffer.viewport.set(0, 0, W, H); readBuffer.scissor.set(0, 0, W, H); readBuffer.scissorTest = false;
  }
}

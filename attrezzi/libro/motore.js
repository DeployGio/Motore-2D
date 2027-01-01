// Grafica "Fumetto" veloce: three.js, contorni neri disegnati dove cambia il pezzo, colore che arriva a matita
import * as T from 'three'; export {T};
const QP=new URLSearchParams(location.search); export const W=+(QP.get('w')||1080),H=+(QP.get('h')||1920),SS=+(QP.get('ss')||1);   // storie in orizzontale: ORIZ=1 node rendi.mjs ...
export const r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true}); r.setPixelRatio(1); r.setSize(W,H); r.shadowMap.enabled=true; r.shadowMap.type=T.PCFSoftShadowMap; document.body.append(r.domElement);
export const s=new T.Scene(), cam=new T.PerspectiveCamera(38,W/H,.5,80);
export const stile={vero:0};   // vero=1: luci e ombre piu' morbide e profonde (mondi in 3D)
const RT=(f=T.LinearFilter,o={})=>new T.WebGLRenderTarget(W*SS,H*SS,{minFilter:f,magFilter:f,...o}), A=RT(T.LinearFilter,{samples:4,type:T.HalfFloatType,depthTexture:new T.DepthTexture(W*SS,H*SS,T.FloatType)}), I=RT(T.NearestFilter);
const q=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{a:{value:A.texture},i:{value:I.texture},p:{value:new T.Vector2(1/W,1/H)},g:{value:4.3},z:{value:A.depthTexture},ao:{value:0},nf:{value:new T.Vector2(.5,80)},fo:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
fragmentShader:`uniform sampler2D a,i,z;uniform vec2 p,nf;uniform float g,ao,fo;float L(vec2 q){float d=texture2D(z,q).r;return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}varying vec2 u;void main(){vec3 c=texture2D(a,u).rgb,o=texture2D(i,u).rgb;float n=0.,t=0.;
for(int k=0;k<20;k++){float w=float(k)*2.39996,d=g*sqrt((float(k)+.5)/20.);vec3 e=texture2D(i,u+vec2(cos(w),sin(w))*d*p).rgb;vec3 f=abs(e-o);n+=step(.004,max(f.r,max(f.g,f.b)));}
if(ao>0.){float d=L(u),h=0.,R=fo*.42/d*960.;for(int k=0;k<12;k++){float w=float(k)*2.39996+1.3*fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5),q=sqrt((float(k)+.5)/12.)*min(R,150.);vec2 v=vec2(cos(w),sin(w))*q*p;float e=2.*d-L(u+v)-L(u-v);e=max(e*.75,min(d-L(u+v),d-L(u-v)));h+=smoothstep(.02,.16,e)*(1.-smoothstep(.45,1.1,e));}c*=1.-ao*smoothstep(.12,.95,h/12.)*vec3(.85,.95,.7);}
float l=smoothstep(.02,.30,n/20.);c=mix(c,vec3(.012,.010,.018),l);gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}`})), qs=new T.Scene(), qc=new T.Camera(); q.frustumCulled=false; qs.add(q);
let nid=0; export const nuovoId=()=>{nid++;return new T.MeshBasicMaterial({color:new T.Color().setRGB((nid*37%61+1)/63,(nid*17%59+1)/63,(nid*29%53+1)/63,T.LinearSRGBColorSpace),side:T.DoubleSide})};
const idSf=new T.MeshBasicMaterial({color:0});
export const rendi=()=>{s.updateMatrixWorld(); cam.updateMatrixWorld(); r.shadowMap.autoUpdate=true; r.setRenderTarget(A); r.render(s,cam); const L=[]; r.shadowMap.autoUpdate=false; s.traverse(o=>{if(o.isMesh){L.push([o,o.material]); o.material=o.userData.id||idSf}}); const b=s.background; s.background=null; r.setRenderTarget(I); r.setClearColor(0,1); r.clear(); r.render(s,cam); s.background=b; for(const [o,m] of L)o.material=m; q.material.uniforms.ao.value=stile.vero?.5:0; q.material.uniforms.fo.value=1/Math.tan(cam.fov*Math.PI/360); r.setRenderTarget(null); r.render(qs,qc)};
// zona = gruppo di pezzi colorati insieme: k 0..1, direzione della matita, estremi
export const zona=(a,lo,hi,rad)=>({k:{value:1},tr:{value:0},d:{value:new T.Vector3(Math.cos(a),Math.sin(a),0)},e:{value:new T.Vector2(lo,hi)},inv:{value:new T.Matrix4()},rad});
const PIENA=zona(0,0,1,1);
export const mat=(c,z=PIENA)=>{const m=stile.vero?new T.MeshStandardMaterial({color:c,roughness:.5,metalness:0}):new T.MeshLambertMaterial({color:c}); m.onBeforeCompile=h=>{h.uniforms.zk=z.k;h.uniforms.zt=z.tr;h.uniforms.zd=z.d;h.uniforms.ze=z.e;h.uniforms.zi=z.inv;
 h.vertexShader=h.vertexShader.replace('void main() {','uniform mat4 zi;varying vec3 vQ;void main(){vQ=(zi*modelMatrix*vec4(position,1.)).xyz;');
 h.fragmentShader=h.fragmentShader.replace('void main() {',`uniform float zk,zt;uniform vec3 zd;uniform vec2 ze;varying vec3 vQ;float hs(float x){return fract(sin(x*127.1)*43758.5);}float ns(float x){float i=floor(x);return mix(hs(i),hs(i+1.),smoothstep(0.,1.,fract(x)));}
 void main(){`).replace('#include <color_fragment>',`#include <color_fragment>
 if(zk<1.||zt>0.){float a=dot(vQ.xy,zd.xy),c=dot(vQ.xy,vec2(-zd.y,zd.x));if(zd.z>.5){a=length(vQ.xz)+.35*vQ.y;c=6.*atan(vQ.z,vQ.x);}float fr=mix(ze.x-.35,ze.y+.35,zk)+.22*(abs(fract(c*1.7)*2.-1.)-.5)+.08*ns(c*23.);
 float m=zk>=1.?1.:smoothstep(-.02,.02,fr-a);float st=ns(a*26.+c*5.+3.*ns(c*2.3))*.6+.4*ns(a*61.+c*9.);vec3 w=vec3(1.,.995,.98);vec3 cr=mix(diffuseColor.rgb,w,.42*smoothstep(.45,.95,st)*zt);diffuseColor.rgb=mix(w,cr,m);}`)}; m.customProgramCacheKey=()=>'z'; return m};
export const pezzo=(g,m,p,x=0,y=0,z=0,id=null,om=true)=>{const o=new T.Mesh(g,m); o.position.set(x,y,z); o.userData.id=id||nuovoId(); o.castShadow=om; o.receiveShadow=true; p.add(o); return o};
const SF=new T.SphereGeometry(1,40,28); export const palla=(rx,ry,rz,m,p,x,y,z,id,om)=>{const o=pezzo(SF,m,p,x,y,z,id,om); o.scale.set(rx,ry,rz); return o};
export const tubo=(P,rad,m,p,id,om=true,seg=40)=>pezzo(new T.TubeGeometry(new T.CatmullRomCurve3(P.map(v=>new T.Vector3(...v))),seg,rad,12),m,p,0,0,0,id,om);
export const gruppo=(p,x=0,y=0,z=0)=>{const g=new T.Group(); g.position.set(x,y,z); p.add(g); return g};
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),u=(t,a,b)=>cl((t-a)/(b-a)),su=(t,a,b)=>{const x=u(t,a,b);return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
export const molla=(t,a,d=.5)=>{const x=(t-a)/d; return x<=0?0:x>=3?1:1-Math.exp(-4.2*x)*Math.cos(9*x)};   // 0 -> 1 con rimbalzo
export const batti=(t,f=0)=>{const x=(t*.37+f)%1; return x<.035?Math.max(.08,Math.abs(x-.0175)/.0175):1};

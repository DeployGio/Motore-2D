// Il set: tavolo, blocco da disegno con gli anelli, matite. Le pagine girano verso l'alto.
import {T,s,cam,mat,pezzo,palla,tubo,gruppo,nuovoId,u,su,mix} from './motore.js';
export const PW=4.9,PH=5.9;
s.background=new T.Color('#FFE2A0');
s.add(new T.HemisphereLight('#FFFFFF','#FFE9D0',2.05)); const sole=new T.DirectionalLight('#FFF6E6',1.55); sole.position.set(-5,11,11); sole.target.position.set(0,1.5,0); s.add(sole,sole.target); sole.castShadow=true; sole.shadow.mapSize.set(2048,2048); Object.assign(sole.shadow.camera,{left:-7,right:7,top:8,bottom:-6,near:1,far:32}); sole.shadow.radius=5; sole.shadow.bias=-.0006; sole.shadow.normalBias=.03;
const mu=nuovoId(); { const m=pezzo(new T.PlaneGeometry(40,24),mat('#FFD98A'),s,0,8,-6,mu,false); for(let i=-4;i<5;i++)for(let j=0;j<7;j++){const d=pezzo(new T.CircleGeometry(.42,40),mat('#FFE8B4'),s,i*1.9+(j%2)*.95,j*1.5+.4,-5.97,mu,false)} }
pezzo(new T.BoxGeometry(40,1,14),mat('#62C9C4'),s,0,-.5,1.5,null,false);
export const libro=gruppo(s,0,.12,-.9); libro.rotation.x=-.2;
pezzo(new T.BoxGeometry(PW+.5,PH+.45,.22),mat('#FF5A6A'),libro,0,PH/2,-.2);
const fg=nuovoId(); for(let i=0;i<3;i++)pezzo(new T.BoxGeometry(PW,PH,.03),mat('#FFFFFF'),libro,0,PH/2,-.075+.02*i,fg,false);
export const sotto=gruppo(libro,0,0,.0); pezzo(new T.PlaneGeometry(PW,PH),mat('#FFFFFF'),sotto,0,PH/2,0,null,false);
export const pagina=gruppo(libro,0,PH,.03); const gp=new T.PlaneGeometry(PW,PH,1,24); gp.translate(0,-PH/2,0); const pg=pezzo(gp,Object.assign(mat('#FFFFFF'),{side:T.DoubleSide}),pagina,0,0,0,null,false); const base=gp.attributes.position.array.slice();
export const gira=k=>{ // la pagina si arriccia e passa sopra gli anelli
  const a=gp.attributes.position; for(let i=0;i<a.count;i++){const y=-base[i*3+1],c=2.2*Math.sin(Math.PI*k)/PH; let z=0,yy=0; const n=8; for(let j=0;j<n;j++){const q=(j+.5)/n*y,an=Math.PI*.97*k-c*q*.55; yy-=Math.cos(an)*y/n; z+=Math.sin(an)*y/n} a.setXYZ(i,base[i*3],yy,z)} a.needsUpdate=true; gp.computeVertexNormals(); pg.visible=k<.995};
const an=nuovoId(); for(let i=0;i<11;i++){const o=pezzo(new T.TorusGeometry(.2,.05,10,24),mat('#D9DEE8'),libro,-2.1+.42*i,PH+.02,.0,an); o.rotation.y=Math.PI/2}
export const matita=(c)=>{const g=gruppo(s),m=mat(c),k=gruppo(g); pezzo(new T.ConeGeometry(.1,.26,20),m,k,0,-.13,0).rotation.x=Math.PI; const a=pezzo(new T.CylinderGeometry(.27,.1,.42,24),mat('#FFE0B0'),k,0,.21,0); pezzo(new T.CylinderGeometry(.27,.27,2.2,24),m,k,0,1.52,0); pezzo(new T.CylinderGeometry(.285,.285,.22,24),mat('#D9DEE8'),k,0,2.7,0); pezzo(new T.SphereGeometry(.27,24,16),mat('#FF9CB8'),k,0,2.85,0); k.position.y=.26; return g};
// matite colorate sul tavolo
['#FF5A6A','#3FA9F5','#FFC928','#B07CFF'].forEach((c,i)=>{const m=matita(c); m.position.set([-2.5,-2.7,2.55,2.9][i],.22,[.75,1.5,.8,1.55][i]); m.rotation.set(0,[1.35,1.2,-1.3,-1.1][i],0); m.children[0].rotation.x=-Math.PI/2; m.children[0].position.set(0,0,1); m.scale.setScalar(.8)});
export const punto=(p,c)=>{const g=gruppo(p),m=mat(c),id=nuovoId(); tubo([[-.72,.95,0],[-.62,1.5,0],[0,1.82,0],[.66,1.5,0],[.62,.95,0],[.12,.45,0],[0,-.1,0]],.24,m,g,id); for(const q of [[-.72,.95],[0,-.1]])palla(.24,.24,.24,m,g,q[0],q[1],0,id); palla(.3,.3,.3,m,g,0,-.82,0); g.m=m; return g};
const TC=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']; export const COL=TC;
const cor=Array.from({length:70},(_,i)=>{const o=(i%2?palla(.09,.09,.09,mat(TC[i%6]),s,0,0,0,null,false):pezzo(new T.BoxGeometry(.17,.17,.05),mat(TC[i%6]),s,0,0,0,null,false)); const f=x=>{const v=Math.sin(i*12.9+x*78.2)*43758.5;return v-Math.floor(v)}; o.v=[(f(1)-.5)*7,4+5*f(2),1+3.2*f(3),f(4)*6]; return o});
export const scoppio=(t,L)=>{let e=null; for(const q of L)if(t>=q[0])e=q; const x=e?t-e[0]:9; cor.forEach((o,i)=>{const [vx,vy,vz,f]=o.v; o.visible=x<2.4; if(!o.visible)return; o.position.set(e[1]+vx*(.18+x*.8),e[2]+vy*x-4.6*x*x,e[3]+vz*x); if(o.position.y<.1)o.visible=false; o.rotation.set(f+x*7,f+x*5,0); const k=1-u(x,1.7,2.4); o.scale.setScalar((i%2?.09:1)*Math.max(.01,k))})};
export const guarda=(p,m,f=38)=>{cam.position.set(...p); cam.fov=f; cam.updateProjectionMatrix(); cam.lookAt(...m)};

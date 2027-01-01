import {T,s,rendi,cl,u,su,mix,molla,batti,gruppo} from '../motore.js'; import {libro,pagina,sotto,gira,matita,punto,scoppio,guarda,COL,PH} from '../libro.js'; import {Viso,Tartaruga,Elefantino} from '../animali.js';
const V=await (await fetch('storie/tartaruga-voci.json')).json(), P={}, F={}, A={}, WD={}; for(const v of V){F[v.k]=v.fine; A[v.k]=v.amp; WD[v.k]=v.w.map(x=>x[0])}
const dopo=(k,p,pausa)=>P[k]=P[p]+F[p]+pausa; P.a1=.2; dopo('a2','a1',.2); dopo('b1','a2',.35); dopo('b2','b1',.35); dopo('c1','b2',.75); dopo('c2','c1',.4); dopo('d1','c2',1.05);
const LINB=P.b1-.05,COB=[P.b1+.45,P.b1+F.b1+.3],LING=P.c1-.05,COG=[P.c1+.45,P.c1+F.c1+.35],SV=P.d1+WD.d1[2]-.02,SA=P.d1+F.d1+.15,AT=SA+.75; P.t1=AT+.35; const NA=P.t1+F.t1+.3; P.t2=NA+1.35; const CU=P.t2+.05,GI=P.t2+F.t2+1.5; P.e1=GI+.75; dopo('e2','e1',.25);
export const DUR=P.e2+F.e2+.7, TEMPI={P,LINB,COB,LING,COG,SV,SA,AT,NA,CU,GI,DUR};
const parla=(t,k)=>{const i=(t-P[k])*30; const a=A[k]; return i<0||i>=a.length-1?0:mix(a[i|0],a[(i|0)+1],i%1)};
const foglio=gruppo(libro,0,1.55,.05), X=new Tartaruga(foglio), pu=punto(foglio,'#FF5A6A'), pu2=punto(sotto,'#B07CFF'), el=new Elefantino(sotto), mv=matita('#4CCB5F'), mm=matita('#A8622E');
const oc=gruppo(s); { const f=new Viso(oc,0,.45,0,.4); f.s.visible=f.b.visible=false; f.gu.forEach(o=>o.visible=false); oc.ee=f.o }
const WP=new T.Vector3(), alive=new T.Group(); s.add(alive);
const usa=(m,t,z,a,b,x0,y0)=>{ // la matita entra, colora a zig-zag seguendo il fronte del colore, esce
  const en=su(t,a-.45,a),us=su(t,b,b+.45); m.visible=en>0&&us<1; if(!m.visible)return; const k=u(t,a,b),d=z.d.value,f=mix(z.e.value.x-.3,z.e.value.y+.3,k),c=z.rad*(.2+.8*Math.sin(Math.PI*cl(k,.08,.92)))*Math.sin(k*Math.PI*2*6.5)*.8+x0; WP.set(d.x*f-d.y*c,d.y*f+d.x*c+y0*0,.08); WP.y=Math.max(WP.y,-.1); foglio.localToWorld(WP); const o=Math.max(1-en,us); m.position.set(WP.x+5*o,WP.y-2.5*o,WP.z+.1+2*o); m.rotation.set(.75,0,-.62+.14*Math.sin(k*Math.PI*2*6.5)) };
export const disegna=t=>{ X.posa(); const g=su(t,GI,GI+.75); gira(g); const sc=.03*Math.sin(t*26)*(1-u(t,.9,1.6))*u(t,0,.1); libro.rotation.z=sc+.02*Math.sin(t*40)*u(t,SV-.9,SV)*(t<SV?1:0); libro.position.y=.12;
 // occhi che spiano da dietro il libro
 { const k=molla(t+.12,0,.35)*(1-su(t,P.a2-.1,P.a2+.15))+molla(t,P.e2-.1,.35); oc.visible=k>.02; oc.position.set(0,PH-1.0+1.65*k,-2.2); const l=Math.sin(t*3.4)>0?1:-1; for(const e of oc.ee){e.scale.y=batti(t,.3); e.q.position.x=.06*l; e.q.position.y=t>GI?-.1:-.05} }
 // punto di domanda
 { const k=1-su(t,P.a2+.35,P.a2+.6); const k2=Math.max(molla(t,P.b2+.1,.4)*(1-su(t,P.c1-.35,P.c1-.1)),molla(t,P.c2+.1,.4)*(1-su(t,SV-.2,SV))); pu.visible=k>.01||k2>.01; pu.position.set(0,k>.01?1.1:-.8,0); if(k<=.01)pu.scale.setScalar(.42*k2*(1+.08*Math.sin(t*9))); else pu.scale.set(1.25*k*(1+.05*Math.sin(t*9)),1.25*k*(1-.05*Math.sin(t*9)),.3*k); pu.rotation.z=.12*Math.sin(t*6); pu.m.color.set(COL[Math.floor(t*3)%6]) }
 const vivo=su(t,SV,SV+.3),fuori=t>=SA; const par=fuori?alive:foglio; if(X.root.parent!==par)par.add(X.root); X.ombre(t>SA);
 X.zc.k.value=u(t,...COB); X.zg.k.value=u(t,...COG); X.zc.tr.value=X.zg.tr.value=1-su(t,SA,SA+.5);
 const kb=molla(t,LINB,.4),kg=molla(t,LING,.4); X.guscio.visible=t>LING; X.guscio.scale.setScalar(Math.max(.01,kg)); X.limbi.forEach(o=>{o.visible=t>LINB; o.scale.setScalar(Math.max(.01,kb))}); X.f.g.visible=t>SV-.02; X.f.g.scale.setScalar(Math.max(.01,molla(t,SV-.02,.3)));
 X.root.scale.set(1,1,.03); X.root.position.set(-.28,.0,0); X.f.occhi(batti(t,.1)); X.f.bocca(0);
 if(t>LINB&&t<SV){ const w=.02*Math.sin(t*5); X.corpo.rotation.z=w*.6 }
 if(t>=SV&&!fuori){ const w=u(t,SV,SV+.5); X.root.scale.set(1+.08*Math.sin(w*9)*(1-w),1+.1*Math.sin(w*9)*(1-w),.03+.5*su(t,SV+.1,SA)); X.f.occhi(1.12,Math.sin(t*9)*.6,0); X.f.bocca(.75*vivo); X.corpo.scale.y=1-.16*su(t,SA-.3,SA) }
 if(fuori){ const j=u(t,SA,AT),a=foglio.localToWorld(new T.Vector3(-.28,0,0)),q=su(t,SA,AT); const dest=[-.38,.02,3.1]; const via=su(t,GI-.5,GI+.3); const sz=mix(mix(1,.8,q),.47,via); X.root.position.set(mix(mix(a.x,dest[0],q),.22,via),mix(a.y,dest[1],j)+2.6*4*j*(1-j)*.5+.35*Math.abs(Math.sin(via*Math.PI*3))*(via<1?1:0),mix(a.z,dest[2],q)+.3*via); X.root.scale.set(sz,sz,sz*mix(.5,1,su(t,SA,SA+.3)));
  const sq=t>AT?-.2*Math.exp(-6*(t-AT))*Math.cos(16*(t-AT)):.12*Math.sin(j*Math.PI); X.corpo.scale.set(1-sq*.5,1+sq,1-sq*.5); const yaw=-.62*q; X.root.rotation.set(0,yaw,0); X.capo.rotation.y=-yaw*.9;
  const vo=parla(t,'t1'); X.f.bocca(t<AT?.9:Math.max(vo,t>P.t1+F.t1?0:.0)); X.capo.rotation.z=.1*Math.sin(t*5)*q; X.coda.rotation.y=.5*Math.sin(t*12); const sl=su(t,P.t1-.05,P.t1+.15)*(1-su(t,P.t1+F.t1-.25,P.t1+F.t1)); X.z[2].rotation.z=sl*(1.95+.35*Math.sin(t*17)); X.z[2].position.x+=.5*sl; X.z[2].position.z-=.15*sl; X.z[2].position.y+=.3*sl; X.z[2].scale.y=1+.9*sl;
  const b=Math.abs(Math.sin(t*6.2))*.06*(1-sl)*(t>AT?1:0); X.corpo.position.y=b;
  const h=su(t,NA,NA+.28)*(1-cl(molla(t,CU,.3),0,1.0)); if(h>0.001)X.nascondi(h); if(t>NA&&t<CU){ X.corpo.rotation.z=.09*Math.sin(t*30)*u(t,NA+.5,NA+.7)*(1-u(t,CU-.15,CU)); }
  if(t>=CU){ const x=t-CU; X.corpo.position.y+=Math.max(0,.75*Math.sin(Math.min(Math.PI,x*6))); X.f.bocca(t<GI+.1?.9:0); const sp=su(t,CU+.75,CU+1.45); X.root.rotation.y=yaw+Math.PI*2*sp; X.corpo.position.y+=.5*Math.sin(Math.PI*sp); }
  if(via>0){ X.root.rotation.y=mix(yaw,-2.75+Math.PI*1,via)*1; const gu=su(t,GI,GI+.4); X.capo.rotation.set(-.25*gu,mix(.55,-.25,via),.08*Math.sin(t*4)); X.f.occhi(batti(t,.1),-.9*gu,.9*gu); if(t>P.e2+F.e2-.6){const z=su(t,P.e2+F.e2-.6,P.e2+F.e2-.3); X.f.occhi(1,-.9*(1-z),.9*(1-z)); X.f.bocca(.8*z); X.capo.rotation.x=-.25*(1-z)} } }
 X.zone();
 usa(mv,t,X.zc,COB[0],COB[1],.5,0); usa(mm,t,X.zg,COG[0],COG[1],.75,0);
 sotto.visible=t>GI-.1; el.root.position.set(0,2.35,.04); {const k=1+.035*Math.sin(t*6.5);el.root.scale.set(k,2-k,.03)}; const k2=molla(t,GI+.55,.5); pu2.position.set(0,2.45,.1); pu2.scale.set(.62*k2+.001,.62*k2+.001,.2); pu2.rotation.z=.12*Math.sin(t*6);
 scoppio(t,[[SV,0,3.2,0],[CU,-.3,1.9,1.2]]);
 const d=su(t,SA-.1,AT),f=su(t,GI-.3,GI+.5),z=u(t,0,DUR); const e=.16*Math.exp(-7*Math.max(0,t-AT))*Math.sin(60*(t-AT))*(t>AT?1:0); const vic=d*(1-f); guarda([.25*Math.sin(t*.5),mix(4.3,3.6,vic)+e,mix(13.9-1.15*su(t,P.a2,P.b2)*(1-su(t,SA-.1,AT)),12.4,vic)],[0,mix(3.1,2.15,vic)+e,mix(0,1,vic)]); rendi() };

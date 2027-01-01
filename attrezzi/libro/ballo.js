// Ballo a tempo e attrezzi dei personaggi per le canzoni. inizia({TUT, WT, B}) prima di tutto: personaggi, tempi delle parole, t -> battiti
import {u,su,cl,mix,batti} from './motore.js';
const PI=Math.PI,sin=Math.sin,abs=Math.abs,cos=Math.cos; let TUT=[],WT=[],B=t=>t*2; export const inizia=o=>{TUT=o.TUT;WT=o.WT;B=o.B};
export const canta=t=>{let w=-9; for(const x of WT)if(x<=t)w=x; const d=t-w; return d<.42?.25+.65*sin(Math.min(1,d/.34)*PI):.0};
// ---- attrezzi dei personaggi
export const capo=p=>p.testa||p.capo, met=(p,x,y,z,g=0,k=1)=>{p.root.visible=true;p.root.position.set(x,y,z);p.root.rotation.set(0,g,0);p.root.scale.setScalar(k)}, br=(p,a,b,av=0,bv=0)=>{if(!p.bra)return;p.bra[0].rotation.set(-av,0,-a);p.bra[1].rotation.set(-bv,0,b)}, oc=(p,t,x=0,y=0,a=1)=>p.f.occhi(a*batti(t,TUT.indexOf(p)*.17),x,y), su_=(p,y)=>{p.corpo.position.y=y}, bocca=(p,k)=>p.pr?p.f.bocca(k):p.bocca?p.bocca(k):p.f.bocca(k);
export const genitore=(p,g)=>{if(p.root.parent!==g)g.add(p.root)}, ombra=(p,v)=>p.root.traverse(o=>{if(o.isMesh){if(o.userData.om===undefined)o.userData.om=o.castShadow;o.castShadow=v&&o.userData.om}});
export const col=(p,k,tr=0)=>p.zz.forEach((z,i)=>{z.k.value=Array.isArray(k)?k[i]:k;z.tr.value=tr});
export const copre=b=>{b.bra.forEach((o,i)=>{o.scale.set(1.35,1.3,1.35);o.position.z=.34;o.rotation.set(-2.62,0,(i?-1:1)*.1)})};
export const salto=(t,a,d,h)=>{const j=u(t,a,a+d);return 4*h*j*(1-j)}, schiaccia=(p,q)=>p.corpo.scale.set(1-q*.5,1+q,1-q*.5), atterra=(t,a,f=.2)=>t>a?-f*Math.exp(-6*(t-a))*cos(15*(t-a)):0;
// ballo: mosse a tempo. f = sfasamento in battiti
export const balla=(p,t,mossa,f=0,x0=null)=>{ const b=B(t)*(p.veloce||1)+f,bi=Math.floor(b),q=b-bi,hop=abs(sin(b*PI)),lato=cos(b*PI),L2=su(q,0,.45),seg=bi%2?1:-1,sw=mix(-seg,seg,L2); if(x0===null)x0=p.root.position.x; const C=capo(p),biped=!!p.bra,veloce=p.veloce||1;
 su_(p,.16*hop); schiaccia(p,.07*(hop-.5)); bocca(p,Math.max(canta(t),.45)); p.corpo.rotation.z=.07*sw; C.rotation.z=-.1*sw; oc(p,t,.3*sw,.1);
 if(p.ore)p.ore.forEach((o,i)=>{ if(p.ciuffo){o.rotation.z=(i?-1:1)*(.12+.1*hop);o.rotation.x=-.25*cos(b*2*PI)} if(p.pr)o.rotation.y=(i?-1:1)*.35*hop }); if(p.cri)p.scodinzola(.8*sw); if(p.pr)p.proboscide(.3+.3*hop,t); if(p.co)p.co.forEach((g,i)=>g.rotation.z=(i?1:-1)*.25*hop); if(p.ling){p.coda.rotation.z=.7*sin(b*PI*2);p.ore.forEach((o,i)=>{o.rotation.z=(i?1:-1)*(.12+.5*hop);o.rotation.x=0})} if(p.guscio){p.coda.rotation.z=.4*sw; p.testa.rotation.z=.14*sw}
 const P=p.gam||p.pie; if(mossa=='molle')br(p,.7+.5*sw,.7-.5*sw,.3,.3);
 if(mossa=='mani'){br(p,2.55+.4*sw,2.55-.4*sw); p.corpo.rotation.z=.13*sw}
 if(mossa=='lato'){const c=b%4,dx=c<2?mix(-.45,.45,su(c,0,1.6)):mix(.45,-.45,su(c-2,0,1.6)); p.root.position.x=x0+dx; br(p,1.25+.5*sw,1.25-.5*sw,.2,.2); su_(p,.26*hop); p.corpo.rotation.z=-.1*sw}
 if(mossa=='giro'){const c=(b%4)/4; p.root.rotation.y+=su(c,.05,.9)*2*PI; br(p,1.7,1.7); su_(p,.22*hop)}
 if(mossa=='batti'){const k=abs(cos(b*PI)); br(p,mix(.62,-.33,k),mix(.62,-.33,k),1.45,1.45)}
 if(mossa=='pugno'){const k=seg>0; br(p,k?2.9:.9,k?.9:2.9,0,0); su_(p,.2*hop)}
 if(P&&!p.gam&&biped)P.forEach((g,i)=>g.rotation.x=-.4*Math.max(0,(i?1:-1)*sw)*hop); if(p.gam)P.forEach((g,i)=>g.rotation.x=-.7*Math.max(0,(i?1:-1)*sin(b*PI))*(mossa=='giro'?0:1)) };
export const inchino=(p,t,a,b)=>{const k=su(t,a,a+.28)*(1-su(t,b-.25,b)); if(p.guscio){p.testa.rotation.z=-.55*k;p.corpo.rotation.z=-.12*k} else {p.corpo.rotation.x=.55*k; capo(p).rotation.x=-.05*k} if(p.bra)br(p,mix(.5,-.1,k),mix(.5,1.2,k),.9*k,-.3*k)};

"""L'autobus e i sei animali. Ognuno ha root (scala y .03 = disegno piatto, 1 = vivo), gira, corpo, testa, a (braccia), g (gambe), f (faccia) e un riempimento col suo nome."""
import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','drago-bianco'))
import colora3d as K
from colora3d import *
def ink(): return mat(INK,luce=0)
class Bestia:
    alto=1.6; mezzo=1.0
    def __init__(s,nome):
        s.nome=nome; s.root=vuoto(nome); s.gira=vuoto('gira',(0,0,0),s.root); s.corpo=vuoto('corpo',(0,0,0),s.gira); gruppo_matita(nome,s.root,-s.mezzo,s.mezzo,passo=6.,amp=.35); s.a=[]; s.g=[]; s.c=lambda h:mat(h,nome,luce=.1 if nome!='pulcino' else .32); s.fai(s.corpo,s.c); 
    def arto(s,lista,p,q,r1,r2,m,man=None,rm=0,piede=False,pad=None):
        e=vuoto('arto',p,pad or s.corpo); bastone((0,0,0),q,r1,r2,m,e)
        if man: palla((q[0],q[1]-(.06 if piede else 0),q[2]),(rm,rm*(1.45 if piede else 1),rm*(.75 if piede else 1)),man,e)
        lista.append(e); return e
    def guance(s,T,dx,y,z,r,c='#FF9C9C'):
        for k in (-1,1): palla((k*dx,y,z),(r,r*.35,r*.65),s.c(c),T,bordo=0,rot=(0,0,k*.7))
    def braccia(s,L=(0,0),R=(0,0)):
        s.a[0].rotation_euler=(-L[0],L[1],0); s.a[1].rotation_euler=(-R[0],-R[1],0)
    def capo(s,giu=0,lato=0,piega=0): s.testa.rotation_euler=(giu,piega,lato)
    def schiaccia(s,k): s.corpo.scale=(1-k*.6,1-k*.6,1+k)
class Rana(Bestia):
    alto=1.35; mezzo=.95
    def fai(s,B,c):
        V=c('#4CCB5F'); G_=c('#C8F28A'); palla((0,0,.48),(.5,.44,.46),V,B); palla((0,-.14,.44),(.37,.34,.35),G_,B,bordo=.018)
        for k in (-1,1):
            palla((k*.48,-.02,.24),(.22,.34,.24),V,B); e=vuoto('piede',(k*.5,-.3,.07),B); s.g.append(e)
            for x in (-.13,0,.13): palla((x,-.08,0),(.075,.17,.055),V,e,bordo=.02,rot=(0,0,-x*2.5))
            s.arto(s.a,(k*.4,-.12,.66),(k*.1,-.1,-.34),.095,.08,V,V,.12)
        s.testa=vuoto('testa',(0,0,.78),B); T=s.testa; fondi([palla((0,0,.22),(.66,.5,.38),V),palla((-.33,-.04,.52),(.25,.25,.25),V),palla((.33,-.04,.52),(.25,.25,.25),V)],V,T,vox=.035)
        s.guance(T,.47,-.34,.14,.1,'#FF9FB0'); [palla((k*.07,-.5,.27),(.022,.02,.03),ink(),T,bordo=0) for k in (-1,1)]
        s.f=Faccia(T,.33,-.2,.55,.155,-.49,.12,.22)
class Maiale(Bestia):
    alto=1.65; mezzo=.95
    def fai(s,B,c):
        P=c('#FF9CC2'); S=c('#FF6FA5'); palla((0,0,.62),(.58,.52,.55),P,B); palla((0,-.18,.58),(.42,.38,.4),c('#FFC6DC'),B,bordo=.018)
        for k in (-1,1): s.arto(s.g,(k*.26,-.02,.26),(0,0,-.12),.17,.16,P,S,.17,True); s.arto(s.a,(k*.48,-.08,.82),(k*.16,-.06,-.32),.12,.1,P,S,.125)
        filo([(0,.5,.6),(.14,.66,.68),(-.04,.74,.8),(-.12,.62,.7),(.08,.7,.62)],.045,P,B)
        s.testa=vuoto('testa',(0,-.03,1.02),B); T=s.testa; palla((0,0,.32),(.62,.54,.5),P,T,seg=36)
        for k in (-1,1): o=cono((k*.42,.0,.78),.2,.02,.36,P,T,rot=(.5,k*.5,0),v=20,r=.03); cono((k*.42,-.045,.755),.12,.01,.24,S,T,rot=(.5,k*.5,0),v=20,bordo=0)
        palla((0,-.55,.27),(.24,.14,.18),S,T); [palla((k*.085,-.685,.28),(.036,.02,.06),c('#A8285E'),T,bordo=0) for k in (-1,1)]
        s.guance(T,.44,-.4,.2,.1,'#FF5C95'); s.f=Faccia(T,.25,-.46,.46,.14,-.5,.03,.13)
class Leone(Bestia):
    alto=1.95; mezzo=1.05
    def fai(s,B,c):
        O=c('#FFA32E'); M_=c('#F2632A'); G_=c('#FFE0A0'); palla((0,0,.62),(.5,.46,.56),O,B); palla((0,-.17,.58),(.36,.33,.42),G_,B,bordo=.018)
        for k in (-1,1): s.arto(s.g,(k*.24,-.02,.26),(0,0,-.12),.16,.15,O,O,.17,True); s.arto(s.a,(k*.42,-.08,.9),(k*.17,-.06,-.36),.12,.1,O,O,.14)
        s.coda=vuoto('coda',(0,.42,.45),B); filo([(0,0,0),(.2,.3,.0),(.5,.38,.3),(.6,.34,.62)],.055,O,s.coda); palla((.6,.34,.7),(.13,.12,.17),M_,s.coda)
        s.testa=vuoto('testa',(0,-.03,1.12),B); T=s.testa; s.criniera=vuoto('crin',(0,.1,.36),T); palla((0,.06,0),(.68,.34,.66),M_,s.criniera,seg=36)
        for i in range(13): a=2*math.pi*i/13; bastone((.5*math.cos(a),0,.5*math.sin(a)),(.76*math.cos(a),-.02,.74*math.sin(a)),.2,.13,M_,s.criniera)
        palla((0,-.12,.34),(.53,.46,.47),O,T,seg=36)
        for k in (-1,1): palla((k*.44,-.12,.74),(.16,.1,.16),O,T); palla((k*.44,-.19,.74),(.09,.06,.09),G_,T,bordo=0); palla((k*.12,-.53,.2),(.17,.12,.13),G_,T,bordo=.018)
        palla((0,-.65,.3),(.1,.06,.07),c('#8A3B1E'),T,bordo=.015); s.guance(T,.38,-.44,.22,.085,'#FF7A4A'); s.f=Faccia(T,.2,-.5,.48,.13,-.58,.06,.12)
class Polpo(Bestia):
    alto=1.7; mezzo=1.2
    def fai(s,B,c):
        V=c('#A46BF5'); L=c('#D9BDFF'); s.testa=vuoto('testa',(0,0,.45),B); T=s.testa; palla((0,.02,.62),(.66,.58,.68),V,T,seg=36); palla((0,0,.2),(.55,.5,.34),V,T,bordo=.02)
        for x,z,r in ((-.34,1.05,.1),(-.12,1.2,.07),(.36,1.0,.08)): palla((x,-.4+(z-1)*.7,z),(r,.05,r),L,T,bordo=0)
        s.tent=[]
        for i in range(8):
            a=math.pi*(-.5)+(i-3.5)*.62; dx,dy=math.cos(a),math.sin(a); p=vuoto('t0',(.36*dx,.32*dy,.42),B); p.rotation_euler=(0,0,a); ca=[p]; q=p
            for j,(l,r1,r2) in enumerate(((.3,.17,.15),(.26,.15,.12),(.24,.12,.075))):
                bastone((0,0,0),(l,0,0),r1,r2,V,q); palla((l*.6,-0,-r1*.8),(.07,.07,.04),L,q,bordo=0)
                if j<2: n=vuoto('t',(l,0,0),q); ca.append(n); q=n
            s.tent.append(ca)
        s.a=[s.tent[0][0],s.tent[7][0]]; s.guance(T,.42,-.42,.36,.1,'#FF8FD0'); s.f=Faccia(T,.24,-.48,.6,.16,-.53,.34,.14); s.muovi(0)
    def braccia(s,L=(0,0),R=(0,0)): s.muovi(0,max(L[1],R[1]))
    def muovi(s,t,su=0.,amp=.12):   # su 0 = a terra, 1 = tutti in aria che salutano
        for i,(p,q,r) in enumerate(s.tent):
            w=math.sin(t*9+i*1.3); az=math.pi*(-.5)+(i-3.5)*.62; dav=max(0,-math.sin(az)); s_=min(1,su)*(1-.75*dav); p.rotation_euler=(0,.5-1.35*s_+amp*w*.5,az); q.rotation_euler=(0,-.25-.55*s_+amp*w*2,0); r.rotation_euler=(0,-.55-.3*s_+amp*2.5*math.sin(t*9+i*1.3-.8),0)
class Elefante(Bestia):
    alto=2.5; mezzo=1.5
    def fai(s,B,c):
        A=c('#4C9BFF'); C_=c('#A9D3FF'); palla((0,.05,.95),(.85,.78,.82),A,B,seg=36); palla((0,-.24,.88),(.62,.55,.6),C_,B,bordo=.02)
        for k in (-1,1):
            s.arto(s.g,(k*.42,-.05,.42),(0,0,-.2),.3,.29,A)
            for x in (-.13,0,.13): palla((k*.42+x,-.33+abs(x)*.4,.09),(.07,.05,.07),mat('#FFFFFF',luce=.2),B,bordo=.015)
            s.arto(s.a,(k*.74,-.1,1.35),(k*.24,-.12,-.42),.2,.17,A,A,.2)
        s.testa=vuoto('testa',(0,-.12,1.5),B); T=s.testa; palla((0,0,.4),(.72,.62,.6),A,T,seg=36); s.or_=[]
        for k in (-1,1): e=vuoto('orecchio',(k*.55,.12,.5),T); palla((k*.46,0,-.02),(.52,.1,.56),A,e); palla((k*.46,-.055,-.03),(.38,.08,.42),c('#FF9FC4'),e,bordo=0); s.or_.append((e,k))
        s.pro=[]; q=T; p0=(0,-.56,.3)
        for i in range(6): n=vuoto('prob',p0 if i==0 else (0,0,-.19),q); bastone((0,0,0),(0,0,-.19),.19-.018*i,.175-.018*i,A,n); s.pro.append(n); q=n
        for x in (-.12,0,.12): filo([(x,.0,.97),(x*1.6,-.05,1.2)],.025,ink(),T)
        s.guance(T,.52,-.44,.2,.11,'#7C8CFF'); s.f=Faccia(T,.3,-.5,.56,.155,-.58,.02,.16); s.f.b.location.x=.0; s.naso(0)
    def naso(s,su,t=0):   # proboscide: 0 giu' con la punta in avanti, 1 alzata
        for i,n in enumerate(s.pro): n.rotation_euler=((-.35 if i==0 else -.12)-su*(1.15 if i==0 else .28)+.03*math.sin(t*5-i),.05*math.sin(t*4-i*.6),0)
    def orec(s,a):
        for e,k in s.or_: e.rotation_euler=(0,0,-k*a)
class Pulcino(Bestia):
    alto=.85; mezzo=.5
    def fai(s,B,c):
        Y=c('#FFD52E'); O=c('#FF8A2B'); palla((0,.02,.33),(.33,.32,.29),Y,B); s.testa=vuoto('testa',(0,0,.5),B); T=s.testa; palla((0,0,.18),(.34,.31,.3),Y,T,seg=32)
        for x,r in ((-.06,-.4),(0,0),(.06,.4)): bastone((x*.5,0,.44),(x*1.8,-.02,.6-abs(x)),.045,.03,Y,T,bordo=.02)
        cono((0,-.36,.14),.085,.01,.16,O,T,rot=(math.pi/2,0,0),v=16,bordo=.02,r=.01)
        for k in (-1,1): s.arto(s.a,(k*.3,0,.38),(k*.12,-.02,-.12),.09,.06,Y); g=vuoto('z',(k*.12,-.04,.06),B); palla((0,-.07,-.02),(.085,.13,.04),O,g,bordo=.02); s.g.append(g)
        s.guance(T,.22,-.225,.09,.055,'#FF9C6A'); s.f=Faccia(T,.135,-.255,.24,.085,-.285,-.02,.05)
        for o in (s.f.su,): o.scale=(.01,)*3
class Autobus:
    """scoperto sopra: la faccia davanti (-y), lungo 4.2, largo 2.5. Piano dei passeggeri a z 1.75"""
    PIANO=1.75; PERNO=(0,1.35,.42)
    def __init__(s):
        s.root=vuoto('bus'); s.gira=vuoto('gira',(0,0,0),s.root); s.imp=vuoto('imp',(0,0,0),s.gira); s.corpo=vuoto('corpo',(0,0,0),s.imp); B=s.corpo; gruppo_matita('bus',s.root,-2.6,2.6,passo=4.,amp=.5); c=lambda h:mat(h,'bus'); R=c('#FF4B4B'); G_=c('#FFD23C'); W_=c('#FFFFFF')
        scatola((0,0,1.08),(2.5,4.3,1.45),R,B,r=.34,bordo=.045); scatola((0,0,.62),(2.58,4.38,.24),G_,B,r=.1,bordo=.03)
        for k in (-1,1):
            scatola((k*1.17,.1,2.0),(.16,4.0,.55),R,B,r=.08,bordo=.035); scatola((k*1.17,.1,2.3),(.24,4.1,.12),G_,B,r=.05,bordo=.025)
            for y in (-.95,.1,1.15): scatola((k*1.24,y,1.3),(.1,.82,.62),c('#A8E4FF'),B,r=.12,bordo=.03); scatola((k*1.29,y-.12,1.36),(.04,.1,.34),mat('#FFFFFF','bus',luce=.4),B,rot=(.35,0,0),r=.02,bordo=0)
        scatola((0,-1.92,2.0),(2.5,.18,.55),R,B,r=.08,bordo=.035); scatola((0,-1.92,2.3),(2.58,.26,.12),G_,B,r=.05,bordo=.025); scatola((0,2.08,2.0),(2.5,.16,.55),R,B,r=.08,bordo=.035)
        for y,z,p in ((.3,.5,1.3),(1.1,1.0,1.4),(1.62,1.3,.7)): scatola((0,y,s.PIANO+z/2-.05),(2.1,p,z),(G_ if z!=1.0 else R),B,r=.06,bordo=.03)   # gradinata
        scatola((0,-2.2,.42),(2.3,.24,.26),c('#C9CED8'),B,r=.1,bordo=.03)
        for k in (-1,1): palla((k*.93,-2.13,.78),(.2,.12,.2),mat('#FFF3B0','bus',luce=.5),B); palla((k*.86,-2.16,1.06),(.17,.06,.11),c('#FF9C9C'),B,bordo=0); bastone((k*1.25,-1.85,1.55),(k*1.55,-2.0,1.6),.04,.04,mat('#3A3A48','bus'),B,bordo=.015); palla((k*1.6,-2.02,1.6),(.12,.07,.17),R,B,bordo=.025)
        s.f=Faccia(B,.46,-2.12,1.42,.31,-2.19,.88,.3)
        s.ruote=[]
        for x in (-1.2,1.2):
            for y in (-1.3,1.35):
                e=vuoto('ruota',(x,y,.42),s.imp); cono((0,0,0),.42,.42,.3,mat('#3A3A48','bus'),e,rot=(0,math.pi/2,0),r=.08,v=32); q=1 if x>0 else -1; cono((q*.13,0,0),.22,.22,.1,G_,e,rot=(0,math.pi/2,0),r=.02,bordo=.02); [palla((q*.19,.13*math.cos(a),.13*math.sin(a)),.035,mat('#3A3A48','bus'),e,bordo=0,seg=10) for a in (0,2.09,4.19)]; s.ruote.append(e)
    def metti(s,x,y,yaw=0,su=0,k=0,gira=0,z=0):
        """su = muso in aria (radianti, perno sulle ruote dietro), k = molla (schiacciato <0)"""
        s.root.location=(x,y,z); s.gira.rotation_euler=(0,0,yaw); P=Vector(s.PERNO); from mathutils import Matrix
        R=Matrix.Rotation(-su,4,'X'); s.imp.location=P-R@P; s.imp.rotation_euler=(-su,0,0); s.corpo.scale=(1-k*.25,1-k*.15,1+k); s.k=k
        s.M=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Translation(s.imp.location)@R; s.e=s.M.to_euler()
        for r in s.ruote: r.rotation_euler=(gira,0,0)
    def siedi(s,o,p,dz=0,giro=0,scala=1.):
        from mathutils import Matrix
        o.root.location=s.M@Vector((p[0],p[1],(s.PIANO+p[2])*(1+s.k)+dz)); o.root.rotation_euler=(s.M@Matrix.Rotation(giro,4,'Z')).to_euler(); o.root.scale=(scala,)*3

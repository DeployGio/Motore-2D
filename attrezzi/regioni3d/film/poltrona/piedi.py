"""Le regioni in piedi come personaggi: la tessera si alza (nord in alto, faccia verso la camera), con gambe, scarpe e braccia nostre."""
from festa import *
def scuro(h,k=.62): return '%02x%02x%02x' % tuple(int(int(h[i:i+2],16)*k) for i in (0,2,4))
class Inpiedi:
    def __init__(s,r,alto=1.6):
        s.r=r; o=r.ob; n=r.nome; V=[v.co for v in o.data.vertices]; cx,cy=o['centro']
        pez=[v for v in V if abs(v.x-cx)<.12 and v.z>SP*.7]; ys=[v.y for v in V]; s.y0=min(v.y for v in pez) if pez else min(ys); s.ymin=min(ys); est=max(ys)-min(ys)
        s.k=max(.75,min(2.6,alto/est)); s.gamba=.34
        riga=[v.x for v in V if abs(v.y-cy)<.08 and v.z>SP*.5]; x0,x1=min(riga),max(riga)
        col=COL[n]; pelle=mat('arto-'+n,scuro(col),.5); scarpa=mat('scarpa-'+n,scuro(col,.38),.35,coat=.6); rr=max(.03,r.r*.22)/1; L=s.gamba/s.k
        # gambe: dal punto più basso sotto la faccia fino a terra
        s.gambe=[]
        for d in (-1,1):
            g=gruppo('anca',o,Vector((cx+d*r.r*.7,s.y0+.03,SP*.5)))
            bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=L,vertices=16); c=bpy.context.object; bpy.ops.object.shade_smooth(); c.data.materials.append(pelle); c.parent=g; c.rotation_euler=(math.pi/2,0,0); c.location=(0,-L/2,0)
            p=sfera('scarpa',rr*2.1,scarpa,g,(1,.62,1.5)); p.location=(0,-L,rr*1.2); s.gambe.append(g)
        # braccia: dal bordo all'altezza degli occhi
        s.braccia=[]; B=max(.22,r.r*1.5)
        for d,xe in ((-1,x0),(1,x1)):
            g=gruppo('spalla',o,Vector((xe-d*.03,cy-r.r*.6,SP*.55)))
            bpy.ops.mesh.primitive_cylinder_add(radius=rr*.85,depth=B,vertices=16); c=bpy.context.object; bpy.ops.object.shade_smooth(); c.data.materials.append(pelle); c.parent=g; c.rotation_euler=(0,math.pi/2,0); c.location=(d*B/2,0,0)
            m=sfera('mano',rr*1.9,mat('mano-'+n,col,.45),g); m.location=(d*B,0,0); s.braccia.append((d,g))
        r.viso.rotation_euler=(math.radians(8),0,0); s.posa(0,0)
        su=[v.y for v in V if abs(v.x-cx)<.1 and v.z>SP*.7]; s.testa=max(su) if su else max(ys)
    def cappello(s,i):
        r=s.r; cx,cy=r.ob['centro']; rr=r.r; bpy.ops.mesh.primitive_cone_add(radius1=rr*.8,depth=rr*2.2,vertices=40); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('cap'+COLF[i%6],COLF[i%6],.4,coat=.4))
        o.parent=r.ob; o.location=(cx+rr*.15,min(s.testa,cy+rr*3.2)+rr*.75,SP*.55); o.rotation_euler=(-math.pi/2,0,-.18)
        sfera('pon',rr*.26,mat('pon','FFFFFF',.6),o).location=(0,0,rr*1.15); s.cap=o; return o
    def corona(s):
        r=s.r; cx,cy=r.ob['centro']; rr=r.r; g=gruppo('corona',r.ob,Vector((cx,min(s.testa,cy+rr*3.2)+rr*.45,SP*.55))); g.rotation_euler=(-math.pi/2,0,0); oro=mat('oro','FFC93C',.18,coat=1)
        bpy.ops.mesh.primitive_cylinder_add(radius=rr*1.0,depth=rr*.55,vertices=40); c=bpy.context.object; bpy.ops.object.shade_smooth(); c.data.materials.append(oro); c.parent=g
        for i in range(7):
            a=i*2*math.pi/7; bpy.ops.mesh.primitive_cone_add(radius1=rr*.3,depth=rr*.8,vertices=16); q=bpy.context.object; q.data.materials.append(oro); q.parent=g; q.location=(rr*.82*math.cos(a),rr*.82*math.sin(a),rr*.6); sfera('gemma',rr*.14,mat('gemma'+str(i%3),['FF3B4E','3DDC97','4D9DE0'][i%3],.1,coat=1),g).location=(rr*.82*math.cos(a),rr*.82*math.sin(a),rr*1.05)
        s.cor=g; return g
    def metti(s,x,y,z=0,salto=0,gira=0,piega=0,sc=1,w=1,casa=None):
        """piedi a terra in (x, y, z) sotto la faccia; gira = rotazione, piega = inchino. w < 1 = ancora stesa per terra nel puzzle dell'Italia (casa = dove)"""
        o=s.r.ob; cx,cy=o['centro']; k=s.k*sc; su=Vector((x-cx*k,y,z+salto+(-s.y0+s.gamba/s.k)*k)); s.viso_w=Vector((x,y-SP*k,z+salto+(cy-s.y0+s.gamba/s.k)*k)); s.kk=k
        if w>=1: o.scale=(k,k,k); o.rotation_euler=(math.pi/2-piega,0,gira); o.location=su; return
        k0=casa[2]; giu=Vector((casa[0],casa[1],.03)); e=w*w*(3-2*w); kk=k0+(k-k0)*e; o.scale=(kk,kk,kk); o.rotation_euler=((math.pi/2)*e,0,gira*e+(1-e)*0); o.location=giu.lerp(su,e)+Vector((0,0,1.6*math.sin(e*math.pi)+salto*(1-e)))
        s.viso_w=giu.lerp(s.viso_w,e)+Vector((0,0,1.6*math.sin(e*math.pi)))
    def posa(s,sx,dx):
        """braccia: 0 = giù lungo i fianchi, 1 = su in alto (sx = sinistra di chi guarda)"""
        for (d,g),a in zip(s.braccia,(sx,dx)): g.rotation_euler=(0,0,d*(-1.15+2.3*a))
    def passo(s,f):
        for i,g in enumerate(s.gambe): g.rotation_euler=(0,0,.35*math.sin(f+i*math.pi))
def stanza():
    # pavimento a scacchi caldi, parete, festoni
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,.01)); p=bpy.context.object; m=mat('pavimento','F2C48D',.55,coat=.2); p.data.materials.append(m); t=m.node_tree
    c=t.nodes.new('ShaderNodeTexChecker'); c.inputs['Scale'].default_value=34; c.inputs['Color1'].default_value=(*lin('F6D6A8'),1); c.inputs['Color2'].default_value=(*lin('E9A86A'),1); t.links.new(c.outputs['Color'],t.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,6.5,10),rotation=(math.pi/2,0,0)); w=bpy.context.object; w.data.materials.append(mat('parete','7C5CE0',.7))
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,6.4,.25)); z=bpy.context.object; z.scale=(60,.1,.5); z.data.materials.append(mat('zoccolo','FFFFFF',.5))
    rnd=random.Random(2)
    for riga,(zz,amp) in enumerate(((8.6,.9),(10.4,1.1))):      # due file di bandierine
        for i in range(26):
            x=-9+i*.72; q=(x+9)/18; y=6.3; z_=zz-amp*math.sin(q*math.pi)
            bpy.ops.mesh.primitive_cone_add(radius1=.3,depth=.55,vertices=3,location=(x,y,z_),rotation=(0,0,math.pi/2)); b=bpy.context.object; b.scale=(.25,1,1); b.rotation_euler=(math.pi,0,math.pi/2); b.data.materials.append(mat('band'+COLF[(i+riga)%6],COLF[(i+riga)%6],.5))
    for i in range(14):                                          # pois sulla parete
        s_=sfera('pois',.28,mat('pois','9377F0',.7),None,(1,.1,1)); s_.location=(rnd.uniform(-8,8),6.45,rnd.uniform(1.5,12))
def gradinata(file=3,largo=11,dy=1.3,dz=1.6):
    for i in range(1,file):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,dy*i+.55,dz*i/2)); g=bpy.context.object; g.scale=(largo,dy,dz*i); g.data.materials.append(mat('gradino'+str(i),['FF9F1C','FF4D6D'][i%2],.5,coat=.3))
def tavolo_torta(y=-2.2,ordine=None):
    g=gruppo('tavolo',None,Vector((0,y,0))); cil('gamba','FFFFFF',.12,.9,g).location=(0,0,.45); cil('piano','FFFFFF',1.15,.08,g,.3,1).location=(0,0,.94); cil('tovaglia','FF4D6D',1.17,.03,g,.6,0).location=(0,0,.99)
    cil('pan','F3C98B',.8,.34,g,.7,0).location=(0,0,1.18); cil('crema','FFF4E0',.82,.08,g,.5).location=(0,0,1.38); cil('pan2','F3C98B',.55,.3,g,.7,0).location=(0,0,1.56); cil('glassa','FF6F91',.57,.08,g,.35,.6).location=(0,0,1.74)
    cil('pan3','F3C98B',.32,.26,g,.7,0).location=(0,0,1.9); cil('glassa3','FFF4E0',.34,.07,g,.35,.6).location=(0,0,2.06)
    for i in range(18):
        a=i*.349; sfera('ciuffo',.09,mat('panna','FFFFFF',.4),g).location=(.74*math.cos(a),.74*math.sin(a),1.45)
    fi={}
    for i,n in enumerate(ordine or []):
        a=i*2*math.pi/20; rr,zz=(.67,1.42) if i%2 else (.44,1.78); x,y_=rr*math.cos(a),rr*math.sin(a); cil('candela-'+n,COL[n],.028,.3,g,.4).location=(x,y_,zz+.15); f=sfera('fiamma',.05,em('fiamma','FFC23A',14),g,(1,1,1.9)); f.location=(x,y_,zz+.36); fi[n]=f
    return g,fi

def regali():
    rnd=random.Random(9); out=[]
    for i,(x,y,k) in enumerate(((-6.3,.8,.9),(-7.0,2.0,1.2),(6.3,.8,1.0),(7.0,2.1,1.3),(-6.2,3.2,.7),(6.3,3.3,.7))):
        c=COLF[i%6]; bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,k/2)); o=bpy.context.object; o.scale=(k,k,k); o.rotation_euler=(0,0,rnd.uniform(-.4,.4)); o.data.materials.append(mat('reg'+c,c,.45,coat=.3))
        for sc_ in ((1.02,.16,1.02),(.16,1.02,1.02)):
            bpy.ops.mesh.primitive_cube_add(size=1); n=bpy.context.object; n.parent=o; n.scale=sc_; n.data.materials.append(mat('nastro','FFFFFF',.4))
        sfera('fiocco',.16,mat('nastro','FFFFFF',.4),o,(1.6,1,.8)).location=(0,0,.56); out.append(o)
    return out

# ---- pezzi del film "poltrona" ----
def _barba(s):
    """barba finta bianca sotto la bocca (travestimento da vecchia)"""
    r=s.r; rr=r.r; g=gruppo('barba',r.viso,Vector((0,-rr*1.55,rr*.35))); m=mat('barba','FFFFFF',.9)
    for dx,dy,k in ((0,-.3,1),(-.62,.05,.85),(.62,.05,.85),(-.32,-.8,.75),(.32,-.8,.75),(0,-1.25,.6),(-1.15,.55,.6),(1.15,.55,.6)): sfera('ciuffo',rr*.55*k,m,g,(1,1,.7)).location=(dx*rr,dy*rr,0)
    s.bar=g; s.bar0=g.location.copy(); return g
def _bastone(s):
    o=s.r.ob; cx,cy=o['centro']; rr=s.r.r; L=s.gamba/s.k; V=[v.co for v in o.data.vertices]; riga=[v.x for v in V if abs(v.y-cy)<.08 and v.z>SP*.5]; x1=max(riga)
    y0=s.y0-L; h=(cy-rr*.2)-y0; g=gruppo('bastone',o,Vector((x1+rr*1.5,y0,SP*.6))); leg=mat('legno','8A5A2B',.5,coat=.3)
    bpy.ops.mesh.primitive_cylinder_add(radius=rr*.16,depth=h,vertices=16); c=bpy.context.object; bpy.ops.object.shade_smooth(); c.data.materials.append(leg); c.parent=g; c.rotation_euler=(math.pi/2,0,0); c.location=(0,h/2,0)
    sfera('pomo',rr*.36,mat('oro','FFC93C',.18,coat=1),g).location=(0,h,0); s.bas=g; return g
Inpiedi.barba=_barba; Inpiedi.bastone=_bastone
def cubo(nome,col,sc,loc,p=None,ruv=.5,coat=.2,smusso=.06):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=nome; o.scale=sc; o.location=loc; o.parent=p; o.data.materials.append(mat(nome,col,ruv,coat=coat))
    if smusso: b=o.modifiers.new('b','BEVEL'); b.width=smusso; b.segments=3; bpy.ops.object.shade_smooth()
    return o
def poltrona(x=0,y=-4.2):
    g=gruppo('poltrona',None,Vector((x,y,0))); cil('pedana','FFC93C',1.25,.18,g,.25,.8).location=(0,0,.09); cil('tappeto','B5179E',1.05,.03,g,.7,0).location=(0,0,.19)
    V='D7263D'; cubo('seduta',V,(1.25,1.05,.42),(0,0,.5),g,.75,.1,.1); cubo('cuscino','F25C69',(1.0,.85,.16),(0,-.05,.76),g,.8,.1,.07)
    cubo('schiena',V,(1.25,.3,1.25),(0,.42,1.15),g,.75,.1,.12); cubo('bracciolo',V,(.28,1.05,.5),(-.68,0,.86),g,.75,.1,.1); cubo('bracciolo',V,(.28,1.05,.5),(.68,0,.86),g,.75,.1,.1)
    oro=mat('oro','FFC93C',.18,coat=1)
    for dx in (-.68,.68): sfera('pomo',.16,oro,g).location=(dx,-.5,1.14); sfera('pomo',.14,oro,g).location=(dx*.85,.42,1.86)
    for dx in (-.5,.5):
        for dy in (-.4,.4): cil('piede','FFC93C',.07,.12,g,.2,1).location=(dx,dy,.24)
    return g
def tavolo_bimbi(x=-3.0,y=-4.1):
    g=gruppo('bimbi',None,Vector((x,y,0))); cil('gambab','FFFFFF',.07,.42,g).location=(0,0,.21); cil('pianob','FFD23F',.62,.07,g,.4,.5).location=(0,0,.45)
    for i,(dx,dy,c) in enumerate(((-.25,.1,'4D9DE0'),(.05,-.15,'FF4D6D'),(.28,.15,'3DDC97'))): cubo('cubetto'+c,c,(.2,.2,.2),(dx,dy,.59),g,.4,.3,.03).rotation_euler=(0,0,i*.5)
    cubo('cubetto2','C77DFF',(.2,.2,.2),(-.2,.1,.79),g,.4,.3,.03); cil('bibe','FFFFFF',.07,.22,g,.3,.6).location=(.3,-.25,.6); sfera('tett',.055,mat('tett','FF9F1C',.5),g).location=(.3,-.25,.74)
    for dx in (-.85,.85): cil('sgabello','4D9DE0',.2,.26,g,.4,.4).location=(dx,-.1,.13)
    return g
class Oste:
    """il maggiordomo che comanda la festa: fatto di pezzi semplici, guarda verso -y"""
    def __init__(s,x,y):
        s.x,s.y=x,y; g=s.g=gruppo('oste',None,Vector((x,y,0))); nero=mat('frac','1B1B2F',.45,coat=.4); pelle=mat('pelle-oste','F2C6A0',.6); bianco=mat('camicia','FFFFFF',.5)
        for dx in (-.16,.16): cil('gamba-o','1B1B2F',.085,.55,g,.5).location=(dx,0,.3); sfera('scarpa-o',.14,mat('scarpa-o','0D0D14',.25,coat=1),g,(1,1.5,.6)).location=(dx,-.08,.07)
        sfera('busto',.46,nero,g,(1,.8,1.25)).location=(0,0,1.02); sfera('sparato',.3,bianco,g,(.75,.5,1.1)).location=(0,-.2,1.08)
        for dx in (-.13,.13): sfera('papillon',.1,mat('papillon','E63946',.4,coat=.5),g,(1.2,.6,.8)).location=(dx,-.36,1.46)
        sfera('nodo',.055,mat('papillon','E63946',.4,coat=.5),g).location=(0,-.38,1.46)
        t=s.t=gruppo('testa',g,Vector((0,0,1.92))); sfera('capo',.42,pelle,t,(1,.95,1)); sfera('capelli',.43,mat('capelli','2B2B2B',.35,coat=.5),t,(1.02,1,.8)).location=(0,.08,.16)
        s.occhi=[]
        for dx in (-.16,.16):
            sfera('occhio-o',.14,bianco,t).location=(dx,-.32,.08); p=sfera('pupilla-o',.07,mat('pupilla','111111',.2,coat=1),t); p.location=(dx,-.43,.08); s.occhi.append(p)
            sfera('sopr-o',.09,mat('capelli','2B2B2B',.35,coat=.5),t,(1.5,.5,.35)).location=(dx,-.36,.27)
            sfera('baffo',.1,mat('capelli','2B2B2B',.35,coat=.5),t,(1.7,.6,.55)).location=(dx*.75,-.4,-.13)
        sfera('naso-o',.075,mat('naso-o','E8A87C',.6),t).location=(0,-.43,-.03); s.bocca=sfera('bocca-o',.09,mat('bocca-o','5A1A1A',.6),t,(1.3,.5,1)); s.bocca.location=(0,-.37,-.24)
        s.br=[]
        for d in (-1,1):
            b=gruppo('spalla-o',g,Vector((d*.42,0,1.38))); cil('braccio-o','1B1B2F',.085,.62,b,.5).location=(0,0,-.31); sfera('mano-o',.12,pelle,b).location=(0,0,-.66); s.br.append(b)
        f=cubo('lista','FFFFFF',(.34,.03,.46),(0,-.12,-.72),s.br[0],.6,0,.01); cubo('molla','8A5A2B',(.38,.02,.5),(0,.02,0),f,.5,.2,0)
    def metti(s,salto=0,gira=0,parla=0,punta=0,guarda=0):
        """parla 0..1 = bocca, punta 0..1 = braccio destro teso a indicare, guarda = occhi a sinistra/destra"""
        s.g.location=(s.x,s.y,salto); s.g.rotation_euler=(0,0,gira); s.bocca.scale=(1.3,.5,.25+1.5*parla); s.t.rotation_euler=(.06*parla,0,guarda*.35)
        s.br[1].rotation_euler=(0,-(.15+2.1*punta),0); s.br[0].rotation_euler=(-.9,0,.25)
        for p in s.occhi: p.location.x=math.copysign(.16,p.location.x)+guarda*.04

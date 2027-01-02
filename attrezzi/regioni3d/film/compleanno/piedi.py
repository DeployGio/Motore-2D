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
        sfera('pon',rr*.26,mat('pon','FFFFFF',.6),o).location=(0,0,rr*1.15); return o
    def metti(s,x,y,z=0,salto=0,gira=0,piega=0,sc=1):
        """piedi a terra in (x, y, z); gira = verso destra/sinistra, piega = inchino in avanti"""
        o=s.r.ob; k=s.k*sc; o.scale=(k,k,k); o.rotation_euler=(math.pi/2-piega,0,gira); o.location=(x,y,z+salto+(s.gamba/s.k-s.y0)*k) if False else (x,y,z+salto+(-s.y0+s.gamba/s.k)*k)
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
    for riga,(zz,amp) in enumerate(((6.2,.9),(8.0,1.1))):      # due file di bandierine
        for i in range(26):
            x=-9+i*.72; q=(x+9)/18; y=6.3; z_=zz-amp*math.sin(q*math.pi)
            bpy.ops.mesh.primitive_cone_add(radius1=.3,depth=.55,vertices=3,location=(x,y,z_),rotation=(0,0,math.pi/2)); b=bpy.context.object; b.scale=(.25,1,1); b.rotation_euler=(math.pi,0,math.pi/2); b.data.materials.append(mat('band'+COLF[(i+riga)%6],COLF[(i+riga)%6],.5))
    for i in range(14):                                          # pois sulla parete
        s_=sfera('pois',.28,mat('pois','9377F0',.7),None,(1,.1,1)); s_.location=(rnd.uniform(-8,8),6.45,rnd.uniform(1.5,12))
def gradinata(file=3,largo=12):
    for i in range(1,file):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,1.45*i+.6,.45*i-.0)); g=bpy.context.object; g.scale=(largo,1.45,.9*i); g.data.materials.append(mat('gradino'+str(i),['FF9F1C','FF4D6D'][i%2],.5,coat=.3))
def tavolo_torta(y=-2.2):
    g=gruppo('tavolo',None,Vector((0,y,0))); cil('gamba','FFFFFF',.12,.9,g).location=(0,0,.45); cil('piano','FFFFFF',1.15,.08,g,.3,1).location=(0,0,.94); cil('tovaglia','FF4D6D',1.17,.03,g,.6,0).location=(0,0,.99)
    cil('pan','F3C98B',.8,.34,g,.7,0).location=(0,0,1.18); cil('crema','FFF4E0',.82,.08,g,.5).location=(0,0,1.38); cil('pan2','F3C98B',.55,.3,g,.7,0).location=(0,0,1.56); cil('glassa','FF6F91',.57,.08,g,.35,.6).location=(0,0,1.74)
    cil('pan3','F3C98B',.32,.26,g,.7,0).location=(0,0,1.9); cil('glassa3','FFF4E0',.34,.07,g,.35,.6).location=(0,0,2.06)
    for i in range(18):
        a=i*.349; sfera('ciuffo',.09,mat('panna','FFFFFF',.4),g).location=(.74*math.cos(a),.74*math.sin(a),1.45)
    for i in range(12):
        a=i*.5236; sfera('cil',.07,mat('ciliegia','D4143A',.25,coat=1),g).location=(.5*math.cos(a),.5*math.sin(a),1.82)
    fi=[]
    for i in range(7):
        a=i*2*math.pi/7; x,y_=.2*math.cos(a),.2*math.sin(a); cil('candela'+COLF[i%6],COLF[i%6],.03,.36,g,.4).location=(x,y_,2.27); f=sfera('fiamma',.06,em('fiamma','FFC23A',14),g,(1,1,1.9)); f.location=(x,y_,2.52); fi.append(f)
    return g,fi

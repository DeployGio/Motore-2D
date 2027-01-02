"""Pezzi della festa di compleanno: torta con candeline, cappellino, palloncini, coriandoli."""
import sys, os, math, random; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D,'..','..'))
from regioni3d import *
COLF=['FF4D6D','FFD23F','3DDC97','4D9DE0','C77DFF','FF9F1C','FFFFFF']
def em(nome,col,forza):
    m=mat(nome,col,.4); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=forza; return m
def cil(nome,col,r,h,p=None,ruv=.4,coat=.3):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=40); o=bpy.context.object; o.name=nome; bpy.ops.object.shade_smooth(); o.data.materials.append(mat(nome,col,ruv,coat=coat)); o.parent=p; return o
def gruppo(nome,p,loc):
    g=bpy.data.objects.new(nome,None); bpy.context.collection.objects.link(g); g.parent=p; g.location=loc; return g
# dove sta la torta rispetto agli occhi (dx, dy in unità della regione) e quanto è grande
POSTO={'Piemonte':(-.42,.28,1),'Valle d\'Aosta':(.2,.0,.55),'Liguria':(.42,.02,.7),'Lombardia':(.5,.1,1),'Trentino-Alto Adige':(.42,.1,.9),'Veneto':(-.45,-.05,.9),'Friuli-Venezia Giulia':(.3,.05,.7),
 'Emilia-Romagna':(.75,-.1,.95),'Marche':(.28,-.22,.75),'Toscana':(.45,.25,1),'Umbria':(.25,-.12,.65),'Lazio':(.45,-.18,.9),'Campania':(.42,-.2,.85),'Abruzzo':(.35,-.05,.8),'Molise':(.26,.0,.55),
 'Puglia':(.55,-.12,.95),'Basilicata':(.3,.05,.75),'Calabria':(.2,-.45,.75),'Sicilia':(.75,-.05,1.1),'Sardegna':(.0,-.75,1.1)}
def torta(r,nome,n=5):
    cx,cy=r.ob['centro']; dx,dy,k=POSTO[nome]; g=gruppo('torta-'+nome,r.ob,Vector((cx+dx,cy+dy,SP+.02))); g.scale=(k,k,k)
    cil('piatto','FFFFFF',.27,.02,g,.2,1).location=(0,0,.01)
    cil('pan','F3C98B',.22,.12,g,.7,0).location=(0,0,.08); cil('crema','FFF4E0',.225,.035,g,.5).location=(0,0,.155)
    cil('pan2','F3C98B',.16,.1,g,.7,0).location=(0,0,.22); cil('glassa','FF6F91',.165,.035,g,.35,.6).location=(0,0,.285)
    for i in range(10):
        a=i*.628; s=sfera('ciuffo',.035,mat('panna','FFFFFF',.4),g); s.location=(.2*math.cos(a),.2*math.sin(a),.185)
    fi=[]
    for i in range(n):
        a=i*2*math.pi/n+.3; x,y=.1*math.cos(a),.1*math.sin(a)
        c=cil('candela'+COLF[i%6],COLF[i%6],.016,.16,g,.4); c.location=(x,y,.38)
        f=sfera('fiamma',.03,em('fiamma','FFC23A',14),g,(1,1,1.9)); f.location=(x,y,.5); fi.append(f)
    return g,fi
def cappello(r,nome,i):
    rr=r.r; bpy.ops.mesh.primitive_cone_add(radius1=rr*.75,depth=rr*2.1,vertices=40); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('cap'+COLF[i%6],COLF[i%6],.4,coat=.4))
    o.parent=r.viso; o.location=(0,rr*2.0,rr*.1); o.rotation_euler=(math.radians(-62),0,.12)
    p=sfera('pon',rr*.22,mat('pon','FFFFFF',.6),o); p.location=(0,0,rr*1.08); return o
def palloncini(n=16,seme=3):
    rnd=random.Random(seme); out=[]; posti=[(-3.6,2.2),(-3.9,0.2),(-2.6,-1.2),(-1.6,-2.6),(0.2,-3.6),(2.6,-1.6),(3.6,.4),(3.3,2.6),(1.9,1.2),(-.9,-.6),(1.2,-2.4),(-3.2,-2.8),(4.2,-3.0),(-4.6,3.6),(2.6,4.0),(.8,2.9)]
    for i,(x,y) in enumerate(posti[:n]):
        c=COLF[i%6]; g=gruppo('pal',None,Vector((x,y,0))); b=sfera('b',.32,mat('pal'+c,c,.18,coat=1),g,(1,1,1.2)); b.location=(0,0,1.5+rnd.random()*.6)
        f=cil('filo','FFFFFF',.008,b.location.z,g,.6); f.location=(0,0,b.location.z/2); out.append((g,b,rnd.random()*6))
    return out
def coriandoli(n=260,seme=5):
    rnd=random.Random(seme); out=[]
    for i in range(n):
        bpy.ops.mesh.primitive_plane_add(size=.07); o=bpy.context.object; o.data.materials.append(mat('cor'+COLF[i%7],COLF[i%7],.5)); o.location=(rnd.uniform(-5,5),rnd.uniform(-5.5,5),rnd.uniform(.5,4)); o.rotation_euler=(rnd.random()*6,rnd.random()*6,rnd.random()*6); out.append((o,rnd.random()*6,rnd.uniform(.5,1.1)))
    return out

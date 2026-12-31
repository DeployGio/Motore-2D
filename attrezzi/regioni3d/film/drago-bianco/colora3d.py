"""Mondo "libro da colorare": tutto bianco coi contorni neri, e il colore che arriva a colpi di matita.
Ogni materiale appartiene a un gruppo: 'sempre' (gia' colorato), 'mondo' (si colora dentro le sfere MONDO), oppure un riempimento con nome (0-1) lungo la x di un oggetto."""
import bpy, bmesh, math, random
from mathutils import Vector
C=bpy.context; D=bpy.data
STILE='fumetto'   # 'fumetto' contorno sempre | 'giocattolo' il contorno sparisce dove arriva il colore | 'pastello' grana di pastello
def rgb(h): 
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in v)+(1,)
def pulisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
class G:   # nodi in fila
    def __init__(s,t): s.t=t
    def n(s,tipo,**k):
        x=s.t.nodes.new(tipo)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def m(s,op,a,b=0.,c=None):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.t.links.new(v,x.inputs[i])
        return x.outputs[0]
GR={}; VAL={}; MAT={}; NERI={}; SPESSO=1.
def _gruppo(nome):
    t=D.node_groups.new('f_'+nome,'ShaderNodeTree'); t.interface.new_socket('Fac',in_out='OUTPUT',socket_type='NodeSocketFloat'); g=G(t); o=g.n('NodeGroupOutput'); return t,g,o
def gruppo_mondo(n=3):
    t,g,o=_gruppo('mondo'); p=g.n('ShaderNodeNewGeometry').outputs['Position']; r=g.n('ShaderNodeTexNoise'); r.inputs['Scale'].default_value=.9; r.inputs['Detail'].default_value=2; t.links.new(p,r.inputs['Vector'])
    tot=0.; VAL['mondo']=[]
    for i in range(n):
        c=g.n('ShaderNodeCombineXYZ'); d=g.n('ShaderNodeVectorMath',operation='DISTANCE'); t.links.new(p,d.inputs[0]); t.links.new(c.outputs[0],d.inputs[1]); R=g.n('ShaderNodeValue'); R.outputs[0].default_value=-9
        x=g.m('LESS_THAN',g.m('ADD',d.outputs['Value'],g.m('MULTIPLY',r.outputs[0],3.)),R.outputs[0]); tot=x if i==0 else g.m('MAXIMUM',tot,x); VAL['mondo'].append((c,R))
    t.links.new(tot,o.inputs[0]); GR['mondo']=t
def sfera(i,c,r):
    q,R=VAL['mondo'][i]
    for k in range(3): q.inputs[k].default_value=c[k]
    R.outputs[0].default_value=r+1.5
def gruppo_matita(nome,ogg,x0,x1,passo=5.,amp=.5):
    """riempimento a zig-zag di matita lungo la x locale di ogg, da x0 a x1"""
    t,g,o=_gruppo(nome); c=g.n('ShaderNodeTexCoord',object=ogg); s=g.n('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Object'],s.inputs[0]); v=g.n('ShaderNodeValue'); v.outputs[0].default_value=0
    z=g.m('PINGPONG',g.m('ADD',g.m('MULTIPLY',s.outputs[2],passo),g.m('MULTIPLY',s.outputs[0],1.2)),1.); f=g.m('ADD',g.m('MULTIPLY',v.outputs[0],x1-x0+amp*2),x0-amp)
    t.links.new(g.m('LESS_THAN',g.m('ADD',s.outputs[0],g.m('MULTIPLY',z,amp)),f),o.inputs[0]); GR[nome]=t; VAL[nome]=v
def riempi(nome,v): VAL[nome].outputs[0].default_value=v
def mat(col,gr='sempre',base='#F6F3EC',luce=.1):
    k=(col,gr,base,luce)
    if k in MAT: return MAT[k]
    m=D.materials.new(col+gr); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); g=G(t); out=g.n('ShaderNodeOutputMaterial'); b=g.n('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.25; t.links.new(b.outputs[0],out.inputs[0])
    if gr=='sempre': b.inputs['Base Color'].default_value=rgb(col); b.inputs['Emission Color'].default_value=rgb(col)
    else:
        x=g.n('ShaderNodeMix',data_type='RGBA'); f=g.n('ShaderNodeGroup'); f.node_tree=GR[gr]; t.links.new(f.outputs[0],x.inputs[0]); x.inputs[6].default_value=rgb(base); x.inputs[7].default_value=rgb(col); t.links.new(x.outputs[2],b.inputs['Base Color']); t.links.new(x.outputs[2],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=luce; m['gr']=gr
    if STILE=='giocattolo' and col!=INK:
        b.inputs['Roughness'].default_value=.42; b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.25
    if STILE=='pastello' and col not in (INK,'#FFFFFF'):   # tratti di pastello: la carta si vede fra un segno e l'altro
        c=g.n('ShaderNodeTexCoord'); mp=g.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(16,16,2.6); mp.inputs['Rotation'].default_value=(0,.7,0); t.links.new(c.outputs['Object'],mp.inputs[0]); nn=g.n('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=1.5; nn.inputs['Detail'].default_value=5; nn.inputs['Roughness'].default_value=.75; t.links.new(mp.outputs[0],nn.inputs['Vector'])
        h=g.m('MULTIPLY',g.m('SMOOTH_MIN',g.m('MAXIMUM',g.m('MULTIPLY',g.m('SUBTRACT',nn.outputs[0],.52),6.),0.),1.,.05),.62); y=g.n('ShaderNodeMix',data_type='RGBA'); t.links.new(h,y.inputs[0]); y.inputs[7].default_value=rgb('#FFF8EA')
        if gr=='sempre': y.inputs[6].default_value=rgb(col)
        else: t.links.new(x.outputs[2],y.inputs[6])
        t.links.new(y.outputs[2],b.inputs['Base Color']); t.links.new(y.outputs[2],b.inputs['Emission Color']); b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=0
    MAT[k]=m; return m
def nero(gr):
    if gr in NERI: return NERI[gr]
    m=D.materials.new('contorno'+gr); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); g=G(t); o=g.n('ShaderNodeOutputMaterial'); e=g.n('ShaderNodeEmission'); e.inputs[0].default_value=rgb('#1B1A24' if STILE!='pastello' else '#4A3430'); tr=g.n('ShaderNodeBsdfTransparent'); x=g.n('ShaderNodeMixShader'); lp=g.n('ShaderNodeLightPath')
    # visibile solo alla camera e solo da dentro: cosi' resta il bordo
    f=g.m('MAXIMUM',g.n('ShaderNodeNewGeometry').outputs['Backfacing'],g.m('SUBTRACT',1.,lp.outputs['Is Camera Ray']))
    if STILE=='giocattolo' and gr!='sempre': q=g.n('ShaderNodeGroup'); q.node_tree=GR[gr]; f=g.m('MAXIMUM',f,q.outputs[0])
    t.links.new(f,x.inputs[0]); t.links.new(e.outputs[0],x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); NERI[gr]=m; return m
def vuoto(nome,loc=(0,0,0),pad=None):
    o=D.objects.new(nome,None); C.collection.objects.link(o); o.location=loc; o.parent=pad; return o
def _fine(o,m,pad,loc,rot,bordo,liscio=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if liscio:
        for p in o.data.polygons: p.use_smooth=True
    gr=m.get('gr','sempre')
    if bordo and not (STILE=='giocattolo' and gr=='sempre'):
        o.data.materials.append(nero(gr)); s=o.modifiers.new('b','SOLIDIFY'); s.thickness=bordo*(1.7 if gr=='mondo' else 1); s.offset=1; s.use_flip_normals=True; s.material_offset=1; s.use_rim=False
    o.parent=pad; o.location=loc; o.rotation_euler=rot; return o
def _prim(tipo,**k):   # come bpy.ops.mesh.primitive_*, ma senza aggiornare tutta la scena ogni volta (mondi grandi: minuti in meno)
    b=bmesh.new(); getattr(bmesh.ops,tipo)(b,**k); e=D.meshes.new('m'); b.to_mesh(e); b.free(); o=D.objects.new('m',e); C.collection.objects.link(o); return o
def palla(loc,sc,m,pad=None,rot=(0,0,0),bordo=.03,seg=28):
    if isinstance(sc,(int,float)): sc=(sc,)*3
    o=_prim('create_uvsphere',u_segments=seg,v_segments=seg*2//3,radius=1)
    for v in o.data.vertices: v.co=(v.co.x*sc[0],v.co.y*sc[1],v.co.z*sc[2])
    return _fine(o,m,pad,loc,rot,bordo)
def bastone(a,b,r1,r2,m,pad=None,bordo=.03,seg=20):
    """capsula da a a b con raggi diversi"""
    a,b=Vector(a),Vector(b); L=(b-a).length; vs=[];fs=[]; an=[(-math.pi/2+math.pi/2*i/6) for i in range(7)]; pr=[(r1*math.cos(x),r1*math.sin(x)) for x in an]+[(r2*math.cos(-x),L+r2*math.sin(-x)) for x in reversed(an)]
    for r,z in pr:
        for k in range(seg): vs.append((max(r,1e-4)*math.cos(2*math.pi*k/seg),max(r,1e-4)*math.sin(2*math.pi*k/seg),z))
    for i in range(len(pr)-1):
        for k in range(seg): fs.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    e=D.meshes.new('b'); e.from_pydata(vs,[],fs); e.update(); o=D.objects.new('bastone',e); C.collection.objects.link(o); q=Vector((0,0,1)).rotation_difference((b-a).normalized() if L>1e-6 else Vector((0,0,1)))
    return _fine(o,m,pad,a,q.to_euler(),bordo)
def scatola(loc,d,m,pad=None,rot=(0,0,0),r=.08,bordo=.035):
    o=_prim('create_cube',size=1)
    for v in o.data.vertices: v.co=(v.co.x*d[0],v.co.y*d[1],v.co.z*d[2])
    b=o.modifiers.new('s','BEVEL'); b.width=min(r,min(d)*.45); b.segments=3; return _fine(o,m,pad,loc,rot,bordo)
def cono(loc,r1,r2,h,m,pad=None,rot=(0,0,0),bordo=.03,v=28,r=0):
    o=_prim('create_cone',cap_ends=True,cap_tris=False,segments=v,radius1=r1,radius2=r2,depth=h)
    if r: b=o.modifiers.new('s','BEVEL'); b.width=r; b.segments=3
    return _fine(o,m,pad,loc,rot,bordo,liscio=v>8)
def fondi(parti,m,pad,loc=(0,0,0),vox=.05,bordo=.035,giri=10):
    """unisce piu' forme in una sola pelle morbida"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in parti:
        for x in list(o.modifiers): o.modifiers.remove(x)
        o.select_set(True)
    C.view_layer.objects.active=parti[0]; bpy.ops.object.join(); o=C.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=vox; s=o.modifiers.new('l','SMOOTH'); s.iterations=giri; s.factor=.5
    bpy.ops.object.modifier_apply(modifier='r'); bpy.ops.object.modifier_apply(modifier='l'); return _fine(o,m,pad,loc,(0,0,0),bordo)
def filo(punti,r,m,pad=None,loc=(0,0,0)):
    c=D.curves.new('f','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(punti)-1)
    for p,q in zip(s.points,punti): p.co=(*q,1)
    s.use_endpoint_u=True; s.order_u=3; o=D.objects.new('filo',c); C.collection.objects.link(o); c.materials.append(m); o.parent=pad; o.location=loc; return o
INK='#1B1A24'
class Faccia:
    """occhi e bocca davanti (-y) a una testa. occhi(apri, sx, sz) bocca(0-1) sorriso"""
    def __init__(s,pad,dx,y,z,r,by,bz,bl,iride='#5A3A22',gr=None,iride_gr='sempre'):
        s.o=[];s.r=r; ink=mat(INK,luce=0)
        for k in (-1,1):
            e=vuoto('occhio',(k*dx,y,z),pad); palla((0,0,0),(r*.86,r*.5,r*1.08),mat('#FFFFFF'),e,bordo=r*.14)
            p=vuoto('pup',(0,-r*.36,0),e); palla((0,0,0),(r*.56,r*.22,r*.7),ink,p,bordo=0); palla((r*.2,-r*.17,r*.26),(r*.19,r*.1,r*.22),mat('#FFFFFF',luce=1),p,bordo=0); ch=filo([(-r*.85,.02,r*.12),(-r*.4,-.03,-r*.3),(r*.4,-.03,-r*.3),(r*.85,.02,r*.12)],r*.15,ink,pad,(k*dx,y-r*.28,z)); s.o.append((e,p,k,ch))
        s.so=[]
        for k in (-1,1): s.so.append((filo([(-r*.7,0,-.02),(0,-r*.12,r*.18),(r*.7,0,-.02)],r*.13,ink,pad,(k*dx,y-r*.2,z+r*1.55)),z+r*1.55,k))
        s.su=filo([(-bl,.02,bl*.25),(-bl*.5,-.03,-bl*.35),(bl*.5,-.03,-bl*.35),(bl,.02,bl*.25)],r*.13,ink,pad,(0,by,bz))
        s.b=vuoto('bocca',(0,by+.01,bz-bl*.12),pad); palla((0,0,0),(bl*.72,bl*.24,bl*.75),mat('#7A1F33',luce=.1),s.b,bordo=r*.13); palla((0,-bl*.1,-bl*.38),(bl*.42,bl*.2,bl*.3),mat('#FF7C8F'),s.b,bordo=0)
    def occhi(s,apri=1,sx=0,sz=0,grandi=1):
        for i,(e,p,k,ch) in enumerate(s.o):
            a=apri[i] if isinstance(apri,(tuple,list)) else apri; giu=a<.2; ch.hide_render=not giu
            for o in list(e.children)+list(p.children): o.hide_render=giu
            e.scale=(grandi,1,max(.2,a)*grandi); p.location=(sx*s.r*.26,-s.r*.36,sz*s.r*.3)
    def ciglia(s,su=0,piega=0):
        for o,z,k in s.so: o.location.z=z+su*s.r; o.rotation_euler=(0,(piega-.14)*k,0)
    def bocca(s,a=0,larga=1):
        s.su.hide_render=a>.06; s.b.hide_render=a<=.06
        for c in s.b.children: c.hide_render=a<=.06
        s.b.scale=(larga*(.7+.3*a),1,max(.08,a))
class Bimbo:
    """alto circa 1.75. L/R = braccia (x avanti/dietro, y di lato)"""
    def __init__(s,nome):
        s.root=vuoto(nome); f=nome=='nina'; s.pelle='#FFD0AE' if f else '#B9774A'; P=mat(s.pelle,'viso_'+nome) if 'viso_'+nome in GR else mat(s.pelle); s.P=P
        s.busto=vuoto('busto',(0,0,.42),s.root); v1=mat('#FFC928') if f else mat('#3C7BEA'); v2=mat('#FF6FA0') if f else mat('#FF5A4E'); sc=mat('#FF4F64') if f else mat('#FFFFFF')
        if f: cono((0,0,.22),.36,.17,.5,v1,s.busto,r=.05); palla((0,0,.42),(.2,.17,.14),v1,s.busto)
        else: bastone((0,0,.1),(0,0,.4),.235,.19,v2,s.busto); bastone((0,0,.06),(0,0,.2),.25,.235,v1,s.busto); [bastone((k*.12,-.2,.2),(k*.12,-.17,.44),.035,.035,v1,s.busto,bordo=.015) for k in (-1,1)]
        s.g=[]
        for k in (-1,1):
            g=vuoto('gamba',(k*.12,0,.05),s.busto); bastone((0,0,0),(0,0,-.3),.085,.08,P if f else v1,g); palla((0,-.05,-.36),(.11,.17,.09),sc,g); s.g.append(g)
        s.a=[]
        for k in (-1,1):
            a=vuoto('braccio',(k*.2,0,.42),s.busto); bastone((0,0,0),(k*.03,0,-.3),.075,.065,v1 if f else v2,a); palla((k*.035,-.01,-.37),.09,P,a); s.a.append(a)
        s.testa=vuoto('testa',(0,0,.56),s.busto); T=s.testa; palla((0,0,.4),(.47,.42,.43),P,T,seg=36)
        for k in (-1,1): palla((k*.46,.02,.36),(.08,.06,.1),P,T)
        palla((0,-.43,.33),(.05,.05,.045),P,T,bordo=.018)
        for k in (-1,1): palla((k*.29,-.335,.24),(.085,.03,.055),mat('#FF9C9C' if f else '#E0704E'),T,bordo=0,rot=(0,0,k*.7))
        h=mat('#F0782A') if f else mat('#33222B')
        if f:
            palla((0,.09,.5),(.49,.42,.42),h,T,seg=36)
            for k in (-1,1): palla((k*.56,.08,.5),(.09,.09,.09),mat('#FF4F8B'),T); bastone((k*.62,.08,.46),(k*.78,.08,.12),.16,.07,h,T)
            for x in (-.2,0,.2): palla((x,-.27,.73),(.15,.12,.12),h,T,bordo=.02,rot=(.5,0,-x*2))
        else:
            random.seed(4)
            for i in range(34):
                a=i*2.399; u=1-i/33*1.0; q=Vector((math.sqrt(1-u*u)*math.cos(a)*.44,math.sqrt(1-u*u)*math.sin(a)*.4+.06,u*.42+.47))
                if q.y<-.12 and q.z<.68: continue
                palla(q,.15+.03*random.random(),h,T,bordo=.022,seg=16)
        s.f=Faccia(T,.165,-.385,.4,.115,-.415,.2,.1)
    def metti(s,x,y,z=0,giro=0): s.root.location=(x,y,z); s.root.rotation_euler=(0,0,giro)
    def braccia(s,L=(0,0),R=(0,0)):   # (avanti, fuori): 0 = lungo il corpo, 2.6 = in alto
        s.a[0].rotation_euler=(-L[0],L[1],0); s.a[1].rotation_euler=(-R[0],-R[1],0)
    def gambe(s,a=0,b=0): s.g[0].rotation_euler=(-a,0,0); s.g[1].rotation_euler=(-b,0,0)
    def capo(s,giu=0,lato=0,piega=0): s.testa.rotation_euler=(giu,piega,lato)
    def salto(s,h,k=0): s.root.location.z+=h; s.busto.scale=(1-k*.5,1-k*.5,1+k)
class Insetto:
    """Lalla la coccinella e Mina la farfalla (alte circa 1.8). Stessi comandi di Bimbo; ali(a) apre e batte le ali"""
    def __init__(s,nome):
        L=nome=='lalla'; s.root=vuoto(nome); s.busto=vuoto('busto',(0,0,.42),s.root); B=s.busto; ink=mat('#26222E'); pelle=mat('#FFD9BD'); rosso=mat('#F0323C')
        ab=mat('#A6DB3A') if L else mat('#FFC72E'); arti=ink if L else pelle; scarpe=mat('#F0323C') if L else mat('#FF8A2B')
        cono((0,0,.2),.35,.17,.5,ab,B,r=.05); palla((0,0,.42),(.2,.17,.14),ab,B)
        for k in range(9):   # colletto a petali
            a=2*math.pi*k/9; palla((.15*math.cos(a),.13*math.sin(a),.5),(.085,.075,.045),mat('#FFFFFF'),B,seg=16)
        s.g=[]
        for k in (-1,1):
            g=vuoto('gamba',(k*.12,0,.05),B); bastone((0,0,0),(0,0,-.3),.08,.075,arti,g); palla((0,-.05,-.36),(.115,.17,.09),scarpe,g); s.g.append(g)
        s.a=[]
        for k in (-1,1):
            a=vuoto('braccio',(k*.2,0,.42),B); palla((k*.01,0,-.03),(.11,.1,.1),ab,a); bastone((0,0,0),(k*.03,0,-.3),.07,.062,arti,a); palla((k*.035,-.01,-.37),.088,arti,a); s.a.append(a)
        s.al=[]
        for k in (-1,1):
            w=vuoto('ala',(k*.05,.17,.42),B); s.al.append((w,k))
            if L:   # elitre rosse coi punti neri
                palla((k*.19,.13,-.17),(.27,.21,.4),rosso,w,seg=36)
                for x,z,r in ((.24,.05,.075),(.36,-.17,.07),(.17,-.24,.08),(.26,-.44,.06)):
                    q=Vector(((x-.19)/.27,0,(z+.17)/.4)); y=math.sqrt(max(0,1-q.x**2-q.z**2)); n=Vector((q.x/.27,y/.21,q.z/.4)).normalized(); palla((k*x,.13+.21*y,z),(r,r,.02),ink,w,rot=Vector((n.x*k,n.y,n.z)).to_track_quat('Z','Y').to_euler(),bordo=0,seg=18)
            else:
                for x,z,rx,rz,c,c2 in ((.5,.33,.44,.36,'#FF8A2B','#FFD34D'),(.4,-.22,.31,.29,'#3FA9F5','#B07CFF')):
                    palla((k*x,.05,z),(rx,.035,rz),mat(c),w,rot=(0,-k*.5,0)); palla((k*x,.045,z),(rx*.6,.045,rz*.6),mat(c2),w,rot=(0,-k*.5,0)); palla((k*(x+rx*.55),.045,z+rz*.5),(.06,.05,.06),mat('#FFFFFF'),w,seg=14)
        s.testa=vuoto('testa',(0,0,.56),B); T=s.testa; palla((0,0,.4),(.48,.43,.44),pelle,T,seg=36)
        h=ink if L else mat('#FFC94A')
        palla((0,.085,.47),(.505,.44,.455),h,T,seg=40)
        if not L:
            for x in (-.24,-.08,.08,.24): palla((x,-.29+abs(x)*.12,.71-abs(x)*.2),(.13,.12,.1),h,T,rot=(.5,0,-x*2.2))
            for k in (-1,1):
                for i in range(4): palla((k*(.5+.035*i),.02,.24-.17*i),(.115-.012*i,.1,.115),h,T,seg=18)
                palla((k*.62,.02,-.42),(.07,.06,.06),mat('#FF5FA0'),T,seg=14)
        for k in (-1,1): filo([(k*.17,.02,.86),(k*.2,-.02,1.08),(k*.33,-.1,1.2)],.022,ink,T); palla((k*.34,-.11,1.22),.07,rosso if L else mat('#FF8A2B'),T,seg=18)
        palla((0,-.435,.31),(.045,.04,.04),mat('#FFB999'),T)
        for k in (-1,1): palla((k*.295,-.34,.24),(.09,.03,.06),mat('#FF8F95'),T,bordo=0,rot=(0,0,k*.7))
        s.f=Faccia(T,.165,-.395,.4,.12,-.425,.2,.1)
    def ali(s,a):
        for w,k in s.al: w.rotation_euler=(0,-k*a*.9,-k*a*.5) if len(w.children)<7 and False else (0,-k*a*.55,k*a*.9)
Insetto.metti=Bimbo.metti; Insetto.braccia=Bimbo.braccia; Insetto.gambe=Bimbo.gambe; Insetto.capo=Bimbo.capo; Insetto.salto=Bimbo.salto
class Drago:
    """root = appiattibile (scala y: 0.02 disegno, 1 vivo); corpo = girato di tre quarti. Alto circa 3."""
    def __init__(s):
        s.root=vuoto('drago'); s.gira=vuoto('gira',(0,0,0),s.root)
        for n in ('verde','giallo','rosso'): gruppo_matita(n,s.root,-2.1,2.1)
        V=mat('#4CCB5F','verde'); g=mat('#FFDD55','giallo'); r=mat('#FF5A6A','rosso'); ar=mat('#FF9A3C','giallo'); s.V=V
        s.corpo=vuoto('corpo',(0,0,0),s.gira); B=s.corpo
        fondi([palla((0,0,.95),(.82,.72,.9),V),palla((0,.05,1.6),(.52,.48,.5),V),palla((0,.55,.5),(.55,.6,.42),V)],V,B)
        palla((0,-.2,.98),(.62,.58,.72),g,B,seg=36,bordo=.02)
        for z in (.62,.92,1.22): filo([(-.36,-.66,z),(0,-.84,z-.05),(.36,-.66,z)],.014,mat(INK,luce=0),B)
        s.coda=[];p=B
        for i in range(5):
            q=vuoto('coda',(0,.95,.35) if i==0 else (0,.36,0),p); bastone((0,0,0),(0,.36,0),.34-.055*i,.29-.055*i,V,q); s.coda.append(q); p=q
            cono((0,.18,.36-.055*i),.13-.012*i,.01,.24,ar,q,v=16)
        cono((0,.52,0),.24,.01,.42,r,p,rot=(-math.pi/2,0,0),v=16)
        s.piedi=[]
        for k in (-1,1):
            e=vuoto('piede',(k*.52,-.32,.2),B); palla((0,0,0),(.3,.42,.22),V,e)
            for x in (-.14,0,.14): palla((x,-.38,-.05),(.07,.09,.07),g,e,bordo=.018)
            s.piedi.append(e)
        s.a=[]
        for k in (-1,1):
            a=vuoto('braccio',(k*.55,-.25,1.5),B); bastone((0,0,0),(k*.12,-.25,-.32),.16,.13,V,a); palla((k*.13,-.29,-.38),.17,V,a); s.a.append(a)
        s.ali=[]
        for k in (-1,1):
            a=vuoto('ala',(k*.3,.42,1.55),B); pr=[(0,0),(.3,.5),(.62,.86),(1.05,1.08),(1.5,1.1)]
            for (x0,z0),(x1,z1) in (((1.5,1.1),(1.42,.42)),((1.42,.42),(1.02,-.06)),((1.02,-.06),(.45,-.3))):   # smerli tondi
                for u in (.2,.4,.6,.8,1): q=math.sin(math.pi*u)*.13; pr.append((x0+(x1-x0)*u-q,z0+(z1-z0)*u+q*.8))
            e=D.meshes.new('ala'); e.from_pydata([(k*x,0,z) for x,z in pr],[],[tuple(range(len(pr)))]); o=D.objects.new('ala',e); C.collection.objects.link(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.09; so.offset=0; be=o.modifiers.new('v','BEVEL'); be.width=.04; be.segments=3; _fine(o,r,a,(0,0,0),(0,0,0),.035,False)
            bastone((0,0,0),(k*.62,0,.86),.09,.07,V,a); bastone((k*.62,0,.86),(k*1.5,0,1.1),.07,.05,V,a); s.ali.append((a,k))
        s.testa=vuoto('testa',(0,-.05,1.95),B); T=s.testa
        fondi([palla((0,0,.55),(.72,.64,.62),V),palla((0,-.52,.36),(.5,.42,.36),V)],V,T,vox=.04)
        for k in (-1,1):
            palla((k*.2,-.91,.5),(.055,.04,.07),mat(INK,luce=0),T,bordo=0,rot=(0,0,k*.35))
            bastone((k*.34,.08,1.05),(k*.5,.16,1.42),.13,.05,g,T); bastone((k*.66,.12,.6),(k*1.02,.16,.78),.14,.04,V,T)
            palla((k*.5,-.55,.28),(.11,.04,.075),mat('#FF9C8A','rosso'),T,bordo=0,rot=(0,0,k*.75))
        for i in range(4): cono((0,.02+.2*i,1.16-.1*i-.04*i*i),.13,.01,.26,ar,T,rot=(-.35*i,0,0),v=16)
        s.f=Faccia(T,.3,-.5,.78,.215,-.93,.24,.2)
    def ali(s,a): pass
    def vola(s,a):
        for o,k in s.ali: o.rotation_euler=(0,-k*a,k*.35)
    def scod(s,t,f=.16):
        for i,o in enumerate(s.coda): o.rotation_euler=(.1 if i else 0,0,f*math.sin(t*4-i*.7)+.12)
class Tartaruga:
    """guarda verso -y, lunga: si disegna quasi di profilo"""
    def __init__(s):
        s.root=vuoto('tarta'); s.gira=vuoto('g',(0,0,0),s.root); gruppo_matita('tarta',s.root,-2,2); V=mat('#7BD66B','tarta'); G_=mat('#E8963C','tarta'); g=mat('#FFE08A','tarta'); m2=mat('#C96F2E','tarta'); B=s.gira
        palla((0,0,.55),(.82,1.08,.86),G_,B,seg=40); palla((0,0,.5),(.95,1.22,.17),g,B,seg=40)
        for a,e,q in [(k*math.pi/3,.42,.27) for k in range(6)]+[(k*math.pi/2+.5,.98,.21) for k in range(4)]+[(0,1.57,.18)]:
            n=Vector((math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e))); pt=Vector((n.x*.82,n.y*1.08,.55+n.z*.86)); nn=Vector((n.x/.82,n.y/1.08,n.z/.86)).normalized(); palla(pt,(q,q,.03),m2,B,rot=nn.to_track_quat('Z','Y').to_euler(),bordo=.022,seg=6 if q>.2 else 20)
        for x in (-.55,.55):
            for y in (-.62,.68): bastone((x,y,.38),(x*1.05,y,.12),.23,.24,V,B)
        bastone((0,-.95,.5),(0,-1.4,.85),.24,.21,V,B); cono((0,1.32,.42),.13,.01,.42,V,B,rot=(-1.75,0,0),v=16)
        s.testa=vuoto('t',(0,-1.5,.75),B); palla((0,0,.38),(.46,.46,.44),V,s.testa,seg=36); palla((0,-.3,.26),(.33,.27,.24),V,s.testa,seg=30,bordo=.02); s.f=Faccia(s.testa,.2,-.33,.52,.15,-.56,.24,.13)
class Matita:
    def __init__(s,col,L=2.6):
        s.root=vuoto('matita'); m=mat(col); bastone((0,0,.62),(0,0,.63),.02,.02,m,s.root,bordo=0); cono((0,0,.1),.0,.075,.2,m,s.root,v=18); cono((0,0,.36),.075,.2,.34,mat('#F3CFA0'),s.root,v=18); cono((0,0,.53+L/2),.2,.2,L,m,s.root,v=6); cono((0,0,.53+L+.08),.2,.2,.16,mat('#C9CED8'),s.root,v=18); palla((0,0,.53+L+.22),(.2,.2,.17),mat('#FF8FA8'),s.root)
def casa(x,y,giro,col,tetto,w=2.2,d=2.,h=2.2,tipo=0):
    r=vuoto('casa',(x,y,0)); r.rotation_euler=(0,0,giro); M=lambda c:mat(c,'mondo'); scatola((0,0,h/2),(w,d,h),M(col),r)
    if tipo==0:
        o=_prim('create_cone',cap_ends=True,cap_tris=False,segments=4,radius1=1,radius2=0,depth=1)
        for v in o.data.vertices: a=v.co.copy(); q=Vector((a.x*math.cos(.785)-a.y*math.sin(.785),a.x*math.sin(.785)+a.y*math.cos(.785),a.z)); v.co=(q.x*w*.86,q.y*d*.86,q.z*1.25)
        b=o.modifiers.new('s','BEVEL'); b.width=.07; b.segments=3; _fine(o,M(tetto),r,(0,0,h+.6),(0,0,0),.035); scatola((w*.26,-.1,h+.75),(.28,.28,.7),M('#F2A07B'),r)
    elif tipo==1: palla((0,0,h),(w*.56,d*.56,.95),M(tetto),r); palla((0,0,h+1.0),.13,M('#FFD34D'),r)
    else:
        scatola((0,0,h+.12),(w*1.12,d*1.12,.26),M(tetto),r)
        for k in range(5): scatola((-w*.46+w*.23*k,-d*.56,h+.35),(.26,.2,.3),M(tetto),r,r=.05)
    f=-d/2-.02; scatola((-w*.22,f,.55),(.6,.1,1.1),M('#8E5BD0' if tipo else '#C9653F'),r,bordo=.025); palla((-w*.22+.18,f-.08,.55),.045,M('#FFD34D'),r,bordo=.015)
    for px,pz in ((w*.24,.95),(-w*.22,h-.45),(w*.24,h-.45)):
        if pz<1.4 and px<0: continue
        scatola((px,f,pz),(.58,.08,.56),M('#8FD9FF'),r,bordo=.025); scatola((px,f-.05,pz),(.05,.06,.56),M('#FFFFFF'),r,r=.01,bordo=.01); scatola((px,f-.05,pz),(.58,.06,.05),M('#FFFFFF'),r,r=.01,bordo=.01); scatola((px,f-.1,pz-.34),(.68,.2,.09),M('#FFFFFF'),r,r=.03,bordo=.02)
    if tipo!=1:
        for i in range(5): palla((w*.24-.24+.12*i,f-.16,.95-.24),.075,M(['#FF6FA0','#FFD34D','#FF5A4E'][i%3]),r,bordo=.015,seg=12)
def albero(x,y,s=1,col='#6CCF5A',tipo=0):
    r=vuoto('albero',(x,y,0)); r.scale=(s,s,s); M=lambda c:mat(c,'mondo'); bastone((0,0,0),(0,0,.9),.15,.11,M('#A9713F'),r)
    if tipo==0: palla((0,0,1.55),(.75,.7,.75),M(col),r); palla((-.5,-.1,1.3),.42,M(col),r); palla((.5,-.15,1.35),.45,M(col),r); [palla((a,-.66,b),.08,M('#FF5A4E'),r,bordo=.018,seg=12) for a,b in ((-.2,1.7),(.25,1.45),(.05,2.0))]
    else:
        for i in range(3): cono((0,0,1.0+.5*i),.75-.17*i,.05,.85,M(col),r,r=.04)
def nuvola(x,y,z,s=1):
    r=vuoto('nuvola',(x,y,z)); r.scale=(s,s,s); m=mat('#FFFFFF',luce=.55); fondi([palla((0,0,0),(1.3,.7,.6),m),palla((-1.1,0,-.12),(.8,.6,.45),m),palla((1.2,0,-.1),(.9,.6,.5),m),palla((.3,0,.45),(.8,.6,.6),m)],m,r,vox=.12,bordo=.07); return r
def libro(z0=.45):
    """il libro gigante in piedi, pagine larghe 5 e alte 4.6, disegno sul piano y=0"""
    r=vuoto('libro',(0,.2,z0)); scatola((0,.22,2.25),(5.9,.22,5.0),mat('#7A5CF0'),r,r=.12)
    for k in (-1,1): scatola((k*1.42,.06,2.25),(2.78,.2,4.7),mat('#FFFFFF',luce=.3),r,r=.1,bordo=.03)
    scatola((0,.1,-.25),(6.2,1.0,.42),mat('#D9A066','mondo'),r)
    return r
def scena(res,camp=12):
    s=C.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=camp; s.cycles.use_adaptive_sampling=False; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.max_bounces=3; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=1; s.cycles.transparent_max_bounces=12; s.cycles.caustics_reflective=False
    s.render.use_persistent_data=True; s.render.resolution_x=res; s.render.resolution_y=res*16//9; s.view_settings.view_transform='Standard'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
    w=D.worlds.new('w'); s.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); g=G(t); o=g.n('ShaderNodeOutputWorld'); b=g.n('ShaderNodeBackground'); luce=g.n('ShaderNodeBackground'); luce.inputs[0].default_value=rgb('#EAF0FF'); luce.inputs[1].default_value=.55; mx=g.n('ShaderNodeMixShader'); lp=g.n('ShaderNodeLightPath')
    c=g.n('ShaderNodeTexCoord'); sp=g.n('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Generated'],sp.inputs[0]); no=g.n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.; t.links.new(c.outputs['Generated'],no.inputs['Vector']); v=g.n('ShaderNodeValue'); v.outputs[0].default_value=-1; VAL['cielo']=v
    f=g.m('LESS_THAN',g.m('ADD',sp.outputs[2],g.m('MULTIPLY',no.outputs[0],.5)),v.outputs[0]); cr=g.n('ShaderNodeMix',data_type='RGBA'); t.links.new(g.m('MULTIPLY',sp.outputs[2],1.7),cr.inputs[0]); cr.inputs[6].default_value=rgb('#C9F0FF'); cr.inputs[7].default_value=rgb('#3FA9F5')
    x=g.n('ShaderNodeMix',data_type='RGBA'); t.links.new(f,x.inputs[0]); x.inputs[6].default_value=rgb('#FBF8F1'); t.links.new(cr.outputs[2],x.inputs[7]); t.links.new(x.outputs[2],b.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(luce.outputs[0],mx.inputs[1]); t.links.new(b.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    l=D.lights.new('sole','SUN'); l.energy=2.2; l.angle=.12; l.color=(1,.95,.87); q=D.objects.new('sole',l); C.collection.objects.link(q); q.rotation_euler=(math.radians(48),0,math.radians(-32))
    k=D.cameras.new('cam'); cam=D.objects.new('cam',k); C.collection.objects.link(cam); s.camera=cam; k.sensor_fit='VERTICAL'; k.sensor_height=24; return cam
def guarda(cam,pos,mira,lente=28,rollio=0):
    cam.location=pos; q=(Vector(mira)-Vector(pos)).to_track_quat('-Z','Y'); e=q.to_euler(); cam.rotation_euler=e; cam.rotation_euler.rotate_axis('Z',rollio); cam.data.lens=lente
def citta():
    M=lambda c:mat(c,'mondo'); scatola((0,10,-.3),(120,120,.6),M('#8EDB74'),r=.01,bordo=0)
    cono((0,-1.5,.0),7.2,7.2,.08,M('#FFE3B0'),v=64); 
    for R in (3.2,5.4): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=.02,major_segments=80,minor_segments=6,location=(0,-1.5,.045)); C.object.data.materials.append(mat(INK,luce=0))
    for k in range(5): scatola((0,-14-7*k,.0),(3.4,7,.06),M('#FFD9A0'),r=.02,bordo=.03)
    scatola((0,22,.0),(3.4,34,.06),M('#FFD9A0'),r=.02,bordo=.03)
    P=[('#FF9FB2','#D9455F'),('#FFD36B','#F0782A'),('#9FD8FF','#3C7BEA'),('#C9A8FF','#7A4FD6'),('#A8F0C0','#23A36B'),('#FFB98A','#C9503A')]; i=0
    for x,y in ((-6.3,4.4),(6.3,4.4),(-9.0,.6),(9.0,.6),(-9.0,-4),(9.0,-4),(-3.9,7.4),(3.9,7.4),(-3.6,11.5),(3.6,11.5),(-3.6,15.5),(3.6,15.5),(-8,9.5),(8,9.5),(-3.7,20),(3.7,20),(-3.7,-12),(3.7,-12),(-3.7,-16.4),(3.7,-16.4),(-3.7,-21),(3.7,-21),(-3.7,-25.5),(3.7,-25.5),(-3.7,-30),(3.7,-30)):
        a,b=P[(i*5+i//6)%6]; gi=math.atan2(x,-(y+1.5))*-1 if abs(y+1.5)<8.4 and abs(x)>5 else (math.pi/2 if x<0 else -math.pi/2) if y>10 or y<-10 else 0
        casa(x,y,-gi if abs(x)>5 and abs(y+1.5)<8.4 and False else (math.atan2(-x,-1.5-y)+math.pi if abs(y)<9 else gi)*(1),a,b,h=2.1+.5*(i*7%4),tipo=i%3 if i>1 else i); i+=1
    for x,y,s,c,k in ((-4.7,2.2,1.0,'#6CCF5A',0),(4.7,2.3,1.05,'#58C46A',0),(-6.9,-6.6,1.1,'#7ADB62',0),(6.9,-6.6,1.1,'#58C46A',1),(-11.5,4,1.4,'#58C46A',1),(11.5,4,1.4,'#6CCF5A',0),(-6.4,8.4,1.2,'#46B36A',1),(6.4,8.4,1.2,'#46B36A',1),(-6.5,14,1.4,'#6CCF5A',0),(6.5,14,1.4,'#6CCF5A',0),(-6.7,-14,1.3,'#58C46A',1),(6.7,-14,1.3,'#6CCF5A',0),(-6.7,-23,1.3,'#6CCF5A',0),(6.7,-23,1.3,'#58C46A',1)): albero(x,y,s,c,k)
    for x,y,r,z in ((-20,34,12,5),(2,42,16,8),(22,36,13,6)): palla((x,y,-1),(r,8,z),M('#6FCB66'),bordo=.09,seg=48)
    for x,y,z,s in ((-7,24,11,1.3),(6,28,14,1.6),(-2,30,18,1.4),(12,20,9,1.),(-14,18,14,1.2)): nuvola(x,y,z,s)

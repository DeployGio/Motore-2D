import os;QUI=os.path.dirname(os.path.abspath(__file__))+'/';M=QUI+'../../';OUT=QUI+'uscita/';os.makedirs(OUT,exist_ok=True)
import bpy,math,sys,time,bmesh
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def hx(s): return [(int(s[i:i+2],16)/255)**2.2 for i in (1,3,5)]
MT={}
def mat(c,rough=.35,coat=0,em=0,nome=None):
    k=(c,rough,coat,em)
    if k in MT: return MT[k]
    m=bpy.data.materials.new(c); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*hx(c),1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    if em: b.inputs['Emission Color'].default_value=(*hx(c),1); b.inputs['Emission Strength'].default_value=em
    MT[k]=m; return m
def obj(bm,m,p,bev=0,seg=3,sub=0):
    me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('o',me); S.collection.objects.link(o); me.materials.append(m); o.parent=p
    for f in me.polygons: f.use_smooth=True
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=seg; d.limit_method='ANGLE'
    if sub: d=o.modifiers.new('s','SUBSURF'); d.levels=sub; d.render_levels=sub
    if bev: o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def prisma(prof,w,m,p,bev=.1,top=1.0,x0=None): # profilo (x,z) estruso lungo y; top = larghezza relativa in alto
    bm=bmesh.new(); zs=[q[1] for q in prof]; a,b=min(zs),max(zs); L=[]
    for s in(-1,1): L.append([bm.verts.new((x,s*w/2*(1+(top-1)*(z-a)/(b-a)),z)) for x,z in prof])
    bm.faces.new(L[0]); bm.faces.new(L[1][::-1]); n=len(prof)
    for i in range(n): bm.faces.new([L[0][(i+1)%n],L[0][i],L[1][i],L[1][(i+1)%n]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj(bm,m,p,bev)
def box(x,y,z,a,b,c,m,p,bev=.04): bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*a+x,v.co.y*b+y,v.co.z*c+z))) for v in bm.verts]; return obj(bm,m,p,bev)
def sfera(x,y,z,a,b,c,m,p): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=1); [setattr(v,'co',Vector((v.co.x*a+x,v.co.y*b+y,v.co.z*c+z))) for v in bm.verts]; return obj(bm,m,p)
def cil(x,y,z,r,l,m,p,ax='y',r2=None,bev=.04):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=r,radius2=r if r2 is None else r2,depth=l)
    for v in bm.verts:
        q=v.co.copy(); v.co=Vector((q.x+x,q.z+y,q.y+z)) if ax=='y' else Vector((q.x+x,q.y+y,q.z+z)) if ax=='z' else Vector((q.z+x,q.y+y,q.x+z))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj(bm,m,p,bev)
VET=mat('#22324A',.08,1); NERO=mat('#17181D',.6); CR=mat('#C9CED8',.25); FAR=mat('#FFF6CF',.2,0,2.2); ROS=mat('#FF2A1E',.3,0,1.4)
def nodo(x,y,rot=0,k=1,z=0): e=bpy.data.objects.new('e',None); S.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,0,rot); e.scale=(k,k,k); return e
COL=['#F23B33','#FFC21A','#2F7BF0','#F4F6FA','#27B46A','#FF7A1F','#8C5BE0','#5C6675']
# auto: davanti = +x, lunga circa 4
def auto(p,mod,c):
    v=mat(c,.3,1)
    if mod==0:   # utilitaria tonda
        prisma([(-1.75,.35),(1.75,.35),(1.8,.8),(1.55,1.08),(-1.7,1.12),(-1.82,.8)],1.75,v,p,.2); prisma([(-1.55,1.05),(1.0,1.05),(.45,1.68),(-1.25,1.72)],1.6,VET,p,.14,.82); prisma([(-1.3,1.66),(.5,1.62),(.38,1.78),(-1.15,1.82)],1.34,v,p,.07,.95); R=[1.13,-1.12];x1=1.72;rr=.4
    elif mod==1: # berlina
        prisma([(-2.15,.33),(2.15,.33),(2.2,.72),(1.95,.95),(-2.1,1.0),(-2.22,.7)],1.8,v,p,.17); prisma([(-1.55,.93),(1.05,.93),(.35,1.48),(-.95,1.5)],1.62,VET,p,.13,.8); prisma([(-1.0,1.44),(.4,1.42),(.3,1.57),(-.88,1.59)],1.3,v,p,.06,.95); R=[1.38,-1.35];x1=2.12;rr=.4
    else:        # suv
        prisma([(-2.05,.45),(2.0,.45),(2.06,.95),(1.85,1.25),(-2.05,1.28),(-2.1,.95)],1.9,v,p,.17); prisma([(-1.95,1.2),(1.1,1.2),(.6,1.85),(-1.75,1.88)],1.72,VET,p,.13,.84); prisma([(-1.8,1.82),(.65,1.8),(.55,1.95),(-1.68,1.97)],1.46,v,p,.06,.95); R=[1.28,-1.28];x1=1.97;rr=.47
    zf=.98 if mod==2 else .8 if mod==0 else .72
    for s in(-1,1):
        for q in R: cil(q,s*(.8 if mod!=2 else .86),rr,rr,.3,NERO,p); cil(q,s*(.95 if mod!=2 else 1.01),rr,rr*.55,.06,CR,p)
        sfera(x1-.06,s*.6,zf,.13,.22,.15,FAR,p); box(-x1+.02,s*.66,zf+.05,.12,.34,.17,ROS,p); box(.62 if mod else .8,s*(1.0 if mod<2 else 1.06),1.12 if mod!=2 else 1.35,.16,.2,.14,v,p)
    box(x1+.05,0,.5,.1,.5,.13,mat('#FFFFFF',.5),p,.02); box(-x1-.07,0,.52,.1,.5,.13,mat('#FFFFFF',.5),p,.02); box(x1+.03,0,.68,.08,.8,.07,NERO,p,.02)
PEL=['#F6C9A4','#E5A97C','#B9794F','#F2B98F']
def omino(p,i,mag,cap,x=0,y=0,z=0,k=1,corpo=True,don=False,eta=1,pel=None): # guarda verso +x
    e=nodo(0,0); e.parent=p; e.location=(x,y,z); e.scale=(k,)*3; P=mat(pel or PEL[i%4],.6); M=mat(mag,.7); C=mat(cap,.8)
    if corpo:
        for s in(-1,1): cil(0,s*.16,.25,.13,.5,mat('#3A4C78',.8),e,'z'); sfera(.07,s*.16,.06,.2,.14,.1,mat('#F5F5F5' if i%2 else '#5B3524',.7),e)
    cil(0,0,.72,.36,.66,M,e,'z',.24,.1)
    for s in(-1,1): o=cil(0,0,0,.09,.5,M,e,'z'); o.location=(.06,s*.37,.76); o.rotation_euler=(s*.35,0,0); sfera(.07,s*.46,.5,.1,.1,.1,P,e)
    sfera(0,0,1.38,.44,.44,.43,P,e); sfera(-.07,0,1.49,.455,.47,.42,C,e)
    if don:
        for s in(-1,1): sfera(-.14,s*.34,1.2,.2,.17,.38,C,e)
    for s in(-1,1): sfera(.395,s*.155,1.38,.05,.055,.08,NERO,e); sfera(.33,s*.27,1.25,.06,.08,.055,mat('#F2938A',.7),e)
    for q in range(9): w=(q-4)/4; sfera(.432-.035*w*w,w*.1,1.175+.05*w*w,.02,.021,.021,mat('#5A1A28',.6),e)
    sfera(.44,0,1.31,.045,.05,.045,P,e)
    return e
def cane(p,x,y,z,k=1):
    e=nodo(0,0); e.parent=p; e.location=(x,y,z); e.scale=(k,)*3; T=mat('#C98A4B',.8); B=mat('#FFF1DC',.8); D=mat('#6B3F1F',.8)
    sfera(0,0,.45,.34,.32,.5,T,e); sfera(.1,0,.5,.3,.24,.38,B,e); sfera(.1,0,1.12,.42,.42,.38,T,e); sfera(.45,0,1.02,.24,.22,.17,B,e); sfera(.66,0,1.08,.08,.1,.07,NERO,e)
    for s in(-1,1): o=sfera(0,0,0,.12,.1,.34,D,e); o.location=(.02,s*.43,1.06); o.rotation_euler=(s*-.25,0,0); sfera(.44,s*.18,1.22,.05,.06,.08,NERO,e); sfera(.3,s*.2,.1,.18,.12,.1,T,e)
    o=sfera(.56,.02,.86,.1,.09,.13,mat('#F2607A',.5),e); return e
def pecora(p):
    B=mat('#FFFDF6',.95); N=mat('#3A3038',.7); import random; r=random.Random(2)
    for i in range(26): a=i*2.4; h=(i/25)*2-1; q=math.sqrt(1-h*h); sfera(.62*q*math.cos(a),.42*q*math.sin(a),.95+.38*h,.27,.27,.27,B,p)
    sfera(.0,0,.95,.6,.4,.36,B,p); sfera(.84,0,1.12,.27,.2,.24,N,p); sfera(.74,0,1.34,.2,.2,.14,B,p)
    for s in(-1,1): sfera(.74,s*.27,1.18,.07,.15,.06,N,p); sfera(1.02,s*.11,1.17,.05,.055,.065,mat('#FFFFFF',.3),p); sfera(1.06,s*.11,1.17,.03,.03,.04,NERO,p); [cil(q,s*.22,.3,.08,.6,N,p,'z') for q in(-.4,.4)]
def cabrio(p,c,chi,dietro=None): # aperta: due davanti, dietro vuoto
    v=mat(c,.3,1); I=mat('#F1DDBE',.7)
    prisma([(-2.35,.33),(2.3,.33),(2.38,.8),(2.1,1.05),(.95,1.14),(.9,.62),(-1.95,.62),(-2.0,1.16),(-2.3,1.12),(-2.42,.75)],1.15,v,p,.06)
    for s in(-1,1): o=prisma([(-2.35,.33),(2.3,.33),(2.38,.8),(2.1,1.05),(.95,1.14),(-2.0,1.16),(-2.3,1.12),(-2.42,.75)],.36,v,p,.13); o.location=(0,s*.92,0)
    box(-.5,0,.66,2.7,1.5,.08,mat('#5A4636',.8),p)
    for x,w in((.1,.62),):
        for s in(-1,1): box(x,s*.42,.8,.62,.66,.2,I,p,.08); box(x-.38,s*.42,1.12,.18,.66,.75,I,p,.08)
    box(-1.3,0,.8,.62,1.48,.2,I,p,.08); box(-1.72,0,1.1,.18,1.5,.66,I,p,.08)
    g=prisma([(1.0,1.1),(1.08,1.1),(.72,1.62),(.66,1.62)],1.6,mat('#BFE6FF',.1,1),p,.02,.9); g.active_material=vetro()
    for s in(-1,1): box(.86,s*.78,1.36,.06,.06,.6,CR,p,.02).rotation_euler=(0,0,0)
    tor=cil(0,0,0,.24,.05,NERO,p,'x'); tor.location=(.72,.42,1.16)
    for s in(-1,1):
        for q in(1.5,-1.45): cil(q,s*1.0,.42,.42,.28,NERO,p); cil(q,s*1.14,.42,.24,.06,CR,p)
        sfera(2.26,s*.72,.82,.14,.24,.17,FAR,p)
    box(2.38,0,.5,.1,.56,.15,mat('#FFFFFF',.5),p,.02); box(2.36,0,.74,.08,.8,.09,NERO,p,.02)
    for k,s in zip(chi,(1,-1)):
        if k: omino(p,k[0],k[1],k[2],.12,s*.42,.62,.86,False,k[3])
    if dietro=='cane': cane(p,-1.25,0,.86,.95)
_v=[None]
def vetro():
    if _v[0]: return _v[0]
    m=bpy.data.materials.new('vetro'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.75,.92,1,1); b.inputs['Alpha'].default_value=.22; b.inputs['Roughness'].default_value=.05; _v[0]=m; return m
def casello(p): # cinque porte, tettoia; si passa lungo x
    T=mat('#E9EDF3',.5); Ve=mat('#0E8A4A',.45); G=mat('#8F98A6',.6); Y=mat('#FFC21A',.5)
    box(0,0,4.6,5.2,21,.5,T,p,.1); box(2.62,0,5.3,.3,21,1.5,Ve,p,.08)
    for k in range(6):
        y=-10+k*4; box(0,y,.2,7,.9,.4,Y if 0 else G,p,.1); box(-.4,y,2.3,.5,.5,4.4,T,p,.05)
        if k<5: box(.6,y,1.5,1.9,.85,2.3,mat('#D8402F',.5),p,.1); box(.6,y,1.9,1.95,.9,.8,VET,p,.05)
        if k<5: box(2.63,y+2,4.0,.15,1.1,.8,NERO,p,.05)
# ---------- quadro
ZC=dict(pers=1.0)
def via():
    for o in list(bpy.data.objects):
        if o.type not in('LIGHT','CAMERA'): bpy.data.objects.remove(o,do_unlink=True)
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(.75,.86,1,1); bg.inputs[1].default_value=.72
L=bpy.data.lights.new('s','SUN'); lo=bpy.data.objects.new('s',L); S.collection.objects.link(lo); L.angle=.12; L.energy=2.7; L.color=(1,.94,.84)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.clip_end=3000; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); S.camera=co
r=S.render; r.engine='CYCLES'; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.view_transform='Standard'; r.film_transparent=True; r.threads_mode='FIXED'; r.threads=4; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'
def foto(nome,cols,rows,cell,celu,inc,spp,fa,cellh=None): # griglia nel piano dello schermo; celu = unita per cella (larg)
    via(); ch=cellh or 1.0; inc=math.radians(inc); hu=celu*ch; vy=hu/math.cos(inc)
    for j in range(rows):
        for i in range(cols):
            p=nodo((i-(cols-1)/2)*celu,-(j-(rows-1)/2)*vy); fa(p,i,j)
    co.rotation_euler=(inc,0,0); D=900; zc=ZC.get(nome,.8); co.location=(0,-D*math.sin(inc),zc+D*math.cos(inc)); lo.rotation_euler=(math.radians(46),0,math.radians(-48))
    c.ortho_scale=max(cols*celu,rows*hu); r.resolution_x=cols*cell; r.resolution_y=int(rows*cell*ch); S.cycles.samples=spp; r.filepath=''+OUT+''+nome+'.png'; t=time.time(); bpy.ops.render.render(write_still=True); print(nome,r.resolution_x,r.resolution_y,round(time.time()-t,1),flush=True)
D=math.radians; k=float(sys.argv[2]) if len(sys.argv)>2 else 1; SP=int(sys.argv[3]) if len(sys.argv)>3 else 24
def mini(p,i,j): p.rotation_euler=(0,0,D(i*15)); auto(p,j%3,COL[j%8] if j<8 else COL[(j*3+1)%8])
def medie(p,i,j): p.rotation_euler=(0,0,D(-62 if j<3 else 118)); auto(p,j%3,COL[i])
GE=[((0,'#E5392E','#3A2417',False),(1,'#FFD166','#7A4A22',True)),((2,'#3A7BE0','#1B1418',False),(3,'#F78DE0','#C99A45',True)),((1,'#27B46A','#E8E8EE',False),(0,'#8C5BE0','#E8E8EE',True)),((3,'#FF9F45','#93401F',True),(2,'#F4F6FA','#2A1A14',False))]
def cab(p,i,j): p.rotation_euler=(0,0,D(-62)); cabrio(p,COL[[0,2,4,1][i]],GE[(i+j)%4],'cane' if j==1 and i==0 else None)
def pers(p,i,j):
    p.rotation_euler=(0,0,D(-90+[0,-12,10,0,0,-35,25,0,0][i]))
    if i<4: q=GE[i][i%2]; omino(p,q[0],q[1],q[2],don=q[3],k=1.15)
    elif i==4: # neonato col ciuccio in carrozzina
        C=mat('#6CC8FF',.7); P=mat('#F6C9A4',.6); sfera(0,0,.48,.42,.44,.44,C,p); sfera(.2,0,.42,.27,.28,.3,mat('#FFFFFF',.8),p); sfera(.02,0,1.16,.44,.47,.43,P,p); sfera(-.02,0,1.56,.13,.11,.11,mat('#C99A45',.8),p)
        for s in(-1,1): sfera(.38,s*.28,.16,.3,.15,.15,C,p); sfera(.64,s*.3,.17,.1,.14,.16,mat('#FFFFFF',.8),p); o=cil(0,0,0,.1,.36,C,p,'z'); o.location=(.1,s*.44,.62); o.rotation_euler=(s*.6,0,0); sfera(.14,s*.56,.47,.1,.1,.1,P,p); sfera(.41,s*.16,1.19,.05,.06,.09,NERO,p); sfera(.33,s*.29,1.05,.06,.08,.055,mat('#F2938A',.7),p); sfera(0,s*.46,1.14,.08,.07,.1,P,p)
        cil(.47,0,1.02,.13,.06,mat('#FF5D8F',.4),p,'x'); sfera(.53,0,1.02,.06,.06,.06,mat('#FFD166',.4),p)
    elif i==8:
        cil(0,0,.3,.13,.6,mat('#8A5A36',.9),p,'z'); [cil(0,0,z,r1,h1,mat('#3FA648',.9),p,'z',.02) for z,r1,h1 in((.95,.75,.9),(1.4,.6,.8),(1.8,.42,.7))]
    elif i==5: pecora(p)
    elif i==6: p.rotation_euler=(0,0,D(-20)); pecora(p)
    else: cane(p,0,0,0,1.15)
def uno(p,i,j): p.rotation_euler=(0,0,D(-62)); cabrio(p,COL[0],GE[0],'cane' if i else None)
def cas(p,i,j): p.rotation_euler=(0,0,D(-62)); casello(p)
T=dict(mini=lambda:foto('mini',24,9,int(112*k),4.9,30,SP,mini,.92),medie=lambda:foto('medie',8,6,int(420*k),4.7,50,SP,medie,.98),cab=lambda:foto('cab',4,2,int(520*k),5.3,50,SP,cab,1.0),pers=lambda:foto('pers',9,1,int(420*k),2.7,68,SP,pers,1.0),uno=lambda:foto('uno',2,1,int(1300*k),5.3,50,SP,uno,1.0),casello=lambda:foto('casello',1,1,int(1500*k),22,50,SP,cas,.95))
for n in sys.argv[1].split(','): T[n]()

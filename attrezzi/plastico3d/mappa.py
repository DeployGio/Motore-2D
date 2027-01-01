import bpy,json,math,numpy as np,sys,time
from PIL import Image,ImageDraw
from scipy import ndimage as nd
sys.argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
modo=sys.argv[0]; LAVORI=[a.split(',') for a in sys.argv[1:]]
import os;QUI=os.path.dirname(os.path.abspath(__file__))+'/';M=QUI+'../../';OUT=QUI+'uscita/';os.makedirs(OUT,exist_ok=True); INC=0
LON0,LAT0=12.4,41.9; KX=11.1*math.cos(math.radians(42)); KY=11.1
R=np.array(Image.open(M+'video/public/rilievo-italia.png').convert('RGB')).astype(float)
h=R[...,0]*256+R[...,1]-12000
NX,NY=1300,1700
h=nd.zoom(nd.gaussian_filter(h,1.2),(NY/h.shape[0],NX/h.shape[1]),order=1)
lon=np.linspace(5.7,22,NX); lat=np.linspace(48.9,33,NY)
def ras(polys):
    im=Image.new('L',(NX*2,NY*2),0);d=ImageDraw.Draw(im)
    for p in polys: d.polygon([((q[0]-5.7)/16.3*NX*2,(48.9-q[1])/15.9*NY*2) for q in p],fill=255)
    return np.array(im.resize((NX,NY),Image.BILINEAR))/255.
reg=json.load(open(M+'attrezzi/regioni3d/reg.json'))
it=ras([p for r in reg for p in r['p']])>0.5
it=nd.binary_closing(it,iterations=2)|it
bord=np.zeros((NY,NX),bool)
for r in reg:
    m=ras(r['p'])>0.5; bord|=m&~nd.binary_erosion(m,iterations=1)
altri=(h>1)&~it
ALT=0.0055
z=np.where(it,1.3+np.clip(h,0,None)*ALT*0.16*10/10, np.where(altri,0.25+np.clip(h,0,None)*ALT*0.16,0))
z=np.where(it,1.3+np.clip(h,0,None)**0.85*0.0042, np.where(altri,0.25+np.clip(h,0,None)**0.85*0.003,0))
zs=nd.gaussian_filter(z,1.0); z=np.where(it,zs*0+z,z)
np.save(''+OUT+'z.npy',z.astype('f4'))
# colori
def ramp(v,ks):
    xs=[k[0] for k in ks]; return np.stack([np.interp(v,xs,[k[1][i] for k in ks]) for i in range(3)],-1)
def hx(s): return [ (int(s[i:i+2],16)/255)**2.2 for i in (1,3,5)]
ci=ramp(h,[(0,hx('#8CD35A')),(250,hx('#6FC24A')),(700,hx('#4FA345')),(1300,hx('#8E9A55')),(1900,hx('#B59A78')),(2400,hx('#E9ECF2')),(4000,hx('#FFFFFF'))])
ca=ramp(h,[(0,hx('#9AA88A')),(800,hx('#86947C')),(1800,hx('#A39C90')),(2600,hx('#D5DAE2')),(4000,hx('#F0F3F8'))])*0.62
dist=nd.distance_transform_edt(~(it|altri))
cs=ramp(dist,[(0,hx('#8CF0E4')),(5,hx('#3CCFD6')),(18,hx('#1596C8')),(60,hx('#0B6BAE')),(200,hx('#08508F'))])
rng=np.random.default_rng(3); n=nd.gaussian_filter(rng.normal(size=(NY,NX)),6); n/=n.std(); n2=nd.gaussian_filter(rng.normal(size=(NY,NX)),1.5); n2/=n2.std()
ci=ci*(1+0.07*n+0.05*n2)[...,None]
de=nd.distance_transform_edt(it); mare=nd.distance_transform_edt(~((dist>0)&(h<=1)|(dist>3)))
sab=(de<3.2)&(mare<4.5); ci[sab]=hx('#F6DF9C')
ci[bord&(mare>6)]=ci[bord&(mare>6)]*0.45+np.array(hx('#FFFFFF'))*0.55
col=np.where(it[...,None],ci,np.where(altri[...,None],ca,cs)).clip(0,1)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
X,Y=np.meshgrid((lon-LON0)*KX,(lat-LAT0)*KY)
me=bpy.data.meshes.new('t'); me.vertices.add(NX*NY); me.vertices.foreach_set('co',np.stack([X,Y,z],-1).astype('f4').ravel())
i=np.arange(NX*NY).reshape(NY,NX); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],-1).reshape(-1,4)
me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i4')); me.update(calc_edges=True)
a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col,(~(it|altri))[...,None]*1.0],-1).astype('f4').ravel())
me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); ob=bpy.data.objects.new('t',me); S.collection.objects.link(ob)
def mat(nome,c,rough=0.6,em=0,emc=None):
    m=bpy.data.materials.new(nome); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*hx(c),1); b.inputs['Roughness'].default_value=rough
    if em: b.inputs['Emission Color'].default_value=(*hx(emc or c),1); b.inputs['Emission Strength'].default_value=em
    return m
m=mat('terra','#ffffff',0.8); nt=m.node_tree; b=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='c'
nt.links.new(at.outputs['Color'],b.inputs['Base Color']); ma=nt.nodes.new('ShaderNodeMapRange'); ma.inputs[3].default_value=0.85; ma.inputs[4].default_value=0.22; nt.links.new(at.outputs['Alpha'],ma.inputs[0]); nt.links.new(ma.outputs[0],b.inputs['Roughness'])
no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=0.9; no.inputs['Detail'].default_value=4; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=0.25; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=0.5; nt.links.new(at.outputs['Alpha'],mu.inputs[0]); nt.links.new(mu.outputs[0],bu.inputs['Strength']); nt.links.new(no.outputs['Fac'],bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
me.materials.append(m)
st=Image.new('L',(NX,NY),0);dd=ImageDraw.Draw(st)
for e,l,t,cc in json.load(open(''+QUI+'dati/strade-italia.json')):
    if e: dd.line([((q[0]-5.7)/16.3*NX,(48.9-q[1])/15.9*NY) for q in cc],fill=255,width=13)
strada=np.array(st)>0
# alberi
notte=modo=='notte'
def ic(v): # instanze unite in una mesh
    pass
def alt(lo,la): x=(lo-5.7)/16.3*(NX-1); y=(48.9-la)/15.9*(NY-1); return z[int(round(y)),int(round(x))]
V=[];F=[];MI=[]
def add(vs,fs,mi):
    o=len(V); V.extend(vs); F.extend([[o+q for q in f] for f in fs]); MI.extend([mi]*len(fs))
def cono(x,y,z0,r,hh,mi,n=7): add([(x+r*math.cos(2*math.pi*k/n),y+r*math.sin(2*math.pi*k/n),z0) for k in range(n)]+[(x,y,z0+hh)],[[k,(k+1)%n,n] for k in range(n)],mi)
def box(x,y,z0,w,d,hh,an,mt,mw):
    c,s=math.cos(an),math.sin(an); P=[(x+c*a*w-s*b*d,y+s*a*w+c*b*d) for a,b in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
    vs=[(*p,z0) for p in P]+[(*p,z0+hh) for p in P]; add(vs,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],mw)
    r=min(w,d)*0.45; c1=((P[0][0]+P[3][0])/2,(P[0][1]+P[3][1])/2,z0+hh+r); c2=((P[1][0]+P[2][0])/2,(P[1][1]+P[2][1])/2,z0+hh+r); q=[(*p,z0+hh) for p in P]
    add(q+[c1,c2],[[0,1,5,4],[2,3,4,5],[1,2,5],[3,0,4]],mt)
ij=np.argwhere(nd.binary_erosion(it,iterations=6)); rng=np.random.default_rng(5); cnt=0
for a,b_ in ij[rng.choice(len(ij),9000)]:
    H=h[a,b_]
    if strada[a,b_]: continue
    if H>1900 or n[a,b_]<-0.2 and H<500: continue
    s=0.5+0.5*rng.random(); cono(X[a,b_],Y[a,b_],z[a,b_]-0.1,0.33*s,1.15*s,0 if rng.random()<.6 else 1); cnt+=1
CIT=[('Milano',9.19,45.46,14),('Torino',7.68,45.07,10),('Genova',8.95,44.43,6),('Bologna',11.34,44.5,8),('Venezia',12.25,45.5,6),('Verona',10.99,45.44,5),('Firenze',11.25,43.78,8),('Roma',12.5,41.9,16),('Napoli',14.3,40.9,12),('Bari',16.85,41.08,7),('Palermo',13.36,38.08,8),('Catania',15.05,37.52,6),('Cagliari',9.15,39.25,5),('Ancona',13.48,43.58,4),('Pescara',14.18,42.43,4),('Reggio',15.68,38.13,4),('Trieste',13.8,45.68,4),('Perugia',12.39,43.11,4),('Trento',11.12,46.07,4),('Aosta',7.32,45.74,3),('Sassari',8.56,40.73,3),('Lecce',18.15,40.33,4),('Taranto',17.24,40.5,4),('Foggia',15.55,41.46,4),('Cosenza',16.25,39.3,3),('Potenza',15.8,40.64,3),('Campobasso',14.66,41.56,3),('Brescia',10.22,45.54,4),('Padova',11.88,45.41,4),('Parma',10.33,44.8,3),('Rimini',12.55,44.03,3),('Pisa',10.42,43.71,3),('Salerno',14.8,40.68,3),('Messina',15.5,38.18,3),('Udine',13.23,46.06,3),('Bolzano',11.35,46.49,3),('LAquila',13.4,42.35,3),('Olbia',9.48,40.9,2),('Grosseto',11.11,42.77,2)]
for nome,lo,la,k in CIT:
    x0,y0=(lo-LON0)*KX,(la-LAT0)*KY
    for q in range(k*3):
        r=0.28*k**0.62*math.sqrt(rng.random())*1.6; an=rng.random()*6.3; x=x0+r*math.cos(an);y=y0+r*math.sin(an)*1.1; lo2=x/KX+LON0; la2=y/KY+LAT0
        u=int(round((48.9-la2)/15.9*(NY-1)));w=int(round((lo2-5.7)/16.3*(NX-1)))
        if not it[u,w]: continue
        box(x,y,z[u,w]-.05,.5,.42,.35+ .8*rng.random()*(k/14)*max(0.2,1-r/3.5),rng.random()*1.5,2+q%2,4+q%3)
me2=bpy.data.meshes.new('o'); me2.from_pydata(V,[],F); me2.polygons.foreach_set('material_index',np.array(MI,'i4')); o2=bpy.data.objects.new('o',me2); S.collection.objects.link(o2)
for c in ('#2F8F3E','#3FA648','#E0603A','#C94A34'): me2.materials.append(mat(c,c,.8))
for c in ('#FFF3DC','#FFE0A8','#F5EFE8'): me2.materials.append(mat(c,c,.7,1.6 if notte else 0,'#FFC85A'))
# luce e camera
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; 
L=bpy.data.lights.new('s','SUN'); lo=bpy.data.objects.new('s',L); S.collection.objects.link(lo); L.angle=0.06
if notte: bg.inputs[0].default_value=(.06,.1,.32,1); bg.inputs[1].default_value=.9; L.energy=.55; L.color=(.45,.6,1); lo.rotation_euler=(math.radians(50),0,math.radians(-40))
else: bg.inputs[0].default_value=(.55,.75,1,1); bg.inputs[1].default_value=.55; L.energy=3.6; L.color=(1,.93,.8); lo.rotation_euler=(math.radians(48),0,math.radians(-48))

def piano(y0,y1,z0,c):
    m3=bpy.data.meshes.new('p'); m3.from_pydata([(-90,y0,z0),(110,y0,z0),(110,y1,z0),(-90,y1,z0)],[],[[0,1,2,3]]); m3.materials.append(mat('p',c,.9)); S.collection.objects.link(bpy.data.objects.new('p',m3))
piano(Y.max()-.2,Y.max()+120,.9,'#7C8A76'); piano(Y.min()-120,Y.min()+.2,.05,'#4F7F96')
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.clip_end=3000; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); S.camera=co
r=S.render; r.engine='CYCLES'; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.view_settings.view_transform='Standard'; r.threads_mode='FIXED'; r.threads=4
r.image_settings.file_format='JPEG'; r.image_settings.quality=88; r.use_persistent_data=True
# lavoro: nome,cx,cy,larg,alt,scala,inc,spp  (unita = 10 km; il centro dello schermo guarda (cx,cy,0))
for nome,cx,cy,WU,HU,sc,inc,spp in LAVORI:
    cx,cy,WU,HU,sc,inc=map(float,(cx,cy,WU,HU,sc,inc)); inc=math.radians(inc); co.rotation_euler=(inc,0,0); D=600; co.location=(cx,cy-D*math.sin(inc),D*math.cos(inc)); c.ortho_scale=max(WU,HU)
    r.resolution_x=int(WU*sc); r.resolution_y=int(HU*sc); S.cycles.samples=int(spp); r.filepath=''+OUT+''+nome+'.jpg'; t=time.time(); bpy.ops.render.render(write_still=True); print(nome,time.time()-t,flush=True)

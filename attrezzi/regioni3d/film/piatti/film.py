"""Il piatto che non si tocca: ogni regione fa comparire il suo piatto e lo difende (ananas fuori dalla pizza, panna via dalla carbonara, arancino o arancina...)."""
import sys, json, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D,'..','..')); sys.path.insert(0, D); from regioni3d import *
from bpy_extras.object_utils import world_to_camera_view as W2C
FPS=30; MOT=os.environ.get('MOTORE') or os.path.join(D,'..','..','..','..'); RIL=os.path.join(MOT,'video/public/rilievo-italia.png')
V=json.load(open(os.path.join(D,'voci.json'))); PAUSA={'a1':.2,'cam':.25,'laz':.25,'lig':.2,'emi':.25,'sic1':.1,'sic2':.15,'a7':.2,'pie':.3}
T={};t=.15
for v in V: T[v['k']]=(t,t+v['fine']); t+=v['fine']+PAUSA.get(v['k'],.1)
DUR=t+.8
def parola(k,i): return T[k][0]+V[[v['k'] for v in V].index(k)]['w'][i][0]
ACC={'Campania':parola('a2',0),'Lazio':parola('a3',0),'Liguria':parola('a4',0),'Emilia-Romagna':parola('a5',0),'Sicilia':parola('a6',0),'Piemonte':parola('a8',0)}
PIATTO={n:parola(k,2) for n,k in (('Campania','a2'),('Lazio','a3'),('Liguria','a4'),('Emilia-Romagna','a5'),('Sicilia','a6'),('Piemonte','a8'))}
json.dump({'T':T,'DUR':DUR,'ACC':ACC,'PIATTO':PIATTO},open(os.path.join(D,'tempi.json'),'w'))
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def tr(t,a,b): return ease((t-a)/(b-a))
def fuori(x): x=min(1,max(0,x)); return 1-(1-x)**3
def rimb(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def mol(t,a,fr=3.2,sm=3.5): return 0 if t<a else math.exp(-sm*(t-a))*math.sin((t-a)*fr*2*math.pi)
AMP=json.load(open(os.path.join(D,'amp.json')))
def vol(k,t):
    i=int((t-T[k][0])*30); A=AMP[k]; return min(1,A[i]*1.25) if 0<=i<len(A) and t<T[k][1]+.05 else 0
COLF=['FF4D6D','FFD23F','3DDC97','4D9DE0','C77DFF','FF9F1C','FFFFFF']

def em(nome,col,forza):
    m=mat(nome,col,.4); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=forza; return m
def cubo(nome,col,sc,p=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=nome; o.scale=sc; o.data.materials.append(mat(nome,col,.45)); o.parent=p; return o
def cil(nome,col,r,h,p=None,ruv=.4):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=40); o=bpy.context.object; o.name=nome; bpy.ops.object.shade_smooth(); o.data.materials.append(mat(nome,col,ruv,coat=.3)); o.parent=p; return o
def gruppo(nome,p,loc):
    g=bpy.data.objects.new(nome,None); bpy.context.collection.objects.link(g); g.parent=p; g.location=loc; return g
def sul(n,dx=0,dy=0):  # punto sulla regione, nel sistema della regione
    cx,cy=R[n].ob['centro']; return Vector((cx+dx,cy+dy,SP))

def em(nome,col,forza):
    m=mat(nome,col,.4); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=forza; return m
def cubo(nome,col,sc,p=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=nome; o.scale=sc; o.data.materials.append(mat(nome,col,.45)); o.parent=p; return o
def cil(nome,col,r,h,p=None,ruv=.4):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=40); o=bpy.context.object; o.name=nome; bpy.ops.object.shade_smooth(); o.data.materials.append(mat(nome,col,ruv,coat=.3)); o.parent=p; return o
def gruppo(nome,p,loc):
    g=bpy.data.objects.new(nome,None); bpy.context.collection.objects.link(g); g.parent=p; g.location=loc; return g
def sul(n,dx=0,dy=0):  # punto sulla regione, nel sistema della regione
    cx,cy=R[n].ob['centro']; return Vector((cx+dx,cy+dy,SP))


def costruisci(w,h,camp):
    global S,cam,R,X; S,cam=scena(w,h,camp,FPS); R=carica(RIL); vicini(os.path.join(MOT,'video/public/countries.json')); X={}
    X['spruzzi']=[[sfera('g',.5,mat('goccia','DDF3FF',.1,coat=1),None) for _ in range(26)] for _ in range(2)]
    ce=lambda: mat('ceramica','FFFFFF',.2,coat=1)
    # Campania: pizza + ananas
    g=gruppo('pizza',R['Campania'].ob,sul('Campania',.45,-.2)); X['pizza']=g
    cil('impasto','E9C27A',.3,.04,g,.7).location=(0,0,.02); cil('pomodoro','D23A26',.26,.045,g,.5).location=(0,0,.025)
    rnd=random.Random(1)
    for i in range(9):
        a=i*2.3; d=.06+.15*rnd.random(); o=sfera('mozz',.045,mat('mozz','FFF8EC',.4),g,(1,1,.35)); o.location=(d*math.cos(a),d*math.sin(a),.05)
    for i in range(5):
        a=i*1.3+.5; o=sfera('bas',.03,mat('basilico','2E8B3A',.4),g,(1.6,.8,.25)); o.location=(.12*math.cos(a),.12*math.sin(a),.065)
    an=bpy.data.objects.new('ananas',None); bpy.context.collection.objects.link(an); X['ananas']=an
    sfera('frutto',.09,mat('ananas','E8B530',.6),an,(1,1,1.35))
    for i in range(6):
        bpy.ops.mesh.primitive_cone_add(radius1=.03,depth=.14); o=bpy.context.object; o.data.materials.append(mat('foglia','3E9B3A',.5)); o.parent=an; o.location=(.02*math.cos(i),.02*math.sin(i),.16); o.rotation_euler=(.4*math.cos(i*1.05),.4*math.sin(i*1.05),0)
    # Lazio: carbonara + panna
    g=gruppo('carbonara',R['Lazio'].ob,sul('Lazio',.4,-.15)); X['carb']=g
    sfera('ciotola',.2,ce(),g,(1,1,.7),taglio=(0,0,1)).location=(0,0,.14); sfera('pasta',.17,mat('spaghetti','F2D16B',.6),g,(1,1,.45)).location=(0,0,.15)
    for i in range(10):
        o=cubo('guanciale','C9705A',(.035,.035,.03),g); o.location=(.1*math.cos(i*2.1),.1*math.sin(i*2.1),.21)
    X['panna']=cubo('panna','F7F7FF',(.09,.06,.17)); b=cubo('fascia','3A7BD5',(.092,.062,.05),X['panna']); b.scale=(1.02,1.02,.3); b.location=(0,0,.1)
    # Liguria: pesto + basilico
    g=gruppo('pesto',R['Liguria'].ob,sul('Liguria',.1,.1)); X['pesto']=g
    sfera('ciotola',.17,ce(),g,(1,1,.7),taglio=(0,0,1)).location=(0,0,.12); sfera('crema',.15,mat('pesto','4C9A2A',.4,coat=.5),g,(1,1,.4)).location=(0,0,.13)
    X['foglie']=[sfera('f',.04,mat('basilico','2E8B3A',.4),None,(1.7,.9,.25)) for _ in range(26)]
    # Emilia: tortellini in brodo
    g=gruppo('brodo',R['Emilia-Romagna'].ob,sul('Emilia-Romagna',.55,-.12)); X['brodo']=g
    sfera('ciotola',.2,ce(),g,(1,1,.7),taglio=(0,0,1)).location=(0,0,.14); cil('liquido','D9A441',.19,.01,g,.1).location=(0,0,.13)
    X['tort']=[]
    for i in range(9):
        bpy.ops.mesh.primitive_torus_add(major_radius=.035,minor_radius=.018); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('tortellino','F0C24E',.5)); o.parent=g; X['tort'].append(o)
    # Sicilia: arancino (a punta, Catania) e arancina (tonda, Palermo)
    sic=R['Sicilia']; cx,cy=sic.ob['centro']
    X['ara1']=gruppo('arancino',sic.ob,Vector((cx+.8,cy-.12,SP))); sfera('palla',.11,mat('frittura','C26A22',.85),X['ara1']).location=(0,0,.11)
    bpy.ops.mesh.primitive_cone_add(radius1=.105,depth=.13); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('frittura','C26A22',.85)); o.parent=X['ara1']; o.location=(0,0,.24)
    X['ara2']=gruppo('arancina',sic.ob,Vector((cx-.85,cy+.02,SP))); sfera('palla',.13,mat('frittura','C26A22',.85),X['ara2']).location=(0,0,.13)
    for g in (X['ara1'],X['ara2']): cil('piattino','FFFFFF',.17,.025,g,.2).location=(0,0,.012)
    # Piemonte: tartufo + monete
    g=gruppo('tartufo',R['Piemonte'].ob,sul('Piemonte',-.38,.3)); X['tart']=g
    o=sfera('tartufo',.14,mat('tartufo','6B5440',.85),g,(1.1,1,.85)); o.location=(0,0,.12)
    rnd=random.Random(4)
    for i in range(30):
        q=sfera('bozzo',.035,mat('tartufo','6B5440',.85),g); th=rnd.uniform(0,6.28); ph=rnd.uniform(0,1.4); q.location=(.15*math.sin(ph)*math.cos(th),.14*math.sin(ph)*math.sin(th),.12+.12*math.cos(ph))
    X['monete']=[sfera('m',.05,mat('oro','FFC93C',.15,coat=1),None,(1,1,.25)) for _ in range(16)]
    S.frame_set(0)

def fc(n): r=R[n]; return r.casa+Vector((*r.ob["centro"],0))
CAMS=None
def camere():
    c=fc; v=Vector
    return [  # (inizio, bersaglio, distanza da, a, inclinazione, giro da, a)
        (0,v((.4,-.6,0)),13.0,10.5,55,-8,0),
        (T['a2'][0]-.2,c('Campania')+v((.2,-.1,.3)),6.2,5.4,48,-14,-6),
        (T['cam'][0]+.5,c('Campania')+v((-.3,0,.3)),6.6,6.0,44,-24,-18),
        (T['a3'][0]-.2,c('Lazio')+v((.15,-.1,.3)),6.0,5.3,48,18,10),
        (T['a4'][0]-.2,c('Liguria')+v((0,0,.3)),5.6,5.0,52,-6,2),
        (T['a5'][0]-.2,c('Emilia-Romagna')+v((.25,-.1,.25)),5.6,5.0,56,6,-2),
        (T['a6'][0]-.2,c('Sicilia')+v((0,-.1,.3)),8.2,7.4,50,0,0),
        (T['a8'][0]-.2,c('Piemonte')+v((-.15,.15,.35)),6.0,5.2,52,-12,-4),
        (T['a9'][0]-.1,v((.4,-.4,.4)),9.0,14.5,56,-4,2)]
def parcam(i,t):
    a,b,d0,d1,inc,g0,g1=CAMS[i]; e=CAMS[i+1][0] if i+1<len(CAMS) else DUR; p=tr(t,a,e) if i!=len(CAMS)-1 else tr(t,a,a+2.5)
    return b,d0+(d1-d0)*p,inc,g0+(g1-g0)*p
def camera(t):
    i=max(j for j,c in enumerate(CAMS) if c[0]<=t); b,d,inc,g=parcam(i,t)
    if i and t<CAMS[i][0]+.5:
        w=tr(t,CAMS[i][0],CAMS[i][0]+.5); b0,d0,i0,g0=parcam(i-1,t); b=b0.lerp(b,w); d=d0+(d-d0)*w; inc=i0+(inc-i0)*w; g=g0+(g-g0)*w
        d+=1.0*math.sin(w*math.pi)*(i!=2)
    return b,d,inc,g
def spruzzo(pool,c,t0,t,forza=1):
    a=t-t0
    for j,o in enumerate(pool):
        if a<0 or a>1.1: o.hide_render=True; continue
        r=random.Random(j*7+int(t0*10)); th=r.uniform(0,6.28); v=r.uniform(.3,.8)*forza; up=r.uniform(1.4,2.6)*forza
        o.hide_render=False; o.location=c+Vector((math.cos(th)*v*a,math.sin(th)*v*a,up*a-3.2*a*a)); s=.035*forza*max(0,1-a/1.1); o.scale=(s,s,s)
        if o.location.z<-.05: o.hide_render=True
def compare(g,t0,t,k0=1.6):
    a=t-t0; k=rimb(a/.35) if a>0 else 0; g.scale=(max(.001,k0*k),)*3; g.hide_render=a<0
    for q in g.children_recursive: q.hide_render=a<0
def lancio(o,p0,p1,t0,t,dur=1.0,alto=.8):
    a=t-t0
    if a<0: return False
    k=min(1,a/dur); o.location=p0.lerp(p1,k)+Vector((0,0,alto*math.sin(k*math.pi))); o.rotation_euler=(a*7,a*4,a*5); o.hide_render=a>dur
    for q in o.children_recursive: q.hide_render=o.hide_render
    return True

def stato(t):
    global CAMS
    if CAMS is None: CAMS=camere()
    f=int(t*FPS)
    for i,(n,r) in enumerate(R.items()):
        a0=ACC.get(n,99); e=t-a0; on=e>0; bl=1 if ((t*1.0+i*.37)%3.4)<.11 else 0
        hop=(.45*max(0,math.sin(min(1,e/.4)*math.pi))) if on else 0
        r.palpebre(max(bl,.15)); r.sguardo(.5*math.sin(t*.8+i),.2); r.sopracciglia(-.15 if on and e<1.5 else 0,su=.3*max(0,1-e/1) if on else 0)
        r.bocca(.3*max(0,1-e/1) if on else .05,ride=on and e<2)
        r.muovi(z=hop+.012*math.sin(t*2.3+i),rx=.1*mol(t,a0,2.6,3) if on else 0,sc=(1,1,1-.12*mol(t,a0+.4,4,5)) if on else (1,1,1))
        if t<ACC['Campania']-.2: w_=t*1.6-(r.casa.y*.12+.5); r.muovi(z=.25*max(0,math.sin(min(1,max(0,w_))*math.pi)))
        if t>T['a9'][0]: r.muovi(z=.04*abs(math.sin(t*4+i*.7))); r.bocca(.1,ride=True)
    cam_,laz,lig,emi,sic,pie=[R[n] for n in ('Campania','Lazio','Liguria','Emilia-Romagna','Sicilia','Piemonte')]
    def parla(r,k,arr=0,salto=.1,fr=8):
        if T[k][0]-.1<t<T[k][1]+.3: v_=vol(k,t); r.bocca(max(.12,v_),1.1); r.sopracciglia(arr); r.muovi(z=salto*abs(math.sin((t-T[k][0])*fr)))
    parla(cam_,'cam',.45,.12); parla(laz,'laz',.55,.08,10); parla(lig,'lig',.2); parla(emi,'emi',.35); parla(pie,'pie',-.1,.05)
    for x in (cam_,laz):
        k='cam' if x is cam_ else 'laz'
        if T[k][0]-.1<t<T[k][1]+.3: x.muovi(z=.1*abs(math.sin((t-T[k][0])*8)),dx=.015*math.sin(t*60))
    # Sicilia litiga con se stessa: occhi a est, poi a ovest
    if T['sic1'][0]-.1<t<T['a7'][0]: sic.sguardo(.9,0); sic.bocca(max(.12,vol('sic1',t)),1.2); sic.sopracciglia(.45); sic.muovi(rz=-.1*tr(t,T['sic1'][0],T['sic1'][0]+.2))
    if T['sic2'][0]-.1<t<T['a7'][0]+.1: sic.sguardo(-.9,0); sic.bocca(max(.12,vol('sic2',t)),1.2); sic.sopracciglia(.45); sic.muovi(rz=.1*tr(t,T['sic2'][0]-.1,T['sic2'][0]+.1))
    if T['a7'][0]<t<T['a8'][0]: sic.sguardo(.9*math.sin(t*6),0); sic.sopracciglia(-.4,su=.2); sic.bocca(.2,ride=False)
    # piatti che compaiono
    compare(X['pizza'],PIATTO['Campania'],t); compare(X['carb'],PIATTO['Lazio'],t); compare(X['pesto'],PIATTO['Liguria'],t); compare(X['brodo'],PIATTO['Emilia-Romagna'],t)
    compare(X['ara1'],PIATTO['Sicilia'],t,2.3); compare(X['ara2'],PIATTO['Sicilia']+.15,t,2.3); compare(X['tart'],PIATTO['Piemonte'],t,2.3)
    # ananas: cade sulla pizza, poi viene calciato in mare
    an=X['ananas']; pz=cam_.ob.matrix_world@(X['pizza'].location+Vector((0,0,.2))); t1=T['cam'][0]-.5; t2=parola('cam',1)
    if t<t1: an.hide_render=True
    elif t<t2: k=min(1,(t-t1)/.35); an.hide_render=False; an.location=pz+Vector((0,0,1.6*(1-k*k))); an.scale=(1.5,)*3; an.rotation_euler=(0,0,t)
    else: lancio(an,pz,pz+Vector((-1.4,-.2,-.6)),t2,t,1.0,.9)
    for q in an.children_recursive: q.hide_render=an.hide_render
    spruzzo(X['spruzzi'][0],pz+Vector((-1.4,-.2,-.6-pz.z+.0)),t2+1.0,t,.8)
    # panna: cade vicino alla carbonara, Lazio la caccia
    pa=X['panna']; cb=laz.ob.matrix_world@(X['carb'].location+Vector((.38,.05,.17))); t1=T['laz'][0]-.35; t2=parola('laz',3)
    if t<t1: pa.hide_render=True
    elif t<t2: k=min(1,(t-t1)/.35); pa.hide_render=False; pa.location=cb+Vector((0,0,1.6*(1-k*k))); pa.scale=(.2,.14,.36); pa.rotation_euler=(0,0,.3)
    else: lancio(pa,cb,cb+Vector((1.4,-.3,-.6)),t2,t,1.0,.9)
    for q in pa.children_recursive: q.hide_render=pa.hide_render
    spruzzo(X['spruzzi'][1],Vector((cb.x+1.4,cb.y-.3,0)),t2+1.0,t,.8)
    # Liguria: pioggia di basilico
    tb=T['lig'][0]-.2; c=fc('Liguria')
    for j,o in enumerate(X['foglie']):
        r=random.Random(j); a=t-tb-j*.05
        if a<0 or a>2.5: o.hide_render=True; continue
        o.hide_render=False; o.location=c+Vector((r.uniform(-.6,.6)+.1*math.sin(a*3+j),r.uniform(-.4,.4),max(SP+.05,1.6-.9*a))); o.rotation_euler=(a*3+j,a*2,j)
    # Emilia: tortellini che saltano nel brodo
    for j,o in enumerate(X['tort']):
        a=t-PIATTO['Emilia-Romagna']-.2-j*.05; ang=j*.7+t*.8; d=.09+.04*(j%2)
        h=max(0,math.sin(max(0,a)*5+j))*.08 if T['emi'][0]<t<T['emi'][1]+.4 else 0
        o.location=(d*math.cos(ang),d*math.sin(ang),.15+h); o.rotation_euler=(1.2,0,ang)
    # arancini che saltano quando li chiamano
    for g,k in ((X['ara1'],'sic1'),(X['ara2'],'sic2')):
        if T[k][0]-.05<t<T[k][1]+.2: g.location.z=SP+.15*abs(math.sin((t-T[k][0])*9))
        else: g.location.z=SP
    # Piemonte: monete che volano via dal tartufo
    tm=parola('pie',3)
    for j,o in enumerate(X['monete']):
        b_=t-tm-j*.05; base=pie.ob.matrix_world@(X['tart'].location+Vector((0,0,.3)))
        if b_<0 or b_>1.6: o.hide_render=True; continue
        r=random.Random(j+40); o.hide_render=False; o.location=base+Vector((r.uniform(-.5,.5)*b_,r.uniform(-.4,.4)*b_,2.2*b_-1.6*b_*b_)); o.rotation_euler=(b_*9,b_*4,0)
    b,d,inc,g=camera(t); random.seed(f); guarda(cam,None,b,d,inc,g)
    nt=bpy.data.materials['mare'].node_tree
    for q in nt.nodes:
        if q.type=='TEX_NOISE':
            if nt.animation_data: nt.animation_data_clear()
            q.inputs['W'].default_value=t*.45
    bpy.context.view_layer.update()
    def pp(v): q=W2C(S,cam,v); return [round(q.x,4),round(1-q.y,4)]
    P={n:pp(r.ob.matrix_world@r.viso.location) for n,r in R.items()}
    P['ara1']=pp(X['ara1'].matrix_world.translation); P['ara2']=pp(X['ara2'].matrix_world.translation); return P
def scatta(t,file): P=stato(t); S.render.filepath=file; bpy.ops.render.render(write_still=True); return P

if __name__=='__main__':   # python film.py <pezzo> <pezzi> <cartella> [largo] [campioni]
    k,n,dove=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; w=int(sys.argv[4]) if len(sys.argv)>4 else 1080; os.makedirs(dove,exist_ok=True)
    costruisci(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 14); N=int(DUR*FPS); pos={}
    da=int(os.environ.get('DA','0')); M=N-da
    for f in range(da+M*k//n,da+M*(k+1)//n):
        q=os.path.join(os.path.abspath(dove),f'{f:05d}.jpg'); fatto=os.path.exists(q) and f'{f+1:05d}.jpg' in os.listdir(dove)
        pos[f]=stato(f/FPS) if fatto else scatta(f/FPS,q)
    json.dump(pos,open(os.path.join(dove,f'pos-{k:02d}.json'),'w'))

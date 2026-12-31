"""Primo sole del 2027: le regioni dormono dopo la festa e il sole le sveglia una alla volta, all'ora vera dell'alba nel capoluogo."""
import sys, json, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D,'..','..')); sys.path.insert(0, D); from regioni3d import *
from bpy_extras.object_utils import world_to_camera_view as W2C
FPS=30; MOT=os.environ.get('MOTORE') or os.path.join(D,'..','..','..','..'); RIL=os.path.join(MOT,'video/public/rilievo-italia.png')
V=json.load(open(os.path.join(D,'voci.json'))); PAUSA={'a1':.35,'cal':.2,'pug':.25,'a5':.2,'fri':.25,'a7':.25,'a8':.3,'a9':.15,'cal2':.1,'vda':.3}
T={};t=.15
for v in V: T[v['k']]=(t,t+v['fine']); t+=v['fine']+PAUSA.get(v['k'],.12)
DUR=t+.6
def parola(k,i): return T[k][0]+V[[v['k'] for v in V].index(k)]['w'][i][0]
# alba vera nei capoluoghi, 1 gennaio 2027 (astral, orizzonte piatto), in minuti dopo le 7:00
ALBA={'Calabria':12.5,'Puglia':18.0,'Basilicata':20.8,'Sicilia':23.2,'Campania':27.6,'Molise':28.3,'Abruzzo':35.9,'Lazio':38.0,'Marche':39.6,'Umbria':42.4,'Sardegna':43.3,
 'Friuli-Venezia Giulia':45.8,'Toscana':49.2,'Veneto':50.8,'Emilia-Romagna':51.4,'Trentino-Alto Adige':58.0,'Liguria':60.7,'Lombardia':63.5,'Piemonte':68.1,"Valle d'Aosta":72.0}
ORD=sorted(ALBA,key=ALBA.get)
# quando si sveglia nel video: sulla parola che la nomina
SV={'Calabria':parola('a2',5),'Puglia':parola('a3',4),'Basilicata':parola('a4',1),'Sicilia':parola('a4',2),'Campania':parola('a4',3),'Molise':parola('a4',4),
 'Abruzzo':parola('a5',0),'Lazio':parola('a5',1),'Marche':parola('a5',2),'Umbria':parola('a5',3),'Sardegna':parola('a5',4),'Friuli-Venezia Giulia':parola('a7',10),
 'Toscana':parola('a8',0),'Veneto':parola('a8',1),'Emilia-Romagna':parola('a8',2),'Trentino-Alto Adige':parola('a8',3),'Liguria':parola('a8',4),'Lombardia':parola('a8',5),'Piemonte':parola('a8',6),"Valle d'Aosta":parola('a9',3)}
# orologio: minuti dopo le 7 in funzione del tempo del video (punti fissi = le sveglie)
OR=[(0,2.0),(T['a2'][0],8.0)]+sorted((SV[n],ALBA[n]) for n in ORD); OR.append((DUR,74.0))
def orologio(t):
    for (a,x),(b,y) in zip(OR,OR[1:]):
        if a<=t<b: return x+(y-x)*(t-a)/(b-a)
    return OR[-1][1]
json.dump({'T':T,'DUR':DUR,'SV':SV,'ORD':ORD,'OR':OR},open(os.path.join(D,'tempi.json'),'w'))
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def tr(t,a,b): return ease((t-a)/(b-a))
def out(x): x=min(1,max(0,x)); return 1-(1-x)**3
def back(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def mol(t,a,fr=3.2,sm=3.5): return 0 if t<a else math.exp(-sm*(t-a))*math.sin((t-a)*fr*2*math.pi)
AMP=json.load(open(os.path.join(D,'amp.json')))
def voce(k,t):
    i=int((t-T[k][0])*30); A=AMP[k]; return min(1,A[i]*1.25) if 0<=i<len(A) and t<T[k][1]+.05 else 0

def costruisci(w,h,camp):
    global S,cam,R,X; S,cam=scena(w,h,camp,FPS); R=carica(RIL); vicini(os.path.join(MOT,'video/public/countries.json')); X={'luce':{}}
    # ogni regione ha la sua luce: spenta (notte) finché il sole non la tocca
    for n,r in R.items():
        m=r.ob.data.materials[0].copy(); r.ob.data.materials[0]=m; t=m.node_tree; b=t.nodes['Principled BSDF']; vc=[q for q in t.nodes if q.type=='VERTEX_COLOR'][0]
        mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        t.links.new(vc.outputs[0],mx.inputs[6]); t.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Emission Color'].default_value=(1,.55,.2,1); X['luce'][n]=(mx,b)
    # il sole: palla che sale dal mare a est, con alone
    s=sfera('sole-palla',.32,mat('solep','FFB347',.5),None); m=s.data.materials[0]; bb=m.node_tree.nodes['Principled BSDF']; bb.inputs['Emission Color'].default_value=(1,.62,.25,1); bb.inputs['Emission Strength'].default_value=14; X['sole']=s
    # coriandoli della festa (spariscono all'alba)
    X['cor']=[sfera('c',.035,mat('cor'+c,c,.4),None) for c in ['FF4D6D','FFD23F','3DDC97','4D9DE0','C77DFF']*14]
    S.frame_set(0)

SOLE0=Vector((*xy(19.0,39.3),-.18))
def stato(t):
    f=int(t*FPS); ck=orologio(t); notte=1-tr(ck,6,70)       # notte 1 -> 0 con l'orologio
    for i,(n,r) in enumerate(R.items()):
        e=t-SV[n]; sv=e>0; bl=1 if ((t*1.0+i*.37)%3.2)<.11 else 0; mx,b=X['luce'][n]
        acc=out(e/.35) if sv else 0; mx.inputs[7].default_value=(*[.3+.7*acc]*3,1); b.inputs['Emission Strength'].default_value=(.18*max(0,1-e/.6) if sv else 0)
        if not sv:
            res=math.sin(t*1.7+i)
            r.palpebre(1); r.sguardo(0,0); r.sopracciglia(0); r.bocca(.08+.06*res); r.muovi(z=.01*res,sc=(1,1,1+.05*res))
        else:
            hop=.45*max(0,math.sin(min(1,e/.42)*math.pi))+.1*max(0,math.sin(min(1,max(0,e-.42)/.22)*math.pi))
            r.palpebre(max(bl,.9*(1-back(e/.18))) if e>.18 else .9*(1-back(e/.18))); r.sguardo(.6*math.sin(t*.9+i)*(e>1.5)+.5*(e<1.5),.35 if e<1.5 else .1)
            r.sopracciglia(-.2,su=.3*max(0,1-e/1)); r.bocca(.4*max(0,1-e/1.2),ride=e<1.6)
            r.muovi(z=hop+.012*math.sin(t*2.3+i),rx=.12*mol(t,SV[n],2.6,3),sc=(1,1,1-.1*mol(t,SV[n]+.42,4,5)))
    cal,pug,fri,vda=R['Calabria'],R['Puglia'],R['Friuli-Venezia Giulia'],R["Valle d'Aosta"]
    # battute
    if T['cal'][0]-.1<t<T['cal'][1]+.3: cal.bocca(voce('cal',t),1.1,ride=voce('cal',t)<.05); cal.muovi(z=.18*abs(math.sin((t-T['cal'][0])*6)))
    if T['pug'][0]-.1<t<T['pug'][1]+.4: pug.sopracciglia(.45); pug.bocca(voce('pug',t)); pug.sguardo(-.8,-.2); pug.muovi(dx=.02*math.sin(t*55),z=.05)
    if T['a6'][0]<t<SV['Friuli-Venezia Giulia']:
        o=back((t-T['fri'][0]+.25)/.2) if t>T['fri'][0]-.25 else 0; fri.pal[1].rotation_euler=(math.radians(min(102,-75+205*(1-.75*o))),0,0); fri.sguardo(.6,.2); fri.sopracciglia(-.5*o,su=.2*o); fri.bocca(voce('fri',t))
    if T['cal2'][0]-.1<t<T['cal2'][1]+.3: cal.bocca(max(.5,voce('cal2',t)),1.3); cal.sopracciglia(.5); cal.muovi(z=.25*abs(math.sin((t-T['cal2'][0])*9)),sc=(1.05,1.05,1.05))
    if t>SV["Valle d'Aosta"]:   # la Valle d'Aosta non si sveglia davvero
        e=t-SV["Valle d'Aosta"]; o=back((t-T['vda'][0]+.1)/.2)*(1-tr(t,T['vda'][1]-.2,T['vda'][1]+.2)) if t>T['vda'][0]-.1 else 0
        vda.palpebre(1); vda.pal[0].rotation_euler=(math.radians(min(102,-75+205*(1-.5*o))),0,0); vda.sguardo(.3,.3); vda.sopracciglia(-.2*o); vda.bocca(max(voce('vda',t),.1)); vda.muovi(z=.01*math.sin(t*1.7),sc=(1,1,1+.05*math.sin(t*1.7)))
    # sole che sale, cielo e luce
    s=X['sole']; k=tr(t,0,T['a2'][0]+.5); s.location=SOLE0+Vector((0,0,.05+.9*k)); s.hide_render=t>T['a2'][0]-.05
    for q in s.children: q.hide_render=s.hide_render
    L=bpy.data.objects['sole'].data; Bk=S.world.node_tree.nodes['Background']; n=notte
    L.energy=3.0*(1-n)+.5*n; L.color=(1,.62+.3*(1-n),.38+.42*(1-n)); bpy.data.objects['sole'].rotation_euler=(math.radians(28-10*n),math.radians(62+12*n),math.radians(10))
    Bk.inputs[0].default_value=(.55-.47*n,.75-.65*n,1-.75*n,1); Bk.inputs[1].default_value=.55-.2*n
    rnd=random.Random(7)
    for i,o in enumerate(X['cor']):
        x,y=rnd.uniform(-2.5,3.5),rnd.uniform(-4.5,4); h=rnd.uniform(.5,3); v=rnd.uniform(.4,.9); z=h-(t*v)%3.5; o.hide_render=t>T['a2'][0]+1
        o.location=(x+.2*math.sin(t*2+i),y,z); o.scale=(1,.4,1); o.rotation_euler=(t*3+i,t*2,i)
    # camera
    c=lambda n:Vector(R[n].casa); sc=0
    if t<T['a2'][0]-.05: p=tr(t,0,T['a2'][0]); C=(c('Calabria').lerp(c('Puglia'),.5)+Vector((.8,.1,0)),9.0-1.6*p,38+4*p,-4+2*p)
    elif t<T['a3'][0]-.05: p=tr(t,T['a2'][0],T['a3'][0]); C=(c('Calabria')+Vector((.1,.1,.35)),4.4-.7*p,38,-20+8*p); sc=.04*max(0,1-(t-SV['Calabria'])/.3)*(t>SV['Calabria'])
    elif t<T['a4'][0]-.05: p=tr(t,T['a3'][0],T['a4'][0]); C=(c('Puglia')+Vector((R['Puglia'].ob['centro'][0],R['Puglia'].ob['centro'][1],.35)),4.4-.5*p,42,28-6*p)
    elif t<T['a6'][0]-.05: p=tr(t,T['a4'][0],T['a6'][0]); C=(c('Basilicata').lerp(c('Lazio'),p)+Vector((-.2*p,0,0)),10.0+3.0*p,55,8-14*p)
    elif t<T['a7'][0]-.05: p=tr(t,T['a6'][0],T['a7'][0]); C=(c('Friuli-Venezia Giulia')+Vector((.0,-.1,.35)),4.4-.7*p,46,18-6*p)
    elif t<T['a8'][0]-.05: p=tr(t,T['a7'][0],T['a8'][0]); C=(Vector((.2,0,0)).lerp(c('Emilia-Romagna'),.3*p),17.0-2*p,62,0)
    elif t<T['a9'][0]+1.2: p=tr(t,T['a8'][0],T['a9'][0]+1.2); C=(c('Toscana').lerp(c('Piemonte'),p)+Vector((0,.1,0)),8.0-.5*p,50,6-12*p)
    elif t<T['cal2'][0]-.05: p=tr(t,T['a9'][0]+1.2,T['cal2'][0]); C=(c("Valle d'Aosta")+Vector((0,.34,.3)),2.9-.4*p,76,-4)
    elif t<T['vda'][0]-.05: p=tr(t,T['cal2'][0],T['vda'][0]); C=(c('Calabria')+Vector((.1,.1,.35)),3.6-.6*p,36,-10); sc=.03
    elif t<T['a10'][0]-.05: p=tr(t,T['vda'][0],T['a10'][0]); C=(c("Valle d'Aosta")+Vector((0,.34,.3)),2.5-.3*p,76,-4+4*p)
    else: p=tr(t,T['a10'][0],DUR); C=(Vector((.3,.2,0)),16.5-1.5*p,58,4)
    random.seed(f); guarda(cam,None,*C[:4],scossa=sc)
    nt=bpy.data.materials['mare'].node_tree
    for q in nt.nodes:
        if q.type=='TEX_NOISE':
            if nt.animation_data: nt.animation_data_clear()
            q.inputs['W'].default_value=t*.45
    bpy.context.view_layer.update()
    def pp(v): q=W2C(S,cam,v); return [round(q.x,4),round(1-q.y,4)]
    return {n:pp(r.ob.matrix_world@r.viso.location) for n,r in R.items()}
def scatta(t,file): P=stato(t); S.render.filepath=file; bpy.ops.render.render(write_still=True); return P

if __name__=='__main__':   # python film.py <pezzo> <pezzi> <cartella> [largo] [campioni]
    k,n,dove=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; w=int(sys.argv[4]) if len(sys.argv)>4 else 1080; os.makedirs(dove,exist_ok=True)
    costruisci(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 14); N=int(DUR*FPS); pos={}
    da=int(os.environ.get('DA','0')); M=N-da
    for f in range(da+M*k//n,da+M*(k+1)//n):
        q=os.path.join(os.path.abspath(dove),f'{f:05d}.jpg'); fatto=os.path.exists(q) and f'{f+1:05d}.jpg' in os.listdir(dove)
        pos[f]=stato(f/FPS) if fatto else scatta(f/FPS,q)
    json.dump(pos,open(os.path.join(dove,f'pos-{k:02d}.json'),'w'))

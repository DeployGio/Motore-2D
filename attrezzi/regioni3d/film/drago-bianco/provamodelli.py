"""fotogrammi di prova: python provamodelli.py <stile> <largo> <campioni> <scene>"""
import sys,time,math; sys.path.insert(0,__file__.rsplit('/',1)[0])
import colora3d as K
K.STILE=sys.argv[1]; from colora3d import *
pulisci(); cam=scena(int(sys.argv[2]),int(sys.argv[3])); gruppo_mondo(); gruppo_matita('viso_tito',None,-9,-8)
GR.pop('viso_tito'); VAL.pop('viso_tito'); citta(); lib=libro(); d=Drago(); n=Bimbo('nina'); q=Bimbo('tito'); M=[Matita(c) for c in ('#4CCB5F','#FFC928','#FF5A6A')]; tar=Tartaruga(); gocce=[palla((0,0,-50),.14+.05*(i%4),mat(['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0'][i%6])) for i in range(70)]
def via(*o):
    for x in o: x.root.location=(0,0,-60)
def tutto(v):
    for k in ('verde','giallo','rosso'): riempi(k,v)
def cielo(v): VAL['cielo'].outputs[0].default_value=v
def azzera():
    via(tar,*M); [setattr(g,'location',(0,0,-50)) for g in gocce]; tutto(0); cielo(-1); [sfera(i,(0,0,0),-9) for i in range(3)]; d.root.scale=(1,.03,1); d.root.rotation_euler=(0,0,0); d.root.location=(0,-.06,.95); d.gira.rotation_euler=(0,0,.5); d.vola(0); d.scod(0); d.f.occhi(1); d.f.bocca(0); d.testa.rotation_euler=(0,0,0)
    for b in (n,q): b.capo(); b.braccia(); b.gambe(); b.f.occhi(1); b.f.ciglia(); b.f.bocca(0); b.root.rotation_mode='XYZ'; b.busto.scale=(1,1,1)
def s1(): # colorano: Nina a cavallo della matita verde
    azzera(); riempi('verde',.52); m=M[0].root; m.location=(-.15,-.25,2.35); m.rotation_euler=(.95,-.75,0); n.metti(-1.35,-1.35,3.05,.35); n.gambe(.7,.7); n.braccia((1.1,.2),(1.3,.1)); n.f.bocca(.9); n.capo(.05,.15,.1); q.metti(1.55,-3.0,0,-.5); q.braccia((0,2.5),(0,2.5)); q.f.bocca(.6); q.f.occhi(1,.3,.8); q.capo(-.25); guarda(cam,(.4,-10.2,2.2),(0,0,2.75),31)
def s2(): # si stacca dalla pagina
    azzera(); tutto(1); riempi('verde',1); d.root.scale=(1,1,1); d.root.location=(0,-1.7,.05); d.gira.rotation_euler=(0,0,.12); d.vola(.35); sfera(0,(0,-1.7,.5),5.2); d.f.bocca(.75,1.1); d.f.occhi(1,-.4,-.6); d.testa.rotation_euler=(.12,0,-.15); d.a[0].rotation_euler=(-.9,.5,0); d.a[1].rotation_euler=(-.9,-.5,0); n.metti(-1.75,-3.4,0,.55); n.braccia((0,2.4),(0,2.4)); n.f.bocca(.8); n.capo(-.2,.3); q.metti(1.75,-3.5,0,-.55); q.braccia((.6,1.2),(.6,1.2)); q.f.bocca(.35); q.f.occhi(1,.2,.6,1.12); q.f.ciglia(.35); q.capo(-.2,-.3); guarda(cam,(.3,-10.6,1.9),(0,-1.5,2.05),30)
def s3(): # lo starnuto di colori
    s2(); sfera(0,(-1,-2,.5),8.6); cielo(.36); d.gira.rotation_euler=(0,0,-.85); d.root.location=(1.9,-.9,.05); d.f.bocca(1.35,1.2); d.f.occhi(.07); d.testa.rotation_euler=(.1,0,0); lib.location.x=0; n.metti(2.35,-3.6,0,-.7); n.braccia((0,1.6),(0,1.6)); q.metti(-1.5,-3.6,0,.3); q.braccia((0,1.7),(0,1.7)); q.f.occhi(.07); q.f.bocca(0); q.capo(0,0,-.15); random.seed(3)
    for i,g in enumerate(gocce): u=i/70; a=random.uniform(-.5,.5); L=.5+u*6; g.location=(1.3-L*.78+random.uniform(-.5,.5)*L*.3,-2.3-L*.42+random.uniform(-.3,.3)*L*.4,2.1+random.uniform(-.55,.55)*L*.45+.3*L-.045*L*L)
    guarda(cam,(-.2,-13,2.8),(0,-1,2.6),30)
def s4(): # il volo: la citta' si colora sotto
    s2(); d.root.location=(0,-15,8.6); d.root.rotation_euler=(-.42,.12,math.pi*0); d.gira.rotation_euler=(0,0,.25); d.vola(-.1); d.f.bocca(.6); n.metti(-.42,-14.35,10.4,.3); q.metti(.5,-14.25,10.35,.1); n.gambe(1.2,1.2); q.gambe(1.2,1.2); n.braccia((0,2.3),(0,2.3)); q.braccia((0,2.3),(0,2.3)); q.f.bocca(.8); sfera(0,(0,8,0),21); sfera(1,(-3,-6,0),7); cielo(.42); guarda(cam,(1.2,-22.5,12.6),(0,-13.6,9.6),25)
def s5(): # la prossima: la tartaruga bianca
    s2(); sfera(0,(0,0,0),70); cielo(3); tar.root.scale=(1,.03,1); tar.gira.rotation_euler=(0,0,.45); tar.root.location=(0,-.06,1.75); tar.root.scale=(1.45,.03,1.45); d.root.location=(2.0,-2.6,.05); d.root.scale=(.62,.62,.62); d.gira.rotation_euler=(0,0,-.6); d.f.occhi(1,-.3,.6); n.metti(-1.5,-3.1,0,.5); n.braccia((0,.3),(1.2,1.9)); q.metti(-.3,-3.4,0,.2); q.f.bocca(.6); guarda(cam,(-.3,-11,2.1),(0,-.5,2.7),30)
for k in sys.argv[4].split(','):
    globals()['s'+k](); C.scene.render.filepath=f'/tmp/st_{K.STILE}_{k}.jpg'; bpy.ops.render.render(write_still=True)

import sys, json, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D,'..','..')); sys.path.insert(0, D); from regioni3d import *
from bpy_extras.object_utils import world_to_camera_view as W2C
FPS=30; MOT=os.environ.get('MOTORE') or os.path.join(D,'..','..','..','..'); RIL=os.path.join(MOT,'video/public/rilievo-italia.png')
V=json.load(open(os.path.join(D,'voci.json'))); PAUSA={'a4':.55,'a5':.35,'sar':.75,'a14':.25,'a1':.05,'fri':.25,'a15':.35,'a11':.05}
T={};t=.12
for v in V: T[v['k']]=(t,t+v['fine']); t+=v['fine']+PAUSA.get(v['k'],.14)
DUR=t; BUM=T['a4'][1]+.12; FLASH=T['a12'][0]-.25
json.dump({'T':T,'DUR':DUR,'BUM':BUM,'FLASH':FLASH},open(os.path.join(D,'tempi.json'),'w'))
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def tr(t,a,b): return ease((t-a)/(b-a))
def out(x): x=min(1,max(0,x)); return 1-(1-x)**3
def back(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def mol(t,a,fr=3.2,sm=3.5): return 0 if t<a else math.exp(-sm*(t-a))*math.sin((t-a)*fr*2*math.pi)
AMP=json.load(open(os.path.join(D,'amp.json')))   # volume della voce, 30 valori al secondo
def voce(k,t):
    i=int((t-T[k][0])*30); A=AMP[k]; return min(1,A[i]*1.25) if 0<=i<len(A) and t<T[k][1]+.05 else 0
CHI={'sic':'Sicilia','cal':'Calabria','cam':'Campania','lom':'Lombardia','fri':'Friuli-Venezia Giulia','sar':'Sardegna'}

def costruisci(w,h,camp):
    global S,cam,R,X; S,cam=scena(w,h,camp,FPS); R=carica(RIL); vicini(os.path.join(MOT,'video/public/countries.json')); X={}
    def sf(n,r,c,p=None,rough=.5): return sfera(n,r,mat('m'+c,c,rough),p)
    # schiuma: scia e spruzzi
    X['scia']=[sf('s',.075,'FFFFFF') for _ in range(130)]; X['spr']=[sf('p',.05,'FFFFFF') for _ in range(170)]
    X['scias']=[sf('s2',.075,'FFFFFF') for _ in range(110)]
    # Vesuvio
    c=R['Campania']; x,y=xy(14.43,40.83); x-=c.casa.x; y-=c.casa.y
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.2,radius2=.065,depth=.3); o=bpy.context.object; o.data.materials.append(mat('vulc','6B4A3C',.8)); o.parent=c.ob; o.location=(x-.1,y+.03,SP+.12); o.data.shade_smooth()
    l=sf('lava',.062,'FF5A1E',c.ob); l.location=(x-.1,y+.03,SP+.265); l.scale=(1,1,.4); X['ves']=(x-.1,y+.03); X['fumo']=[sf('f',.08,'E8E8EE',c.ob,.9) for _ in range(16)]
    # Etna: fuma quando la Sicilia è arrabbiata
    c=R['Sicilia']; x,y=xy(15.08,37.84); x-=c.casa.x; y-=c.casa.y
    bpy.ops.mesh.primitive_cone_add(vertices=28,radius1=.3,radius2=.07,depth=.42); o=bpy.context.object; o.data.materials.append(mat('etna','5A4A52',.85)); o.parent=c.ob; o.location=(x,y,SP+.2); o.data.shade_smooth()
    bpy.ops.mesh.primitive_cone_add(vertices=28,radius1=.155,radius2=.078,depth=.14); o=bpy.context.object; o.data.materials.append(mat('neve','FFFFFF',.7)); o.parent=c.ob; o.location=(x,y,SP+.36); o.data.shade_smooth()
    l=sf('lava2',.066,'FF5A1E',c.ob); l.location=(x,y,SP+.43); l.scale=(1,1,.4); X['etn']=(x,y); X['fumoE']=[sf('fe',.1,'F2F2F6',c.ob,.9) for _ in range(22)]
    # traghetto dello Stretto
    o=bpy.data.objects.new('nave',None); bpy.context.collection.objects.link(o); X['nave']=o
    for sz,ps,cc in (((.46,.17,.1),(0,0,.06),'F7F7F7'),((.47,.175,.03),(0,0,.02),'1E5FC4'),((.26,.13,.08),(-.03,0,.15),'FFFFFF'),((.2,.135,.025),(-.03,0,.155),'2A3B55'),((.07,.07,.09),(-.1,0,.23),'E8453C')):
        bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.scale=sz; q.location=ps; q.parent=o; q.data.materials.append(mat('n'+cc,cc,.35)); b=q.modifiers.new('b','BEVEL'); b.width=.02; b.segments=2
    # raccordo
    c=R['Lazio']; cx,cy=c.ob['centro']; rr=c.r*2.75; bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=.075,major_segments=64); o=bpy.context.object; o.scale.z=.35; o.parent=c.ob; o.location=(cx,cy,SP+.13); o.data.materials.append(mat('asf','3B3F48',.8)); X['gra']=o; X['auto']=[]
    for i in range(15):
        a=i/15*2*math.pi; p=bpy.data.objects.new('a',None); bpy.context.collection.objects.link(p); p.parent=c.ob
        for sz,ps,cc in (((.15,.075,.05),(0,0,.03),['E8453C','F5C518','FFFFFF','3D7BFF','35C46A'][i%5]),((.08,.066,.045),(-.01,0,.072),'22303F')):
            bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.scale=sz; q.location=ps; q.parent=p; q.data.materials.append(mat('c'+cc,cc,.25,coat=1))
        X['auto'].append((p,a,cx,cy,rr))
    # orologio
    c=R['Lombardia']; cx,cy=c.ob['centro']; o=bpy.data.objects.new('oro',None); bpy.context.collection.objects.link(o); o.parent=c.ob; o.location=(cx-.6,cy-.98,SP+.4); o.rotation_euler=(math.radians(42),0,0); X['oro']=o
    for r,z,c2 in ((.27,.0,'C9312B'),(.23,.035,'FFFDF5')):
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.09,vertices=48); q=bpy.context.object; q.parent=o; q.location=(0,0,z); q.data.materials.append(mat('o'+c2,c2,.3,coat=.6))
    X['lan']=[]
    for L,sp in ((.13,.03),(.18,.022)):
        p=bpy.data.objects.new('l',None); bpy.context.collection.objects.link(p); p.parent=o; p.location=(0,0,.09); bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.scale=(sp,L,.02); q.location=(0,L/2,0); q.parent=p; q.data.materials.append(mat('nero2','1A1A22',.4)); X['lan'].append(p)
    X['bordo']={r['n']:[Vector(xy(*p))-R[r['n']].casa.to_2d() for p in max(r['p'],key=len)] for r in json.load(open(os.path.join(QUI,'reg.json'))) if r['n'] in ('Sicilia','Sardegna','Calabria')}
    X['stretto']=min(((a,b) for a in X['bordo']['Sicilia'] for b in X['bordo']['Calabria']),key=lambda c:(c[0]+R['Sicilia'].casa.to_2d()-c[1]-R['Calabria'].casa.to_2d()).length)
    S.frame_set(0)

SIC0=(0,0); SICV=Vector((.36,.30,0)); FRI=Vector((1.02,.0,0))
ORD=['Calabria','Basilicata','Puglia','Campania','Molise','Abruzzo','Lazio','Umbria','Marche','Toscana','Emilia-Romagna','Liguria','Veneto','Lombardia','Friuli-Venezia Giulia','Piemonte','Trentino-Alto Adige','Valle d\'Aosta']
def stato(t):
    f=int(t*FPS); sogno=t<FLASH; rnd=random.Random(5); sic,cal,sar,fri=R['Sicilia'],R['Calabria'],R['Sardegna'],R['Friuli-Venezia Giulia']
    a1,a2,b2=T['a1'],T['a2'],T['sic']; via=a2[0]+.55
    # --- tutte: respiro, battito di ciglia, sguardo
    for i,(n,r) in enumerate(R.items()):
        e=t-(BUM+.05+.075*ORD.index(n)) if n in ORD else -1; sv=e>0 and sogno; bl=1 if ((t*1.0+i*.37)%3.1)<.1 else 0
        z=dx=dy=rx=ry=0; k=.92
        if sogno and n in ORD:
            if sv: z=.42*max(0,math.sin(min(1,e/.38)*math.pi))+.12*max(0,math.sin(min(1,max(0,e-.38)/.24)*math.pi)); rx=.16*mol(t,BUM+.05+.075*ORD.index(n),2.6,3); k=max(bl,.92*(1-back(e/.2)))
            r.palpebre(max(0,k)); r.sguardo(.5*math.sin(t*1.3+i),-.5 if sv else 0); r.sopracciglia(-.35 if sv else 0,su=.25 if 0<e<.8 else 0); r.bocca(.55*max(0,1-e/1.1) if sv else 0)
            r.muovi(dx=.05*out(e/.3) if sv else 0,dy=.07*out(e/.3) if sv else 0,z=z,rx=rx)
        elif not sogno: r.palpebre(1); r.sguardo(0,0); r.sopracciglia(0); r.bocca(0); r.muovi(z=.02*math.sin(t*2.2+i),sc=(1,1,1+.05*math.sin(t*2.2+i)))
    # --- Sicilia
    if sogno:
        k=tr(t,via+.35,BUM); k=k**1.35; car=tr(t,via-.35,via)*(1-tr(t,via,via+.18)); tre=.024*math.sin(t*70)*(1 if t<via else .4 if t<BUM else 0)
        q=mol(t,BUM,3.4,4); arr=t>=BUM; P=Vector((-.62,-.55,0))*(ease(tr(t,via-.9,via+.1)))*(1-k)+SICV*k
        fel=tr(t,T['a10'][0],T['a10'][0]+.3)*(1-tr(t,T['a10'][1],T['a10'][1]+.2)); hop=abs(math.sin((t-T['a10'][0])*7))*.28*fel
        sic.muovi(dx=P.x+tre-.1*q,dy=P.y-.1*q,z=hop+(.1*tr(t,via,via+.3)*(1-tr(t,BUM-.1,BUM))),rx=-.12*car+.1*q,ry=.14*(tr(t,via,via+.4)*(1-tr(t,BUM-.15,BUM)))+.05*math.sin(t*9)*(via<t<BUM),sc=(1+.05*q,1+.05*q,1-.12*q))
        if t<via-.35:
            u=(t+.17)/.42; g=abs(math.sin(u*math.pi)); fz=.6+.4*(int(u)%3==0); sic.muovi(dx=P.x+tre,dy=P.y,z=.2*g*fz,ry=.05*(-1)**int(u)*g,sc=(1+.05*(1-g)*fz,1+.05*(1-g)*fz,1-.13*(1-g)**2*fz))
        sic.palpebre((.36 if not arr else .12) if ((t+.4)%2.9)>.1 else 1); sic.sopracciglia(.42 if not arr else -.12); sic.sguardo((.55 if t<BUM else .15)+.0,.35)
        sic.bocca(max(voce('sic',t),.55*fel),1.1 if fel else 1,ride=fel>.02)
        if t<.5: sic.palpebre(.36)
        # Calabria si accorge
        if t<BUM and t>T['a3'][0]:
            sv=out((t-T['a3'][0]-.5)/.2); cal.palpebre(.92*(1-sv)); cal.sguardo(-.6*sv,-.7*sv); cal.sopracciglia(-.5*sv,su=.3*sv); cal.bocca(max(voce('cal',t),.3*sv)); s=.03*math.sin(t*60)*sv; cal.muovi(dx=s,z=.03*sv)
        elif BUM<=t<BUM+.5: cal.palpebre(1); cal.bocca(.9)
        # gag
        c=R['Campania']
        if T['a6'][0]<t<T['a7'][0]: d=tr(t,T['a6'][0]+.5,T['a6'][0]+.8)*(1-tr(t,T['cam'][0]-.1,T['cam'][0]+.1)); c.sguardo(-.9*d,-.2*d); c.sopracciglia(-.4*d); c.bocca(voce('cam',t)); c.palpebre(0 if (t%2.7)>.1 else 1)
        c=R['Lazio']
        if T['a7'][0]<t<T['a8'][0]: g=T['a7'][0]+.55; e=t-g; sf=max(0,math.sin(min(1,max(0,e)/.8)*math.pi)); c.palpebre(.12 if 0<e<.8 else .55+.2*tr(t,g+1.2,g+1.8)); c.sguardo(.7*math.sin(t*1.6),-.1); c.sopracciglia(.35*sf); c.bocca(.3*sf); c.muovi(dx=.02*math.sin(t*70)*sf,z=.2*sf,rx=.05*mol(t,g+.8,4,4),sc=(1,1,1-.1*mol(t,g+.8,4,5)))
        c=R['Lombardia']
        if T['a8'][0]<t<T['a9'][0]: d=1-tr(t,T['lom'][0]-.1,T['lom'][0]+.1); c.sguardo(0,-1*d); c.palpebre(.3+.1*d); c.sopracciglia(.35); c.bocca(voce('lom',t)); c.muovi(z=.05*abs(math.sin(t*14)))
        ff=T['a9'][0]+.9; k2=out((t-ff)/.9)
        if t>T['a9'][0]: fri.muovi(dx=FRI.x*k2+.04*mol(t,ff+.55,4,4),dy=FRI.y,z=.3*math.sin(min(1,max(0,(t-ff)/.5))*math.pi),ry=.25*math.sin(min(1,max(0,(t-ff)/.6))*math.pi)); fri.palpebre(0 if (t%2.3)>.1 else 1); fri.sguardo(.8*k2*(t<T['fri'][0]),-.1); fri.sopracciglia(-.4 if t<T['fri'][0] else 0); fri.bocca(max(voce('fri',t),.5*(ff<t<ff+.8)),ride=t>T['fri'][0]-.1)
        # Sardegna
        sar.palpebre(.55 if t<T['sar'][0] else .1 if (t%2.6)>.1 else 1); sar.sguardo(.9 if t<T['sar'][0]+.4 else .1,.2 if t<T['sar'][0]+.4 else 0); sar.sopracciglia(0 if t<T['sar'][0] else -.1,su=.35*tr(t,T['a11'][1]-.4,T['a11'][1]-.2)); sar.bocca(voce('sar',t),ride=t>T['sar'][0]+.9)
        g=T['sar'][1]; vv=max(0,t-g-.18); sar.muovi(dx=1.0*vv*vv*9+(.02*math.sin(t*75) if t>g-.3 else 0),dy=.35*vv*vv*9,z=.08*(t>g),ry=.2*tr(t,g,g+.3)-.1*tr(t,g-.3,g)*(t<g))
    else:
# notte: la Sicilia si allontana sonnambula, a passetti; la Calabria apre un occhio e la segue
        g=T['a13'][0]+1.55; u=max(0,t-g)/.62; n=min(int(u),9); q=u-int(u) if u<9 else 0; k=(n+ease(q/.6))/9 if u<9 else 1; h=math.sin(min(1,q/.6)*math.pi) if t>g and u<9 else 0
        k*=t<T['a15'][0]-.05; h*=t<T['a15'][0]-.05; sic.muovi(dx=-.46*k,dy=-.36*k,z=.02*math.sin(t*2.2)+.13*h,ry=.07*h*(-1)**n,rz=.03*h*(-1)**n,sc=(1,1,1+.05*math.sin(t*2.2)))
        o1=back((t-g-1.0)/.25); o2=back((t-T['a14'][0]-.35)/.2); fin=1-tr(t,T['a15'][0]+.1,T['a15'][0]+.35)
        cal.palpebre(1-.6*max(0,o1-.01)*fin); cal.pal[1].rotation_euler=(math.radians(min(102,-75+205*(1-.95*max(0,o2-.01)*fin))),0,0)
        if t>T['a14'][0]+.35 and fin>0: cal.pal[0].rotation_euler=(math.radians(min(102,-75+205*(1-(.6+.35*out((t-T['a14'][0]-.35)/.2))*fin))),0,0); cal.bocca(.35*fin)
        cal.sguardo(-.75,-.65); cal.sopracciglia(.3*o1*fin-.6*o2*fin,su=.25*max(0,o2)*fin); w=T['a15'][0]
        if t>w: sic.palpebre(1-.08*tr(t,w,w+.5)); sic.sopracciglia(.42*tr(t,w+.5,w+1.1))
    # scia della Sicilia e della Sardegna
    for lista,ob,on in ((X['scia'],sic,sogno and via<t<BUM+.5),(X['scias'],sar,sogno and t>T['sar'][1])):
        for i,o in enumerate(lista):
            u=(t*1.6+i*.618)%1; b=X['bordo']['Sicilia' if ob is sic else 'Sardegna']; g=int(t*1.6+i*.618); a=random.Random(i*991+g); o.hide_render=not on
            if on: q=a.choice(b); dv=Vector((.75,.65)) if ob is sic else Vector((.9,.35)); o.location=(*(ob.ob.location.to_2d()+q*1.02-dv*u*1.5+q.normalized()*.3*u),.02+.22*math.sin(u*math.pi)*a.random()); o.scale=[(1-u)*a.uniform(.5,1.5)]*3; o.scale.z*=.5
    imp=Vector((*xy(15.68,38.2),.2)); u=(t-BUM)
    for i,o in enumerate(X['spr']):
        a=rnd.uniform(0,6.28); v=rnd.uniform(.8,2.6); o.hide_render=not(0<u<1.0)
        if 0<u<1.0: o.location=imp+Vector((math.cos(a)*v*u,math.sin(a)*v*u,.1+3.4*rnd.random()*u-5*u*u*.6)); o.scale=[(1-u)*rnd.uniform(.7,1.9)]*3
    for i,o in enumerate(X['fumo']): u=(t*.5+i/16)%1; o.location=(X['ves'][0]+.1*math.sin(i*2+t)+.14*u+.05*math.sin(i*5),X['ves'][1]+.05*u+.04*math.cos(i*7),SP+.3+u*.6); o.scale=[.3+1.5*u*(1-u*.7)]*3
    rab=(1 if t<BUM else max(0,1-(t-BUM)*2)) if sogno else .12; rab=max(rab,.8*(T['a10'][0]<t<T['a11'][0]))
    for i,o in enumerate(X['fumoE']):
        u=(t*(.35+.9*rab)+i/22)%1; o.location=(X['etn'][0]-(.75 if sogno else .2)*u**1.3+(.05+.16*u)*math.sin(i*5+t),X['etn'][1]+.06*u*math.cos(i*7),SP+.45+u*(.35+.75*rab)); o.scale=[(.25+1.5*u*(1-u*.75))*(.4+.55*rab)*(.55 if T['cal'][0]-.05<t<T['a4'][0]-.05 else 1)]*3
    # traghetto: va e viene, poi la botta lo lancia sulla Calabria
    nv=X['nave']; m=Vector((*xy(15.63,38.02),0)); w=(t-BUM)/.95; nv.hide_render=False
    if not sogno: nv.location=m+Vector((.12*math.sin(t*.7),.12*math.cos(t*.7),.01*math.sin(t*3))); nv.rotation_euler=(0,.03*math.sin(t*2),.7)
    elif t<BUM: nv.location=m+Vector((.05+.1*math.sin(t*1.2),-.28*tr(t,BUM-1.2,BUM)+.1*math.cos(t),.015*math.sin(t*4))); nv.rotation_euler=(.06*math.sin(t*5),.05*math.sin(t*4),.7)
    else:
        A=m+Vector((.05,-.28,0)); B2=cal.casa+Vector((.12,-.62,SP+.16)); w=min(1,w); nv.location=A.lerp(B2,w)+Vector((0,0,2.0*4*w*(1-w)*.6+cal.ob.location.z*(w>=1))); nv.rotation_euler=(0,-2*math.pi*w+.12*mol(t,BUM+.95,3,4),.7+.9*w)
    lz=T['a7'][0]-.4<t<T['a8'][0]; X['gra'].hide_render=not lz
    for p,a,cx,cy,rr in X['auto']:
        for q in p.children: q.hide_render=not lz
        a2=a+.05*math.floor(t*2.2+a)*(1); a2=a+.02*max(0,math.sin(t*5+a*3)); p.location=(cx+rr*math.cos(a2),cy+rr*math.sin(a2),SP+.16+.008*max(0,math.sin(t*40+a*5))); p.rotation_euler=(0,0,a2+math.pi/2)
    lm=back((t-T['a8'][0]-.1)/.3)*(t<T['a9'][0]); X['oro'].scale=[max(.001,lm)]*3
    X['lan'][0].rotation_euler=(0,0,-1.9-.1*t); X['lan'][1].rotation_euler=(0,0,-t*2.2)
    # luce: sogno = mattina, realtà = notte
    L=bpy.data.objects['sole'].data; B=S.world.node_tree.nodes['Background']; al=tr(t,T['a15'][0]+.55,DUR); n=0 if sogno else 1-al
    L.energy=3.1*(1-n)+1.35*n; L.color=(1-.5*n,.93-.25*n,.8+.2*n); B.inputs[0].default_value=(.55-.42*n,.75-.52*n,1-.35*n,1); B.inputs[1].default_value=0.55+.1*n
    # camera
    sc=0; c=lambda n:R[n].casa; pr=Vector(c('Sicilia'))+Vector((.25,.1,.35)); INI=(pr,5.7,40,8)
    if t<via-.1: p=out(t/.7); p2=tr(t,.7,via); C=(pr+Vector((-.1,-.05,0))*p2,4.0+1.7*p-.7*p2,40,8); sc=.02
    elif t<T['a3'][0]: p=tr(t,via-.1,T['a3'][0]); C=(sic.ob.location+Vector((.35,.35,.3)),6.6-.9*p,33+4*p,30)
    elif t<T['cal'][0]-.05: p=(t-T['a3'][0])/1.5; C=(sic.casa.lerp(cal.casa,.42)+Vector((-.1,.1,0)),8.2-.5*p,50,-4)
    elif t<T['a4'][0]-.05: p=tr(t,T['cal'][0],T['cal'][1]); C=(cal.casa+Vector((.05,.05,.4)),4.6-.8*p,38,-14)
    elif t<BUM+.32: p=tr(t,T['a4'][0],BUM); C=(sic.casa.lerp(cal.casa,.56)+Vector((0,0,.1)),6.3-1.0*p,44,4); sc=.09*max(0,1-(t-BUM)/.32) if t>BUM else 0
    elif t<T['a6'][0]-.05: p=out((t-BUM-.32)/2.1); C=(Vector((.1,-.2,0)).lerp(Vector((-.2,.1,0)),p),15+6*p,50+6*p,10-10*p); sc=.05*max(0,1-(t-BUM-.32)/.6)
    elif t<T['a7'][0]-.05: p=tr(t,T['a6'][0],T['a7'][0]); C=(c('Campania')+Vector((0,.05,.35)),4.0-.5*p,42,-6+5*p)
    elif t<T['a8'][0]-.05: p=tr(t,T['a7'][0],T['a8'][0]); C=(c('Lazio')+Vector((R['Lazio'].ob['centro'][0]*.8,R['Lazio'].ob['centro'][1]*.6,.3)),5.1-.9*p,50,12-10*p)
    elif t<T['a9'][0]-.05: p=tr(t,T['a8'][0],T['a9'][0]); C=(c('Lombardia')+Vector((R['Lombardia'].ob['centro'][0],R['Lombardia'].ob['centro'][1]-.42,.3)),4.8-.8*p,49,-6)
    elif t<T['a10'][0]-.05: p=tr(t,T['a9'][0]+.6,T['a9'][0]+1.7); p2=tr(t,T['a9'][0]+1.9,T['fri'][1]); C=(fri.casa+Vector((.1+.85*p,-.12,.3)),5.6-.5*p-1.3*p2,46,-6+10*p2)
    elif t<T['a11'][0]-.05: p=tr(t,T['a10'][0],T['a11'][0]); C=(pr+Vector((.45,.35,.05)),6.0-.7*p,40,-4)
    elif t<T['sar'][0]-.05: p=tr(t,T['a11'][0],T['sar'][0]); C=(c('Sardegna').lerp(Vector((-1.2,-1.2,0)),.6*(1-p))+Vector((0,0,.2*p)),12.5-7.0*p,40,0+6*p)
    elif sogno: p=tr(t,T['sar'][0],T['sar'][1]); C=(c('Sardegna')+Vector((.15,0,.3)),5.0-.8*p,38,6)
    else:
        if t<T['a13'][0]-.05: p=tr(t,FLASH,T['a13'][0]); C=(pr,6.0-.3*p,40,8)
        elif t<T['a15'][0]-.05: p=tr(t,T['a13'][0],T['a15'][0]); C=(sic.casa.lerp(cal.casa,.46)+Vector((-.06-.16*p,.05,0)),8.3-.3*p,48,-2+5*p)
        else: p=tr(t,T['a15'][0],DUR); C=(pr,6.0-.3*p,40,8)
    random.seed(f); guarda(cam,None,*C[:4],scossa=sc)
    n=bpy.data.materials['mare'].node_tree
    for q in n.nodes:
        if q.type=='TEX_NOISE':
            if n.animation_data: n.animation_data_clear()
            q.inputs['W'].default_value=t*.45
    bpy.context.view_layer.update()
    def pp(v): q=W2C(S,cam,v); return [round(q.x,4),round(1-q.y,4)]
    m1,m2=X['stretto']
    return {'st1':pp(sic.ob.matrix_world@Vector((*m1,.25))),'st2':pp(cal.ob.matrix_world@Vector((*m2,.25))),'sic':pp(sic.ob.matrix_world@sic.viso.location),'sars':pp(sar.casa+Vector((0,.8,.6))),'slo':pp(Vector((*xy(14.9,46.45),.4))),'cal':pp(cal.ob.matrix_world@cal.viso.location)}
def scatta(t,file): P=stato(t); S.render.filepath=file; bpy.ops.render.render(write_still=True); return P

if __name__=='__main__':   # python film.py <pezzo> <pezzi> <cartella> [largo] [campioni]
    k,n,dove=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; w=int(sys.argv[4]) if len(sys.argv)>4 else 1080; os.makedirs(dove,exist_ok=True)
    costruisci(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 14); N=int(DUR*FPS); pos={}
    da=int(os.environ.get('DA','0')); M=N-da   # DA = primo fotogramma, per rifare solo la fine
    for f in range(da+M*k//n,da+M*(k+1)//n):
        q=os.path.join(os.path.abspath(dove),f'{f:05d}.jpg'); fatto=os.path.exists(q) and f'{f+1:05d}.jpg' in os.listdir(dove)   # se riparte, non rifà i fotogrammi già pronti
        pos[f]=stato(f/FPS) if fatto else scatta(f/FPS,q)
    json.dump(pos,open(os.path.join(dove,f'pos-{k:02d}.json'),'w'))

import sys,os,json
sys.argv=[sys.argv[0]]+sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv
BASE=open(os.path.dirname(os.path.abspath(__file__))+'/sprite.py').read().split('def mini(p,i,j)')[0]
exec(compile(BASE,'base','exec'))
from bpy_extras.object_utils import world_to_camera_view
VEC=['#7A5534','#5E6470','#3F5A3A','#8A3B2E','#E5392E','#3A7BE0','#FFC21A','#27B46A']
CAPS=['#3A2A1E','#2B2B33','#6B5A44','#1F1A17','#3A2417','#C99A45','#1B1418','#7A4A22']
def valigia(e): 
    V=mat('#B07A45',.7); box(.05,.5,.42,.5,.16,.36,V,e,.05); box(.05,.5,.64,.14,.05,.08,mat('#5A3B22',.6),e,.02)
def gente(p,i,j): # 8 direzioni x 8 vestiti, con valigia
    p.rotation_euler=(0,0,D(i*45)); e=omino(p,j,VEC[j],CAPS[j],k=1.0); valigia(e)
def nave(p,i,j):
    p.rotation_euler=(0,0,D(i*45)); N=mat('#1C1F27',.45); R=mat('#C23A2E',.5); B=mat('#F4F1E8',.4); F=mat('#D8402F',.4)
    prisma([(-5.2,.35),(4.6,.35),(5.6,1.7),(-5.3,1.7),(-5.5,1.2)],1.9,N,p,.1,1.15); prisma([(-5.0,0),(4.4,0),(4.7,.42),(-5.1,.42)],1.8,R,p,.05)
    box(-.3,0,2.05,7.6,1.7,.7,B,p,.06); box(-.6,0,2.65,5.6,1.5,.55,B,p,.05); box(1.9,0,3.15,1.2,1.2,.55,B,p,.05)
    for x in(-1.9,.2): cil(x,0,3.9,.42,1.9,F,p,'z',.4); cil(x,0,4.9,.43,.25,N,p,'z')
    for x in(-4.4,4.0): cil(x,0,3.6,.05,3.6,N,p,'z')
    for k in range(14):
        for s in(-1,1): sfera(-4.2+k*.64,s*.97,1.25,.09,.03,.09,mat('#FFE9A8',.3,0,1.5),p)
    for k in range(10):
        for s in(-1,1): box(-3.6+k*.75,s*.86,2.1,.3,.02,.25,VET,p,.01)
def treno(p,i,j):
    p.rotation_euler=(0,0,D(i*45)); N=mat('#20222A',.5); R=mat('#C9302C',.5); G=mat('#2E8B4F',.5); O=mat('#C8A24A',.4)
    if j==0:
        cil(.3,0,1.35,.62,3.4,N,p,'x'); box(-1.9,0,1.45,1.3,1.5,1.7,R,p,.06); box(-1.9,0,2.38,1.5,1.7,.15,N,p,.04); cil(1.5,0,2.2,.18,.6,N,p,'z',.26); cil(2.05,0,1.35,.55,.1,O,p,'x')
        box(0,0,.45,4.6,1.3,.3,N,p,.04); box(-1.9,-.76,1.7,.6,.02,.5,VET,p,.01); box(-1.9,.76,1.7,.6,.02,.5,VET,p,.01)
        for x in(-1.6,-.5,.6,1.5):
            for s in(-1,1): cil(x,s*.7,.5,.42 if x<0 else .32,.14,R,p)
        sfera(2.1,0,1.5,.14,.14,.14,FAR,p)
    else:
        box(0,0,1.45,4.9,1.6,1.9,G,p,.08); box(0,0,2.5,5.0,1.5,.2,mat('#3A3F4A',.5),p,.08)
        for k in range(5):
            for s in(-1,1): box(-1.8+k*.9,s*.81,1.75,.55,.02,.55,mat('#FFE9A8',.3,0,.6),p,.01)
        for x in(-1.7,1.7):
            for s in(-1,1): cil(x,s*.7,.45,.32,.14,N,p)
def aereo(p,i,j):
    p.rotation_euler=(0,0,D(i*45)); B=mat('#F4F6FA',.3); Bl=mat('#2F7BF0',.35)
    cil(0,0,1.4,.55,7,B,p,'x',None,.1); sfera(3.5,0,1.4,.55,.55,.55,B,p); sfera(-3.5,0,1.5,.9,.4,.38,B,p)
    box(.3,0,1.2,1.6,7.4,.14,B,p,.06); box(-3.3,0,2.3,1.0,.12,1.6,Bl,p,.05); box(-3.3,0,1.6,.8,2.6,.1,B,p,.04)
    for s in(-1,1): cil(.6,s*1.6,.85,.32,1.1,mat('#9AA3B2',.3),p,'x')
    box(0,0,1.15,6.6,1.12,.12,Bl,p,.02)
    for k in range(12):
        for s in(-1,1): sfera(2.2-k*.42,s*.53,1.62,.07,.02,.08,VET,p)
CH=['#F2D49B','#F7A58B','#A9D3E8','#F6E7C8','#C8E6A9','#F4B6C2']
def casa(p,i,j):
    p.rotation_euler=(0,0,D(-28)); W=mat(CH[i],.6); T=mat('#C8482E',.6); h=1.9+.5*(i%3)
    box(0,0,h/2,2.6,2.2,h,W,p,.05); prisma([(-1.45,h),(1.45,h),(0,h+1.0)],2.4,T,p,.04)
    for x in(-.7,.7): box(x,-1.11,h*.62,.42,.04,.5,mat('#3E6FA8',.3),p,.02); box(x,-1.13,h*.62,.6,.02,.6,mat('#FFFFFF',.5),p,.01)
    box(0,-1.11,.45,.5,.04,.9,mat('#6B3F1F',.6),p,.02)
    for y in(-.6,.6): box(1.31,y,h*.62,.04,.42,.5,mat('#3E6FA8',.3),p,.02)
def palazzo(p,i,j): # i = modello, j = 0 acceso, 1 spento
    p.rotation_euler=(0,0,D(-30)); W=mat(['#E8DCC4','#D9D2C8','#EBC9A0','#C9CFD6'][i%4],.6); h=[6,8,5,7][i%4]; L=mat('#FFD76A',.3,0,1.6) if j==0 else mat('#2A3346',.2,1)
    box(0,0,h/2,2.8,2.8,h,W,p,.05); box(0,0,h+.1,3.0,3.0,.2,mat('#8A8F99',.6),p,.03)
    for z in range(int(h/0.95)):
        for k in range(3):
            q=-0.9+k*0.9; zz=.7+z*.95
            box(q,-1.41,zz,.36,.04,.46,L,p,.01); box(1.41,q,zz,.04,.36,.46,L,p,.01)
def miniera():
    via(); inc=D(24)
    E=[mat(c,.9) for c in('#6B4A2E','#5A3D26','#7A5838','#4E3522','#654430')]
    for k,(z0,z1) in enumerate([(-1.6,0),(-7.5,-1.6),(-13.2,-7.5),(-19,-13.2),(-40,-19)]): box(0,0,(z0+z1)/2,32,6,z1-z0,E[k],None,.02)
    box(0,0,.15,32,6,.3,mat('#5FAE45',.8),None,.05)
    for tx,ty in((-11,1.5),(-9.5,-.5),(10.5,1),(12,-1.2),(-13,-1.5),(1,2)):
        cil(tx,ty,.9,.15,1.2,mat('#8A5A36',.9),None,'z'); cil(tx,ty,2.2,.9,1.8,mat('#3FA648',.9),None,'z',.05)
    BUI=mat('#170F0A',.9); LEG=mat('#9A6B3C',.7); LAM=mat('#FFD27A',.3,0,6); RA=mat('#8A8F99',.4)
    box(-6,-3.02,-9.5,1.5,.04,19,BUI,None,.01)
    G=[-5.5,-11.2,-17.0]; pts={'gall':[],'lamp':[],'pozzo':[],'torre':[]}
    for z in G:
        for a,b in((-11.5,-6.6),(-5.4,11.5)):
            box((a+b)/2,-3.02,z+.05,b-a,.04,2.3,BUI,None,.01)
            box((a+b)/2,-3.4,z-1.1,b-a,.6,.08,RA,None,.01)
            x=a+.4
            while x<b:
                for s in(-1,1): box(x,-3.3,z,.18,.18,2.3,LEG,None,.02)
                box(x,-3.3,z+1.12,.2,.5,.18,LEG,None,.02); x+=1.6
            x=a+1.2
            while x<b:
                sfera(x,-3.35,z+.85,.12,.12,.12,LAM,None); pl=bpy.data.lights.new('p','POINT'); pl.energy=60; pl.color=(1,.75,.4); po=bpy.data.objects.new('p',pl); S.collection.objects.link(po); po.location=(x,-3.6,z+.6); x+=3.2
            xc=a+2.2
            while xc<b-1:
                box(xc,-3.45,z-.75,1.1,.7,.6,mat('#5A5F6A',.5),None,.05); box(xc,-3.45,z-.42,1.0,.6,.15,mat('#1A1A1A',.9),None,.03); xc+=5.5
    for z in G: pts['gall'].append(z)
    # torre
    for s in(-1,1):
        o=box(-6+s*1.2,-2.3,4.2,.2,.2,8.6,mat('#2B2E36',.5),None,.02); o.rotation_euler=(0,s*-0.12,0)
    for z in(1.5,3.5,5.5,7.5): box(-6,-2.3,z,2.6-z*.2,.16,.16,mat('#2B2E36',.5),None,.02)
    w=cil(-6,-2.6,8.6,1.2,.2,mat('#2B2E36',.5),None,'y'); cil(-6,-2.75,8.6,.3,.2,mat('#C9302C',.5),None,'y')
    box(4,-1,1.6,6,3,3.2,mat('#A2533A',.8),None,.05); prisma([(1,3.2),(7,3.2),(4,4.6)],3,mat('#4A4F5A',.6),None,.05).location=(0,-1,0)
    cil(8.2,0,4.0,.45,8,mat('#8A4030',.8),None,'z'); box(-2,-1.5,.9,2.5,2,1.8,mat('#C9B48A',.8),None,.05)
    for z in G:
        for x in(-10,-8.2,-3.5,-1.5,1.2,3.6,6.3,8.8):
            e=omino(None,int(abs(x*3))%4,'#3A3F4A','#FFC21A',x,-3.5,z-1.1,.75); e.rotation_euler=(0,0,D(0 if int(x*10)%2 else 180))
    S.camera=co; co.rotation_euler=(D(90)-inc,0,0); D0=400; zc=-6; co.location=(0,-D0*math.cos(inc),zc+D0*math.sin(inc))
    lo.rotation_euler=(D(50),0,D(-30)); c.ortho_scale=44*9/16*1.0; r.resolution_x=1080; r.resolution_y=1920; c.sensor_fit='VERTICAL'; c.ortho_scale=44
    S.cycles.samples=SP; bpy.context.view_layer.update()
    def P(x,y,z): q=world_to_camera_view(S,co,Vector((x,y,z))); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
    out={'gall':[[P(a,-3.3,z) for a in(-11.5,-6.6,-5.4,11.5)] for z in G],'pozzo':[P(-6,-3,0),P(-6,-3,-18)],'torre':P(-6,-2.3,8.6),'suolo':P(0,-3,0),'fondo':P(0,-3,-24)}
    json.dump(out,open(OUT+'miniera.json','w')); r.film_transparent=False; W.node_tree.nodes['Background'].inputs[0].default_value=(.55,.72,.95,1)
    r.filepath=OUT+'miniera.png'; bpy.ops.render.render(write_still=True); print('miniera ok',out,flush=True)
ZC.update(nave=1.8,treno=1.2,aereo=1.4,casa=1.6,palazzo=4.2,gente=.9)
T=dict(gente=lambda:foto('gente',8,8,int(110*k),2.4,52,SP,gente,1.0),nave=lambda:foto('nave',8,1,int(420*k),13,30,SP,nave,.8),treno=lambda:foto('treno',8,2,int(260*k),6.6,48,SP,treno,.75),
 aereo=lambda:foto('aereo',8,1,int(300*k),9,48,SP,aereo,.8),casa=lambda:foto('casa',6,1,int(200*k),4,30,SP,casa,1.3),palazzo=lambda:foto('palazzo',4,2,int(200*k),5,30,SP,palazzo,2.0),miniera=miniera)
for n in sys.argv[1].split(','): T[n]()

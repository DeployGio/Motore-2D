import sys, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from piedi import *
MOT=os.path.join(D,'..','..','..','..'); w=int(sys.argv[1]) if len(sys.argv)>1 else 405
S,cam=scena(w,w*16//9,int(sys.argv[2]) if len(sys.argv)>2 else 10,30); R=carica(os.path.join(MOT,'video/public/rilievo-italia.png'))
stanza(); gradinata(); tavolo_torta()
bpy.data.objects['sole'].rotation_euler=(math.radians(50),math.radians(-18),0); bpy.data.objects['sole'].data.angle=.25
FILE=[['Molise','Valle d\'Aosta','Umbria','Liguria','Basilicata','Marche','Abruzzo'],['Friuli-Venezia Giulia','Campania','Trentino-Alto Adige','Calabria','Veneto','Lazio','Puglia'],['Piemonte','Lombardia','Emilia-Romagna','Toscana','Sicilia','Sardegna']]
ALT={'Molise':1.05,'Valle d\'Aosta':1.0,'Umbria':1.25,'Liguria':1.1,'Basilicata':1.25,'Marche':1.35,'Abruzzo':1.3,'Sardegna':2.0,'Sicilia':1.5,'Puglia':1.7,'Calabria':1.8,'Emilia-Romagna':1.25,'Lombardia':1.7,'Piemonte':1.9,'Toscana':1.8,'Lazio':1.6,'Campania':1.45,'Veneto':1.5,'Friuli-Venezia Giulia':1.25,'Trentino-Alto Adige':1.6}
P={}
for j,fila in enumerate(FILE):
    for i,n in enumerate(fila):
        p=P[n]=Inpiedi(R[n],ALT[n]); x=(i-(len(fila)-1)/2)*1.32; p.metti(x,j*1.45+.4,z=.9*j,salto=.12*abs(math.sin(i*2+j)))
        p.posa(.5+.5*math.sin(i*1.3+j),.5+.5*math.cos(i*1.7+j)); r=R[n]; r.palpebre(.12); r.sguardo(-x*.06,-.15); r.bocca(.4,ride=True); r.sopracciglia(0,su=.2); p.cappello(i+j)
for nome,(b,d,inc,g) in {'largo':(Vector((0,1.0,2.3)),25,10,0),'vicino':(Vector((-.9,.5,1.25)),7.5,7,10)}.items():
    guarda(cam,None,b,d,inc,g); bpy.context.view_layer.update(); S.render.filepath=os.path.abspath(f'/tmp/cp/{nome}2.jpg'); bpy.ops.render.render(write_still=True)

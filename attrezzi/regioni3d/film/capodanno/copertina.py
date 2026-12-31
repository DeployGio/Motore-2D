"""Copertina: l'Italia di notte, Campania accesa sotto i fuochi, titolo. python copertina.py [largo]"""
import os, sys; w=int(sys.argv[1]) if len(sys.argv)>1 else 1080
D=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(D,'film.py')).read().split("\nif __name__")[0])
from PIL import Image, ImageDraw, ImageFont
costruisci(w,w*16//9,20 if w>700 else 10); t=parola('a2',2)+1.25; stato(t)
for n in ('Campania','Lazio','Piemonte','Emilia-Romagna','Lombardia','Trentino-Alto Adige'):
    mx,b=X['luce'][n]; mx.inputs[7].default_value=(1,1,1,1)
c=R['Campania']; c.palpebre(0); c.sguardo(.3,.5); c.bocca(.6,1.2,ride=True); c.sopracciglia(-.2,su=.3); c.muovi(z=.1)
for sc_ in X['fuochi']:
    for o in sc_: o.scale=tuple(v*2.2 for v in o.scale)
bpy.context.view_layer.update(); guarda(cam,None,fc('Campania')+Vector((-.5,1.2,.5)),9.5,44,-10)
S.render.filepath=os.path.join(D,'cop.jpg'); bpy.ops.render.render(write_still=True)
im=Image.open(os.path.join(D,'cop.jpg')).convert('RGBA').resize((1080,1920)); d=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts/Anton.ttf'),s)
d.text((540,290),'COSA FA OGNI',font=F(150),fill='white',anchor='mm',stroke_width=18,stroke_fill='#10182E')
d.text((540,460),'REGIONE',font=F(170),fill='#FFD42A',anchor='mm',stroke_width=18,stroke_fill='#10182E')
q=Image.new('RGBA',(900,230)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,892,222),30,fill='#FF3B4E',outline='#10182E',width=14); e.text((450,114),'A CAPODANNO?',font=F(120),fill='#FFFFFF',anchor='mm'); q=q.rotate(-3,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,((1080-q.width)//2,1330))
im.convert('RGB').save(os.path.join(D,'copertina.jpg'),quality=93)

"""Copertina: Sicilia arrabbiata in primo piano, Calabria spaventata. python copertina.py [largo]"""
import os, sys; w=int(sys.argv[1]) if len(sys.argv)>1 else 1080
D=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(D,'film.py')).read().split("\nif __name__")[0])
from PIL import Image, ImageDraw, ImageFont
costruisci(w,w*16//9,48 if w>700 else 12); stato(T['a3'][0]+1.0); sic,cal=R['Sicilia'],R['Calabria']
sic.muovi(dx=-.05,dy=.02,z=.1,ry=.06,rz=.04); sic.palpebre(.3); sic.sopracciglia(.5); sic.sguardo(.75,.3); sic.bocca(.16,1.5); cal.palpebre(0); cal.sguardo(-.9,-.75); cal.sopracciglia(-.55,su=.3); cal.bocca(.85)
bpy.context.view_layer.update(); guarda(cam,None,sic.casa.lerp(cal.casa,.47)+Vector((.02,.12,.1)),7.0,46,2)
S.render.filepath=os.path.join(D,'cop.jpg'); bpy.ops.render.render(write_still=True)
im=Image.open(os.path.join(D,'cop.jpg')).convert('RGBA').resize((1080,1920)); d=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts/Anton.ttf'),s)
d.text((540,330),'LA SICILIA',font=F(236),fill='white',anchor='mm',stroke_width=20,stroke_fill='#10182E')
q=Image.new('RGBA',(980,250)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,972,242),30,fill='#FFD42A',outline='#10182E',width=14); e.text((490,122),'SE NE VA!',font=F(190),fill='#D92B2B',anchor='mm'); q=q.rotate(3,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,((1080-q.width)//2,1250))
im.convert('RGB').save(os.path.join(D,'copertina.jpg'),quality=93)

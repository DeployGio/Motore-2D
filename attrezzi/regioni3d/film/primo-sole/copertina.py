"""Copertina: la Calabria sveglia e illuminata, le altre che dormono al buio, il sole che sorge. python copertina.py [largo]"""
import os, sys; w=int(sys.argv[1]) if len(sys.argv)>1 else 1080
D=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(D,'film.py')).read().split("\nif __name__")[0])
from PIL import Image, ImageDraw, ImageFont
costruisci(w,w*16//9,20 if w>700 else 10); t=SV['Calabria']+1.1; stato(t); cal=R['Calabria']
cal.palpebre(0); cal.sguardo(.4,.45); cal.bocca(.5,1.2,ride=True); cal.sopracciglia(-.2,su=.3); cal.muovi(z=.12)
s=X['sole']; s.hide_render=False; s.location=Vector((*xy(17.75,38.75),.05)); s.scale=(1.1,1.1,1.1)
for o in X['cor']: o.hide_render=True
bpy.context.view_layer.update(); guarda(cam,None,Vector(cal.casa)+Vector((.45,.55,.2)),6.2,36,-6)
S.render.filepath=os.path.join(D,'cop.jpg'); bpy.ops.render.render(write_still=True)
im=Image.open(os.path.join(D,'cop.jpg')).convert('RGBA').resize((1080,1920)); d=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts/Anton.ttf'),s)
d.text((540,300),'IL PRIMO SOLE',font=F(170),fill='white',anchor='mm',stroke_width=18,stroke_fill='#10182E')
d.text((540,480),'DEL 2027',font=F(170),fill='#FFD42A',anchor='mm',stroke_width=18,stroke_fill='#10182E')
q=Image.new('RGBA',(980,230)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,972,222),30,fill='#FFD42A',outline='#10182E',width=14); e.text((490,114),'CHI LO VEDE PRIMA?',font=F(112),fill='#D92B2B',anchor='mm'); q=q.rotate(3,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,((1080-q.width)//2,1290))
im.convert('RGB').save(os.path.join(D,'copertina.jpg'),quality=93)

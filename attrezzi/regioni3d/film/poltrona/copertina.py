"""Copertina: la poltrona vuota e le regioni con la barba finta, titolo. python copertina.py [largo]"""
import os, sys; w=int(sys.argv[1]) if len(sys.argv)>1 else 1080
D=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(D,'film.py')).read().split("\nif __name__")[0])
from PIL import Image, ImageDraw, ImageFont
costruisci(w,w*16//9,20 if w>700 else 10); scatta(T['a7'][0]+1.3,os.path.join(D,'cop.jpg'))
im=Image.open(os.path.join(D,'cop.jpg')).convert('RGBA').resize((1080,1920)); d=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype(os.path.join(D,'..','..','..','..','video/public/fonts/Anton.ttf'),s)
d.text((540,250),'UNA POLTRONA',font=F(160),fill='white',anchor='mm',stroke_width=18,stroke_fill='#10182E')
q=Image.new('RGBA',(1000,270)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,992,262),30,fill='#FF3B4E',outline='#10182E',width=14); e.text((500,134),'PER LA PIÙ VECCHIA',font=F(112),fill='#FFFFFF',anchor='mm'); q=q.rotate(-3,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,((1080-q.width)//2,350))
q=Image.new('RGBA',(620,200)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,612,192),30,fill='#FFD42A',outline='#10182E',width=12); e.text((310,100),'È LA TUA?',font=F(120),fill='#10182E',anchor='mm'); q=q.rotate(4,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,((1080-q.width)//2,1500))
im.convert('RGB').save(os.path.join(D,'copertina.jpg'),quality=93)

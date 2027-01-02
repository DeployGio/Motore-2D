"""Copertina verticale su due righe. python copertina_corto.py <immagine> <uscita> "RIGA BIANCA" "RIGA A COLORI" """
import sys; from PIL import Image,ImageDraw,ImageFont
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size; d=ImageDraw.Draw(im); K=['#FF4D5E','#FF9A1F','#FFD21F','#3CC455','#2FA4F5','#A56BFF','#FF7AB8']
for n,(r,y,lar) in enumerate([(sys.argv[3],250,W*.62),(sys.argv[4],455,W-130)]):
    f=ImageFont.truetype('LilitaOne-Regular.ttf',100); f=f.font_variant(size=int(min(215,100*lar/(f.getlength(r)+len(r)*10)))); tot=sum(f.getlength(c)+10 for c in r); P=[]; x=(W-tot)/2
    for c in r: P.append((c,x+f.getlength(c)/2)); x+=f.getlength(c)+10
    for st,col in ((34,'#1B1A24'),(15,'#FFFFFF'),(0,None)):
        for i,(c,cx) in enumerate(P):
            if c!=' ': d.text((cx,y+(0.00022*(cx-W/2)**2)),c,font=f,anchor='mm',fill=col or ('#FF8A1F' if n==0 else K[i%7]),stroke_width=st,stroke_fill=col or None)
im.save(sys.argv[2],quality=93)

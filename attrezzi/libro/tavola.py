"""Tavola delle scene per Gio: python tavola.py <storia> <uscita.jpg>  (usa le immagini di foglio16.sh)"""
import sys,glob,json,os; from PIL import Image,ImageDraw,ImageFont
P=json.load(open(f'storie/{sys.argv[1]}-parole.json')); F=sorted(glob.glob('/tmp/libro_f/*.jpg')); S=json.load(open(f'storie/{sys.argv[1]}-tempi.json'))['SCENE']; w,h,b=640,360,62; C=3; R=-(-len(F)//C); im=Image.new('RGB',(C*(w+16)+16,R*(h+b+14)+16),'#FFFDF6'); d=ImageDraw.Draw(im); f=ImageFont.truetype('LilitaOne-Regular.ttf',25)
for i,p in enumerate(F):
    t=float(os.path.basename(p)[:-4]); s=next(s for s in S if s[1]<=t<s[2]); tx=' '.join(x[1] for r in P for x in r if s[1]-.3<=r[0][0]<s[2]-.3) or 'solo musica'; x=16+i%C*(w+16); y=16+i//C*(h+b+14); im.paste(Image.open(p).resize((w,h),3),(x,y)); d.text((x+4,y+h+6),f"{s[0][:2]}. {tx}",font=f if f.getlength(tx)<590 else f.font_variant(size=int(25*575/f.getlength(tx))),fill='#1B1A24')
im.save(sys.argv[2],quality=90)

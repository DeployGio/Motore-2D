"""Copertina con titolo ad arco, prima meta' bianca da colorare e seconda a colori. python copertina2.py <immagine> <uscita> "PAROLE BIANCHE" "PAROLE A COLORI" """
import sys,math; from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size; A,B=sys.argv[3:5]; t=A+' '+B; K=['#FF4D5E','#FF9A1F','#FFD21F','#3CC455','#2FA4F5','#A56BFF','#FF7AB8']; F=ImageFont.truetype('LilitaOne-Regular.ttf',100); F=F.font_variant(size=int(100*(W-150)/(F.getlength(t)+len(t)*8)))
L=Image.new('RGBA',(W,H)); S=Image.new('RGBA',(W,H)); tot=F.getlength(t)+len(t)*8; x=(W-tot)/2; n=0
for i,c in enumerate(t):
    w=F.getlength(c); cx=x+w/2; x+=w+8
    if c==' ': continue
    u=(cx-W/2)/(W/2); y=150+70*u*u; g=Image.new('RGBA',(420,420)); d=ImageDraw.Draw(g); col='#FFFFFF' if i<len(A) else K[n%7]; n+=i>=len(A)
    d.text((210,210),c,font=F,anchor='mm',fill='#1B1A24',stroke_width=26,stroke_fill='#1B1A24'); d.text((210,210),c,font=F,anchor='mm',fill=col,stroke_width=11,stroke_fill='#FFFFFF' if i>=len(A) else '#FFFFFF'); d.text((210,210),c,font=F,anchor='mm',fill=col,stroke_width=3 if i<len(A) else 0,stroke_fill='#1B1A24')
    g=g.rotate(-u*9+(4 if i%2 else -4),resample=Image.BICUBIC); L.alpha_composite(g,(max(0,min(W-420,int(cx-210))),max(0,int(y-210)))) if 0<=cx-210<=W-420 and y>=210 else L.paste(g,(int(cx-210),int(y-210)),g)
S.paste((27,26,36,120),(0,12),L.getchannel('A').point(lambda v:v*120//255)); S=S.filter(ImageFilter.GaussianBlur(9)); im=Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'),S),L).convert('RGB'); im.save(sys.argv[2],quality=93)

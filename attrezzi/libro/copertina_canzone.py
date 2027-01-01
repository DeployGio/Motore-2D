"""Copertina 16:9 mezza bianca e mezza colorata. python copertina_canzone.py <bianca.jpg> <colori.jpg> <uscita.jpg> RIGA1 RIGA2"""
import sys,os; from PIL import Image,ImageDraw,ImageFont
b,c=[Image.open(p).convert('RGB') for p in sys.argv[1:3]]; W,H=c.size; m=Image.new('L',(W,H),0); K0=float(os.environ.get('TAGLIO',.56)); P=[(W*K0,0),(W*(K0-.16),H)]  
ImageDraw.Draw(m).polygon([P[0],(W,0),(W,H),P[1]],fill=255); im=Image.composite(c,b,m); d=ImageDraw.Draw(im); d.line(P,fill='#FFFFFF',width=26); d.line([(x-15,y) for x,y in P],fill='#1B1A24',width=7); d.line([(x+15,y) for x,y in P],fill='#1B1A24',width=7)
K=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']; n=0; t=' '.join(sys.argv[4:]); f=ImageFont.truetype('LilitaOne-Regular.ttf',10); f=f.font_variant(size=int(10*(W-190)/f.getlength(t))); x=(W-f.getlength(t))/2
for ch in t:
    d.text((x,215),ch,font=f,fill=K[n%6],anchor='lm',stroke_width=24,stroke_fill='#1B1A24'); x+=f.getlength(ch); n+=ch!=' '
im.save(sys.argv[3],quality=92)

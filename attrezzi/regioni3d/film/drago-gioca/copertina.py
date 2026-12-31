"""Copertina: python copertina.py <grezzo.mp4> <uscita.jpg>  (fotogramma dello starnuto + titolo)"""
import sys,os,subprocess,io
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); b=subprocess.run(['ffmpeg','-v','error','-ss','25.13','-i',sys.argv[1],'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
im=Image.open(io.BytesIO(b)).convert('RGB'); w=im.width; k=w/900
im=im.crop((int(20*k),int(50*k),int(890*k),int((50+870*16/9)*k))).resize((1080,1920),Image.LANCZOS)
d=ImageDraw.Draw(im); C=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']
def riga(s,y,sz,col):
    f=ImageFont.truetype(D+'/../drago-bianco/LilitaOne-Regular.ttf',sz); x=(1080-d.textlength(s,font=f))/2
    for i,c in enumerate(s): d.text((x,y),c,font=f,fill=col[i%len(col)],anchor='lm',stroke_width=20,stroke_fill='#1B1A24'); x+=d.textlength(c,font=f)
riga('STARNUTISCE',190,165,['#FFFFFF']); riga('COLORI!',375,250,C)
im.save(sys.argv[2],quality=93)

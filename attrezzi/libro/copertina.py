"""python copertina.py <storia> <secondo> <uscita.jpg> [scritta]"""
import sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); st,t,out=sys.argv[1:4]; s=sys.argv[4] if len(sys.argv)>4 else 'CHI È?'
subprocess.run(['node',D+'/rendi.mjs',st,'foglio','/tmp/cop',t],check=True); im=Image.open(f'/tmp/cop/{float(t):05.2f}.jpg').convert('RGB'); d=ImageDraw.Draw(im); f=ImageFont.truetype(D+'/LilitaOne-Regular.ttf',270); x=(1080-f.getlength(s))/2
for i,c in enumerate(s): d.text((x,195),c,font=f,fill=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0'][i%6],anchor='lm',stroke_width=22,stroke_fill='#1B1A24'); x+=f.getlength(c)
im.save(out,quality=93)

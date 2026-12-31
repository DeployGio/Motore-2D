from film import *
from PIL import Image,ImageDraw
costruisci(270,480,8); print('DUR',DUR)
ts=[0.02,1.5,3.5,SV['Calabria']+.3,T['cal'][0]+.6,SV['Puglia']+.3,T['pug'][0]+.6,SV['Sicilia']+.2,SV['Molise']+.3,SV['Lazio']+.2,SV['Sardegna']+.3,T['a6'][0]+.8,T['fri'][0]+.4,T['a7'][0]+1,SV['Friuli-Venezia Giulia']+.3,SV['Veneto'],SV['Lombardia']+.2,SV['Piemonte']+.3,T['a9'][0]+2,T['cal2'][0]+.3,T['vda'][0]+.6,T['a10'][0]+1,DUR-.03]
if len(sys.argv)>1: ts=[ts[int(i)] for i in sys.argv[1].split(',')]
W=Image.new('RGB',(8*272,-(-len(ts)//8)*484)); d=ImageDraw.Draw(W)
for i,t in enumerate(ts): scatta(t,os.path.abspath('p.jpg')); W.paste(Image.open('p.jpg'),(i%8*272,i//8*484)); d.text((i%8*272+4,i//8*484+4),f'{t:.1f}',fill='yellow')
W.save('prova.png')

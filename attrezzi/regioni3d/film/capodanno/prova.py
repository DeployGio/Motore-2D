from film import *
from PIL import Image,ImageDraw
costruisci(270,480,8); print('DUR',DUR)
ts=[0.02,1.0,2.5,ACC['Campania']+.3,parola('a2',4),T['cam'][0]+.3,T['cam'][1],ACC['Lazio']+.2,parola('a3',6)+.4,parola('a3',6)+.9,T['laz'][0]+.5,ACC['Piemonte']+.4,parola('a4',2)+.3,T['pie'][0]+.3,ACC['Emilia-Romagna']+.5,parola('a5',3),parola('a5',8)+.5,T['emi'][0]+.5,ACC['Lombardia']+.5,ACC['Trentino-Alto Adige']+.5,T['a7'][1],T['a8'][0]+.6,T['vda'][0]+.6,T['a9'][0]+.5,MEZ-.2,MEZ+.5,MEZ+1.2,T['a10'][0]+1,DUR-.6,DUR-.03]
if len(sys.argv)>1: ts=[ts[int(i)] for i in sys.argv[1].split(',')]
W=Image.new('RGB',(8*272,-(-len(ts)//8)*484)); d=ImageDraw.Draw(W)
for i,t in enumerate(ts): scatta(t,os.path.abspath('p.jpg')); W.paste(Image.open('p.jpg'),(i%8*272,i//8*484)); d.text((i%8*272+4,i//8*484+4),f'{t:.1f}',fill='yellow')
W.save('prova.png')

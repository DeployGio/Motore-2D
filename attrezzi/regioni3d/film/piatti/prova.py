from film import *
from PIL import Image,ImageDraw
costruisci(270,480,8); print('DUR',DUR)
ts=[0.02,1.5,3.2,PIATTO['Campania']+.3,T['cam'][0]-.1,T['cam'][0]+1.2,PIATTO['Lazio']+.4,T['laz'][0]+.3,T['laz'][1],PIATTO['Liguria']+.4,T['lig'][0]+.6,PIATTO['Emilia-Romagna']+.4,T['emi'][0]+.5,PIATTO['Sicilia']+.5,T['sic1'][0]+.3,T['sic2'][0]+.3,T['a7'][0]+1,PIATTO['Piemonte']+.4,T['pie'][1]-.3,T['a9'][0]+1,T['a9'][0]+3,DUR-.03]
if len(sys.argv)>1: ts=[ts[int(i)] for i in sys.argv[1].split(',')]
W=Image.new('RGB',(8*272,-(-len(ts)//8)*484)); d=ImageDraw.Draw(W)
for i,t in enumerate(ts): scatta(t,os.path.abspath('p.jpg')); W.paste(Image.open('p.jpg'),(i%8*272,i//8*484)); d.text((i%8*272+4,i//8*484+4),f'{t:.1f}',fill='yellow')
W.save('prova.png')

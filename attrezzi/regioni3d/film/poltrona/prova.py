from film import *
from PIL import Image,ImageDraw
costruisci(270,480,6); print('DUR',DUR)
ts=[0.02,.6,1.3,1.8,2.4,4,7,9,TC['Campania']+.1,TC['Campania']+.6,T['cam'][0]+.4,TC['Trentino-Alto Adige']+.5,TC['Sicilia']+.5,TC['Lombardia']+.5,T['lom'][0]+1,TC['Puglia']+.5,TC['Emilia-Romagna']+.5,TC['Veneto']+.6,T['a5'][0]+2,TC['Basilicata']+.5,TC["Valle d'Aosta"]+.5,TC['Marche']+.4,TC['Piemonte']+.4,TC['Toscana']+.5,T['tos'][0]+.7,TC['Molise']+.6,T['mol'][0]+.5,TC['Friuli-Venezia Giulia']+.6,T['a9'][0]+1,T['a9'][0]+3,TC['Sardegna']+.6,TC['Liguria']-.5,TC['Liguria']+.6,T['lig'][0]+1,T['lig'][1]+.8,T['a12'][0]+1,T['a12'][0]+3,DUR-.03]
if len(sys.argv)>1: ts=[ts[int(i)] for i in sys.argv[1].split(',')]
W=Image.new('RGB',(10*272,-(-len(ts)//10)*484)); d=ImageDraw.Draw(W)
for i,t in enumerate(ts): scatta(t,os.path.abspath('p.jpg')); W.paste(Image.open('p.jpg'),(i%10*272,i//10*484)); d.text((i%10*272+4,i//10*484+4),f'{t:.1f}',fill='yellow')
W.save('prova.png')

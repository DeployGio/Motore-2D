from film import *
from PIL import Image,ImageDraw
costruisci(270,480,8); print('DUR',DUR,BUM,FLASH)
ts=[0.02,.6,2.0,T['a2'][1],T['sic'][0]+.8,T['a3'][0]+1,T['cal'][0]+1,BUM-.1,BUM+.15,BUM+.9,BUM+1.8,T['a6'][0]+1.3,T['cam'][0]+.5,T['a7'][0]+1.5,T['a8'][0]+1.2,T['lom'][0]+.6,T['a9'][0]+.4,T['a9'][0]+1.5,T['fri'][0]+.3,T['a10'][0]+.6,T['a11'][0]+.9,T['sar'][0]+1.2,T['sar'][1]+.6,T['a12'][0]+.5,T['a13'][0]+1,T['a14'][0]+1,T['a15'][0]+.6,DUR-.03]
if len(sys.argv)>1: ts=[ts[int(i)] for i in sys.argv[1].split(',')]
W=Image.new('RGB',(7*272,-(-len(ts)//7)*484)); d=ImageDraw.Draw(W)
for i,t in enumerate(ts): scatta(t,os.path.abspath('p.jpg')); W.paste(Image.open('p.jpg'),(i%7*272,i//7*484)); d.text((i%7*272+4,i//7*484+4),f'{t:.1f}',fill='yellow')
W.save('prova.png')

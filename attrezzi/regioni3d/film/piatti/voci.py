import certifi; certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import asyncio, edge_tts, json, subprocess
N=('it-IT-IsabellaNeural','+10%','+0Hz')
CAM=('it-IT-DiegoNeural','+12%','+4Hz'); LAZ=('it-IT-GiuseppeMultilingualNeural','+5%','-8Hz'); PIE=('it-IT-ElsaNeural','+10%','-10Hz'); EMI=('it-IT-ElsaNeural','+18%','+30Hz'); VDA=('it-IT-DiegoNeural','-18%','-22Hz')
CAM=('it-IT-DiegoNeural','+12%','+4Hz'); LAZ=('it-IT-GiuseppeMultilingualNeural','+5%','-8Hz'); LIG=('it-IT-ElsaNeural','+8%','-12Hz'); EMI=('it-IT-ElsaNeural','+18%','+30Hz'); SIC1=('it-IT-DiegoNeural','+10%','-14Hz'); SIC2=('it-IT-IsabellaNeural','+12%','+25Hz'); PIE=('it-IT-GiuseppeMultilingualNeural','-5%','-18Hz')
L=[('a1',N,'Ogni regione ha un piatto. E guai a chi lo tocca.'),
('a2',N,'Campania: la pizza.'),('cam',CAM,"L'ananas? Fuori!"),
('a3',N,'Lazio: la carbonara.'),('laz',LAZ,'La panna?! Ma sei matto?'),
('a4',N,'Liguria: il pesto.'),('lig',LIG,'Solo basilico nostro!'),
('a5',N,'Emilia: i tortellini.'),('emi',EMI,'In brodo! Non con la panna!'),
('a6',N,'Sicilia: gli arancini.'),('sic1',SIC1,'Arancino!'),('sic2',SIC2,'Arancina!'),('a7',N,'La Sicilia non è d\'accordo neanche con se stessa.'),
('a8',N,'Piemonte: il tartufo.'),('pie',PIE,'Costo più della tua macchina.'),
('a9',N,'E la tua regione, quale piatto non si tocca? Scrivilo nei commenti.')]
async def go():
    out=[]
    for k,(v,r,p),t in L:
        c=edge_tts.Communicate(t,v,rate=r,pitch=p,boundary='WordBoundary'); a=b'';w=[]
        async for x in c.stream():
            if x['type']=='audio': a+=x['data']
            elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
        open(f'v_{k}.mp3','wb').write(a); subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{k}.mp3','-ar','48000','-ac','1',f'v_{k}.wav'])
        fine=w[-1][0]+w[-1][1]; out.append({'k':k,'t':t,'chi':'N' if v==N[0] else k,'w':w,'fine':fine}); print(k,round(fine,2),len(w),len(t.split()),t)
    json.dump(out,open('voci.json','w'),ensure_ascii=False); print(sum(o['fine'] for o in out))
asyncio.run(go())
import wave, numpy as np
A={}
for v in json.load(open('voci.json')):
    w=wave.open(f"v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
json.dump(A,open('amp.json','w'))

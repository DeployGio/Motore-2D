import certifi; certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import asyncio, edge_tts, json, subprocess
N=('it-IT-IsabellaNeural','+10%','+0Hz')
CAM=('it-IT-DiegoNeural','+12%','+4Hz'); LAZ=('it-IT-GiuseppeMultilingualNeural','+5%','-8Hz'); PIE=('it-IT-ElsaNeural','+10%','-10Hz'); EMI=('it-IT-ElsaNeural','+18%','+30Hz'); VDA=('it-IT-DiegoNeural','-18%','-22Hz')
L=[('a1',N,'È mezzanotte. Cosa fa ogni regione a Capodanno?'),
('a2',N,'La Campania spara i botti più forti di tutti.'),('cam',CAM,'E dalla finestra butto le cose vecchie!'),
('a3',N,'Il Lazio, a Roma, si tuffa nel Tevere.'),('laz',LAZ,'Ahò, è gelato!'),
('a4',N,'Il Piemonte stappa lo spumante di Asti.'),('pie',PIE,'Cin cin!'),
('a5',N,'In Emilia zampone e lenticchie: più ne mangi, più soldi fai.'),('emi',EMI,'Allora ne mangio tre piatti!'),
('a6',N,'La Lombardia taglia il panettone.'),('a7',N,'Il Trentino scende dalle piste con le fiaccole.'),
('a8',N,"E la Valle d'Aosta?"),('vda',VDA,"Svegliatemi l'anno prossimo..."),
('a9',N,'Tre, due, uno... Buon anno!'),
('a10',N,'E tu a mezzanotte cosa fai? Scrivilo nei commenti.')]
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

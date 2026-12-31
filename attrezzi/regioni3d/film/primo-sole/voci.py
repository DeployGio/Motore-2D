import asyncio, edge_tts, json, subprocess
N=('it-IT-IsabellaNeural','+10%','+0Hz')
CAL=('it-IT-ElsaNeural','+20%','+40Hz'); PUG=('it-IT-DiegoNeural','+8%','-6Hz'); FRI=('it-IT-GiuseppeMultilingualNeural','+0%','-10Hz'); VDA=('it-IT-DiegoNeural','-18%','-22Hz')
L=[('a1',N,'Primo gennaio. Quale regione vede per prima il sole del duemilaventisette?'),
('a2',N,'Alle sette e dodici: la Calabria!'),('cal',CAL,'Buon anno! Sono la prima!'),
('a3',N,'Sei minuti dopo, la Puglia.'),('pug',PUG,'Ma io sono più a est!'),
('a4',N,'Poi Basilicata, Sicilia, Campania, Molise.'),('a5',N,'Abruzzo, Lazio, Marche, Umbria, Sardegna.'),
('a6',N,'E il Friuli, il più a est di tutti?'),('fri',FRI,'Perché è ancora buio?'),
('a7',N,"D'inverno conta di più stare a sud. Trieste arriva solo dodicesima."),
('a8',N,'Toscana, Veneto, Emilia, Trentino, Liguria, Lombardia, Piemonte.'),
('a9',N,"E l'ultima? La Valle d'Aosta, alle otto e dodici. Un'ora dopo la Calabria."),
('cal2',CAL,'Sveglia!'),('vda',VDA,'Altri cinque minuti...'),
('a10',N,'Da te a che ora sorge? Scrivilo nei commenti.')]
async def go():
    out=[]
    for k,(v,r,p),t in L:
        c=edge_tts.Communicate(t,v,rate=r,pitch=p,boundary='WordBoundary'); a=b'';w=[]
        async for x in c.stream():
            if x['type']=='audio': a+=x['data']
            elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
        open(f'v_{k}.mp3','wb').write(a); subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{k}.mp3','-ar','48000','-ac','1',f'v_{k}.wav'])
        fine=w[-1][0]+w[-1][1]; out.append({'k':k,'t':t,'chi':'N' if v==N[0] else k,'w':w,'fine':fine}); print(k,round(fine,2),t)
    json.dump(out,open('voci.json','w'),ensure_ascii=False); print(sum(o['fine'] for o in out))
asyncio.run(go())
import wave, numpy as np
A={}
for v in json.load(open('voci.json')):
    w=wave.open(f"v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
json.dump(A,open('amp.json','w'))

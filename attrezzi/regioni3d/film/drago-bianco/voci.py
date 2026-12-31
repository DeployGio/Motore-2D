import certifi, os
if os.path.exists('/root/.ccr/ca-bundle.crt'): certifi.where=lambda:'/root/.ccr/ca-bundle.crt'   # solo nel cloud di Claude
import asyncio, edge_tts, json, subprocess, wave, os, sys, numpy as np
OUT=os.environ.get('VOCI','.')
N=('it-IT-IsabellaNeural','+4%','+6Hz'); NI=('it-IT-ElsaNeural','+10%','+42Hz'); TI=('it-IT-ElsaNeural','+6%','+12Hz'); DR=('it-IT-GiuseppeMultilingualNeural','-4%','+8Hz')
L=[('a1',N,'In questa città è tutto bianco. Come un libro da colorare!'),('ni1',NI,'Ma se colori una cosa, si sveglia!'),('ti1',TI,'Coloriamo il drago!'),
('ni2',NI,'Verde!'),('ti2',TI,'Giallo!'),('ni3',NI,'E rosso!'),('a2',N,'Il drago apre un occhio. Poi l\'altro.'),('dr1',DR,'Ciao!'),('a3',N,'Ma gli prude il naso.'),('dr2',DR,'Et... et... Etciù!'),
('a4',N,'Ops! Starnutisce colori!'),('ni4',NI,'Tito! Hai il naso blu!'),('ti3',TI,'Fallo ancora!'),('a5',N,'E volando volando, colorano tutta la città.'),('a6',N,'Tutta? No! È rimasta bianca la tartaruga.'),('ti4',TI,'La coloriamo domani?')]
async def go():
    out=[]
    for k,(v,r,p),t in L:
        c=edge_tts.Communicate(t,v,rate=r,pitch=p,boundary='WordBoundary'); a=b'';w=[]
        async for x in c.stream():
            if x['type']=='audio': a+=x['data']
            elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
        open(f'{OUT}/v_{k}.mp3','wb').write(a); subprocess.run(['ffmpeg','-v','error','-y','-i',f'{OUT}/v_{k}.mp3','-ar','48000','-ac','1',f'{OUT}/v_{k}.wav'])
        fine=w[-1][0]+w[-1][1]; out.append({'k':k,'t':t,'chi':k[:-1] if k[0]!='a' else 'N','w':w,'fine':fine}); print(k,round(fine,2),[(round(x[0],2),x[2]) for x in w])
    json.dump(out,open('voci.json','w'),ensure_ascii=False); print(sum(o['fine'] for o in out)); A={}
    for v in out:
        w=wave.open(f"{OUT}/v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
    json.dump(A,open('amp.json','w'))
asyncio.run(go())

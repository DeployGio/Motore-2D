import asyncio, edge_tts, json, subprocess
N=('it-IT-IsabellaNeural','+10%','+0Hz')
L=[('a1',N,'La Sicilia si è stufata di aspettare il ponte.'),('a2',N,'E stamattina parte da sola.'),
('sic',('it-IT-DiegoNeural','+5%','-12Hz'),'Permesso! Arrivo io!'),('a3',N,'Mancano tre chilometri.'),
('cal',('it-IT-ElsaNeural','+22%','+45Hz'),'No, no, no! Frena!'),('a4',N,'Due. Uno.'),
('a5',N,"E si sveglia tutta l'Italia."),('a6',N,'La Campania controlla subito il Vesuvio.'),
('cam',('it-IT-ElsaNeural','+12%','+5Hz'),'Stavolta non è stato lui!'),('a7',N,'Il Lazio non si muove. È fermo sul raccordo.'),
('a8',N,'La Lombardia guarda l\'orologio.'),('lom',('it-IT-GiuseppeMultilingualNeural','+25%','+20Hz'),'Facciamo veloce? Ho una riunione!'),
('a9',N,'E il Friuli, con la spinta, finisce in Slovenia.'),('fri',('it-IT-DiegoNeural','+0%','+40Hz'),'Buongiorno!'),
('a10',N,'La Sicilia è felice. Non è più un\'isola.'),('a11',N,'Ma da lontano qualcuno ha visto tutto.'),
('sar',('it-IT-GiuseppeMultilingualNeural','-5%','-25Hz'),'Ah. Quindi si può fare?'),
('a12',N,'Purtroppo era solo un sogno.'),('a13',N,'Nella realtà la Sicilia fa il contrario. Ogni anno si allontana dalla Calabria.'),
('a14',N,'Di un millimetro, o poco più.'),('a15',N,'E quando si sveglia...')]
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

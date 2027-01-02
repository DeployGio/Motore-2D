import certifi; certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import asyncio, edge_tts, json, subprocess
N=('it-IT-IsabellaNeural','+20%','+0Hz'); H=('it-IT-GiuseppeMultilingualNeural','+8%','-12Hz')
CAM=('it-IT-DiegoNeural','+12%','+6Hz'); LOM=('it-IT-ElsaNeural','+12%','+8Hz'); TOS=('it-IT-DiegoNeural','+2%','+14Hz'); MOL=('it-IT-ElsaNeural','+18%','+32Hz'); LIG=('it-IT-DiegoNeural','-4%','-20Hz'); SAR=('it-IT-ElsaNeural','-6%','-28Hz')
L=[('a1',N,"Alla festa c'è una sola poltrona. E spetta alla regione più vecchia d'Italia."),
('a2',N,"Conta l'età media di chi ci abita. La tua si siederebbe?"),('lom1',LOM,'Ahi, la schiena!'),
('h1',H,'Documenti, prego!'),('a3',N,"Campania: 44,8. La più giovane d'Italia."),('cam',CAM,'Ma ho il bastone!'),('h2',H,'Al tavolo dei bambini!'),
('a4',N,'Trentino-Alto Adige, 45, Sicilia, 46.'),('h3',H,'Fuori!'),
('a5',N,'Calabria e Lombardia, 46 e mezzo.'),('lom2',LOM,'Ma io sono stanca, lavoro troppo!'),('h4',H,'Non conta.'),
('a6',N,'Lazio e Puglia, 47 pari. Emilia-Romagna e Veneto, 47 e qualcosa.'),('h5',H,'Fuori anche voi!'),
('a7',N,'Siamo a metà, e la poltrona è ancora vuota. La tua è ancora in gara?'),
('a8',N,"Abruzzo, Basilicata, Valle d'Aosta, Marche: 48. Piemonte e Toscana, poco di più."),('tos',TOS,'Li porto benissimo.'),('h6',H,'Appunto. Fuori!'),
('a9',N,'Umbria e Molise, 48 e mezzo.'),('mol',MOL,'Almeno mi avete vista!'),
('a10',N,'Terzo posto, Friuli-Venezia Giulia: quasi 49.'),
('h7',H,'Ne restano due.'),('sar',SAR,'È mia. Ho i centenari!'),
('a12',N,'Sardegna: 49,6. Liguria: 49,7.'),('lig1',LIG,'Finalmente!'),
('h8',H,'Ah, dimenticavo: chi si siede, paga la torta.'),('lig2',LIG,'Sardegna, prego, siediti tu.'),
('a14',N,'E la tua regione la voleva, la poltrona? Scrivilo nei commenti.')]
async def go():
    out=[]
    for k,(v,r,p),t in L:
        c=edge_tts.Communicate(t,v,rate=r,pitch=p,boundary='WordBoundary'); a=b'';w=[]
        async for x in c.stream():
            if x['type']=='audio': a+=x['data']
            elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
        open(f'v_{k}.mp3','wb').write(a); subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{k}.mp3','-ar','48000','-ac','1',f'v_{k}.wav'])
        fine=w[-1][0]+w[-1][1]; out.append({'k':k,'t':t,'chi':'N' if v==N[0] else k.rstrip('12345678'),'w':w,'fine':fine}); print(k,round(fine,2),[x[2] for x in w])
    json.dump(out,open('voci.json','w'),ensure_ascii=False); print(sum(o['fine'] for o in out))
asyncio.run(go())
import wave, numpy as np
A={}
for v in json.load(open('voci.json')):
    w=wave.open(f"v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
json.dump(A,open('amp.json','w'))

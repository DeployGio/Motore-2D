import certifi; certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import asyncio, edge_tts, json, subprocess
N=('it-IT-IsabellaNeural','+10%','+0Hz')
CAM=('it-IT-DiegoNeural','+12%','+6Hz'); LOM=('it-IT-ElsaNeural','+12%','+8Hz'); TOS=('it-IT-GiuseppeMultilingualNeural','+6%','-6Hz'); MOL=('it-IT-ElsaNeural','+18%','+32Hz'); LIG=('it-IT-DiegoNeural','-8%','-20Hz')
L=[('a1',N,'Venti regioni, una sola festa di compleanno. Chi è la più vecchia d\'Italia? Non è quella che pensi. E la tua, quante candeline ha?'),
('a2',N,'La più giovane: Campania, neanche 45 anni.'),('cam',CAM,'E si vede!'),
('a3',N,'Trentino-Alto Adige, 45. Sicilia, 46. Calabria e Lombardia, 46 e mezzo.'),('lom',LOM,'Io? Al massimo trenta.'),
('a4',N,'Lazio e Puglia, 47 pari. Emilia-Romagna. Veneto.'),
('a5',N,'Siamo a metà. Se la tua manca ancora, prepara il fiato.'),
('a6',N,'Abruzzo e Basilicata, quasi 48. Valle d\'Aosta. Marche. Piemonte. Toscana.'),('tos',TOS,'Li porto benissimo.'),
('a7',N,'Umbria e Molise, 48 e mezzo.'),('mol',MOL,'Ci sono anch\'io!'),
('a8',N,'Terza, Friuli-Venezia Giulia: quasi 49.'),
('a9',N,'Ne restano due: la Sardegna, terra dei centenari, e la Liguria.'),
('a10',N,'Seconda, per un soffio: la Sardegna.'),
('a11',N,'La più vecchia d\'Italia è la Liguria: quasi 50 anni di media.'),('lig',LIG,'Sì, ma la torta non la pago io.'),
('a12',N,'E la tua regione, se li porta bene? Scrivilo nei commenti.')]
async def go():
    out=[]
    for k,(v,r,p),t in L:
        c=edge_tts.Communicate(t,v,rate=r,pitch=p,boundary='WordBoundary'); a=b'';w=[]
        async for x in c.stream():
            if x['type']=='audio': a+=x['data']
            elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
        open(f'v_{k}.mp3','wb').write(a); subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{k}.mp3','-ar','48000','-ac','1',f'v_{k}.wav'])
        fine=w[-1][0]+w[-1][1]; out.append({'k':k,'t':t,'chi':'N' if v==N[0] else k,'w':w,'fine':fine}); print(k,round(fine,2),[x[2] for x in w])
    json.dump(out,open('voci.json','w'),ensure_ascii=False); print(sum(o['fine'] for o in out))
asyncio.run(go())
import wave, numpy as np
A={}
for v in json.load(open('voci.json')):
    w=wave.open(f"v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
json.dump(A,open('amp.json','w'))

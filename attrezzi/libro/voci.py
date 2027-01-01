"""Voci di "Chi si nasconde nel libro?". VOCI=<cartella> python voci.py <storia.json>   (serve edge-tts, pyworld)"""
import certifi, os, sys
if os.path.exists('/root/.ccr/ca-bundle.crt'): certifi.where=lambda:'/root/.ccr/ca-bundle.crt'   # solo nel cloud di Claude
import asyncio, edge_tts, json, subprocess, wave, numpy as np, pyworld as pw
OUT=os.environ['VOCI']; SR=48000; S=json.load(open(sys.argv[1])); P=5.
def wav(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f64le','-'],capture_output=True).stdout,np.float64)
def piccola(x,k):   # formanti piu' alte: voce da animaletto
    f,t=pw.harvest(x,SR,f0_floor=90,f0_ceil=700,frame_period=P); sp=pw.cheaptrick(x,f,t,SR); ap=pw.d4c(x,f,t,SR); n=sp.shape[1]; i=np.arange(n)/k
    return pw.synthesize(f,np.ascontiguousarray([np.exp(np.interp(i,np.arange(n),np.log(r+1e-16))) for r in sp]),ap,SR,P)
async def una(k,chi,testo):
    v=S['voci'][chi]; c=edge_tts.Communicate(testo,v['nome'],rate=v['rate'],pitch=v['pitch'],boundary='WordBoundary'); a=b''; w=[]
    async for x in c.stream():
        if x['type']=='audio': a+=x['data']
        elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
    p=f'{OUT}/_{k}.mp3'; open(p,'wb').write(a); x=wav(p); os.remove(p)
    if v.get('formanti'): x=piccola(x,v['formanti'])
    x=x/np.abs(x).max()*.85; o=wave.open(f'{OUT}/v_{k}.wav','wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((x*32767).astype(np.int16).tobytes()); o.close()
    e=[float(np.sqrt((x[i:i+1600]**2).mean())) for i in range(0,len(x),1600)]; m=max(e)
    return {'k':k,'chi':chi,'t':testo,'w':w,'fine':w[-1][0]+w[-1][1],'amp':[round(q/m,3) for q in e]}
async def go(): return await asyncio.gather(*[una(*r) for r in S['copione']])
V=asyncio.run(go())
for v in V: print(v['k'],round(v['fine'],2),v['t'],[(round(x[0],2),x[2]) for x in v['w']])
json.dump(V,open(os.path.splitext(sys.argv[1])[0]+'-voci.json','w'),ensure_ascii=False)

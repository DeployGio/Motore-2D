"""Voci naturali (Qwen3-TTS Base, imita i campioni di voci-rif/). Nel copione il 4° campo, se c'e', e' il testo da dire (pause) al posto della scritta.
1) python naturali.py registra <modello Base> <storia.json> <cartella prese> <parte> <parti> [prese] [chiavi,da,rifare]   (ambiente con qwen-tts)
2) VOCI=<cartella> python naturali.py scegli <storia.json> <cartella prese>   (ambiente con faster-whisper): presa piu' chiara, tempi delle parole, <storia>-voci.json"""
import sys,os,json,time,re,subprocess,difflib,wave,glob
D=os.path.dirname(os.path.abspath(__file__))
if sys.argv[1]=='registra':
    import torch,soundfile as sf; from qwen_tts import Qwen3TTSModel
    _,_,mod,st,out,k,n,*r=sys.argv; C=json.load(open(st))['copione']; VO=json.load(open(D+'/voci-personaggi.json')); torch.set_num_threads(2); m=Qwen3TTSModel.from_pretrained(mod,device_map='cpu',dtype=torch.bfloat16); pr={}
    if len(r)>1: C=[c for c in C if c[0] in r[1].split(',')]
    for c in C[int(k)::int(n)]:
        ch=c[1]
        if ch not in pr: pr[ch]=m.create_voice_clone_prompt(ref_audio=f'{D}/voci-rif/{ch}.flac',ref_text=VO[ch]['frase'])
        for i in range(int(r[0]) if r else 2):
            j=i
            while os.path.exists(f'{out}/{c[0]}_{j}.wav'): j+=10
            torch.manual_seed(5+j); w,sr=m.generate_voice_clone(text=c[3] if len(c)>3 else c[2],language='Italian',voice_clone_prompt=pr[ch],max_new_tokens=110); sf.write(f'{out}/{c[0]}_{j}.wav',w[0],sr); print(c[0],j,round(len(w[0])/sr,1),flush=True)
else:
    import numpy as np; from faster_whisper import WhisperModel
    _,_,st,inp=sys.argv; SR=48000; m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4); V=[]; nor=lambda s:re.sub(r"[^a-zàèéìòù']",'',s.lower()); NU={'1':'uno','2':'due','3':'tre'}
    LEN={'N':.92}   # chi racconta va un filo piu' piano: ascoltano bambini piccoli
    leggi=lambda p,sr,v=1:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',f'atempo={v}','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    for c in json.load(open(st))['copione']:
        k,chi,t=c[:3]; par=[nor(p) for p in t.split()]; best=None
        for p in sorted(glob.glob(f'{inp}/{k}_*.wav')):
            x=leggi(p,SR,LEN.get(chi,1)); e=np.abs(x); q=np.where(e>.03*e.max())[0]; a=max(0,q[0]-int(.06*SR)); x=x[a:q[-1]+int(.12*SR)]; f=min(len(x)//2,480); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); y=np.interp(np.arange(0,len(x),3),np.arange(len(x)),x).astype(np.float32); y=np.pad(y,(3200,8000))
            s,_=m.transcribe(y,language='it',beam_size=3,word_timestamps=True); s=list(s); W=[(nor(NU.get(w.word.strip(' .,!?'),w.word)),max(0,w.start-.2),w.end-.2) for g in s for w in g.words]
            r=difflib.SequenceMatcher(None,' '.join(par),' '.join(w[0] for w in W)).ratio(); lp=np.mean([g.avg_logprob for g in s]) if s else -9; z=r*3+lp; print(k,os.path.basename(p),round(len(x)/SR,2),round(r,2),round(float(lp),2),' '.join(w[0] for w in W),flush=True)
            if best is None or z>best[0]: best=(z,x,W,os.path.basename(p))
        z,x,W,nome=best; du=len(x)/SR; w=[None]*len(par)
        for o in difflib.SequenceMatcher(None,par,[q[0] for q in W]).get_matching_blocks():
            for i in range(o.size): w[o.a+i]=W[o.b+i][1]
        w[0]=.06 if w[0] is None else min(w[0],.15); L=np.cumsum([0]+[len(p)+1 for p in par])
        for i in range(1,len(par)):
            if w[i] is None: j=next((j for j in range(i,len(par)) if w[j] is not None),len(par)); b=w[j] if j<len(par) else du-.1; w[i]=w[i-1]+(b-w[i-1])*(L[i]-L[i-1])/(L[j]-L[i-1])
            w[i]=max(w[i],w[i-1]+.06)
        x=x/np.abs(x).max()*.85; o=wave.open(f"{os.environ['VOCI']}/v_{k}.wav",'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((x*32767).astype(np.int16).tobytes()); o.close()
        e=[float(np.sqrt((x[i:i+1600]**2).mean())) for i in range(0,len(x),1600)]; V.append({'k':k,'chi':chi,'t':t,'w':[[round(float(a),3),.1,p] for a,p in zip(w,t.split())],'fine':round(du-.1,3),'amp':[round(q/max(e),3) for q in e]}); print('   ->',nome,round(du,2),[v[0] for v in V[-1]['w']],flush=True)
    json.dump(V,open(os.path.splitext(st)[0]+'-voci.json','w'),ensure_ascii=False)

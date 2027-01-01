"""Scritte, voci, suoni e musica. VOCI=<cartella> python monta.py <storia> <pezzo0.mp4,pezzo1.mp4,...> <uscita.mp4>   (in parallelo, circa 1 minuto)"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); MOT=D+'/../..'; E=MOT+'/suoni/effetti'; VOCI=os.environ['VOCI']; W,H=1080,1920; ST=sys.argv[1]
V=json.load(open(f'{D}/storie/{ST}-voci.json')); J=json.load(open(f'{D}/storie/{ST}-tempi.json')); P,DUR=J['P'],J['DUR']; INK='#1B1A24'; F=lambda s:ImageFont.truetype(D+'/LilitaOne-Regular.ttf',s)
COL={'N':'#FFFFFF','NI':'#FFD23C','TI':'#6FC3FF','B':J.get('COLB','#8BEB84')}; SPEC={'verde':'#4CCB5F','marrone':'#D08A4A','tartaruga':'#6FDB6A','azzurre':'#5CC4FF','azzurri':'#5CC4FF','elefante':'#5CC4FF',"l'elefante":'#5CC4FF','arcobaleno':'#FF8FC0','giallo':'#FFD52E','rosso':'#FF4B4B','blu':'#4C9BFF','rosa':'#FF8FC0','grigio':'#B9C2D0','arancione':'#FFA32E','viola':'#A46BF5'}; G=[]
for v in V:
    par=v['t'].split(); w=[P[v['k']]+x[0] for x in v['w']]; g=[]
    for i,p in enumerate(par):
        g.append((p.rstrip(','),w[i]))
        if i==len(par)-2 and len(par[-1])<=4 and p[-1] not in '.!?,': continue
        if len(g)==3 or p[-1] in '.!?,' or i==len(par)-1 or len(' '.join(x[0] for x in g))>14: G.append([g,v['chi'],P[v['k']]+v['fine']+.45 if i==len(par)-1 else 1e9,J['ALTO'][v['k']] if v['k'] in J.get('ALTO',{}) else 530 if J['SA']<P[v['k']]<J['GI'] else 660 if P[v['k']]>J['GI'] else 1610]); g=[]
for a,b in zip(G,G[1:]): a[2]=min(a[2],b[0][0][1])
def sopra(im,t):
    for g,chi,fine,alt in G:
        a=g[0][1]
        if not a-.04<=t<fine: continue
        s=' '.join(p for p,_ in g); sz=150 if len(g)==1 else 122; f=F(sz); L=f.getlength(s)
        if L>940: f=F(int(sz*940/L)); L=f.getlength(s)
        q=Image.new('RGBA',(W,300)); e=ImageDraw.Draw(q); x=(W-L)/2
        for i,(p,z) in enumerate(g):
            on=t>=z-.03; ora=on and (i==len(g)-1 or t<g[i+1][1]-.03); c=SPEC.get(p.strip('.!?,').lower(),COL[chi]) if on else COL[chi]
            e.text((x,150-(12 if ora else 0)),p,font=f,fill=c,anchor='lm',stroke_width=15,stroke_fill=INK); x+=e.textlength(p+' ',font=f)
        k=min(1,max(0,(t-a+.05)/.16)); k=max(.01,1+2.7*(k-1)**3+1.7*(k-1)**2); q=q.resize((max(1,int(W*k)),max(1,int(300*k)))); X=int((W-q.width)/2); im.alpha_composite(q.crop((max(0,-X),0,min(q.width,W-X),q.height)),(max(0,X),int(alt-q.height/2))); break
    return im
def suoni_tartaruga(s):
    for d in (0,.35,.7): s('foley-paper-slide',.1+d,-13)
    s('pop-medium-in',.08,-8); s('pop-small-out',P['a2'],-9); s('pop-medium-out',P['a2']+.5,-7)
    for a,(b,c) in ((J['LINB'],J['COB']),(J['LING'],J['COG'])):
        s('pop-medium-bubble',a+.05,-7); s('whoosh-fast-soft',b-.3,-12); x=b
        while x<c-.3: s('writing-scribble',x,-8); x+=.62
        s('notification-success-sparkle',c+.05,-13)
    for k in ('b2','c2'): s('pop-small-in',P[k]+.15,-10)
    for i in range(3): s('pop-small-bubble',J['SV']-1.15+.3*i,-13)
    for x in (J['SV'],J['CU']): s('pop-large-out',x,-3); s('celebration-popper',x+.03,-9); s('shimmer-short-sparkle',x+.1,-12); s('celebration-confetti',x+.05,-8)
    s('move-spring',J['SA'],-8); s('whoosh-medium-soft',J['SA']+.3,-8); s('impact-light-soft',J['AT'],-3); s('pop-medium-bubble',J['AT'],-7); s('whoosh-fast-soft',J['NA']+.1,-9); s('pop-small-in',J['NA']+.25,-8)
    for i in range(4): s('foley-wood-slide',J['NA']+.55+.22*i,-14)
    s('whoosh-medium-medium',J['CU']+1.0,-9); s('foley-paper-slide',J['GI']+.1,-4); s('whoosh-medium-soft',J['GI']+.3,-8); s('pop-medium-bubble',J['GI']+.65,-7); s('pop-medium-in',P['e2'],-9)
def audio(out):
    SR=48000; L=int(DUR*SR); leggi=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); voce=np.zeros(L); fx=np.zeros(L); C=json.load(open(MOT+'/suoni/catalogo.json'))['effetti']
    def metti(b,a,t): i=max(0,int(t*SR)); a=a[:max(0,L-i)]; b[i:i+len(a)]+=a
    def s(n,t,g): a=leggi(f'{E}/{n}.ogg'); assert len(a),n; metti(fx,a/max(.02,np.abs(a).max())*.8*10**(g/20),t-C[n].get('sincro',0))
    for v in V: a=leggi(f"{VOCI}/v_{v['k']}.wav"); r=np.sqrt((a[np.abs(a)>.01]**2).mean()); metti(voce,a*.17/r,P[v['k']])
    if 'SUONI' in J:
        for n,t,g in J['SUONI']: s(n,t,g)
    else: suoni_tartaruga(s)
    json.dump({'DUR':DUR,'BAT0':.2,'TONO':J.get('TONO',3),'BATTUTA':J.get('BATTUTA',0),'CIU':J.get('CIU',[J['SV'],J.get('CU',99)]),'ZIT':J.get('ZIT',[.95,.95])},open('/tmp/mus.json','w')); subprocess.run([sys.executable,D+'/musica.py','/tmp/mus.wav','/tmp/mus.json'],check=True)
    m=leggi('/tmp/mus.wav')[:L]; m=np.pad(m,(0,L-len(m))); m=m/np.sqrt((m**2).mean())*.17; t=np.arange(L)/SR; m*=10**(-10/20)*np.clip((DUR-t)/.35,0,1); x=np.tanh((voce+fx*.7+m)*1.05)*.93
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2',out],input=x.astype(np.float32).tobytes())
def pezzo(a):
    raw,k,n=a; N=int(DUR*30); i=N*k//n; o=f'/tmp/lib_{k}.mp4'; c=0
    p=subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-b:v','9M','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    while len(b:=p.stdout.read(W*H*3))==W*H*3: q.stdin.write(sopra(Image.frombytes('RGB',(W,H),b).convert('RGBA'),(i+c)/30).convert('RGB').tobytes()); c+=1
    q.stdin.close(); q.wait(); return c,N*(k+1)//n-i
if __name__=='__main__':
    R=sys.argv[2].split(','); n=len(R)
    with ProcessPoolExecutor(n+1) as x: f=x.submit(audio,'/tmp/lib.wav'); print(list(x.map(pezzo,[(r,k,n) for k,r in enumerate(R)]))); f.result()
    open('/tmp/lib.txt','w').write(''.join(f"file '/tmp/lib_{k}.mp4'\n" for k in range(n))); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/lib.txt','-i','/tmp/lib.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[3]],check=True)

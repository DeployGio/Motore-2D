# monta in parallelo (1 minuto): VOCI=... python monta4.py audio, poi python monta4.py video <grezzo> <uscita>
import sys,subprocess,os
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import monta as m
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
W,H,FPS,N=m.W,m.H,m.FPS,m.N; A='/tmp/drago.wav'
def seg(a):
    raw,k,n=a; s=N*k//n; e=N*(k+1)//n; o=f'/tmp/seg{k}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-vf',f'select=between(n\\,{s}\\,{e-1}),setpts=N/30/TB,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-b:v','11M','-maxrate','15M','-bufsize','22M','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE); c=0
    for f in range(s,e):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        q.stdin.write(m.sopra(Image.frombytes('RGB',(W,H),b).convert('RGBA'),f/FPS).convert('RGB').tobytes()); c+=1
    q.stdin.close(); q.wait(); return c,e-s
if __name__=='__main__':
    if sys.argv[1]=='audio':
        subprocess.run([sys.executable,D+'/musica.py','/tmp/musica.wav',str(m.DUR),str(m.CIU-.42),str(m.CIU+.05)],check=True); m.audio(A,'/tmp/musica.wav')
    else:
        n=4
        with ProcessPoolExecutor(n) as x: print(list(x.map(seg,[(sys.argv[2],k,n) for k in range(n)])))
        open('/tmp/segs.txt','w').write(''.join(f"file '/tmp/seg{k}.mp4'\n" for k in range(n)))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/segs.txt','-i',A,'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[3]],check=True)

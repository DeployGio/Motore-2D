"""Inventa le voci dei personaggi (Qwen3-TTS VoiceDesign, Apache 2.0, gira su CPU). python provini.py <modello VoiceDesign> <cartella> <chi,chi> [quante]"""
import sys,json,os,time,torch,soundfile as sf; from qwen_tts import Qwen3TTSModel
VO=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/voci-personaggi.json')); torch.set_num_threads(2); m=Qwen3TTSModel.from_pretrained(sys.argv[1],device_map='cpu',dtype=torch.bfloat16)
for chi in sys.argv[3].split(','):
    for i in range(int(sys.argv[4]) if len(sys.argv)>4 else 2):
        torch.manual_seed(11+i); a=time.time(); w,sr=m.generate_voice_design(text=VO[chi]['frase'],language='Italian',instruct=VO[chi]['come']); sf.write(f'{sys.argv[2]}/{chi}_{i}.wav',w[0],sr); print(chi,i,round(len(w[0])/sr,1),'s in',round(time.time()-a),flush=True)

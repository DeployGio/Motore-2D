"""Campioni di voci GRATIS e più naturali di Edge (Gio 15/12: "perché non esiste una voce bella gratis su GitHub?").
Uso: python scripts/voci_gratis.py edge|chatterbox|kokoro|gemini  -> file in voci/ (stesso testo per tutti)."""
import asyncio, os, sys, subprocess, wave, base64, json
from pathlib import Path

TESTO = ("Indovina il portafortuna! In Turchia c'è un occhio blu... è il nazar! "
         "In Giappone, un gatto che saluta: il maneki-neko. In Spagna, a mezzanotte, dodici acini d'uva. "
         "E in Italia? Rosso, a punta... il cornetto! Tu ce l'hai?")
OUT = Path("voci"); OUT.mkdir(exist_ok=True)
modo = sys.argv[1]

if modo == "edge":
    import edge_tts
    for v in ("it-IT-IsabellaNeural", "it-IT-DiegoNeural", "it-IT-GiuseppeMultilingualNeural"):
        try:
            asyncio.run(edge_tts.Communicate(TESTO, v, rate="+10%").save(str(OUT / f"0-edge-{v}.mp3")))
        except Exception as e:
            print(v, e)

elif modo == "chatterbox":
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    prove = [("default", None, 0.5, 0.5), ("default-energica", None, 0.8, 0.3)]
    for ref in sorted(OUT.glob("0-edge-*.mp3")):
        wav_ref = OUT / (ref.stem + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ref), "-ar", "24000", "-ac", "1", str(wav_ref)])
        nome = ref.stem.split("-")[-1].replace("Neural", "")
        prove += [(f"timbro-{nome}", str(wav_ref), 0.7, 0.4)]
    for nome, ref, ex, cfg in prove:
        try:
            kw = {"audio_prompt_path": ref} if ref else {}
            w = m.generate(TESTO, language_id="it", exaggeration=ex, cfg_weight=cfg, **kw)
            f = OUT / f"1-chatterbox-{nome}.wav"
            ta.save(str(f), w, m.sr)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-b:a", "128k", str(f.with_suffix(".mp3"))]); f.unlink()
            print("ok", nome)
        except Exception as e:
            print("chatterbox", nome, e)

elif modo == "kokoro":
    import numpy as np, soundfile as sf
    from kokoro import KPipeline
    p = KPipeline(lang_code="i")
    for v in ("if_sara", "im_nicola"):
        try:
            audio = np.concatenate([a for _, _, a in p(TESTO, voice=v, speed=1.1)])
            f = OUT / f"2-kokoro-{v}.wav"; sf.write(f, audio, 24000)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-b:a", "128k", str(f.with_suffix(".mp3"))]); f.unlink()
        except Exception as e:
            print("kokoro", v, e)

elif modo == "gemini":
    import requests
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print("GEMINI_API_KEY mancante: salto"); sys.exit()
    for model in ("gemini-2.5-flash-preview-tts",):
        for voce in ("Puck", "Kore"):
            body = {"contents": [{"parts": [{"text": "Leggi in italiano, tono allegro ed energico da video breve: " + TESTO}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"],
                                         "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voce}}}}}
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              headers={"x-goog-api-key": key}, json=body, timeout=120)
            if r.status_code != 200:
                print("gemini", voce, r.status_code, r.text[:300]); continue
            pcm = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            f = OUT / f"3-gemini-{voce}.wav"
            with wave.open(str(f), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-b:a", "128k", str(f.with_suffix(".mp3"))]); f.unlink()

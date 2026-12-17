"""Campioni delle voci Edge che parlano italiano, con lo stesso testo, per scegliere la voce del canale.
Per ogni voce: mp3, durata e quante parole capisce Whisper (chiarezza). Risultati in campioni/ (Gio 14/12)."""
import asyncio, json, re, subprocess, sys
from pathlib import Path

import edge_tts

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clipping.tts import pronuncia  # noqa: E402

TESTO = ("Il dolce simbolo di ogni paese. In Italia, il tiramisù. In Francia, macaron e crêpe. "
         "In Portogallo, il pastel de nata, nato in un monastero. In Austria, la Sachertorte, "
         "inventata da un ragazzo di sedici anni. In Giappone, i mochi. In Brasile, il brigadeiro.")
OUT = Path("campioni")
OUT.mkdir(exist_ok=True)


async def main():
    voci = await edge_tts.list_voices()
    scelte = [v["ShortName"] for v in voci if v["Locale"] == "it-IT"]
    scelte += [v["ShortName"] for v in voci if "Multilingual" in v["ShortName"] and v["Locale"] != "it-IT"]
    print("Voci:", scelte)
    res = []
    for nome in scelte:
        for vel in ("+10%",):
            f = OUT / f"{nome}.mp3"
            try:
                await edge_tts.Communicate(pronuncia({}, TESTO), nome, rate=vel).save(str(f))
            except Exception as e:
                print(nome, "errore", e)
                continue
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                       capture_output=True, text=True).stdout.strip() or 0)
            res.append({"voce": nome, "durata": round(dur, 1), "file": f.name})
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", compute_type="int8")
        import unicodedata
        norm = lambda s: re.findall(r"[a-z]+", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())
        ref = norm(TESTO)
        for r in res:
            segs, _ = m.transcribe(str(OUT / r["file"]), language="it")
            hyp = norm(" ".join(s.text for s in segs))
            r["parole_capite"] = f"{sum(1 for w in ref if w in hyp)}/{len(ref)}"
            r["trascrizione"] = " ".join(hyp)
    except Exception as e:
        print("Whisper non disponibile:", e)
    (OUT / "risultati.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for r in res:
        print(r)


asyncio.run(main())

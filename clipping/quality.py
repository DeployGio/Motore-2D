"""Controllo qualità automatico e GRATUITO di ogni video (nessuna chiamata a Claude).

Dopo il montaggio misura:
- coerenza immagini: il modello open source CLIP confronta il fotogramma di ogni scena
  con la descrizione dell'inquadratura voluta;
- audio: volume finale (LUFS) e rapporto voce/musica;
- ritmo: durata e parole al secondo;
- copione: voto della revisione.
Le scene con immagini poco coerenti finiscono in data/query_deboli.json: il copione
successivo le riceve come "da evitare", così il sistema impara da solo a ogni video.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .config import DATA

WEAK = DATA / "query_deboli.json"


def _loudness(path: Path) -> float | None:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", p.stderr)
    return float(m[-1]) if m else None


def _coherence(video: Path, scenes: list[dict]) -> list[int]:
    from PIL import Image
    import torch
    from .footage import clip_model
    model, proc = clip_model()
    tmp = video.parent / "qc"
    tmp.mkdir(exist_ok=True)
    out = []
    for i, s in enumerate(scenes):
        f = tmp / f"q{i:02d}.jpg"
        t = s["start"] + (s["end"] - s["start"]) * 0.4
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=-2:640", str(f)], check=True)
        desc = s.get("cosa_si_vede") or s["ricerca_video"]
        with torch.no_grad():
            inp = proc(text=[desc], images=[Image.open(f).convert("RGB")], return_tensors="pt",
                       padding=True, truncation=True)
            o = model(**inp)
            cos = torch.nn.functional.cosine_similarity(o.image_embeds, o.text_embeds).item()
        out.append(int(max(0, min(100, (cos - 0.17) / 0.15 * 100))))  # ~0.17 = a caso, ~0.32 = ottimo
    return out


def check(cfg: dict, video: Path, scenes: list[dict], script: dict,
          segs: list[dict] | None = None, visual_issues: list[dict] | None = None) -> dict:
    lo, hi = cfg["video"]["durata_secondi"]
    dur = scenes[-1]["end"] + 0.6
    words = sum(len(s["testo"].split()) for s in scenes)
    q: dict = {"problemi": []}
    weak = []
    if segs is not None:  # stile animato: misura quante animazioni sono riuscite come previsto e la varietà
        tipi = [s["testo"].split("]")[0][1:] for s in segs]
        ok = len(segs) - len(visual_issues or [])
        q["coerenza_scene"] = []
        q["coerenza_media"] = round(100 * ok / max(len(segs), 1))
        q["tipi_diversi"] = len(set(tipi))
        if q["tipi_diversi"] < 5:
            q["problemi"].append(f"Poca varietà: solo {q['tipi_diversi']} tipi di animazione")
        for v in visual_issues or []:
            weak.append({"query": v["query"], "scena": v["scena"], "coerenza": 0, "tipo": "dipinto"})
            q["problemi"].append(f"Immagine d'epoca non trovata per '{v['query']}' (usata una scritta)")
    else:
        try:
            q["coerenza_scene"] = _coherence(video, scenes)
            q["coerenza_media"] = round(sum(q["coerenza_scene"]) / len(q["coerenza_scene"]))
        except Exception as e:
            print(f"Coerenza non misurata: {e}")
            q["coerenza_scene"], q["coerenza_media"] = [], None
    q["volume_lufs"] = _loudness(video)
    q["durata_s"] = round(dur, 1)
    q["parole_al_secondo"] = round(words / dur, 2)
    q["voto_copione"] = script.get("voto_revisione")

    for i, c in enumerate(q["coerenza_scene"]):
        if c < 40:
            weak.append({"query": scenes[i]["ricerca_video"], "scena": scenes[i]["testo"][:80], "coerenza": c})
            q["problemi"].append(f"Scena {i + 1}: immagine poco coerente ({c}/100) con '{scenes[i]['ricerca_video']}'")
    if not lo - 3 <= dur <= hi + 5:
        q["problemi"].append(f"Durata {dur:.0f}s fuori dall'obiettivo {lo}-{hi}s")
    if q["volume_lufs"] is not None and not -17 <= q["volume_lufs"] <= -11:
        q["problemi"].append(f"Volume finale {q['volume_lufs']} LUFS (ideale circa -14)")
    if q["parole_al_secondo"] > 3.0:
        q["problemi"].append(f"Narrazione troppo veloce ({q['parole_al_secondo']} parole/s)")
    if (q["voto_copione"] or 10) < 8:
        q["problemi"].append(f"Copione sotto la soglia: voto {q['voto_copione']}/10")

    parts = [p for p in [q["coerenza_media"], (q["voto_copione"] or 0) * 10 if q["voto_copione"] else None,
                         100 if not any("Durata" in p or "Volume" in p or "veloce" in p for p in q["problemi"]) else 60]
             if p is not None]
    q["voto_qualita"] = round(sum(parts) / len(parts))

    if weak:  # memoria delle ricerche che hanno dato immagini scarse
        old = json.loads(WEAK.read_text()) if WEAK.exists() else []
        WEAK.write_text(json.dumps((old + weak)[-60:], ensure_ascii=False, indent=1))
    return q


def lessons() -> str:
    """Testo da dare al copione successivo: ricerche clip che hanno funzionato male."""
    if not WEAK.exists():
        return ""
    weak = json.loads(WEAK.read_text())[-25:]
    if not weak:
        return ""
    stock = sorted({w["query"] for w in weak if w.get("tipo") != "dipinto"})
    commons = sorted({w["query"] for w in weak if w.get("tipo") == "dipinto"})
    out = []
    if commons:
        out.append("Ricerche Wikimedia Commons che NON hanno trovato immagini d'epoca (usa query più semplici: "
                   "nome completo + 'portrait' o 'painting', oppure scegli un'animazione): " + "; ".join(commons))
    if stock:
        out.append("Ricerche clip stock che hanno dato immagini poco coerenti: " + "; ".join(stock))
    return "\n".join(out)

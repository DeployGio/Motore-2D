"""Controllo automatico della grafica di un video "su misura" (Gio 19/12: grafica e animazioni sempre più curate).

Guarda il video come lo vedrebbe una persona, 4 fotogrammi al secondo, e segnala:
  - SCENA FERMA: tratti di 1.5 s o più in cui nella zona dell'azione non si muove quasi niente;
  - VUOTO PIATTO: secondi in cui troppa parte della zona dell'azione è una superficie piatta senza dettagli
    (il "rettangolo vuoto" che fa sembrare il video uno schema e non un cartone);
  - TROPPO BUIO / SLAVATO: luminosità media o contrasto fuori misura;
  - INQUADRATURA FISSA: tratti lunghi senza cambi di scena né movimenti di camera forti.
Uso:  python scripts/controlla_animazione.py video.mp4 [--json]
Esce con codice 0 sempre: è un aiuto per correggere prima di consegnare, non un blocco.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

FPS = 4
W, H = 270, 480                      # 1/4 della risoluzione: basta per vedere movimento e superfici
ZONA = (int(170 / 4), int(1120 / 4))  # righe della zona dell'azione (sopra i sottotitoli)
SOGLIA_FERMO = 1.2                   # differenza media (0-255) sotto cui due fotogrammi sono "uguali"
SOGLIA_TAGLIO = 28.0                 # differenza media sopra cui c'è un cambio di scena
TESSERA = 12                         # lato delle tessere per misurare il dettaglio
SOGLIA_PIATTA = 2.5                  # deviazione standard sotto cui una tessera è piatta


def fotogrammi(video: Path) -> list[np.ndarray]:
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={FPS},scale={W}:{H}", f"{d}/f%05d.png"], check=True)
        return [np.asarray(Image.open(p).convert("L"), dtype=np.float32) for p in sorted(Path(d).glob("f*.png"))]


def piatta(img: np.ndarray) -> float:
    """Quota (0-1) della zona dell'azione fatta di tessere senza dettaglio."""
    z = img[ZONA[0]:ZONA[1]]
    h, w = (z.shape[0] // TESSERA) * TESSERA, (z.shape[1] // TESSERA) * TESSERA
    t = z[:h, :w].reshape(h // TESSERA, TESSERA, w // TESSERA, TESSERA).std(axis=(1, 3))
    return float((t < SOGLIA_PIATTA).mean())


def tratti(flags: list[bool], minimo: float) -> list[tuple[float, float]]:
    out, inizio = [], None
    for i, f in enumerate(flags + [False]):
        if f and inizio is None:
            inizio = i
        if not f and inizio is not None:
            if (i - inizio) / FPS >= minimo:
                out.append((round(inizio / FPS, 1), round(i / FPS, 1)))
            inizio = None
    return out


def controlla(video: Path) -> dict:
    fr = fotogrammi(video)
    if len(fr) < 2:
        return {"errore": "video troppo corto o illeggibile"}
    diff = [float(np.abs(fr[i][ZONA[0]:ZONA[1]] - fr[i - 1][ZONA[0]:ZONA[1]]).mean()) for i in range(1, len(fr))]
    fermi = tratti([d < SOGLIA_FERMO for d in diff], 1.5)
    tagli = [round((i + 1) / FPS, 1) for i, d in enumerate(diff) if d > SOGLIA_TAGLIO]
    # inquadratura fissa: tratti > 6 s senza tagli
    punti = [0.0] + tagli + [len(fr) / FPS]
    fisse = [(a, b) for a, b in zip(punti, punti[1:]) if b - a > 6]
    piatte = [piatta(f) for f in fr]
    vuoti = tratti([p > 0.45 for p in piatte], 1.0)
    lum = [float(f.mean()) for f in fr]
    con = [float(f.std()) for f in fr]
    problemi = []
    for a, b in fermi:
        problemi.append(f"SCENA FERMA {a}-{b} s: nella zona dell'azione non si muove quasi niente")
    for a, b in vuoti:
        problemi.append(f"VUOTO PIATTO {a}-{b} s: troppe superfici lisce senza dettagli (aggiungi materiali, luce, oggetti del posto)")
    for a, b in fisse:
        problemi.append(f"INQUADRATURA FISSA {a:.1f}-{b:.1f} s: nessun cambio di scena per più di 6 s (cambia inquadratura o avvicina la camera)")
    if np.mean(lum) < 45:
        problemi.append(f"TROPPO BUIO: luminosità media {np.mean(lum):.0f}/255 (sul telefono non si vede niente)")
    if np.mean(lum) > 215:
        problemi.append(f"SLAVATO: luminosità media {np.mean(lum):.0f}/255")
    if np.mean(con) < 30:
        problemi.append(f"POCO CONTRASTO: {np.mean(con):.0f} (soggetto e sfondo si confondono)")
    durata = len(fr) / FPS
    return {
        "durata_s": round(durata, 1),
        "movimento_medio": round(float(np.mean(diff)), 2),
        "secondi_fermi": round(sum(b - a for a, b in fermi), 1),
        "quota_piatta_media": round(float(np.mean(piatte)), 2),
        "cambi_scena": len(tagli),
        "secondi_per_scena": round(durata / (len(tagli) + 1), 1),
        "luminosita": round(float(np.mean(lum))),
        "contrasto": round(float(np.mean(con))),
        "problemi": problemi,
        "voto": max(0, 100 - 8 * len(fermi) - 6 * len(vuoti) - 5 * len(fisse) - (10 if np.mean(lum) < 45 else 0)),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    r = controlla(Path(sys.argv[1]))
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        for k, v in r.items():
            if k != "problemi":
                print(f"{k}: {v}")
        print("problemi:" if r.get("problemi") else "problemi: nessuno")
        for p in r.get("problemi", []):
            print(" -", p)

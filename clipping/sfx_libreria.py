"""Effetti dell'atlante presi dalla libreria (suoni/), al posto di quelli sintetici di sfx.py.
Attrezzo spento di default: si accende con montaggio.effetti_sonori: "libreria" nel config del canale.
I tempi sono quelli di Globe.tsx: il soffio cade nel momento piu veloce del volo, il pop quando la foto esce."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from .config import CODE

sys.path.insert(0, str(CODE / "suoni"))
import suoni  # noqa: E402

VOLI = ("whoosh-medium-soft", "whoosh-slow-soft", "whoosh-medium-medium")
ARRIVI = ("impact-light-soft", "impact-medium-soft")
FORZA = 1.8  # il mix finale abbassa gli effetti a 0.55: cosi i pop stanno ~13 dB sotto la voce, i soffi ~14
FOTO = ("pop-medium-in", "pop-medium-bubble", "pop-small-in", "pop-large-in")


def _volo(st: dict, fluida: bool, centrato: bool) -> tuple[float, float]:
    """(partenza, durata) del volo verso la tappa: stessi conti di t0cOf e flyOf in Globe.tsx."""
    d = st["t1"] - st["t0"]
    if fluida:
        return st["t0"] - 0.45, min(1.05, max(0.7, d * 0.4))
    return st["t0"] - 0.18, min(0.95 if centrato else 0.55, d * 0.35)


def _scorri(tr, globo: str, base: float, st: dict, j: int, a: dict) -> None:
    """Il globo che scorre: soffio + giro, lunghi quanto il volo. Nel giro iniziale dura finche la camera non e arrivata."""
    if j:
        da, dur = _volo(st, bool(a.get("fluida")), bool(a.get("centrato")))
    else:
        da, dur = st["t0"], max(0.9, (st.get("tv") or st["t0"]) - 0.6 + 1.1 - st["t0"])
    lungo = suoni.catalogo().get(globo, {}).get("durata") or 1.0
    tr.metti("whoosh-slow-medium", base + da + dur / 2, velocita=1.0)
    tr.metti(globo, base + da - 0.05, db=1, velocita=min(1.4, max(0.8, lungo / (dur + 0.2))))


def costruisci(segs: list[dict], totale: float, out: Path, voce: Path | None = None, mont: dict | None = None) -> Path | None:
    """None se il video non e un atlante: in quel caso restano i suoni di sfx.py.
    Dal config del canale (montaggio, tutti facoltativi, nomi della libreria): "suono_globo" = il globo che scorre a ogni volo
    e nel giro iniziale; "suono_popup" = lo stesso pop, sempre uguale, per ogni foto."""
    globo, popup = (mont or {}).get("suono_globo"), (mont or {}).get("suono_popup")
    atlanti = [s for s in segs if s.get("atlas")]
    if not atlanti or len(atlanti) != len(segs):
        return None
    tr = suoni.Traccia(totale)
    foto = 0
    for s in atlanti:
        a, base = s["atlas"], s["start"]
        for j, st in enumerate(a.get("stops", [])):
            if globo:
                _scorri(tr, globo, base, st, j, a)
            elif j:
                da, dur = _volo(st, bool(a.get("fluida")), bool(a.get("centrato")))
                tr.metti(VOLI[j % 3], base + da + dur / 2)
                tr.metti(ARRIVI[j % 2], base + da + dur, db=-2)
            for tm in st.get("timer", []):  # quiz: orologio, poi la risposta
                tr.metti("time-clock", base + tm[0], max_s=tm[1] - tm[0])
                ver = tm[2] if len(tm) > 2 else ""
                tr.metti("notification-error-clear" if ver == "falso" else "notification-success-clear", base + tm[1])
            ri = st.get("riempi")
            if ri:  # Gio 27/12 "Quante Italie": un pop per ogni sagoma che arriva (sempre più fitti), poi il numero finale
                da, dv = _volo(st, bool(a.get("fluida")), bool(a.get("centrato")))
                ts = base + (ri["t"] if ri.get("t") is not None else da + dv)
                du = ri.get("dur", 2.6)
                n = max(1, min(60, int(ri.get("n") or 20)))
                ult = -1.0
                for q in range(n):
                    tq = ts + du * (q / n) ** 0.6
                    if tq - ult >= 0.07:  # niente raffiche troppo fitte
                        tr.metti(popup or FOTO[q % len(FOTO)], tq, db=-5, velocita=1.0 + 0.4 * q / n)
                        ult = tq
                tr.metti("notification-success-clear", ts + du, db=1)
            im = st.get("impatto")
            if im:  # asteroide: soffio che sale, poi boom e tuono lungo
                da, dv = _volo(st, bool(a.get("fluida")), bool(a.get("centrato")))
                ti = base + (im["t"] if im.get("t") is not None else da + dv + 0.8)
                tr.metti("riser-1s-strong", ti - 1.2, db=0)
                tr.metti("boom-hit-strong", ti, db=4)
                tr.metti("cinematic-thunder-massive", ti + 0.05, db=1, max_s=4.0)
            for c in st.get("cerchi", []):  # ogni cerchio che si allarga: rombo basso
                da, dv = _volo(st, bool(a.get("fluida")), bool(a.get("centrato")))
                tr.metti("bass-rumble-medium", base + (c["t"] if c.get("t") is not None else da + dv), db=-1, max_s=2.0)
            for g in st.get("colora", []):  # Gio 28/12 mappa a colori: un pop per ogni paese che si accende
                da, dv = _volo(st, bool(a.get("fluida")), bool(a.get("centrato")))
                ts = base + (g["t"] if g.get("t") is not None else da + dv)
                n = len(g.get("paesi", []))
                passo = min(0.18, 1.6 / max(1, n))
                ult = -1.0
                for q in range(n):
                    tq = ts + q * passo
                    if tq - ult >= 0.08:
                        tr.metti(popup or FOTO[q % len(FOTO)], tq, db=-4, velocita=1.0 + 0.3 * q / max(1, n))
                        ult = tq
            for it in st.get("items", []):
                t = base + it["t"]
                if popup:
                    tr.metti(popup, t, db=2, velocita=1.0)
                else:
                    tr.metti(FOTO[foto % len(FOTO)], t)
                foto += 1
                if it.get("suono"):  # suono a tema scelto dal copione, un attimo dopo il pop
                    tr.metti(it["suono"], t + 0.12 + suoni.catalogo().get(it["suono"], {}).get("sincro", 0), db=3, max_s=2.0)
                if it.get("verso"):
                    v, vsr = sf.read(it["verso"], dtype="float64", always_2d=True)
                    if vsr == suoni.SR:
                        i = int((t + 0.15) * vsr)
                        v = v.mean(axis=1)[: max(0, len(tr.x) - i)] * 0.55
                        tr.x[i:i + len(v)] += v
        if a.get("domanda"):  # finale: il globo si allontana e compare la domanda
            tr.metti("shimmer-medium-soft", base + a["domanda"]["t"])
    v = None
    if voce:
        v, vsr = sf.read(str(voce), dtype="float64", always_2d=True)
        v = v.mean(axis=1)
        if vsr != suoni.SR:
            v = np.interp(np.arange(0, len(v), vsr / suoni.SR), np.arange(len(v)), v)
    path = out / "sfx.wav"
    sf.write(str(path), (tr.audio(v) * FORZA).clip(-1, 1).astype(np.float32), suoni.SR)
    print(f"Effetti dalla libreria: {len(tr.eventi)} suoni, {len(tr.usi)} diversi")
    return path

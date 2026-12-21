"""Libreria di effetti sonori: 320 suoni CC0 (liberi, ok per YouTube e TikTok) con il loro punto di sincronia.

Uso in uno script:
    from suoni import Traccia
    tr = Traccia(durata_totale)
    tr.metti("pop-medium-in", 3.20)              # il suono cade ESATTAMENTE a 3,20 s (punto di sincronia del catalogo)
    tr.metti("whoosh-medium-soft", 5.0, db=-3)   # 5.0 = momento piu veloce del movimento
    fx = tr.audio(voce=voce_mono)                # si abbassa da solo quando la voce parla

Da terminale:  python3 suoni/suoni.py cerca moneta soldi money   |   python3 suoni/suoni.py lista [categoria]
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

QUI = Path(__file__).resolve().parent
SR = 48000


@lru_cache(maxsize=1)
def catalogo() -> dict:
    return json.loads((QUI / "catalogo.json").read_text(encoding="utf-8"))["effetti"]


@lru_cache(maxsize=128)
def _file(nome: str) -> np.ndarray:
    x, sr = sf.read(QUI / "effetti" / f"{nome}.ogg", dtype="float64", always_2d=True)
    assert sr == SR, f"{nome}: {sr} Hz"
    return x.mean(axis=1)


def carica(nome: str, velocita: float = 1.0) -> tuple[np.ndarray, float]:
    """(suono mono 48 kHz, secondi dall'inizio al punto di sincronia). velocita cambia anche il tono, nei limiti del catalogo."""
    c = catalogo()[nome]
    v = min(max(velocita, c["velocita"][0]), c["velocita"][1])
    x = _file(nome)
    if abs(v - 1) > 1e-3:
        x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    return x, c["sincro"] / v


class Traccia:
    """Traccia di effetti. Lo stesso suono ripetuto cambia un po' tono, cosi non sembra una macchina."""

    TONI = (1.0, 1.06, 0.95, 1.03, 0.97)

    def __init__(self, durata: float):
        self.x = np.zeros(int(SR * (durata + 1)))
        self.usi: dict[str, int] = {}
        self.eventi: list[tuple[float, str]] = []

    def metti(self, nome: str, t: float, db: float = 0.0, velocita: float | None = None, max_s: float | None = None) -> None:
        if nome not in catalogo():
            print(f"Suono sconosciuto: {nome} (cerca con: python3 suoni/suoni.py cerca <parola>)")
            return
        n = self.usi.get(nome, 0)
        self.usi[nome] = n + 1
        s, sincro = carica(nome, velocita or self.TONI[n % len(self.TONI)])
        if max_s and len(s) > max_s * SR:
            s = s[: int(max_s * SR)].copy()
            k = min(len(s), int(0.15 * SR))
            s[-k:] *= np.linspace(1, 0, k)
        i = int(round((t - sincro) * SR))
        if i < 0:
            s, i = s[-i:], 0
        j = min(len(self.x), i + len(s))
        if j > i:
            self.x[i:j] += s[: j - i] * 10 ** (db / 20)
            self.eventi.append((round(t, 2), nome))

    def audio(self, voce: np.ndarray | None = None, sotto_voce_db: float = -4.0) -> np.ndarray:
        """La traccia pronta. Con la voce (mono 48 kHz) gli effetti scendono di sotto_voce_db mentre si parla."""
        x = self.x
        if voce is not None and len(voce):
            v = np.zeros(len(x))
            v[: min(len(v), len(voce))] = np.abs(voce[: len(v)])
            k = int(0.12 * SR)
            c = np.cumsum(np.concatenate([[0.0], v]))
            liv = (c[np.minimum(np.arange(len(v)) + k // 2, len(v))] - c[np.maximum(np.arange(len(v)) - k // 2, 0)]) / k
            parla = np.clip(liv / (np.percentile(liv, 95) * 0.25 + 1e-9), 0, 1)
            x = x * 10 ** (sotto_voce_db * parla / 20)
        return np.clip(x, -1, 1)


def da_cues(cues: list[dict], durata: float, altri: dict | None = None) -> np.ndarray:
    """Traccia dagli elenchi [{"t": 3.2, "fx": "pop-medium-in", "g": 0.6, "d": 0.5}] del motore 3D (effetti.json).
    altri = il dizionario FX dello script (suoni fatti col codice, 48 kHz): quelli partono al tempo t come sempre;
    i nomi della libreria cadono con il punto di sincronia su t. "d" taglia solo i suoni lunghi della libreria."""
    tr, altri = Traccia(durata), altri or {}
    for c in cues:
        g = float(c.get("g", 1.0))
        if c["fx"] in altri:
            x = altri[c["fx"]](c.get("d", 0.5)) * g
            i = max(0, int(c["t"] * SR))
            j = min(len(tr.x), i + len(x))
            if j > i:
                tr.x[i:j] += x[: j - i]
        elif g > 0:
            tr.metti(c["fx"], c["t"], db=20 * np.log10(g), max_s=c.get("d"))
    return tr.x


def cerca(parole: list[str]) -> list[str]:
    ris = []
    for nome, c in catalogo().items():
        testo = " ".join([nome, c["categoria"], c["cosa"], *c["usa_per"]]).lower()
        punti = sum(p.lower() in testo for p in parole)
        if punti:
            ris.append((-punti, nome))
    return [n for _, n in sorted(ris)]


if __name__ == "__main__":
    cmd, arg = (sys.argv[1] if len(sys.argv) > 1 else "lista"), sys.argv[2:]
    nomi = cerca(arg) if cmd == "cerca" else [n for n, c in catalogo().items() if not arg or c["categoria"] in arg]
    for n in nomi[:40 if cmd == "cerca" else None]:
        c = catalogo()[n]
        print(f"{n}  ({c['durata']} s)  {c['cosa']}  | per: {', '.join(c['usa_per'])}")

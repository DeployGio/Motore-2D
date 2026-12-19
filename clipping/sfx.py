"""Effetti sonori generati col codice (gratis, nessun file con diritti): whoosh ai cambi
di scena e "pop" quando compaiono puntine, foto o numeri."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000


def _whoosh(rng: np.random.Generator, dur: float = 0.42) -> np.ndarray:
    n = int(SR * dur)
    noise = rng.standard_normal(n)
    # filtro passa-basso che si apre e si chiude: suono d'aria che passa
    out = np.zeros(n)
    acc = 0.0
    for i in range(n):
        a = 0.02 + 0.25 * np.sin(np.pi * i / n) ** 2
        acc += a * (noise[i] - acc)
        out[i] = acc
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
    return out * env / (np.abs(out).max() + 1e-9)


def _fall(dur: float = 0.38) -> np.ndarray:
    """Fischio che scende (oggetto che cade dal cielo)."""
    t = np.arange(int(SR * dur)) / SR
    f = 1500 * (1 - 0.7 * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.minimum(1, t / 0.05) * (0.5 + 0.5 * t / dur)


def _pop(dur: float = 0.09) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 900 * np.exp(-t * 30) + 220
    wave = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    return wave * np.exp(-t * 45)


def _tick(freq: float = 2400, dur: float = 0.025) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 180)


def _clap(dur: float = 0.12) -> np.ndarray:
    """Ciak che batte (Gio 19/12, entrate a tema): colpo secco di legno = rumore filtrato + tono corto."""
    rng = np.random.default_rng(7)
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    n = rng.standard_normal(len(t))
    n = np.convolve(n, np.ones(6) / 6, mode="same")
    return (0.8 * n + 0.6 * np.sin(2 * np.pi * 900 * t)) * np.exp(-t * 60)


def _buzzer(dur: float = 0.45) -> np.ndarray:
    """Suono di risposta sbagliata: due onde quadre basse e stonate."""
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    w = np.sign(np.sin(2 * np.pi * 140 * t)) + 0.7 * np.sign(np.sin(2 * np.pi * 147 * t))
    env = np.minimum(1, t * 60) * np.exp(-t * 2.5)
    return 0.45 * w * env


def _key(rng: np.random.Generator) -> np.ndarray:
    """Tasto di macchina da scrivere / pennino: clic secco con un po' di rumore."""
    n = int(SR * 0.035)
    t = np.arange(n) / SR
    return (0.6 * rng.standard_normal(n) * np.exp(-t * 260) + 0.5 * np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 200))


def _boom(dur: float = 0.7) -> np.ndarray:
    """Colpo profondo da trailer: per titoli e colpi di scena."""
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 95 * np.exp(-t * 5) + 38
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 5.5)


def _riser(rng: np.random.Generator, dur: float = 0.6) -> np.ndarray:
    """Salita d'aria che prepara il colpo."""
    n = int(SR * dur)
    x = np.linspace(0, 1, n)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * x ** 2) / SR)
    return (0.5 * tone + 0.3 * rng.standard_normal(n)) * x ** 2.5


def _chime(base: float = 880) -> np.ndarray:
    """Campanellino a due note: scoperta, dettaglio indicato, oggetto in vetrina."""
    dur = 0.9
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    out = np.zeros_like(t)
    for k, (f, d) in enumerate(((base, 0.0), (base * 1.5, 0.09))):
        tt = np.clip(t - d, 0, None)
        out += (t >= d) * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2.01 * f * tt)) * np.exp(-tt * 6)
    return out / np.abs(out).max()


def _relay(rng: np.random.Generator) -> np.ndarray:
    """Scatto elettrico metallico (relè, interruttori)."""
    n = int(SR * 0.05)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 150) + 0.4 * rng.standard_normal(n) * np.exp(-t * 300))


def _flutter(rng: np.random.Generator, dur: float = 1.2) -> np.ndarray:
    """Battito d'ali leggero."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same")
    return noise * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t)) ** 4 * np.sin(np.pi * t / dur) * 6


def _rain(rng: np.random.Generator, dur: float) -> np.ndarray:
    """Pioggia fitta: rumore filtrato con gocce sparse."""
    n = int(SR * dur)
    base = np.convolve(rng.standard_normal(n), np.ones(6) / 6, mode="same") * 0.25
    drops = (rng.random(n) > 0.9993) * rng.standard_normal(n) * 2.5
    env = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (SR * 0.3))
    return (base + drops) * env


def _clang(base: float = 420) -> np.ndarray:
    """Colpo metallico che risuona (elmo, ferro)."""
    dur = 1.0
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    out = sum(np.sin(2 * np.pi * base * k * t) * np.exp(-t * (4 + 3 * k)) / k for k in (1, 2.76, 5.4, 8.9))
    return out / np.abs(out).max()


def _shot(rng: np.random.Generator) -> np.ndarray:
    """Colpo di archibugio: schiocco di rumore con un tonfo basso."""
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    return 0.8 * rng.standard_normal(n) * np.exp(-t * 28) + 0.6 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)


def _hoof(rng: np.random.Generator) -> np.ndarray:
    """Zoccolo sul terreno."""
    n = int(SR * 0.07)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 160 * t) * np.exp(-t * 60) + 0.3 * rng.standard_normal(n) * np.exp(-t * 120)


CONTINUI = {"liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini"}


def _liberta(add, st: int, t0: float, dur: float, rng, whoosh, pop, boom, chime, tick) -> None:
    """Statua della Libertà continua (Continuo.tsx): un suono per ciò che succede a ogni tappa."""
    if st == 0:  # fuochi d'artificio dell'inaugurazione: fischio + scoppio
        for i in range(5):
            t = t0 + 0.25 + i * 0.55
            add(_riser(rng, 0.35) * 0.5, t - 0.3, 0.12)
            add(_boom(0.45), t + 0.05, 0.28)
            add(pop, t + 0.08, 0.2)
    elif st == 1:  # lastre che si fissano: rivetti
        add(_clang(620), t0 + 0.25, 0.22)
        for i in range(10):
            add(tick, t0 + 0.3 + i * 0.13, 0.25)
        add(pop, t0 + 0.55, 0.4)
        add(pop, t0 + 1.15, 0.35)
    elif st == 2:  # pioggia e sirena di piroscafo
        add(_rain(rng, dur + 0.3), t0, 0.26)
        tt = np.linspace(0, 1.1, int(SR * 1.1), endpoint=False)
        horn = (np.sin(2 * np.pi * 110 * tt) + 0.5 * np.sin(2 * np.pi * 165 * tt)) * np.minimum(1, tt * 6) * np.exp(-np.clip(tt - 0.8, 0, None) * 8)
        add(horn, t0 + 0.4, 0.16)
        for i in range(3):
            add(pop, t0 + 0.25 + i * 0.55, 0.35)
    elif st == 3:
        add(_rain(rng, dur * 0.7), t0, 0.12)
        add(_boom(0.6), t0 + 0.6, 0.3)
    elif st == 4:  # il secchio arriva (whoosh) e il prezzo
        add(whoosh[1], t0 + 0.2, 0.35)
        add(_clang(300), t0 + 0.55, 0.25)
        for i in range(8):
            add(tick, t0 + 1.0 + i * 0.05, 0.25)
        add(pop, t0 + 1.4, 0.45)
    elif st == 5:  # la protesta: folla (rumore modulato) + secchio che vola via
        n = int(SR * min(dur, 2.4))
        tt = np.arange(n) / SR
        crowd = np.convolve(rng.standard_normal(n), np.ones(30) / 30, mode="same") * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * tt)) * np.sin(np.pi * tt / tt[-1]) * 4
        add(crowd, t0 + 0.1, 0.22)
        add(_boom(0.5), t0 + 0.7, 0.4)
        add(whoosh[2], t0 + 0.9, 0.35)
    elif st == 6:  # la domanda: silenzio e colpo sordo
        add(_riser(rng, 0.5), t0 - 0.45, 0.18)
        add(boom, t0 + 0.12, 0.55)
    elif st == 7:  # la lente: campanello, gocce che rimbalzano
        add(chime, t0 + 0.25, 0.3)
        for i in range(int(dur * 7)):
            add(_tick(3200 + 600 * float(rng.random()), 0.02), t0 + 0.4 + i / 7, 0.12)
    elif st == 8:
        add(chime, t0 + 0.4, 0.3)
    elif st == 9:  # torna il rame lucido: luccichio
        add(_chime(1320), t0 + dur * 0.5, 0.25)
        add(_riser(rng, 0.8), t0 + dur * 0.25, 0.12)


def _pisa(add, st: int, t0: float, dur: float, rng, whoosh, pop, boom, chime, tick) -> None:
    """Torre di Pisa continua: scalpelli, crepitio della terra, campane, allarme, trivelle."""
    if st == 0:
        add(_riser(rng, 0.5), t0 + 0.1, 0.15)
        add(pop, t0 + 0.65, 0.45)
    elif st in (1, 5):  # cantiere: colpi di scalpello sul marmo
        for i in range(int(dur * 3)):
            add(_clang(900 + 200 * float(rng.random())) [: int(SR * 0.15)], t0 + 0.2 + i / 3, 0.12)
    elif st == 2:  # la terra che cede
        add(_boom(0.9), t0 + 0.5, 0.35)
        add(pop, t0 + 0.9, 0.35)
    elif st == 3:  # guerra: colpo e tamburo
        add(boom, t0 + 0.2, 0.5)
        for i in range(6):
            add(_boom(0.25), t0 + 0.7 + i * 0.3, 0.25)
    elif st == 4:
        add(chime, t0 + 0.6, 0.25)
    elif st == 6:  # campane
        for i in range(3):
            add(_chime(523 * (1 + 0.25 * i)), t0 + 0.3 + i * 0.5, 0.25)
    elif st == 7:  # allarme
        tt = np.linspace(0, 1.2, int(SR * 1.2), endpoint=False)
        siren = np.sin(2 * np.pi * np.cumsum(700 + 200 * np.sin(2 * np.pi * 2 * tt)) / SR) * 0.5
        add(siren, t0 + 0.3, 0.12)
        add(boom, t0 + 0.9, 0.4)
    elif st == 8:  # piombo e trivelle
        for i in range(6):
            add(_clang(260), t0 + 0.3 + i * dur * 0.09, 0.15)
        for i in range(int(dur * 8)):
            add(_relay(rng) * 0.5, t0 + dur * 0.4 + i / 16, 0.08)
    elif st == 9:
        add(chime, t0 + 0.4, 0.3)
    elif st == 10:
        add(_chime(1320), t0 + dur * 0.6, 0.2)


def _tordesillas(add, st: int, t0: float, dur: float, rng, whoosh, pop, boom, chime, tick) -> None:
    """Tordesillas (Geo.tsx): pop dei fumetti e degli omini, onde, la riga che si disegna, ticchettio degli anni."""
    if st != 0:
        add(whoosh[st % 3], t0 - 0.1, 0.16)  # la camera vola sulla mappa
    if st == 0:
        for i, d in enumerate((0.3, 0.75, 1.2)):
            add(pop, t0 + d + 0.05, 0.4)
    elif st in (1, 14):
        add(pop, t0 + 0.2, 0.45)
        add(_chime(1046), t0 + 0.55, 0.22)
    elif st in (2, 6):  # la riga si disegna: fruscio che sale + colpo
        add(_riser(rng, 1.0 if st == 6 else 0.7), t0 + 0.15, 0.18)
        add(boom, t0 + (1.6 if st == 6 else 1.1), 0.35)
        if st == 2:
            add(pop, t0 + 0.15, 0.4)
    elif st == 3:  # la nave attraversa l'oceano
        add(_rain(rng, dur) * 0.6, t0, 0.08)
        add(chime, t0 + dur * 0.88, 0.28)
    elif st in (4, 7):  # il re arrabbiato
        add(pop, t0 + 0.2, 0.45)
        add(_boom(0.35), t0 + 0.45, 0.35)
        if st == 7:
            add(_rain(rng, dur) * 0.5, t0, 0.1)
    elif st == 5:
        add(pop, t0 + 0.15, 0.45)
        add(_chime(784), t0 + 0.85, 0.25)
    elif st == 8:  # la riga scivola a ovest, poi contano le leghe
        add(whoosh[1], t0 + 0.2, 0.3)
        for x in np.linspace(0, 1, 12) ** 0.6:
            add(tick, t0 + 0.8 + x * 1.2, 0.25)
        add(pop, t0 + 2.2, 0.4)
    elif st == 9:
        add(_riser(rng, 0.6), t0 + 0.3, 0.15)
        add(_chime(523), t0 + 0.9, 0.22)
    elif st == 10:
        add(_rain(rng, dur) * 0.6, t0, 0.08)
    elif st == 11:
        add(boom, t0 + 0.6, 0.35)
        add(pop, t0 + 0.9, 0.45)
    elif st == 12:
        for i in range(int(dur * 4)):
            add(_hoof(rng) * 0.7, t0 + 0.3 + i / 4, 0.1)
    elif st == 13:
        for i in range(int(dur * 9)):
            add(_key(rng), t0 + 0.6 + i / 9, 0.12)
    elif st == 15:
        add(_chime(1320), t0 + 0.4, 0.22)


def _emu(add, st: int, t0: float, dur: float, rng, whoosh, pop, boom, chime, tick) -> None:
    """Guerra degli Emù continua: raffiche di mitragliatrice, zampe sul terreno, camion, inceppamento, rimbalzi."""
    def burst(at: float, n: int, vol: float = 0.16) -> None:
        for i in range(n):
            add(_shot(rng)[: int(SR * 0.12)], at + i * 0.085, vol)

    def steps(at: float, length: float, vol: float = 0.1) -> None:
        for i in range(int(length * 14)):
            add(_hoof(rng), at + i / 14 + float(rng.uniform(0, 0.03)), vol)

    def engine(at: float, length: float) -> None:
        n = int(SR * length)
        tt = np.arange(n) / SR
        rum = np.convolve(rng.standard_normal(n), np.ones(60) / 60, mode="same") * (0.7 + 0.3 * np.sin(2 * np.pi * 22 * tt)) * 6
        add(rum * np.minimum(1, tt * 3) * np.minimum(1, (tt[-1] - tt) * 3), at, 0.18)

    if st in (0, 10):
        steps(t0, dur * 0.9)
        if st == 0:
            burst(t0 + 0.3, 8)
            burst(t0 + 1.4, 6)
        else:
            add(pop, t0 + dur * 0.35, 0.4)
    elif st == 1:
        add(chime, t0 + 0.5, 0.2)
    elif st == 2:  # arrivano a migliaia, il recinto cede
        steps(t0 + 0.2, dur * 0.9, 0.13)
        add(_clang(180), t0 + dur * 0.5, 0.25)
        add(pop, t0 + dur * 0.45, 0.4)
    elif st == 3:
        engine(t0, min(dur, 2.4))
        add(_clang(520), t0 + 2.2, 0.2)
    elif st == 4:
        burst(t0 + 0.4, 10)
        steps(t0 + 0.6, dur * 0.8)
    elif st == 5:  # agguato: raffica, poi lo scatto a vuoto
        burst(t0 + 0.6, int(max(2, (dur * 0.55 - 0.6) / 0.085)))
        add(_clang(900)[: int(SR * 0.1)], t0 + dur * 0.55, 0.35)
        add(tick, t0 + dur * 0.55 + 0.25, 0.4)
        add(tick, t0 + dur * 0.55 + 0.45, 0.4)
        steps(t0 + dur * 0.55 + 0.4, dur * 0.4)
    elif st == 6:
        engine(t0, dur)
        steps(t0, dur, 0.12)
        burst(t0 + 0.8, 5, 0.12)
    elif st == 7:  # il giornale arriva girando
        add(whoosh[2], t0 + 0.1, 0.4)
        add(boom, t0 + 0.7, 0.4)
    elif st == 8:
        for x in np.linspace(0, 1, 14) ** 0.6:
            add(tick, t0 + 0.2 + x * dur * 0.5, 0.3)
        add(pop, t0 + dur * 0.5, 0.45)
    elif st == 9:  # i colpi rimbalzano sulla "corazza"
        for i in range(int(dur * 3)):
            add(_chime(2400 + 400 * float(rng.random()))[: int(SR * 0.25)], t0 + 0.3 + i / 3, 0.12)


def _omini(add, sp: dict, pv: dict, t0: float, dur: float, rng, whoosh, pop, boom, chime, tick) -> None:
    """Motore "omini" (Omini.tsx): i suoni nascono da cosa cambia tra una tappa e l'altra del copione."""
    sp, pv = sp or {}, pv or {}
    if sp.get("camera") and sp.get("camera") != pv.get("camera") and pv:
        add(whoosh[int(t0 * 10) % 3], t0 - 0.1, 0.16)  # la camera vola
    a, b = sp.get("anno"), pv.get("anno")
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and a != b:
        for x in np.linspace(0, 1, 10) ** 0.6:
            add(tick, t0 + x * 0.9, 0.2)
    elif a not in (None, "") and b in (None, ""):
        add(pop, t0 + 0.05, 0.3)
    old = {o.get("chi") for o in pv.get("omini") or []}
    for i, o in enumerate(sp.get("omini") or []):
        if o.get("chi") not in old:
            add(pop, t0 + 0.15 + i * 0.12, 0.42)
        if o.get("fumetto") and o.get("fumetto") not in [q.get("fumetto") for q in pv.get("omini") or []]:
            add(pop, t0 + float(o.get("ritardo", 0.55)), 0.3)
        if o.get("umore") == "angry":
            add(_boom(0.35), t0 + 0.4, 0.25)
        if o.get("verso") or o.get("verso_schermo"):
            for j in range(int(dur * 4)):
                add(_hoof(rng) * 0.5, t0 + 0.3 + j / 4, 0.07)
    for i, b2 in enumerate(sp.get("fumetti") or []):
        add(pop, t0 + float(b2.get("ritardo", 0.3 + i * 0.35)), 0.35)
    pf = {n: (v.get("faccia") if isinstance(v, dict) else None) for n, v in (pv.get("paesi") or {}).items()}
    for n, v in (sp.get("paesi") or {}).items():
        f = v.get("faccia") if isinstance(v, dict) else None
        if f and f != pf.get(n):
            add(pop, t0 + 0.2, 0.35)
            if f == "shock":
                add(_chime(1320), t0 + 0.3, 0.18)
        if isinstance(v, dict) and v.get("fumetto"):
            add(pop, t0 + 0.6, 0.3)
    if set(sp.get("paesi") or {}) - set(pv.get("paesi") or {}):
        add(_chime(784), t0 + 0.35, 0.16)  # nuovi paesi colorati
    pl = [str(l.get("punti")) for l in pv.get("linee") or []]
    for l in sp.get("linee") or []:
        if str(l.get("punti")) in pl:
            continue
        tipo = l.get("tipo") or "rotta"
        if tipo in ("riga", "confine"):
            add(_riser(rng, 0.8), t0 + 0.2, 0.16)
            add(boom, t0 + 1.4, 0.3)
        elif tipo == "freccia":
            add(whoosh[1], t0 + 0.2, 0.3)
            add(boom, t0 + 1.4, 0.28)
        else:
            if l.get("nave"):
                add(_rain(rng, dur) * 0.6, t0, 0.08)
            add(chime, t0 + dur * 0.9, 0.22)
    for nm in sp.get("numeri") or []:
        r = float(nm.get("ritardo", 0.4))
        for x in np.linspace(0, 1, 12) ** 0.6:
            add(tick, t0 + r + x * 1.5, 0.2)
    if sp.get("cartello") and sp.get("cartello") != pv.get("cartello"):
        add(pop, t0 + 0.15, 0.45)
        add(_chime(1046), t0 + 0.5, 0.22)
    po = [o.get("tipo") for o in pv.get("oggetti") or []]
    for o in sp.get("oggetti") or []:
        if o.get("tipo") in po:
            continue
        r = t0 + float(o.get("ritardo", 0.3))
        if o.get("tipo") in ("esplosione",):
            add(boom, r, 0.4)
        elif o.get("tipo") in ("soldi", "oro", "corona"):
            add(_chime(1568), r, 0.22)
            add(_chime(2093), r + 0.12, 0.16)
        elif o.get("tipo") == "fuoco":
            add(_rain(rng, min(dur, 2.0)), r, 0.12)
        else:
            add(pop, r, 0.4)
    _azioni(add, sp, t0, dur, rng, whoosh)
    _ambiente(add, sp, pv, t0, dur, rng)


# ------------------------------------------------------------------ Gio 18/12: azioni degli omini e ambienti delle scene
def _colpi(r: float, dur: float) -> list[float]:
    """Stessi tempi di COLPI in video/src/Omini.tsx."""
    return [r + 0.35 + k * 0.62 for k in range(5) if r + 0.35 + k * 0.62 < dur - 0.15]


def _punch(rng: np.random.Generator) -> np.ndarray:
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (140 - 300 * t) * t) * np.exp(-t * 30)
    slap = rng.standard_normal(n) * np.exp(-t * 90)
    k = np.ones(6) / 6
    slap = np.convolve(slap, k, mode="same")
    snd = 0.9 * body + 0.7 * slap
    return snd / np.abs(snd).max()


def _thud(dur: float = 0.35) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    snd = np.sin(2 * np.pi * (90 - 60 * t) * t) * np.exp(-t * 12)
    return snd / np.abs(snd).max()


def _cheer(rng: np.random.Generator, dur: float = 1.4) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = np.convolve(rng.standard_normal(n), np.ones(12) / 12, mode="same")
    voices = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (1 + 0.3 * np.sin(2 * np.pi * rng.uniform(3, 7) * t)) for f in (310, 370, 455, 520, 610))
    env = np.minimum(1, t / 0.15) * np.exp(-t * 1.2)
    snd = (0.6 * noise + 0.15 * voices) * env
    return snd / np.abs(snd).max()


def _siren(dur: float = 2.5) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 700 + 350 * np.sin(2 * np.pi * 0.5 * t)
    snd = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    return snd


def _kick() -> np.ndarray:
    n = int(SR * 0.25)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (110 * np.exp(-t * 18) + 45) * t) * np.exp(-t * 14)


def _azioni(add, sp: dict, t0: float, dur: float, rng, whoosh) -> None:
    for o in sp.get("omini") or []:
        az = o.get("azione")
        if not az:
            continue
        r = float(o.get("azione_da", 0.3))
        if az == "pugno":
            for h in _colpi(r, dur):
                add(whoosh[0][: int(SR * 0.18)], t0 + h - 0.16, 0.18)
                add(_punch(rng), t0 + h, 0.55)
        elif az == "spinge":
            add(_thud(0.3), t0 + r + 0.35, 0.4)
        elif az == "cade":
            add(whoosh[1], t0 + r + 0.1, 0.25)
            add(_thud(), t0 + r + 0.6, 0.6)
        elif az in ("corre", "scappa"):
            for j in range(int((dur - r) * 7)):
                add(_hoof(rng), t0 + r + j / 7, 0.12)
        elif az == "esulta":
            add(_cheer(rng), t0 + r, 0.3)
        elif az == "lancia":
            add(whoosh[2], t0 + r + 0.4, 0.35)
        elif az == "ammanettato":
            add(_chime(2600), t0 + r, 0.12)
            add(_chime(3100), t0 + r + 0.06, 0.1)


def _ambiente(add, sp: dict, pv: dict, t0: float, dur: float, rng) -> None:
    """Suono di fondo della scena disegnata (Scenari.tsx), basso sotto la voce."""
    sf_ = sp.get("sfondo")
    tipo = sf_ if isinstance(sf_, str) else (sf_ or {}).get("tipo")
    fuoco = isinstance(sf_, dict) and sf_.get("fuoco")
    if not tipo:
        return
    if tipo == "festa":
        for j in range(int(dur * 2)):
            add(_kick(), t0 + j * 0.5, 0.25)
    elif tipo == "citta" and fuoco:
        add(_siren(min(dur, 3.0)), t0 + 0.2, 0.06)
        add(_rain(rng, min(dur, 3.0)), t0, 0.08)
    elif tipo == "strada" and sf_ != pv.get("sfondo"):
        add(_siren(2.0), t0 + 0.4, 0.025)


POP_TYPES = {"mappa", "mappa_immagine", "rotta", "corona", "dipinto", "confronto"}
BOOM_TYPES = {"titolo", "bandiera", "fuoco", "navi"}
TYPE_TYPES = {"telegramma", "pergamena"}
TICK_TYPES = {"contatore", "orologio", "linea_tempo"}
CHIME_TYPES = {"dettaglio", "vetrina"}


def _rewind(rng: np.random.Generator, dur: float = 1.7) -> np.ndarray:
    """Nastro che si riavvolge: cinguettio acuto che accelera + fruscio, con lo scatto finale."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 500 + 2600 * (t / dur) ** 1.6 + 300 * np.sin(2 * np.pi * (6 + 20 * t / dur) * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = 0.35 * np.sign(np.sin(ph)) * 0.5 + 0.25 * np.sin(ph * 0.5)
    hiss = 0.25 * rng.standard_normal(n)
    env = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.05)
    snd = (tone + hiss) * env
    clk = int(SR * 0.04)
    snd[-clk:] += 0.9 * rng.standard_normal(clk) * np.exp(-np.arange(clk) / (SR * 0.006))
    return snd / np.abs(snd).max()


def build(segs: list[dict], total: float, out: Path, seed: int = 0, riavvolgi: float | None = None, entrata: bool = True) -> Path:
    """Un suono pensato per ogni tipo di visual, così l'audio segue ciò che si vede."""
    rng = np.random.default_rng(seed)
    track = np.zeros(int(SR * (total + 1)))
    whoosh = [_whoosh(rng) for _ in range(3)]
    pop, boom, chime, tick = _pop(), _boom(), _chime(), _tick()

    def add(sound: np.ndarray, at: float, vol: float) -> None:
        i = int(at * SR)
        j = min(len(track), i + len(sound))
        if 0 <= i < len(track):
            track[i:j] += vol * sound[: j - i]

    if entrata and any(sg.get("testo", "").split("]")[0].lstrip("[") in CONTINUI for sg in segs):  # solo video con gli omini (canale storia): Mappamondo resta com'è
        # entrata comune (video/src/Entrata.tsx): volo dal globo in 1 s -> aria che sale nella picchiata + atterraggio
        add(_riser(rng, 0.75), 0.1, 0.22)
        add(whoosh[0], 0.45, 0.3)
        add(_boom(0.45), 0.86, 0.22)
    prev = ""
    for k, s in enumerate(segs):
        tipo = s.get("testo", "").split("]")[0].lstrip("[")
        t0, dur = s["start"], s["end"] - s["start"]
        same, prev = (tipo == prev and tipo in CONTINUI), tipo
        if k > 0 and not same:  # nelle animazioni continue non c'è taglio, quindi niente whoosh tra le tappe
            add(whoosh[k % 3], max(0, t0 - 0.2), 0.3)
        if tipo == "omini":
            _omini(add, s.get("spec") or {}, (segs[k - 1].get("spec") or {}) if k > 0 and same else {}, t0, dur, rng, whoosh, pop, boom, chime, tick)
        elif tipo == "torre_pisa":
            _pisa(add, s.get("stage") or 0, t0, dur, rng, whoosh, pop, boom, chime, tick)
        elif tipo == "tordesillas":
            _tordesillas(add, s.get("stage") or 0, t0, dur, rng, whoosh, pop, boom, chime, tick)
        elif tipo == "guerra_emu":
            _emu(add, s.get("stage") or 0, t0, dur, rng, whoosh, pop, boom, chime, tick)
        elif tipo == "liberta":
            _liberta(add, s.get("stage") or 0, t0, dur, rng, whoosh, pop, boom, chime, tick)
        elif tipo in BOOM_TYPES:
            if k > 0:
                add(_riser(rng), max(0, t0 - 0.55), 0.22)
            add(boom, t0 + 0.05, 0.7 if k == 0 else 0.5)
        elif tipo in TYPE_TYPES:  # battitura per tutta la scrittura
            t = t0 + 0.35
            while t < t0 + dur * 0.7:
                add(_key(rng), t, 0.22)
                t += float(rng.uniform(0.05, 0.11))
        elif tipo in TICK_TYPES:  # ticchettio che accelera mentre il numero sale
            for x in np.linspace(0, 1, 14) ** 0.6:
                add(tick, t0 + 0.1 + x * dur * 0.65, 0.3)
            add(pop, t0 + dur * 0.72, 0.5)
        elif tipo in CHIME_TYPES:
            add(chime, t0 + 0.3, 0.3)
        elif tipo == "pannello":
            for _ in range(int(dur * 9)):
                add(_relay(rng), t0 + float(rng.uniform(0, dur * 0.55)), 0.16)
            add(_boom(0.5), t0 + dur * 0.58, 0.45)  # la macchina si ferma sul pezzo evidenziato
        elif tipo == "atlante" and s.get("atlas"):  # Mappamondo: volo = whoosh, paese = pop basso, adesivo = pop
            a = s["atlas"]
            for q, st in enumerate(a.get("stops", [])):
                if q:
                    add(whoosh[q % 3], t0 + st["t0"] - 0.1, 0.3)
                add(_boom(0.3), t0 + st["t0"] + 0.45, 0.25)
                for tm in st.get("timer", []):  # quiz: tic-tac dell'orologio, poi campanello alla risposta
                    a0, a1, ver = tm[0], tm[1], (tm[2] if len(tm) > 2 else "")
                    for x in np.arange(a0 + 0.1, a1 - 0.1, 0.4):
                        add(_tick(2600 if round((x - a0) / 0.4) % 2 else 1900, 0.03), t0 + x, 0.45)
                    if ver == "falso":  # Gio 15/12: falso = buzzer
                        add(_buzzer(), t0 + a1, 0.4)
                    elif ver == "vero":  # vero = ding doppio
                        add(_chime(1320), t0 + a1, 0.45)
                        add(_chime(1760), t0 + a1 + 0.12, 0.35)
                    else:
                        add(_chime(1320), t0 + a1, 0.3)
                for it in st.get("items", []):
                    an, at = it.get("anim", "pop"), t0 + it["t"]
                    if it.get("verso"):  # Gio 19/12: verso vero (copione), un attimo dopo l'entrata
                        try:
                            import soundfile as _sf
                            vv, vsr = _sf.read(it["verso"], dtype="float32")
                            if vv.ndim > 1:
                                vv = vv.mean(axis=1)
                            if vsr == SR:
                                add(vv, at + 0.15, 0.55)
                        except Exception as e:
                            print(f"Verso non mixato: {e}")
                    if an == "galoppo":  # zoccoli che arrivano
                        for q in range(6):
                            add(_hoof(rng), at + q * 0.12, 0.5)
                        continue
                    if an == "drop":  # fischio che scende + tonfo all'atterraggio
                        add(_fall(), at - 0.38, 0.28)
                        add(_boom(0.3), at, 0.6)
                        add(pop, at, 0.3)
                    elif an == "vietato":  # Gio 19/12 entrate a tema: pop, poi il timbro che sbatte
                        add(pop, at, 0.4)
                        add(_boom(0.25), at + 0.8, 0.7)
                    elif an == "ciak":
                        add(_whoosh(rng, 0.2), at, 0.2)
                        add(_clap(), at + 0.28, 0.75)
                    elif an == "corre":
                        add(_whoosh(rng, 0.5), at - 0.1, 0.4)
                        add(pop, at + 0.65, 0.3)
                    elif an == "costruisci":
                        for q in range(5):
                            add(pop, at + q * 0.11, 0.22)
                    elif an == "spin":
                        add(_whoosh(rng, 0.3), at - 0.1, 0.35)
                        add(pop, at + 0.05, 0.45)
                    elif an == "grande":  # entra enorme al centro e vola sul paese
                        add(_whoosh(rng, 0.35), at - 0.05, 0.4)
                        add(_boom(0.3), at + 0.45, 0.45)
                        add(pop, at + 0.5, 0.35)
                    elif an == "zoom":
                        add(_riser(rng, 0.25), at - 0.2, 0.25)
                        add(pop, at, 0.5)
                    else:  # dal nulla: pop + scintilla
                        add(pop, at, 0.6)
                        add(_chime(1760), at + 0.02, 0.18)
        elif tipo == "giro":  # un colpo d'aria per ogni volo e uno scatto quando il paese si accende
            n = max(1, len(s.get("stops") or []) or 3)
            for q in range(n):
                if q:
                    add(whoosh[q % 3], t0 + q * dur / n, 0.28)
                add(pop, t0 + (q + 0.4) * dur / n, 0.5)
        elif tipo == "statua":  # pioggia e salsedine che fanno diventare verde il rame
            add(_rain(rng, dur), t0, 0.22)
            if (s.get("stage") or 0) >= 90:
                add(chime, t0 + dur * 0.8, 0.25)
        elif tipo == "elmo":
            st = s.get("stage") or 0
            if st == 0:
                add(_clang(), t0 + 0.15, 0.4)
            elif st == 1:
                add(_riser(rng, 0.7), t0 + dur * 0.1, 0.25)
                add(boom, t0 + dur * 0.28, 0.5)
            else:
                add(_boom(0.4), t0 + dur * 0.36, 0.7)  # il timbro "falso"
        elif tipo == "schieramento":
            st = s.get("stage") or 1
            if st >= 2:
                t = t0 + 0.2
                while t < t0 + dur - 0.1:
                    add(_shot(rng), t, 0.35)
                    t += 0.2
            else:
                for _ in range(int(dur * 6)):
                    add(_key(rng), t0 + float(rng.uniform(0, dur)), 0.08)  # micce che sfrigolano
            if st >= 3:
                t = t0
                while t < t0 + dur * 0.6:
                    add(_hoof(rng), t, 0.35)
                    t += float(rng.uniform(0.07, 0.14))
        elif tipo in ("ingranaggi", "macchina_analitica"):  # ruote che scattano, come un orologio
            st = s.get("stage") or 0
            if tipo == "ingranaggi" and st == 1:
                add(_riser(rng, min(1.2, dur)), t0 + 0.1, 0.2)  # la scansione ai raggi X
            else:
                t = t0 + 0.1
                while t < t0 + dur - 0.05:
                    add(_relay(rng) * 0.6, t, 0.18)
                    add(tick, t + 0.09, 0.2)
                    t += 0.24
            if st == 3:
                add(chime, t0 + dur * 0.3, 0.3)
        elif tipo == "calendario":
            st = s.get("stage") or 1
            if st == 2:  # dieci giorni barrati: un tratto di penna ciascuno, poi cadono
                for k in range(10):
                    add(_key(rng), t0 + dur * (0.1 + k * 0.05) / 1.0, 0.35)
                add(whoosh[0], t0 + dur * 0.62, 0.35)
            elif st == 3:
                add(whoosh[1], t0 + dur * 0.15, 0.3)
                add(pop, t0 + dur * 0.6, 0.5)
            else:
                add(_key(rng), t0 + 0.2, 0.3)
        elif tipo == "archibugio":
            st = s.get("stage") or 0
            if st == 0:  # la lama che esce dal fodero
                add(whoosh[2], t0 + 0.1, 0.4)
                add(_chime(1760), t0 + 0.35, 0.25)
            elif st == 1:  # lo sparo a un terzo della scena
                add(_shot(rng), t0 + dur * 0.35, 0.8)
                add(_boom(0.5), t0 + dur * 0.35, 0.4)
            elif st == 2:  # la copia disegnata a tratti
                for k in range(12):
                    add(_key(rng), t0 + 0.2 + k * dur * 0.055, 0.25)
            elif st == 3:  # la vite che gira
                for k in range(8):
                    add(tick, t0 + dur * 0.5 + k * 0.09, 0.3)
                add(chime, t0 + dur * 0.5, 0.25)
            else:  # gli archibugi che si moltiplicano
                for k in range(10):
                    add(pop, t0 + 0.15 + k * dur * 0.075, 0.3)
        elif tipo == "falena":
            add(_flutter(rng, min(dur, 1.6)), t0 + 0.1, 0.35)
        elif tipo in POP_TYPES:
            delay = 0.45 * dur if tipo.startswith("mappa") else 0.25
            add(pop, t0 + delay, 0.5)
    path = out / "sfx.wav"
    if riavvolgi is not None:  # Gio 18/12: finale riavvolto
        add(_rewind(rng), riavvolgi, 0.45)
    sf.write(str(path), np.clip(track, -1, 1).astype(np.float32), SR)
    return path

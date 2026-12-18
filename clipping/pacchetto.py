"""Pacchetto di un video (Gio 18/12): per rimontare un video già fatto rifacendo solo quello che cambia.

Interruttore: la variabile d'ambiente MOTORE_PACCHETTI (una cartella). Se non c'è, questo modulo non fa niente
e il motore monta come sempre. Con la cartella impostata, per ogni copione (per nome del file) si tengono:
- l'ordine delle tappe (così il rimontaggio non le rimescola),
- la voce con i tempi delle parole, riusata se il testo, la voce e la pronuncia non sono cambiati,
- le foto degli adesivi, riusate per ogni elemento le cui ricerche (cerca, alternative, file, nel_titolo) non sono cambiate.
Il workflow "Monta i video" scarica e ricarica i pacchetti dalla release privata "pacchetti" del canale.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path

NOME = [""]  # nome del copione in corso (senza .json), impostato da main


def _dir() -> Path | None:
    root = os.environ.get("MOTORE_PACCHETTI", "").strip()
    if not root or not NOME[0]:
        return None
    d = Path(root) / NOME[0]
    d.mkdir(parents=True, exist_ok=True)
    return d


def _h(x) -> str:
    return hashlib.sha1(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


# ---------- ordine delle tappe ----------

def _chiave(s: dict) -> str:
    v = (s.get("visuals") or [{}])[0]
    els = v.get("elementi") or [{}]
    return f"{(v.get('luogo1') or {}).get('nome', '')}|{els[0].get('nome', '')}"


def salva_ordine(sc: dict) -> None:
    d = _dir()
    if d:
        (d / "ordine.json").write_text(json.dumps([_chiave(s) for s in sc.get("scene", [])], ensure_ascii=False))


def riusa_ordine(sc: dict) -> bool:
    """Rimette le tappe di mezzo nell'ordine del montaggio precedente. Prima e ultima tappa restano quelle del copione;
    le tappe nuove vanno prima dell'ultima."""
    d = _dir()
    f = d / "ordine.json" if d else None
    if not f or not f.exists():
        return False
    old = json.loads(f.read_text())
    sce = sc.get("scene", [])
    if len(sce) < 4 or sc.get("ordine") == "fisso":
        return False
    pos = {k: i for i, k in enumerate(old)}
    mid = sce[1:-1]
    note, nuove = [s for s in mid if _chiave(s) in pos], [s for s in mid if _chiave(s) not in pos]
    note.sort(key=lambda s: pos[_chiave(s)])
    sc["scene"] = [sce[0]] + note + nuove + [sce[-1]]
    print("Pacchetto: ordine tappe del montaggio precedente: " + " > ".join(
        ((s.get("visuals") or [{}])[0].get("luogo1") or {}).get("nome", "?") for s in sc["scene"]))
    return True


# ---------- voce ----------

def _chiave_voce(cfg: dict, scene: list[dict]) -> str:
    return _h({"testi": [s.get("testo", "") for s in scene], "voce": cfg.get("voce"), "pronuncia": cfg.get("_pronuncia"),
               "voce_copione": cfg.get("_voce_copione"), "ritmo": cfg.get("_ritmo_extra")})


def riusa_voce(cfg: dict, scene: list[dict], out: Path):
    """(voce, timed, words) del montaggio precedente se il testo è lo stesso, altrimenti None."""
    d = _dir()
    if not d or not (d / "voce.json").exists():
        return None
    meta = json.loads((d / "voce.json").read_text())
    if meta.get("chiave") != _chiave_voce(cfg, scene) or not (d / meta["file"]).exists():
        print("Pacchetto: il testo è cambiato, rifaccio la voce")
        return None
    voice = out / meta["file"]
    shutil.copy(d / meta["file"], voice)
    timed = []
    for s, t in zip(scene, meta["timed"]):  # i visual vengono dal copione nuovo (foto cambiate), i tempi dal vecchio
        timed.append({**s, "testo": t["testo"], "start": t["start"], "end": t["end"]})
    print("Pacchetto: voce e tempi delle parole riusati (testo uguale)")
    return voice, timed, meta["words"]


def salva_voce(cfg: dict, scene: list[dict], voice: Path, timed: list[dict], words: list[dict]) -> None:
    d = _dir()
    if not d:
        return
    shutil.copy(voice, d / voice.name)
    (d / "voce.json").write_text(json.dumps({
        "chiave": _chiave_voce(cfg, scene), "file": voice.name, "words": words,
        "timed": [{"testo": t["testo"], "start": t["start"], "end": t["end"]} for t in timed]}, ensure_ascii=False))


# ---------- foto degli adesivi ----------

def _chiave_foto(el: dict, ritaglio: bool) -> str:
    return _h({k: el.get(k) for k in ("nome", "cerca", "alternative", "file", "nel_titolo", "persona")} | {"ritaglio": ritaglio})


def riusa_foto(el: dict, ritaglio: bool, run: Path, name: str):
    """(src, credito, scontornata) dal pacchetto se l'elemento non è cambiato."""
    d = _dir()
    f = d / "foto.json" if d else None
    if not f or not f.exists():
        return None
    meta = json.loads(f.read_text()).get(_chiave_foto(el, ritaglio))
    if not meta or not (d / "foto" / meta["file"]).exists():
        return None
    ext = Path(meta["file"]).suffix
    shutil.copy(d / "foto" / meta["file"], run / f"{name}{ext}")
    print(f"Pacchetto: foto di '{el.get('nome')}' riusata ({meta['credito']})")
    return f"run/{run.name}/{name}{ext}", meta["credito"], meta["cut"]


def salva_foto(el: dict, ritaglio: bool, run: Path, st: tuple) -> None:
    d = _dir()
    if not d or not st:
        return
    (d / "foto").mkdir(exist_ok=True)
    k = _chiave_foto(el, ritaglio)
    src = run / Path(st[0]).name
    if not src.exists():
        return
    file = f"{k}{src.suffix}"
    shutil.copy(src, d / "foto" / file)
    f = d / "foto.json"
    meta = json.loads(f.read_text()) if f.exists() else {}
    meta[k] = {"file": file, "credito": st[1], "cut": bool(st[2]), "nome": el.get("nome", "")}
    f.write_text(json.dumps(meta, ensure_ascii=False, indent=1))

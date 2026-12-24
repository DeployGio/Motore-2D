"""Video pronti ma non ancora caricati (es. YouTube ha detto "limite raggiunto").

Il video resta nella release privata "da-caricare" del repo e in data/da_caricare.json:
alla partenza successiva viene caricato per primo, sul primo orario libero.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

from .config import DATA

FILE = DATA / "da_caricare.json"
TAG = "da-caricare-nascosti"  # release in BOZZA: la vede solo chi può scrivere nel repo
MAX = 9  # oltre questo numero non si montano altri video finché la coda non si svuota


def is_limit(e: Exception) -> bool:
    t = str(e)
    return any(k in t for k in ("exceeded the number of videos", "uploadLimitExceeded", "quotaExceeded"))


def load() -> list[dict]:
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []


def _save(items: list[dict]) -> None:
    FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def _gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=600, env=os.environ.copy())


def add(video: Path, item: dict, sc: dict) -> bool:
    """Mette da parte un video montato. Restituisce False se non è riuscito a salvarlo."""
    name = f"{video.parent.name}.mp4"
    if _gh("release", "view", TAG).returncode != 0:
        _gh("release", "create", TAG, "--title", "Video da caricare", "--draft",
            "--notes", "Video montati che YouTube non ha ancora accettato: partono alla prossima occasione.")
    tmp = Path(tempfile.gettempdir()) / name
    tmp.write_bytes(video.read_bytes())
    files = [str(tmp)]
    cov = video.parent / "copertina.jpg"
    if cov.exists():
        ctmp = Path(tempfile.gettempdir()) / f"{video.parent.name}.jpg"
        ctmp.write_bytes(cov.read_bytes())
        files.append(str(ctmp))
    r = _gh("release", "upload", TAG, *files, "--clobber")
    if r.returncode != 0:
        print(f"Non riesco a mettere da parte il video: {r.stderr[-300:]}")
        return False
    items = load()
    items.append({"file": name, "item": item, "copione": {k: sc.get(k) for k in
                  ("titolo", "descrizione", "tag", "credits", "formato", "voto_revisione")}})
    _save(items)
    print(f"Video messo da parte per il prossimo caricamento: {name}")
    return True


def upload_pending(cfg: dict, slots: list) -> tuple[list, bool]:
    """Carica i video messi da parte sui primi orari liberi.
    Restituisce (orari ancora liberi, limite_raggiunto)."""
    from . import topics, youtube
    items = load()
    if not items or not slots:
        return slots, False
    slots = list(slots)
    left = []
    limit = False
    with tempfile.TemporaryDirectory() as d:
        for it in items:
            if limit or not slots:
                left.append(it)
                continue
            r = _gh("release", "download", TAG, "-p", it["file"], "-D", d, "--clobber")
            path = Path(d) / it["file"]
            if r.returncode != 0 or not path.exists():
                print(f"Video da parte non trovato ({it['file']}): lo tolgo dalla coda")
                continue
            when = slots[0]
            cov = Path(d) / it["file"].replace(".mp4", ".jpg")
            _gh("release", "download", TAG, "-p", cov.name, "-D", d, "--clobber")
            if not cov.exists():  # copertina sempre (Gio 15/12): riserva dalla release "anteprime"
                _gh("release", "download", "anteprime-nascoste", "-p", cov.name, "-D", d, "--clobber")
            try:
                vid = youtube.upload(cfg, path, it["copione"], when, cov if cov.exists() else None)
            except Exception as e:
                if is_limit(e):
                    print("YouTube ha ancora il limite di caricamenti: riprovo alla prossima partenza")
                    limit = True
                    left.append(it)
                    continue
                print(f"Caricamento del video da parte non riuscito: {e}")
                left.append(it)
                continue
            slots.pop(0)
            topics.record(it["item"], it["copione"], vid, when.isoformat())
            _gh("release", "delete-asset", TAG, it["file"], "-y")
            _gh("release", "delete-asset", TAG, cov.name, "-y")
            print(f"Caricato video da parte: https://youtube.com/shorts/{vid} (uscita: {when})")
    _save(left)
    return slots, limit

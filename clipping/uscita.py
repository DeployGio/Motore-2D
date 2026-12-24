"""Pubblicazione diretta all'ora esatta (Gio 14/12): niente programmazione su YouTube.

La mattina i video vengono montati e messi da parte nella release in bozza "in-uscita-nascosti" del repo, ognuno con il suo
orario (data/in_uscita.json). All'orario, il workflow "Pubblica all'orario" li carica su YouTube già PUBBLICI.
Così nessuno vede il video prima dell'uscita, e su YouTube esce davvero a quell'ora (utile per TikTok in parallelo).
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import DATA

FILE = DATA / "in_uscita.json"
TAG = "in-uscita-nascosti"  # release in BOZZA (Gio 24/12): la vede solo chi può scrivere nel repo
ANTICIPO_MIN = 6  # un video si può caricare fino a 6 minuti prima del suo orario (il caricamento dura 2-4 minuti)


def diretta(cfg: dict) -> bool:
    return cfg["video"].get("pubblicazione", "programmata") == "diretta"


def load() -> list[dict]:
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []


def _save(items: list[dict]) -> None:
    FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


# 20/12: l'orologio parte quando il modulo viene caricato (inizio del montaggio, il token è stato creato
# dal workflow pochi minuti prima). Prima partiva alla prima chiamata a gh, che può arrivare solo a fine
# montaggio: così il rinnovo non scattava mai e il salvataggio falliva con 401.
_TOK = {"t": __import__("time").time()}


def _rinnova_token() -> None:
    """20/12: il token della GitHub App dura 1 ora; un montaggio con i disegni AI può durare di più.
    Se il workflow passa APP_PRIVATE_KEY, dopo 45 minuti se ne crea uno nuovo per il repo del canale (GH_REPO)."""
    import base64, time
    key, repo = os.environ.get("APP_PRIVATE_KEY", ""), os.environ.get("GH_REPO", "")
    if not key or not repo:
        return
    if time.time() - _TOK["t"] < 45 * 60:
        return
    try:
        import requests
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=")
        now = int(time.time())
        head = b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
        body = b64(json.dumps({"iat": now - 60, "exp": now + 540, "iss": os.environ.get("APP_ID", "6273695")}).encode())
        pk = serialization.load_pem_private_key(key.encode(), password=None)
        jwt = (head + b"." + body + b"." + b64(pk.sign(head + b"." + body, padding.PKCS1v15(), hashes.SHA256()))).decode()
        h = {"Authorization": f"Bearer {jwt}", "Accept": "application/vnd.github+json"}
        inst = requests.get(f"https://api.github.com/repos/{repo}/installation", headers=h, timeout=30).json()["id"]
        tok = requests.post(f"https://api.github.com/app/installations/{inst}/access_tokens", headers=h, timeout=30).json()["token"]
        os.environ["GH_TOKEN"] = tok
        _TOK["t"] = time.time()
        print("Token del repo del canale rinnovato")
    except Exception as e:
        print(f"Rinnovo del token non riuscito: {e}")


def _gh(*args: str) -> subprocess.CompletedProcess:
    _rinnova_token()
    return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=600, env=os.environ.copy())


def taken() -> set[str]:
    """Orari già occupati da un video montato in attesa (formato "AAAA-MM-GG HH:MM", ora locale)."""
    return {it["ora_locale"] for it in load()}


def hold(video: Path, item: dict, sc: dict, when: datetime) -> bool:
    """Mette da parte un video montato per il suo orario. False se non riesce a salvarlo."""
    name = f"{video.parent.name}.mp4"
    if _gh("release", "view", TAG).returncode != 0:
        _gh("release", "create", TAG, "--title", "Video in uscita", "--draft",
            "--notes", "Video montati che aspettano il loro orario: escono su YouTube già pubblici all'ora giusta.")
    files = []
    tmp = Path(tempfile.gettempdir()) / name
    tmp.write_bytes(video.read_bytes())
    files.append(str(tmp))
    cov = video.parent / "copertina.jpg"
    if cov.exists():
        ctmp = Path(tempfile.gettempdir()) / name.replace(".mp4", ".jpg")
        ctmp.write_bytes(cov.read_bytes())
        files.append(str(ctmp))
    r = _gh("release", "upload", TAG, *files, "--clobber")
    if r.returncode != 0:
        print(f"Non riesco a mettere da parte il video per l'orario: {r.stderr[-300:]}")
        return False
    items = load()
    items.append({"file": name, "ora": when.isoformat(), "ora_locale": when.strftime("%Y-%m-%d %H:%M"), "item": item,
                  "copione": {k: sc.get(k) for k in ("titolo", "descrizione", "tag", "credits", "formato", "voto_revisione")}})
    items.sort(key=lambda x: x["ora"])
    _save(items)
    print(f"Video pronto, esce su YouTube alle {when.strftime('%d/%m %H:%M')}: {name}")
    return True


def publish_due(cfg: dict) -> int:
    """Carica come PUBBLICI i video il cui orario è arrivato (o arriva entro ANTICIPO_MIN). Restituisce quanti."""
    from . import tiktok, topics, youtube
    items = load()
    now = datetime.now(timezone.utc)
    due = [it for it in items if datetime.fromisoformat(it["ora"]) - timedelta(minutes=ANTICIPO_MIN) <= now]
    if not due:
        print("Nessun video da pubblicare adesso. Prossimi: " + ", ".join(it["ora_locale"] for it in items) if items else "Nessun video in attesa.")
        return 0
    done = 0
    left = [it for it in items if it not in due]
    with tempfile.TemporaryDirectory() as d:
        for it in due:
            late = (now - datetime.fromisoformat(it["ora"])).total_seconds() / 60
            if late > 60 * 3:  # più di 3 ore di ritardo: esce lo stesso, ma lo segnalo
                print(f"Attenzione: {it['file']} esce con {late:.0f} minuti di ritardo")
            r = _gh("release", "download", TAG, "-p", it["file"], "-D", d, "--clobber")
            path = Path(d) / it["file"]
            if r.returncode != 0 or not path.exists():
                print(f"Video in uscita non trovato ({it['file']}): {r.stderr[-200:]}")
                left.append(it)
                continue
            cov = Path(d) / it["file"].replace(".mp4", ".jpg")
            _gh("release", "download", TAG, "-p", cov.name, "-D", d, "--clobber")
            if not cov.exists():  # copertina sempre (Gio 15/12): riserva dalla release "anteprime-nascoste"
                _gh("release", "download", "anteprime-nascoste", "-p", cov.name, "-D", d, "--clobber")
            try:
                vid = youtube.upload(cfg, path, it["copione"], None, cov if cov.exists() else None)
            except Exception as e:
                print(f"Pubblicazione non riuscita ({it['file']}): {e}")
                left.append(it)
                continue
            topics.record(it["item"], it["copione"], vid, it["ora"])
            tiktok.accoda(path, it["copione"], vid)  # Gio 16/12: anche nelle bozze TikTok (se collegato)
            _gh("release", "delete-asset", TAG, it["file"], "-y")
            _gh("release", "delete-asset", TAG, cov.name, "-y")
            done += 1
            print(f"Pubblicato adesso: https://youtube.com/shorts/{vid} (orario {it['ora_locale']})")
    left.sort(key=lambda x: x["ora"])
    _save(left)
    return done


if __name__ == "__main__":  # python -m clipping.uscita (workflow "Pubblica all'orario", dipendenze leggere)
    from .config import load_config
    _cfg = load_config()
    if not _cfg.get("attivo", False):
        print("Interruttore spento (attivo: false). Nessuna azione.")
    else:
        publish_due(_cfg)
        try:
            from . import youtube as _yt
            _yt.retry_covers()
        except Exception as _e:
            print(f"Copertine in attesa non riprovate: {_e}")

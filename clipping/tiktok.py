"""Bozze TikTok (Gio 16/12): ogni video pubblicato su YouTube va anche nelle bozze (inbox) di TikTok.

Come funziona:
- quando un video esce su YouTube, `accoda()` lo copia nella release privata "tiktok" e lo segna in data/tiktok_coda.json;
- il workflow "Bozze TikTok" (parte dopo "Pubblica all'orario") chiama `python -m clipping.tiktok`, che manda i video
  in coda alla casella di TikTok con la Content Posting API (scope video.upload). Gio poi apre la notifica su TikTok,
  sistema la didascalia e pubblica.
- il refresh token di TikTok sta cifrato in data/tiktok_token.enc (workflow "Collega TikTok"), con chiave derivata
  da TIKTOK_CLIENT_SECRET. TikTok a volte rinnova il refresh token: in quel caso il file viene riscritto.

Se TikTok non è collegato o qualcosa va storto, YouTube non ne risente: il video resta in coda e si riprova al giro dopo.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from .config import DATA

API = "https://open.tiktokapis.com/v2"
CODA = DATA / "tiktok_coda.json"
TOKEN = DATA / "tiktok_token.enc"
TAG = "tiktok"
REDIRECT = "https://deploygio.github.io/clipping-info/"
SCOPES = "user.info.basic,video.upload"
MAX_TENTATIVI = 12          # dopo 12 giri falliti il video viene lasciato perdere (resta scritto nel file)
MB = 1024 * 1024


def _gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=600, env=os.environ.copy())


def _load() -> list[dict]:
    return json.loads(CODA.read_text(encoding="utf-8")) if CODA.exists() else []


def _save(items: list[dict]) -> None:
    CODA.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")


def didascalia(script: dict) -> str:
    """Testo da incollare su TikTok (l'API delle bozze non accetta la didascalia: Gio la copia dal registro)."""
    tag = " ".join("#" + t.replace(" ", "").replace("#", "") for t in (script.get("tag") or [])[:5])
    return f"{script.get('titolo', '')} {tag}".strip()[:2200]


def accoda(video: Path, script: dict, youtube_id: str | None = None) -> bool:
    """Mette un video appena uscito in coda per TikTok. Non solleva mai errori (YouTube viene prima)."""
    try:
        if not TOKEN.exists():
            return False  # TikTok non ancora collegato
        _gh("release", "create", TAG, "--title", "Video per TikTok", "--notes", "Coda delle bozze TikTok", "--prerelease")
        nome = f"tt-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}-{video.name}"
        with tempfile.TemporaryDirectory() as d:
            copia = Path(d) / nome
            copia.write_bytes(video.read_bytes())
            r = _gh("release", "upload", TAG, str(copia), "--clobber")
        if r.returncode != 0:
            print(f"TikTok: video non messo in coda ({r.stderr[-200:]})")
            return False
        items = _load()
        items.append({"file": nome, "titolo": script.get("titolo", ""), "didascalia": didascalia(script),
                      "youtube": youtube_id, "quando": datetime.now(timezone.utc).isoformat(), "tentativi": 0})
        _save(items)
        print(f"TikTok: {nome} in coda per le bozze")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"TikTok: video non messo in coda ({e})")
        return False


# ---------- token ----------

def _creds() -> tuple[str, str]:
    return os.environ["TIKTOK_CLIENT_KEY"].strip(), os.environ["TIKTOK_CLIENT_SECRET"].strip()


def scambia_codice(code: str) -> dict:
    key, secret = _creds()
    r = requests.post(f"{API}/oauth/token/", headers={"Content-Type": "application/x-www-form-urlencoded"}, data={
        "client_key": key, "client_secret": secret, "code": code,
        "grant_type": "authorization_code", "redirect_uri": REDIRECT}, timeout=30)
    return r.json()


def salva_refresh(refresh: str) -> None:
    from .secure import encrypt
    TOKEN.write_text(encrypt(refresh, _creds()[1]))


def access_token() -> str:
    """Rinnova l'access token (dura 24 ore) dal refresh token cifrato. Se TikTok dà un refresh nuovo, lo salva."""
    from .secure import decrypt
    key, secret = _creds()
    refresh = decrypt(TOKEN.read_text(), secret)
    r = requests.post(f"{API}/oauth/token/", headers={"Content-Type": "application/x-www-form-urlencoded"}, data={
        "client_key": key, "client_secret": secret, "grant_type": "refresh_token", "refresh_token": refresh}, timeout=30)
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"rinnovo token TikTok non riuscito: {j.get('error')} {j.get('error_description')} "
                           "(se dice invalid_grant: rifai 'Collega TikTok')")
    if j.get("refresh_token") and j["refresh_token"] != refresh:
        salva_refresh(j["refresh_token"])
    return j["access_token"]


def nome_account(token: str) -> str:
    """Nome dell'account TikTok collegato (per controllare che sia quello giusto)."""
    try:
        j = requests.get(f"{API}/user/info/", params={"fields": "open_id,display_name"},
                         headers={"Authorization": f"Bearer {token}"}, timeout=30).json()
        return (j.get("data") or {}).get("user", {}).get("display_name") or "?"
    except Exception:  # noqa: BLE001
        return "?"


# ---------- caricamento ----------

def _pezzi(size: int) -> tuple[int, int]:
    """Regole TikTok: sotto i 64 MB un pezzo solo; altrimenti pezzi da 10 MB, l'ultimo prende il resto."""
    if size < 20 * MB:
        return size, 1
    chunk = 10 * MB
    return chunk, size // chunk


def invia_bozza(token: str, video: Path) -> str:
    size = video.stat().st_size
    chunk, n = _pezzi(size)
    h = {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"}
    r = requests.post(f"{API}/post/publish/inbox/video/init/", headers=h, timeout=60, json={
        "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": n}})
    j = r.json()
    if j.get("error", {}).get("code") != "ok":
        raise RuntimeError(f"TikTok init: {j.get('error')}")
    url, pid = j["data"]["upload_url"], j["data"]["publish_id"]
    with video.open("rb") as f:
        for i in range(n):
            start = i * chunk
            end = size - 1 if i == n - 1 else start + chunk - 1
            f.seek(start)
            data = f.read(end - start + 1)
            u = requests.put(url, data=data, timeout=600, headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(data)),
                "Content-Range": f"bytes {start}-{end}/{size}"})
            atteso = (200, 201) if i == n - 1 else (206,)
            print(f"TikTok: pezzo {i + 1}/{n} ({len(data)} byte) -> HTTP {u.status_code}")
            if u.status_code not in atteso:
                raise RuntimeError(f"TikTok upload pezzo {i + 1}/{n}: HTTP {u.status_code} {u.text[:200]}")
    # controlla che sia arrivato nella casella
    for _ in range(20):
        time.sleep(6)
        s = requests.post(f"{API}/post/publish/status/fetch/", headers=h, json={"publish_id": pid}, timeout=30).json()
        st = (s.get("data") or {}).get("status")
        if st in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
            return pid
        if st == "FAILED":
            raise RuntimeError(f"TikTok ha rifiutato il video: {s['data'].get('fail_reason')}")
    print(f"TikTok: stato non ancora confermato per {pid}, lo considero inviato")
    return pid


def controlla_stati(token: str) -> None:
    """Chiede a TikTok a che punto sono gli ultimi video inviati e lo scrive nella coda (stato/motivo)."""
    items = _load()
    h = {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"}
    for it in items[-6:]:
        if not it.get("publish_id"):
            continue
        try:
            s = requests.post(f"{API}/post/publish/status/fetch/", headers=h, json={"publish_id": it["publish_id"]}, timeout=30).json()
        except Exception as e:  # noqa: BLE001
            it["stato"] = f"errore controllo: {e}"[:200]
            continue
        d = s.get("data") or {}
        it["stato"] = d.get("status") or str(s.get("error"))[:200]
        if d.get("fail_reason"):
            it["motivo"] = d["fail_reason"]
        print(f"TikTok: {it['file']} -> {it['stato']} {it.get('motivo', '')}")
    _save(items)


def invia_coda() -> int:
    items = _load()
    da_fare = [it for it in items if not it.get("inviato") and it.get("tentativi", 0) < MAX_TENTATIVI]
    if not da_fare:
        print("TikTok: nessun video in coda.")
        if TOKEN.exists() and any(it.get("publish_id") for it in items):
            controlla_stati(access_token())
        return 0
    if not TOKEN.exists():
        print("TikTok non collegato: lancia il workflow 'Collega TikTok'.")
        return 0
    token = access_token()
    print(f"TikTok: account collegato = {nome_account(token)}")
    fatti = 0
    with tempfile.TemporaryDirectory() as d:
        for it in da_fare:
            r = _gh("release", "download", it.get("release", TAG), "-p", it["file"], "-D", d, "--clobber")
            path = Path(d) / it["file"]
            if r.returncode != 0 or not path.exists():
                it["tentativi"] = it.get("tentativi", 0) + 1
                it["errore"] = "file non trovato nella release tiktok"
                continue
            try:
                it["publish_id"] = invia_bozza(token, path)
            except Exception as e:  # noqa: BLE001
                it["tentativi"] = it.get("tentativi", 0) + 1
                it["errore"] = str(e)[:300]
                print(f"TikTok: {it['file']} non inviato ({e})")
                if "spam_risk_too_many_pending_share" in str(e):
                    print("TikTok: ci sono già 5 bozze in attesa. Apri le notifiche su TikTok e pubblicale/scartale.")
                    break
                continue
            it["inviato"] = datetime.now(timezone.utc).isoformat()
            it.pop("errore", None)
            if it.get("release", TAG) == TAG:
                _gh("release", "delete-asset", TAG, it["file"], "-y")
            fatti += 1
            print(f"TikTok: '{it['titolo']}' è nelle bozze. Didascalia: {it['didascalia']}")
            time.sleep(12)  # limite: 6 richieste al minuto
    _save(items[-60:])
    controlla_stati(token)
    return fatti


def prova(nome: str) -> None:
    """Manda nelle bozze un video già montato della release "anteprime" (nome del file, oppure "ultimo")."""
    if nome == "ultimo":
        r = _gh("release", "view", "anteprime", "--json", "assets", "-q", "[.assets[]|select(.name|endswith(\".mp4\"))]|sort_by(.createdAt)|.[-1].name")
        nome = r.stdout.strip()
    if not nome.endswith(".mp4"):
        nome += ".mp4"
    items = _load()
    items.append({"file": nome, "release": "anteprime", "titolo": nome[:-4], "didascalia": "", "youtube": None,
                  "quando": datetime.now(timezone.utc).isoformat(), "tentativi": 0})
    _save(items)
    print(f"TikTok: prova con {nome}")


if __name__ == "__main__":  # python -m clipping.tiktok [video-di-prova] (workflow "Bozze TikTok")
    import sys
    if len(sys.argv) > 1 and sys.argv[1].strip() and sys.argv[1].strip() != "controlla":
        prova(sys.argv[1].strip())
    invia_coda()

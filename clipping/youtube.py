"""Upload su YouTube (Data API v3) e lettura statistiche (Analytics API)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from .config import DATA, env

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def _refresh_token() -> str:
    """Dal secret YT_REFRESH_TOKEN, oppure dal file cifrato creato da "Collega YouTube"."""
    token = env("YT_REFRESH_TOKEN", required=False)
    if token:
        return token
    enc = DATA / "yt_token.enc"
    if not enc.exists():
        raise RuntimeError("YouTube non collegato: esegui il workflow 'Collega YouTube'")
    from .secure import decrypt
    return decrypt(enc.read_text(), env("YT_CLIENT_SECRET"))


def credentials() -> Credentials:
    return Credentials(
        token=None,
        refresh_token=_refresh_token(),
        client_id=env("YT_CLIENT_ID"),
        client_secret=env("YT_CLIENT_SECRET"),
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )


def next_publish_time(cfg: dict, slot: int) -> datetime | None:
    """Prossimo orario libero per lo slot `slot` (0, 1, ...). None = pubblica subito."""
    v = cfg["video"]
    tz = ZoneInfo(v["fuso_orario"])
    hh, mm = map(int, v["orari_pubblicazione"][slot % len(v["orari_pubblicazione"])].split(":"))
    now = datetime.now(tz)
    when = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if when < now + timedelta(minutes=20):
        when += timedelta(days=1)
    return when


def free_slots(cfg: dict, horizon_hours: float = 24) -> list[datetime]:
    """Orari di pubblicazione delle prossime `horizon_hours` ore ancora senza video (vedi data/storico.json).
    Così il workflow può partire più volte al giorno senza fare doppioni."""
    import json
    from .config import DATA
    v = cfg["video"]
    tz = ZoneInfo(v["fuso_orario"])
    now = datetime.now(tz)
    taken = set()
    # Gio 18/12 (Storia): "solo un video al giorno" -> con video.tetto_giornaliero: true un giorno già pieno
    # (video_al_giorno) non prende altri video. Spento di default.
    # Gio 19/12: i video EXTRA ("pubblica adesso", fuori dagli orari fissi) NON occupano il posto del giorno:
    # il tetto conta solo i video usciti negli orari di video.orari_pubblicazione.
    tetto = bool(v.get("tetto_giornaliero"))
    fissi = set(v["orari_pubblicazione"])
    per_day: dict[str, int] = {}
    try:
        for h in json.loads((DATA / "storico.json").read_text(encoding="utf-8")):
            if not h.get("video_id"):
                continue
            if h.get("pubblicazione"):
                taken.add(datetime.fromisoformat(h["pubblicazione"]).astimezone(tz).strftime("%Y-%m-%d %H:%M"))
            when_s = h.get("pubblicazione") or h.get("creato")
            if tetto and when_s:
                quando = datetime.fromisoformat(when_s).astimezone(tz)
                if quando.strftime("%H:%M") in fissi:
                    d = quando.strftime("%Y-%m-%d")
                    per_day[d] = per_day.get(d, 0) + 1
    except Exception as e:
        print(f"Storico non leggibile: {e}")
    try:  # video già montati che aspettano il loro orario (pubblicazione diretta)
        from . import uscita
        for x in uscita.taken():
            taken.add(x)
            if x[11:16] in fissi:
                per_day[x[:10]] = per_day.get(x[:10], 0) + 1
    except Exception as e:
        print(f"Video in uscita non leggibili: {e}")
    max_day = int(v.get("video_al_giorno", 3)) if tetto else 10**6
    out = []
    for day in (0, 1):
        for hhmm in v["orari_pubblicazione"]:
            hh, mm = map(int, hhmm.split(":"))
            when = (now + timedelta(days=day)).replace(hour=hh, minute=mm, second=0, microsecond=0)
            if now + timedelta(minutes=20) <= when <= now + timedelta(hours=horizon_hours) \
                    and when.strftime("%Y-%m-%d %H:%M") not in taken \
                    and per_day.get(when.strftime("%Y-%m-%d"), 0) < max_day:
                out.append(when)
                per_day[when.strftime("%Y-%m-%d")] = per_day.get(when.strftime("%Y-%m-%d"), 0) + 1
    # orari una tantum (es. "2026-12-13 22:00"), chiesti da Gio
    for x in v.get("orari_extra", []) or []:
        when = datetime.strptime(x, "%Y-%m-%d %H:%M").replace(tzinfo=tz)
        if now + timedelta(minutes=20) <= when <= now + timedelta(hours=horizon_hours) \
                and x not in taken and when not in out:
            out.append(when)
    return sorted(out)


COPERTINE_ORARIE = [False]  # True per i canali "atlante": copertine rifiutate in coda oraria (impostato da upload)


def upload(cfg: dict, video: Path, script: dict, publish_at: datetime | None, cover: Path | None = None) -> str:
    from .config import tipo
    COPERTINE_ORARIE[0] = tipo(cfg) == "atlante"
    v = cfg["video"]
    tags = list(dict.fromkeys(v["tag_base"] + script.get("tag", [])))[:30]
    status = {
        "privacyStatus": v["privacy"],
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": bool(v.get("contenuto_sintetico", False)),
    }
    if publish_at and v["privacy"] == "public":
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    body = {
        "snippet": {
            "title": script["titolo"][:100],
            "description": script["descrizione"][:4900],
            "tags": tags,
            "categoryId": str(v["categoria_youtube"]),
            "defaultLanguage": cfg["canale"]["lingua"],
            "defaultAudioLanguage": cfg["canale"]["lingua"],
        },
        "status": status,
    }
    yt = build("youtube", "v3", credentials=credentials(), cache_discovery=False)
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True,
                                                        mimetype="video/mp4"))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    cover = cover or video.parent / "copertina.jpg"
    if cover.exists():
        if not set_cover(resp["id"], cover, yt):
            if COPERTINE_ORARIE[0]:  # Mappamondo: coda in data/copertine_da_rifare.json, la riprova "Riprova ogni ora"
                copertina_da_rifare(resp["id"], cover.stem)
            else:
                keep_cover(resp["id"], cover)  # Gio 15/12: la copertina ci deve essere SEMPRE: si riprova dopo
    else:
        print(f"ATTENZIONE: copertina mancante per {resp['id']} ({cover})")
    return resp["id"]


# Copertine che YouTube non ha accettato (15/12: errore 429 "too many thumbnails recently"): restano nel repo e
# ogni partenza di "Pubblica all'orario" e del giornaliero le riprova finché non entrano.
PENDING_COVERS = DATA / "copertine_in_attesa"


def keep_cover(video_id: str, cover: Path) -> None:
    import shutil
    PENDING_COVERS.mkdir(parents=True, exist_ok=True)
    shutil.copy(cover, PENDING_COVERS / f"{video_id}.jpg")
    print(f"Copertina di {video_id} messa da parte: verrà riprovata alla prossima partenza")


def retry_covers() -> int:
    """Rimette le copertine in attesa. Si ferma al primo 429 (limite YouTube: riprova la volta dopo)."""
    files = sorted(PENDING_COVERS.glob("*.jpg")) if PENDING_COVERS.exists() else []
    if not files:
        return 0
    yt = build("youtube", "v3", credentials=credentials(), cache_discovery=False)
    done = 0
    for f in files:
        try:
            yt.thumbnails().set(videoId=f.stem, media_body=MediaFileUpload(str(f), mimetype="image/jpeg")).execute()
            f.unlink()
            done += 1
            print(f"Copertina rimessa: https://youtube.com/shorts/{f.stem}")
        except Exception as e:
            print(f"Copertina di {f.stem} ancora rifiutata: {str(e)[:160]}")
            if "429" in str(e) or "too many" in str(e).lower():
                break
    return done



def copertina_da_rifare(video_id: str, asset: str) -> None:
    """Gio 15/12: se YouTube rifiuta la copertina (es. 429 "troppe copertine"), si riprova ogni ora
    (workflow "Riprova ogni ora") finché non passa. Coda in data/copertine_da_rifare.json."""
    import json
    p = DATA / "copertine_da_rifare.json"
    items = json.loads(p.read_text()) if p.exists() else []
    if not any(i["video_id"] == video_id for i in items):
        items.append({"video_id": video_id, "asset": asset})
        p.write_text(json.dumps(items, ensure_ascii=False, indent=1))
        print(f"Copertina di {video_id} in coda: si riprova ogni ora")


def set_cover(video_id: str, cover: Path, yt=None, wait_s: int = 600) -> bool:
    """Gio 14/12: la copertina messa subito dopo il caricamento veniva ignorata (Studio mostrava un fotogramma).
    YouTube la sovrascrive quando finisce di elaborare il video: quindi aspettiamo la fine dell'elaborazione,
    poi la mettiamo, e la rimettiamo una seconda volta dopo un minuto."""
    import time
    yt = yt or build("youtube", "v3", credentials=credentials(), cache_discovery=False)
    t0 = time.time()
    while time.time() - t0 < wait_s:
        try:
            it = yt.videos().list(part="processingDetails,status", id=video_id).execute().get("items", [])
            st = (it[0].get("processingDetails") or {}).get("processingStatus") if it else None
            up = (it[0].get("status") or {}).get("uploadStatus") if it else None
        except Exception as e:
            print(f"Stato elaborazione non letto: {str(e)[:120]}")
            st = up = None
        print(f"Elaborazione YouTube: {st or '?'} / {up or '?'}")
        if st in ("succeeded", "failed", "terminated") or up == "processed":
            break
        time.sleep(20)
    ok = False
    for attempt in range(2):
        try:
            r = yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(cover), mimetype="image/jpeg")).execute()
            url = ((r.get("items") or [{}])[0].get("maxres") or (r.get("items") or [{}])[0].get("high") or {}).get("url", "")
            print(f"Copertina impostata (tentativo {attempt + 1}) {url}")
            ok = True
        except Exception as e:
            print(f"Copertina non accettata da YouTube: {str(e)[:200]}")
            if "429" in str(e) or "too many" in str(e).lower():
                break  # limite YouTube: inutile insistere, la copertina va in attesa
        if attempt == 0:
            time.sleep(60)
    return ok


if __name__ == "__main__":  # python -m clipping.youtube copertina VIDEO_ID file.jpg
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == "copertina":
        ok = set_cover(sys.argv[2], Path(sys.argv[3]), wait_s=60)
        if not ok:
            keep_cover(sys.argv[2], Path(sys.argv[3]))
        sys.exit(0 if ok else 1)


def video_stats(video_ids: list[str], start: str, end: str) -> list[dict]:
    """Statistiche per video: views, durata media vista, % vista, like, iscritti."""
    if not video_ids:
        return []
    ya = build("youtubeAnalytics", "v2", credentials=credentials(), cache_discovery=False)
    rows = []
    for i in range(0, len(video_ids), 200):
        chunk = video_ids[i:i + 200]
        r = ya.reports().query(
            ids="channel==MINE", startDate=start, endDate=end, dimensions="video",
            metrics="views,averageViewDuration,averageViewPercentage,likes,subscribersGained,shares",
            filters="video==" + ",".join(chunk), maxResults=200,
        ).execute()
        cols = [c["name"] for c in r.get("columnHeaders", [])]
        rows += [dict(zip(cols, row)) for row in r.get("rows", [])]
    return rows

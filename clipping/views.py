"""Views VERE dei video (contatore pubblico di YouTube) -> data/views.json. 0 crediti API, 1 unità di quota.

data/statistiche.json (YouTube Analytics) arriva con 2-3 giorni di ritardo e sottostima molto: per i numeri
di views, i rapporti e la dashboard usare questo file. Uso: python -m clipping.views
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone

from .config import DATA

MAX_STORICO = 120  # letture tenute (3-4 al giorno = ~1 mese)


def _sec(iso: str) -> int:
    m = re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0


def fetch(ids: list[str]) -> dict[str, dict]:
    from googleapiclient.discovery import build
    from .youtube import credentials
    yt = build("youtube", "v3", credentials=credentials(), cache_discovery=False)
    out = {}
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="statistics,contentDetails,snippet,status", id=",".join(ids[i:i + 50])).execute()
        for v in r.get("items", []):
            st = v.get("statistics", {})
            out[v["id"]] = {"views": int(st.get("viewCount", 0)), "like": int(st.get("likeCount", 0)),
                            "commenti": int(st.get("commentCount", 0)),
                            "durata_s": _sec(v.get("contentDetails", {}).get("duration", "")),
                            "titolo": v.get("snippet", {}).get("title"),
                            "uscito": v.get("snippet", {}).get("publishedAt"),
                            "privacy": v.get("status", {}).get("privacyStatus")}
    return out


def update() -> dict:
    hist = json.loads((DATA / "storico.json").read_text(encoding="utf-8")) if (DATA / "storico.json").exists() else []
    ids = list(dict.fromkeys(h["video_id"] for h in hist if h.get("video_id")))
    if not ids:
        print("Nessun video nello storico.")
        return {}
    now = datetime.now(timezone.utc)
    data = fetch(ids)
    rows = []
    for vid, s in data.items():
        try:
            ore = max((now - datetime.fromisoformat(s["uscito"].replace("Z", "+00:00"))).total_seconds() / 3600, 0.1)
        except (TypeError, ValueError):
            ore = None
        rows.append({"id": vid, **s, "ore_online": round(ore, 1) if ore else None,
                     "views_ora": round(s["views"] / ore, 1) if ore else None})
    rows.sort(key=lambda r: r.get("uscito") or "", reverse=True)
    p = DATA / "views.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    storico = (old.get("storico") or []) + [{"il": now.isoformat(timespec="minutes"), "views": {r["id"]: r["views"] for r in rows}}]
    out = {"letto_il": now.isoformat(timespec="minutes"),
           "fonte": "YouTube Data API videos.list (contatore pubblico, aggiornato)",
           "totale_views": sum(r["views"] for r in rows), "video": rows, "storico": storico[-MAX_STORICO:]}
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Views vere: {len(rows)} video, {out['totale_views']} views in tutto.")
    return out


def main() -> int:
    try:
        update()
    except Exception as e:  # mai bloccare pubblicazione o giornaliero per le statistiche
        print(f"Views non lette: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

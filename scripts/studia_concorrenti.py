"""Studio dei canali simili, per il giro di miglioramento (Gio 18/12: "guardare i video degli altri e prendere o
migliorare le cose che loro fanno e io no").

Gira su Actions (workflow "Studia i concorrenti"), 0 crediti e 0 quota YouTube API. Legge SOLO dati pubblici:
risultati di ricerca (titolo, canale, views, durata) e la miniatura pubblica di ogni Short (i.ytimg.com).
Non scarica i video. Le frasi di ricerca sono in canali.json del motore, campo "studio" del canale.

Risultato in <CANALE_DIR>/data/studio/: shorts.json (gli Short più visti trovati, con views e durata),
canali.json (i canali che tornano più spesso, con i loro Short) e miniature/<id>.jpg dei più visti.
Uso: CANALE_DIR=<repo canale> python scripts/studia_concorrenti.py <nome canale>
"""
import collections
import json
import os
import pathlib
import subprocess
import sys
import urllib.request

MOTORE = pathlib.Path(__file__).resolve().parents[1]
MAX_DURATA = 90        # secondi: solo Short
PER_RICERCA = 30
MINIATURE = 30         # quante miniature scaricare (le più viste)


def yt_flat(url: str, timeout: int = 180) -> dict | None:
    try:
        r = subprocess.run(["yt-dlp", "-J", "--flat-playlist", "--no-warnings", url],
                           capture_output=True, text=True, timeout=timeout)
    except Exception as e:  # noqa: BLE001
        print("ERR", url, e)
        return None
    if r.returncode:
        print("ERR", url, r.stderr[-200:])
        return None
    return json.loads(r.stdout)


def main() -> int:
    nome = sys.argv[1]
    canale = next(c for c in json.load(open(MOTORE / "canali.json")) if c["nome"] == nome)
    studio = canale.get("studio") or {}
    ricerche = studio.get("ricerche") or []
    if not ricerche:
        print(f"{nome}: nessuna frase di ricerca in canali.json (campo studio.ricerche), salto.")
        return 0
    out = pathlib.Path(os.environ.get("CANALE_DIR", ".")) / "data" / "studio"
    (out / "miniature").mkdir(parents=True, exist_ok=True)
    for f in (out / "miniature").glob("*.jpg"):
        f.unlink()

    trovati: dict[str, dict] = {}
    for q in ricerche:
        d = yt_flat(f"ytsearch{PER_RICERCA}:{q}") or {}
        for e in d.get("entries") or []:
            if not e or not e.get("id"):
                continue
            dur = e.get("duration") or 0
            if dur and dur > MAX_DURATA:
                continue
            trovati.setdefault(e["id"], {
                "id": e["id"], "titolo": e.get("title"), "canale": e.get("channel") or e.get("uploader"),
                "canale_url": e.get("channel_url"), "views": e.get("view_count"), "durata_s": dur or None,
                "ricerca": q, "link": f"https://www.youtube.com/shorts/{e['id']}"})
        print("ricerca", q, len(trovati))

    # i nostri video (data/storico.json del canale) non sono concorrenti: tolgo il nostro canale
    st = pathlib.Path(os.environ.get("CANALE_DIR", ".")) / "data" / "storico.json"
    nostri_id = {h.get("video_id") for h in (json.load(open(st)) if st.exists() else []) if h.get("video_id")}
    noi = {v["canale_url"] for v in trovati.values() if v["id"] in nostri_id and v["canale_url"]}
    shorts = sorted((v for v in trovati.values() if v["id"] not in nostri_id and v["canale_url"] not in noi),
                    key=lambda v: -(v["views"] or 0))
    for v in shorts[:MINIATURE]:
        for nome_img in ("oar2.jpg", "hq720.jpg", "hqdefault.jpg"):
            try:
                with urllib.request.urlopen(f"https://i.ytimg.com/vi/{v['id']}/{nome_img}", timeout=20) as r:
                    (out / "miniature" / f"{v['id']}.jpg").write_bytes(r.read())
                v["miniatura"] = f"miniature/{v['id']}.jpg"
                break
            except Exception:  # noqa: BLE001
                continue

    per_canale = collections.defaultdict(list)
    for v in shorts:
        if v["canale_url"]:
            per_canale[v["canale_url"]].append(v)
    canali = sorted(({"canale": vs[0]["canale"], "url": url, "short_trovati": len(vs),
                      "views_totali": sum(x["views"] or 0 for x in vs),
                      "migliori": [{k: x[k] for k in ("titolo", "views", "durata_s", "link")} for x in vs[:5]]}
                     for url, vs in per_canale.items()), key=lambda c: -c["views_totali"])

    from datetime import date
    json.dump({"letto_il": date.today().isoformat(), "fonte": "ricerca pubblica YouTube (yt-dlp, solo elenco)",
               "ricerche": ricerche, "shorts": shorts[:150]},
              open(out / "shorts.json", "w"), ensure_ascii=False, indent=1)
    json.dump(canali[:40], open(out / "canali.json", "w"), ensure_ascii=False, indent=1)
    print(f"{nome}: {len(shorts)} Short trovati, {sum(1 for v in shorts if v.get('miniatura'))} miniature, "
          f"{len(canali)} canali")
    return 0


if __name__ == "__main__":
    sys.exit(main())

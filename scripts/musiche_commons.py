"""Aggiunge musiche di sottofondo GRATIS e libere (pubblico dominio / CC0) da Wikimedia Commons:
registrazioni di musica classica (perfette per i video di storia). Gira su Actions (workflow "Aggiungi musiche").
Tiene solo i primi 3 minuti, in mp3 128k, e scrive i crediti in music/CREDITI.md."""
import json, pathlib, re, subprocess, sys, tempfile
import requests

UA = {"User-Agent": "clipping-shorts-bot/1.0 (https://deploygio.github.io/clipping-info/; educational history shorts) python-requests"}
API = "https://commons.wikimedia.org/w/api.php"
MUSIC = pathlib.Path("music")
OK = ("public domain", "cc0", "pd")

CERCA = [
    "Gymnopedie No 1 Satie", "Clair de lune Debussy", "Moonlight Sonata first movement",
    "Chopin Nocturne op 9 no 2", "Air on the G String Bach", "Grieg Morning Mood",
    "In the Hall of the Mountain King", "Vivaldi Winter Largo", "Saint-Saens Danse macabre",
    "Erik Satie Gnossienne 1", "Albinoni Adagio", "Pachelbel Canon", "Handel Sarabande",
    "Beethoven Symphony 7 Allegretto", "Mussorgsky Night on Bald Mountain", "Tchaikovsky Swan Lake theme",
]

def api(**p):
    p.update(format="json")
    return requests.get(API, params=p, headers=UA, timeout=30).json()

def main(maxn=12):
    MUSIC.mkdir(exist_ok=True)
    cred = MUSIC / "CREDITI.md"
    lines = cred.read_text(encoding="utf-8").splitlines() if cred.exists() else ["# Crediti musiche (Wikimedia Commons, pubblico dominio / CC0)", ""]
    added = 0
    for q in CERCA:
        if added >= maxn:
            break
        r = api(action="query", generator="search", gsrsearch=f"{q} filetype:audio", gsrnamespace=6, gsrlimit=8,
                prop="imageinfo", iiprop="url|extmetadata|mediatype|size")
        pages = sorted((r.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        for p in pages:
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata", {})
            lic = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", "")).strip()
            title = p["title"].removeprefix("File:")
            if not any(k in lic.lower() for k in OK) or "cc-by" in lic.lower():
                continue
            if not re.search(r"\.(ogg|oga|flac|mp3|wav|opus)$", title, re.I):
                continue
            name = re.sub(r"[^A-Za-z0-9]+", "-", q).strip("-") + ".mp3"
            dst = MUSIC / name
            if dst.exists():
                break
            with tempfile.TemporaryDirectory() as d:
                src = pathlib.Path(d) / ("in" + pathlib.Path(title).suffix)
                src.write_bytes(requests.get(ii["url"], headers=UA, timeout=120).content)
                dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                           capture_output=True, text=True).stdout.strip() or 0)
                if dur < 60:
                    print("troppo corta", title, dur); continue
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-t", "180", "-ac", "2", "-ar", "44100",
                                "-af", "loudnorm=I=-20:TP=-2,afade=t=out:st=176:d=4", "-b:a", "128k", str(dst)], check=True)
            artist = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()[:120]
            lines.append(f"- {name}: \"{title}\" — {artist} — {lic} — https://commons.wikimedia.org/wiki/File:{title.replace(' ', '_')}")
            print("aggiunta", name, "<-", title, lic)
            added += 1
            break
        else:
            print("niente di libero per", q)
    cred.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Aggiunte:", added)

main(int(sys.argv[1]) if len(sys.argv) > 1 else 12)

"""Ricerca sui canali di mappe/geografia che vanno virali (Gio 15/12: "perché i nostri video non acchiappano?").
Gira su Actions (workflow "Ricerca concorrenti") con yt-dlp, senza consumare la quota YouTube API (serve agli upload).
Fasi: 1) cerca Shorts per tante frasi in 5 lingue  2) raggruppa per canale, prende i canali più forti e la lista dei
loro Shorts con visualizzazioni  3) per i video più virali scarica il video in bassa qualità, sottotitoli automatici e
fotogrammi (primi 3 s a 4 fps + 1 fps per tutto il video). Risultati in data/ricerca/."""
import json, os, subprocess, sys, collections, re, pathlib

OUT = pathlib.Path("data/ricerca"); OUT.mkdir(parents=True, exist_ok=True)
QUERIES = [
    "ogni paese #shorts", "paesi del mondo curiosità #shorts", "mappa del mondo #shorts", "quiz geografia #shorts",
    "indovina il paese #shorts", "geografia curiosità shorts", "cosa si mangia nel mondo shorts", "ogni regione d'italia shorts",
    "every country #shorts", "map of every country #shorts", "geography facts #shorts", "guess the country #shorts",
    "countries ranked #shorts", "mapping #shorts", "what every country is famous for #shorts", "country comparison map shorts",
    "chaque pays #shorts", "carte du monde #shorts", "géographie #shorts", "le cartographe",
    "cada país #shorts", "mapa del mundo curiosidades #shorts", "jedes land #shorts", "every country food #shorts",
    "national animal of every country", "christmas around the world map shorts", "worst country map shorts", "flag map animation shorts",
]
OURS = ["IQ05Xu4TDJE", "0ejUTXsA-vQ", "CndpQLLcRQ8", "2Wg752SoakA", "OoWzAu5z8Ts", "i2axzNuK0fE", "-nzdip5-Deg"]
FORCED_CHANNELS = ["https://www.youtube.com/@LeCartographe_Fr"]


def ytjson(args, timeout=240):
    try:
        r = subprocess.run(["yt-dlp", "-J", "--flat-playlist", "--no-warnings", "--extractor-args", "youtubetab:approximate_date"] + args,
                           capture_output=True, text=True, timeout=timeout)
        if r.returncode:
            print("ERR", args[-1], r.stderr[-300:]); return None
        return json.loads(r.stdout)
    except Exception as e:
        print("ERR", args[-1], e); return None


def phase1():
    found = {}
    for q in QUERIES:
        d = ytjson([f"ytsearch40:{q}"])
        n = 0
        for e in (d or {}).get("entries", []) or []:
            if not e or not e.get("id"): continue
            dur = e.get("duration") or 0
            if dur and dur > 90: continue
            found.setdefault(e["id"], {"id": e["id"], "titolo": e.get("title"), "canale": e.get("channel") or e.get("uploader"),
                                       "channel_id": e.get("channel_id"), "channel_url": e.get("channel_url"),
                                       "views": e.get("view_count"), "durata": dur, "query": q}); n += 1
        print("query", q, n)
    json.dump(list(found.values()), open(OUT / "ricerca_shorts.json", "w"), ensure_ascii=False, indent=1)
    return found


def phase2(found):
    by = collections.defaultdict(list)
    for v in found.values():
        if v.get("channel_url"): by[v["channel_url"]].append(v)
    score = sorted(by, key=lambda c: -sum((x["views"] or 0) for x in by[c]))
    chans = FORCED_CHANNELS + [c for c in score if c not in FORCED_CHANNELS][:24]
    res = []
    for c in chans:
        d = ytjson([c.rstrip("/") + "/shorts", "--playlist-items", "1:80"])
        if not d: continue
        shorts = [{"id": e.get("id"), "titolo": e.get("title"), "views": e.get("view_count")} for e in d.get("entries") or [] if e]
        info = ytjson([c.rstrip("/") + "/about", "--playlist-items", "0"], timeout=90) or {}
        vs = [s["views"] for s in shorts if s["views"]]
        res.append({"canale": d.get("channel") or d.get("uploader") or d.get("title"), "url": c,
                    "iscritti": info.get("channel_follower_count") or d.get("channel_follower_count"),
                    "descrizione": (info.get("description") or d.get("description") or "")[:300],
                    "n_shorts_letti": len(shorts), "mediana_views": sorted(vs)[len(vs)//2] if vs else None,
                    "max_views": max(vs) if vs else None, "shorts": shorts})
        print("canale", res[-1]["canale"], res[-1]["iscritti"], len(shorts), res[-1]["mediana_views"])
    json.dump(res, open(OUT / "canali.json", "w"), ensure_ascii=False, indent=1)
    return res


def grab(vid, tag):
    d = OUT / "video" / f"{tag}-{vid}"; d.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "b[height<=640]/bv*[height<=640]+ba/b", "--write-info-json",
                        "--write-auto-subs", "--write-subs", "--sub-langs", "it.*,en.*,fr.*,es.*,de.*", "--convert-subs", "srt",
                        "-o", str(d / "v.%(ext)s"), f"https://www.youtube.com/shorts/{vid}"], capture_output=True, text=True, timeout=300)
    if r.returncode: print("download KO", vid, r.stderr[-300:])
    f = next((p for p in d.glob("v.*") if p.suffix in (".mp4", ".webm", ".mkv")), None)
    if f:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "3", "-i", str(f), "-vf", "fps=4,scale=200:-1,tile=6x2", "-frames:v", "1",
                        "-q:v", "4", str(d / "aggancio_3s.jpg")])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "fps=1,scale=160:-1,tile=10x7", "-frames:v", "1",
                        "-q:v", "5", str(d / "tutto_1fps.jpg")])
        f.unlink()
    ij = d / "v.info.json"
    if ij.exists():
        i = json.load(open(ij))
        keep = {k: i.get(k) for k in ("id", "title", "description", "tags", "channel", "channel_follower_count", "view_count",
                                      "like_count", "comment_count", "duration", "upload_date")}
        json.dump(keep, open(d / "info.json", "w"), ensure_ascii=False, indent=1); ij.unlink()
    return bool(f)


def phase3(chans):
    picks = []
    for c in sorted(chans, key=lambda c: -(c["max_views"] or 0))[:14]:
        top = sorted([s for s in c["shorts"] if s["views"]], key=lambda s: -s["views"])[:2]
        picks += [s["id"] for s in top]
    ok = 0
    for vid in picks[:24]:
        ok += grab(vid, "virale")
    for vid in OURS:
        grab(vid, "nostro")
    print("scaricati", ok, "di", len(picks[:24]))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if mode.startswith("id:"):
        for vid in mode[3:].split(","): grab(vid.strip(), "scelto")
        sys.exit()
    f = phase1(); ch = phase2(f); phase3(ch)

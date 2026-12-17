"""Musiche ENERGICHE e moderne per Il Mappamondo (Gio 15/12: "aggiungi musiche adatte per questi video").
Gira su Actions (workflow "Aggiungi musiche", tipo "energiche"). Zero spesa e zero rischi di copyright:
solo brani CC0 / pubblico dominio da Internet Archive e Wikimedia Commons (niente CC-BY, niente NC).
Tiene solo i brani con ritmo veloce (>= 108 BPM, misurato con librosa) e abbastanza "pieni" (energia costante),
li taglia a 90 secondi dal punto più energico, li normalizza e li salva come music/Energica-*.mp3.
I crediti vanno in music/CREDITI.md."""
import itertools, pathlib, re, subprocess, sys, tempfile
import numpy as np
import requests

UA = {"User-Agent": "mappamondo-shorts-bot/1.0 (https://deploygio.github.io/Mappamondo-info/; educational geography shorts) python-requests"}
MUSIC = pathlib.Path("music")
CRED = MUSIC / "CREDITI.md"

IA_QUERIES = [
    'licenseurl:*zero* AND mediatype:audio AND subject:(upbeat OR energetic OR happy)',
    'licenseurl:*zero* AND mediatype:audio AND subject:(electronic OR electro OR edm OR synthwave)',
    'licenseurl:*zero* AND mediatype:audio AND subject:(funk OR "hip hop" OR beat OR instrumental)',
    'licenseurl:*zero* AND mediatype:audio AND subject:(chiptune OR "game music" OR "8-bit")',
    'licenseurl:*zero* AND mediatype:audio AND subject:(pop OR dance OR rock) AND subject:instrumental',
]
COMMONS_QUERIES = ["upbeat music cc0", "electronic music instrumental", "funk instrumental", "chiptune", "dance music instrumental"]
BAD_WORDS = re.compile(r"(vocal|voice|sing|song|lyrics|podcast|speech|interview|radio show|audiobook|ambient|sleep|meditation|oldies|beach music|memory music|hits|greatest|cover|karaoke|daddy_g|weiland|ghostbust|birthday|remix|album)", re.I)


def _secs(v) -> float:
    """archive.org scrive la durata come "329.5" oppure "05:29"."""
    try:
        parts = [float(x) for x in str(v or 0).split(":")]
    except ValueError:
        return 0.0
    t = 0.0
    for x in parts:
        t = t * 60 + x
    return t


def ia_candidates():
    for q in IA_QUERIES:
        try:
            r = requests.get("https://archive.org/advancedsearch.php", headers=UA, timeout=30, params={
                "q": q, "fl[]": ["identifier", "title", "creator", "licenseurl"], "rows": 40, "output": "json", "sort[]": "downloads desc"}).json()
        except Exception as e:
            print("archive.org:", e); continue
        print("archive.org", r.get("response", {}).get("numFound"), "risultati per", q[:60])
        for d in r.get("response", {}).get("docs", []):
            ident = d["identifier"]
            try:
                files = requests.get(f"https://archive.org/metadata/{ident}/files", headers=UA, timeout=30).json().get("result", [])
            except Exception:
                continue
            mp3 = [f for f in files if f.get("name", "").lower().endswith(".mp3") and 60 < _secs(f.get("length")) < 420]
            for f in mp3[:3]:
                title = f.get("title") or f["name"]
                yield {"url": f"https://archive.org/download/{ident}/{requests.utils.quote(f['name'])}",
                       "title": f"{d.get('title', ident)} - {title}", "artist": str(d.get("creator", ""))[:100],
                       "lic": "CC0", "page": f"https://archive.org/details/{ident}"}


def commons_candidates():
    for q in COMMONS_QUERIES:
        try:
            r = requests.get("https://commons.wikimedia.org/w/api.php", headers=UA, timeout=30, params={
                "action": "query", "generator": "search", "gsrsearch": f"{q} filetype:audio", "gsrnamespace": 6, "gsrlimit": 15,
                "prop": "imageinfo", "iiprop": "url|extmetadata", "format": "json"}).json()
        except Exception as e:
            print("commons:", e); continue
        for p in (r.get("query") or {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata", {})
            lic = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", "")).strip()
            if not (("cc0" in lic.lower()) or ("public domain" in lic.lower())):
                continue
            t = p["title"].removeprefix("File:")
            yield {"url": ii.get("url", ""), "title": t, "lic": lic, "page": f"https://commons.wikimedia.org/wiki/File:{t.replace(' ', '_')}",
                   "artist": re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()[:100]}


def analyse(path: pathlib.Path):
    import librosa
    y, sr = librosa.load(str(path), sr=22050, mono=True, duration=240)
    if len(y) < sr * 60:
        return None
    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0])
    rms = librosa.feature.rms(y=y)[0]
    # finestra di 90 s più energica
    hop = 512 / sr
    win = int(90 / hop)
    if len(rms) <= win:
        start, seg = 0.0, rms
    else:
        c = np.convolve(rms, np.ones(win), "valid")
        k = int(np.argmax(c)); start, seg = k * hop, rms[k:k + win]
    steady = float(np.percentile(seg, 20) / (np.percentile(seg, 80) + 1e-9))  # 1 = sempre pieno, 0 = pause lunghe
    return tempo, steady, start, float(np.mean(seg))


def main(maxn: int = 8):
    MUSIC.mkdir(exist_ok=True)
    lines = CRED.read_text(encoding="utf-8").splitlines() if CRED.exists() else ["# Crediti musiche", ""]
    seen, old = set(), "\n".join(lines)
    added, n = 0, len(list(MUSIC.glob("Energica-*.mp3")))
    for c in itertools.chain(ia_candidates(), commons_candidates()):
        if added >= maxn:
            break
        if not c["url"] or c["url"] in seen or c["page"] in old or BAD_WORDS.search(c["title"]):
            continue
        seen.add(c["url"])
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d) / ("in" + (pathlib.Path(c["url"].split("?")[0]).suffix or ".mp3"))
            try:
                resp = requests.get(c["url"], headers=UA, timeout=120)
                if resp.status_code != 200 or len(resp.content) < 100_000:
                    print("salto", c["title"], "HTTP", resp.status_code, len(resp.content)); continue
                src.write_bytes(resp.content)
                wav = pathlib.Path(d) / "a.wav"  # librosa non legge opus/ogg ovunque: prima si converte
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-t", "300", "-ac", "1", "-ar", "22050", str(wav)], check=True)
                a = analyse(wav)
            except Exception as e:
                print("salto", c["title"], e); continue
            if not a:
                continue
            tempo, steady, start, loud = a
            ok = 108 <= tempo <= 180 and steady > 0.45 and loud > 0.03
            print(f"{'OK ' if ok else 'no '} {tempo:5.0f} BPM  pieno {steady:.2f}  vol {loud:.3f}  {c['title'][:80]}")
            if not ok:
                continue
            n += 1
            slug = re.sub(r"[^A-Za-z0-9]+", "-", c["title"])[:40].strip("-")
            name = f"Energica-{n:02d}-{int(round(tempo))}bpm-{slug}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.1f}", "-i", str(src), "-t", "90", "-ac", "2", "-ar", "44100",
                            "-af", "afade=t=in:d=0.3,loudnorm=I=-18:TP=-2,afade=t=out:st=87:d=3", "-b:a", "160k", str(MUSIC / name)], check=True)
        lines.append(f"- {name}: \"{c['title']}\" — {c['artist']} — {c['lic']} — {c['page']}")
        added += 1
    CRED.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Aggiunte:", added)


main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)

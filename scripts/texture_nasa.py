"""Globo più bello (Gio 15/12 "le mappe sembrano fatte male"): texture vera NASA Blue Marble (pubblico dominio,
NASA Visible Earth, "Blue Marble: Next Generation" con batimetria) al posto del rilievo Natural Earth in Mercatore
(che era sfocato da vicino e aveva aloni ai poli). Gira su Actions (workflow "Texture globo"): scarica, ridimensiona
a 8192x4096, ritocca colori e salva video/public/globe.jpg."""
import io, sys
from pathlib import Path
import requests
from PIL import Image, ImageEnhance

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent.parent / "video" / "public" / "globe.jpg"
URLS = [
    "https://eoimages.gsfc.nasa.gov/images/imagerecords/73000/73909/world.topo.bathy.200412.3x21600x10800.jpg",
    "https://eoimages.gsfc.nasa.gov/images/imagerecords/73000/73909/world.topo.bathy.200412.3x5400x2700.jpg",
    "https://eoimages.gsfc.nasa.gov/images/imagerecords/74000/74218/world.200412.3x5400x2700.jpg",
]
W = int(sys.argv[1]) if len(sys.argv) > 1 else 8192
def commons_urls():
    """Le stesse immagini NASA (pubblico dominio) copiate su Wikimedia Commons."""
    api = "https://commons.wikimedia.org/w/api.php"
    ua = {"User-Agent": "mappamondo-shorts-bot/1.0 (https://deploygio.github.io/Mappamondo-info/) python-requests"}
    titles = ["File:Whole world - land and oceans 12000.jpg", "File:Whole world - land and oceans.jpg"]
    for q in ["Blue Marble Next Generation topography bathymetry", "Whole world land and oceans NASA", "Blue Marble 2004 world"]:
        try:
            r = requests.get(api, headers=ua, timeout=30, params={"action": "query", "list": "search", "srsearch": q,
                             "srnamespace": 6, "srlimit": 10, "format": "json"}).json()
            titles += [x["title"] for x in r.get("query", {}).get("search", [])]
        except Exception as e:
            print("ricerca", e)
    seen = set()
    for t in titles:
        if t in seen:
            continue
        seen.add(t)
        try:
            r = requests.get(api, headers=ua, timeout=30, params={"action": "query", "titles": t, "prop": "imageinfo",
                             "iiprop": "url|size|mime", "format": "json"}).json()
            ii = next(iter(r["query"]["pages"].values())).get("imageinfo", [{}])[0]
        except Exception:
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        print("candidato", t, w, h)
        if w >= 5000 and abs(w - 2 * h) < 4 and ii.get("mime") == "image/jpeg":
            yield ii["url"]


import itertools
for u in itertools.chain(URLS, commons_urls()):
    try:
        r = requests.get(u, timeout=(10, 300), headers={"User-Agent": "mappamondo-shorts-bot/1.0 (https://deploygio.github.io/Mappamondo-info/) python-requests"})
        print(u, r.status_code, len(r.content))
        if r.status_code != 200 or len(r.content) < 1_000_000:
            continue
        im = Image.open(io.BytesIO(r.content)).convert("RGB")
        break
    except Exception as e:
        print("errore", u, e)
else:
    sys.exit("nessuna texture NASA scaricata")
print("originale", im.size)
im = im.resize((W, W // 2), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.18)      # colori un po' più vivi (sui telefoni la NASA è spenta)
im = ImageEnhance.Contrast(im).enhance(1.13)
im = ImageEnhance.Brightness(im).enhance(0.97)
im.save(OUT, quality=90, optimize=True)
print("salvata", OUT, im.size, OUT.stat().st_size // 1024, "KB")

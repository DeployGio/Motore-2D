"""Visual animati fatti col codice (gratis): mappe, orologi, titoli e immagini d'epoca
da Wikimedia Commons con movimento lento stile documentario.

Ogni funzione crea un mp4 1080x1920 della durata richiesta. Le scene del copione possono
avere un campo "visual", ad esempio:
  {"tipo": "mappa", "lon": 39.2, "lat": -6.16, "etichetta": "ZANZIBAR"}
  {"tipo": "orologio", "da": "09:00", "a": "09:40", "titolo": "38 MINUTI"}
  {"tipo": "titolo", "righe": ["AGOSTO", "1896"], "sotto": "Africa orientale"}
  {"tipo": "dipinto", "cerca": "Bombardment of Zanzibar 1896", "didascalia": "..."}
"""
from __future__ import annotations

import io
import json
import math
import re
import random
import subprocess
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from .config import DATA, FONTS

W, H, FPS = 1080, 1920, 30
UA = {"User-Agent": "clipping-shorts-bot/1.0 (https://deploygio.github.io/clipping-info/; educational history shorts) python-requests"}


_WM_WAITED = [0.0]  # secondi già passati ad aspettare Wikimedia in questo video


def _wm_get(url: str, **kw):
    """GET verso Wikimedia con pausa e pochi nuovi tentativi sugli errori 429 (troppe richieste).
    Al massimo ~90 s di attesa per video: oltre, si rinuncia e si usa la riserva (il video non deve bloccarsi)."""
    import time
    for attempt in range(3):
        time.sleep(0.4)
        r = requests.get(url, headers=UA, **kw)
        if r.status_code != 429:
            r.raise_for_status()
            return r
        wait = min(float(r.headers.get("Retry-After") or 0) or 3 * (attempt + 1), 10)
        if _WM_WAITED[0] + wait > 90:
            break
        _WM_WAITED[0] += wait
        print(f"Wikimedia chiede di rallentare: aspetto {wait:.0f} s")
        time.sleep(wait)
    r.raise_for_status()
    return r
INK = (245, 233, 210)
GOLD = (232, 178, 74)
RED = (214, 58, 46)
SEA = (14, 27, 42)
LAND = (196, 164, 108)
LAND_EDGE = (120, 92, 52)
BG = (24, 20, 17)

# Temi di colore: ogni video ne usa uno diverso, così il canale non sembra sempre uguale.
THEMES = {
    "pergamena": dict(INK=(245, 233, 210), GOLD=(232, 178, 74), RED=(214, 58, 46), SEA=(14, 27, 42),
                      LAND=(196, 164, 108), LAND_EDGE=(120, 92, 52), BG=(24, 20, 17)),
    "notte_blu": dict(INK=(232, 238, 248), GOLD=(110, 190, 255), RED=(255, 90, 80), SEA=(8, 14, 30),
                      LAND=(52, 74, 110), LAND_EDGE=(120, 150, 200), BG=(10, 16, 30)),
    "imperiale": dict(INK=(250, 240, 228), GOLD=(222, 60, 52), RED=(255, 200, 70), SEA=(30, 12, 14),
                      LAND=(150, 60, 50), LAND_EDGE=(230, 160, 90), BG=(26, 10, 10)),
    "giada": dict(INK=(236, 244, 236), GOLD=(120, 214, 160), RED=(240, 110, 80), SEA=(10, 26, 24),
                  LAND=(70, 120, 100), LAND_EDGE=(160, 220, 180), BG=(12, 24, 22)),
    "inchiostro": dict(INK=(30, 26, 22), GOLD=(170, 40, 30), RED=(170, 40, 30), SEA=(230, 220, 196),
                       LAND=(120, 104, 80), LAND_EDGE=(40, 30, 20), BG=(236, 226, 202)),
}
CURRENT_THEME = "pergamena"


def set_theme(name: str | None = None, seed: int | None = None) -> str:
    """Sceglie un tema (a caso se non indicato) e aggiorna i colori usati dalle animazioni."""
    global CURRENT_THEME
    name = name if name in THEMES else random.Random(seed).choice(sorted(THEMES))
    globals().update(THEMES[name])
    CURRENT_THEME = name
    return name


def _font(size: int) -> ImageFont.FreeTypeFont:
    f = list(FONTS.glob("*.ttf"))
    return ImageFont.truetype(str(f[0]), size) if f else ImageFont.load_default()


def _ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class _Writer:
    """Riceve fotogrammi PIL e li passa a ffmpeg."""

    def __init__(self, path: Path):
        self.p = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)

    def add(self, img: Image.Image) -> None:
        self.p.stdin.write(img.convert("RGB").tobytes())

    def close(self) -> None:
        self.p.stdin.close()
        if self.p.wait() != 0:
            raise RuntimeError("ffmpeg non è riuscito a creare l'animazione")


def _grain_bg(seed: int = 0) -> Image.Image:
    """Sfondo scuro con vignetta e grana, stile documentario."""
    rnd = random.Random(seed)
    base = Image.new("RGB", (W // 4, H // 4), BG)
    d = ImageDraw.Draw(base)
    for _ in range(900):
        x, y = rnd.randrange(W // 4), rnd.randrange(H // 4)
        c = rnd.randrange(-10, 14)
        d.point((x, y), tuple(max(0, min(255, v + c)) for v in BG))
    base = base.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    return _vignette(base)


def _vignette(img: Image.Image, strength: float = 0.75) -> Image.Image:
    mask = Image.new("L", (W // 8, H // 8), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((-W // 16, -H // 32, W // 8 + W // 16, H // 8 + H // 32), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BICUBIC)
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(img, Image.blend(img, dark, strength), mask)


def _text_center(d: ImageDraw.ImageDraw, y: int, text: str, font, fill, alpha: float = 1.0,
                 stroke: int = 0) -> None:
    bbox = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    x = (W - (bbox[2] - bbox[0])) // 2
    col = tuple(int(c * alpha) for c in fill)
    d.text((x, y), text, font=font, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))


# ------------------------------------------------------------------ titolo

def title(path: Path, dur: float, righe: list[str], sotto: str = "", seed: int = 0) -> Path:
    bg = _grain_bg(seed)
    big = _font(150 if max(len(r) for r in righe) <= 9 else 110)
    small = _font(52)
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        t = f / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img)
        y0 = 520 - 90 * (len(righe) - 1)
        for i, r in enumerate(righe):
            a = _ease((t - 0.25 * i) / 0.5)
            dy = int(40 * (1 - a))
            _text_center(d, y0 + i * 180 + dy, r, big, GOLD if i == len(righe) - 1 else INK, a)
        if sotto:
            a = _ease((t - 0.25 * len(righe)) / 0.5)
            _text_center(d, y0 + len(righe) * 180 + 30, sotto, small, INK, a * 0.85)
            lw = int(260 * a)
            d.line((W // 2 - lw, y0 + len(righe) * 180 + 5, W // 2 + lw, y0 + len(righe) * 180 + 5),
                   fill=GOLD, width=4)
        w.add(img)
    w.close()
    return path


# ------------------------------------------------------------------ orologio

def clock(path: Path, dur: float, da: str = "09:00", a: str = "09:40", titolo: str = "") -> Path:
    h0, m0 = map(int, da.split(":"))
    h1, m1 = map(int, a.split(":"))
    start, end = h0 * 60 + m0, h1 * 60 + m1
    bg = _grain_bg(3)
    digital = _font(140)
    tfont = _font(88)
    cx, cy, R = W // 2, 800, 300
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        p = _ease(f / max(n * 0.8, 1))
        mins = start + (end - start) * p
        img = bg.copy()
        d = ImageDraw.Draw(img)
        if titolo:
            _text_center(d, 120, titolo, tfont, GOLD, _ease(f / 12))
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(236, 224, 196), outline=GOLD, width=14)
        # spicchio rosso del tempo trascorso
        a0 = (start % 60) * 6 - 90
        a1 = (mins % 60) * 6 - 90 + (360 if mins - start >= 60 else 0)
        if mins > start:
            d.pieslice((cx - R + 20, cy - R + 20, cx + R - 20, cy + R - 20), a0, a1 if a1 > a0 else a1 + 360,
                       fill=(226, 120, 100))
        for k in range(60):
            ang = math.radians(k * 6 - 90)
            r1 = R - (48 if k % 5 == 0 else 28)
            d.line((cx + r1 * math.cos(ang), cy + r1 * math.sin(ang),
                    cx + (R - 16) * math.cos(ang), cy + (R - 16) * math.sin(ang)),
                   fill=(40, 30, 22), width=8 if k % 5 == 0 else 3)
        hh = math.radians(((mins / 60) % 12) * 30 - 90)
        mm = math.radians((mins % 60) * 6 - 90)
        d.line((cx, cy, cx + R * 0.5 * math.cos(hh), cy + R * 0.5 * math.sin(hh)), fill=(30, 22, 16), width=22)
        d.line((cx, cy, cx + R * 0.8 * math.cos(mm), cy + R * 0.8 * math.sin(mm)), fill=(30, 22, 16), width=12)
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=RED)
        hm = int(round(mins))
        _text_center(d, cy - R - 190, f"{hm // 60:02d}:{hm % 60:02d}", digital, INK, stroke=4)
        w.add(img)
    w.close()
    return path


# ------------------------------------------------------------------ mappa

_LAND_CACHE = DATA.parent / ".cache" / "ne_50m_land.geojson"
_LAND_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
             "ne_50m_land.geojson")


def _land() -> list[list[tuple[float, float]]]:
    if not _LAND_CACHE.exists():
        _LAND_CACHE.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(_LAND_URL, timeout=120)
        r.raise_for_status()
        _LAND_CACHE.write_bytes(r.content)
    gj = json.loads(_LAND_CACHE.read_text())
    rings = []
    for feat in gj["features"]:
        g = feat["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            rings.append([tuple(p) for p in poly[0]])
    return rings


def map_zoom(path: Path, dur: float, lon: float, lat: float, etichetta: str,
             span_start: float = 70.0, span_end: float = 4.0) -> Path:
    """Zoom dalla regione al punto, con cerchio pulsante ed etichetta."""
    rings = _land()
    w = _Writer(path)
    n = int(dur * FPS)
    lab = _font(86)
    cy_screen = 760  # il punto sta nella metà alta (sotto ci sono i sottotitoli)
    k_lat = 1 / math.cos(math.radians(lat))
    for f in range(n):
        p = _ease(f / max(n * 0.75, 1))
        span = span_start * (span_end / span_start) ** p  # gradi di longitudine visibili
        scale = W / span
        img = Image.new("RGB", (W, H), SEA)
        d = ImageDraw.Draw(img)
        lon_min, lon_max = lon - span / 2, lon + span / 2
        lat_span = H / scale / k_lat
        lat_top = lat + (cy_screen / H) * lat_span
        lat_bot = lat_top - lat_span
        for ring in rings:
            xs = [q[0] for q in ring]
            ys = [q[1] for q in ring]
            if max(xs) < lon_min or min(xs) > lon_max or max(ys) < lat_bot or min(ys) > lat_top:
                continue
            pts = [((x - lon) * scale + W / 2, cy_screen - (y - lat) * scale * k_lat) for x, y in ring]
            d.polygon(pts, fill=LAND, outline=LAND_EDGE)
        # griglia leggera
        img = _vignette(img, 0.6)
        d = ImageDraw.Draw(img)
        t = f / FPS
        a = _ease((f - n * 0.55) / (FPS * 0.6))
        if a > 0:
            puls = 26 + 18 * (0.5 + 0.5 * math.sin(t * 6))
            d.ellipse((W / 2 - puls - 18, cy_screen - puls - 18, W / 2 + puls + 18, cy_screen + puls + 18),
                      outline=RED, width=6)
            d.ellipse((W / 2 - 16, cy_screen - 16, W / 2 + 16, cy_screen + 16), fill=RED)
            _text_center(d, cy_screen - 220, etichetta, lab, INK, a, stroke=5)
        w.add(img)
    w.close()
    return path


# ------------------------------------------------------------------ dipinti / foto d'epoca

def _year(meta: dict) -> int | None:
    import re
    raw = (meta.get("DateTimeOriginal", {}) or {}).get("value", "")
    m = re.search(r"\b(1[0-9]{3})\b", re.sub(r"<[^>]+>", "", raw))
    return int(m.group(1)) if m else None


def _clip_score(img: Image.Image, text: str) -> float | None:
    """Somiglianza immagine-testo con il modello gratuito CLIP (None se non disponibile)."""
    try:
        import torch
        from .footage import clip_model
        model, proc = clip_model()
        with torch.no_grad():
            inp = proc(text=[text], images=[img], return_tensors="pt", padding=True, truncation=True)
            o = model(**inp)
            return torch.nn.functional.cosine_similarity(o.image_embeds, o.text_embeds).item()
    except Exception as e:
        print(f"CLIP non disponibile: {e}")
        return None


# 17/12: il nome del file tradisce spesso un'immagine sbagliata che CLIP lascia passare (cani del 17/12:
# "Dog heart (Afghan Hound).jpg" = un cuore sezionato per il levriero afgano, "View of Pekingese Dog Rock.jpg" = una roccia
# per il pechinese; feste del 16/12: un disegno a linee per "moglie in spalla"). Se il titolo contiene una di queste
# parole e la ricerca no, il file è un'altra cosa: si scarta prima ancora di scaricarlo.
FUORI_TEMA = {"heart", "rock", "rocks", "skull", "skeleton", "bone", "bones", "anatomy", "dissection", "x-ray",
              "map", "logo", "stamp", "coin", "banknote", "flag", "poster", "sign", "diagram", "chart",
              "drawing", "sketch", "clipart", "icon", "cartoon", "lineart", "silhouette", "svg"}


def titolo_fuori_tema(title: str, query: str) -> str:
    """Restituisce la parola che rende il file fuori tema ("" se va bene)."""
    t = set(re.findall(r"[a-z][a-z\-]+", title.lower().rsplit(".", 1)[0]))
    q = set(re.findall(r"[a-z][a-z\-]+", query.lower()))
    for w in sorted(FUORI_TEMA & t):
        if w not in q:
            return w
    if "coat of arms" in title.lower() and "coat of arms" not in query.lower():
        return "coat of arms"
    return ""


MIN_W = [700]  # larghezza minima delle foto di Commons (montaggio.foto_hd la alza)


def commons_image(query: str, max_year: int = 1950, check: str = "", persone: bool = False, tutte: bool = False):
    """Cerca su Wikimedia Commons un'immagine D'EPOCA (dipinto, incisione, foto storica):
    scarta le foto moderne guardando la data dell'opera e, tra i candidati, sceglie con CLIP
    quello che somiglia di più a ciò che si deve vedere (scarta quelli fuori tema).
    Restituisce (immagine, crediti) o None; con tutte=True la lista di quelle buone, dalla migliore."""
    try:
        import time
        for attempt in range(5):
            r = _wm_get("https://commons.wikimedia.org/w/api.php", timeout=30, params={
                "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
                "gsrsearch": query, "gsrlimit": 12, "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1600})
            r.raise_for_status()
            err = (r.json().get("error") or {}).get("code", "")
            if not err:
                break
            # Mappamondo 14/12: "cirrussearch-too-busy-error" arriva spesso e faceva perdere metà delle foto in silenzio
            print(f"Commons '{query}': {err}, riprovo ({attempt + 1}/5)")
            time.sleep(3 + 3 * attempt)
        pages = sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        cands = []
        for pg in pages:
            ii = (pg.get("imageinfo") or [{}])[0]
            if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < MIN_W[0]:
                continue
            ft = titolo_fuori_tema(pg.get("title", ""), f"{query} {check}")
            if ft:
                print(f"Commons '{query}': scartata {pg.get('title')} (nel nome c'è '{ft}')")
                continue
            lic = (ii.get("extmetadata", {}).get("LicenseShortName", {}) or {}).get("value", "")
            y = _year(ii.get("extmetadata", {}))
            # serve un'opera d'epoca: data <= 1950, oppure nessuna data ma pubblico dominio
            if max_year and ((y is not None and y > max_year) or (y is None and "public domain" not in lic.lower()
                                                                  and "pd" not in lic.lower())):
                continue
            if not max_year and not any(k in lic.lower() for k in ("cc", "public domain", "pd")):
                continue  # Mappamondo: foto moderne ammesse, ma solo con licenza libera
            img = _wm_get(ii.get("thumburl") or ii["url"], timeout=60)
            img.raise_for_status()
            pic = Image.open(io.BytesIO(img.content)).convert("RGB")
            if pic.width < 1200:  # ingrandisce le immagini piccole con un filtro di qualità
                pic = pic.resize((1200, int(pic.height * 1200 / pic.width)), Image.LANCZOS)
            pic = pic.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=3))
            cands.append((pic, f"{pg['title']} ({lic})"))
            if len(cands) >= 4:
                break
        if not cands:
            print(f"Commons '{query}': nessuna immagine adatta")
            return None
        text = f"{check or query}, historical image" if max_year else f"a photo of {check or query}"
        scored = [(_clip_score(c[0], text), c) for c in cands]
        if not max_year:
            # Gio 15/12: nel video dei dolci è uscito un cantante al posto dello zelten. Per le foto moderne scarto
            # quelle che CLIP vede più come "persone a un concerto / edificio / scritta" che come la cosa cercata.
            # Gio 15/12: dipende dall'argomento. Se il video parla di persone (cantanti, sportivi...) le persone vanno bene.
            NEG = ["a photo of a building", "a photo of a sign with text"]
            if not persone:
                NEG += ["a photo of a singer on stage", "a photo of a crowd of people", "a portrait photo of a person"]
            kept = []
            for sc, c in scored:
                if sc is None:
                    kept.append((sc, c)); continue
                neg = max((_clip_score(c[0], n) or 0) for n in NEG)
                if neg > sc + 0.015:
                    print(f"Commons '{query}': scartata {c[1]} (sembra altro: {neg:.3f} > {sc:.3f})")
                    continue
                kept.append((sc, c))
            scored = kept
            if not scored:
                print(f"Commons '{query}': nessuna immagine adatta")
                return None
        if any(sc is not None for sc, _ in scored):
            scored = [(sc or 0, c) for sc, c in scored]
            best_sc, best = max(scored, key=lambda x: x[0])
            if tutte:
                buone = sorted((x for x in scored if x[0] >= (0.21 if max_year else 0.215)), key=lambda x: -x[0])
                print(f"Commons '{query}': " + (", ".join(f"{c[1]} (CLIP {sc:.3f})" for sc, c in buone) or "nessuna abbastanza giusta"))
                return [c for _, c in buone] or None
            print(f"Commons '{query}': migliore {best[1]} (CLIP {best_sc:.3f})")
            return best if best_sc >= (0.21 if max_year else 0.215) else None  # il filtro 'sembra altro' fa già il lavoro duro
        return cands if tutte else cands[0]
    except Exception as e:
        print(f"Wikimedia Commons: ricerca '{query}' fallita: {e}")
    return None


def commons_sound(query: str, out: Path, max_s: float = 2.6) -> Path | None:
    """Gio 19/12 (copione: elemento "verso"): il verso vero (animale, strumento...) da Wikimedia Commons,
    convertito in wav 48 kHz mono, senza silenzio iniziale, al massimo max_s secondi con sfumatura finale."""
    try:
        r = _wm_get("https://commons.wikimedia.org/w/api.php", timeout=30, params={
            "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
            "gsrsearch": f"{query} filetype:audio", "gsrlimit": 8, "prop": "imageinfo", "iiprop": "url|size|mime"})
        pages = sorted((r.json().get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        for pg in pages:
            ii = (pg.get("imageinfo") or [{}])[0]
            if not str(ii.get("mime", "")).startswith(("audio/", "application/ogg")) or ii.get("size", 0) > 15_000_000:
                continue
            # niente registrazioni di pronuncia (Lingua Libre "LL-Q...", una persona che legge la parola) né brani musicali
            tit = pg.get("title", "")
            if tit.startswith("File:LL-Q") or " by " in tit or " - " in tit or "pronunciation" in tit.lower() or re.search(r"\(\d{4}\)", tit):
                continue
            raw = out.with_suffix(".src")
            raw.write_bytes(_wm_get(ii["url"], timeout=60).content)
            cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-ac", "1", "-ar", "48000",
                   "-af", f"silenceremove=start_periods=1:start_threshold=-40dB,atrim=0:{max_s},afade=t=out:st={max_s - 0.4}:d=0.4,loudnorm=I=-16",
                   str(out)]
            if subprocess.run(cmd).returncode == 0 and out.exists() and out.stat().st_size > 20000:
                print(f"Verso '{query}': {pg['title']}")
                return out
        print(f"Verso '{query}': niente su Commons")
    except Exception as e:
        print(f"Verso '{query}' non riuscito: {e}")
    return None


_AI_LAST = [0.0]


def ai_image(query: str, stile: str = "", seed: int = 1, check: str = "") -> tuple[Image.Image, str] | None:
    """Gio 19/12 (come il Cartografo): illustrazione AI gratuita (Pollinations), tutte nello stesso stile, su fondo
    bianco così il ritaglio viene pulito. Usata solo se il copione chiede "foto": "ai"; se fallisce si torna alle foto."""
    import urllib.parse
    st = stile or "colorful 3D cartoon illustration, full body, centered, soft studio lighting, plain white background, no text"
    prompt = f"{query}, {st}"
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + f"?width=1024&height=1024&nologo=true&seed={seed}&model=flux"
    import time
    for attempt in range(5):
        try:
            # il servizio gratuito rifiuta (402) le richieste ravvicinate: con 16 s ogni disegno prendeva 2 rifiuti (+75 s), con 32 s si evitano
            wait = _AI_LAST[0] + 32 - time.time()
            if wait > 0:
                time.sleep(wait)
            _AI_LAST[0] = time.time()
            r = requests.get(url, timeout=150)
            if r.status_code in (402, 429, 503):
                print(f"AI '{query}': risposta {r.status_code}, aspetto e riprovo")
                time.sleep(20 * (attempt + 1))
                continue
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                pic = Image.open(io.BytesIO(r.content)).convert("RGB")
                sc = _clip_score(pic, f"an illustration of {check or query}")
                if sc is not None and sc < 0.2:
                    print(f"AI '{query}': non somiglia (CLIP {sc:.3f}), riprovo"); url = url.replace(f"seed={seed}", f"seed={seed + 100 + attempt}"); continue
                print(f"AI '{query}': ok (CLIP {sc if sc is None else round(sc, 3)})")
                return pic, "Illustrazione AI (Pollinations)"
            print(f"AI '{query}': risposta {r.status_code}")
        except Exception as e:
            print(f"AI '{query}' tentativo {attempt + 1} fallito: {e}")
    return None


def pixabay_image(query: str, check: str = "", persone: bool = False) -> tuple[Image.Image, str] | None:
    """Gio 19/12: foto professionali da Pixabay (licenza Pixabay, uso libero), scelte con CLIP come per Commons.
    Usata solo se il copione chiede "foto": "pixabay"; se non trova niente di buono si torna a Commons."""
    import os
    import requests
    key = os.environ.get("PIXABAY_API_KEY", "")
    if not key or not query:
        return None
    try:
        r = requests.get("https://pixabay.com/api/", params={"key": key, "q": query[:100], "image_type": "photo", "per_page": 12,
                                                             "safesearch": "true", "order": "popular"}, timeout=30)
        r.raise_for_status()
        cands = []
        for h in r.json().get("hits", [])[:8]:
            if min(h.get("imageWidth", 0), h.get("imageHeight", 0)) < 900:
                continue
            u = h.get("largeImageURL") or h.get("webformatURL")
            try:
                pic = Image.open(io.BytesIO(requests.get(u, timeout=30).content)).convert("RGB")
            except Exception:
                continue
            cands.append((pic, f"Pixabay {h.get('id')} ({h.get('user', '')})"))
            if len(cands) >= 5:
                break
        if not cands:
            print(f"Pixabay '{query}': nessuna immagine")
            return None
        text = f"a photo of {check or query}"
        NEG = ["a photo of a sign with text"] + ([] if persone else ["a portrait photo of a person", "a photo of a crowd of people"])
        best = None
        for pic, lab in cands:
            sc = _clip_score(pic, text)
            if sc is None:
                return cands[0]
            neg = max((_clip_score(pic, n) or 0) for n in NEG)
            if neg > sc + 0.015:
                print(f"Pixabay '{query}': scartata {lab} (sembra altro: {neg:.3f} > {sc:.3f})")
                continue
            if not best or sc > best[0]:
                best = (sc, (pic, lab))
        if best and best[0] >= 0.225:
            print(f"Pixabay '{query}': migliore {best[1][1]} (CLIP {best[0]:.3f})")
            return best[1]
        print(f"Pixabay '{query}': nessuna abbastanza giusta")
    except Exception as e:
        print(f"Pixabay: ricerca '{query}' fallita: {e}")
    return None


def painting_card(path: Path, dur: float, img: Image.Image, didascalia: str = "", seed: int = 0) -> Path:
    """Variante: la foto d'epoca salta fuori come una cartolina su uno sfondo sfocato che si muove."""
    bg0 = ImageOps.fit(img, (int(W * 1.2), int(H * 1.2))).filter(ImageFilter.GaussianBlur(30))
    bg0 = Image.blend(bg0, Image.new("RGB", bg0.size, BG), 0.55)
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        p = f / max(n - 1, 1)
        ox, oy = int(W * 0.1 * p), int(H * 0.05 * p)
        frame = bg0.crop((ox, oy, ox + W, oy + H))
        frame = _card(frame, img, W / 2, 560, 900 + int(40 * p), f / (FPS * 0.5), didascalia)
        w.add(_vignette(frame, 0.4))
    w.close()
    return path


def painting(path: Path, dur: float, img: Image.Image, didascalia: str = "", seed: int = 0) -> Path:
    """Immagine d'epoca con zoom lento: sfondo sfocato + immagine intera, tono seppia leggero."""
    rnd = random.Random(seed)
    img = ImageOps.autocontrast(img, cutoff=1)
    sep = ImageOps.colorize(ImageOps.grayscale(img), (30, 22, 14), (246, 232, 200))
    img = Image.blend(img, sep, 0.35)
    bg = ImageOps.fit(img, (W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    # l'immagine occupa tutta la larghezza; se è verticale riempie lo schermo
    fw = W + 60
    fh = int(img.height * fw / img.width)
    if fh > H * 0.9:
        fh = int(H * 0.9)
        fw = int(img.width * fh / img.height)
    fg = img.resize((int(fw * 1.15), int(fh * 1.15)), Image.LANCZOS)
    cap = _font(46)
    zoom_in = rnd.random() < 0.7
    pan = rnd.choice([-1, 1]) * 30
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        p = f / max(n - 1, 1)
        z = 1.0 + 0.12 * (p if zoom_in else 1 - p)
        cw, ch = int(fw * z), int(fh * z)
        frame = bg.copy()
        piece = fg.resize((cw, ch), Image.BICUBIC)
        x = (W - cw) // 2 + int(pan * (p - 0.5))
        y = int(H * 0.40 - ch / 2) if fh < H * 0.7 else (H - ch) // 2
        frame.paste(piece, (x, y))
        frame = _vignette(frame, 0.55)
        if didascalia:
            d = ImageDraw.Draw(frame)
            _text_center(d, max(y - 90, 140), didascalia, cap, GOLD, _ease(f / 15), stroke=3)
        w.add(frame)
    w.close()
    return path


# ------------------------------------------------------------------ scene disegnate

def _sky(top=(28, 24, 44), bottom=(226, 132, 72), horizon: int = 1000) -> Image.Image:
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(horizon):
        k = y / horizon
        d.line((0, y, W, y), fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    for y in range(horizon, H):
        k = min(1, (y - horizon) / 500)
        d.line((0, y, W, y), fill=(int(40 - 26 * k), int(46 - 30 * k), int(64 - 40 * k)))
    return img


def _ship(d: ImageDraw.ImageDraw, x: float, y: float, s: float, col=(18, 16, 14)) -> list[tuple[float, float]]:
    """Sagoma di nave da guerra dell'Ottocento. Restituisce le posizioni dei cannoni."""
    d.polygon([(x, y), (x + 420 * s, y), (x + 395 * s, y + 55 * s), (x + 30 * s, y + 55 * s)], fill=col)
    d.rectangle((x + 110 * s, y - 45 * s, x + 300 * s, y), fill=col)
    d.rectangle((x + 150 * s, y - 120 * s, x + 180 * s, y - 45 * s), fill=col)
    d.rectangle((x + 220 * s, y - 120 * s, x + 250 * s, y - 45 * s), fill=col)
    for mx in (70, 350):
        d.line((x + mx * s, y, x + mx * s, y - 200 * s), fill=col, width=max(2, int(6 * s)))
        d.line((x + (mx - 40) * s, y - 150 * s, x + (mx + 40) * s, y - 150 * s), fill=col, width=max(2, int(4 * s)))
    return [(x + 420 * s, y - 20 * s), (x + 300 * s, y - 30 * s)]


def _palace(d: ImageDraw.ImageDraw, x: float, y: float, s: float, col=(22, 18, 16)) -> None:
    """Sagoma di palazzo con torre e balconate."""
    d.rectangle((x, y - 260 * s, x + 380 * s, y), fill=col)
    d.rectangle((x + 140 * s, y - 420 * s, x + 240 * s, y - 260 * s), fill=col)
    d.polygon([(x + 130 * s, y - 420 * s), (x + 190 * s, y - 480 * s), (x + 250 * s, y - 420 * s)], fill=col)
    for i in range(6):
        for j in range(3):
            wx, wy = x + (25 + i * 60) * s, y - (230 - j * 75) * s
            d.rectangle((wx, wy, wx + 28 * s, wy + 45 * s), fill=(60, 40, 26))
    d.line((x + 190 * s, y - 480 * s, x + 190 * s, y - 560 * s), fill=col, width=max(2, int(6 * s)))


def ships(path: Path, dur: float, seed: int = 0) -> Path:
    """Navi che entrano da sinistra e aprono il fuoco verso il palazzo a destra."""
    rnd = random.Random(seed)
    sky = _sky()
    w = _Writer(path)
    n = int(dur * FPS)
    flashes, smoke = [], []
    for f in range(n):
        t = f / FPS
        img = sky.copy()
        d = ImageDraw.Draw(img)
        _palace(d, 720, 1000, 0.85)
        enter = _ease(t / 1.2)
        guns = []
        for k, (yy, sc, off) in enumerate([(960, 0.6, 260), (1010, 1.0, 20), (1080, 1.2, 140)]):
            x = -600 + (600 + off) * enter + 20 * math.sin(t * 0.6 + k)
            guns += _ship(d, x, yy, sc)
        if t > 1.0 and f % 7 == 0:
            g = rnd.choice(guns)
            flashes.append([g[0], g[1], 6])
            smoke.append([g[0], g[1], 30.0, 160])
        for fl in flashes:
            if fl[2] > 0:
                r = 20 + fl[2] * 8
                d.ellipse((fl[0] - r, fl[1] - r, fl[0] + r, fl[1] + r), fill=(255, 220, 140))
                fl[2] -= 1
        img = img.convert("RGBA")
        layer = Image.new("RGBA", (W, H))
        ld = ImageDraw.Draw(layer)
        for sm in smoke:
            sm[1] -= 2.5
            sm[0] += 1.5
            sm[2] += 1.8
            sm[3] = max(0, sm[3] - 2)
            ld.ellipse((sm[0] - sm[2], sm[1] - sm[2], sm[0] + sm[2], sm[1] + sm[2]), fill=(200, 196, 190, sm[3]))
        img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(6))).convert("RGB")
        w.add(_vignette(img, 0.5))
    w.close()
    return path


def fire(path: Path, dur: float, seed: int = 0) -> Path:
    """Palazzo in fiamme con fumo e bagliore."""
    rnd = random.Random(seed)
    sky = _sky(top=(18, 12, 14), bottom=(120, 44, 24))
    w = _Writer(path)
    n = int(dur * FPS)
    parts: list[list[float]] = []
    for f in range(n):
        img = sky.copy()
        d = ImageDraw.Draw(img)
        _palace(d, 350, 1080, 1.0)
        for _ in range(14):
            parts.append([rnd.uniform(360, 730), rnd.uniform(640, 1070), rnd.uniform(-1, 1),
                          rnd.uniform(5, 11), rnd.uniform(10, 26), 1.0])
        img = img.convert("RGBA")
        layer = Image.new("RGBA", (W, H))
        ld = ImageDraw.Draw(layer)
        alive = []
        for p in parts:
            p[0] += p[2] + math.sin(p[1] / 40) * 1.5
            p[1] -= p[3]
            p[5] -= 0.03
            if p[5] <= 0:
                continue
            alive.append(p)
            life = p[5]
            r = p[4] * (0.5 + life)
            col = (255, int(60 + 120 * life), int(20 * life), int(200 * life)) if life > 0.45 else \
                (70, 60, 58, int(200 * life))
            ld.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)
        parts = alive
        img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(8)))
        glow = 0.12 + 0.06 * math.sin(f * 0.7)
        img = Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), (255, 110, 40)), glow)
        w.add(_vignette(img, 0.5))
    w.close()
    return path


def flag(path: Path, dur: float, colore=(200, 30, 36), titolo: str = "") -> Path:
    """Bandiera che sventola e poi viene abbattuta."""
    sky = _sky(top=(30, 26, 40), bottom=(170, 110, 80))
    tf = _font(80)
    w = _Writer(path)
    n = int(dur * FPS)
    base_x, base_y, pole = 540, 1150, 820
    for f in range(n):
        t = f / FPS
        img = sky.copy()
        d = ImageDraw.Draw(img)
        if titolo:
            _text_center(d, 140, titolo, tf, INK, _ease(t / 0.5), stroke=4)
        fall = _ease((t - dur * 0.5) / (dur * 0.35))
        ang = math.radians(-fall * 75)
        def rot(px, py):
            dx, dy = px - base_x, py - base_y
            return (base_x + dx * math.cos(ang) - dy * math.sin(ang), base_y + dx * math.sin(ang) + dy * math.cos(ang))
        top = rot(base_x, base_y - pole)
        d.line((base_x, base_y, top[0], top[1]), fill=(30, 24, 20), width=16)
        pts_top, pts_bot = [], []
        for i in range(21):
            u = i / 20
            wave = 22 * math.sin(u * 7 - t * 8) * u
            pts_top.append(rot(base_x + u * 360, base_y - pole + wave))
            pts_bot.append(rot(base_x + u * 360, base_y - pole + 230 + wave))
        d.polygon(pts_top + pts_bot[::-1], fill=colore)
        d.rectangle((base_x - 120, base_y, base_x + 120, base_y + 30), fill=(30, 24, 20))
        w.add(_vignette(img, 0.5))
    w.close()
    return path


def counter(path: Path, dur: float, valore: int, etichetta: str, icone: bool = False) -> Path:
    """Numero che sale da 0 al valore, con eventuale griglia di figure che si riempie."""
    bg = _grain_bg(7)
    big, lab = _font(200), _font(80)
    w = _Writer(path)
    n = int(dur * FPS)
    cols, rows = 15, 8
    for f in range(n):
        p = _ease(f / max(n * 0.7, 1))
        img = bg.copy()
        d = ImageDraw.Draw(img)
        v = int(round(valore * p))
        _text_center(d, 230, (str(v) if 1000 <= v <= 2100 and v % 100 else f"{v:,}".replace(",", ".")), big, GOLD, stroke=4)
        _text_center(d, 470, etichetta, lab, INK, _ease(f / 15))
        if icone:
            shown = int(cols * rows * p)
            for k in range(shown):
                cx = 120 + (k % cols) * 60
                cy = 640 + (k // cols) * 62
                d.ellipse((cx - 11, cy - 26, cx + 11, cy - 4), fill=INK)
                d.rectangle((cx - 14, cy - 2, cx + 14, cy + 28), fill=INK)
        w.add(img)
    w.close()
    return path


def telegram(path: Path, dur: float, righe: list[str], intestazione: str = "TELEGRAMMA") -> Path:
    """Foglio di telegramma con testo scritto a macchina."""
    bg = _grain_bg(11)
    head = _font(64)
    size = 66
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while size > 36 and max(probe.textlength(r, font=_font(size)) for r in righe) > W - 300:
        size -= 2  # rimpicciolisce finché le righe stanno nel foglio
    body = _font(size)
    total = sum(len(r) for r in righe)
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        img = bg.copy()
        d = ImageDraw.Draw(img)
        d.rectangle((90, 180, W - 90, 1120), fill=(232, 220, 190), outline=(150, 120, 80), width=6)
        d.rectangle((90, 180, W - 90, 300), fill=(170, 52, 40))
        _text_center(d, 205, intestazione, head, (250, 240, 220))
        chars = int(total * _ease(f / max(n * 0.75, 1)) + 0.5)
        y = 380
        for r in righe:
            part = r[:max(0, chars)]
            chars -= len(r)
            d.text((150, y), part, font=body, fill=(34, 28, 22))
            y += 110
        w.add(img)
    w.close()
    return path


def crown(path: Path, dur: float, titolo: str, sotto: str = "") -> Path:
    """Corona dorata che scende con titolo."""
    bg = _grain_bg(5)
    tf, sf = _font(96), _font(56)
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        t = f / FPS
        a = _ease(t / 0.8)
        img = bg.copy()
        d = ImageDraw.Draw(img)
        cx, cy, s = W // 2, int(560 - 140 * (1 - a)), 1.6
        pts = [(-150, 100), (-170, -60), (-85, 20), (0, -110), (85, 20), (170, -60), (150, 100)]
        d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=GOLD, outline=(120, 80, 20))
        d.rectangle((cx - 150 * s, cy + 100 * s, cx + 150 * s, cy + 140 * s), fill=(200, 140, 40))
        for gx, col in ((-90, RED), (0, (40, 90, 200)), (90, RED)):
            d.ellipse((cx + gx * s - 18, cy + 120 * s - 18, cx + gx * s + 18, cy + 120 * s + 18), fill=col)
        for x, y in pts[1:6:2]:
            d.ellipse((cx + x * s - 16, cy + y * s - 16, cx + x * s + 16, cy + y * s + 16), fill=(250, 230, 160))
        _text_center(d, 120, titolo, tf, INK, _ease((t - 0.4) / 0.5), stroke=3)
        if sotto:
            _text_center(d, 900, sotto, sf, GOLD, _ease((t - 0.7) / 0.5))
        w.add(img)
    w.close()
    return path


def route(path: Path, dur: float, da: dict, a: dict) -> Path:
    """Mappa con rotta animata da un punto all'altro (es. una flotta che parte)."""
    rings = _land()
    lon0, lat0 = (da["lon"] + a["lon"]) / 2, (da["lat"] + a["lat"]) / 2
    span = max(abs(da["lon"] - a["lon"]), abs(da["lat"] - a["lat"]) * 0.56) * 1.6 + 4
    scale = W / span
    k = 1 / math.cos(math.radians(lat0))
    cy0 = 700
    def xy(lo, la):
        return ((lo - lon0) * scale + W / 2, cy0 - (la - lat0) * scale * k)
    base = Image.new("RGB", (W, H), SEA)
    d = ImageDraw.Draw(base)
    for ring in rings:
        d.polygon([xy(x, y) for x, y in ring], fill=LAND, outline=LAND_EDGE)
    base = _vignette(base, 0.6)
    lab = _font(60)
    p0, p1 = xy(da["lon"], da["lat"]), xy(a["lon"], a["lat"])
    w = _Writer(path)
    n = int(dur * FPS)
    for f in range(n):
        p = _ease(f / max(n * 0.8, 1))
        img = base.copy()
        d = ImageDraw.Draw(img)
        steps = int(60 * p)
        for i in range(steps):
            if i % 2 == 0:
                u0, u1 = i / 60, (i + 1) / 60
                arc = lambda u: (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - math.sin(u * math.pi) * 120)
                d.line((*arc(u0), *arc(u1)), fill=RED, width=10)
        for pt, info in ((p0, da), (p1, a)):
            d.ellipse((pt[0] - 16, pt[1] - 16, pt[0] + 16, pt[1] + 16), fill=RED)
            txt = info.get("etichetta", "")
            tw = d.textlength(txt, font=lab)
            tx = pt[0] + 26 if pt[0] + 26 + tw < W - 20 else pt[0] - 26 - tw
            d.text((max(20, tx), pt[1] - 34), txt, font=lab, fill=INK, stroke_width=4, stroke_fill=(0, 0, 0))
        w.add(img)
    w.close()
    return path


# ------------------------------------------------------------------ dispatcher

def make(visual: dict, path: Path, dur: float, seed: int = 0) -> tuple[Path, str] | None:
    """Crea il visual di una scena. Restituisce (percorso, crediti) oppure None se non riesce."""
    tipo = visual.get("tipo")
    try:
        if tipo == "titolo":
            return title(path, dur, visual["righe"], visual.get("sotto", ""), seed), ""
        if tipo == "orologio":
            return clock(path, dur, visual.get("da", "09:00"), visual.get("a", "09:40"), visual.get("titolo", "")), ""
        if tipo in ("mappa", "mappa_immagine"):
            photo, cred = None, "Mappa: Natural Earth (pubblico dominio)"
            if tipo == "mappa_immagine" and visual.get("cerca"):
                for q in [visual["cerca"]] + visual.get("alternative", []):
                    found = commons_image(q, check=f"{q} {visual.get('didascalia', '')}")
                    if found:
                        photo, cred = found[0], cred + f" · Immagine: Wikimedia Commons, {found[1]}"
                        break
            return map_pro(path, dur, visual["lon"], visual["lat"], visual.get("etichetta", ""), photo,
                           visual.get("didascalia", ""), visual.get("ampiezza_iniziale", 60.0),
                           visual.get("ampiezza_finale", 9.0)), cred
        if tipo == "navi":
            return ships(path, dur, seed), ""
        if tipo == "fuoco":
            return fire(path, dur, seed), ""
        if tipo == "bandiera":
            return flag(path, dur, tuple(visual.get("colore", (200, 30, 36))), visual.get("titolo", "")), ""
        if tipo == "contatore":
            return counter(path, dur, int(visual["valore"]), visual.get("etichetta", ""), visual.get("icone", False)), ""
        if tipo == "telegramma":
            return telegram(path, dur, visual["righe"], visual.get("intestazione", "TELEGRAMMA")), ""
        if tipo == "corona":
            return crown(path, dur, visual.get("titolo", ""), visual.get("sotto", "")), ""
        if tipo == "rotta":
            return route_pro(path, dur, visual["da"], visual["a"]), "Mappa: Natural Earth (pubblico dominio)"
        if tipo == "dipinto":
            for q in [visual["cerca"]] + visual.get("alternative", []):
                found = commons_image(q, check=f"{q} {visual.get('didascalia', '')}")
                if found:
                    fn = painting_card if random.Random(seed).random() < 0.45 else painting
                    return fn(path, dur, found[0], visual.get("didascalia", ""), seed), \
                        f"Immagine: Wikimedia Commons, {found[1]}"
            if visual.get("riserva"):
                return make(visual["riserva"], path, dur, seed)
    except Exception as e:
        print(f"Visual '{tipo}' non riuscito: {e}")
    return None


# ------------------------------------------------------------------ dal copione

def from_script(v: dict) -> dict:
    """Converte un visual scritto da Claude (schema fisso) nel formato di make()."""
    t, righe, sotto = v.get("tipo"), [r for r in v.get("righe", []) if r], v.get("sotto", "")
    l1, l2 = v.get("luogo1") or {}, v.get("luogo2") or {}
    riserva = {"tipo": "titolo", "righe": (righe or [sotto or "…"])[:2], "sotto": sotto if righe else ""}
    if t in ("dipinto", "dettaglio", "vetrina"):  # dettaglio/vetrina: stessa ricerca d'immagine (riserva Python = dipinto)
        q = v.get("cerca", "")
        words = q.split()
        alt = list(dict.fromkeys(a for a in [" ".join(words[:3]), " ".join(words[:2]), " ".join(words[-2:])]
                                 if a and a != q))
        return {"tipo": "dipinto", "cerca": q, "alternative": alt, "didascalia": v.get("didascalia", ""),
                "riserva": riserva}
    if t == "video":
        return {"tipo": "video", "cerca": v.get("cerca", ""), "riserva": riserva}
    if t == "mappa":
        return {"tipo": "mappa", "lon": l1.get("lon", 0), "lat": l1.get("lat", 0), "etichetta": l1.get("nome", "")}
    if t == "mappa_immagine":
        q = v.get("cerca", "")
        return {"tipo": "mappa_immagine", "lon": l1.get("lon", 0), "lat": l1.get("lat", 0),
                "etichetta": l1.get("nome", ""), "cerca": q, "alternative": [" ".join(q.split()[:2])],
                "didascalia": v.get("didascalia", "")}
    if t == "rotta":
        return {"tipo": "rotta", "da": {"lon": l1.get("lon", 0), "lat": l1.get("lat", 0), "etichetta": l1.get("nome", "")},
                "a": {"lon": l2.get("lon", 0), "lat": l2.get("lat", 0), "etichetta": l2.get("nome", "")}}
    if t == "orologio":
        return {"tipo": "orologio", "da": v.get("ora_da") or "09:00", "a": v.get("ora_a") or "10:00", "titolo": sotto}
    if t == "contatore":
        val = int(v.get("valore") or 0)
        return {"tipo": "contatore", "valore": val, "etichetta": sotto.upper(), "icone": val >= 100}
    if t == "telegramma":
        return {"tipo": "telegramma", "intestazione": (sotto or "MESSAGGIO").upper(), "righe": righe[:5] or [sotto]}
    if t == "corona":
        return {"tipo": "corona", "titolo": (righe[0] if righe else "").upper(), "sotto": sotto}
    if t == "bandiera":
        return {"tipo": "bandiera", "titolo": sotto.upper()}
    if t in ("navi", "fuoco"):
        return {"tipo": t}
    if t == "pergamena":  # riserva Python (senza Remotion): come telegramma
        return {"tipo": "telegramma", "intestazione": (sotto or "LETTERA").upper(), "righe": righe[:5] or [sotto]}
    if t in ("statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio", "liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini", "statura", "terracotta", "sfera", "medico_egizio"):  # riserva Python: titolo
        return {"tipo": "titolo", "righe": [r.upper()[:14] for r in righe[:1]] or [sotto.upper()[:14]], "sotto": sotto if righe else ""}
    if t == "giro":  # riserva Python: titolo con i paesi
        return {"tipo": "titolo", "righe": [r.split(":")[0].upper()[:14] for r in righe[:2]], "sotto": sotto}
    if t in ("linea_tempo", "confronto"):
        return {"tipo": "titolo", "righe": [" → ".join(righe[:2]).upper()[:14]] if t == "linea_tempo" else [r.upper() for r in righe[:2]],
                "sotto": sotto}
    return {"tipo": "titolo", "righe": [r.upper() for r in righe[:2]] or [sotto.upper()], "sotto": sotto if righe else ""}


def _stock(scene: dict, path: Path, dur: float, queries: list[str] | None = None,
           min_score: float = 0.08) -> tuple[Path, float] | None:
    """Clip stock Pixabay per la scena (tipo "video", o riserva quando manca un'immagine d'epoca).
    CLIP (gratis) confronta le anteprime con l'inquadratura voluta e scarta fantasy, 3D e fuori tema."""
    try:
        from . import footage
        want = next((q for q in (queries or []) if q), "") or scene.get("cosa_si_vede") or scene.get("ricerca_video", "")  # CLIP confronta con ciò che QUESTO visual deve mostrare
        cands = []
        for q in (queries or []) + [scene.get("ricerca_video", "")] + list(scene.get("ricerche_alternative", [])):
            for v in footage._search("pixabay", q)[:4] if q else []:
                if footage._best_file(v) and v.get("duration", 0) >= dur + 1 and v not in cands:
                    cands.append(v)
            if len(cands) >= 6:
                break
        best, best_sc = None, -1.0
        for v in cands:
            sc = 0.0
            try:
                r = requests.get(v["thumb"], timeout=20)
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
                good = _clip_score(im, f"{want}, realistic historical documentary footage")
                bad = _clip_score(im, "fantasy, video game, 3d render, cartoon, modern people, neon, green screen, chroma key background")
                modern = _clip_score(im, "modern machinery, tractor, modern kitchen, stainless steel, plastic, cars, smartphone, asphalt street, modern houses, suburb, parade")
                sc = (good or 0) - 0.5 * max(bad or 0, modern or 0)
            except Exception:
                pass
            if sc > best_sc:
                best, best_sc = v, sc
        if best is not None and best_sc > min_score:
            footage._download(footage._best_file(best)["link"], path)
            return path, float(best.get("duration", dur))
        print(f"Nessuna clip stock abbastanza coerente per '{want}' (migliore {best_sc:.2f} < {min_score})")
    except Exception as e:
        print(f"Clip di riserva non trovata: {e}")
    return None


def build_segments(scenes: list[dict], out: Path) -> tuple[list[dict], list[str], list[dict]]:
    """Crea tutte le animazioni del video. Restituisce (segmenti, crediti, problemi)."""
    segs, credits, issues = [], [], []
    clip_lens: dict = {}  # durata vera delle clip stock: il montaggio ne prende un pezzo a caso (salta intro nere)
    print(f"Tema colori: {set_theme()}")
    for i, s in enumerate(scenes):
        end = scenes[i + 1]["start"] if i + 1 < len(scenes) else s["end"] + 0.6
        dur = end - s["start"]
        visuals = s.get("visuals") or [{"tipo": "titolo", "righe": s["testo"].split()[:2], "sotto": ""}]
        part = dur / len(visuals)
        for j, raw in enumerate(visuals):
            v = from_script(raw) if "luogo1" in raw else raw
            p = out / f"anim_{i:02d}_{j}.mp4"
            extra = 0.5  # margine per la dissolvenza verso il visual successivo
            if v.get("tipo") == "video":
                clip = _stock(s, p, part + extra, [v.get("cerca", "")])
                if clip:
                    clip_lens[p] = clip[1]
                res = (clip[0], "Video: Pixabay") if clip else make(v.get("riserva") or {"tipo": "titolo", "righe": ["…"]}, p, part + extra, i)
            else:
                res = make(v, p, part + extra, seed=i * 10 + j)
            if v.get("tipo") == "dipinto" and (not res or "Commons" not in res[1]):
                issues.append({"tipo": "dipinto", "query": v.get("cerca", ""), "scena": s["testo"][:80]})
            if not res or (v.get("tipo") == "dipinto" and "Commons" not in res[1]):
                clip = _stock(s, p.with_name(p.stem + "_stock.mp4"), part + extra)  # riserva: clip stock coerente
                if clip:
                    res = (clip[0], "Video: Pixabay")
                    clip_lens[clip[0]] = clip[1]
            if not res:
                res = make({"tipo": "titolo", "righe": [w.upper() for w in s["testo"].split()[:2]]}, p, part + extra, i)
            if res[1]:
                credits.append(res[1])
            segs.append({"path": res[0], "duration": part, "clip_len": clip_lens.get(res[0], part + extra),
                         "start": s["start"] + j * part, "end": s["start"] + (j + 1) * part,
                         "testo": f"[{v.get('tipo')}] {s['testo']}" if j == 0 else f"[{v.get('tipo')}]"})
            print(f"Scena {i + 1}.{j + 1}: {v.get('tipo')} {res[1]}")
    return segs, list(dict.fromkeys(credits)), issues


# ------------------------------------------------------------------ mappe "da canale di mappe"

_CTRY_CACHE = DATA.parent / ".cache" / "ne_50m_admin_0_countries.geojson"
_CTRY_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
             "ne_50m_admin_0_countries.geojson")
_CTRY: list[dict] = []


def _countries() -> list[dict]:
    """Paesi con confini, nome italiano e punto dell'etichetta (Natural Earth, pubblico dominio)."""
    if _CTRY:
        return _CTRY
    if not _CTRY_CACHE.exists():
        _CTRY_CACHE.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(_CTRY_URL, timeout=120)
        r.raise_for_status()
        _CTRY_CACHE.write_bytes(r.content)
    for f in json.loads(_CTRY_CACHE.read_text())["features"]:
        g, pr = f["geometry"], f["properties"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [[tuple(p) for p in poly[0]] for poly in polys]
        xs = [p[0] for r in rings for p in r]
        ys = [p[1] for r in rings for p in r]
        _CTRY.append({"nome": pr.get("NAME_IT") or pr.get("NAME"), "rings": rings,
                      "bbox": (min(xs), min(ys), max(xs), max(ys)),
                      "label": (pr.get("LABEL_X"), pr.get("LABEL_Y")), "min_label": pr.get("MIN_LABEL", 5)})
    return _CTRY


def _inside(pt: tuple[float, float], ring: list[tuple[float, float]]) -> bool:
    x, y, ins = pt[0], pt[1], False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            ins = not ins
    return ins


def _country_at(lon: float, lat: float) -> str | None:
    for c in _countries():
        b = c["bbox"]
        if b[0] <= lon <= b[2] and b[1] <= lat <= b[3] and any(_inside((lon, lat), r) for r in c["rings"]):
            return c["nome"]
    return None


def _draw_world(lon: float, lat: float, span: float, cy: int, highlight: set[str], t: float) -> Image.Image:
    """Disegna il mondo centrato su (lon, lat) con `span` gradi di larghezza: mare sfumato,
    reticolo, ombra delle terre, confini, paesi evidenziati e nomi dei paesi.
    Disegnato al doppio della risoluzione e poi rimpicciolito: bordi lisci, niente scalini."""
    S = 2
    WW, HH = W * S, H * S
    scale = WW / span
    k = 1 / math.cos(math.radians(max(-70, min(70, lat))))
    lat_span = HH / scale / k
    lat_top = lat + (cy / H) * lat_span
    lat_bot = lat_top - lat_span
    lon_min, lon_max = lon - span / 2, lon + span / 2
    cys = cy * S

    def xy(x, y):
        return ((x - lon) * scale + WW / 2, cys - (y - lat) * scale * k)

    sea = Image.new("RGB", (W // 8, H // 8), SEA)
    sd = ImageDraw.Draw(sea)
    light = tuple(min(255, c + 22) for c in SEA)
    sd.ellipse((-W // 16, cy // 8 - H // 14, W // 8 + W // 16, cy // 8 + H // 14), fill=light)
    img = sea.filter(ImageFilter.GaussianBlur(14)).resize((WW, HH), Image.BICUBIC)
    d = ImageDraw.Draw(img)
    step = 10 if span > 30 else (5 if span > 10 else 1)
    grid = tuple(min(255, c + 14) for c in SEA)
    for gx in range(int(lon_min // step) * step, int(lon_max) + step, step):
        x0, _ = xy(gx, 0)
        d.line((x0, 0, x0, HH), fill=grid, width=S)
    for gy in range(int(lat_bot // step) * step, int(lat_top) + step, step):
        _, y0 = xy(0, gy)
        d.line((0, y0, WW, y0), fill=grid, width=S)

    visible = [c for c in _countries() if not (c["bbox"][2] < lon_min or c["bbox"][0] > lon_max
                                                 or c["bbox"][3] < lat_bot or c["bbox"][1] > lat_top)]
    mask = Image.new("L", (W, H), 0)  # l'ombra va bene anche a risoluzione normale (è sfocata)
    md = ImageDraw.Draw(mask)
    for c in visible:
        for r in c["rings"]:
            md.polygon([(x / S, y / S) for x, y in (xy(*p) for p in r)], fill=255)
    shadow = mask.filter(ImageFilter.GaussianBlur(14)).resize((WW, HH), Image.BILINEAR)
    img.paste((0, 0, 0), (12 * S, 16 * S), Image.eval(shadow, lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(img)
    for c in visible:
        on = c["nome"] in highlight
        for r in c["rings"]:
            d.polygon([xy(*p) for p in r], fill=GOLD if on else LAND)
    for c in visible:
        on = c["nome"] in highlight
        for r in c["rings"]:
            pts = [xy(*p) for p in r]
            d.line(pts + pts[:1], fill=INK if on else LAND_EDGE, width=(5 if on else 2) * S, joint="curve")
    lab = _font((34 if span > 25 else 44) * S)
    for c in visible:
        lx, ly = c["label"]
        if lx is None or c["nome"] in highlight:
            continue
        if (c["bbox"][2] - c["bbox"][0]) * scale < 180 * S:
            continue
        x0, y0 = xy(lx, ly)
        if 40 * S < x0 < WW - 40 * S and 60 * S < y0 < HH * 0.6:
            tw = d.textlength(c["nome"].upper(), font=lab)
            d.text((x0 - tw / 2, y0 - 20 * S), c["nome"].upper(), font=lab, fill=LAND_EDGE)
    img = img.resize((W, H), Image.LANCZOS)
    return _vignette(img, 0.45)


def _pin(d: ImageDraw.ImageDraw, x: float, y: float, drop: float, color) -> None:
    """Puntina a goccia che cade e rimbalza (drop 0..1)."""
    b = _ease(drop)
    bounce = math.sin(min(1, drop * 1.3) * math.pi) * 18 if drop < 1 else 0
    yy = y - (1 - b) * 260 - bounce
    d.ellipse((x - 26, y - 8, x + 26, y + 8), fill=(0, 0, 0))  # ombra a terra
    d.polygon([(x - 30, yy - 62), (x + 30, yy - 62), (x, yy)], fill=color)
    d.ellipse((x - 34, yy - 108, x + 34, yy - 40), fill=color)
    d.ellipse((x - 13, yy - 87, x + 13, yy - 61), fill=(255, 255, 255))


def _pill(d: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, alpha: float) -> None:
    if alpha <= 0:
        return
    tw = d.textlength(text, font=font)
    pad = 26
    box = (cx - tw / 2 - pad, y, cx + tw / 2 + pad, y + font.size + 30)
    box = (max(20, box[0]), box[1], min(W - 20, box[2]), box[3])
    d.rounded_rectangle(box, radius=24, fill=BG, outline=GOLD, width=4)
    d.text(((box[0] + box[2]) / 2 - tw / 2, y + 12), text, font=font,
           fill=tuple(int(c * alpha + b * (1 - alpha)) for c, b in zip(INK, BG)))


def _card(img: Image.Image, photo: Image.Image, cx: float, cy: float, width: int, pop: float,
          caption: str = "") -> Image.Image:
    """Foto con bordo bianco, ombra e leggera rotazione che "salta fuori" (pop 0..1)."""
    if pop <= 0:
        return img
    s = _ease(min(1, pop / 0.7)) * (1 + 0.08 * math.sin(min(1, pop) * math.pi))
    w = max(10, int(width * s))
    h = max(10, int(photo.height * w / photo.width))
    if h > H * 0.36 * s:
        h = max(10, int(H * 0.36 * s))
        w = max(10, int(photo.width * h / photo.height))
    border = max(4, int(14 * s))
    card = Image.new("RGB", (w + 2 * border, h + 2 * border + (int(56 * s) if caption else 0)), (250, 247, 240))
    card.paste(photo.resize((w, h), Image.BILINEAR), (border, border))
    if caption and s > 0.6:
        cd = ImageDraw.Draw(card)
        f = _font(max(12, int(34 * s)))
        tw = cd.textlength(caption, font=f)
        cd.text(((card.width - tw) / 2, h + border + 8 * s), caption, font=f, fill=(40, 32, 26))
    card = card.convert("RGBA").rotate(-3, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.putalpha(card.split()[3].point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    base = img.convert("RGBA")
    x, y = int(cx - card.width / 2), int(cy - card.height / 2)
    base.alpha_composite(sh, (max(0, x + 14), max(0, y + 18)))
    base.alpha_composite(card, (max(0, x), max(0, y)))
    return base.convert("RGB")


def map_pro(path: Path, dur: float, lon: float, lat: float, etichetta: str, photo: Image.Image | None = None,
            didascalia: str = "", span_start: float = 60.0, span_end: float = 9.0) -> Path:
    """Mappa ricca: zoom morbido, paese evidenziato, puntina che cade, etichetta e (opzionale)
    una foto d'epoca che appare sulla mappa accanto al luogo."""
    country = _country_at(lon, lat)
    hl = {country} if country else set()
    lab = _font(64)
    w = _Writer(path)
    n = int(dur * FPS)
    cy = 820 if photo is None else 900
    for f in range(n):
        t = f / FPS
        p = _ease(f / max(n * 0.55, 1))
        span = span_start * (span_end / span_start) ** p
        # leggera deriva della camera anche a zoom finito: niente fermo immagine
        drift = 0.015 * span * math.sin(t * 0.7)
        img = _draw_world(lon + drift, lat, span, cy, hl if p > 0.3 else set(), t)
        d = ImageDraw.Draw(img)
        x_pt = W / 2 - drift * (W / span)
        drop = (f - n * 0.45) / (FPS * 0.5)
        if drop > 0:
            _pin(d, x_pt, cy, min(1, drop), RED)
            _pill(d, W / 2, cy + 40, etichetta, lab, _ease(drop - 0.6))
        if photo is not None:
            pop = (f - n * 0.55) / (FPS * 0.45)
            img = _card(img, photo, W / 2, 360, 560, pop, didascalia)
        w.add(img)
    w.close()
    return path


def route_pro(path: Path, dur: float, da: dict, a: dict) -> Path:
    """Rotta animata con camera che segue la linea, puntine e icona che viaggia."""
    lon0, lat0 = (da["lon"] + a["lon"]) / 2, (da["lat"] + a["lat"]) / 2
    span = max(abs(da["lon"] - a["lon"]) * 1.5, abs(da["lat"] - a["lat"]) * 1.1, 8)
    hl = {c for c in (_country_at(da["lon"], da["lat"]), _country_at(a["lon"], a["lat"])) if c}
    lab = _font(50)
    w = _Writer(path)
    n = int(dur * FPS)
    cy = 760
    base_world = None
    for f in range(n):
        t = f / FPS
        zoom = 1.12 - 0.12 * _ease(f / n)  # lento zoom-out
        sp = span * zoom
        if base_world is None or f % 3 == 0:
            base_world = _draw_world(lon0, lat0, sp, cy, hl, t)
        img = base_world.copy()
        d = ImageDraw.Draw(img)
        scale = W / sp
        k = 1 / math.cos(math.radians(max(-70, min(70, lat0))))
        xy = lambda lo, la: ((lo - lon0) * scale + W / 2, cy - (la - lat0) * scale * k)
        p0, p1 = xy(da["lon"], da["lat"]), xy(a["lon"], a["lat"])
        arc_h = 0.25 * math.dist(p0, p1)
        arc = lambda u: (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - math.sin(u * math.pi) * arc_h)
        prog = _ease((t - 0.4) / max(dur * 0.65, 0.1))
        steps = 80
        for i in range(int(steps * prog)):
            if i % 3 != 2:
                d.line((*arc(i / steps), *arc((i + 1) / steps)), fill=RED, width=9)
        _pin(d, *p0, min(1, t / 0.4), RED)
        if prog > 0:
            hx, hy = arc(prog)
            d.ellipse((hx - 20, hy - 20, hx + 20, hy + 20), fill=INK, outline=RED, width=6)
        if prog >= 1:
            _pin(d, *p1, min(1, (t - 0.4 - dur * 0.65) / 0.4), RED)
        for pt, info in ((p0, da), (p1, a)):
            _pill(d, pt[0], pt[1] + 30, info.get("etichetta", ""), lab, 1.0 if pt is p0 or prog >= 1 else 0)
        w.add(img)
    w.close()
    return path

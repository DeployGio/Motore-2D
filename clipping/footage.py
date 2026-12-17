"""Ricerca e download delle clip stock (Pixabay) e modello gratuito CLIP per giudicare le immagini.
Usato da animate._stock per le poche clip d'atmosfera."""
from __future__ import annotations

from pathlib import Path

import requests

from .config import env

PIXABAY_API = "https://pixabay.com/api/videos/"


# ---------------------------------------------------------------- ricerca

def _pixabay(query: str) -> list[dict]:
    r = requests.get(PIXABAY_API, params={"key": env("PIXABAY_API_KEY"), "q": query[:100],
                                          "per_page": 20, "safesearch": "true"}, timeout=30)
    r.raise_for_status()
    out = []
    for h in r.json().get("hits", []):
        if any(b in h.get("tags", "").lower() for b in ("green screen", "chroma", "greenscreen", "alpha")):
            continue  # sfondi verdi da scontornare: inutilizzabili così come sono
        sizes = h.get("videos", {})
        files = [{"link": v["url"], "width": v.get("width"), "height": v.get("height")}
                 for v in sizes.values() if v.get("url")]
        thumb = next((v.get("thumbnail") for k in ("tiny", "small", "medium", "large")
                      if (v := sizes.get(k)) and v.get("thumbnail")), None)
        out.append({"id": f"px{h['id']}", "duration": h.get("duration", 0), "files": files,
                    "thumb": thumb, "tags": h.get("tags", "")})
    return out


def _search(provider: str, query: str) -> list[dict]:
    try:
        return _pixabay(query)
    except requests.RequestException as e:
        print(f"Ricerca clip fallita per '{query}': {e}")
        return []


def _best_file(video: dict) -> dict | None:
    files = [f for f in video["files"] if min(f.get("height") or 0, f.get("width") or 0) >= 700]
    if not files:
        return None
    return min(files, key=lambda f: abs(max(f.get("height") or 0, f.get("width") or 0) - 1920))


# ---------------------------------------------------------------- scelta gratuita (CLIP)

_CLIP = {}


def clip_model():
    """Modello CLIP open source (gratuito, gira su GitHub). Caricato una volta sola."""
    if not _CLIP:
        from transformers import CLIPModel, CLIPProcessor
        name = "openai/clip-vit-base-patch32"
        _CLIP["m"], _CLIP["p"] = CLIPModel.from_pretrained(name).eval(), CLIPProcessor.from_pretrained(name)
    return _CLIP["m"], _CLIP["p"]


# ---------------------------------------------------------------- download

def _download(url: str, path: Path) -> None:
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(path, "wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)

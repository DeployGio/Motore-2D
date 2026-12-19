"""Confini delle regioni (Gio 19/12: "quando fai le regioni, in Italia o in un altro paese, devi delineare la regione").

clipping/regioni.json = regioni/stati/province di tutto il mondo (Natural Earth admin-1, semplificato; in Italia, Francia,
Spagna... le province sono unite nelle regioni). Per ogni tappa "locale" (scala paese, luogo1 con lon/lat) trova la regione
che contiene il punto (o, se il punto cade fuori, quella col nome uguale o la più vicina) e la passa a Remotion, che la
colora e ne disegna il contorno. Interruttore: montaggio.regioni_delineate nel config del canale.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

FILE = Path(__file__).with_name("regioni.json")


@lru_cache(maxsize=1)
def _feats() -> list[dict]:
    return json.loads(FILE.read_text(encoding="utf-8"))["features"]


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def _rings(geom: dict) -> list[list[list[list[float]]]]:
    """Lista di poligoni, ognuno lista di anelli."""
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def _in_ring(x: float, y: float, ring: list[list[float]]) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def _contains(geom: dict, lon: float, lat: float) -> bool:
    for poly in _rings(geom):
        if poly and _in_ring(lon, lat, poly[0]) and not any(_in_ring(lon, lat, h) for h in poly[1:]):
            return True
    return False


def _centro(geom: dict) -> tuple[float, float]:
    pts = [p for poly in _rings(geom) for p in (poly[0] if poly else [])]
    if not pts:
        return 0.0, 0.0
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def trova(nome: str, lon: float | None, lat: float | None) -> dict | None:
    """La regione della tappa: quella che contiene il punto; se il punto cade fuori (mare, coordinate a occhio), quella
    col nome uguale vicina, poi la più vicina entro ~1,5 gradi. Senza coordinate: solo il nome, se è unico."""
    fs = _feats()
    n = _norm(nome)
    same = [f for f in fs if n and _norm(f["properties"]["n"]) == n]
    if lon is None or lat is None:
        return same[0] if len(same) == 1 else None
    # prima il nome (anche "Friuli" per "Friuli-Venezia Giulia"), se la regione è vicina al punto: i confini semplificati
    # sbagliano sulle coste (Trieste cadeva in Slovenia)
    if len(n) >= 4:
        simili = [f for f in fs if _norm(f["properties"]["n"]).startswith(n) or n.startswith(_norm(f["properties"]["n"]))]
        near = sorted((f for f in (same or simili) if math.dist(_centro(f["geometry"]), (lon, lat)) < 4),
                      key=lambda f: math.dist(_centro(f["geometry"]), (lon, lat)))
        if near:
            return near[0]
    for f in fs:
        if _contains(f["geometry"], lon, lat):
            return f
    best = min(fs, key=lambda f: math.dist(_centro(f["geometry"]), (lon, lat)))
    return best if math.dist(_centro(best["geometry"]), (lon, lat)) < 1.5 else None


def aggiungi(seg: dict) -> None:
    """Mette in seg["regioni"] le regioni dei paesi toccati dalle tappe locali e in ogni tappa locale "regione" = nome."""
    paesi: set[str] = set()
    for st in seg.get("stops", []):
        if st.get("lon") is None and st.get("lat") is None:
            continue
        try:
            f = trova(st.get("name", ""), float(st.get("lon") or 0), float(st.get("lat") or 0))
        except Exception as e:  # mai bloccare il montaggio per un confine
            print(f"Regione di '{st.get('name')}' non trovata: {e}")
            f = None
        if f:
            st["regione"] = f["properties"]["n"]
            paesi.add(f["properties"]["c"])
            print(f"Regione: {st.get('name')} -> {f['properties']['n']} ({f['properties']['c']})")
    if paesi:
        seg["regioni"] = [f for f in _feats() if f["properties"]["c"] in paesi]

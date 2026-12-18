"""Montaggio con Remotion (React -> video): mappe vettoriali, molle, transizioni e sottotitoli animati.

Python prepara i materiali (immagini d'epoca, clip stock, voce + musica + effetti) e un file di
proprietà; Remotion disegna ogni fotogramma. Se Remotion non è disponibile, main.py torna al
montaggio Python (animate + render).
"""
from __future__ import annotations

import json
import random
import re
import shutil
import subprocess
from pathlib import Path

from . import animate

from .config import ROOT, VIDEO

TAPPE = {"tordesillas": "tordesillas", "liberta": "liberty", "torre_pisa": "pisa", "guerra_emu": "emu", "statura": "height", "terracotta": "terracotta", "sfera": "sphere", "medico_egizio": "physician", "statua": "statue", "elmo": "helmet", "schieramento": "battle", "ingranaggi": "gears",
         "macchina_analitica": "engine", "calendario": "calendar", "archibugio": "matchlock"}
OMINI: list = [None]  # blocco "omini" del copione in montaggio (lo imposta render)
SIMPLE = {"orologio", "navi", "fuoco", "bandiera"}  # restano animazioni Python, passate come clip


def _hex(rgb) -> str:
    return "#%02X%02X%02X" % tuple(rgb)


def _theme() -> dict:
    t = animate.THEMES[animate.CURRENT_THEME]
    return {"ink": _hex(t["INK"]), "gold": _hex(t["GOLD"]), "red": _hex(t["RED"]), "sea": _hex(t["SEA"]),
            "land": _hex(t["LAND"]), "landEdge": _hex(t["LAND_EDGE"]), "bg": _hex(t["BG"])}


def _photo(v: dict, run: Path, name: str) -> tuple[str, str] | None:
    """Cerca un'immagine d'epoca su Commons e la salva come jpg. Restituisce (percorso relativo, crediti)."""
    for q in [v.get("cerca", "")] + v.get("alternative", []):
        if not q:
            continue
        found = animate.commons_image(q, check=f"{q} {v.get('didascalia', '')}")
        if found:
            p = run / f"{name}.jpg"
            found[0].convert("RGB").save(p, quality=92)
            return f"run/{run.name}/{p.name}", f"Immagine: Wikimedia Commons, {found[1]}"
    return None


def _aspect(path: Path) -> float:
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.width / max(1, im.height)
    except Exception:
        return 1.0


# Unità di tempo o misura: per queste gli "omini" non hanno senso (es. 2.999 ANNI FA, 38 MINUTI).
_MISURE = re.compile(
    r"^(ANN[IO]|SECOL[IO]|GIORN[IO]|MES[EI]|SETTIMAN[AE]|ORA|ORE|MINUT[IO]|SECOND[IO]|KM|CHILOMETR[IO]|METR[IO]|"
    r"CHIL[IO]|KG|TONNELLAT[AE]|LITR[IO]|GRAD[IO]|EURO|LIRE|DOLLAR[IO]|FRANCH[IO]|MONET[AE]|FIORIN[IO]|STERLIN[AE]|"
    r"DUCAT[IO]|LASTR[AE]|PASS[IO]|PIED[IE]|MIGLI[AO]|VOLT|CALORIE|%|PER)$")


def _countable(label: str) -> bool:
    words = label.strip().split()
    return bool(words) and not _MISURE.match(words[0]) and "%" not in label


def _stock(scene: dict, run: Path, name: str, dur: float, queries: list[str] | None, rng: random.Random,
           min_score: float = 0.08):
    clip = animate._stock(scene, run / f"{name}.mp4", dur + 0.6, queries, min_score)
    if not clip:
        return None
    length = clip[1]
    offset = rng.uniform(0.3, max(0.3, length - dur - 0.6)) if length > dur + 1.5 else 0.0  # salta intro nere
    return {"type": "video", "src": f"run/{run.name}/{clip[0].name}", "offset": round(offset, 2)}, "Video: Pixabay"


def _title_from(v: dict, scene: dict) -> dict:
    righe = [r for r in v.get("righe", []) if r] or [w.upper() for w in scene["testo"].split()[:2]]
    return {"type": "title", "lines": [r.upper() for r in righe[:2]], "sub": v.get("sotto", "")}


def _visual(raw: dict, scene: dict, run: Path, name: str, dur: float, seed: int, rng: random.Random):
    """Un visual del copione -> (segmento Remotion, crediti, tipo effettivo)."""
    t = raw.get("tipo")
    v = animate.from_script(raw) if "luogo1" in raw else raw
    l1, l2 = raw.get("luogo1") or {}, raw.get("luogo2") or {}
    if t in ("mappa", "mappa_immagine"):
        seg = {"type": "map", "lon": l1.get("lon", 0), "lat": l1.get("lat", 0), "label": (l1.get("nome") or "").upper()}
        cred = "Mappa: Natural Earth (pubblico dominio)"
        if t == "mappa_immagine":
            ph = _photo(v, run, name)
            if ph:
                seg.update(photo=ph[0], caption=raw.get("didascalia", ""))
                cred += " · " + ph[1]
        return seg, cred
    if t == "rotta":
        return {"type": "route",
                "a": {"lon": l1.get("lon", 0), "lat": l1.get("lat", 0), "label": (l1.get("nome") or "").upper()},
                "b": {"lon": l2.get("lon", 0), "lat": l2.get("lat", 0), "label": (l2.get("nome") or "").upper()}}, \
            "Mappa: Natural Earth (pubblico dominio)"
    if t == "giro":
        stops = []
        for r in [x for x in raw.get("righe", []) if x][:5]:
            nome, _, nota = r.partition(":")
            stops.append({"name": nome.strip(), "note": nota.strip().upper()})
        return {"type": "tour", "stops": stops, "seed": seed % 8}, "Mappa: Natural Earth (pubblico dominio)"
    if t == "dipinto":
        ph = _photo(v, run, name)
        if ph:
            aspect = _aspect(run / f"{name}.jpg")
            # immagini molto larghe (papiri, battaglie, panorami): scorrono a tutta altezza invece di restare una striscia
            variant = "panorama" if aspect >= 2.2 else "card"  # Gio 14/12: immagini solo come cartoline che saltano fuori
            return {"type": "photo", "src": ph[0], "caption": raw.get("didascalia", ""),
                    "variant": variant, "aspect": round(aspect, 3), "seed": seed}, ph[1]
        return None
    if t == "video":
        return _stock(scene, run, name, dur, [raw.get("cerca", "")], rng)
    if t == "contatore":
        val = int(raw.get("valore") or 0)
        label = (raw.get("sotto") or "").upper()
        return {"type": "counter", "value": val, "label": label, "icons": val >= 100 and _countable(label)}, ""
    if t == "telegramma":
        righe = [r for r in raw.get("righe", []) if r]
        return {"type": "telegram", "header": (raw.get("sotto") or "MESSAGGIO").upper(),
                "lines": [r.upper() for r in righe[:5]] or [raw.get("sotto", "")]}, ""
    if t == "linea_tempo":
        r = [x for x in raw.get("righe", []) if x] + ["", ""]
        return {"type": "timeline", "from": r[0], "to": r[1], "title": raw.get("sotto", "")}, ""
    if t == "confronto":
        r = [x for x in raw.get("righe", []) if x] + ["", ""]
        return {"type": "compare", "left": r[0].upper(), "right": r[1].upper(), "title": raw.get("sotto", "")}, ""
    if t == "corona":  # rifatta in Remotion (14/12, Gio: la vecchia corona piatta non piaceva)
        r = [x for x in raw.get("righe", []) if x]
        return {"type": "crown", "title": (r[0] if r else "").upper(), "sub": raw.get("sotto", "")}, ""
    if t == "omini":  # motore generico "omini" (15/12): la tappa viene dal blocco "omini" del copione
        tappe = (OMINI[0] or {}).get("tappe") or []
        k = max(0, min(len(tappe) - 1, int(raw.get("valore") or 0))) if tappe else 0
        return {"type": "omini", "stage": k, "spec": tappe[k] if tappe else {}, "cast": (OMINI[0] or {}).get("personaggi") or {},
                "stile": (OMINI[0] or {}).get("stile") or ""}, ""
    if t in TAPPE:  # animazioni a tappe (14/12): "valore" = tappa
        r = [x for x in raw.get("righe", []) if x]
        did = (raw.get("didascalia") or "")
        return {"type": TAPPE[t], "stage": int(raw.get("valore") or 0), "title": (r[0] if r else "").upper(),
                "sub": raw.get("sotto", ""), "stamp": did.upper(), "notes": "music" in did.lower()}, ""
    if t == "falena":
        r = [x for x in raw.get("righe", []) if x]
        return {"type": "moth", "title": " ".join(r[:2]).upper()}, ""
    if t == "pannello":
        r = [x for x in raw.get("righe", []) if x]
        bug = any(k in (raw.get("didascalia") or "").lower() for k in ("falena", "insetto", "moth", "bug"))
        return {"type": "panel", "title": (r[0] if r else "").upper(), "sub": raw.get("sotto", ""),
                "n": int(raw.get("valore") or 0), "bug": bug, "stopped": bug}, ""
    if t in ("dettaglio", "vetrina"):
        ph = _photo(v, run, name)
        if not ph:
            return None
        aspect = round(_aspect(run / f"{name}.jpg"), 3)
        r = [x for x in raw.get("righe", []) if x]
        if t == "dettaglio":
            return {"type": "detail", "src": ph[0], "aspect": aspect, "x": float(l1.get("lon") or 50),
                    "y": float(l1.get("lat") or 50), "label": (l1.get("nome") or (r[0] if r else "")).upper(),
                    "caption": raw.get("didascalia", "")}, ph[1]
        return {"type": "showcase", "src": ph[0], "aspect": aspect, "title": raw.get("didascalia") or (r[0] if r else ""),
                "sub": raw.get("sotto", ""), "museum": (r[0] if r else "").upper()}, ph[1]
    if t == "pergamena":
        return {"type": "scroll", "header": raw.get("sotto", ""), "lines": [x for x in raw.get("righe", []) if x][:5],
                "sign": raw.get("didascalia", ""), "seal": (raw.get("didascalia") or "★")[:1].upper()}, ""
    if t in SIMPLE:
        p = run / f"{name}.mp4"
        res = animate.make(v, p, dur + 0.6, seed)
        if res:
            return {"type": "video", "src": f"run/{run.name}/{p.name}", "offset": 0}, res[1]
        return None
    return _title_from(raw, scene), ""


_REMBG = [None]
PERSONE = [False]  # il video parla di persone (cantanti, sportivi, personaggi): le foto di persone sono giuste


def _cutout(im):
    """Gio 15/12: "a volte niente adesivo, solo la persona/l'oggetto": toglie lo sfondo (rembg, modello u2net, gratis).
    Restituisce un'immagine RGBA rifilata, o None se il ritaglio non è venuto bene."""
    try:
        if _REMBG[0] is None:
            from rembg import new_session
            _REMBG[0] = new_session("u2net")
        from rembg import remove
        cut = remove(im.convert("RGB"), session=_REMBG[0])
    except Exception as e:
        print(f"Ritaglio non disponibile: {e}")
        return None
    a = cut.getchannel("A")
    box = a.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not box:
        return None
    filled = sum(1 for v in a.getdata() if v > 128) / (cut.width * cut.height)
    if filled < 0.06 or filled > 0.9:  # quasi vuoto o sfondo non tolto: meglio la foto normale
        return None
    cut = cut.crop(box)
    cut.thumbnail((640, 640))
    return cut


INQUADRATURA = [""]  # Gio 18/12 (attrezzo, config montaggio.inquadratura): "volto" = quadrato centrato sulla faccia, mai teste tagliate
COPERTINA_ADESIVI = [0]  # Gio 18/12 (attrezzo, config montaggio.copertina_adesivi): quante foto degli adesivi in copertina (1-4)
POPUP_DOPO_VOLO = [False]  # Gio 18/12 (attrezzo, config montaggio.popup_dopo_volo): l'adesivo esce solo quando la camera è arrivata


def _volto(im: Image.Image):
    """La faccia più grande nella foto (x, y, w, h), con il rilevatore YuNet di OpenCV (modello da 230 kB
    scaricato una volta in ~/.u2net, la cartella dei modelli già in cache nel workflow), o None."""
    try:
        import cv2
        import numpy as np
        import requests
        model = Path.home() / ".u2net" / "face_detection_yunet_2023mar.onnx"
        if not model.exists():
            model.parent.mkdir(parents=True, exist_ok=True)
            r = requests.get("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/"
                             "face_detection_yunet_2023mar.onnx", timeout=60)
            r.raise_for_status()
            model.write_bytes(r.content)
        a = cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)
        k = min(1.0, 900 / max(a.shape[:2]))
        if k < 1:
            a = cv2.resize(a, (int(a.shape[1] * k), int(a.shape[0] * k)))
        det = cv2.FaceDetectorYN.create(str(model), "", (a.shape[1], a.shape[0]), 0.75)
        _, fs = det.detect(a)
        if fs is None or len(fs) == 0:
            return False  # nessuna faccia
        x, y, w, h = max(fs, key=lambda f: f[2] * f[3])[:4]
        if w * h < (min(a.shape[:2]) * 0.05) ** 2:
            return False  # faccia minuscola (folla, tribuna): non conta
        return x / k, y / k, w / k, h / k
    except Exception as e:  # rilevatore non disponibile: non si scarta la foto, si ritaglia come prima
        print(f"Ricerca del volto non riuscita: {e}")
        return None


def _quadrato_migliore(im: Image.Image, persona: bool = False) -> Image.Image:
    """Quadrato per l'adesivo: centrato sulla faccia se c'è (testa e spalle, niente teste tagliate);
    senza faccia, per le persone si tiene la parte alta della foto, per le cose il centro."""
    W0, H0 = im.size
    f = _volto(im)
    if f:  # (x, y, w, h); False = nessuna faccia, None = rilevatore non disponibile
        x, y, w, h = f
        side = min(min(W0, H0), max(w * 2.8, h * 2.8))
        cx, cy = x + w / 2, y + h / 2 + h * 0.45  # la faccia un po' sopra il centro: si vedono anche le spalle
    else:
        side = min(W0, H0)
        cx = W0 / 2
        cy = (side / 2 + (H0 - side) * 0.12) if persona else H0 / 2
    left = max(0, min(W0 - side, cx - side / 2))
    top = max(0, min(H0 - side, cy - side / 2))
    return im.crop((int(left), int(top), int(left + side), int(top + side)))


def _sticker(el: dict, run: Path, name: str, ritaglio: bool = False) -> tuple[str, str, bool] | None:
    """Adesivo di un elemento. Gio 18/12: se c'è un pacchetto del montaggio precedente (clipping/pacchetto.py)
    e l'elemento non è cambiato, riusa la stessa foto invece di cercarla di nuovo."""
    from . import pacchetto
    chiave = f"{ritaglio}|{INQUADRATURA[0]}" if INQUADRATURA[0] else ritaglio
    hit = pacchetto.riusa_foto(el, chiave, run, name)
    if hit:
        return hit
    st = _sticker_cerca(el, run, name, ritaglio)
    if st:
        pacchetto.salva_foto(el, chiave, run, st)
    return st


def _sticker_cerca(el: dict, run: Path, name: str, ritaglio: bool = False) -> tuple[str, str, bool] | None:
    """Mappamondo: foto libera (anche moderna) di un elemento, ritagliata quadrata per l'adesivo
    (o scontornata, senza sfondo, se lo stile del video è "ritaglio").
    Attrezzi del 18/12 (spenti se il copione non li usa): "file": "File:Nome esatto.jpg" prende proprio quella foto
    di Commons; "nel_titolo": "Lautaro Martínez" accetta solo foto col nome nel titolo del file (persone precise)."""
    found_ok = None
    first = None  # 15/12 sera: se nessuna foto si scontorna bene, meglio la prima foto giusta in riquadro che una lettera
    # formula B: niente ricerca col nome italiano ("casetta" trovava un paesino), solo le ricerche scritte nel copione
    fonti = ([("file", el["file"])] if el.get("file") else []) + [("cerca", q) for q in [el.get("cerca", "")] + list(el.get("alternative", [])) + ([] if FORMULA[0] == "B" or el.get("nel_titolo") else [el.get("nome", "")])]
    for tipo_fonte, q in fonti:
        if not q:
            continue
        if tipo_fonte == "file":
            found = animate.commons_file(q)
        else:
            found = animate.commons_image(q, max_year=0, check=el.get("nome") or q, persone=PERSONE[0] or bool(el.get("persona")),
                                          nel_titolo=el.get("nel_titolo", ""))
        if found:
            first = first or found
            if ritaglio:
                cut = _cutout(found[0])
                if cut is not None:
                    p = run / f"{name}.png"
                    cut.save(p)
                    return f"run/{run.name}/{p.name}", f"Immagine: Wikimedia Commons, {found[1]}", True
            elif INQUADRATURA[0] == "volto" and (PERSONE[0] or el.get("persona") or el.get("nel_titolo")) and _volto(found[0]) is False:
                print(f"Adesivo '{el.get('nome')}': nella foto non si vede il volto, provo la ricerca dopo")
                continue  # Gio 18/12: per le persone serve una foto dove si vede la faccia (la prima resta di riserva)
            else:
                found_ok = found
                break
    found = found_ok or first
    if found:
        im = found[0].convert("RGB")
        if INQUADRATURA[0] == "volto":
            im = _quadrato_migliore(im, persona=bool(PERSONE[0] or el.get("persona") or el.get("nel_titolo")))
        else:
            side = min(im.size)
            left, top = (im.width - side) // 2, max(0, (im.height - side) // 2)
            im = im.crop((left, top, left + side, top + side))
        im = im.resize((640, 640))
        p = run / f"{name}.jpg"
        im.save(p, quality=90)
        return f"run/{run.name}/{p.name}", f"Immagine: Wikimedia Commons, {found[1]}", False
    return None


def _word_time(words: list[dict], label: str, t0: float, t1: float) -> float | None:
    """Quando la voce dice il nome dell'elemento (prima parola significativa), tra t0 e t1."""
    norm = lambda x: re.sub(r"[^a-zà-ÿ0-9]", "", re.split(r"['’]", x.lower())[-1])  # l'unicorno -> unicorno
    keys = [norm(w) for w in label.split() if len(norm(w)) > 2] or [norm(label)]
    for w in words or []:
        if t0 - 0.05 <= w["start"] < t1 and norm(w["word"]) and any(norm(w["word"]).startswith(k[:5]) for k in keys):
            return w["start"]
    return None


FORME = ["cerchio", "cartolina", "quadrato", "bolla", "ritaglio"]
STILE = [""]  # impostato da main dal campo "stile" del copione (solo per il video test)
STILE_VIDEO = [""]  # forma scelta per il video in corso (Gio 15/12: varia da video a video, si misura quale va meglio)
FORMULA = [""]  # "B" = formula B (Gio 15/12 sera, video test): fino a 5 elementi per tappa, prima immagine a 0,2 s
PRESENTAZIONE = [""]  # "elenco", "quiz", "vero o falso"...: sceglie lo stile della copertina
ATLANTE = [False]  # True per i canali "atlante" (Mappamondo): impostato da render() dal config


def _atlas_stop(s: dict, end: float, raw: dict, run: Path, idx: int, words: list[dict], credits: list[str]) -> dict:
    l1 = raw.get("luogo1") or {}
    els = raw.get("elementi") or [{"nome": r, "cerca": r} for r in raw.get("righe", []) if r]
    maxe = 5 if FORMULA[0] == "B" else 4
    n = max(1, len(els[:maxe]))
    first = s["start"] + min(0.9, (end - s["start"]) * 0.4)
    items = []
    for k, el in enumerate(els[:maxe]):
        st = None
        try:
            st = _sticker(el, run, f"a{idx:02d}_{k}", ritaglio=STILE_VIDEO[0] == "ritaglio")
        except Exception as e:
            print(f"Adesivo '{el.get('nome')}' non riuscito: {e}")
        if st:
            credits.append(st[1])
        t = _word_time(words, el.get("nome", ""), s["start"], end) or first + k * (end - first) / (n + 0.5)
        if POPUP_DOPO_VOLO[0]:  # come in Globe.tsx: volo di 1 s alla prima tappa, 0,55 s (partenza 0,18 s prima) alle altre
            dur = end - s["start"]
            arrivo = min(1.0, dur * 0.4) if idx == 0 else min(0.55, dur * 0.35) - 0.18
            t = max(t, s["start"] + arrivo + 0.08 + k * 0.25)
        if FORMULA[0] == "B" and idx == 0 and k == 0:
            t = min(t, s["start"] + 1.0)  # formula B: la prima immagine arriva appena il globo atterra sul paese (1 s)
        # entrate a rotazione (Gio 14/12: "varia"): dal nulla, dal cielo, girando, dalla camera; il copione può sceglierla
        anim = el.get("anim") or ["pop", "drop", "grande", "spin", "zoom"][(idx * 3 + k) % 5]
        if FORMULA[0] == "B" and not el.get("anim"):
            anim = "grande" if (idx == 0 and k == 0) else ["pop", "drop", "spin"][(idx + k) % 3]  # entrate rapide, il ritmo non si ferma
        items.append({"label": el.get("nome", ""), "src": st[0] if st else "", "cut": bool(st and st[2]), "t": round(t - s["start"], 3), "anim": anim,
                      "nota": (el.get("nota") or "")[:18]})
    stop = {"name": l1.get("nome", ""), "t0": 0.0, "t1": round(end - s["start"], 3), "items": items}
    if l1.get("lon") or l1.get("lat"):
        stop.update(lon=l1.get("lon"), lat=l1.get("lat"))
    if raw.get("valore"):
        stop["span"] = float(raw["valore"])  # zoom manuale (gradi visibili), per regioni o paesi piccoli
    return stop


def build_segments(timed: list[dict], run: Path, words: list[dict] | None = None) -> tuple[list[dict], list[str], list[dict], list[dict]]:
    """Prepara i visual di tutte le scene. Restituisce (segmenti Remotion, crediti, problemi, segmenti per anteprima)."""
    segs, credits, issues, plain = [], [], [], []
    STILE_VIDEO[0] = STILE[0] if STILE[0] in FORME else random.choice(FORME)
    rng = random.Random(len(timed) * 7 + int(timed[-1]["end"] * 10))
    for i, s in enumerate(timed):
        end = timed[i + 1]["start"] if i + 1 < len(timed) else s["end"] + 0.6
        visuals = s.get("visuals") or [{"tipo": "titolo", "righe": s["testo"].split()[:2]}]
        if visuals[0].get("tipo") == "atlante":
            # Mappamondo: le scene "atlante" di fila diventano UN solo segmento con camera continua
            stop = _atlas_stop(s, end, visuals[0], run, i, words or [], credits)
            if segs and segs[-1]["type"] == "atlas" and abs(segs[-1]["end"] - s["start"]) < 0.01:
                a = segs[-1]
            else:
                # Gio 15/12: la forma degli adesivi cambia da video a video (il copione può sceglierla con "stile")
                stile = STILE_VIDEO[0]
                a = {"type": "atlas", "stops": [], "seed": i + random.randint(0, 50), "start": round(s["start"], 3), "end": round(s["start"], 3),
                     "stile": stile, "formula": FORMULA[0]}
                print(f"Stile adesivi: {stile}")
                segs.append(a)
                plain.append({"start": a["start"], "end": a["end"], "duration": 0, "testo": f"[atlante] {s['testo']}", "atlas": a})
            off = s["start"] - a["start"]
            stop["t0"] = round(off, 3)
            stop["t1"] = round(off + stop["t1"], 3)
            for it in stop["items"]:
                it["t"] = round(off + it["t"], 3)
            if s.get("timer"):  # quiz: orologio durante la pausa prima della risposta
                stop["timer"] = [[round(p[0] - a["start"], 3), round(p[1] - a["start"], 3)] + list(p[2:3]) for p in s["timer"]]
            a["stops"].append(stop)
            a["end"] = round(end, 3)
            plain[-1]["end"] = a["end"]
            plain[-1]["duration"] = a["end"] - a["start"]
            print(f"Scena {i + 1}: atlante -> {stop['name']} ({len(stop['items'])} elementi)")
            continue
        part = (end - s["start"]) / len(visuals)
        for j, raw in enumerate(visuals):
            name, seed = f"v{i:02d}_{j}", i * 10 + j
            res = None
            try:
                res = _visual(raw, s, run, name, part, seed, rng)
            except Exception as e:
                print(f"Visual '{raw.get('tipo')}' non riuscito: {e}")
            if raw.get("tipo") == "dipinto" and not res:
                issues.append({"tipo": "dipinto", "query": raw.get("cerca", ""), "scena": s["testo"][:80]})
            if not res and raw.get("tipo") == "video":
                # riserva: clip stock solo se CLIP la trova MOLTO coerente, altrimenti meglio una scritta giusta.
                # Un "dipinto" non trovato NON diventa mai una clip a caso (Gio 13/12: coerenza prima di tutto)
                res = _stock(s, run, name + "_r", part, [raw.get("cerca", "")], rng, min_score=0.13)
            if not res:
                fb = dict(raw)
                if not [r for r in raw.get("righe", []) if r] and raw.get("didascalia"):
                    fb["righe"] = [raw["didascalia"]]
                res = (_title_from(fb, s), "")
            seg, cred = res
            seg.update(start=round(s["start"] + j * part, 3), end=round(s["start"] + (j + 1) * part, 3))
            segs.append(seg)
            if cred:
                credits.append(cred)
            plain.append({"start": seg["start"], "end": seg["end"], "duration": part, "stops": seg.get("stops"), "stage": seg.get("stage"), "spec": seg.get("spec"),
                          "testo": f"[{raw.get('tipo')}] {s['testo']}" if j == 0 else f"[{raw.get('tipo')}]"})
            print(f"Scena {i + 1}.{j + 1}: {raw.get('tipo')} -> {seg['type']} {cred}")
    return segs, list(dict.fromkeys(credits)), issues, plain


def caption_groups(words: list[dict], max_words: int = 3, max_chars: int = 20) -> list[dict]:
    groups, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or sum(len(x["word"]) + 1 for x in cur) + len(w["word"]) > max_chars):
            groups.append(cur)
            cur = []
        cur.append(w)
        if w["word"].rstrip("\"'»”)").endswith((".", ",", ":", ";", "?", "!", "…")):
            groups.append(cur)  # la riga si chiude con la frase: niente "VIOLA. LE"
            cur = []
    if cur:
        groups.append(cur)
    out = []
    for gi, g in enumerate(groups):
        e = g[-1]["end"]
        if gi + 1 < len(groups):
            e = min(groups[gi + 1][0]["start"], e + 0.4)
        out.append({"s": round(g[0]["start"], 3), "e": round(max(e, g[0]["start"] + 0.1), 3),
                    "words": [{"t": w["word"].upper(), "s": round(w["start"], 3), "e": round(w["end"], 3)} for w in g]})
    return out


_GENERIC = {"title", "counter", "compare", "timeline", "telegram", "video", "photo", "flag", "parchment"}


def _cover_frame(segs: list[dict], out: Path, browser: str | None) -> str:
    """Gio 14/12: la copertina deve mostrare il soggetto del titolo. Sfondo = un fotogramma dell'animazione
    principale della storia (la più lunga fra quelle su misura), senza sottotitoli."""
    story = [s for s in segs if s["type"] not in _GENERIC]
    if not story:
        return ""
    seg = max(story, key=lambda s: s["end"] - s["start"])
    # Gio 18/12: in copertina i protagonisti dell'animazione principale (es. Crips e Bloods), non una tappa qualsiasi:
    # il copione sceglie la tappa con "omini": {"copertina_tappa": N}
    want = (OMINI[0] or {}).get("copertina_tappa")
    if want is not None:
        seg = next((s for s in segs if s["type"] == "omini" and s.get("stage") == want), seg)
    t = seg["start"] + 0.75 * (seg["end"] - seg["start"])
    if COPERTINA_ADESIVI[0] and seg["type"] == "atlas":
        t = seg["start"] + 0.25  # con le foto in primo piano: sfondo = globo dell'apertura, senza adesivi doppi dietro
    rel = f"run/{out.name}/cover_bg.jpg"  # dentro public/, così Cover la legge con staticFile
    props = json.loads((out / "props.json").read_text())
    props["captions"] = []
    pf = out / "cover_bg_props.json"
    pf.write_text(json.dumps(props, ensure_ascii=False))
    cmd = ["npx", "remotion", "still", "src/index.ts", "Short", str((VIDEO / "public" / rel).resolve()),
           f"--props={pf.resolve()}", f"--frame={int(t * 30)}", "--jpeg-quality=90", "--log=warn"]
    if browser:
        cmd.append(f"--browser-executable={browser}")
    try:
        subprocess.run(cmd, cwd=VIDEO, check=True, timeout=300)
        print(f"Sfondo copertina: {seg['type']} a {t:.1f} s")
        return rel
    except Exception as e:
        print(f"Sfondo copertina dall'animazione non riuscito: {e}")
        return ""


COVER_TAG = {"storia": "STORIA VERA", "crimine": "CASO VERO", "relax": "STORIA BUFFA"}


def cover(segs: list[dict], lines: list[str], out: Path, browser: str | None = None, stile: str = "storia") -> Path:
    """Copertina 9:16: la prima immagine d'epoca del video + 2 righe enormi. Salvata in out/copertina.jpg."""
    img = _cover_frame(segs, out, browser) or next((s["src"] for s in segs if s["type"] == "photo"), None) or \
        next((s["photo"] for s in segs if s.get("photo")), "")
    lines = [l for l in lines if l] or ["STORIA", "VERA"]
    if len(lines) > 2:  # parole sciolte (dal titolo): due righe bilanciate
        h = (len(lines) + 1) // 2
        lines = [" ".join(lines[:h]), " ".join(lines[h:])]
    if ATLANTE[0]:  # Mappamondo: copertina per format
        fmt = {"vero o falso": "vero_falso", "quiz": "indovina", "indovina": "indovina"}.get(PRESENTAZIONE[0], "classico")
        props = {"image": img, "lines": lines, "tag": "GIRO DEL MONDO", "theme": _theme(), "format": fmt}  # Gio 16/12: copertina per format
        if COPERTINA_ADESIVI[0]:  # Gio 18/12: in copertina i protagonisti (foto degli adesivi), non solo la mappa
            srcs = []
            for sg in segs:
                for st in sg.get("stops") or []:
                    for it in st.get("items") or []:
                        if it.get("src") and not it.get("cut") and it["src"] not in srcs:
                            srcs.append(it["src"])
            if srcs:
                k = min(COPERTINA_ADESIVI[0], 4, len(srcs))
                step = len(srcs) / k  # sparsi nel video, non solo i primi
                props["adesivi"] = [srcs[int(i * step)] for i in range(k)]
    else:  # storia: una copertina diversa per ogni fascia
        stile = stile if stile in COVER_TAG else "storia"  # Gio 15/12 notte: una copertina diversa per ogni fascia
        props = {"image": img, "lines": lines, "tag": COVER_TAG[stile], "theme": _theme(), "stile": stile}
    pfile = out / "cover_props.json"
    pfile.write_text(json.dumps(props, ensure_ascii=False))
    path = out / "copertina.jpg"
    cmd = ["npx", "remotion", "still", "src/index.ts", "Cover", str(path.resolve()), f"--props={pfile.resolve()}",
           "--jpeg-quality=85", "--log=warn"]
    if browser:
        cmd.append(f"--browser-executable={browser}")
    subprocess.run(cmd, cwd=VIDEO, check=True, timeout=300)
    print(f"Copertina creata: {path}")
    return path


def available() -> bool:
    return (VIDEO / "node_modules" / "@remotion" / "cli").exists() and shutil.which("npx") is not None


def render(cfg: dict, timed: list[dict], words: list[dict], voice: Path, out: Path, browser: str | None = None,
           cover_lines: list[str] | None = None, omini: dict | None = None, fascia: str = "storia"):
    """Crea il video con Remotion. Restituisce (video, segmenti per anteprima, crediti, problemi)."""
    print(f"Tema colori: {animate.set_theme()}")
    animate._WM_WAITED[0] = 0.0
    OMINI[0] = omini
    from .config import tipo
    ATLANTE[0] = tipo(cfg) == "atlante"
    INQUADRATURA[0] = str(cfg.get("montaggio", {}).get("inquadratura") or "")
    POPUP_DOPO_VOLO[0] = bool(cfg.get("montaggio", {}).get("popup_dopo_volo"))
    COPERTINA_ADESIVI[0] = int(cfg.get("montaggio", {}).get("copertina_adesivi") or 0)
    run = VIDEO / "public" / "run" / out.name
    shutil.rmtree(run, ignore_errors=True)
    run.mkdir(parents=True)
    try:
        segs, credits, issues, plain = build_segments(timed, run, words)
        # Gio 18/12 (attrezzo, da Storia): finale che si riavvolge fino al primo fotogramma (copione: "omini": {"riavvolgi": true})
        rew = 2.2 if (omini or {}).get("riavvolgi") else 0.0
        fx = None
        try:
            from . import sfx
            fx = sfx.build(plain, timed[-1]["end"] + 0.6 + rew, out, riavvolgi=(timed[-1]["end"] + 0.45) if rew else None)
        except Exception as e:
            print(f"Effetti sonori non creati: {e}")
        from . import render as ff
        audio, total = ff.mix_audio(cfg, voice, out, fx, coda=rew)
        shutil.copy(audio, run / "audio.wav")
        props = {"duration": round(total, 2), "audio": f"run/{run.name}/audio.wav", "theme": _theme(),
                 "countries": "countries.json", "segments": segs, "captions": caption_groups(words)}
        if rew:
            segs[-1]["end"] = round(total, 2)
            props["riavvolgi"] = {"da": round(timed[-1]["end"] + 0.45, 2), "a": round(total, 2), "verso": 1.05}
        pfile = out / "props.json"
        pfile.write_text(json.dumps(props, ensure_ascii=False))
        video = out / "video.mp4"
        cmd = ["npx", "remotion", "render", "src/index.ts", "Short", str(video.resolve()),
               f"--props={pfile.resolve()}", "--log=warn"]
        conc = cfg.get("montaggio", {}).get("remotion_concorrenza")
        if conc:
            cmd.append(f"--concurrency={conc}")
        if browser:
            cmd.append(f"--browser-executable={browser}")
        subprocess.run(cmd, cwd=VIDEO, check=True, timeout=60 * 40)
        try:
            cover(segs, cover_lines or [], out, browser, fascia)
        except Exception as e:  # la copertina non deve mai bloccare il video
            print(f"Copertina non creata: {e}")
        return video, plain, credits, issues
    finally:
        shutil.rmtree(run, ignore_errors=True)

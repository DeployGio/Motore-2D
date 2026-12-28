"""Montaggio con Remotion (React -> video): mappe vettoriali, molle, transizioni e sottotitoli animati.

Python prepara i materiali (immagini d'epoca, clip stock, voce + musica + effetti) e un file di
proprietà; Remotion disegna ogni fotogramma. Se Remotion non è disponibile, main.py torna al
montaggio Python (animate + render).
"""
from __future__ import annotations

import json
import os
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


_REMBG: dict = {}
TRASPARENTE = [False]  # Gio 22/12: montaggio.foto_trasparenti -> foto sempre scontornate, si provano più foto finché una viene bene
HD = [False]  # Gio 22/12: montaggio.foto_hd -> foto grandi e nitide, fotogrammi con meno compressione
PERSONE = [False]  # il video parla di persone (cantanti, sportivi, personaggi): le foto di persone sono giuste


def _scontorna(im, modello: str):
    if _REMBG.get(modello) is None:
        from rembg import new_session
        _REMBG[modello] = new_session(modello)
    from rembg import remove
    return remove(im.convert("RGB"), session=_REMBG[modello])


def _sfumato(cut) -> float:
    """Quanta parte del soggetto e mezza trasparente (0-1): tanta = il ritaglio ha sbagliato (piatti bianchi, vetro)."""
    h = cut.getchannel("A").histogram()
    return sum(h[40:215]) / max(1, sum(h[40:]))


def _cutout(im, bordo: bool = True, severo: bool = True):
    """Gio 15/12: "a volte niente adesivo, solo la persona/l'oggetto": toglie lo sfondo (rembg, gratis).
    Restituisce un'immagine RGBA rifilata, o None se il ritaglio non e venuto bene."""
    try:
        if TRASPARENTE[0]:
            # Gio 22/12: due modelli, si tiene il ritaglio piu netto; se restano veli mezzi trasparenti la foto si scarta
            cut = min((_scontorna(im, m) for m in ("isnet-general-use", "u2net")), key=_sfumato)
            if severo and _sfumato(cut) > 0.14:
                print(f"Controllo: ritaglio sfumato ({_sfumato(cut):.2f}), cerco un'altra immagine")
                return None
            cut.putalpha(cut.getchannel("A").point(lambda v: max(0, min(255, (v - 90) * 4))))  # bordi netti, niente aloni
        else:
            cut = _scontorna(im, "u2net")
    except Exception as e:
        print(f"Ritaglio non disponibile: {e}")
        return None
    a = cut.getchannel("A")
    box = a.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not box:
        return None
    # CONTROLLO (Gio 19/12, mai immagini tagliate): se il soggetto tocca il bordo in alto o entrambi i lati,
    # nella foto originale era già tagliato -> si scarta e si prova la ricerca successiva
    m = 3
    if CONTROLLI[0] and bordo and (box[1] <= m or (box[0] <= m and box[2] >= cut.width - m)):
        print("Controllo: soggetto tagliato dal bordo della foto, cerco un'altra immagine")
        return None
    filled = sum(1 for v in a.getdata() if v > 128) / (cut.width * cut.height)
    if filled < 0.06 or filled > 0.9:  # quasi vuoto o sfondo non tolto: meglio la foto normale
        return None
    cut = cut.crop(box)
    lato = 1200 if HD[0] else 640
    cut.thumbnail((lato, lato))
    return cut


def _trasparente(el: dict, run: Path, name: str) -> tuple[str, str, bool] | None:
    """Gio 22/12 (attrezzo montaggio.foto_trasparenti): prova tutte le foto giuste di ogni ricerca finché una si scontorna
    intera; se sono tutte tagliate dal bordo, scontorna comunque la migliore. None = nessuna foto scontornabile."""
    prime = []
    for q in [q for q in [el.get("cerca", "")] + list(el.get("alternative", [])) if q]:
        for im, cred in animate.commons_image(q, max_year=0, check=el.get("cerca") or q, persone=PERSONE[0] or bool(el.get("persona")), tutte=True) or []:  # in inglese CLIP sceglie meglio
            prime.append((im, cred))
            cut = _cutout(im, bordo=el.get("bordo", True) is not False)  # copione "bordo": false = va bene anche se tocca il bordo della foto
            if cut is not None:
                print(f"Ritaglio '{el.get('nome')}': {cred} {cut.size}")
                return _salva_ritaglio(cut, cred, run, name)
    for im, cred in prime:
        cut = _cutout(im, bordo=False, severo=False)
        if cut is not None:
            print(f"Ritaglio '{el.get('nome')}': {cred} {cut.size}, ripiego: guarda il fotogramma")
            return _salva_ritaglio(cut, cred, run, name)
    return None


def _salva_ritaglio(cut, cred: str, run: Path, name: str) -> tuple[str, str, bool]:
    p = run / f"{name}.png"
    cut.save(p)
    return f"run/{run.name}/{p.name}", f"Immagine: Wikimedia Commons, {cred}", True


def _sticker(el: dict, run: Path, name: str, ritaglio: bool = False) -> tuple[str, str, bool] | None:
    """Mappamondo: foto libera (anche moderna) di un elemento, ritagliata quadrata per l'adesivo
    (o scontornata, senza sfondo, se lo stile del video è "ritaglio")."""
    tried_ai = False
    if ritaglio and TRASPARENTE[0]:
        st = _trasparente(el, run, name)
        if st:
            return st
        print(f"CONTROLLO SENZA RITAGLIO: '{el.get('nome')}' -> foto nel riquadro, cambia 'cerca' nel copione")
    first = None  # 15/12 sera: se nessuna foto si scontorna bene, meglio la prima foto giusta in riquadro che una lettera
    # formula B: niente ricerca col nome italiano ("casetta" trovava un paesino), solo le ricerche scritte nel copione
    for q in [el.get("cerca", "")] + list(el.get("alternative", [])) + ([] if FORMULA[0] == "B" else [el.get("nome", "")]):
        if not q:
            continue
        found = animate.ai_image(el.get("disegno") or q, STILE_AI[0], seed=abs(hash(name)) % 997, check=el.get("cerca") or el.get("nome") or q) if FOTO[0] == "ai" and not tried_ai else None
        tried_ai = True  # il disegno AI si prova una volta sola per elemento (stesso prompt), poi le foto
        found = found or (animate.pixabay_image(q, check=el.get("nome") or q, persone=PERSONE[0] or bool(el.get("persona"))) if FOTO[0] in ("pixabay", "ai") else None)
        found = found or animate.commons_image(q, max_year=0, check=el.get("nome") or q, persone=PERSONE[0] or bool(el.get("persona")))
        if found:
            first = first or found
            if ritaglio:
                cut = _cutout(found[0], bordo=not found[1].startswith("Illustrazione"))  # i disegni AI sono interi per costruzione
                if cut is not None:
                    p = run / f"{name}.png"
                    cut.save(p)
                    return f"run/{run.name}/{p.name}", (found[1] if found[1].startswith(("Pixabay", "Illustrazione")) else f"Immagine: Wikimedia Commons, {found[1]}"), True
            else:
                break
    found = first
    if found:
        im = found[0].convert("RGB")
        if CONTROLLI[0] and max(im.size) / min(im.size) > 1.3:
            # CONTROLLO (Gio 19/12, immagini sempre intere): foto molto larga o alta -> non si taglia,
            # sta intera al centro e il resto del quadrato è la stessa foto ingrandita e sfocata
            from PIL import ImageFilter
            side = min(im.size)
            bg = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width - side) // 2 + side, (im.height - side) // 2 + side))
            bg = bg.resize((640, 640)).filter(ImageFilter.GaussianBlur(18))
            fg = im.copy()
            fg.thumbnail((600, 600))
            bg.paste(fg, ((640 - fg.width) // 2, (640 - fg.height) // 2))
            im = bg
            print(f"Controllo: foto {found[0].size} messa intera senza tagli")
        else:
            side = min(im.size)
            left, top = (im.width - side) // 2, max(0, (im.height - side) // 2)
            im = im.crop((left, top, left + side, top + side)).resize((640, 640))
        p = run / f"{name}.jpg"
        im.save(p, quality=90)
        return f"run/{run.name}/{p.name}", (found[1] if found[1].startswith(("Pixabay", "Illustrazione")) else f"Immagine: Wikimedia Commons, {found[1]}"), False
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
FORME_A_RICHIESTA = ["pellicola"]  # Gio 19/12: solo se il copione la chiede (stile), mai a caso
STILE = [""]  # impostato da main dal campo "stile" del copione (solo per il video test)
STILE_VIDEO = [""]  # forma scelta per il video in corso (Gio 15/12: varia da video a video, si misura quale va meglio)
FORMULA = [""]  # "B" = formula B (Gio 15/12 sera, video test): fino a 5 elementi per tappa, prima immagine a 0,2 s
PRESENTAZIONE = [""]  # "elenco", "quiz", "vero o falso"...: sceglie lo stile della copertina
CENTRATO = [False]  # Gio 19/12 (Mappamondo): montaggio.atlante_centrato -> adesivi grandi al centro dello schermo, voli più calmi
REGIONI = [False]  # Gio 19/12: montaggio.regioni_delineate -> nelle tappe per regioni si colora e si disegna la regione
NOTA_DOPO = [False]  # Gio 19/12: montaggio.nota_dopo_verdetto -> nel vero o falso/quiz l'etichetta gialla esce solo dopo la risposta
UNO = [False]  # Gio 19/12: copione "una_alla_volta" -> una sola foto per volta, grande e al centro
FOTO = [""]  # Gio 19/12: copione "foto": "pixabay" -> prima Pixabay (foto professionali), poi Commons
INSIEME = [False]  # Gio 21/12: copione con "una_alla_volta": false -> nel cartografo gli elementi della tappa si vedono tutti insieme
FLUIDA = [False]  # Gio 21/12: copione "camera_fluida" -> voli più lunghi e morbidi, camera ferma sul paese mentre escono gli elementi
CARTO = [False]  # Gio 19/12: copione "cartografo": paese a tutto schermo, nome gigante, una immagine grande, sottotitoli parola per parola
CONTROLLI = [False]  # Gio 19/12: controlli di qualità (attrezzo, li accende il canale con montaggio.controlli o il copione con "controlli")
DOMANDA = [""]  # Gio 20/12: copione "domanda_finale" -> scritta finale a tema con il mappamondo che si allontana
STILE_AI = [""]  # stile delle illustrazioni AI (copione "stile_immagini")
COPERTINA_TAG = [None]  # Gio 27/12: copione "copertina_etichetta" -> scritta del bollino in alto ("" = niente bollino)
COPERTINA_T = [None]  # Gio 27/12: copione "copertina_secondo" -> fotogramma della copertina a quel secondo (se no 75%)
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
        elif CONTROLLI[0]:
            # CONTROLLO (Gio 21/12, errore ricorrente): mai un riquadro vuoto col nome al posto della foto.
            # L'elemento si toglie; chi scrive il copione legge "FOTO MANCANTE" nel log della prova e cambia paese.
            print(f"CONTROLLO FOTO MANCANTE: '{el.get('nome')}' ({l1.get('nome', '')}) -> elemento tolto, cambia paese nel copione")
            continue
        wt = _word_time(words, el.get("nome", ""), s["start"], end) or (_word_time(words, el.get("cerca", ""), s["start"], end) if CONTROLLI[0] else None)
        t = wt or first + k * (end - first) / (n + 0.5)
        # CONTROLLO (Gio 19/12, errore ricorrente): un'immagine non esce MAI prima che la voce la nomini.
        # Prima la formula B anticipava la prima immagine a 1 s: ora succede solo se la parola non si trova nella voce.
        if not CONTROLLI[0] or wt is None:
            if wt is None:
                print(f"'{el.get('nome')}' non trovato nella voce, uso un tempo stimato")
            if FORMULA[0] == "B" and idx == 0 and k == 0 and not (CARTO[0] or UNO[0]):
                t = min(t, s["start"] + 1.0)  # formula B senza controlli: la prima immagine arriva appena il globo atterra (1 s)
        # entrate a rotazione (Gio 14/12: "varia"): dal nulla, dal cielo, girando, dalla camera; il copione può sceglierla
        anim = el.get("anim") or ["pop", "drop", "grande", "spin", "zoom"][(idx * 3 + k) % 5]
        if FORMULA[0] == "B" and not el.get("anim"):
            anim = "grande" if (idx == 0 and k == 0) else ["pop", "drop", "spin"][(idx + k) % 3]  # entrate rapide, il ritmo non si ferma
        items.append({"label": el.get("nome", ""), "src": st[0] if st else "", "cut": bool(st and st[2]), "t": round(t - s["start"], 3), "anim": anim,
                      "nota": (el.get("nota") or "")[:18]})
        if FLUIDA[0] and isinstance(el.get("dove"), (list, tuple)) and len(el["dove"]) == 2:  # Gio 21/12: punto vero [lon, lat] dell'elemento
            items[-1]["dove"] = [float(el["dove"][0]), float(el["dove"][1])]
        if el.get("suono"):  # effetto a tema dalla libreria (suoni/catalogo.json), solo con effetti_sonori: "libreria"
            items[-1]["suono"] = str(el["suono"])
        if el.get("verso"):  # Gio 19/12: il verso vero dell'elemento (solo se il copione lo chiede)
            v = animate.commons_sound(el["verso"], run / f"a{idx:02d}_{k}_verso.wav")
            if v:
                items[-1]["verso"] = str(v.resolve())
    stop = {"name": l1.get("nome", ""), "t0": 0.0, "t1": round(end - s["start"], 3), "items": items}
    if l1.get("lon") or l1.get("lat"):
        stop.update(lon=l1.get("lon"), lat=l1.get("lat"))
    if CARTO[0] or CONTROLLI[0]:
        # quando la voce dice il nome del paese: il paese (e il suo nome) si accende solo da lì, mai prima
        tv = _word_time(words, l1.get("nome", ""), s["start"], end)
        if tv is not None:
            stop["tv"] = round(tv - s["start"], 3)
    if raw.get("valore"):
        stop["span"] = float(raw["valore"])  # zoom manuale (gradi visibili), per regioni o paesi piccoli
    # Gio 27/12 attrezzi del globo (format nuovi, li sceglie il copione del canale):
    # "riempi": tante sagome vere di un paese dentro quello della tappa, col contatore ("Quante Italie ci stanno?")
    # "porta": la sagoma vera di un paese trascinata sopra un altro posto ("Grande davvero")
    # "parola" = la parola della voce da cui parte l'animazione (se no parte quando la camera arriva)
    def _quando(d):
        if not d.get("parola"):
            return None
        wt = _word_time(words, str(d["parola"]), s["start"], end)
        if wt is None:
            print(f"Parola '{d['parola']}' non trovata nella voce: l'animazione parte all'arrivo della camera")
        return None if wt is None else round(wt - s["start"], 3)
    if isinstance(raw.get("riempi"), dict) and raw["riempi"].get("paese"):
        r = raw["riempi"]
        rr = {"paese": str(r["paese"])}
        for k in ("n", "dur"):
            if r.get(k) is not None:
                rr[k] = float(r[k])
        for k in ("scritta", "colore"):
            if r.get(k):
                rr[k] = str(r[k])
        tq = _quando(r)
        if tq is not None:
            rr["t"] = tq
        elif r.get("parola_fine"):  # il contatore arriva al numero quando la voce dice questa parola
            wt = _word_time(words, str(r["parola_fine"]), s["start"], end)
            if wt is not None:
                # il contatore deve arrivare al numero PROPRIO sulla parola: se la voce lo dice presto, conta più in fretta
                # (prova 27/12: sulla Russia la voce diceva 57 e il contatore era a 13)
                t0 = min(1.0, (end - s["start"]) * 0.3)
                rr["dur"] = round(max(0.9, min(rr.get("dur", 2.6), wt - s["start"] - t0)), 3)
                rr["t"] = round(wt - s["start"] - rr["dur"], 3)
            else:
                print(f"Parola '{r['parola_fine']}' non trovata nella voce: il contatore parte all'arrivo della camera")
        stop["riempi"] = rr
    if isinstance(raw.get("impatto"), dict) and isinstance(raw["impatto"].get("a"), (list, tuple)):  # Gio 28/12 asteroide
        im = {"a": [float(raw["impatto"]["a"][0]), float(raw["impatto"]["a"][1])]}
        tq = _quando(raw["impatto"])
        if tq is not None:
            im["t"] = tq
        stop["impatto"] = im
    if isinstance(raw.get("cerchi"), list):  # [{"km": 90, "testo": "cratere", "colore": "#EF4444", "parola": "cratere"}]
        stop["cerchi"] = []
        for c in raw["cerchi"]:
            if not (isinstance(c, dict) and c.get("km")):
                continue
            cc = {"km": float(c["km"]), "testo": str(c.get("testo", ""))[:22], "colore": str(c.get("colore") or "#EF4444")}
            if isinstance(c.get("centro"), (list, tuple)):
                cc["centro"] = [float(c["centro"][0]), float(c["centro"][1])]
            tq = _quando(c)
            if tq is not None:
                cc["t"] = tq
            stop["cerchi"].append(cc)
    if isinstance(raw.get("colora"), list):  # Gio 28/12 mappa a colori: [{"nome": "VIETATO", "colore": "#EF4444", "paesi": [...], "parola": "..."}]
        stop["colora"] = []
        for g in raw["colora"]:
            if not (isinstance(g, dict) and g.get("paesi")):
                continue
            gg = {"nome": str(g.get("nome", "")).upper()[:16], "colore": str(g.get("colore") or "#EF4444"), "paesi": [str(x) for x in g["paesi"]]}
            tq = _quando(g)
            if tq is not None:
                gg["t"] = tq
            stop["colora"].append(gg)
    if isinstance(raw.get("porta"), list):
        stop["porta"] = []
        for p in raw["porta"]:
            if not (isinstance(p, dict) and p.get("paese") and isinstance(p.get("a"), (list, tuple)) and len(p["a"]) == 2):
                continue
            pp = {"paese": str(p["paese"]), "a": [float(p["a"][0]), float(p["a"][1])]}
            for k in ("dur", "rot"):
                if p.get(k) is not None:
                    pp[k] = float(p[k])
            for k in ("nome", "colore"):
                if p.get(k):
                    pp[k] = str(p[k])
            tq = _quando(p)
            if tq is not None:
                pp["t"] = tq
            stop["porta"].append(pp)
    return stop


def build_segments(timed: list[dict], run: Path, words: list[dict] | None = None) -> tuple[list[dict], list[str], list[dict], list[dict]]:
    """Prepara i visual di tutte le scene. Restituisce (segmenti Remotion, crediti, problemi, segmenti per anteprima)."""
    segs, credits, issues, plain = [], [], [], []
    STILE_VIDEO[0] = STILE[0] if STILE[0] in FORME + FORME_A_RICHIESTA else random.choice(FORME)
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
                     "stile": stile, "formula": FORMULA[0], "centrato": CENTRATO[0], "uno": UNO[0] or (CARTO[0] and not INSIEME[0]), "carto": CARTO[0], "controlli": CONTROLLI[0], "fluida": FLUIDA[0]}
                print(f"Stile adesivi: {stile}")
                segs.append(a)
                plain.append({"start": a["start"], "end": a["end"], "duration": 0, "testo": f"[atlante] {s['testo']}", "atlas": a})
            off = s["start"] - a["start"]
            stop["t0"] = round(off, 3)
            stop["t1"] = round(off + stop["t1"], 3)
            for it in stop["items"]:
                it["t"] = round(off + it["t"], 3)
            if "tv" in stop:
                stop["tv"] = round(off + stop["tv"], 3)
            if stop.get("riempi", {}).get("t") is not None:
                stop["riempi"]["t"] = round(off + stop["riempi"]["t"], 3)
            if stop.get("impatto", {}).get("t") is not None:
                stop["impatto"]["t"] = round(off + stop["impatto"]["t"], 3)
            for cc in stop.get("cerchi", []):
                if cc.get("t") is not None:
                    cc["t"] = round(off + cc["t"], 3)
            for gg in stop.get("colora", []):
                if gg.get("t") is not None:
                    gg["t"] = round(off + gg["t"], 3)
            for pp in stop.get("porta", []):
                if pp.get("t") is not None:
                    pp["t"] = round(off + pp["t"], 3)
            if s.get("timer"):  # quiz: orologio durante la pausa prima della risposta
                stop["timer"] = [[round(p[0] - a["start"], 3), round(p[1] - a["start"], 3)] + list(p[2:3]) for p in s["timer"]]
                if NOTA_DOPO[0] and stop["timer"]:
                    # Gio 19/12: "uno che deve indovinare se c'è scritto?": la nota non anticipa il verdetto
                    fine = stop["timer"][0][1]
                    for it in stop["items"]:
                        if it.get("nota") and it["t"] < fine:
                            it["nota_t"] = fine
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
    # Gio 20/12: titolo dell'intro scritto animato sullo schermo (cartografo/controlli), fino a quando la voce dice il primo paese
    if (CARTO[0] or CONTROLLI[0]) and segs and segs[0].get("type") == "atlas" and segs[0]["stops"]:
        a0, s0 = segs[0], segs[0]["stops"][0]
        testo0 = timed[0].get("testo", "")
        k0 = testo0.lower().find((s0.get("name") or "~").lower().split()[0]) if s0.get("name") else -1
        intro = re.sub(r"^(?:e\s+)?(?:il|lo|la|l'|i|gli|le)\s*$", "", testo0[:k0].strip(" .,:!?"), flags=re.I) if k0 > 0 else ""
        intro = re.sub(r"[\s.,:!?]+(il|lo|la|l'|i|gli|le|in)$", "", intro, flags=re.I).strip(" .,:!?")
        if intro and s0.get("tv") is not None:
            a0["intro"] = {"testo": intro, "t1": s0["tv"]}
    # Gio 20/12: domanda finale a tema ("Qual è la tua fiaba preferita?"): scritta animata sullo schermo mentre il
    # mappamondo si allontana nello spazio. Solo se il copione ha "domanda_finale"; parte quando la voce la dice.
    if DOMANDA[0] and segs and segs[-1].get("type") == "atlas" and words:
        a = segs[-1]
        norm = lambda x: re.sub(r"[^a-zà-ÿ0-9]", "", x.lower())
        primo = norm(DOMANDA[0].split()[0])
        last0 = timed[-1]["start"]
        tq = next((w["start"] for w in words if w["start"] >= last0 - 0.05 and norm(w["word"]) == primo), None)
        if tq is not None:
            a["domanda"] = {"testo": DOMANDA[0], "t": round(tq - a["start"], 3)}
        else:
            print(f"Domanda finale: '{DOMANDA[0]}' non trovata nella voce, niente scritta")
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
    if COPERTINA_T[0] is not None:  # il copione sceglie il momento più bello (es. il contatore arrivato al numero)
        t = max(0.0, min(float(COPERTINA_T[0]), segs[-1]["end"] - 0.1))
    rel = f"run/{out.name}/cover_bg.jpg"  # dentro public/, così Cover la legge con staticFile
    props = json.loads((out / "props.json").read_text())
    props["captions"] = []
    pf = out / "cover_bg_props.json"
    pf.write_text(json.dumps(props, ensure_ascii=False))
    cmd = ["npx", "remotion", "still", "src/index.ts", "Short", str((VIDEO / "public" / rel).resolve()),
           f"--props={pf.resolve()}", f"--frame={int(t * (props.get('fps') or 30))}", "--jpeg-quality=90", "--log=warn"]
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
        props = {"image": img, "lines": lines, "tag": "GIRO DEL MONDO" if COPERTINA_TAG[0] is None else COPERTINA_TAG[0], "theme": _theme(), "format": fmt}  # Gio 16/12: copertina per format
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
           cover_lines: list[str] | None = None, omini: dict | None = None, fascia: str = "storia", su_misura: dict | None = None):
    """Crea il video con Remotion. Restituisce (video, segmenti per anteprima, crediti, problemi)."""
    print(f"Tema colori: {animate.set_theme()}")
    animate._WM_WAITED[0] = 0.0
    OMINI[0] = omini
    from .config import tipo
    ATLANTE[0] = tipo(cfg) == "atlante"
    NOTA_DOPO[0] = bool((cfg.get("montaggio") or {}).get("nota_dopo_verdetto"))
    CONTROLLI[0] = CONTROLLI[0] or bool((cfg.get("montaggio") or {}).get("controlli"))
    CENTRATO[0] = bool((cfg.get("montaggio") or {}).get("atlante_centrato")) or os.environ.get("MOTORE_CENTRATO") == "1"  # env: solo per le prove
    if os.environ.get("MOTORE_SUONI") == "1":  # env: solo prove
        cfg.setdefault("montaggio", {}).update(effetti_sonori="libreria", musica_presente=True)
    REGIONI[0] = bool((cfg.get("montaggio") or {}).get("regioni_delineate")) or os.environ.get("MOTORE_REGIONI") == "1"  # env: solo prove
    mont = cfg.get("montaggio") or {}
    HD[0], TRASPARENTE[0] = bool(mont.get("foto_hd")), bool(mont.get("foto_trasparenti"))
    animate.MIN_W[0] = 900 if HD[0] else 700
    run = VIDEO / "public" / "run" / out.name
    shutil.rmtree(run, ignore_errors=True)
    run.mkdir(parents=True)
    if su_misura:
        return _render_su_misura(cfg, timed, words, voice, out, run, su_misura, cover_lines or [], fascia, browser)
    try:
        segs, credits, issues, plain = build_segments(timed, run, words)
        if REGIONI[0]:
            from . import regioni
            for sg in segs:
                if sg.get("type") == "atlas":
                    regioni.aggiungi(sg)
        # Gio 18/12 (attrezzo, da Storia): finale che si riavvolge fino al primo fotogramma (copione: "omini": {"riavvolgi": true})
        rew = 2.2 if (omini or {}).get("riavvolgi") else 0.0
        fx = None
        try:
            from . import sfx
            # Gio 18/12 (attrezzo, da Storia): "omini": {"entrata": false} = niente volo dal globo, si parte dalla prima scena
            entrata = (omini or {}).get("entrata", True) is not False
            if (cfg.get("montaggio") or {}).get("effetti_sonori") == "libreria" and not rew:
                from . import sfx_libreria
                fx = sfx_libreria.costruisci(plain, timed[-1]["end"] + 0.6, out, voice, mont)
            fx = fx or sfx.build(plain, timed[-1]["end"] + 0.6 + rew, out, riavvolgi=(timed[-1]["end"] + 0.45) if rew else None, entrata=entrata)
        except Exception as e:
            print(f"Effetti sonori non creati: {e}")
        from . import render as ff
        audio, total = ff.mix_audio(cfg, voice, out, fx, coda=rew)
        shutil.copy(audio, run / "audio.wav")
        fps = 60 if int(mont.get("fps") or 30) == 60 else 30  # Gio 22/12: 60 = movimenti più fluidi (montaggio circa il doppio più lungo)
        props = {"fps": fps, "duration": round(total, 2), "audio": f"run/{run.name}/audio.wav", "theme": _theme(),
                 "countries": "countries.json", "segments": segs, "captions": caption_groups(words, max_words=1 if CARTO[0] else 3)}
        if (omini or {}).get("entrata", True) is False:
            props["senzaEntrata"] = True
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
        if HD[0]:
            cmd.append("--jpeg-quality=95")
        subprocess.run(cmd, cwd=VIDEO, check=True, timeout=60 * (80 if fps == 60 else 40))
        try:
            cover(segs, cover_lines or [], out, browser, fascia)
        except Exception as e:  # la copertina non deve mai bloccare il video
            print(f"Copertina non creata: {e}")
        return video, plain, credits, issues
    finally:
        shutil.rmtree(run, ignore_errors=True)


# ------------------------------------------------------------------ Gio 19/12: regia libera ("video su misura")
SUONI_OK = ("pop", "whoosh", "boom", "tick", "chime", "riser", "punch", "thud", "cheer", "siren", "key", "kick", "clang", "rewind")


def _suoni_su_misura(lista: list[dict], timed: list[dict], words: list[dict], total: float, out: Path) -> Path | None:
    """Effetti scelti dal copione: [{"frase": 3, "parola": "lacca", "suono": "pop", "volume": 0.5, "ritardo": 0.1}]
    oppure {"t": 12.4, "suono": "boom"}. Il tempo viene dalla voce, così il suono cade sulla parola."""
    if not lista:
        return None
    import numpy as np
    import soundfile as sf
    from . import sfx
    from .sfx_libreria import suoni
    rng = np.random.default_rng(7)
    track = np.zeros(int(sfx.SR * (total + 1)))
    fab = {"pop": lambda: sfx._pop(), "whoosh": lambda: sfx._whoosh(rng), "boom": lambda: sfx._boom(), "tick": lambda: sfx._tick(),
           "chime": lambda: sfx._chime(), "riser": lambda: sfx._riser(rng), "punch": lambda: sfx._punch(rng), "thud": lambda: sfx._thud(),
           "cheer": lambda: sfx._cheer(rng), "siren": lambda: sfx._siren(), "key": lambda: sfx._key(rng), "kick": lambda: sfx._kick(),
           "clang": lambda: sfx._clang(), "rewind": lambda: sfx._rewind(rng)}
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    for el in lista:
        nome = el.get("suono", "pop")
        lib = nome not in fab and nome in suoni.catalogo()  # anche gli effetti della libreria (suoni/catalogo.json)
        if nome not in fab and not lib:
            print(f"Suono sconosciuto: {nome} (validi: {', '.join(SUONI_OK)} e quelli di suoni/catalogo.json)")
            continue
        if "t" in el:
            at = float(el["t"])
        else:
            f = timed[max(0, min(len(timed) - 1, int(el.get("frase", 0))))]
            at = f["start"]
            if el.get("parola"):
                k = norm(el["parola"])
                w = next((w for w in words if f["start"] - 0.05 <= w["start"] <= f["end"] + 0.05 and norm(w["word"]).startswith(k)), None)
                at = w["start"] if w else at
        at += float(el.get("ritardo", 0))
        if lib:
            snd, sincro = suoni.carica(nome)
            snd, at = snd * 2.5, max(0.0, at - sincro)  # la libreria e piu bassa dei suoni generati: stesso "volume" = stessa forza
        else:
            snd = fab[nome]()
        i = int(at * sfx.SR)
        j = min(len(track), i + len(snd))
        if 0 <= i < len(track):
            track[i:j] += float(el.get("volume", 0.4)) * snd[: j - i]
    p = out / "sfx_su_misura.wav"
    sf.write(p, np.clip(track, -1, 1), sfx.SR)
    return p


def _render_su_misura(cfg, timed, words, voice, out, run, sm: dict, cover_lines, fascia, browser):
    """Copia l'animazione del copione (file .tsx nel repo del canale) in video/src/su_misura/Attuale.tsx e monta."""
    from .config import ROOT, CODE
    src = (ROOT / sm["file"]).resolve()
    if not src.exists():  # copioni di prova salvati nel motore (prove/)
        src = (CODE / "prove" / Path(sm["file"]).name).resolve()
    dst = VIDEO / "src" / "su_misura" / "Attuale.tsx"
    old = dst.read_text()
    shutil.copy(src, dst)
    print(f"Animazione su misura: {sm['file']}")
    try:
        from . import render as ff
        total = timed[-1]["end"] + 0.6
        fx = _suoni_su_misura(sm.get("suoni") or [], timed, words, total, out)
        audio, total = ff.mix_audio(cfg, voice, out, fx)
        shutil.copy(audio, run / "audio.wav")
        frasi = [{"testo": s["testo"], "s": round(s["start"], 3), "e": round(s["end"], 3)} for s in timed]
        parole = [{"w": w["word"], "s": round(w["start"], 3), "e": round(w["end"], 3)} for w in words]
        mont = cfg.get("montaggio") or {}
        fps = 60 if int(mont.get("fps") or 30) == 60 else 30  # notte 28/12: anche i video su misura seguono montaggio.fps
        props = {"fps": fps, "duration": round(total, 2), "audio": f"run/{run.name}/audio.wav", "theme": _theme(), "countries": "countries.json",
                 "segments": [], "captions": caption_groups(words), "suMisura": {"parole": parole, "frasi": frasi}}
        pfile = out / "props.json"
        pfile.write_text(json.dumps(props, ensure_ascii=False))
        video = out / "video.mp4"
        cmd = ["npx", "remotion", "render", "src/index.ts", "Short", str(video.resolve()), f"--props={pfile.resolve()}", "--log=warn"]
        if mont.get("remotion_concorrenza"):
            cmd.append(f"--concurrency={mont['remotion_concorrenza']}")
        if HD[0]:
            cmd.append("--jpeg-quality=95")
        if browser:
            cmd.append(f"--browser-executable={browser}")
        subprocess.run(cmd, cwd=VIDEO, check=True, timeout=60 * (80 if fps == 60 else 40))
        try:  # copertina: un fotogramma dell'animazione (secondo scelto dal copione) + titolo
            t = float(sm.get("copertina_secondo") or COPERTINA_T[0] or total * 0.3)
            rel = f"run/{out.name}/cover_bg.jpg"
            p2 = dict(props, captions=[])
            pf = out / "cover_bg_props.json"
            pf.write_text(json.dumps(p2, ensure_ascii=False))
            c2 = ["npx", "remotion", "still", "src/index.ts", "Short", str((VIDEO / "public" / rel).resolve()), f"--props={pf.resolve()}",
                  f"--frame={int(t * fps)}", "--jpeg-quality=90", "--log=warn"]
            if browser:
                c2.append(f"--browser-executable={browser}")
            subprocess.run(c2, cwd=VIDEO, check=True, timeout=300)
            lines = [l for l in cover_lines if l] or ["STORIA", "VERA"]
            if len(lines) > 2:
                h = (len(lines) + 1) // 2
                lines = [" ".join(lines[:h]), " ".join(lines[h:])]
            stile = fascia if fascia in COVER_TAG else "storia"
            cp = {"image": rel, "lines": lines, "tag": COVER_TAG[stile], "theme": _theme(), "stile": stile}
            if ATLANTE[0]:  # notte 28/12: canali atlante = copertina per format, col bollino scelto dal copione
                cp = {"image": rel, "lines": lines, "tag": COPERTINA_TAG[0] or "", "theme": _theme(), "format": "su_misura"}
            pfile2 = out / "cover_props.json"
            pfile2.write_text(json.dumps(cp, ensure_ascii=False))
            c3 = ["npx", "remotion", "still", "src/index.ts", "Cover", str((out / "copertina.jpg").resolve()), f"--props={pfile2.resolve()}",
                  "--jpeg-quality=85", "--log=warn"]
            if browser:
                c3.append(f"--browser-executable={browser}")
            subprocess.run(c3, cwd=VIDEO, check=True, timeout=300)
        except Exception as e:
            print(f"Copertina non creata: {e}")
        plain = [{"type": "su_misura", "start": 0, "end": total, "testo": "[su_misura]"}]
        return video, plain, [], []
    finally:
        dst.write_text(old)
        shutil.rmtree(run, ignore_errors=True)

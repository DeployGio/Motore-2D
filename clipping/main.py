"""Pipeline completa: argomento -> copione -> voce -> sottotitoli -> clip -> montaggio -> upload."""
from __future__ import annotations

import argparse
import json
import re
import sys
import traceback
from datetime import datetime
from pathlib import Path

from .config import DATA, OUTPUT, load_config
from . import captions, llm, render, runlog, script, topics, tts, uscita



def _mescola_tappe(sc: dict) -> None:
    """Gio 15/12: l'ordine dei paesi è casuale a ogni video. Restano fisse la prima tappa (gancio) e
    l'ultima (il finale, es. l'Italia; Gio 19/12: niente loop, mai lo stesso paese due volte); le tappe in mezzo si mescolano, salvo "ordine": "fisso" nel copione
    (es. una classifica o un viaggio lungo una strada)."""
    if sc.get("ordine") == "fisso" or sc.get("_ordine_doc") == "fisso":  # 16/12: "ordine" vale anche fuori dal copione
        return
    sce = sc.get("scene", [])
    idx = [i for i, s in enumerate(sce) if (s.get("visuals") or [{}])[0].get("tipo") == "atlante"]
    mid = idx[1:-1]
    if len(mid) < 3:
        return
    import random
    rng = random.Random()
    def verd(i):  # "vero"/"falso" dopo ⏱ (video vero o falso), se c'è
        t = sce[i].get("testo", "")
        return re.sub(r"[^\w]", "", t.split("⏱", 1)[1].strip().split(" ")[0].lower()) if "⏱" in t else ""

    def tre_uguali(order):  # Gio 16/12: mai tre "vero" (o tre "falso") di fila, deve sembrare casuale
        v = [verd(i) for i in idx[:1] + order + idx[-1:]]
        return any(v[k] and v[k] == v[k + 1] == v[k + 2] for k in range(len(v) - 2))
    for _ in range(40):  # evita lo stesso ordine scritto nel copione e tre verdetti uguali di fila
        perm = mid[:]
        rng.shuffle(perm)
        if perm != mid and not tre_uguali(perm):
            break
    moved = [sce[i] for i in perm]
    for i, s in zip(mid, moved):
        sce[i] = s
    print("Ordine tappe (casuale): " + " > ".join(((s.get("visuals") or [{}])[0].get("luogo1") or {}).get("nome", "?") for s in sce))

def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def _hashtag(t: str) -> str:
    t = re.sub(r"[^\w]", "", t.replace(" ", ""), flags=re.UNICODE)
    return f"#{t}" if t else ""


def _with_hashtags(sc: dict) -> str:
    """Descrizione + 5-8 hashtag (fissi del canale + dai tag del video) + crediti in fondo."""
    desc = re.sub(r"(\s*#\w+)+\s*$", "", sc["descrizione"].strip())  # toglie hashtag finali già presenti
    tags = ["shorts", "storia", "curiosità"] + [t for t in sc.get("tag", []) if len(t) <= 25]
    seen, hs = set(), []
    for t in tags:
        h = _hashtag(t)
        if h and h.lower() not in seen:
            seen.add(h.lower())
            hs.append(h)
    out = desc + "\n\n" + " ".join(hs[:8])
    if sc.get("credits"):
        out += "\n\nCrediti immagini:\n" + "\n".join(sc["credits"])
    return out[:4900]


def _month_spend(cfg: dict) -> float:
    """Spesa Claude del mese corrente (video + analisi), dai registri in data/."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(cfg["video"]["fuso_orario"])
    key = datetime.now(tz).strftime("%Y-%m")
    total = 0.0
    for name, date_key in (("esecuzioni.json", "inizio"), ("costi_extra.json", "data")):
        f = DATA / name
        for r in (json.loads(f.read_text()) if f.exists() else []):
            try:
                if datetime.fromisoformat(r[date_key]).astimezone(tz).strftime("%Y-%m") == key:
                    total += r.get("claude", {}).get("costo_usd", 0) if name == "esecuzioni.json" else r.get("costo_usd", 0)
            except (KeyError, ValueError):
                pass
    return total


def _fascia(cfg: dict, slot: int, at=None) -> str:
    """Gio 15/12: ogni orario ha il suo tipo di storia (config video.fasce, es. 12:00 -> "crimine")."""
    from zoneinfo import ZoneInfo
    fasce = cfg["video"].get("fasce") or {}
    if not fasce:
        return ""
    if at is not None:
        ora = at.astimezone(ZoneInfo(cfg["video"]["fuso_orario"])).strftime("%H:%M")
    else:
        orari = cfg["video"]["orari_pubblicazione"]
        ora = orari[slot % len(orari)]
    return fasce.get(ora, "")


def _blocco_qualita(cfg: dict, segs, qc, sc: dict | None = None) -> list[str]:
    """Controllo automatico prima di mettere in uscita: immagini mancanti, durata, voto qualità."""
    motivi = []
    items = []

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("items"), list) and "t0" in o:
                items.extend(i for i in o["items"] if isinstance(i, dict))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(segs or [])
    seen, uniq = set(), []
    for i in items:  # gli stessi elementi possono comparire due volte (atlante + scena)
        k = (i.get("label"), i.get("t"))
        if k not in seen:
            seen.add(k)
            uniq.append(i)
    vuoti = [i.get("label", "?") for i in uniq if not i.get("src")]
    if vuoti and (len(vuoti) >= 2 or len(vuoti) / max(len(uniq), 1) > 0.15):
        motivi.append(f"immagini mancanti: {', '.join(vuoti[:5])}")
    elif vuoti:
        print(f"Un'immagine mancante ({vuoti[0]}), tollerata")
    if qc:
        lo, hi = cfg["video"]["durata_secondi"]
        # Gio 19/12: il vero o falso dura almeno 90 s: vale il durata_max del copione, e ogni pausa ⏱ dura voce.pausa_quiz
        hi = max(hi, int((sc or {}).get("durata_max") or 0))
        pq = float((cfg.get("voce") or {}).get("pausa_quiz") or 1.6)
        d = qc.get("durata_s") or 0
        pause = sum(len(st.get("timer") or []) for sg in (segs or []) for st in (sg.get("stops") or []) if isinstance(st, dict))
        if d and not lo - 6 <= d <= hi + 10 + pq * pause:  # le pause dei quiz allungano il video di proposito
            motivi.append(f"durata {d:.0f}s")
        if (qc.get("voto_qualita") or 100) < 55:
            motivi.append(f"voto qualità {qc.get('voto_qualita')}/100")
    return motivi


def _da_rifare(ready_path, doc, item, motivi) -> None:
    """Il copione bloccato va in data/da_rifare/: la sessione notturna lo corregge e lo rimette in pronti."""
    from .config import DATA as _D
    d = _D / "da_rifare"
    d.mkdir(parents=True, exist_ok=True)
    doc = dict(doc or {k: item.get(k, "") for k in ("argomento", "angolo", "formato")})
    doc["rifacimento"] = "bloccato dal controllo qualità: " + "; ".join(motivi)
    name = ready_path.name if ready_path else f"{datetime.now():%Y%m%d-%H%M}-{slug(item.get('argomento', 'video'))}.json"
    (d / name).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    if ready_path:
        ready_path.unlink(missing_ok=True)


def make_one(cfg: dict, slot: int, upload: bool, publish_now: bool = False, at=None, hold: bool = False) -> str:
    from .config import tipo
    voluto = fascia = ""
    if tipo(cfg) == "atlante":
        if not cfg.get("_solo_copione"):  # Gio 17/12: 9:00 e 18:00 giro del mondo classico, 13:00 vero o falso / indovina a giorni alterni
            try:
                from . import palinsesto, youtube
                voluto = palinsesto.voluto(cfg, at or youtube.next_publish_time(cfg, slot))
            except Exception as e:
                print(f"Schema orari non calcolabile: {e}")
    else:
        fascia = _fascia(cfg, slot, at)
    ready = topics.next_ready(cfg.get("_solo_copione", ""), fascia, voluto, atlante=tipo(cfg) == "atlante") if cfg.get("claude_qui", {}).get("copioni", True) else None
    if ready:
        ready_path, ready_doc = ready
        if cfg.get("claude_qui", {}).get("solo_omini") and not ready_doc.get("copione", {}).get("omini") and not ready_doc.get("copione", {}).get("su_misura"):
            # Gio 15/12: i 3 video al giorno sono solo storie con gli omini; un copione vecchio stile resta da parte
            print(f"Copione senza omini, messo da parte: {ready_path.name}")
            dest = ready_path.parent.parent / "copioni_vecchio_stile"
            dest.mkdir(exist_ok=True)
            ready_path.rename(dest / ready_path.name)
            return make_one(cfg, slot, upload, publish_now, at, hold)
        item = topics.take(ready_doc["argomento"]) or {k: ready_doc.get(k, "") for k in ("argomento", "angolo", "formato")}
        print(f"Copione pronto scritto da Claude qui (0 crediti API): {ready_path.name}")
    elif not cfg.get("claude_qui", {}).get("api_se_mancano", True):
        print("Nessun copione pronto e API disattivata per i copioni: salto questo video")
        return
    else:
        ready_path = None
        item = topics.pop()
    print(f"\n=== Argomento: {item['argomento']}")
    out = OUTPUT / f"{datetime.now():%Y%m%d-%H%M}-{slug(item['argomento'])}"
    out.mkdir(parents=True, exist_ok=True)
    llm.reset_usage()
    run = runlog.Run(item, cfg)
    try:
        with run.step("copione"):
            if ready_path:
                sc = ready_doc["copione"]
                sc.setdefault("affermazioni", sc.get("ricerca", {}).get("fatti", []))
            else:
                sc = script.generate(cfg, item)
        run.set(fonte_copione="claude_qui" if ready_path else "api")
    except RuntimeError as e:  # copione bocciato dal controllo fatti: scarta l'argomento
        print(f"Argomento scartato: {e}")
        topics.record(item, {"titolo": f"[SCARTATO] {e}"[:200]}, None, None)
        run.set(errore=str(e)[:500])
        run.save("scartato dal controllo fatti")
        return
    except Exception as e:  # errore tecnico nel copione: l'argomento torna in coda
        topics.push_front(item)
        run.set(errore=str(e)[:500])
        run.save("errore")
        raise
    if ready_path and ready_doc.get("ordine"):
        sc["_ordine_doc"] = ready_doc.get("ordine")
    _mescola_tappe(sc)
    run.set(titolo=sc["titolo"], descrizione=sc["descrizione"], tag=sc["tag"],
            testo=" ".join(s["testo"] for s in sc["scene"]),
            ricerche_clip=[s["ricerca_video"] for s in sc["scene"]],
            correzioni_fatti=sc.get("problemi_corretti", []))
    try:
        (out / "copione.json").write_text(json.dumps(sc, ensure_ascii=False, indent=2))
        print(f"Titolo: {sc['titolo']}")

        render.WANTED[0] = sc.get("musica", "") or ""  # musica adatta alla storia, scelta da chi scrive il copione
        try:
            from . import remotion_render
            if tipo(cfg) != "atlante":
                raise StopIteration  # impostazioni dell'atlante (Mappamondo): non servono agli altri format
            import re as _re
            arg = (sc.get("titolo", "") + " " + (ready_doc.get("argomento", "") if ready_path else "")).lower()
            remotion_render.PERSONE[0] = (ready_doc.get("soggetto") if ready_path else "") == "persone" or bool(_re.search(
                r"cantant|attor|attric|calciator|sportiv|campion|president|re |regin|personagg|person|famos|scienziat|inventor|artist|pittor|scrittor|youtuber|influencer|sant", arg))
            remotion_render.STILE[0] = sc.get("stile") or (ready_doc.get("stile") if ready_path else "") or ""
            # Gio 15/12 sera: video test "formula B" (niente intro, immagini grandi ritagliate subito, 3-5 cose per paese, finale in Italia)
            # Gio 19/12: interruttori del copione (spenti se il copione non li chiede): una foto alla volta, foto da Pixabay
            remotion_render.UNO[0] = bool(sc.get("una_alla_volta") or (ready_doc.get("una_alla_volta") if ready_path else False))
            remotion_render.INSIEME[0] = sc.get("una_alla_volta") is False or bool(ready_path and ready_doc.get("una_alla_volta") is False)
            remotion_render.DOMANDA[0] = str(sc.get("domanda_finale") or (ready_doc.get("domanda_finale") if ready_path else "") or "")
            remotion_render.CONTROLLI[0] = bool(sc.get("controlli") or (ready_doc.get("controlli") if ready_path else False))
            remotion_render.COPERTINA_TAG[0] = sc.get("copertina_etichetta")  # Gio 27/12: copertina adattata al format
            remotion_render.COPERTINA_T[0] = sc.get("copertina_secondo")
            remotion_render.FLUIDA[0] = bool(sc.get("camera_fluida") or (ready_doc.get("camera_fluida") if ready_path else False))
            remotion_render.CARTO[0] = bool(sc.get("cartografo") or (ready_doc.get("cartografo") if ready_path else False))
            remotion_render.STILE_AI[0] = str(sc.get("stile_immagini") or (ready_doc.get("stile_immagini") if ready_path else "") or "")
            remotion_render.FOTO[0] = str(sc.get("foto") or (ready_doc.get("foto") if ready_path else "") or "")
            remotion_render.FORMULA[0] = str(sc.get("formula") or (ready_doc.get("formula") if ready_path else "") or "").upper()
            if remotion_render.FORMULA[0] == "B" and not remotion_render.STILE[0]:
                remotion_render.STILE[0] = "ritaglio"
        except Exception:
            pass
        if tipo(cfg) == "atlante":
            cfg["_voce_copione"] = sc.get("voce") or (ready_doc.get("voce") if ready_path else "") or ""  # il copione può chiedere una voce (varianti di prova)
        pres = (ready_doc.get("presentazione") if ready_path else "") or sc.get("presentazione") or ""
        cfg["_ritmo_extra"] = cfg.get("voce", {}).get("ritmo_format", {}).get(pres, 0)
        try:
            from . import remotion_render as _rr
            _rr.PRESENTAZIONE[0] = pres
        except Exception:
            pass
        voce = tts.pick_voice(cfg)
        cfg["_pronuncia"] = sc.get("pronuncia") or {}  # parole straniere scritte come si dicono (solo per la voce)
        if isinstance(sc.get("voce"), dict) and sc["voce"].get("voce"):  # il copione può scegliere la voce adatta alla storia
            cfg["voce"].update(edge_voce=sc["voce"]["voce"], edge_velocita=sc["voce"].get("velocita", "+0%"),
                               edge_tono=sc["voce"].get("tono", "+0Hz"))
            voce = cfg["voce"]["edge_voce"]
            if sc["voce"].get("controllo_pronuncia"):  # Gio 19/12: la voce si riascolta e corregge le parole dette male
                cfg["voce"]["controllo_pronuncia"] = True
        run.set(voce_edge=voce)
        print(f"Voce: {voce}")
        with run.step("voce"):
            cfg["_pronuncia"] = sc.get("pronuncia") or {}
            voice, timed = tts.synthesize(cfg, sc["scene"], out)
        run.set(durata_video_s=round(timed[-1]["end"] + 0.6, 1))
        with run.step("sottotitoli"):
            words = tts.word_timestamps(cfg, voice, timed)
            ass = captions.build_ass(cfg, words, out)
        problemi_visual = []
        video = None
        if cfg["montaggio"].get("motore") == "remotion":
            from . import remotion_render
            if remotion_render.available():
                try:
                    with run.step("remotion"):
                        video, segs, crediti, problemi_visual = remotion_render.render(cfg, timed, words, voice, out, cover_lines=sc.get("copertina") or sc["titolo"].upper().split(":")[0].split()[:4], omini=sc.get("omini"), fascia=topics.fascia_of(ready_doc) if ready_path else "storia", su_misura=sc.get("su_misura"))
                    run.set(tema=remotion_render.animate.CURRENT_THEME, motore="remotion")
                    if crediti:
                        sc["credits"] = crediti
                except Exception as e:
                    print(f"Remotion non riuscito, uso il montaggio Python: {e}")
                    video = None
            else:
                print("Remotion non installato: uso il montaggio Python")
        if video is None:
            with run.step("clip"):
                from . import animate
                cfg["montaggio"]["zoom_finale"] = 1.04  # spinta leggera e continua: niente fermi immagine
                segs, crediti, problemi_visual = animate.build_segments(timed, out)
                run.set(tema=animate.CURRENT_THEME)
                if crediti:
                    sc["credits"] = crediti
            with run.step("montaggio"):
                fx = None
                try:
                    from . import sfx
                    fx = sfx.build(segs, timed[-1]["end"] + 0.6, out)
                except Exception as e:
                    print(f"Effetti sonori non creati: {e}")
                video = render.render(cfg, segs, voice, ass, out, fx)
        run.set(numero_clip=len(segs), tipi_visual=[s["testo"].split("]")[0][1:] for s in segs])
        print(f"Video pronto: {video}")
        try:
            from . import remotion_render
            run.set(stile_adesivi=remotion_render.STILE_VIDEO[0])  # per capire dalle statistiche quale forma funziona meglio
        except Exception:
            pass
        try:
            from . import preview
            prev = preview.build(video, segs, out.name)
            run.set(anteprima=str(prev.relative_to(prev.parents[2])))
        except Exception as e:  # l'anteprima non deve mai bloccare la pubblicazione
            print(f"Anteprima non creata: {e}")
        with run.step("controllo qualità"):
            try:
                from . import quality
                qc = quality.check(cfg, video, timed, sc, segs, problemi_visual)
                run.set(qualita=qc)
                print(f"Qualità: {qc['voto_qualita']}/100 · problemi: {qc['problemi']}")
            except Exception as e:
                print(f"Controllo qualità non riuscito: {e}")

        # controllo prima dell'uscita: acceso per l'atlante (Mappamondo); per gli altri si accende con video.blocco_qualita
        motivi = _blocco_qualita(cfg, segs, locals().get("qc"), sc) if (tipo(cfg) == "atlante" or cfg["video"].get("blocco_qualita")) else []
        if motivi and upload and not publish_now and not cfg.get("_forza", False):
            # Gio 15/12: "per una settimana non devo controllare": un video difettoso non esce, va rifatto la notte
            print(f"BLOCCATO dal controllo prima della pubblicazione: {motivi}")
            _da_rifare(ready_path, ready_doc if ready_path else None, item, motivi)
            run.set(bloccato=motivi)
            run.save("bloccato: " + "; ".join(motivi)[:120])
            return "bloccato"

        sc["descrizione"] = _with_hashtags(sc)
        run.set(crediti=sc.get("credits") or [])  # 17/12: servono per caricare a mano un video di prova (Carica anteprima approvata)
        video_id, when = None, None
        if upload and not publish_now and uscita.diretta(cfg):
            # Gio 14/12: niente programmazione su YouTube; il video aspetta montato e esce pubblico all'ora giusta
            from . import youtube
            when = at or youtube.next_publish_time(cfg, slot)
            if not uscita.hold(video, item, sc, when):
                raise RuntimeError("video non messo da parte per l'orario")
            if ready_path:
                ready_path.unlink(missing_ok=True)  # il copione ora vive nel video in attesa
            run.set(pubblicazione=when.isoformat())
            run.save("in uscita " + when.strftime("%d/%m %H:%M"))
            return "ok"
        if upload:
            from . import pending, youtube
            when = None if publish_now else (at or youtube.next_publish_time(cfg, slot))
            try:
                if hold:
                    raise RuntimeError("uploadLimitExceeded (già raggiunto in questa partenza)")
                with run.step("upload"):
                    video_id = youtube.upload(cfg, video, sc, when)
            except Exception as e:
                if not (pending.is_limit(e) and pending.add(video, item, sc)):
                    raise
                if ready_path:
                    ready_path.unlink(missing_ok=True)  # il copione ora vive nel video messo da parte
                run.set(errore="limite YouTube: video messo da parte")
                run.save("da caricare")
                return "limite"
            print(f"Caricato: https://youtube.com/shorts/{video_id} (uscita: {when or 'subito'})")
        if video_id:
            topics.record(item, sc, video_id, when.isoformat() if when else None)
            if ready_path:
                ready_path.unlink(missing_ok=True)  # copione usato
        else:
            topics.push_front(item)  # video di prova: l'argomento resta disponibile per la pubblicazione
        run.set(video_id=video_id, pubblicazione=when.isoformat() if when else ("subito" if video_id else None))
        run.save("caricato" if video_id else "generato (non caricato)")
        return "ok"
    except Exception as e:
        topics.push_front(item)  # errore tecnico: riprova lo stesso argomento la prossima volta
        run.set(errore=f"{type(e).__name__}: {e}"[:800])
        run.save("errore")
        raise


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, help="quanti video (default: config)")
    ap.add_argument("--no-upload", action="store_true", help="genera senza caricare")
    ap.add_argument("--subito", action="store_true", help="pubblica subito invece che all'orario")
    ap.add_argument("--copione", default="", help="usa solo il copione pronto il cui nome contiene questo testo")
    ap.add_argument("--privato", action="store_true", help="carica subito come video privato (prova)")
    ap.add_argument("--pubblica-ora", action="store_true", help="pubblica i video montati il cui orario è arrivato")
    ap.add_argument("--solo-montaggio", action="store_true",
                    help="motore unico (Gio 17/12): monta e mette in uscita, ma non tocca mai YouTube (lo fa il repo del canale)")
    args = ap.parse_args()

    cfg = load_config()
    if not cfg.get("attivo", False):
        print("Interruttore spento (attivo: false). Nessuna azione.")
        return 0
    if args.pubblica_ora:
        uscita.publish_due(cfg)
        return 0
    cfg["_solo_copione"] = args.copione
    upload = not (args.no_upload or cfg.get("solo_test"))
    cfg["_solo_montaggio"] = args.solo_montaggio
    if args.solo_montaggio and upload and (args.subito or args.privato or not uscita.diretta(cfg)):
        print("Il motore non carica su YouTube: serve pubblicazione \"diretta\" nel config, senza --subito/--privato.")
        return 1
    if upload and not args.solo_montaggio:
        try:  # Gio 15/12: copertina sempre; quelle rifiutate da YouTube si riprovano a ogni partenza
            from . import youtube as _yt
            _yt.retry_covers()
        except Exception as e:
            print(f"Copertine in attesa non riprovate: {e}")
    n = args.n or (1 if args.copione else cfg["video"]["video_al_giorno"])  # prova di un copione = 1 solo video
    slots: list = []
    limit = False
    if upload and not (args.subito or args.privato):
        from . import youtube
        slots = youtube.free_slots(cfg)  # solo gli orari ancora liberi: niente doppioni se il workflow parte più volte
        print(f"Orari liberi da riempire: {[s.strftime('%d/%m %H:%M') for s in slots] or 'nessuno'}")
        from . import pending
        if not args.solo_montaggio:  # nel motore i video messi da parte li carica il repo del canale ("Riprova caricamenti")
            slots, limit = pending.upload_pending(cfg, slots)  # prima i video già pronti e messi da parte
        waiting = len(pending.load())  # i video già da parte sono destinati a questi orari
        n = max(0, min(len(slots) - waiting, pending.MAX - waiting, args.n or 99))
        if not n:
            return 0

    llm.reset_usage()
    added = topics.refill(cfg)
    if added:
        print(f"Aggiunti {added} argomenti alla coda")
        runlog.log_cost("nuovi argomenti")

    errors = 0
    for slot in range(n):
        spent = _month_spend(cfg)
        if spent + 1.5 > cfg.get("budget", {}).get("mensile_usd", 100):  # 1,5 $ = margine per un video
            print(f"Budget del mese quasi finito ({spent:.2f} $): niente altri video fino al mese prossimo.")
            break
        try:
            if args.privato:
                cfg["video"]["privacy"] = "private"
            res = make_one(cfg, slot, upload, args.subito or args.privato,
                           slots[slot] if slot < len(slots) else None, hold=limit)
            if res == "bloccato" and slot < len(slots):  # il prossimo copione prende il suo orario
                res = make_one(cfg, slot, upload, args.subito or args.privato, slots[slot], hold=limit)
            if res == "limite":
                limit = True  # i prossimi si montano comunque e si mettono da parte
        except Exception as e:
            errors += 1
            traceback.print_exc()
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

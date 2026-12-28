"""Controlla un copione pronto (data/copioni_pronti/*.json) prima del commit. Gratis, nessuna API.

Uso: python scripts/valida_copione.py data/copioni_pronti/FILE.json [altri...]
Esce con codice 1 se c'è un errore bloccante. Gli "avvisi" non bloccano ma vanno guardati.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__import__("os").environ.get("CANALE_DIR") or Path(__file__).resolve().parents[1])  # repo del canale
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # codice del motore
from clipping import varieta  # noqa: E402
EFFETTI = json.loads((Path(__file__).resolve().parents[1] / "suoni" / "catalogo.json").read_text(encoding="utf-8"))["effetti"]
TYPES = {"atlante", "video", "titolo", "mappa", "mappa_immagine", "rotta", "orologio", "contatore", "telegramma", "corona",
         "dipinto", "navi", "fuoco", "bandiera", "linea_tempo", "confronto", "pergamena", "pannello", "dettaglio", "vetrina", "falena", "giro", "statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio"}
VISUAL_KEYS = ["tipo", "righe", "sotto", "cerca", "didascalia", "valore", "luogo1", "luogo2", "ora_da", "ora_a"]
ATMOSFERE = {"rain", "fire", "flames", "candle", "candles", "sea", "ocean", "waves", "sky", "clouds", "storm", "fog", "mist",
             "smoke", "ruins", "snow", "night", "stars", "sunset", "sunrise", "forest", "desert", "river", "lightning",
             "dust", "embers", "torch", "water", "wind", "moon", "grass", "field", "mountains", "rabbit", "rabbits",
             "birds", "insect", "moth", "butterfly", "flower", "flowers"}
# animazioni nate per storie specifiche (passo 3b): aggiornare quando se ne aggiunge una
NUOVE = {"atlante", "linea_tempo", "confronto", "pergamena", "pannello", "dettaglio", "vetrina", "falena", "giro", "statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio"}
# animazioni a tappe: due di fila sono la stessa scena che si trasforma, non una ripetizione
TAPPE = {"atlante", "statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio"}
SCENE_KEYS = ["testo", "cosa_si_vede", "ricerca_video", "ricerche_alternative", "visuals"]
TOP_KEYS = ["filo_narrativo", "titolo", "descrizione", "tag", "scene"]


def check(path: Path, cfg: dict) -> tuple[list[str], list[str]]:
    err, warn = [], []
    d = json.loads(path.read_text(encoding="utf-8"))
    for k in ("argomento", "formato", "copione"):
        if k not in d:
            err.append(f"manca '{k}' al primo livello")
    sc = d.get("copione", {})
    for k in TOP_KEYS:
        if k not in sc:
            err.append(f"copione: manca '{k}'")
    if err:
        return err, warn
    # Gio 16/12: argomenti SEMPRE diversi, controllati dal codice (clipping/varieta.py)
    if not d.get("rifacimento") and not d.get("solo_privato"):
        prima = varieta.recenti() + varieta.in_coda_prima(path)
        for p in varieta.problemi(d["argomento"], prima, d.get("famiglia", "")):
            err.append(f"varietà: {p}. Trova un'idea nuova (python -m clipping.varieta dà spunti a caso)")
        for p in varieta.problemi_paesi(sc["scene"], d.get("scala", "")):
            err.append(p)
        for p in varieta.avvisi(d["argomento"], prima, d.get("famiglia", "")):
            warn.append(f"varietà: {p}")
    fatti = sc.get("ricerca", {}).get("fatti", [])
    if len(fatti) < 5:
        err.append("copione.ricerca.fatti: servono almeno 5 fatti verificati (con le fonti in ricerca.fonti)")
    if not sc.get("ricerca", {}).get("fonti"):
        warn.append("copione.ricerca.fonti vuoto: aggiungi gli URL usati")
    mus = sc.get("musica", "")
    if not mus:
        warn.append('manca "musica" (parte del nome di un file in music/ adatto alla storia)')
    elif not any(mus.lower() in p.name.lower() for p in (ROOT / "music").glob("*")):
        warn.append(f'musica "{mus}" non trovata in music/')
    cop = [r for r in sc.get("copertina", []) if r]
    if len(cop) != 2:
        warn.append("copertina: servono 2 righe brevi (es. [\"LE CAROTE\", \"ERANO VIOLA\"])")
    elif any(len(r) > 12 for r in cop):
        warn.append("copertina: righe oltre 12 caratteri")
    if len(sc["titolo"]) > 60:
        err.append(f"titolo troppo lungo ({len(sc['titolo'])} > 60)")
    if "#shorts" not in sc["descrizione"].lower():
        warn.append("descrizione senza #shorts")
    if not 8 <= len(sc["tag"]) <= 12:
        warn.append(f"tag: {len(sc['tag'])} (meglio 8-12)")
    lo, hi = cfg["video"]["durata_secondi"]
    # un copione può chiedere fino a 75 s se serve per spiegare bene (claude-qui.md); Gio 14/12: chiarezza prima della brevità
    hi = min(75, int(sc.get("durata_max") or hi))
    wps = 2.1
    n = sum(len(s.get("testo", "").split()) for s in sc["scene"])
    if n > hi * wps:
        err.append(f"troppo lungo: {n} parole, massimo {int(hi * wps)}")
    elif n < lo * wps:
        warn.append(f"corto: {n} parole (minimo consigliato {int(lo * wps)})")
    cta = (cfg["canale"].get("cta_finale") or "").split()
    if cta and cta[0].lower() not in sc["scene"][-1]["testo"].lower():
        warn.append("l'ultima scena non contiene la frase finale del canale")
    # notte 28/12: copione "su_misura" = animazione .tsx scritta apposta (repo del canale o prove/ del motore): niente visuals
    sm = sc.get("su_misura") if isinstance(sc.get("su_misura"), dict) else None
    if sm:
        f = str(sm.get("file") or "")
        src = next((p for p in (ROOT / f, Path(__file__).resolve().parents[1] / "prove" / Path(f).name) if f and p.is_file()), None)
        if not src:
            err.append(f'su_misura: file "{f}" non trovato (repo del canale o prove/ del motore)')
        elif "export const Attuale" not in src.read_text(encoding="utf-8"):
            err.append(f'su_misura: "{f}" deve esportare il componente `Attuale`')
        generati = {"pop", "whoosh", "boom", "tick", "chime", "riser", "punch", "thud", "cheer", "siren", "key", "kick", "clang", "rewind"}
        for e in sm.get("suoni") or []:
            if e.get("suono") not in EFFETTI and e.get("suono") not in generati:
                err.append(f"su_misura: suono '{e.get('suono')}' non esiste (python3 suoni/suoni.py cerca <parola inglese>)")
            k, fr = re.sub(r"[^a-z0-9]", "", str(e.get("parola") or "").lower()), int(e.get("frase") or 0)
            if k and not (0 <= fr < len(sc["scene"]) and any(re.sub(r"[^a-z0-9]", "", w.lower()).startswith(k) for w in sc["scene"][fr]["testo"].split())):
                err.append(f"su_misura: la parola '{e['parola']}' non è nella frase {fr}: il suono cadrebbe fuori tempo")
        for i, s in enumerate(sc["scene"], 1):
            if not s.get("testo") or not s.get("cosa_si_vede"):
                err.append(f"scena {i}: servono 'testo' e 'cosa_si_vede'")
        return err, warn
    tipi = []
    for i, s in enumerate(sc["scene"], 1):
        for k in SCENE_KEYS:
            if k not in s:
                err.append(f"scena {i}: manca '{k}'")
        vs = s.get("visuals", [])
        if vs and vs[0].get("tipo") == "atlante":
            if len(vs) != 1:
                err.append(f"scena {i}: una scena 'atlante' ha 1 solo visual (un paese = una scena)")
        elif len(vs) != 2:
            err.append(f"scena {i}: servono esattamente 2 visuals (ce ne sono {len(vs)})")
        for j, v in enumerate(vs, 1):
            where = f"scena {i} visual {j}"
            for k in VISUAL_KEYS:
                if k not in v:
                    err.append(f"{where}: manca '{k}'")
            t = v.get("tipo")
            if t not in TYPES:
                err.append(f"{where}: tipo '{t}' non valido")
                continue
            tipi.append(t)
            l1, l2 = v.get("luogo1") or {}, v.get("luogo2") or {}
            if t in ("mappa", "mappa_immagine", "rotta") and not (l1.get("lon") or l1.get("lat")):
                err.append(f"{where}: {t} senza coordinate in luogo1")
            if t == "rotta" and not (l2.get("lon") or l2.get("lat")):
                err.append(f"{where}: rotta senza coordinate in luogo2")
            if t in ("dipinto", "mappa_immagine", "video", "dettaglio", "vetrina") and len(v.get("cerca", "").split()) < 2:
                err.append(f"{where}: '{t}' ha bisogno di una ricerca 'cerca' in inglese di almeno 2 parole")
            if len(v.get("didascalia", "")) > 30:
                warn.append(f"{where}: didascalia lunga ({len(v['didascalia'])} > 30)")
            if t == "titolo" and any(len(r) > 14 for r in v.get("righe", [])):
                warn.append(f"{where}: riga del titolo oltre 14 caratteri")
            if t in ("linea_tempo", "confronto") and len([r for r in v.get("righe", []) if r]) < 2:
                err.append(f"{where}: {t} vuole 2 righe (inizio/fine oppure sinistra/destra)")
            if t == "giro":
                import json as _j
                noti = {f["properties"]["n"].lower() for f in _j.loads(
                    (Path(__file__).resolve().parent.parent / "video/public/countries.json").read_text())["features"]}
                noti |= {"stati uniti", "rd congo", "emirati"}
                paesi = [r.split(":")[0].strip() for r in v.get("righe", []) if r]
                if not 2 <= len(paesi) <= 5:
                    err.append(f"{where}: giro vuole da 2 a 5 righe 'Paese: nota'")
                for pz in paesi:
                    if pz.lower() not in noti:
                        err.append(f"{where}: giro, paese sconosciuto '{pz}' (nome italiano di uno stato di oggi, es. Francia, Regno Unito, Stati Uniti)")
            if t == "atlante":
                import json as _j
                noti = {f["properties"]["n"].lower() for f in _j.loads(
                    (Path(__file__).resolve().parent.parent / "video/public/countries.json").read_text())["features"]}
                noti |= {"stati uniti", "rd congo", "emirati"}
                nome = (l1.get("nome") or "").strip()
                if nome.lower() not in noti and not (l1.get("lon") or l1.get("lat")):
                    err.append(f"{where}: atlante, paese sconosciuto '{nome}' (nome italiano di uno stato di oggi) e senza coordinate")
                els = v.get("elementi") or []
                for e in els:  # effetti a tema: devono esistere nella libreria del motore
                    if e.get("suono") and e["suono"] not in EFFETTI:
                        err.append(f"{where}: suono '{e['suono']}' non esiste (python3 suoni/suoni.py cerca <parola inglese>)")
                maxe = 5 if str(d.get("formula", "")).upper() == "B" else 4  # formula B (Gio 15/12 sera): fino a 5 cose per paese
                attrezzo = any(x.get("riempi") or x.get("porta") or x.get("colora") or x.get("impatto") or x.get("cerchi") for s2 in sc["scene"] for x in s2.get("visuals", []))  # Gio 27/12: riempi/porta bastano da soli, gli elementi sono facoltativi
                if not (0 if attrezzo else 1) <= len(els) <= maxe:
                    err.append(f"{where}: atlante vuole da 1 a {maxe} 'elementi' ({{nome, cerca}})")
                for el in els:
                    if not el.get("nome") or len((el.get("cerca") or "").split()) < 1:
                        err.append(f"{where}: elemento senza nome o senza 'cerca' (ricerca Commons in inglese)")
                    elif el["nome"].split()[0].lower()[:5] not in s.get("testo", "").lower():
                        warn.append(f"{where}: '{el['nome']}' non è detto nel testo della scena (l'adesivo esce quando la voce lo dice)")
            if t == "pergamena" and not [r for r in v.get("righe", []) if r]:
                err.append(f"{where}: pergamena senza righe di testo")
            if t == "contatore" and not v.get("valore"):
                err.append(f"{where}: contatore senza valore")
            if t == "orologio" and not (v.get("ora_da") and v.get("ora_a")):
                err.append(f"{where}: orologio senza ora_da/ora_a")
    if tipi and tipi[0] == "video":
        err.append("il primo visual (aggancio) non può essere una clip stock 'video'")
    c = {t: tipi.count(t) for t in set(tipi)}
    # Gio 14/12: immagini d'epoca solo come pop-up, al massimo 3 per copione (regola più nuova delle vecchie "almeno 3")
    if c.get("dipinto", 0) + c.get("mappa_immagine", 0) > 3:
        warn.append(f"{c.get('dipinto', 0) + c.get('mappa_immagine', 0)} dipinto/mappa_immagine: al massimo 3 (solo pop-up)")
    if c.get("video", 0) > 2:
        err.append(f"{c['video']} clip stock 'video' (massimo 2, solo atmosfere): usa immagini d'epoca o animazioni")
    vis_all = [v for s in sc["scene"] for v in s.get("visuals", [])]
    for i, v in enumerate(vis_all):
        if v.get("tipo") == "video" and not (set(re.findall(r"[a-z]+", v.get("cerca", "").lower())) & ATMOSFERE):
            err.append(f"visual {i+1}: clip stock '{v.get('cerca')}' non è un'atmosfera senza tempo "
                       "(pioggia, fuoco, mare, cielo, candele...): mostra il soggetto con un dipinto o un'animazione su misura")
    if not set(tipi) & NUOVE:
        warn.append("nessuna animazione su misura per questa storia (vedi passo 3b): aggiungine una")
    if c.get("titolo", 0) + c.get("telegramma", 0) + c.get("pergamena", 0) > 3:
        warn.append("più di 3 visual solo testo (titolo/telegramma/pergamena)")
    if "atlante" in c:
        # Gio 18/12 e 19/12: niente loop, ogni luogo compare UNA volta sola (il castello di Puglia è uscito due volte)
        visti = {}
        for i, s in enumerate(sc["scene"], 1):
            v0 = (s.get("visuals") or [{}])[0]
            if v0.get("tipo") != "atlante":
                continue
            nome = ((v0.get("luogo1") or {}).get("nome") or "").strip().lower()
            if nome and nome in visti:
                err.append(f"scena {i}: '{nome}' c'è già nella scena {visti[nome]}. Niente loop né doppioni: "
                           "ogni paese o regione una volta sola, il finale è una tappa nuova")
            visti.setdefault(nome, i)
        # Gio 15/12: scala diversa a seconda del video e presentazione varia
        if d.get("scala") not in {"mondo", "continente", "paese"}:
            err.append('manca "scala" al primo livello: "mondo", "continente" o "paese" (alternale tra i video)')
        if not d.get("presentazione"):
            warn.append('manca "presentazione" al primo livello (es. "elenco", "quiz", "vero o falso", "classifica", "sorpresa")')
        # Gio 15/12: nei quiz/indovina un orologio (⏱ nel testo, prima della risposta) lascia il tempo di rispondere
        if d.get("presentazione") in {"quiz", "indovina"}:
            # Gio 16/12: "non hai lasciato il tempo" -> il video strumenti aveva l'orologio solo dalla 4a tappa (17 s):
            # ora OGNI tappa ha la pausa, a partire dalla prima, così si gioca da subito
            senza = [i for i, s in enumerate(sc["scene"], 1)
                     if (s.get("visuals") or [{}])[0].get("tipo") == "atlante" and "⏱" not in s.get("testo", "")
                     and not (i == len(sc["scene"]) and "indovinat" in s.get("testo", "").lower() and len(s.get("testo", "").split()) < 12)]
            if senza:
                err.append(f'video quiz: OGNI tappa deve avere "⏱" prima della risposta, dalla prima (mancano scene {senza}). '
                           'Es. "In Giappone si chiama... ⏱ gyoza!". Max 6 tappe per restare sotto i 55 s')
            # Gio 16/12: alla fine il pannello "quante ne hai indovinate?" (Globe.tsx ScoreCard, ultimi 1,8 s): la voce lo dice
            if "indovinat" not in sc["scene"][-1].get("testo", "").lower():
                err.append('video quiz: l\'ultima scena finisce con "Quante ne hai indovinate? Scrivilo nei commenti!" (pannello veloce ?/N)')
        if d.get("presentazione") == "vero o falso":
            import re as _re
            ver = [_re.split(r"⏱", s.get("testo", ""), 1)[1].strip().split(" ")[0].lower() for s in sc["scene"] if "⏱" in s.get("testo", "")]
            ver = [_re.sub(r"[^\w]", "", v) for v in ver]
            if len(ver) < 2 or not all(v in {"vero", "falso"} for v in ver):
                err.append('vero o falso: in almeno 2 tappe metti "⏱" subito prima di "Vero!" o "Falso!" (velo verde/rosso)')
            else:
                # Gio 16/12: il primo vero o falso diceva troppe volte "vero": equilibrio e ordine imprevedibile
                nf = ver.count("falso")
                if not (0.35 <= nf / len(ver) <= 0.65):
                    err.append(f"vero o falso: {len(ver) - nf} vero e {nf} falso. Metà e metà (circa), se no si indovina sempre")
                for k in range(len(ver) - 2):
                    if ver[k] == ver[k + 1] == ver[k + 2]:
                        err.append(f"vero o falso: tre '{ver[k]}' di fila, alternali in modo imprevedibile")
                        break
        for s in sc["scene"]:
            if "⏱" in s.get("testo", "") and s["testo"].strip().startswith("⏱"):
                err.append("⏱ va DENTRO la frase (dopo la domanda, prima della risposta), non all'inizio")
        # Gio 15/12: intro di massimo 2 secondi, si entra subito nel vivo
        t0 = sc["scene"][0]["testo"]
        nome0 = ((sc["scene"][0].get("visuals") or [{}])[0].get("luogo1") or {}).get("nome", "")
        k = t0.lower().find(nome0.lower().split()[0]) if nome0 else -1
        prima = t0[:k] if k > 0 else ""
        if len(prima.split()) > 7:
            err.append(f"intro troppo lunga ({len(prima.split())} parole prima del primo paese): massimo 6-7 parole, cioè 2 secondi")
        primo = ((sc["scene"][0].get("visuals") or [{}])[0].get("luogo1") or {}).get("nome", "")
        if primo.lower() == "italia":
            warn.append("si parte dall'Italia: va bene ogni tanto, ma Gio vuole partenze diverse (il paese più sorprendente)")
        rif = re.compile(r"^(anche|pure|invece|poi|e anche|stesso|idem)\b", re.I)
        for i, s in enumerate(sc["scene"][1:-1], 2):
            if rif.match(s["testo"].strip()):
                warn.append(f"scena {i}: comincia con '{s['testo'].split()[0]}', ma l'ordine dei paesi viene mescolato: ogni tappa deve stare in piedi da sola")
    if (cfg.get("montaggio") or {}).get("effetti_sonori") == "libreria" and "atlante" in c:
        n = sum(bool(e.get("suono") or e.get("verso")) for s in sc["scene"] for v in s.get("visuals", []) for e in v.get("elementi") or [])
        if not 3 <= n <= 7:
            warn.append(f"{n} suoni a tema ('suono' o 'verso' negli elementi): meglio da 3 a 7 (skill suoni-video)")
    if len(c) < 5 and "atlante" not in c:
        warn.append(f"solo {len(c)} tipi diversi (minimo 5)")
    for a, b in zip(tipi, tipi[1:]):
        if a == b and a not in {"dipinto", "video"} | TAPPE:
            warn.append(f"due '{a}' di fila")
    return err, warn


def main() -> int:
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    bad = 0
    for f in sys.argv[1:]:
        err, warn = check(Path(f), cfg)
        print(f"\n{f}: {'OK' if not err else 'ERRORI'}")
        for e in err:
            print(f"  ERRORE: {e}")
        for w in warn:
            print(f"  avviso: {w}")
        bad += bool(err)
    try:  # Gio 17/12: quale copione andrà a quale orario (9 classico, 13 indovina/vero o falso, 18 classico)
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # codice del motore
        from clipping import palinsesto
        print("\nSchema dei prossimi orari (python3 -m clipping.palinsesto):")
        for o, f, c in palinsesto.piano(cfg):
            print(f"  {o}  {f:13}  {c}")
    except Exception as e:
        print(f"(schema orari non calcolabile: {e})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

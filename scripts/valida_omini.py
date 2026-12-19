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
TYPES = {"video", "titolo", "mappa", "mappa_immagine", "rotta", "orologio", "contatore", "telegramma", "corona",
         "dipinto", "navi", "fuoco", "bandiera", "linea_tempo", "confronto", "pergamena", "pannello", "dettaglio", "vetrina", "falena", "giro", "statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio", "liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini", "statura", "terracotta", "sfera", "medico_egizio"}
VISUAL_KEYS = ["tipo", "righe", "sotto", "cerca", "didascalia", "valore", "luogo1", "luogo2", "ora_da", "ora_a"]
ATMOSFERE = {"rain", "fire", "flames", "candle", "candles", "sea", "ocean", "waves", "sky", "clouds", "storm", "fog", "mist",
             "smoke", "ruins", "snow", "night", "stars", "sunset", "sunrise", "forest", "desert", "river", "lightning",
             "dust", "embers", "torch", "water", "wind", "moon", "grass", "field", "mountains", "rabbit", "rabbits",
             "birds", "insect", "moth", "butterfly", "flower", "flowers"}
# animazioni nate per storie specifiche (passo 3b): aggiornare quando se ne aggiunge una
NUOVE = {"linea_tempo", "confronto", "pergamena", "pannello", "dettaglio", "vetrina", "falena", "giro", "statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio", "liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini", "statura", "terracotta", "sfera", "medico_egizio"}
# animazioni a tappe: due di fila sono la stessa scena che si trasforma, non una ripetizione
# desinenze e forme verbali comuni (euristica: serve solo a segnalare le frasi "telegramma")
VERBO = (r"^(è|ha|hanno|ho|sono|era|erano|fu|sta|stanno|va|vanno|fa|fanno|c'è|può|deve|vuole|sa|dà|dice)$|"
         r"(ina|iste|ensi|nge|uore|uole|iene|ene|ive|ede|ende|ince|onde|ume|ette|ise|ase|ose|are|ere|ire|ato|ata|ati|ate|uto|uta|ito|ita|ava|avano|eva|evano|iva|ivano|ano|ono|isce|iscono|ò|ì|à)$|"
         r"^(si|ci|lo|la|li|le|gli|ne)$")
CONTINUI = {"liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini"}  # animazioni continue per tutto il video (video/src/Continuo.tsx): 1 visual per scena
TAPPE = {"statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio", "liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini", "statura", "terracotta", "sfera", "medico_egizio"}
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
    omini = "omini" in sc
    # Gio 19/12 (regia libera): copione con "su_misura" = animazione .tsx scritta apposta, una scena per frase.
    # Le regole dei vecchi omini (2 visual per scena, 150 parole, varietà di tipi) non valgono; resta il resto.
    sm = sc.get("su_misura") if isinstance(sc.get("su_misura"), dict) else None
    if sm:
        f = sm.get("file", "")
        if not f or not ((ROOT / f).exists() or (Path(__file__).resolve().parent.parent / "prove" / Path(f).name).exists()):
            err.append(f'su_misura: file "{f}" non trovato nel repo del canale')
        elif not re.search(r"export\s+const\s+Attuale\b", ((ROOT / f) if (ROOT / f).exists() else Path(__file__).resolve().parent.parent / "prove" / Path(f).name).read_text(encoding="utf-8")):
            err.append(f'su_misura: "{f}" deve esportare il componente `Attuale`')
    if not omini:  # vecchio stile: poteva chiedere fino a 75 s; gli omini MAI (Gio 15/12: 40-50 s)
        hi = min(75, int(sc.get("durata_max") or hi))
    elif sc.get("durata_max"):
        warn.append("durata_max ignorato: la durata viene da config video.durata_secondi")
    # misurato sui video montati: ~2,0 parole/s con voce +12% (anni e numeri letti per esteso pesano).
    # Gio 15/12 sera: "sulle parole non per forza, mantieni la durata che ci vuole: aumenta un po' la velocità"
    # -> omini con voce +20% (~2,3 parole/s): 90-110 parole stanno in ~50 s, errore oltre 115.
    vel = (sc.get("voce") or {}).get("velocita", "+0%")
    try:
        vel_n = int(re.sub(r"[^0-9-]", "", vel) or 0)
    except ValueError:
        vel_n = 0
    wps = 2.3 if omini and vel_n >= 18 else 2.0
    if sm:  # Gio 18/12: storie anche da 1:30-2:00
        hi, wps = int(sc.get("durata_max") or 125), 2.3
    n = sum(len(s.get("testo", "").split()) for s in sc["scene"])
    if (omini or sm) and vel_n > 8:
        warn.append(f'voce "{vel}": Gio 18/12 "la voce è troppo rapida" per raccontare: usa "velocita": "+5%"')
    if n > round(hi * wps):
        err.append(f"troppo lungo: {n} parole, massimo {round(hi * wps)} (= {hi} s): taglia i passaggi secondari")
    elif n > hi * wps - 5:
        warn.append(f"{n} parole: al limite dei {hi} s, se puoi togli qualche anno o numero letto per esteso")
    elif n < lo * wps:
        warn.append(f"corto: {n} parole (minimo consigliato {int(lo * wps)} = {lo} s)")
    # aggancio nei primi 2 secondi (Gio 15/12): la prima frase porta già la sorpresa o la domanda
    primo = sc["scene"][0].get("testo", "").strip() if sc["scene"] else ""
    prima_frase = re.split(r"(?<=[.!?])\s+", primo)[0]
    np = len(prima_frase.split())
    if np > (14 if sm else 9):
        err.append(f"aggancio lento: la prima frase ha {np} parole (massimo 9, meglio 4-7 = i primi 2 secondi): "
                   f"\"{prima_frase}\"")
    elif np > 7:
        warn.append(f"aggancio: prima frase di {np} parole, meglio 4-7 (i primi 2 secondi)")
    if re.match(r"(?i)\s*(oggi|ciao|benvenut|in questo video|ti sei mai chiesto|c'era una volta)", primo):
        err.append(f"aggancio: niente introduzioni (\"{primo[:30]}...\"): parti subito dalla sorpresa o dalla domanda")
    # Gio 15/12 notte: "non fare gli stessi video". Stessa persona/entità solo con una storia diversa.
    from difflib import SequenceMatcher
    def _n(t): return re.sub(r"[^a-zàèéìòù0-9 ]", " ", str(t).lower())
    prima = []
    try:
        prima += [(h.get("argomento", ""), h.get("titolo", "")) for h in json.loads((ROOT / "data/storico.json").read_text(encoding="utf-8"))]
    except Exception:
        pass
    for f in (ROOT / "data/copioni_pronti").glob("*.json"):
        if f.resolve() != path.resolve():
            try:
                x = json.loads(f.read_text(encoding="utf-8")); prima.append((x.get("argomento", ""), x.get("copione", {}).get("titolo", "")))
            except Exception:
                pass
    nomi = lambda t: {w for w in re.findall(r"\b[A-ZÀ-Ý][a-zà-ÿ]{3,}", str(t))} - {"Perché", "Come", "Quando", "Nel", "Nella", "Il", "La", "Gli", "Le", "Una", "Questo", "Questa"}
    mio_n = nomi(d.get("argomento", "")) | nomi(sc.get("titolo", ""))
    for a, t in prima:
        if max(SequenceMatcher(None, _n(d.get("argomento", "")), _n(a)).ratio(), SequenceMatcher(None, _n(sc.get("titolo", "")), _n(t)).ratio()) >= 0.72:
            err.append(f'video già fatto o già in scorta: "{t or a}". Scegli un altro argomento')
            break
    stessi = sorted({w for a, t in prima for w in (nomi(a) | nomi(t)) & mio_n})
    if stessi:
        warn.append(f"stessi nomi di un video già fatto o in scorta ({', '.join(stessi)}): va bene solo se la storia è "
                    "diversa (altro episodio, altro colpo di scena), non lo stesso fatto raccontato di nuovo")
    if omini:  # Gio 15/12 notte: 3 fasce al giorno (config video.fasce), ogni copione dice la sua
        fasce = set((cfg["video"].get("fasce") or {}).values())
        fa = d.get("fascia")
        if fasce and fa not in fasce:
            err.append(f'manca "fascia" al primo livello (una di {sorted(fasce)}: storia 08:00, crimine 12:00, relax 17:00)')
        testo_tutto = " ".join(s.get("testo", "") for s in sc["scene"]).lower()
        fumetti = " ".join(str(x.get("fumetto", "")) + " " + str(x.get("testo", "")) for t in sc["omini"].get("tappe", [])
                           for k in ("omini", "fumetti", "oggetti", "numeri") for x in t.get(k, []) if isinstance(x, dict)).lower()
        if fa == "crimine":
            # monetizzazione YouTube: niente dettagli macabri, niente glorificazione, fatti solidi
            crudi = [w for w in ("sangue", "cadaver", "decapit", "sgozz", "tortur", "smembr", "mutil", "brucia vivo", "sciolto nell'acido",
                                 "cervello", "budella", "massacr", "ammazz", "crivell", "kalashnikov", "fottut", "cazz", "merda")
                     if w in testo_tutto or w in fumetti]
            if crudi:
                err.append(f"crimine: parole troppo crude per la monetizzazione ({', '.join(crudi)}): racconta il fatto, non il dettaglio violento")
            if len(sc.get("ricerca", {}).get("fonti", [])) < 3:
                err.append("crimine: servono almeno 3 fonti affidabili in ricerca.fonti (giornali, sentenze, libri)")
            if not sc.get("ricerca", {}).get("persone_vive"):
                warn.append('crimine: aggiungi ricerca.persone_vive = lista delle persone vive nominate e per ognuna '
                            '"condannato in via definitiva" / "solo fatti pubblici" (oppure ["nessuna"])')
            armi = [x for t in sc["omini"].get("tappe", []) for x in t.get("omini", []) if x.get("oggetto") in ("fucile", "pistola")]
            if len(armi) > 2:
                warn.append(f"crimine: {len(armi)} omini con armi in mano: al massimo 2 in tutto il video, mai puntate contro qualcuno")
        t0 = (sc["omini"].get("tappe") or [{}])[0]
        late = [x for k in ("omini", "fumetti", "oggetti") for x in t0.get(k, []) if (x.get("ritardo") or 0) > 0.8]
        if late:
            warn.append("aggancio: nella prima tappa qualcosa entra dopo 0,8 s: nei primi 2 s deve già succedere tutto")
    if cfg["canale"].get("cta_finale", "").split()[0].lower() not in sc["scene"][-1]["testo"].lower():
        warn.append("l'ultima scena non contiene la frase finale del canale")
    tipi = []
    for i, s in enumerate(sc["scene"], 1):
        for k in SCENE_KEYS:
            if k not in s:
                err.append(f"scena {i}: manca '{k}'")
        vs = s.get("visuals", [])
        if len(vs) != 2 and not (len(vs) == 1 and (sm or vs[0].get("tipo") in CONTINUI)):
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
            if t == "pergamena" and not [r for r in v.get("righe", []) if r]:
                err.append(f"{where}: pergamena senza righe di testo")
            if t == "contatore" and not v.get("valore"):
                err.append(f"{where}: contatore senza valore")
            if t == "orologio" and not (v.get("ora_da") and v.get("ora_a")):
                err.append(f"{where}: orologio senza ora_da/ora_a")
    # Gio 14/12: "errori di dizione": ogni parola straniera deve avere la sua pronuncia (solo per la voce)
    import json as _js
    try:
        pron = set(_js.loads((ROOT / "data/pronuncia.json").read_text(encoding="utf-8")))
    except Exception:
        pron = set()
    pron |= set(sc.get("pronuncia") or {})
    testo = " ".join(s.get("testo", "") for s in sc["scene"])
    strane = sorted({w for w in re.findall(r"[A-Za-zÀ-ÿ]+", testo)
                     if (re.search(r"[kwyjKWYJ]|th|sh|ck|ou|ee|oo|ä|ö|ü|ß", w) or (w[0].isupper() and len(w) > 3 and re.search(r"[bcdfghmnprst]$", w))) and w not in pron
                     and not any(w in k.split() for k in pron)})
    if strane:
        warn.append("parole che sembrano straniere senza pronuncia (aggiungile al campo \"pronuncia\" o a "
                    f"data/pronuncia.json se la voce le sbaglia): {', '.join(strane)}")
    # frasi senza verbo, tipo telegramma ("Ferro, calotta tonda, maschera per gli occhi."): in italiano suonano sbagliate
    for f in re.split(r"(?<=[.!?])\s+", testo):
        parole = re.findall(r"[a-zà-ù']+", f.lower())
        if len(parole) >= 3 and not any(re.search(VERBO, p) for p in parole):
            warn.append(f"frase forse senza verbo (scrivila completa): \"{f.strip()}\"")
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
    continuo = bool(set(tipi) & CONTINUI) and sum(t in CONTINUI for t in tipi) >= len(tipi) * 0.6
    if sm:  # l'animazione su misura è il video intero: i controlli sui tipi di visual non servono
        return err, warn
    if not set(tipi) & NUOVE:
        warn.append("nessuna animazione su misura per questa storia (vedi passo 3b): aggiungine una")
    if c.get("titolo", 0) + c.get("telegramma", 0) + c.get("pergamena", 0) > 3:
        warn.append("più di 3 visual solo testo (titolo/telegramma/pergamena)")
    if len(c) < 5 and not continuo:  # un'animazione continua è un solo mondo per tutto il video: varietà di tipi non serve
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
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

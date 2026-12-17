"""Copione con Claude in tre passi: ricerca (web) -> scrittura narrativa -> revisione.

Prima si raccolgono i fatti veri, poi si scrive la storia SOLO su quei fatti:
così il racconto resta lineare invece di diventare un elenco di correzioni.
"""
from __future__ import annotations

import json

from .config import read_rules
from . import llm, quality

_PLACE = {"type": "object", "properties": {"nome": {"type": "string"}, "lon": {"type": "number"},
                                           "lat": {"type": "number"}},
          "required": ["nome", "lon", "lat"], "additionalProperties": False}

VISUAL_TYPES = ["atlante", "video", "titolo", "mappa", "mappa_immagine", "rotta", "orologio", "contatore", "telegramma", "corona",
                "dipinto", "navi", "fuoco", "bandiera", "linea_tempo", "confronto", "pergamena", "pannello", "dettaglio", "vetrina", "falena", "giro",
                "statua", "elmo", "schieramento", "ingranaggi", "macchina_analitica", "calendario", "archibugio", "liberta", "torre_pisa", "guerra_emu", "tordesillas", "omini", "statura", "terracotta", "sfera", "medico_egizio"]

VISUAL = {
    "type": "object",
    "properties": {
        "tipo": {"type": "string", "enum": VISUAL_TYPES},
        "righe": {"type": "array", "items": {"type": "string"}},
        "sotto": {"type": "string"},
        "cerca": {"type": "string"},
        "didascalia": {"type": "string"},
        "valore": {"type": "integer"},
        "luogo1": _PLACE,
        "luogo2": _PLACE,
        "ora_da": {"type": "string"},
        "ora_a": {"type": "string"},
    },
    "required": ["tipo", "righe", "sotto", "cerca", "didascalia", "valore", "luogo1", "luogo2", "ora_da", "ora_a"],
    "additionalProperties": False,
}

SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {
        "filo_narrativo": {"type": "string"},
        "titolo": {"type": "string"},
        "copertina": {"type": "array", "items": {"type": "string"}},
        "descrizione": {"type": "string"},
        "tag": {"type": "array", "items": {"type": "string"}},
        "scene": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "testo": {"type": "string"},
                    "cosa_si_vede": {"type": "string"},
                    "ricerca_video": {"type": "string"},
                    "ricerche_alternative": {"type": "array", "items": {"type": "string"}},
                    "visuals": {"type": "array", "items": VISUAL},
                },
                "required": ["testo", "cosa_si_vede", "ricerca_video", "ricerche_alternative", "visuals"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["filo_narrativo", "titolo", "copertina", "descrizione", "tag", "scene"],
    "additionalProperties": False,
}

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "voto": {"type": "integer"},
        "problemi": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["voto", "problemi"],
    "additionalProperties": False,
}

WRITER = """Sei un narratore di Shorts di storia in italiano, bravissimo a raccontare.
Racconti UNA storia sola, come la racconteresti a un amico al bar: chi, dove, cosa è successo,
e perché è incredibile. Lo spettatore deve capire tutto al primo ascolto, senza rivedere il video.

Regole d'oro:
- Una sola idea centrale. Niente liste di curiosità, niente "inoltre", niente digressioni.
- Ogni frase segue logicamente la precedente (causa -> effetto, prima -> dopo).
- Frasi corte (max 15 parole), parole semplici, niente subordinate annidate.
- Dai sempre il contesto prima del dettaglio: chi era, quando, dove.
- Al massimo 2 date in tutto il video, scritte in cifre (es. 1209): troppe date confondono.
- Ogni causa va spiegata: se succede qualcosa, di' subito perché (chi, per quale motivo).
- Non smentire miti a metà: racconta direttamente la versione vera, in modo sorprendente.
- Mai nominare il canale, chi ha proposto l'idea o persone dietro le quinte.

Esempio di ritmo giusto (altro argomento):
"La guerra più corta della storia è durata trentotto minuti. / Agosto 1896, isola di Zanzibar.
Il vecchio sultano muore, e il cugino prende il trono... senza chiedere il permesso agli inglesi. /
Gli inglesi gli danno un ultimatum: vattene entro le nove del mattino. / Lui non se ne va.
Alle nove e due minuti, le navi britanniche aprono il fuoco sul palazzo. / Alle nove e
quaranta è già tutto finito. Il sultano scappa, e la guerra entra nei libri come la più breve
di sempre."
"""


def _wps(lang: str) -> float:
    return 2.1 if lang == "it" else 2.3  # misurato: la voce Edge con le pause parla ~2 parole/s


def research(cfg: dict, item: dict) -> dict:
    """Una sola chiamata con ricerca web: trova la storia VERA e i fatti utili."""
    prompt = f"""Argomento proposto per uno Short di storia: {item['argomento']}
Angolo suggerito: {item.get('angolo', '')}

Usa la ricerca web (fonti affidabili) per capire cosa è vero.
- Se la premessa è un mito, trova la storia vera dietro, se è comunque interessante.
- Raccogli 6-10 fatti precisi e verificati (date, luoghi, persone, numeri) che servono a raccontarla.
- Scegli il dettaglio più sorprendente e un aggancio iniziale onesto.
- "usabile" = false solo se non c'è nessuna storia vera interessante da raccontare.

Rispondi alla fine con un blocco ```json:
{{"premessa_vera": true, "storia_vera": "riassunto in 3-4 frasi",
  "fatti": ["..."], "dettaglio_wow": "...", "aggancio_onesto": "...",
  "usabile": true, "motivo": "..."}}"""
    text = llm.ask(cfg["copione"]["modello"], "Sei uno storico scrupoloso che verifica le fonti.",
                   prompt, web_search=True, effort="medium")
    return llm.extract_json_block(text)


def write(cfg: dict, item: dict, facts: dict, feedback: str = "") -> dict:
    ch, vid = cfg["canale"], cfg["video"]
    lo, hi = vid["durata_secondi"]
    wps = _wps(ch["lingua"])
    prompt = f"""Argomento: {item['argomento']}

FATTI VERIFICATI (usa SOLO questi, non aggiungere altro):
{json.dumps(facts, ensure_ascii=False, indent=2)}

Prima scrivi "filo_narrativo": la storia in una frase (chi -> cosa succede -> perché stupisce).
Poi il copione, in questa struttura:
1. AGGANCIO (1 scena, max 12 parole): il fatto più strano, detto in modo diretto. Niente "Lo sapevi che".
2. CONTESTO (1-2 scene): quando, dove, chi. Lo spettatore deve orientarsi subito.
3. SVILUPPO (2-3 scene): cosa succede, in ordine cronologico.
4. SVOLTA (1 scena): il dettaglio più sorprendente.
5. CHIUSURA (1 scena): una frase che chiude il cerchio con l'aggancio + "{ch['cta_finale']}".

- Totale parlato: {int(lo * wps)}-{int(hi * wps)} parole. È un limite rigido.
- Scrivi per la voce: punteggiatura che guida le pause (virgole, puntini...).

ANIMAZIONI ("visuals"): per OGNI scena esattamente 2 visual, che si alternano mentre la voce parla.
Devono mostrare ESATTAMENTE ciò che dice la frase. Tipi disponibili (campi non usati: "" / 0 / [] /
luogo con nome "" e coordinate 0):
- "dipinto": foto, dipinto o incisione D'EPOCA da Wikimedia Commons. "cerca" = query IN INGLESE
  precisa (nome della persona + anno, nome dell'evento, "painting"/"engraving"/"photograph"),
  "didascalia" = chi/cosa si vede (max 30 caratteri). Usalo per persone e luoghi reali.
  "righe" = 2 parole di riserva se l'immagine non esiste.
- "video": ripresa video vera (stock Pixabay) per atmosfera e azione: mare in tempesta, fiamme, cavalli,
  rovine, candele, deserto, battaglia ricostruita... "cerca" = 2-3 parole IN INGLESE, soggetto concreto
  che esiste davvero nei video stock, senza nomi propri né persone famose. SOLO atmosfere senza tempo
  (pioggia, fuoco, mare, candele, cielo, rovine): mai oggetti di cui conta colore, epoca o forma (la clip
  mostrerebbe altro). Mai come primo visual.
- "mappa": zoom su un luogo con paese evidenziato e puntina. "luogo1" con nome in MAIUSCOLO e coordinate reali.
- "mappa_immagine": come "mappa" ma con una foto/dipinto d'epoca che appare sopra la mappa vicino al
  luogo ("cerca" in inglese come per "dipinto", "didascalia" breve). È il visual più spettacolare:
  usalo 2-3 volte quando la frase nomina una persona o un evento in un luogo preciso.
- "rotta": linea da "luogo1" a "luogo2" (viaggi, spedizioni, lettere, migrazioni).
- "titolo": 1-2 "righe" grandi (max 14 caratteri ciascuna) + "sotto" (data, luogo o spiegazione).
- "contatore": numero che sale fino a "valore", "sotto" = cosa conta (es. "SOLDATI", "ANNI").
- "orologio": ore che scorrono da "ora_da" a "ora_a" (HH:MM), "sotto" = titolo. Solo se l'ora conta.
- "telegramma": lettera/messaggio/ordine scritto a macchina: "sotto" = intestazione, "righe" = 3-4 righe brevi
  (max 24 caratteri l'una), parafrasi fedele del messaggio vero.
- "corona": corona d'oro che scende su un cuscino di velluto in una sala del trono, nome su un nastro rosso:
  "righe"[0] = nome breve, "sotto" = titolo/anno. SOLO per re e regine europei (incoronazioni, eredità al trono);
  per signori di altre culture (samurai, faraoni, sultani...) usa un'animazione adatta o un "titolo".
- "giro": la camera vola sulla mappa in rilievo da un paese all'altro senza stacchi; ogni paese si accende di un colore
  vivo, il nome compare scritto sopra e sotto salta fuori una nota. "righe" = da 2 a 5 voci "Paese: nota" con il nome
  italiano di uno stato di oggi e una nota di max 10 caratteri (es. "Francia: 1789", "Egitto: 1798"). Almeno 2 s per paese.
- "linea_tempo": linea del tempo animata da "righe"[0] a "righe"[1] (es. "3000 a.C.", "1600"), "sotto" = di cosa.
  Perfetta per "per secoli", "duemila anni dopo", salti nel tempo.
- "confronto": due riquadri che si scontrano con "VS": "righe"[0] contro "righe"[1] (max 10 caratteri l'uno),
  "sotto" = domanda o titolo. Per prima/dopo, mito/realtà, due rivali.
- "pergamena": pergamena antica che si srotola con testo scritto a mano e sigillo: "sotto" = intestazione,
  "righe" = 3-4 righe brevi (max 22 caratteri), "didascalia" = firma. Per lettere, decreti, trattati, diari.
- "pannello": armadio di un calcolatore/macchina antica con relè e lampadine che lampeggiano: "righe"[0] = nome
  (es. "MARK II"), "sotto" = luogo e anno, "valore" = numero del pezzo da evidenziare (0 = nessuno),
  "didascalia" con "falena"/"insetto" = un insetto appare nel pezzo evidenziato.
- "dettaglio": foto/dipinto d'epoca ("cerca") con cerchio rosso e freccia su un punto preciso:
  "luogo1" = {"nome": etichetta, "lon": x in % da sinistra, "lat": y in % dall'alto}. Per "guarda qui", firme, oggetti.
- "vetrina": oggetto ("cerca" = foto dell'oggetto) in una teca da museo con faretto: "righe"[0] = museo,
  "didascalia" = nome dell'oggetto, "sotto" = data. Per "oggi è conservato al museo...".
- "falena": una falena disegnata vola intorno a una lampadina accesa: "righe" = scritta breve. Per insetti, luce, notte.
- "statua": la Statua della Libertà (o una statua di rame) che cambia colore col tempo, con barra RAME -> VERDE:
  "valore" = percentuale di verde a fine scena (0 = rame lucido, 35 = bruno scuro, 60 = metà verde, 100 = tutta verde),
  "righe"[0] = anno, "sotto" = cosa succede. Usala in più scene con valori crescenti.
- "elmo": elmo vichingo di ferro (calotta tonda, "occhiali", cotta di maglia). "valore" = tappa: 0 = elmo vero, nel buio
  di un museo; 1 = a teatro, sotto il riflettore, gli spuntano le corna; 2 = le corna vengono barrate con un timbro
  ("didascalia" = scritta del timbro, es. "FALSO"). "righe"[0] = titolo, "sotto" = sottotitolo.
- "schieramento": battaglia in stile stampa giapponese: archibugieri in 3 file dietro una palizzata, stendardi, fiume.
  "valore" = tappa: 1 = file pronte con micce accese; 2 = le file sparano a turno (lampi, fumo); 3 = in più la carica
  di cavalleria che si infrange sulla palizzata. "righe"[0] = titolo, "sotto" = sottotitolo. Per battaglie con armi da fuoco.
- "ingranaggi": ruote dentate di bronzo (meccanismo antico). "valore" = tappa: 0 = blocco corroso uscito dal mare con una
  ruota che affiora; 1 = i raggi X lo attraversano e dentro compaiono le ruote; 2 = le ruote ricostruite girano insieme;
  3 = davanti si apre il quadrante con Sole e Luna che girano (la Luna cambia fase). "righe"[0] = titolo, "sotto".
- "macchina_analitica": colonne di ruote numerate d'ottone che girano (Babbage). "valore" = tappa: 1 = la macchina gira;
  2 = entra la catena di schede perforate; 3 = escono i risultati (numeri di Bernoulli, oppure note musicali se
  "didascalia" contiene "musica"). "righe"[0] = titolo, "sotto".
- "calendario": pagina di OTTOBRE 1582. "valore" = tappa: 1 = il mese normale; 2 = i giorni dal 5 al 14 vengono barrati
  e cadono; 3 = il calendario vero: giovedì 4 e subito venerdì 15, con freccia. "righe"[0] = titolo, "sotto".
- "archibugio": bottega del fabbro. "valore" = tappa: 0 = katana che luccica; 1 = archibugio che spara; 2 = la copia
  disegnata sotto l'originale; 3 = zoom sulla vite che chiude la canna; 4 = archibugi che si moltiplicano. "righe"[0], "sotto".
- "statura": stanza dell'Ottocento con righello in piedi/pollici francesi e centimetri, Napoleone disegnato. "valore" = tappa:
  1 = lui accanto al righello; 2 = lente "un pollice" francese contro inglese e sagoma più bassa barrata; 3 = accanto al
  francese medio, cartellino con l'altezza; 4 = in mezzo ai granatieri col colbacco; 5 = vignetta: si rimpicciolisce sul
  palmo di una mano, arriva un cannocchiale. "righe"[0] = cartellino, "sotto". Per altezze, misure, miti sulle persone.
- "terracotta": esercito di terracotta. "valore" = tappa: 0 = esercito davanti al tumulo; 1 = siccità, contadini che scavano
  un pozzo; 2 = esce una testa d'argilla e una punta di freccia di bronzo; 3 = la fossa con file di soldati; 4 = cavalli e
  carro; 5 = volti tutti diversi; 6 = soldato dipinto che perde i colori; 7 = tumulo mai aperto con fiumi di mercurio.
- "sfera": la forma della Terra. "valore" = tappa: 0 = Terra piatta col mare che cade, timbro FALSO; 1 = libro medievale
  "De sphaera" con la sfera che gira; 2 = nave che sparisce dietro la curva del mare (prima lo scafo, poi l'albero);
  3 = mano del re col globo e la croce; 4 = libro del 1828 su Colombo che esce dal torchio; 5 = rotta: il Giappone di
  Colombo (vicino) contro quello vero (4 volte più lontano). "righe"[0] = titolo, "sotto".
- "medico_egizio": medicina nell'antico Egitto. "valore" = tappa: 1 = papiro lungo che si srotola; 2 = visita col polso;
  3 = tre verdetti in cartigli; 4 = ferita cucita e miele; 5 = cervello disegnato sul papiro. "righe"[0], "sotto".
- ANIMAZIONE CONTINUA "guerra_emu" (1 solo visual per scena, tutto il video nello stesso campo di grano australiano del
  1932, contatori fissi EMÙ / data / SOLDATI): "valore" = tappa 0-10 (0 spari e fuga, 1 veterano contadino, 2 arrivano
  20.000 emù, 3 camion con soldati e mitragliatrici, 4 si dividono, 5 pozza e mitragliatrice inceppata, 6 camion che
  insegue, 7 giornale, 8 il conto dei colpi, 9 emù "carro armato", 10 corrono ancora). "righe"[0] = cartellino.
- "navi": flotta che spara (battaglie navali). "fuoco": edificio in fiamme. "bandiera": bandiera
  che viene abbattuta ("sotto" = titolo).
IL VIDEO DEVE INTRATTENERE, non sembrare una presentazione di scritte: un'animazione principale a tappe fatta per
la storia (statua, elmo, schieramento, ingranaggi, macchina_analitica, calendario, pannello, giro...) che torna in
almeno metà delle scene e si trasforma con la voce; immagini d'epoca ("dipinto"/"mappa_immagine") solo come pop-up,
al massimo 3; al massimo 2 "video" (solo atmosfere senza tempo: pioggia, fuoco, mare, cielo).
Visual fatti solo di testo ("titolo" + "telegramma") al massimo 3 in tutto il video. Alterna sempre
immagine vera -> animazione -> immagine vera.
mai due scritte uguali o quasi uguali, mai la stessa mappa o lo stesso luogo due volte. Varia i tipi (almeno 5 tipi diversi nel video), alterna immagini d'epoca e animazioni,
non ripetere lo stesso tipo due volte di fila. Il primo visual deve colpire subito (aggancio).
Scritte brevissime: lo spettatore le legge in 2 secondi.
- "cosa_si_vede": descrivi IN INGLESE, in 6-12 parole, l'inquadratura ideale per quella scena
  (es. "close up of an old clay jar full of golden honey").
- "ricerca_video" (solo riserva, se le animazioni falliscono): 2-3 parole IN INGLESE, un SOGGETTO CONCRETO e fotografabile che esiste in
  video stock (es. "honey jar", "pyramids desert", "old sailing ship", "candle dark room",
  "ancient ruins"). Mai persone famose, mai concetti astratti, mai date.
  Mai nomi di città o luoghi famosi da soli (danno riprese moderne): descrivi invece
  come appariva all'epoca ("medieval stone college", "gothic church interior").
  "ricerche_alternative": 2 query più generiche ma coerenti con l'atmosfera (riserva).
- "copertina": 2 righe brevissime (max 12 caratteri l'una) per la copertina, che fanno venire voglia di
  guardare: il paradosso o la promessa del video (es. ["LE CAROTE", "ERANO VIOLA"]). Mai uguali al titolo.
- Titolo: max 60 caratteri, specifico, senza #. Descrizione: 2-3 frasi + 3 hashtag (incluso #shorts). Tag: 8-12.

Regole di stile del canale (aggiornate in base alle statistiche):
{read_rules()}
{quality.lessons()}
{('PROBLEMI DELLA VERSIONE PRECEDENTE DA CORREGGERE: ' + feedback) if feedback else ''}"""
    return llm.ask_json(cfg["copione"]["modello"], WRITER, prompt, SCRIPT_SCHEMA, effort="high")


def review(cfg: dict, script: dict, facts: dict) -> dict:
    """Revisione da spettatore: chiarezza, filo logico, fedeltà ai fatti (senza web)."""
    testo = "\n".join(f"{i+1}. {s['testo']}" for i, s in enumerate(script["scene"]))
    prompt = f"""Sei uno spettatore italiano di 25 anni che non sa nulla dell'argomento.
Ascolti questo Short una volta sola. Fatti verificati di riferimento:
{json.dumps(facts.get('fatti', []), ensure_ascii=False)}

Copione:
{testo}

Dai un voto 1-10 su: si capisce al primo ascolto? c'è UNA storia con un filo logico?
l'aggancio ti fa restare? il finale chiude bene? ci sono affermazioni non presenti nei fatti?
Elenca i problemi concreti (frase per frase). Voto 8+ solo se lo pubblicheresti così."""
    return llm.ask_json(cfg["copione"]["modello"], "Sei un critico severo ma giusto.",
                        prompt, REVIEW_SCHEMA, effort="low")


def _limit(cfg: dict) -> int:
    return int(cfg["video"]["durata_secondi"][1] * _wps(cfg["canale"]["lingua"]))


def generate(cfg: dict, item: dict) -> dict:
    facts = research(cfg, item) if cfg["copione"]["controllo_fatti"] else {"fatti": []}
    if facts and facts.get("usabile") is False:
        raise RuntimeError(f"Argomento non usabile: {facts.get('motivo', '')}")
    best, feedback = None, ""
    for _ in range(cfg["copione"]["max_tentativi"]):
        script = write(cfg, item, facts, feedback)
        rev = review(cfg, script, facts)
        n = sum(len(sc["testo"].split()) for sc in script["scene"])
        if n > _limit(cfg):  # troppo lungo: il video supererebbe la durata massima
            rev["voto"] = min(rev.get("voto", 0), 6)
            rev.setdefault("problemi", []).insert(
                0, f"TROPPO LUNGO: {n} parole, il massimo è {_limit(cfg)}. Taglia le parti che non servono alla storia.")
        script["voto_revisione"] = rev.get("voto", 0)
        script["problemi_corretti"] = rev.get("problemi", [])
        if best is None or script["voto_revisione"] > best["voto_revisione"]:
            best = script
        if script["voto_revisione"] >= 8:
            break
        feedback = "; ".join(rev.get("problemi", []))
    best["ricerca"] = facts
    best["affermazioni"] = facts.get("fatti", [])
    return best

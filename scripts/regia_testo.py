"""Regia del testo (Gio 18/12): prima capire che video è, poi un racconto su misura per ogni idea. 0 crediti API.

Procedura completa: docs/regia-testo.md. Due comandi, dal repo del canale:
  CANALE_DIR=$PWD python3 <motore>/scripts/regia_testo.py dossier --idea "argomento"
      -> chi è il canale, che tipo di testo fa davvero (letto dagli ultimi copioni), forme di racconto adatte,
         la traccia della regia da compilare dopo una ricerca breve.
  CANALE_DIR=$PWD python3 <motore>/scripts/regia_testo.py controlla data/copioni_pronti/FILE.json [...]
      -> avvisi sul racconto (mai errori: esce sempre con 0, non blocca niente).
  CANALE_DIR=$PWD python3 <motore>/scripts/regia_testo.py impara
      -> riscrive data/regia/canale.md: come racconta il canale, imparato dai suoi copioni (il dossier lo crea da solo).
Interruttore `regia_testo` nel config.yaml del canale (Gio 18/12): "su_misura" (o true) = regia per ogni idea, come
Storia; "fisso" = il canale sa già come raccontare (Mappamondo): il motore impara il suo modo e lo tiene, niente ricerca.
Senza la riga = spento, il comando non fa niente. Ricerca UNA volta per tipo di storia, salvata come ricetta in
data/regia/<tipo>.md del canale e riusata per tutti i video di quel tipo (consistenza, pochi minuti, 0 crediti API).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(os.environ.get("CANALE_DIR") or Path.cwd())

STOP = set("""della delle degli dello dalla dalle dagli nella nelle negli sulla sulle sugli questo questa questi queste
quello quella quelli quelle anche ancora perché quando mentre sono stato stata erano hanno avere essere fatto fatta
tutto tutti tutte tutta molto molti molte sempre senza dopo prima oggi però quindi allora così dove come cosa ogni
loro lui lei noi voi segui canale prossima storia video""".split())

SVOLTE = re.compile(r"\b(ma|però|quindi|così|allora|solo che|eppure|invece|finché|peccato|tranne|nonostante|"
                    r"anzi|ecco perché|per questo|il problema|risultato|insomma|e invece|e se)\b", re.I)
ELENCO = re.compile(r"^(primo|secondo|terzo|quarto|inoltre|un'altra|un altro|altra curiosità|anche|e poi|poi)\b", re.I)
RIEMPITIVI = re.compile(r"^(lo sapevi|sapevi che|ciao|oggi vi|oggi ti|in questo video|benvenut)", re.I)

FORME = [  # (parole chiave nel tipo di video o nell'idea, forma suggerita)
    (r"colpo|rapina|truffa|furto|hacker|bucat|piano", "colpo o piano: obiettivo -> piano -> intoppo -> svolta -> prezzo"),
    (r"boss|capo|ascesa|nato|diventa|impero|re |regno", "ascesa e caduta: da nessuno a capo -> l'errore che lo tradisce"),
    (r"latitant|caccia|fuga|evaso|scappa|ricercat|arrest", "caccia: chi scappa, chi insegue, l'indizio che lo frega"),
    (r"perch|mistero|segreto|nessuno sa|origine", "mistero / perché: la domanda, le risposte sbagliate, quella vera"),
    (r"cambia|assurd|strano|unico|mai|isola|confine|legge", "fatto assurdo: l'assurdo -> come ci si è arrivati -> come funziona oggi -> il dettaglio in più"),
    (r"deepfake|telefono|funziona|trucco|come ha|inganno|falso", "trucco o meccanismo: mostrare l'effetto -> smontarlo passo per passo"),
    (r"ogni paese|di ogni|regione|giro|mondo|classifica|europa", "giro / classifica: una domanda che lega le tappe, ogni tappa col suo perché o contrasto, la più sorprendente per ultima"),
    (r"indovina|quiz|vero o falso|riconosci", "quiz: sfida -> indizi che crescono -> pausa -> risposta -> il bonus che nessuno sapeva"),
    (r"guerra|gang|clan|rival|contro|scontro|tregua", "scontro: due parti, cosa le divide, l'escalation, chi vince e a che prezzo"),
]


def _frasi(testo: str) -> list[str]:
    return [f.strip() for f in re.split(r"(?<=[.!?…])\s+", testo.replace("⏱", " ")) if f.strip()]


def _parole_chiave(testo: str) -> set[str]:
    return {w[:5] for w in re.findall(r"[a-zà-ù]+", testo.lower()) if len(w) >= 5 and w not in STOP}


def _copioni(n: int = 10) -> list[dict]:
    """Gli ultimi copioni del canale (pronti e archiviati), letti dai file in data/."""
    trovati = []
    for f in (ROOT / "data").rglob("*.json"):
        if f.stat().st_size > 400_000:
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        c = d.get("copione") if isinstance(d, dict) else None
        if isinstance(c, dict) and c.get("scene"):
            trovati.append((f.name, d))
    trovati.sort(key=lambda x: x[0])
    return [d for _, d in trovati[-n:]]


def _cfg() -> dict:
    f = ROOT / "config.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}) if f.exists() else {}


def modo() -> str:
    """"su_misura" (regia per ogni idea, ricette per tipo di storia), "fisso" (il canale ha già il suo modo), "" = spento."""
    v = _cfg().get("regia_testo")
    return "su_misura" if v is True or v == "su_misura" else ("fisso" if v == "fisso" else "")


def stile(cs: list[dict]) -> str:
    """Come scrive davvero il canale, letto dai suoi copioni: è la ricetta del canale (data/regia/canale.md)."""
    ch = _cfg().get("canale") or {}
    vid = _cfg().get("video") or {}
    r = ["# Come racconta questo canale (imparato dai suoi copioni)", ""]
    for k in ("nicchia", "tono", "pubblico", "lingua", "motore"):
        if ch.get(k):
            r.append(f"- {k}: {ch[k]}")
    if vid.get("durata_secondi"):
        r.append(f"- durata del parlato: {vid['durata_secondi']} s")
    if not cs:
        r.append("- nessun copione ancora: canale nuovo, parti da nicchia e tono")
        return "\n".join(r)
    formati = Counter(str(d.get("formato") or d.get("fascia") or "?") for d in cs)
    scene = [len(d["copione"]["scene"]) for d in cs]
    parole = [sum(len(s.get("testo", "").split()) for s in d["copione"]["scene"]) for d in cs]
    tutte = [f for d in cs for s in d["copione"]["scene"] for f in _frasi(s.get("testo", ""))]
    r += [f"- formati: {', '.join(f'{k} ×{v}' for k, v in formati.most_common())}",
          f"- scene per video: {min(scene)}-{max(scene)}; parole per video: {min(parole)}-{max(parole)} "
          f"(~{round(sum(parole) / max(1, sum(scene)))} per scena, ~{round(sum(len(f.split()) for f in tutte) / max(1, len(tutte)))} per frase)",
          f"- domande allo spettatore: {sum(f.endswith('?') for f in tutte)} su {len(tutte)} frasi; "
          f"pause quiz ⏱: {'sì' if any('⏱' in s.get('testo', '') for d in cs for s in d['copione']['scene']) else 'no'}",
          "", "## Esempi (inizio -> fine)"]
    for d in cs[-5:]:
        sc = d["copione"]["scene"]
        r.append(f"- {d['copione'].get('titolo', '')} ({d.get('formato', '')})\n  inizio: {sc[0].get('testo', '')[:120]}\n"
                 f"  fine:   {sc[-1].get('testo', '')[:120]}")
    return "\n".join(r)


def impara(forza: bool = False) -> Path:
    """Salva (o aggiorna con forza) la ricetta del canale in data/regia/canale.md."""
    f = ROOT / "data" / "regia" / "canale.md"
    if forza or not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(stile(_copioni()) + "\n", encoding="utf-8")
    return f


def dossier(idea: str) -> None:
    ch = _cfg().get("canale") or {}
    cs = _copioni()
    f = impara()
    print("# 1. CHE VIDEO È (ricetta del canale: data/regia/canale.md, il motore la impara da solo dai copioni)\n")
    print(f.read_text(encoding="utf-8"))
    if modo() == "fisso":
        print("\n# QUESTO CANALE HA GIÀ IL SUO MODO DI RACCONTARE")
        print("Segui la ricetta del canale qui sopra: stessa forma, stesso ritmo, stessa lunghezza. Niente ricerca e")
        print("niente forma nuova: cambiano solo i contenuti dell'idea" + (f" ({idea})" if idea else "") + ".")
        print("Nessun campo nuovo nel copione: le regole del canale restano quelle di sempre.")
        return
    testo_tipo = " ".join([idea, str(ch.get("nicchia", "")), " ".join(str(d.get("formato", "")) for d in cs[-3:])]).lower()
    adatte = [x for pat, x in FORME if re.search(pat, idea.lower())] or [x for pat, x in FORME if re.search(pat, testo_tipo)]
    print("\n# 2. L'IDEA" + (f": {idea}" if idea else ""))
    print("Rispondi in una riga: domanda dopo la prima frase / risposta finale / emozione / cosa la rende diversa.")
    ricette = [r for r in sorted((ROOT / "data" / "regia").glob("*.md")) if r.name != "canale.md"]
    print("\n# 3. RICETTA DEL TIPO DI STORIA (ricerca solo se manca)")
    if ricette:
        print("Ricette già pronte: se una va bene per l'idea, USALA e adatta solo i dettagli (niente ricerca):")
        for r in ricette:
            righe = r.read_text(encoding="utf-8").strip().splitlines()
            print(f"- data/regia/{r.name}: {righe[0].lstrip('# ') if righe else ''}")
    print("Se nessuna va bene (tipo di storia nuovo): 2-3 ricerche web su come si racconta bene QUEL tipo di storia")
    print(f"(es. \"{idea or 'argomento'}\" shorts / reel / storia raccontata), annota il meccanismo (da dove partono, cosa")
    print("nascondono fino a quando, come chiudono), non le frasi, e salvalo in data/regia/<tipo>.md per i prossimi video.")
    print("\n# 4. FORME CHE PROBABILMENTE SERVONO (scegli tu, o un'altra se la storia lo chiede)")
    for x in (adatte or [x for _, x in FORME])[:3]:
        print(f"- {x}")
    print("\n# 5. REGIA DA METTERE NEL COPIONE (campo \"regia\")")
    print(json.dumps({"tipo_video": "", "domanda": "", "risposta": "", "emozione": "", "forma": "",
                      "perche_questa_forma": "", "dalla_ricerca": [], "agganci_provati": ["", "", ""],
                      "ricetta": "data/regia/<tipo>.md"}, ensure_ascii=False, indent=1))
    print("\nPoi scrivi il testo (semplice) seguendo la regia e lancia: regia_testo.py controlla FILE.json")


def controlla(path: Path) -> list[str]:
    d = json.loads(path.read_text(encoding="utf-8"))
    c = d.get("copione", d)
    scene = [s.get("testo", "") for s in c.get("scene", [])]
    if not scene:
        return ["nessuna scena"]
    av = []
    regia = c.get("regia") or {}
    fisso = modo() == "fisso"
    if fisso:  # il canale ha già il suo modo (regole sue): il motore non chiede né cambia niente
        return av
    if not regia:
        av.append("manca \"regia\": prima capire domanda, risposta, emozione e forma (docs/regia-testo.md)")
    else:
        for k in ("domanda", "risposta", "forma"):
            if not str(regia.get(k, "")).strip():
                av.append(f"regia: manca '{k}'")
        if len([a for a in regia.get("agganci_provati", []) if str(a).strip()]) < 3:
            av.append("regia: prova almeno 3 agganci diversi e tieni il migliore")
    forma = ("giro " if fisso else "") + str(regia.get("forma", "")).lower() + " " + str(d.get("formato", "")).lower()
    a_tappe = bool(re.search(r"giro|classifica|quiz|indovina|vero|falso|paese|regione|atlante", forma))
    frasi = [f for s in scene for f in _frasi(s)]
    if RIEMPITIVI.search(scene[0].strip()):
        av.append(f"aggancio con riempitivo: \"{scene[0][:40]}...\": parti dal fatto")
    elenco = [f for f in frasi if ELENCO.search(f)]
    if len(elenco) >= 3:
        av.append(f"{len(elenco)} frasi da elenco ({'; '.join(e[:30] for e in elenco[:3])}...): "
                  "lega i fatti con un perché, non con 'e poi'")
    svolte = sum(bool(SVOLTE.search(s)) for s in scene)
    if not a_tappe and svolte < max(1, len(scene) // 5):
        av.append(f"solo {svolte} svolte in {len(scene)} scene: tra due frasi ci vuole 'ma' o 'quindi', non 'e poi'")
    if a_tappe:
        nude = [s for s in scene[1:-1] if len(s.split()) < 6]
        if len(nude) > len(scene) // 2:
            av.append("molte tappe sono solo un nome: dai a ogni tappa il suo perché, un contrasto o un dettaglio vero")
        if not regia.get("domanda") and not fisso:
            av.append("giro/quiz senza una domanda che leghi le tappe: quale sorpresa tiene lo spettatore fino all'ultima?")
    cta = str((_cfg().get("canale") or {}).get("cta_finale", ""))
    fine = " ".join(scene[-2:])
    if cta:
        fine = fine.replace(cta, "")
    inizio = _parole_chiave(scene[0] + " " + str(regia.get("domanda", "")))
    if not (inizio & _parole_chiave(fine)):
        av.append("il finale non riprende l'inizio: l'ultima frase dovrebbe rispondere all'aggancio con le sue parole")
    if regia.get("risposta") and not (_parole_chiave(regia["risposta"]) & _parole_chiave(" ".join(scene[-3:]))):
        av.append("la 'risposta' della regia non arriva nelle ultime scene")
    prime = Counter(" ".join(f.split()[:2]).lower() for f in frasi if len(f.split()) > 2)
    for p, n in prime.items():
        if n >= 4 and not a_tappe:
            av.append(f"{n} frasi iniziano con \"{p}\": varia il ritmo")
    return av


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("dossier")
    p.add_argument("--idea", default="")
    p = sub.add_parser("impara")
    p = sub.add_parser("controlla")
    p.add_argument("file", nargs="+")
    a = ap.parse_args()
    if not modo():
        print("regia del testo spenta per questo canale (regia_testo: su_misura o fisso nel config.yaml per accenderla)")
        return 0
    if a.cmd == "impara":
        print(f"ricetta del canale aggiornata: {impara(forza=True)}")
        return 0
    if a.cmd == "dossier":
        dossier(a.idea)
        return 0
    for f in a.file:
        av = controlla(Path(f))
        print(f"\n{f}: {'racconto OK' if not av else f'{len(av)} avvisi sul racconto'}")
        for x in av:
            print(f"  avviso: {x}")
    return 0  # solo consigli: non blocca mai il push


if __name__ == "__main__":
    sys.exit(main())

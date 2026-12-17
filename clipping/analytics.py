"""Agente settimanale: legge le statistiche YouTube e aggiorna le regole di copione/montaggio.

Le regole stanno in data/regole.md e vengono lette a ogni nuovo copione e a ogni nuova
generazione di argomenti. Il report della settimana finisce in data/report/.
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta

from .config import DATA, load_config, read_rules
from . import llm, topics, youtube

SCHEMA = {
    "type": "object",
    "properties": {
        "report": {"type": "string"},
        "nuove_regole": {"type": "string"},
    },
    "required": ["report", "nuove_regole"],
    "additionalProperties": False,
}


def main() -> int:
    cfg = load_config()
    from . import views
    views.main()  # views VERE in data/views.json (statistiche.json qui sotto è in ritardo di 2-3 giorni)
    hist = [h for h in topics.history() if h.get("video_id")]
    if len(hist) < 5:
        print("Meno di 5 video pubblicati: aspetto più dati.")
        return 0
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=28)
    stats = {r["video"]: r for r in youtube.video_stats([h["video_id"] for h in hist],
                                                        start.isoformat(), end.isoformat())}
    rows = []
    for h in hist:
        s = stats.get(h["video_id"])
        if s:
            rows.append({"titolo": h["titolo"], "argomento": h["argomento"], "formato": h.get("formato"),
                         "pubblicato": h.get("pubblicazione"), **s})
    if not rows:
        print("Nessuna statistica disponibile ancora.")
        return 0

    (DATA / "statistiche.json").write_text(json.dumps({
        "attenzione": "YouTube Analytics: in ritardo di 2-3 giorni e sottostimato. Views vere in data/views.json; "
                      "qui usare solo la ritenzione (averageViewPercentage) dei video vecchi di almeno 3 giorni.",
        "dal": start.isoformat(), "al": end.isoformat(), "video": rows},
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
    if cfg.get("claude_qui", {}).get("statistiche", True):
        print("Statistiche salvate in data/statistiche.json: le analizza Claude qui (0 crediti API).")
        return 0
    runs = json.loads((DATA / "esecuzioni.json").read_text()) if (DATA / "esecuzioni.json").exists() else []
    qual = [{"titolo": r.get("titolo"), "aggancio": (r.get("testo") or "")[:90], "tipi_visual": r.get("tipi_visual"),
             **{k: v for k, v in r.get("qualita", {}).items() if k != "coerenza_scene"}}
            for r in runs[-14:] if r.get("qualita")]
    prompt = f"""Sei l'analista di un canale YouTube Shorts automatico ({cfg['canale']['nicchia']}).
Ecco le statistiche degli ultimi 28 giorni per video (averageViewPercentage = retention media):
{json.dumps(rows, ensure_ascii=False, indent=1)}

Controlli qualità automatici degli ultimi video (coerenza immagini, voto copione, ritmo, volume):
{json.dumps(qual, ensure_ascii=False, indent=1)}

Regole di stile attuali (usate per scrivere i copioni e scegliere gli argomenti):
---
{read_rules()}
---

Guarda soprattutto: retention media (averageViewPercentage) e quanto i video vengono guardati
fino in fondo. Confronta i tipi di animazione usati, la durata, l'aggancio e il voto qualità
dei video migliori e peggiori: cosa hanno in comune quelli che tengono di più?

1. "report": analisi breve in italiano (max 250 parole): cosa funziona, cosa no, con numeri.
2. "nuove_regole": riscrivi il file di regole (markdown, max 40 righe). Mantieni ciò che
   funziona, cambia ciò che i dati smentiscono, aggiungi al massimo 3 nuove regole concrete
   (aggancio, lunghezza, formati, sotto-temi da spingere o evitare). Niente regole che
   spingano a contenuti ripetitivi o fuorvianti: la varietà è obbligatoria."""
    out = llm.ask_json(cfg["copione"]["modello"], "Analista dati YouTube, pratico e preciso.",
                       prompt, SCHEMA, effort="high")
    (DATA / "regole.md").write_text(out["nuove_regole"].strip() + "\n", encoding="utf-8")
    rep_dir = DATA / "report"
    rep_dir.mkdir(exist_ok=True)
    (rep_dir / f"{date.today().isoformat()}.md").write_text(out["report"].strip() + "\n", encoding="utf-8")
    print(out["report"])
    from . import runlog
    runlog.log_cost("analisi settimanale")
    return 0


if __name__ == "__main__":
    sys.exit(main())

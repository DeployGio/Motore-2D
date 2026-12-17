"""Coda degli argomenti e storico anti-ripetizioni."""
from __future__ import annotations

import json
import os
import re
import unicodedata
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

from .config import DATA, read_rules
from . import llm, varieta

QUEUE = DATA / "argomenti.json"
HISTORY = DATA / "storico.json"


def _load(path) -> list:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def _save(path, items: list) -> None:
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", "", s).strip()


def is_duplicate(topic: str, seen: list[str], threshold: float = 0.72) -> bool:
    t = _norm(topic)
    return any(SequenceMatcher(None, t, _norm(s)).ratio() >= threshold for s in seen)


def history() -> list:
    return _load(HISTORY)


def seen_topics() -> list[str]:
    return [h["argomento"] for h in history()] + [q["argomento"] for q in _load(QUEUE)]


TOPICS_SCHEMA = {
    "type": "object",
    "properties": {
        "argomenti": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "argomento": {"type": "string"},
                    "angolo": {"type": "string"},
                    "formato": {"type": "string"},
                },
                "required": ["argomento", "angolo", "formato"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["argomenti"],
    "additionalProperties": False,
}


def refill(cfg: dict) -> int:
    """Se la coda è corta, chiede a Claude nuovi argomenti non ancora trattati."""
    queue = _load(QUEUE)
    if len(queue) >= cfg["coda_argomenti"]["minimo_in_coda"]:
        return 0
    if not cfg.get("claude_qui", {}).get("api_argomenti", False):
        print(f"Coda corta ({len(queue)}): la riempie Claude qui (API per gli argomenti disattivata)")
        return 0
    if cfg.get("claude_qui", {}).get("argomenti") and len(queue) >= 3:
        print(f"Coda corta ({len(queue)}): la riempie Claude qui (gratis), API solo se quasi vuota")
        return 0
    seen = seen_topics()
    ch = cfg["canale"]
    prompt = f"""Genera {cfg['coda_argomenti']['nuovi_per_volta']} argomenti per YouTube Shorts.
Nicchia: {ch['nicchia']}. Lingua: {ch['lingua']}. Pubblico: {ch['pubblico']}.

Requisiti:
- Ogni argomento è un fatto specifico, verificabile e sorprendente (non generico).
- Varia molto: sotto-temi diversi, epoche/luoghi diversi, e alterna i formati
  (fatto singolo, "cosa succederebbe se", mito da sfatare, confronto di scale, storia di una scoperta).
- "angolo" = il dettaglio che rende il video unico. "formato" = uno dei formati sopra.
- NON ripetere né parafrasare questi argomenti già usati:
{json.dumps(seen[-300:], ensure_ascii=False)}

Regole di stile attuali del canale:
{read_rules()}

Esempi di idee che piacciono a Gio (ispirati a questo livello e tono, senza copiarli né ripeterli):
{(DATA / "ispirazione.md").read_text(encoding="utf-8") if (DATA / "ispirazione.md").exists() else ""}"""
    out = llm.ask_json(cfg["copione"]["modello"], "Sei l'editor di un canale educativo di Shorts.",
                       prompt, TOPICS_SCHEMA)
    added = 0
    for item in out["argomenti"]:
        if not is_duplicate(item["argomento"], seen):
            item["aggiunto"] = datetime.now(timezone.utc).isoformat()
            queue.append(item)
            seen.append(item["argomento"])
            added += 1
    _save(QUEUE, queue)
    return added


def pop() -> dict:
    queue = _load(QUEUE)
    if not queue:
        raise RuntimeError("Coda argomenti vuota")
    item = queue.pop(0)
    _save(QUEUE, queue)
    return item


def take(argomento: str) -> dict | None:
    """Toglie dalla coda l'argomento indicato (usato con i copioni scritti da Claude qui)."""
    queue = _load(QUEUE)
    for i, it in enumerate(queue):
        if _norm(it["argomento"]) == _norm(argomento):
            item = queue.pop(i)
            _save(QUEUE, queue)
            return item
    return None


READY = DATA / "copioni_pronti"


def fascia_of(doc: dict) -> str:
    """Fascia del copione (Gio 15/12): "storia" (08:00), "crimine" (12:00), "relax" (17:00). Senza campo = storia."""
    return str(doc.get("fascia") or doc.get("copione", {}).get("fascia") or "storia").strip().lower()


def next_ready(only: str = "", fascia: str = "", voluto: str = "", atlante: bool = False) -> tuple[Path, dict] | None:
    """Il copione pronto più vecchio (scritto da Claude qui, senza crediti API), se c'è.
    Format "omini" (canale storia): con `fascia` prende prima un copione di quella fascia; se non ce n'è, il più
    vecchio di qualsiasi fascia (meglio un video della fascia sbagliata che nessun video).
    Format "atlante" (Mappamondo, atlante=True): `voluto` = format che spetta all'orario (clipping/palinsesto.py,
    Gio 17/12): prima un copione di quel format con un'idea nuova; se non c'è, il primo disponibile."""
    if atlante:
        return _next_atlante(only, voluto)
    if fascia:
        hit = _next_storia(only, fascia)
        if hit:
            return hit
        print(f"Nessun copione pronto per la fascia '{fascia}': uso il primo disponibile")
    return _next_storia(only, "")


def _next_atlante(only: str, voluto: str) -> tuple[Path, dict] | None:
    if voluto and not only:
        from . import palinsesto
        tutti = []
        for p in sorted(READY.glob("*.json")) if READY.exists() else []:
            try:
                tutti.append((p, json.loads(p.read_text(encoding="utf-8"))))
            except Exception:
                pass
        giusti = [p.name for p, d in tutti if palinsesto.format_di(d) == voluto]
        for nome in giusti:
            r = _next_atlante(nome, "")
            if r and r[0].name == nome and not (r[1].get("solo_privato")) and (
                    r[1].get("rifacimento") or not varieta.problemi(r[1].get("argomento", ""), varieta.recenti(), r[1].get("famiglia", ""))):
                print(f"Orario da {voluto}: prendo {nome}")
                return r
        print(f"Nessun copione {voluto} pronto con un'idea nuova: prendo il primo disponibile")
    seen = [h["argomento"] for h in history()]  # solo quelli già fatti, non la coda
    scartati: list[tuple[Path, dict]] = []
    for p in sorted(READY.glob("*.json")) if READY.exists() else []:
        if only and only.lower() not in p.name.lower():
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Copione pronto illeggibile {p.name}: {e}")
            continue
        if d.get("solo_privato") and not only:  # video di prova da caricare PRIVATO (Gio 15/12 sera): mai sugli orari pubblici
            continue
        if not os.environ.get("MOTORE_PROVA") and is_duplicate(d.get("argomento", ""), seen, 0.9) and not d.get("rifacimento"):  # "rifacimento": video da rifare (es. foto sbagliata)
            print(f"Copione pronto già usato, lo salto: {p.name}")
            continue
        if only or d.get("rifacimento"):
            return p, d
        # Gio 16/12: mai rifare un'idea già fatta. Prendo il primo copione con un'idea nuova;
        # se nessuno va bene prendo comunque il primo (meglio un video che un orario vuoto).
        prob = varieta.problemi(d.get("argomento", ""), varieta.recenti(), d.get("famiglia", ""))
        if not prob:
            return p, d
        print(f"Varietà: {p.name} è un'idea già fatta, provo il prossimo ({prob[0]})")
        scartati.append((p, d))
    return scartati[0] if scartati else None


def _next_storia(only: str, fascia: str) -> tuple[Path, dict] | None:
    seen = [h["argomento"] for h in history()]  # solo quelli già fatti, non la coda
    for p in sorted(READY.glob("*.json")) if READY.exists() else []:
        if only and only.lower() not in p.name.lower():
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Copione pronto illeggibile {p.name}: {e}")
            continue
        if not os.environ.get("MOTORE_PROVA") and is_duplicate(d.get("argomento", ""), seen, 0.9):
            print(f"Copione pronto già usato, lo salto: {p.name}")
            continue
        if fascia and fascia_of(d) != fascia:
            continue
        return p, d
    return None


def push_front(item: dict) -> None:
    queue = _load(QUEUE)
    queue.insert(0, item)
    _save(QUEUE, queue)


def record(item: dict, script: dict, video_id: str | None, publish_at: str | None) -> None:
    hist = history()
    hist.append({
        "argomento": item["argomento"],
        "titolo": script["titolo"],
        "formato": item.get("formato"),
        "video_id": video_id,
        "pubblicazione": publish_at,
        "creato": datetime.now(timezone.utc).isoformat(),
    })
    _save(HISTORY, hist)

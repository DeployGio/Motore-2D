"""Schema dei 3 video al giorno (Gio 17/12): quale format va a quale orario.

9:00 e 18:00 = giro del mondo classico (il format principale); 13:00 = un giorno vero o falso, un giorno indovina.
Lo schema è in config.yaml (video.format_orari, video.alterna_dal). topics.next_ready prende il primo copione
pronto del format giusto per l'orario; se non c'è, il primo disponibile (meglio un video che un orario vuoto).

    python3 -m clipping.palinsesto      # mostra quale copione pronto andrà a quale orario nei prossimi giorni
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

DEFAULT = {"09:00": "classico", "13:00": ["indovina", "vero o falso"], "18:00": "classico"}


def format_di(d: dict) -> str:
    """Format di un copione pronto: "vero o falso", "indovina" o "classico" (come remotion_render)."""
    pres = str(d.get("presentazione") or (d.get("copione") or {}).get("presentazione") or "").lower()
    if pres == "vero o falso":
        return "vero o falso"
    if pres in {"quiz", "indovina"}:
        return "indovina"
    return "classico"


def voluto(cfg: dict, when: datetime | None) -> str:
    """Format che spetta all'orario `when` ("" = nessuna preferenza)."""
    if when is None:
        return ""
    v = cfg.get("video", {})
    tz = ZoneInfo(v.get("fuso_orario", "Europe/Zurich"))
    loc = when.astimezone(tz) if when.tzinfo else when.replace(tzinfo=tz)
    f = (v.get("format_orari") or DEFAULT).get(loc.strftime("%H:%M"), "")
    if isinstance(f, list):  # alternanza giorno per giorno, a partire da alterna_dal (= primo della lista)
        if not f:
            return ""
        start = date.fromisoformat(str(v.get("alterna_dal", "2026-12-18")))
        return f[(loc.date() - start).days % len(f)]
    return f or ""


def piano(cfg: dict, giorni: int = 3) -> list[tuple[str, str, str]]:
    """Simulazione: (orario, format voluto, copione scelto) per i prossimi giorni con i copioni pronti di adesso."""
    import json
    from . import uscita
    from .config import DATA
    v = cfg["video"]
    tz = ZoneInfo(v["fuso_orario"])
    now = datetime.now(tz)
    presi = uscita.taken() if hasattr(uscita, "taken") else set()
    files = [p for p in sorted((DATA / "copioni_pronti").glob("*.json"))]
    docs = {}
    for p in files:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not d.get("solo_privato"):
            docs[p.name] = d
    out = []
    for g in range(giorni + 1):
        for hhmm in v["orari_pubblicazione"][: v.get("video_al_giorno", 3)]:
            hh, mm = map(int, hhmm.split(":"))
            when = (now + timedelta(days=g)).replace(hour=hh, minute=mm, second=0, microsecond=0)
            if when < now:
                continue
            f = voluto(cfg, when)
            if when.strftime("%Y-%m-%d %H:%M") in presi:
                out.append((when.strftime("%d/%m %H:%M"), f, "(già montato, in data/in_uscita.json)"))
                continue
            scelta = next((n for n, d in docs.items() if format_di(d) == f), None) or next(iter(docs), None)
            if scelta:
                fd = format_di(docs.pop(scelta))
                out.append((when.strftime("%d/%m %H:%M"), f, scelta + ("" if fd == f else f"  <-- È {fd.upper()}, manca un copione {f}!")))
            else:
                out.append((when.strftime("%d/%m %H:%M"), f, "<-- NESSUN COPIONE"))
    return out


if __name__ == "__main__":
    from .config import load_config
    for o, f, c in piano(load_config()):
        print(f"{o}  {f:13}  {c}")

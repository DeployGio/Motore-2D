"""Registro dettagliato delle esecuzioni (letto dalla dashboard)."""
from __future__ import annotations

import json
import time
from contextlib import contextmanager
from datetime import datetime, timezone

from .config import DATA

LOG = DATA / "esecuzioni.json"


class Run:
    def __init__(self, item: dict, cfg: dict):
        self.data = {
            "inizio": datetime.now(timezone.utc).isoformat(),
            "argomento": item["argomento"],
            "formato": item.get("formato"),
            "voce": cfg["voce"]["motore"],
            "fonte_clip": cfg.get("clip", {}).get("fonte", "pixabay"),
            "tempi_s": {},
            "esito": "in corso",
        }
        self._t0 = time.time()

    @contextmanager
    def step(self, name: str):
        t = time.time()
        try:
            yield
        finally:
            self.data["tempi_s"][name] = round(time.time() - t, 1)

    def set(self, **kw) -> None:
        self.data.update(kw)

    def save(self, esito: str) -> None:
        from . import llm
        self.data["esito"] = esito
        self.data["durata_totale_s"] = round(time.time() - self._t0, 1)
        self.data["claude"] = {**llm.USAGE, "costo_usd": llm.cost_usd()}
        runs = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
        runs.append(self.data)
        LOG.write_text(json.dumps(runs[-500:], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


COSTS = DATA / "costi_extra.json"


def log_cost(what: str) -> None:
    """Registra il costo Claude di attività che non sono video (es. analisi settimanale)."""
    from . import llm
    items = json.loads(COSTS.read_text(encoding="utf-8")) if COSTS.exists() else []
    items.append({"data": datetime.now(timezone.utc).isoformat(), "cosa": what, "costo_usd": llm.cost_usd()})
    COSTS.write_text(json.dumps(items[-500:], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

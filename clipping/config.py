"""Caricamento della configurazione e percorsi comuni.

Motore unico (Gio 17/12): il codice sta in questo repo (DeployGio/motore), i dati di ogni canale nel repo del canale.
CANALE_DIR = cartella del repo del canale (config.yaml, data/, music/, output/). Senza, vale la cartella del motore.
"""
from __future__ import annotations

import os
from pathlib import Path

import yaml

CODE = Path(__file__).resolve().parent.parent          # repo del motore: codice, video/ (Remotion), fonts/
ROOT = Path(os.environ.get("CANALE_DIR") or CODE).resolve()  # repo del canale
DATA = ROOT / "data"
MUSIC = ROOT / "music"
FONTS = CODE / "fonts"
OUTPUT = ROOT / "output"
VIDEO = CODE / "video"


def load_config() -> dict:
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def tipo(cfg: dict) -> str:
    """Format del canale: "omini" (storie con gli omini, canale storia) o "atlante" (globo 3D, Mappamondo).
    Le parti di codice che servono a un solo format si accendono da qui (canale.motore nel config.yaml)."""
    return str((cfg.get("canale") or {}).get("motore") or os.environ.get("MOTORE_TIPO") or "omini").strip().lower()


def env(name: str, required: bool = True) -> str | None:
    value = os.environ.get(name)
    if required and not value:
        raise RuntimeError(f"Variabile d'ambiente mancante: {name}")
    return value


def read_rules() -> str:
    """Regole di stile aggiornate dall'agente settimanale."""
    path = DATA / "regole.md"
    return path.read_text(encoding="utf-8") if path.exists() else ""

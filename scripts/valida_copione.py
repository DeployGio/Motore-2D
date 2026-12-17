"""Controlla i copioni pronti prima del push (0 crediti).

Motore unico (Gio 17/12): ogni format ha il suo controllo, identico a quello che usava il suo canale.
- canale.motore "atlante" (Mappamondo) -> scripts/valida_atlante.py
- canale.motore "omini" (storia)        -> scripts/valida_omini.py
Uso, dal repo del canale:  CANALE_DIR=$PWD python3 <motore>/scripts/valida_copione.py data/copioni_pronti/*.json
"""
import os
import runpy
import sys
from pathlib import Path

import yaml

ROOT = Path(os.environ.get("CANALE_DIR") or Path.cwd())
os.environ["CANALE_DIR"] = str(ROOT)
try:
    tipo = str((yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8")).get("canale") or {}).get("motore") or os.environ.get("MOTORE_TIPO") or "omini")
except Exception:
    tipo = "omini"
script = Path(__file__).resolve().parent / ("valida_atlante.py" if tipo == "atlante" else "valida_omini.py")
sys.argv[0] = str(script)
runpy.run_path(str(script), run_name="__main__")

"""Carica su YouTube (pubblico, subito) un video già montato della release "anteprime", dopo l'ok di Gio.
Uso: python scripts/carica_anteprima.py data/da_pubblicare/<nome>.json  (il json ha asset, titolo, descrizione, tag)."""
import json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clipping.config import load_config, DATA  # noqa: E402
from clipping import youtube  # noqa: E402

meta = json.loads(Path(sys.argv[1]).read_text())
tmp = Path("/tmp/carica"); tmp.mkdir(exist_ok=True)
for ext in ("mp4", "jpg"):
    subprocess.run(["gh", "release", "download", "anteprime-nascoste", "-p", f"{meta['asset']}.{ext}", "-D", str(tmp), "--clobber"], check=ext == "mp4")
video = tmp / f"{meta['asset']}.mp4"
cover = tmp / f"{meta['asset']}.jpg"
cfg = load_config()
if meta.get("privato"):  # Gio 15/12 sera: i video test si caricano PRIVATI
    cfg["video"]["privacy"] = "private"
vid = youtube.upload(cfg, video, {"titolo": meta["titolo"], "descrizione": meta["descrizione"], "tag": meta.get("tag", [])}, None,
                     cover if cover.exists() else None)
print(f"Caricato ({cfg['video']['privacy']}): https://youtube.com/shorts/{vid}")
if not meta.get("privato"):  # Gio 16/12: anche nelle bozze TikTok (se collegato)
    from clipping import tiktok
    tiktok.accoda(video, {"titolo": meta["titolo"], "tag": meta.get("tag", [])}, vid)
log = DATA / "pubblicati_a_mano.json"
items = json.loads(log.read_text()) if log.exists() else []
items.append({"video_id": vid, "titolo": meta["titolo"], "asset": meta["asset"], "quando": datetime.now(timezone.utc).isoformat()})
log.write_text(json.dumps(items, ensure_ascii=False, indent=1))

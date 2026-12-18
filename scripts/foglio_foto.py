"""Foglio foto (Gio 18/12): cerca le foto di un copione SENZA montare il video (pochi minuti invece di 15)
e crea un'immagine con tutte le foto scelte, il nome dell'elemento e il file di Commons, per controllarle prima.
Le foto finiscono nel pacchetto del copione (MOTORE_PACCHETTI): il montaggio dopo le riusa uguali.
Uso: CANALE_DIR=... MOTORE_PACCHETTI=/tmp/pacchetti python scripts/foglio_foto.py data/copioni_pronti/<nome>.json"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from clipping import pacchetto, remotion_render as rr  # noqa: E402
from clipping.config import FONTS, OUTPUT  # noqa: E402


def foglio(path: Path) -> Path:
    doc = json.loads(path.read_text())
    sc = doc.get("copione", doc)
    pacchetto.NOME[0] = path.stem
    from clipping.config import load_config
    m = load_config().get("montaggio", {})
    rr.INQUADRATURA[0] = str(m.get("inquadratura") or "")
    rr.PERSONE[0] = doc.get("soggetto") == "persone"
    rr.FORMULA[0] = str(sc.get("formula") or doc.get("formula") or "").upper()
    stile = sc.get("stile") or doc.get("stile") or ""
    ritaglio = stile == "ritaglio" or (rr.FORMULA[0] == "B" and not stile)
    run = Path(tempfile.mkdtemp())
    tiles = []
    for i, s in enumerate(sc.get("scene", [])):
        v = (s.get("visuals") or [{}])[0]
        luogo = (v.get("luogo1") or {}).get("nome", "")
        for k, el in enumerate(v.get("elementi") or []):
            st = None
            try:
                st = rr._sticker(el, run, f"a{i:02d}_{k}", ritaglio=ritaglio)
            except Exception as e:
                print(f"'{el.get('nome')}': {e}")
            img = Image.open(run / Path(st[0]).name).convert("RGB") if st else None
            tiles.append((f"{luogo}: {el.get('nome', '')}", st[1].replace("Immagine: Wikimedia Commons, ", "") if st else "NESSUNA FOTO", img))
    font = ImageFont.truetype(str(FONTS / "Montserrat-ExtraBold.ttf"), 22)
    small = ImageFont.truetype(str(FONTS / "Montserrat-ExtraBold.ttf"), 14)
    W, H, cols = 360, 440, 4
    rows = max(1, (len(tiles) + cols - 1) // cols)
    sheet = Image.new("RGB", (W * cols, H * rows), (20, 24, 40))
    d = ImageDraw.Draw(sheet)
    for n, (label, cred, img) in enumerate(tiles):
        x, y = (n % cols) * W, (n // cols) * H
        if img:
            sheet.paste(img.resize((W - 20, W - 20)), (x + 10, y + 10))
        else:
            d.rectangle((x + 10, y + 10, x + W - 10, y + W - 10), fill=(120, 20, 20))
        d.text((x + 10, y + W - 2), f"{n + 1}. {label}"[:28], font=font, fill=(255, 220, 60))
        d.text((x + 10, y + W + 30), cred[:44], font=small, fill=(230, 230, 230))
        d.text((x + 10, y + W + 50), cred[44:88], font=small, fill=(230, 230, 230))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    out = OUTPUT / f"foto-{path.stem}.jpg"
    sheet.save(out, quality=88)
    shutil.rmtree(run, ignore_errors=True)
    print(f"Foglio foto: {out}")
    for n, (label, cred, _) in enumerate(tiles):
        print(f"  {n + 1}. {label} -> {cred}")
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        foglio(Path(p))

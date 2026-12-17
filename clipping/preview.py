"""Foglio di anteprima: un fotogramma per scena con la frase detta, salvato nel repo
(data/anteprime/) così il video si può controllare senza scaricarlo né spendere crediti."""
from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .config import DATA, FONTS

W, H, TXT = 270, 480, 110


def build(video: Path, scenes: list[dict], name: str) -> Path:
    tmp = video.parent / "anteprime"
    tmp.mkdir(exist_ok=True)
    frames = []
    for i, s in enumerate(scenes):
        t = (s["start"] + s["end"]) / 2
        f = tmp / f"f{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", f"scale={W}:{H}", str(f)], check=True)
        frames.append((f, s["testo"]))
    cols = min(5, len(frames))
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * (H + TXT)), "white")
    fonts = list(FONTS.glob("*.ttf"))
    font = ImageFont.truetype(str(fonts[0]), 13) if fonts else ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for k, (f, testo) in enumerate(frames):
        x, y = (k % cols) * W, (k // cols) * (H + TXT)
        sheet.paste(Image.open(f), (x, y))
        lines = textwrap.wrap(f"{k+1}. {testo}", 38)[:7]
        d.multiline_text((x + 4, y + H + 3), "\n".join(lines), fill="black", font=font, spacing=1)
    out = DATA / "anteprime" / f"{name}.jpg"
    out.parent.mkdir(exist_ok=True)
    sheet.save(out, quality=70)
    olds = sorted(out.parent.glob("*.jpg"))[:-14]  # tiene solo le ultime 14
    for o in olds:
        o.unlink()
    return out

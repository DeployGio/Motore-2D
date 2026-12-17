"""Crea video/public/globe.jpg (equirettangolare 4096x2048) dal rilievo Natural Earth in Mercatore
(video/public/relief.jpg, da 78°N a 60°S). Sopra 78°N e sotto 60°S: ghiaccio (bianco-azzurro con ombra lieve)."""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

V = Path(__file__).resolve().parent.parent / "video" / "public"
src = np.asarray(Image.open(V / "relief.jpg").convert("RGB")).astype(np.float32)
RH, RW = src.shape[:2]
K0 = RW / (2 * math.pi)
merc = lambda d: math.log(math.tan(math.pi / 4 + math.radians(d) / 2))
top = merc(78)
W, H = 4096, 2048
out = np.zeros((H, W, 3), np.float32)
xs = (np.arange(W) + 0.5) / W * RW
xi = np.clip(xs.astype(int), 0, RW - 1)
rng = np.random.default_rng(1)
for r in range(H):
    lat = 90 - (r + 0.5) / H * 180
    if -60 < lat < 78:
        y = K0 * (top - merc(lat))
        out[r] = src[min(RH - 1, max(0, int(y))), xi]
    elif -69 < lat <= -60:
        out[r] = src[RH - 1, xi]  # oceano australe fino alla costa antartica
    elif 78 <= lat < 83:
        out[r] = src[0, xi] * 0.6 + np.array([228, 236, 242]) * 0.4  # mare artico con banchisa
    else:
        # ghiaccio sfumato verso il mare (14/12: il bianco pieno sembrava un disco finto sul globo)
        sea = src[RH - 1 if lat < 0 else 0, xi]
        k = min(1.0, (abs(lat) - (69 if lat < 0 else 83)) / 10)
        ice = np.array([205, 216, 226], np.float32)
        out[r] = sea * (1 - 0.75 * k) + ice * 0.75 * k + rng.normal(0, 6, (W, 3)) * k
# raccordo morbido ai bordi del ghiaccio
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
img.save(V / "globe.jpg", quality=88)
print("globe.jpg", img.size)

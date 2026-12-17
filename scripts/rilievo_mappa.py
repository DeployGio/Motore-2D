"""Natural Earth II (rilievo ombreggiato, pubblico dominio) -> immagine in Mercatore per la mappa dei video."""
import sys
import numpy as np
from PIL import Image, ImageEnhance
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1], sys.argv[2]
WID, LAT_N, LAT_S = 6000, 78.0, -60.0
im = np.asarray(Image.open(src).convert("RGB"))
h, w, _ = im.shape
k = WID / (2 * np.pi)
m = lambda d: np.log(np.tan(np.pi / 4 + np.radians(d) / 2))
top, bot = m(LAT_N), m(LAT_S)
hh = int(round((top - bot) * k))
ys = top - (np.arange(hh) + 0.5) / k
lat = np.degrees(2 * np.arctan(np.exp(ys)) - np.pi / 2)
rows = np.clip(((90 - lat) / 180 * h).astype(int), 0, h - 1)
cols = np.clip(((np.arange(WID) + 0.5) / WID * w).astype(int), 0, w - 1)
res = Image.fromarray(im[rows][:, cols])
res = ImageEnhance.Color(res).enhance(1.45)
res = ImageEnhance.Contrast(res).enhance(1.25)
res = ImageEnhance.Brightness(res).enhance(0.78)
res.save(out, quality=82, optimize=True)
print(res.size, LAT_N, LAT_S)

# Audio di Vetrina01 (24 effetti): voce + effetti sonori sintetizzati su misura, SENZA musica (la mette Gio).
# Regole: voce sempre sopra (ducking forte degli effetti quando si parla), pochi bassi (passa-alto ~150 Hz).
# uso: python3 -I scripts/sfx_vetrina01.py src/vetrina/vetrina01.json public/vetrina01/voice.wav src/vetrina/effetti.json public/vetrina01/mix.wav
import sys, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
tl = json.load(open(sys.argv[1])); voice, sr = sf.read(sys.argv[2]); cues = json.load(open(sys.argv[3])); out = sys.argv[4]
if voice.ndim > 1: voice = voice.mean(1)
DUR = tl["duration"] + 0.6; N = int(DUR * sr); rnd = np.random.default_rng(11)
def filt(x, lo=None, hi=None):
    s = butter(2, [lo, hi], "band", fs=sr, output="sos") if lo and hi else butter(2, lo, "high", fs=sr, output="sos") if lo else butter(2, hi, "low", fs=sr, output="sos")
    return sosfilt(s, x)
def tt(d): return np.arange(int(d * sr)) / sr
def noise(d): return rnd.standard_normal(int(d * sr))
def env(t, a=0.003, d=0.1): return np.minimum(1, t / a) * np.exp(-t / d)
def sweep(t, f0, f1, curve=1.0):  # seno con frequenza che va da f0 a f1
    k = (t / t[-1]) ** curve; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * k) / sr)
def win(t):  # finestra morbida
    return np.sin(np.pi * t / t[-1]) ** 2
def S(d, f): t = tt(d); return f(t)
FX = {
    "swoosh": lambda d: S(0.34, lambda t: (filt(noise(0.34), 700, 7000) * 0.55 + sweep(t, 250, 2400, 2) * 0.1) * np.where(t < 0.2, (t / 0.2) ** 2, np.exp(-(t - 0.2) / 0.035))),
    "slam": lambda d: S(0.35, lambda t: np.tanh(3 * (filt(noise(0.35), 300, 5000) * env(t, 0.001, 0.05) + np.sin(2 * np.pi * (180 + 200 * np.exp(-t / 0.03)) * t) * env(t, 0.001, 0.08) * 0.8)) * 0.7),
    "pop": lambda d: S(0.18, lambda t: sweep(t, 300, 1300) * env(t, 0.002, 0.06)),
    "passi": lambda d: (lambda t: sum(((t > i * 0.28) * filt(noise(d), 300, 3000) * np.exp(-np.maximum(0, t - i * 0.28) / 0.03) * (t > i * 0.28)) for i in range(int(d / 0.28))) * 0.6)(tt(d)),
    "boom": lambda d: S(1.6, lambda t: np.tanh(2 * (filt(noise(1.6), 160, 4000) * env(t, 0.002, 0.35) + np.sin(2 * np.pi * (160 + 220 * np.exp(-t / 0.04)) * t) * env(t, 0.001, 0.18) * 0.7 + filt(noise(1.6), 2500, 9000) * env(t, 0.001, 0.08) * 0.5)) * 0.85),
    "freeze": lambda d: S(1.0, lambda t: (sweep(t, 2400, 900, 0.5) * 0.25 + np.sin(2 * np.pi * 1760 * t) * 0.25 + np.sin(2 * np.pi * 2637 * t) * 0.15) * env(t, 0.002, 0.35) + filt(noise(1.0), 3000, 9000) * env(t, 0.001, 0.05) * 0.5),
    "tono": lambda d: S(d, lambda t: (np.sin(2 * np.pi * 880 * t) * 0.5 + np.sin(2 * np.pi * 1320 * t) * 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t)) * np.minimum(1, t / 0.3) * np.minimum(1, (t[-1] - t) / 0.2) * 0.15 + filt(noise(d), 2000, 6000) * 0.02),
    # nastro che si riavvolge: tono che sale e scende veloce + fruscio
    "rewind": lambda d: S(d, lambda t: (np.sin(2 * np.pi * np.cumsum(500 + 400 * np.sin(2 * np.pi * 7 * t) + 900 * t / t[-1]) / sr) * 0.3 + filt(noise(d), 1500, 7000) * 0.25) * np.minimum(1, t / 0.08) * np.minimum(1, (t[-1] - t) / 0.08)),
    "slowwhoosh": lambda d: S(d, lambda t: filt(noise(d), 250, 1500) * win(t) * 0.7 + sweep(t, 300, 160) * win(t) * 0.12),
    "kick": lambda d: S(0.4, lambda t: np.tanh(3 * (np.sin(2 * np.pi * (200 + 300 * np.exp(-t / 0.02)) * t) * env(t, 0.001, 0.09) + filt(noise(0.4), 400, 4000) * env(t, 0.001, 0.03))) * 0.8),
    "riverbero": lambda d: S(d, lambda t: filt(noise(d), 300, 2500) * np.exp(-t / 0.9) * 0.15),
    "slowdown": lambda d: S(0.9, lambda t: (sweep(t, 900, 150, 0.6) * 0.4 + filt(noise(0.9), 400, 3000) * 0.2) * np.exp(-t / 0.5)),
    "speedup": lambda d: S(0.7, lambda t: (sweep(t, 200, 1400, 1.5) * 0.35 + filt(noise(0.7), 800, 6000) * 0.25) * np.minimum(1, t / 0.5) * np.exp(-np.maximum(0, t - 0.55) / 0.05)),
    "jump": lambda d: S(0.3, lambda t: sweep(t, 300, 900) * env(t, 0.002, 0.12) * 0.5),
    "land": lambda d: S(0.35, lambda t: np.tanh(2 * (filt(noise(0.35), 200, 2500) * env(t, 0.001, 0.06) + np.sin(2 * np.pi * 190 * t) * env(t, 0.001, 0.07) * 0.6)) * 0.8),
    "riser": lambda d: S(d, lambda t: (sweep(t, 300, 1200, 2) * 0.18 + filt(noise(d), 1500, 7000) * 0.2 * (t / t[-1])) * np.minimum(1, t / 0.2) * np.minimum(1, (t[-1] - t) / 0.08)),
    "carica": lambda d: S(d, lambda t: (filt(noise(d), 600, 3000) * 0.25 + sweep(t, 200, 500) * 0.12) * (t / t[-1]) ** 1.5),
    "punch": lambda d: S(0.5, lambda t: np.tanh(4 * (np.sin(2 * np.pi * (170 + 400 * np.exp(-t / 0.015)) * t) * env(t, 0.0005, 0.08) + filt(noise(0.5), 1000, 8000) * env(t, 0.0005, 0.02) * 1.2 + filt(noise(0.5), 300, 2000) * env(t, 0.001, 0.1) * 0.5)) * 0.9),
    "splat": lambda d: S(0.6, lambda t: np.tanh(3 * (filt(noise(0.6), 300, 3000) * env(t, 0.001, 0.12) * (1 + 0.6 * np.sin(2 * np.pi * 37 * t)) + sweep(t, 600, 150) * env(t, 0.001, 0.1) * 0.5)) * 0.8),
    "fischio": lambda d: S(d, lambda t: sweep(t, 2600, 700, 1.3) * np.minimum(1, t / 0.05) * np.minimum(1, (t[-1] - t) / 0.03) * 0.3),
    "thud": lambda d: S(1.0, lambda t: np.tanh(3 * (np.sin(2 * np.pi * (150 + 200 * np.exp(-t / 0.03)) * t) * env(t, 0.001, 0.22) + filt(noise(1.0), 200, 3500) * env(t, 0.001, 0.15) * 0.9)) * 0.85),
    "macerie": lambda d: S(d, lambda t: sum(filt(noise(d), 800, 6000) * np.exp(-np.maximum(0, t - k) / 0.02) * (t > k) for k in rnd.random(14) * d * 0.8) * 0.25),
    "zoomhit": lambda d: S(0.45, lambda t: (sweep(t, 400, 3000, 0.5) * 0.25 + filt(noise(0.45), 1200, 8000) * 0.5) * np.where(t < 0.12, (t / 0.12) ** 2, np.exp(-(t - 0.12) / 0.06)) + np.tanh(2 * np.sin(2 * np.pi * 220 * t)) * env(np.maximum(0, t - 0.12), 0.001, 0.08) * (t > 0.12) * 0.5),
    "sting": lambda d: S(1.2, lambda t: (np.sin(2 * np.pi * 622 * t) + np.sin(2 * np.pi * 659 * t) + np.sin(2 * np.pi * 932 * t) * 0.6) * env(t, 0.005, 0.4) * 0.15),
    "whip": lambda d: S(0.3, lambda t: filt(noise(0.3), 1500, 9000) * np.where(t < 0.1, (t / 0.1) ** 3, np.exp(-(t - 0.1) / 0.03)) * 0.9),
    # macchina che passa: motore con effetto Doppler (tono che scende) e soffio
    "auto": lambda d: S(d, lambda t: (np.tanh(2 * np.sin(2 * np.pi * np.cumsum(np.where(t < t[-1] / 2, 260, 170)) / sr)) * 0.3 + filt(noise(d), 400, 5000) * 0.5) * np.exp(-((t - t[-1] / 2) / (t[-1] / 4)) ** 2)),
    "spin": lambda d: S(0.7, lambda t: filt(noise(0.7), 1000, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * np.exp(-t / 0.3) * 0.5),
    "vertigo": lambda d: S(d, lambda t: (np.sin(2 * np.pi * np.cumsum(330 + 40 * t) / sr) * 0.12 + np.sin(2 * np.pi * np.cumsum(349 - 30 * t) / sr) * 0.12 + filt(noise(d), 2000, 6000) * 0.04) * np.minimum(1, t / 0.4) * np.minimum(1, (t[-1] - t) / 0.3)),
    "boing": lambda d: S(0.45, lambda t: np.sin(2 * np.pi * np.cumsum(220 + 260 * np.exp(-t / 0.05) + 40 * np.sin(2 * np.pi * 18 * t)) / sr) * env(t, 0.002, 0.15) * 0.6),
    "ding": lambda d: S(1.0, lambda t: (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 3136 * t)) * env(t, 0.001, 0.3) * 0.3),
    "molla": lambda d: S(0.8, lambda t: np.sin(2 * np.pi * np.cumsum(330 + 180 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.3)) / sr) * env(t, 0.002, 0.3) * 0.5),
    "onda": lambda d: S(1.2, lambda t: (filt(noise(1.2), 300, 3000) * np.exp(-t / 0.4) * 0.6 + sweep(t, 900, 200) * np.exp(-t / 0.3) * 0.2)),
    "cannone": lambda d: S(0.6, lambda t: np.tanh(3 * (filt(noise(0.6), 500, 6000) * env(t, 0.001, 0.05) + np.sin(2 * np.pi * 240 * t) * env(t, 0.001, 0.05))) * 0.7 + filt(noise(0.6), 3000, 9000) * np.exp(-t / 0.3) * 0.15),
    "scintille": lambda d: S(d, lambda t: filt(noise(d), 4000, 10000) * (rnd.random(len(t)) > 0.995) * 3 * np.minimum(1, (t[-1] - t) / 0.3) + filt(noise(d), 3000, 9000) * 0.03),
    "zip": lambda d: S(0.25, lambda t: (sweep(t, 600, 3000) * 0.3 + filt(noise(0.25), 2000, 8000) * 0.4) * win(t)),
    "skid": lambda d: S(0.5, lambda t: filt(noise(0.5), 1500, 5000) * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.2) * 0.8),
    "contatore": lambda d: S(d, lambda t: sum(np.sin(2 * np.pi * 2200 * t) * np.exp(-np.maximum(0, t - k) / 0.008) * (t > k) for k in np.arange(0, d, 0.045)) * 0.18),
    "click": lambda d: S(0.12, lambda t: filt(noise(0.12), 1500, 8000) * env(t, 0.0005, 0.01) + np.sin(2 * np.pi * 1200 * t) * env(t, 0.0005, 0.02) * 0.4),
    "proiettore": lambda d: S(d, lambda t: filt(noise(d), 800, 5000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 24 * t) > 0.6)) * 0.12 * np.minimum(1, (t[-1] - t) / 0.2)),
    "glitch": lambda d: S(d, lambda t: np.sign(np.sin(2 * np.pi * (300 + 900 * (np.floor(t * 18) % 5)) * t)) * (np.floor(t * 23) % 3 != 0) * 0.12 + filt(noise(d), 2000, 9000) * (np.floor(t * 31) % 4 == 0) * 0.3),
    "iris": lambda d: S(d, lambda t: sweep(t, 1400, 300, 0.7) * 0.18 * np.minimum(1, (t[-1] - t) / 0.05)),
    "vento": lambda d: S(d, lambda t: filt(noise(d), 400, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t)) * win(t) * 0.35),
}
fx = np.zeros(N)
for c in cues:
    x = FX[c["fx"]](c.get("d", 0.5)) * c.get("g", 1.0); a = max(0, int(c["t"] * sr)); b = min(N, a + len(x))
    if b > a: fx[a:b] += x[: b - a]
fx = filt(fx, lo=150)  # pochi bassi (regola di Gio)
v = np.zeros(N); v[: min(N, len(voice))] = voice[:N]
# ducking: gli effetti scendono quando c'è la voce (inviluppo veloce)
lv = np.abs(v); k = int(0.12 * sr); lv = np.convolve(lv, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(lv / (lv.max() * 0.2 + 1e-9), 0, 1)
mix = v * 1.0 + fx * 0.55 * duck
mix /= max(1e-6, np.abs(mix).max()) / 0.95
sf.write(out, np.stack([mix, mix], 1).astype(np.float32), sr)
print("ok", out, round(DUR, 2), "s,", len(cues), "effetti")

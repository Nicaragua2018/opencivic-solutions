"""Mezcla por capítulo: voz + música A (ducking, silencios en momentos clave) + sfx. Uso: python3 mezcla_largo.py c1"""
import numpy as np, subprocess, json, sys
SR = 48000
cap = sys.argv[1]
T = json.load(open("build/tiempos.json"))[cap]; DUR = T["dur"]; N = int(DUR * SR); L = T["lineas"]
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).copy()
v = load(f"build/voz_{cap}.wav")[:N]; v = np.pad(v, (0, N - len(v)))
mus = load("../muestras/musica_A_piano_cuerdas.mp3")
off = {"c1": 0, "c2": 20, "c3": 45, "c4": 70, "c5": 10, "c6": 35, "c7": 55}[cap] * SR
m = np.tile(mus, 4)[off:off + N]
t = np.arange(N) / SR
# ducking por envolvente de voz
env = np.convolve(np.abs(v), np.ones(SR // 5) / (SR // 5), "same")
duck = 1 - 0.55 * np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1)
g = 0.20 * duck * np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
g[t < 3.0] = 0.30 * np.clip(t[t < 3.0] / 0.8, 0, 1)        # sube en la tarjeta de capítulo
def silence(a, b, fade=0.6):
    w = np.clip(np.minimum((t - a) / fade, (b - t) / fade), 0, 1); return 1 - w
SILI = {"c1": [(8, 8, .3, .3)], "c3": [(7, 7, .3, .3)], "c5": [(6, 6, .8, 1.0)], "c6": [(9, 10, .5, .6)], "c2": [(11, 11, .3, .3)], "c4": [], "c7": [(8, 8, .3, .3)]}
SIL = lambda: {cap: [(L[i][0] - p, L[j][1] + q) for i, j, p, q in SILI[cap]]}
for a, b in SIL()[cap]: g *= silence(a, b)
if cap == "c7": g += np.clip((t - (L[13][0])) / 2, 0, 1) * 0.12 * np.clip((DUR - t) / 2.0, 0, 1)
m *= g
rng = np.random.default_rng(3); sfx = np.zeros(N, np.float32)
def hit(tt, f=120, dec=14, amp=0.4, noise=0.4):
    s = int(tt * SR); n = int(0.35 * SR); x = np.arange(n) / SR
    h = (np.sin(2 * np.pi * f * x) * np.exp(-x * dec) + rng.normal(0, 1, n) * np.exp(-x * 50) * noise) * amp
    e = min(n, N - s); sfx[s:s + e] += h[:e]
def whoosh(tt, dur=0.6, amp=0.12):
    s = int(tt * SR); n = int(dur * SR); x = np.linspace(0, 1, n)
    w = np.convolve(rng.normal(0, 1, n), np.ones(60) / 60, "same") * np.sin(np.pi * x) * amp * 6
    e = min(n, N - s); sfx[s:s + e] += w[:e]
hit(0.15, 70, 6, 0.5, 0.2)                                  # golpe de tarjeta
whoosh(2.8)
if cap == "c1": hit(L[4][0] + 1.35, 200, 25, 0.35); hit(L[14][0] + 1.15, 90, 10, 0.45)
if cap == "c2": hit(L[7][0] + 1.05, 200, 25, 0.35); hit(L[9][0] + 1.15, 200, 25, 0.35); hit(L[11][0], 60, 5, 0.4)
if cap == "c4": hit(L[4][0] + 0.75, 200, 25, 0.3)
if cap == "c6":   # sirena suave y lejana
    a, b = L[8][0], L[8][1] + 0.5; idx = (t > a) & (t < b); tt = t[idx] - a
    sfx[idx] += 0.05 * np.sin(2 * np.pi * (650 + 200 * np.sin(2 * np.pi * 1.2 * tt)) * tt) * np.clip(tt / 0.5, 0, 1) * np.clip((b - a - tt) / 0.5, 0, 1)
mix = (v + m + sfx).astype(np.float32)
mix.tofile(f"build/mix_{cap}.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"build/mix_{cap}.f32", "-ar", "48000", "-ac", "2", f"build/mix_{cap}.wav"])
print("mix", cap)

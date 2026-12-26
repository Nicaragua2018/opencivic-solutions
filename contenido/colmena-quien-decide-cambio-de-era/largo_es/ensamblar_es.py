"""Pistas de voz en español (narrador Santiago, ElevenLabs): una toma continua por capítulo.
Conserva la fluidez de la toma y solo añade silencio en los cortes dramáticos.
Salida: build/voz_cN.wav y build/tiempos.json {cap: {"dur":..,"lineas":[[t0,t1],...]}}"""
import json, subprocess, numpy as np, sys
sys.path.insert(0, ".")
from alinear import alinear
SR = 48000
L = json.load(open("lineas_es.json"))
# pausas extra (segundos) después de la línea i (índice 0)
EN_GAPS = {"c1": {4:0.8,7:1.0,8:0.5,14:1.2,17:1.5}, "c2": {4:1.0,10:0.4,11:1.4,15:1.5},
           "c3": {6:1.0,7:0.4,9:0.8,15:1.0,16:1.5}, "c4": {4:1.2,10:0.4,13:0.9,14:1.5},
           "c5": {1:1.0,5:1.2,6:2.5,9:0.5,10:3.0}, "c6": {3:1.2,8:1.6,10:1.0,11:2.0},
           "c7": {2:1.0,7:1.5,8:0.9,9:0.9,12:1.0,13:0.5}}
EXTRA = {c: {i: round(g * 0.7, 2) for i, g in d.items()} for c, d in EN_GAPS.items()}
EXTRA["c0"] = {0:0.3, 3:0.3, 5:0.6, 7:0.2, 9:0.3, 10:2.6, 13:0.3, 14:0.4, 15:0.9, 16:0.6}
# c5: tiempos exactos de las palabras que devolvió ElevenLabs (la alineación automática falla en dos líneas)
FIJOS = {"c5": [[0, 5.283], [5.608, 13.003], [13.514, 19.411], [19.922, 23.87], [24.473, 31.126], [31.451, 33.204],
                [33.482, 36.489], [36.768, 40.17], [40.681, 46.288], [46.729, 49.655], [49.678, 52.012]]}
LEAD = {"c0": 1.2}; TAIL = {"c0": 4.0}
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-af","highpass=f=70","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).copy()
out = {}
for cap in L:
    a = load(f"voz/{cap}.mp3"); spans = FIJOS.get(cap) or alinear(f"voz/{cap}.mp3", L[cap])
    n = len(spans); ex = EXTRA.get(cap, {})
    lead = LEAD.get(cap, 3.0); tail = TAIL.get(cap, 2.0) + ex.get(n - 1, 0)
    cuts = []   # (punto de corte en la toma, silencio a insertar)
    for i in range(n - 1):
        if ex.get(i): cuts.append(((spans[i][1] + spans[i + 1][0]) / 2, ex[i]))
    s0 = max(0, spans[0][0] - 0.05); s1 = min(len(a) / SR, spans[-1][1] + 0.25)
    parts = [np.zeros(int(lead * SR), np.float32)]; pos = s0; shift = lead - s0; marks = []
    for c, g in cuts:
        parts.append(a[int(pos * SR):int(c * SR)]); parts.append(np.zeros(int(g * SR), np.float32))
        marks.append((c, g)); pos = c
    parts.append(a[int(pos * SR):int(s1 * SR)]); parts.append(np.zeros(int(tail * SR), np.float32))
    v = np.concatenate(parts)
    sp = v[np.abs(v) > 0.01]; v = v / (np.sqrt(np.mean(sp ** 2)) + 1e-9) * 0.09; v = np.clip(v, -0.98, 0.98).astype(np.float32)
    def mapt(t): return t + shift + sum(g for c, g in marks if c <= t)
    tl = [[round(mapt(x), 3), round(mapt(y), 3)] for x, y in spans]
    v.tofile(f"build/voz_{cap}.f32")
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i",f"build/voz_{cap}.f32",f"build/voz_{cap}.wav"])
    out[cap] = {"dur": round(len(v) / SR, 3), "lineas": tl}
    print(cap, round(len(v) / SR, 1), "s", [round(spans[i+1][0]-spans[i][1],2) for i in ex if i < n-1])
json.dump(out, open("build/tiempos.json", "w"))
print("total", round(sum(o["dur"] for o in out.values()), 1))

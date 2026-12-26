"""Une las tomas por línea en una pista por capítulo y guarda los tiempos de cada línea.
Salida: build/voz_cN.wav y build/tiempos.json {cap: {"dur":..,"lineas":[[t0,t1],...]}}"""
import json, subprocess, numpy as np, os
from guion_en import CAPS
SR = 48000
os.makedirs("build", exist_ok=True)
LEAD = 3.0      # tarjeta de capítulo
TAIL = 2.0
# pausas extra después de ciertas líneas (cap, índice): segundos
GAPS = {("c1",4):0.8,("c1",7):1.0,("c1",8):0.5,("c1",14):1.2,("c1",17):1.5,
        ("c2",4):1.0,("c2",10):0.4,("c2",11):1.4,("c2",15):1.5,
        ("c3",6):1.0,("c3",7):0.4,("c3",9):0.8,("c3",15):1.0,("c3",16):1.5,
        ("c4",4):1.2,("c4",10):0.4,("c4",13):0.9,("c4",14):1.5,
        ("c5",1):1.0,("c5",5):1.2,("c5",6):2.5,("c5",9):0.5,("c5",10):3.0,
        ("c6",3):1.2,("c6",8):1.6,("c6",10):1.0,("c6",11):2.0,
        ("c7",2):1.0,("c7",7):1.5,("c7",8):0.9,("c7",9):0.9,("c7",12):1.0,("c7",13):0.5}
def load(p):
    a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-af","highpass=f=70","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout, np.float32).copy()
    e = np.abs(a); th = max(0.01, e.max()*0.04)
    idx = np.where(e > th)[0]
    a = a[max(0, idx[0]-int(0.06*SR)): idx[-1]+int(0.12*SR)]
    n = int(0.01*SR); a[:n] *= np.linspace(0,1,n); a[-n:] *= np.linspace(1,0,n)
    return a
out = {}; k = 0
for cap, L in CAPS.items():
    parts = [np.zeros(int(LEAD*SR), np.float32)]; t = LEAD; tl = []
    for i in range(len(L)):
        p = f"voz/l{k:03d}.wav"; p = p if os.path.exists(p) else f"voz_mp3/l{k:03d}.mp3"; k += 1
        a = load(p) if os.path.exists(p) else np.random.default_rng(k).normal(0,0.05,int(3*SR)).astype(np.float32)
        a = a / (np.sqrt(np.mean(a**2)) + 1e-9) * 0.09
        tl.append([round(t,3), round(t+len(a)/SR,3)]); parts.append(a); t += len(a)/SR
        g = 0.45 + GAPS.get((cap,i), 0)
        if i == len(L)-1: g = TAIL + GAPS.get((cap,i),0)
        parts.append(np.zeros(int(g*SR), np.float32)); t += g
    v = np.concatenate(parts).astype(np.float32)
    v = np.clip(v, -0.98, 0.98)
    v.tofile(f"build/voz_{cap}.f32")
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i",f"build/voz_{cap}.f32",f"build/voz_{cap}.wav"])
    out[cap] = {"dur": round(t,3), "lineas": tl}
    print(cap, round(t,1), "s")
json.dump(out, open("build/tiempos.json","w"))
print("total", round(sum(v["dur"] for v in out.values()),1))

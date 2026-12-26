"""Alinea las líneas del guion con una toma continua: silencios como cortes posibles y programación dinámica
sobre la duración con voz esperada (por sílabas). Devuelve [[t0,t1],...] por línea."""
import numpy as np, subprocess, json, sys, re
SR = 16000
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32)
def silabas(t):
    t = t.lower()
    t = re.sub(r"\d+", lambda m: "ta " * {1: 2, 2: 3, 4: 5}.get(len(m.group()), 4), t)
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", t)))
def alinear(audio, lineas, dbgap=30):
    x = load(audio); hop = SR // 100
    nf = len(x) // hop
    rms = np.sqrt(np.mean(x[:nf*hop].reshape(nf, hop)**2, 1))
    db = 20*np.log10(rms+1e-6)
    db = np.convolve(db, np.ones(3)/3, "same")
    thr = np.percentile(db, 95) - dbgap
    sil = db < thr
    voiced = np.where(~sil)[0]; T0, T1 = voiced[0], voiced[-1] + 1
    cum = np.concatenate([[0], np.cumsum(~sil)])
    segs = []; i = T0
    while i < T1:
        if sil[i]:
            j = i
            while j < T1 and sil[j]: j += 1
            segs.append((i, j)); i = j
        else: i += 1
    # también valles de energía (sin silencio pleno)
    for f in range(T0 + 20, T1 - 20):
        if not sil[f] and db[f] == db[f-8:f+9].min() and db[f] < thr + 10:
            segs.append((f, f+1))
    segs = sorted(set(segs))
    K = len(lineas); syl = np.array([silabas(l) for l in lineas], float)
    rate = (cum[T1] - cum[T0]) / syl.sum()
    exp = syl * rate
    pos = [T0] + [s for s, e in segs]; ends = [T0] + [e for s, e in segs]
    q = [0] + [e - s for s, e in segs]
    M = len(segs); INF = 1e18
    def lc(k, a_end, b_start, qb):
        v = cum[b_start] - cum[a_end]
        return ((v - exp[k]) ** 2) / (exp[k] * 8 + 30) - 2.5 * np.log((qb + 1) / 4)
    cost = np.full((K, M+1), INF); back = np.zeros((K, M+1), int)
    for m in range(1, M+1): cost[0][m] = lc(0, T0, pos[m], q[m])
    for k in range(1, K-1):
        for m in range(k+1, M+1):
            ps = np.arange(k, m); cs = cost[k-1][ps]
            ok = cs < INF
            if not ok.any(): continue
            vals = [cost[k-1][p] + lc(k, ends[p], pos[m], q[m]) if cost[k-1][p] < INF else INF for p in ps]
            bi = int(np.argmin(vals)); cost[k][m] = vals[bi]; back[k][m] = ps[bi]
    vals = [cost[K-2][m] + ((cum[T1]-cum[ends[m]] - exp[K-1])**2) / (exp[K-1]*8+30) if cost[K-2][m] < INF else INF for m in range(M+1)]
    bm = int(np.argmin(vals)); cuts = [bm]
    for k in range(K-2, 0, -1): cuts.append(back[k][cuts[-1]])
    cuts = cuts[::-1]
    res = []; prev = T0
    for m in cuts: res.append([prev/100, pos[m]/100]); prev = ends[m]
    res.append([prev/100, T1/100])
    return [[round(a, 2), round(b, 2)] for a, b in res]
if __name__ == "__main__":
    L = json.load(open("lineas_es.json"))[sys.argv[1]]
    for r, l in zip(alinear(sys.argv[2], L), L): print(r, l[:40])

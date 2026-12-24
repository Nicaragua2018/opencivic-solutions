#!/usr/bin/env python3
"""Audio del primer corte: narración + pad ambiental sintetizado + whooshes, -14 LUFS."""
import os, subprocess, json
import numpy as np
from render_corte1 import SECTIONS, sec_len, ROOT, BUILD

SR = 48000


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', 'highpass=f=70', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


total = sum(sec_len(i) for i in range(len(SECTIONS)))
N = int(total * SR) + SR
voice = np.zeros(N, np.float32)
starts = []
t = 0.0
for i, (f, d, pre, post) in enumerate(SECTIONS):
    a = load(os.path.join(ROOT, 'audio', f))
    a *= 10 ** (-1.0 / 20) / max(1e-6, np.abs(a).max())
    s = int((t + pre) * SR)
    voice[s:s + len(a)] += a
    starts.append(t)
    t += sec_len(i)

# ------- pad: acordes lentos (Am  F  C  G / Dm F Am E) con senos desafinados + filtro suave
tt = np.arange(N) / SR
notes = {'A2': 110.0, 'C3': 130.81, 'D3': 146.83, 'E3': 164.81, 'F3': 174.61, 'G3': 196.0, 'A3': 220.0,
         'B3': 246.94, 'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.0, 'G#3': 207.65}
chords = [['A2', 'E3', 'A3', 'C4', 'E4'], ['F3', 'A3', 'C4', 'F4'], ['C3', 'G3', 'C4', 'E4'], ['G3', 'B3', 'D4', 'G4'],
          ['D3', 'A3', 'D4', 'F4'], ['F3', 'A3', 'C4', 'F4'], ['A2', 'E3', 'A3', 'C4'], ['E3', 'G#3', 'B3', 'E4']]
CH = 8.0
pad = np.zeros(N, np.float32)
nseg = int(np.ceil(N / SR / CH)) + 1
for k in range(nseg):
    c = chords[k % len(chords)]
    s0, s1 = int((k * CH - 1.5) * SR), int(((k + 1) * CH + 1.5) * SR)
    s0c, s1c = max(0, s0), min(N, s1)
    if s0c >= s1c:
        continue
    seg_t = tt[s0c:s1c]
    env = np.clip(np.minimum((seg_t - (k * CH - 1.5)) / 2.5, ((k + 1) * CH + 1.5 - seg_t) / 2.5), 0, 1)
    sig = np.zeros_like(seg_t)
    for nm in c:
        fq = notes[nm]
        for det in (-0.6, 0.6):
            sig += np.sin(2 * np.pi * (fq + det) * seg_t + k) * 0.5
        sig += 0.12 * np.sin(2 * np.pi * fq * 2 * seg_t)
    pad[s0c:s1c] += (sig * env / len(c)).astype(np.float32)
# respiración lenta
pad *= (0.75 + 0.25 * np.sin(2 * np.pi * tt / 11.0)).astype(np.float32)

# pulso suave tipo "latido de colmena" sólo en enjambre y embajadas
pulse = np.zeros(N, np.float32)
for i in (3, 4):
    a, b = starts[i], starts[i] + sec_len(i)
    for beat in np.arange(a + 1, b - 1, 60 / 72):
        s = int(beat * SR)
        L = int(0.25 * SR)
        e = np.exp(-np.arange(L) / (0.05 * SR))
        pulse[s:s + L] += (np.sin(2 * np.pi * 55 * np.arange(L) / SR) * e * 0.35).astype(np.float32)[:max(0, min(L, N - s))]

# whooshes en las uniones
rng = np.random.default_rng(3)
wh = np.zeros(N, np.float32)
for i in range(1, len(SECTIONS)):
    c = int(starts[i] * SR)
    L = int(1.4 * SR)
    noise = rng.normal(0, 1, L).astype(np.float32)
    # filtro paso bajo móvil sencillo (media exponencial con coeficiente variable)
    out = np.zeros(L, np.float32)
    y = 0.0
    for j in range(L):
        u = j / L
        k_ = 0.02 + 0.25 * np.sin(np.pi * u)
        y += k_ * (noise[j] - y)
        out[j] = y
    env = np.sin(np.pi * np.arange(L) / L) ** 2
    s = c - L // 2
    wh[s:s + L] += out * env * 0.5

music = pad * 0.22 + pulse * 0.5
# subida al final del gancho (título) y al cierre
os.makedirs(BUILD, exist_ok=True)
tmp = os.path.join(BUILD, 'tmp_audio')
os.makedirs(tmp, exist_ok=True)
for name, arr in [('voice', voice), ('music', music), ('fx', wh)]:
    arr.astype(np.float32).tofile(os.path.join(tmp, name + '.f32'))


def raw_in(name):
    return ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', os.path.join(tmp, name + '.f32')]


mix = os.path.join(tmp, 'mix.wav')
MUSICA = os.environ.get('MUSICA')  # ruta a una pista (p. ej. muestras/musica_A_piano_cuerdas.mp3)
if MUSICA:
    # pista en bucle: se recorta el silencio final y se encadena con fundidos cruzados de 4 s
    loop = os.path.join(tmp, 'music_loop.wav')
    fade_end = total - 5
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ['-i', MUSICA] * 4 + [
        '-filter_complex',
        ''.join(f'[{k}]atrim=0:177.4,asetpts=PTS-STARTPTS,aresample={SR}[a{k}];' for k in range(4)) +
        '[a0][a1]acrossfade=d=4[x1];[x1][a2]acrossfade=d=4[x2];[x2][a3]acrossfade=d=4[x3];'
        f'[x3]atrim=0:{total + 1:.2f},afade=t=in:d=1.5,afade=t=out:st={fade_end:.2f}:d=5,volume=0.55,pan=mono|c0=0.5*c0+0.5*c1[m]',
        '-map', '[m]', '-ac', '1', '-f', 'f32le', os.path.join(tmp, 'music.f32')], check=True)

subprocess.run(['ffmpeg', '-v', 'error', '-y'] + raw_in('voice') + raw_in('music') + raw_in('fx') + [
    '-filter_complex',
    '[0]asplit=2[v][vs];'
    '[1][vs]sidechaincompress=threshold=0.03:ratio=6:attack=80:release=900:makeup=1[md];'
    '[v][md][2]amix=inputs=3:weights=1 0.9 0.6:normalize=0[m]',
    '-map', '[m]', '-ar', str(SR), mix], check=True)

# loudnorm 2 pasadas a -14 LUFS
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', mix, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
out = os.path.join(BUILD, os.environ.get('SALIDA', 'audio_corte1.wav'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mix, '-af',
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true",
                '-ar', str(SR), '-ac', '2', out], check=True)
print('ok', out, 'starts', [round(s, 2) for s in starts], 'total', round(total, 2))

import numpy as np, subprocess, json, math, random, os
# COLMENA_ES=1: mezcla del cold open con el narrador en español -> ../largo_es/build/mix_c0.wav
ES=os.environ.get("COLMENA_ES")=="1"
B="../largo_es/build/"
SR=48000
if ES: _T=json.load(open(B+"tiempos.json"))["c0"]; DUR=_T["dur"]
else: DUR=64.0
N=int(DUR*SR)
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).copy()
v=load(B+"voz_c0.wav" if ES else "voz_retime.wav")[:N]; v=np.pad(v,(0,N-len(v)))
m=load("../muestras/musica_A_piano_cuerdas.mp3")[:N]; m=np.pad(m,(0,max(0,N-len(m))))[:N]
t=np.arange(N)/SR
T=_T["lineas"] if ES else json.load(open("tiempos.json"))
# música: entra suave tras la primera estaca, sube en el título, baja bajo la voz
g=np.clip((t-4.0)/4,0,1)*0.22
ti=T[10][1]+0.4; g+=np.exp(-((t-ti-1.2)/1.4)**2)*0.25
g*=np.clip((DUR-t)/3,0,1)
m*=g
# viento
rng=np.random.default_rng(1); n=rng.normal(0,1,N).astype(np.float32)
k=np.ones(400)/400; wind=np.convolve(n,k,"same")*6*(0.6+0.4*np.sin(t*0.7))
wind*=np.clip(1-(t-14)/6,0.25,1)*0.05*np.clip(t/1.5,0,1)*np.clip((DUR-t)/3,0,1)
# golpes de estaca (madera): mismos tiempos que render
import importlib.util
spec=importlib.util.spec_from_file_location("r","render_piloto.py")
sfx=np.zeros(N,np.float32)
times=[T[0][0]+x for x in (4.6,4.9,5.2,5.5)]+[T[1][0]+0.2,T[2][0]+0.2,T[3][0]+0.6]+[T[4][0]+0.15+i*0.09 for i in range(0,34,3)]
times+= [T[10][1]+0.4]
for i,tt in enumerate(times):
    s=int(tt*SR); L=int(0.18*SR); tt_=np.arange(L)/SR
    big = i==len(times)-1
    hit=(np.sin(2*np.pi*(90 if big else 180)*tt_)*np.exp(-tt_*(12 if big else 30)) + rng.normal(0,1,L)*np.exp(-tt_*60)*0.5)
    amp=0.5 if big else (0.28 if i<7 else 0.1)
    sfx[s:s+L]+= (hit*amp)[:max(0,min(L,N-s))]
mix=v+m+wind+sfx
o=B+"mix_c0" if ES else "mix"
mix=mix.astype(np.float32); mix.tofile(o+".f32")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i",o+".f32","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-ac","2",o+".wav"])
os.remove(o+".f32")

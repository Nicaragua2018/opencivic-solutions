import numpy as np, subprocess, json
SR=48000
raw=subprocess.run(["ffmpeg","-v","error","-i","voz_coldopen.wav","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
a=np.frombuffer(raw,np.float32)
segs=[(0.46,6.45),(8.65,9.47),(11.22,12.0),(13.43,15.11),(17.19,18.44),(20.02,21.22),(23.27,26.96),(28.12,29.72),(30.93,36.51),(37.86,39.31),(41.51,43.31),(46.25,48.53),(50.11,51.38),(54.0,56.32),(57.63,61.28),(63.99,66.29),(69.86,71.71),(74.21,74.91)]
gaps={1:0.8,4:0.8,6:1.2,8:0.6,9:0.4,10:0.8,11:3.0,14:0.8,15:0.9,16:1.4,17:0.5}
out=[np.zeros(int(1.2*SR),np.float32)]; t=1.2; times=[]
for i,(s,e) in enumerate(segs,1):
    s0=max(0,s-0.08); e0=min(len(a)/SR,e+0.15)
    c=a[int(s0*SR):int(e0*SR)].copy(); n=int(0.01*SR); c[:n]*=np.linspace(0,1,n); c[-n:]*=np.linspace(1,0,n)
    times.append([round(t,3),round(t+len(c)/SR,3)]); out.append(c); t+=len(c)/SR
    g=gaps.get(i,0.55) if i<len(segs) else 4.0
    out.append(np.zeros(int(g*SR),np.float32)); t+=g
v=np.concatenate(out); v.astype(np.float32).tofile("voz_retime.f32")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","voz_retime.f32","voz_retime.wav"])
json.dump(times,open("tiempos.json","w")); print(round(t,2)); print(times)

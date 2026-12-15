import subprocess, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/home/user/opencivic-solutions/contenido/serie-ideay/'
A=R+'audio/caperucita/'; OUT=sys.argv[1]; FR=sys.argv[2]
W,H,FPS=1080,1920,30
F=lambda s: ImageFont.truetype(os.path.dirname(OUT)+'/../fonts/M.ttf' if False else '/tmp/claude-0/-home-user-opencivic-solutions/71faba20-2380-51b2-b700-f1de51a9100c/scratchpad/fonts/M.ttf', s)
lines=[('1-ideay-dejame-hablar.mp3','¡IDEAY, DEJAME HABLAR!','IDEAY'),
 ('2-me-queria-jalar.mp3','YO NO QUERÍA REMESAS… ¡YO ME QUERÍA JALAR!','JALAR'),
 ('3-algodon-chicles.mp3','QUE POR LO MENOS NOS MANDEN ALGODÓN PARA LOS CHICLES','ALGODÓN'),
 ('4-me-huele-a-cobre.mp3','ME HUELE A COBRE… ¿ESTÁS SEGURO?','COBRE'),
 ('5-reportandose-clases.mp3','¡COMANDANTE CAPERUCITA… REPORTÁNDOSE A CLASES!','CLASES')]
dur=lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',A+f]))
t=0.6; segs=[]
for f,txt,kw in lines:
    d=dur(f); segs.append((t,t+d,f,txt,kw)); t+=d+0.7
T=t+0.8
# audio track
inp=[];flt=[]
for i,(s,e,f,_,_) in enumerate(segs):
    inp+=['-i',A+f]; flt.append(f'[{i}]adelay={int(s*1000)}|{int(s*1000)},aresample=48000[a{i}]')
mix=''.join(f'[a{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={T}[o]'
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(flt)+';'+mix,'-map','[o]','-ac','1','-ar','48000',FR+'/voz.wav'],check=True)
import wave
w=wave.open(FR+'/voz.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
hop=48000//FPS; n=int(T*FPS)
rms=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) if i*hop<len(x) else 0 for i in range(n)])
op=rms>0.035
op=np.array([op[i] and (i%5!=4) for i in range(n)])  # pequeños cierres para que no quede fija
# assets
bg=Image.open(R+'fondos/uca-dia.png').convert('RGB'); s=max(W/bg.width,H/bg.height)
bg=bg.resize((int(bg.width*s),int(bg.height*s))); bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
C=Image.open(R+'personajes/caperucita_boca_cerrada_recorte.png'); O=Image.open(R+'personajes/caperucita_boca_A_recorte.png')
ch=int(H*0.46); sc=ch/C.height; C=C.resize((int(C.width*sc),ch)); O=O.resize(C.size)
sh=Image.new('RGBA',C.size,(0,0,0,0)); sh.putalpha(C.split()[-1].point(lambda v: int(v*0.35))); sh=sh.filter(ImageFilter.GaussianBlur(12))
f_bar=F(40); f_sub=F(66); f_tag=F(34)
def wrap(d,txt,font,maxw):
    out=[];cur=''
    for wd in txt.split():
        tt=(cur+' '+wd).strip()
        if d.textlength(tt,font=font)<=maxw: cur=tt
        else: out.append(cur); cur=wd
    out.append(cur); return out
YEL=(255,206,0)
for i in range(n):
    tt=i/FPS; im=bg.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    # entrada de Caperucita (desliza desde la derecha en 0.4 s)
    k=min(1,tt/0.45); x0=int(W*0.36+(1-k)**2*W*0.7); y0=H-ch-int(H*0.07)
    talking=any(s<=tt<=e for s,e,*_ in segs)
    bob=int(6*np.sin(tt*18)) if talking and op[i] else 0
    im.alpha_composite(sh,(x0+18,y0+22)); im.alpha_composite(O if op[i] else C,(x0,y0+bob))
    # barra superior
    d.rectangle((0,0,W,120),fill=(0,0,0,235))
    d.text((48,60),'¡IDEAY! · NICARAGUA EN BLOQUES',font=f_bar,fill='white',anchor='lm')
    for j,cx in enumerate((W-120,W-80,W-40)): d.ellipse((cx-11,49,cx+11,71),fill=[YEL,(255,255,255),(11,52,150)][j])
    # etiqueta lugar
    lab='EN EL LUGAR DE LOS HECHOS · UCA, MANAGUA'; lw=d.textlength(lab,font=f_tag)
    d.rounded_rectangle((40,150,40+lw+80,210),12,fill=(11,52,150,235)); d.ellipse((60,170,80,190),fill=(230,40,40) if int(tt*2)%2==0 else (120,20,20)); d.text((96,180),lab,font=f_tag,fill='white',anchor='lm')
    # subtítulo
    for s,e,f,txt,kw in segs:
        if s-0.05<=tt<=e+0.35:
            pop=min(1,(tt-s+0.05)/0.15); fs=F(int(66*(0.85+0.15*pop)))
            rows=wrap(d,txt,fs,W-140); y=int(H*0.30)
            for r in rows:
                rw=d.textlength(r,font=fs); xx=(W-rw)/2
                for wd in r.split():
                    col=YEL if kw in wd.replace('¡','').replace('!','').replace('…','').replace('?','').replace('¿','') else (255,255,255)
                    d.text((xx,y),wd,font=fs,fill=col,stroke_width=7,stroke_fill='black'); xx+=d.textlength(wd+' ',font=fs)
                y+=int(fs.size*1.18)
    # aviso borrador
    d.text((W/2,H-40),'AVANCE · SIN LA PARTE DE JIMMY',font=F(28),fill=(255,255,255,200),anchor='mm',stroke_width=3,stroke_fill='black')
    im.convert('RGB').save(f'{FR}/f{i:05d}.jpg',quality=90)
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',FR+'/f%05d.jpg','-i',FR+'/voz.wav','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-c:a','aac','-b:a','192k','-shortest',OUT],check=True)
print('ok',n,'frames',round(T,1),'s')

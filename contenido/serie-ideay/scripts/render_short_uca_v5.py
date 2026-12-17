"""Short ¡IDEAY! v4 — edición profesional (mini serie animada). Guion v3 editado por el equipo, voz Ernesto.
Cambios frente a v3: cortes de plano por línea con empuje lento, título de episodio, partitura por escenas
(tema de noticiero, cama cómica, acorde dramático, grillo, tema esperanzador, cortina y tema de cierre),
subtítulos tipo karaoke, gradación de color + viñeta + grano, master a -14 LUFS, tarjeta final de serie.
Vertical 1080x1920, 30 fps. Uso: python3 render_short_uca_v4.py salida.mp4 [carpeta_temporal]"""
import subprocess, numpy as np, os, sys, wave, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
OUT=sys.argv[1]; TMP=sys.argv[2] if len(sys.argv)>2 else '/tmp/short_uca_v5'; os.makedirs(TMP,exist_ok=True)
FONT=os.environ.get('FONT','/tmp/claude-0/-home-user-opencivic-solutions/71faba20-2380-51b2-b700-f1de51a9100c/scratchpad/fonts/M.ttf')
W,H,FPS,SR=1080,1920,30,48000
YEL=(255,206,0); BLUE=(11,52,150); NAVY=(5,26,82); RED=(220,40,40)
EPI='Yo me quería jalar'
_fc={}
def F(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(FONT,s)
    return _fc[s]
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar',str(SR),TMP+'/_t.wav'],check=True)
    w=wave.open(TMP+'/_t.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
JA=R+'audio/jimmy/'; CV=R+'audio/caperucita/ernesto/'
# v5: voces regeneradas (Jimmy: text2speech_v2 seed_speech, banda completa; Caperucita: Ernesto eleven_v4 con etiquetas naturales)
L=dict(J7=load(JA+'v5-1-desde-la-uca.wav'),C1=load(CV+'v5-2-ideay-dejame-hablar.wav'),J8=load(JA+'v5-3-habla-pues.wav'),
       C4=load(CV+'v5-4-remesas-son-para.wav'),C6=load(CV+'v5-6-yo-me-queria-jalar.wav'),C8=load(CV+'v5-8-si-no-me-ayudas.wav'),
       C9=load(CV+'v5-9-mandame-algodon.wav'),J10=load(JA+'v5-10-estudiar-emprender.wav'))
D=lambda k: len(L[k])/SR
# ---------- línea de tiempo ----------
ev=[]; t=0.25
def say(k,gap):
    global t; ev.append((t,k)); t+=D(k)+gap
say('J7',-0.55)                      # 1  la interrumpen sobre el «Es decir…»
T_CIN=t-0.35; say('C1',0.25)         # 2
say('J8',0.3)                        # 3
say('C4',0.0); T_P5=t; t+=0.8        # 4 + pausa: Jimmy lo mira
say('C6',0.0); T_P7=t; t+=0.9        # 6 + silencio incómodo
say('C8',0.2)                        # 8
say('C9',0.35)                       # 9
say('J10',0.25)                      # 10
T_IDEAY=t; t+=1.3; T_END=t; t+=3.4; T=t
S={k:s for s,k in ev}; E={k:S[k]+D(k) for k in S}
NF=int(T*FPS)
T_COINS=S['C9']+0.9
def prop(k,txt,n,end=None):
    w=txt.split(); s0=S[k]; d=D(k); per=max(1,-(-len(w)//n)); out=[]; tot=len(txt); acc=0
    for i in range(0,len(w),per):
        c=' '.join(w[i:i+per]); out.append([s0+d*acc/tot,s0+d*(acc+len(c))/tot,c]); acc+=len(c)+1
    out[-1][1]=(end or E[k])+0.15; return out
SUBS=prop('J7','Desde la UCA, les informo. Las remesas ya superan el 30 % del PIB de Nicaragua. Es decir…',6,T_CIN+0.2)
SUBS+=prop('C1','¡Ideay, dejame hablar!',1)+prop('J8','Habla, pues.',1)
SUBS+=prop('C4','Las remesas son para quienes necesitaban irse y no pudieron.',2)
SUBS+=prop('C6','Yo me quería jalar.',1)+prop('C8','Pero si no me vas a ayudar a poder irme…',2)
SUBS+=prop('C9','¡Por lo menos mándame algodón!',1)+prop('J10','Ok, pero tratemos de estudiar y emprender, aunque sea en internet.',3)
KW={'UCA','REMESAS','30','%','PIB','JALAR','ALGODÓN','IRSE','IRME','ESTUDIAR','EMPRENDER','INTERNET'}
# ---------- audio: voces + efectos ----------
N=int(T*SR)+SR
vox=np.zeros(N,np.float32); spk={'J':np.zeros(N,np.float32),'C':np.zeros(N,np.float32)}
for s,k in ev:
    a=L[k]; i=int(s*SR); vox[i:i+len(a)]+=a; spk[k[0]][i:i+len(a)]+=a
sfx=np.zeros(N,np.float32); mus=np.zeros(N,np.float32)
def put(buf,a,s,g=1.0):
    i=int(s*SR)
    if i>=N: return
    a=a[:N-i]; buf[i:i+len(a)]+=a*g
tt=lambda d: np.arange(int(d*SR))/SR
rng=np.random.RandomState(7)
def thump(): x=tt(0.22); return (np.sin(2*np.pi*(70-40*x)*x)*np.exp(-x*22)+0.25*rng.randn(len(x))*np.exp(-x*60)).astype(np.float32)
def pop(f=900): x=tt(0.12); return (np.sin(2*np.pi*(f+2500*x)*x)*np.exp(-x*35)*0.5).astype(np.float32)
def whoosh(d=0.5): x=tt(d); n=np.convolve(rng.randn(len(x)),np.ones(40)/40,'same'); return (n*np.sin(np.pi*x/d)**2*0.7).astype(np.float32)
def coin(): x=tt(0.35); return (sum(np.sin(2*np.pi*f*x) for f in (2093,2637,3136))*np.exp(-x*12)*0.12).astype(np.float32)
def scratch(): x=tt(0.3); return (np.sin(2*np.pi*(900-2400*x)*x)*0.3*np.exp(-x*6)+0.15*rng.randn(len(x))*np.exp(-x*9)).astype(np.float32)
def kaching():
    x=tt(0.9); bell=sum(np.sin(2*np.pi*f*x)*np.exp(-x*(4+j)) for j,f in enumerate((1568,2349,3136,3951)))*0.12
    clk=rng.randn(len(x))*np.exp(-x*80)*0.25; return (bell+clk).astype(np.float32)
def cricket():
    x=tt(0.9); g=(np.sin(2*np.pi*28*x)>0.3)*(np.sin(2*np.pi*2.2*x)>0)
    return (np.sin(2*np.pi*4300*x)*g*0.07).astype(np.float32)
def amb(d):  # calle: ruido suave + pájaros
    n=np.cumsum(rng.randn(int(d*SR))).astype(np.float32); n-=np.convolve(n,np.ones(4800)/4800,'same'); n/=np.abs(n).max()+1e-6
    out=n*0.03
    for s in np.arange(1.0,d-1,2.7):
        x=tt(0.18); i=int(s*SR); out[i:i+len(x)]+=np.sin(2*np.pi*(3200+900*np.sin(40*x))*x)*np.exp(-x*18)*0.025
    return out
put(sfx,whoosh(0.45),T_CIN-0.2,0.6); put(sfx,thump(),T_CIN+0.25,0.9)
put(sfx,scratch(),S['C1']-0.12,0.55); put(sfx,pop(700),S['J8']+0.1,0.35)
put(sfx,cricket(),T_P7+0.05,1.0)
COINS=[T_COINS+j*0.09 for j in range(16)]
for c in COINS: put(sfx,coin(),c,0.5)
put(sfx,kaching(),T_COINS,0.8)
put(sfx,whoosh(0.35),T_IDEAY-0.15,0.5); put(sfx,thump(),T_IDEAY+0.02,0.8)
# ---------- partitura por escenas ----------
NT=lambda m: 440*2**((m-69)/12)
def mar(f,d=0.3,g=1.0): x=tt(d); return ((np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))*np.exp(-x*9)*g).astype(np.float32)
def pluck(f,d=0.5,g=1.0): x=tt(d); return ((np.sin(2*np.pi*f*x)+0.5*np.sin(4*np.pi*f*x)+0.2*np.sin(6*np.pi*f*x))*np.exp(-x*7)*g).astype(np.float32)
def pad(fs,d,att=0.5,rel=0.6,g=1.0):
    x=tt(d); env=np.minimum(1,x/att)*np.minimum(1,(d-x)/rel)
    return (sum(np.sin(2*np.pi*f*x)+0.4*np.sin(2*np.pi*f*1.003*x)+0.15*np.sin(4*np.pi*f*x) for f in fs)*env*g/len(fs)).astype(np.float32)
def stab(fs,d=0.7,g=1.0):
    x=tt(d); return (sum(sum(np.sin(2*np.pi*f*h*x)/h for h in range(1,6)) for f in fs)*np.exp(-x*5)*g/len(fs)).astype(np.float32)
# A) tema de noticiero bajo el reporte (se corta con el rayón del disco)
arp=[60,64,67,72,67,64,62,65]; b=0.2; s0=0.0
while s0<S['C1']-0.15:
    j=int(round(s0/b)); put(mus,mar(NT(arp[j%8]),0.25),s0,0.05)
    if j%4==0: put(mus,pluck(NT([48,48,45,43][(j//4)%4]),0.4),s0,0.08)
    s0+=b
# B) cama cómica (pizzicato) del «Habla, pues» a la pausa
walk=[43,47,50,47,45,48,52,48]; s0=S['J8']; j=0
while s0<T_P5-0.1: put(mus,pluck(NT(walk[j%8]),0.35),s0,0.09); s0+=0.34; j+=1
# C) acorde dramático bajo «Yo me quería jalar» (se apaga antes del grillo)
put(mus,pad([NT(57),NT(60),NT(64)],T_P7-S['C6']+0.5,att=0.35,rel=0.5),S['C6']-0.15,0.10)
# B') vuelve la cama cómica, más saltona, hasta el algodón
s0=S['C8']; j=0
while s0<T_COINS-0.05: put(mus,pluck(NT(walk[(j+4)%8]+2),0.3),s0,0.09); s0+=0.3; j+=1
# D) tema esperanzador bajo el remate de Jimmy
ch=[[60,64,67],[65,69,72],[67,71,74],[60,64,67]]; s0=S['J10']; j=0
while s0<T_IDEAY-0.1:
    for m in ch[j%4]: put(mus,pluck(NT(m),1.1,0.5),s0+0.03*ch[j%4].index(m),0.07)
    s0+=D('J10')/4; j+=1
# E) cortina ¡IDEAY! y tema de cierre
put(mus,stab([NT(60),NT(64),NT(67),NT(72)],0.8),T_IDEAY,0.22)
mel=[72,76,79,81,79,76,72,74,76,72]; s0=T_END+0.1
for j,m in enumerate(mel): put(mus,mar(NT(m),0.35),s0+j*0.24,0.09); put(mus,pluck(NT(m-24),0.4),s0+j*0.24,0.05 if j%2==0 else 0)
put(mus,stab([NT(60),NT(67),NT(72)],1.2),s0+len(mel)*0.24,0.12)
fade=np.ones(N,np.float32); fi=int((T-0.8)*SR); fade[fi:]=np.linspace(1,0,N-fi)
env=np.convolve(np.abs(vox),np.ones(SR//5)/(SR//5),'same'); duck=1/(1+env*22)
mix=(vox*1.0+sfx+mus*duck+amb(N/SR)[:N]*0.9)*fade
mix=np.tanh(mix*1.05)*0.9
wv=wave.open(TMP+'/mix.wav','w'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix[:int(T*SR)]*32767).astype(np.int16).tobytes()); wv.close()
_m=subprocess.run(['ffmpeg','-hide_banner','-i',TMP+'/mix.wav','-af','loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
import json as _j; _m=_j.loads(_m[_m.rindex('{'):_m.rindex('}')+1])
_ln='loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'%(_m['input_i'],_m['input_tp'],_m['input_lra'],_m['input_thresh'],_m['target_offset'])
subprocess.run(['ffmpeg','-v','error','-y','-i',TMP+'/mix.wav','-af',_ln,'-ar',str(SR),'-ac','2',TMP+'/mixm.wav'],check=True)
hop=SR//FPS
def openv(x):  # boca con histéresis y cierre forzado breve
    r=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(NF)]); o=np.zeros(NF,bool); st=False; run=0
    for i in range(NF):
        st = r[i]>0.03 if not st else r[i]>0.018
        run = run+1 if st else 0
        o[i]=st and not (run>0 and run%6==0)
    return o
OJ=openv(spk['J']); OC=openv(spk['C'])
# ---------- imágenes ----------
def cover(im):
    s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    return im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
def grade(im):  # sombras levemente frías, luces cálidas
    a=np.asarray(im.convert('RGB')).astype(np.float32); l=a.mean(axis=2,keepdims=True)/255
    a+= (1-l)*np.array([-6,0,8]) + l*np.array([8,3,-6]); a=(a-128)*1.06+128
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
BG=grade(cover(Image.open(R+'fondos/uca-foto.png').convert('RGB')).filter(ImageFilter.GaussianBlur(1.8)))
def fig(path,h):
    im=Image.open(path).convert('RGBA'); a=im.split()[-1].point(lambda v:0 if v<40 else v); im.putalpha(a); im=im.crop(a.getbbox())
    im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    out=grade(ImageEnhance.Color(im.convert('RGB')).enhance(1.05)).convert('RGBA'); out.putalpha(im.split()[-1]); return out
P=R+'personajes/'
JH=int(H*0.50); JC=fig(P+'jimmy_reportero_recorte.png',JH); JO=fig(P+'jimmy_reportero_boca_A_recorte.png',JH)
CH=int(H*0.44); CC=fig(P+'caperucita_boca_cerrada_recorte.png',CH); CO=fig(P+'caperucita_boca_A_recorte.png',CH)
GROUND=int(H*0.955)
def contact(w):
    s=Image.new('RGBA',(int(w*1.3),110),(0,0,0,0)); ImageDraw.Draw(s).ellipse((0,20,s.width,90),fill=(0,0,0,150)); return s.filter(ImageFilter.GaussianBlur(16))
JSH,CSH=contact(JC.width),contact(CC.width)
yy_,xx_=np.mgrid[0:H,0:W]; rr=np.sqrt(((xx_-W/2)/(W*0.62))**2+((yy_-H*0.52)/(H*0.62))**2)
VIG=Image.fromarray(np.dstack([np.zeros((H,W,3),np.uint8),(np.clip((rr-0.55)/0.6,0,1)**1.6*150).astype(np.uint8)]),'RGBA')
GRAIN=[np.random.RandomState(k).randint(-5,6,(H,W,1)).astype(np.int16) for k in range(6)]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return max(0.02,1+(c+1)*(x-1)**3+c*(x-1)**2)
def clean(w): return re.sub(r'[¡!¿?…,.]','',w).upper()
def wrap(d,txt,font,maxw):
    out=[];cur=''
    for wd in txt.split():
        t2=(cur+' '+wd).strip()
        if d.textlength(t2,font=font)<=maxw: cur=t2
        else: out.append(cur); cur=wd
    out.append(cur); return out
def paste_rot(im,src,x,y,ang,pivot):
    if abs(ang)<0.05: im.alpha_composite(src,(int(x),int(y))); return
    pad_=Image.new('RGBA',(src.width+200,src.height+200),(0,0,0,0)); pad_.alpha_composite(src,(100,100))
    r=pad_.rotate(ang,resample=Image.BICUBIC,center=(pivot[0]+100,pivot[1]+100)); im.alpha_composite(r,(int(x)-100,int(y)-100))
# ---------- planos: cortes secos por línea + empuje lento dentro del plano ----------
J_MED=(0.34,0.58); J_CU=(0.30,0.60); C_MED=(0.70,0.60); C_CU=(0.70,0.57); TWO=(0.52,0.62)
SHOTS=[(0,T_CIN,1.0,1.07,(0.5,0.56)),            # reporte: plano general que se acerca
       (T_CIN,S['C1'],1.0,1.0,TWO),               # entra Caperucita (plano de dos)
       (S['C1'],S['J8'],1.18,1.24,C_MED),         # «¡Ideay, dejame hablar!»
       (S['J8'],S['C4'],1.20,1.25,J_MED),         # «Habla, pues»
       (S['C4'],T_P5,1.0,1.14,(0.6,0.6)),         # «Las remesas son para…»: la cámara se acerca
       (T_P5,S['C6'],1.38,1.40,J_CU),             # Jimmy lo mira
       (S['C6'],T_P7,1.36,1.44,C_CU),             # «Yo me quería jalar» (primer plano)
       (T_P7,S['C8'],1.0,1.01,TWO),               # silencio incómodo (plano de dos, quieto)
       (S['C8'],S['C9'],1.12,1.16,C_MED),         # «Pero si no me vas a ayudar…»
       (S['C9'],S['J10'],1.30,1.36,C_CU),         # «¡Por lo menos mándame algodón!»
       (S['J10'],T_IDEAY,1.15,1.22,J_MED),        # remate de Jimmy
       (T_IDEAY,T+1,1.0,1.0,TWO)]
def cam(t):
    for a,b,z0,z1,f in SHOTS:
        if a<=t<b: return z0+(z1-z0)*((t-a)/(b-a)),f[0],f[1]
    return 1.0,*TWO
def apply_cam(im,z,fx,fy,shake=(0,0)):
    cw,chh=W/z,H/z; x0=min(max(fx*W-cw/2+shake[0],0),W-cw); y0=min(max(fy*H-chh/2+shake[1],0),H-chh)
    return im.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+cw,y0+chh))
# ---------- render ----------
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',TMP+'/mixm.wav',
    '-c:v','libx264','-preset','medium','-crf','23','-tune','grain','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
lab='EN EL LUGAR DE LOS HECHOS · UCA, MANAGUA'
coinrng=np.random.RandomState(3); COINXY=[(coinrng.uniform(0.08,0.92),coinrng.uniform(-0.12,0.0),coinrng.uniform(0.7,1.2)) for _ in COINS]
for i in range(NF):
    t=i/FPS
    z,fx,fy=cam(t); hand=(2.5*np.sin(t*1.3),1.8*np.sin(t*1.7+1))
    sh=(0,0)
    if S['C9']+0.85<=t<S['C9']+1.35: a=8*(1-(t-S['C9']-0.85)/0.5); sh=(a*np.sin(t*70),a*np.cos(t*63))
    if T_CIN+0.25<=t<T_CIN+0.55: a=10*(1-(t-T_CIN-0.25)/0.3); sh=(a*np.sin(t*80),a*np.cos(t*71))
    im=BG.convert('RGBA')
    # --- Jimmy
    k=ease((t-T_CIN)/0.6)
    jx=(W-JC.width)/2*(1-k)+(W*0.04)*k; jy=GROUND-JH
    lean=0
    if S['C1']<=t<S['J8']: lean=-3*ease((t-S['C1'])/0.15)
    elif S['J8']<=t<E['J8']+0.2: lean=-4*np.sin(min(1,(t-S['J8'])/0.3)*np.pi/2)
    elif E['J8']+0.2<=t<S['J10']: lean=-4
    if T_P5<=t<S['C6']: lean=-4+2.5*np.sin(min(1,(t-T_P5)/0.4)*np.pi)
    if S['J10']<=t<E['J10']: lean=-4*(1-ease((t-S['J10'])/0.4))+1.5*np.sin((t-S['J10'])*3)
    jb=int(4*np.sin(t*17)) if OJ[i] else 0
    im.alpha_composite(JSH,(int(jx+JC.width/2-JSH.width/2),GROUND-70))
    paste_rot(im,JO if OJ[i] else JC,jx,jy+jb,lean,(JC.width//2,JH))
    # --- Caperucita
    if t>=T_CIN:
        u=(t-T_CIN)/0.55; cx=W*0.48+(1-back(u))*W*0.75
        hopy=-np.sin(min(1,u)*np.pi)*160 if u<1 else 0
        if 1<=u<1.4: hopy=8*np.sin((u-1)*25)*(1.4-u)*2.5
        ang=0
        if S['C4']<=t<E['C4']: ang=3*np.sin((t-S['C4'])*7); hopy+=-abs(np.sin((t-S['C4'])*7))*14
        if S['C8']<=t<E['C8']: k_=np.sin(min(1,(t-S['C8'])/0.5)*np.pi); hopy+=-k_*22; ang=-2*k_
        if S['C9']<=t<E['C9']+0.3: ang=4*np.sin((t-S['C9'])*12); hopy+=-abs(np.sin((t-S['C9'])*9))*20
        cy=GROUND-CH+hopy
        cb=int(4*np.sin(t*18)) if OC[i] else 0
        sc_=1-min(0.35,abs(hopy)/600); sx=int(CSH.width*sc_)
        im.alpha_composite(CSH.resize((max(1,sx),CSH.height)),(int(cx+CC.width/2-sx/2),GROUND-72))
        paste_rot(im,CO if OC[i] else CC,cx,cy+cb,ang,(CC.width//2,CH))
    d=ImageDraw.Draw(im)
    for (cx0,cy0,sp),c0 in zip(COINXY,COINS):
        if c0<=t<c0+2.4:
            q=(t-c0)*sp; yy=(cy0+q*0.55)*H; xx=cx0*W+20*np.sin(q*6); r_=26*abs(np.cos(q*8))+6
            d.ellipse((xx-r_,yy-26,xx+r_,yy+26),fill=(240,190,40),outline=(150,100,10),width=4)
    im=apply_cam(im,z,fx,fy,(hand[0]+sh[0],hand[1]+sh[1]))
    im.alpha_composite(VIG); d=ImageDraw.Draw(im)
    # --- título del episodio (lower third)
    if 0.35<=t<3.6:
        k=ease((t-0.35)/0.4)*(1-ease((t-3.2)/0.4)); x0=int(-700+(740)*k)
        d.rounded_rectangle((x0,H*0.80,x0+660,H*0.80+150),18,fill=NAVY+(235,)); d.rectangle((x0,H*0.80,x0+14,H*0.80+150),fill=YEL)
        d.text((x0+40,H*0.80+40),'¡IDEAY! · NUEVO EPISODIO',font=F(30),fill=YEL,anchor='lm')
        d.text((x0+40,H*0.80+98),f'«{EPI}»',font=F(52),fill='white',anchor='lm')
    # --- dato
    js=S['J7']
    if js+3.0<=t<T_CIN+0.1:
        sc=back((t-js-3.0)/0.35); cx_,cy_=W*0.5,H*0.385; bw,bh=640*sc,250*sc
        d.rounded_rectangle((cx_-bw/2,cy_-bh/2,cx_+bw/2,cy_+bh/2),int(28*sc),fill=(255,255,255,240),outline=BLUE,width=max(1,int(8*sc)))
        d.text((cx_,cy_-50*sc),'+30 %',font=F(110*sc),fill=BLUE,anchor='mm')
        d.text((cx_,cy_+28*sc),'DEL PIB EN REMESAS',font=F(40*sc),fill='black',anchor='mm')
        d.text((cx_,cy_+85*sc),'Fuente: estimación BID 2025',font=F(26*sc),fill=(90,90,90),anchor='mm')
    # --- letrero ¡ALGODÓN!
    if T_COINS<=t<S['J10']:
        sc=back((t-T_COINS)/0.25)
        d.text((W/2,H*0.29),'¡ALGODÓN!',font=F(110*sc),fill=YEL,anchor='mm',stroke_width=max(1,int(10*sc)),stroke_fill='black')
    # --- cortina ¡IDEAY!
    if T_IDEAY<=t<T_END:
        sc=back((t-T_IDEAY)/0.22); im.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(110*min(1,(t-T_IDEAY)/0.15))))); d=ImageDraw.Draw(im)
        d.rounded_rectangle((W/2-440*sc,H*0.42-130*sc,W/2+440*sc,H*0.42+130*sc),int(40*sc),fill=YEL,outline='black',width=max(1,int(10*sc)))
        d.text((W/2,H*0.42),'¡IDEAY!',font=F(190*sc),fill='black',anchor='mm')
    # --- barra superior + etiqueta en vivo (solo durante el reporte)
    d.rectangle((0,0,W,110),fill=(0,0,0,225)); d.text((44,55),'¡IDEAY! · NICARAGUA EN BLOQUES',font=F(38),fill='white',anchor='lm')
    for j,c in enumerate((YEL,(255,255,255),BLUE)): cx_=W-118+j*38; d.ellipse((cx_-10,45,cx_+10,65),fill=c)
    if t<T_CIN+0.6:
        a_=int(235*(1-ease((t-T_CIN)/0.6))) if t>T_CIN else 235
        lw=d.textlength(lab,font=F(32)); d.rounded_rectangle((40,140,40+lw+78,196),12,fill=BLUE+(a_,))
        d.ellipse((58,158,78,178),fill=(RED if int(t*2)%2==0 else (120,20,20))+(a_,)); d.text((94,168),lab,font=F(32),fill=(255,255,255,a_),anchor='lm')
    # --- subtítulos karaoke
    if t<T_IDEAY and not (T_COINS<=t<S['J10']):
        for s,e,txt in SUBS:
            if s<=t<e:
                fs=F(62); y=int(H*0.25); words=txt.upper().split(); tot=sum(len(w) for w in words); acc=0; cur=len(words)-1
                for n_,w in enumerate(words):
                    if t < s+(min(e-0.15,s+1e9)-s)*(acc+len(w))/tot: cur=n_; break
                    acc+=len(w)
                n_=0
                for r in wrap(d,txt.upper(),fs,W-140):
                    xx=(W-d.textlength(r,font=fs))/2
                    for wd in r.split():
                        col=YEL if (n_==cur or (n_<cur and clean(wd) in KW)) else 'white'
                        d.text((xx,y),wd,font=fs,fill=col,stroke_width=7,stroke_fill='black'); xx+=d.textlength(wd+' ',font=fs); n_+=1
                    y+=int(fs.size*1.2)
                break
    # --- tarjeta final de la serie
    if t>=T_END:
        k=ease((t-T_END)/0.35); im.alpha_composite(Image.new('RGBA',(W,H),NAVY+(int(250*k),))); d=ImageDraw.Draw(im)
        sc=back((t-T_END-0.1)/0.35)
        d.text((W/2,H*0.36),'¡IDEAY!',font=F(170*sc),fill=YEL,anchor='mm',stroke_width=max(1,int(8*sc)),stroke_fill='black')
        if t>T_END+0.3:
            d.text((W/2,H*0.445),'NICARAGUA EN BLOQUES',font=F(54),fill='white',anchor='mm')
            d.text((W/2,H*0.50),f'Episodio: «{EPI}»',font=F(40),fill=(200,210,235),anchor='mm')
        if t>T_END+0.8:
            d.text((W/2,H*0.59),'¿Y vos qué pensás?',font=F(56),fill=YEL,anchor='mm')
            d.text((W/2,H*0.632),'Contanos en los comentarios',font=F(38),fill=(215,215,215),anchor='mm')
        if t>T_END+1.3:
            d.rounded_rectangle((W/2-260,H*0.70,W/2+260,H*0.70+90),45,fill=RED)
            d.text((W/2,H*0.70+45),'SEGUÍ LA SERIE',font=F(40),fill='white',anchor='mm')
            d.text((W/2,H*0.80),'#RenacerEsOrganización',font=F(40),fill='white',anchor='mm')
    a=np.asarray(im.convert('RGB')).astype(np.int16)+GRAIN[i%6]
    if t<0.25: a=(a*(t/0.25)).astype(np.int16)
    enc.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print('ok',NF,'frames',round(T,1),'s',{k:round(s,2) for s,k in ev})

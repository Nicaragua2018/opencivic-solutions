"""Short ¡IDEAY! v2 — Jimmy reportero frente a la UCA (fondo fotográfico) + Comandante Caperucita.
Vertical 1080x1920, 30 fps. Uso: python3 render_short_uca_v2.py salida.mp4 [carpeta_temporal]"""
import subprocess, numpy as np, os, sys, wave, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
OUT=sys.argv[1]; TMP=sys.argv[2] if len(sys.argv)>2 else '/tmp/short_uca_v2'; os.makedirs(TMP,exist_ok=True)
FONT=os.environ.get('FONT','/tmp/claude-0/-home-user-opencivic-solutions/71faba20-2380-51b2-b700-f1de51a9100c/scratchpad/fonts/M.ttf')
W,H,FPS,SR=1080,1920,30,48000
YEL=(255,206,0); BLUE=(11,52,150); NAVY=(5,26,82); RED=(220,40,40)
_fc={}
def F(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(FONT,s)
    return _fc[s]
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar',str(SR),TMP+'/_t.wav'],check=True)
    w=wave.open(TMP+'/_t.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
JA=R+'audio/jimmy/'; CA=R+'audio/caperucita/'
VOZ=os.environ.get('VOZ','fausto'); CV=CA+('ernesto/' if VOZ=='ernesto' else '')
L=dict(J7=load(JA+'7-desde-la-uca-30.wav'),C1=load(CV+'1-ideay-dejame-hablar.mp3'),J8=load(JA+'8-habla-pues.wav'),C6=load(CV+'6-tropikong.mp3'))
D=lambda k: len(L[k])/SR
# ---------- línea de tiempo ----------
ev=[]; t=0.4
def say(k,gap):
    global t; ev.append((t,k)); t+=D(k)+gap
say('J7',-0.55)            # Caperucita interrumpe sobre el «Es decir…»
T_CIN=t-0.35; say('C1',0.25); say('J8',0.3); say('C6',0.0)
T_COINS=t-1.4; t+=0.5
T_IDEAY=t; t+=1.7; T_END=t; t+=2.8; T=t
S={k:s for s,k in ev}
NF=int(T*FPS)
# palabras con tiempos (ElevenLabs) para la línea larga de Caperucita
C6W=[('YO',0.16,0.24),('NO',0.32,0.4),('QUERÍA',0.48,0.88),('REMESAS…',1.0,1.76),('¡ME',1.99,2.08),('QUERÍA',2.16,2.48),('JALAR!',2.52,3.08),
     ('IDEAY',3.6,4.24),('PUES…',4.32,4.82),('¡TROPIKOOOOONG,',5.22,6.44),('MÁNDAME',6.56,6.88),('ALGODOOOÓN!',6.96,8.32)]
if VOZ=='ernesto':
    C6W=[('YO',0.16,0.24),('NO',0.32,0.4),('QUERÍA',0.48,0.72),('REMESAS…',0.8,1.6),('¡ME',1.83,1.92),('QUERÍA',2.0,2.24),('JALAR!',2.32,3.08),
         ('IDEAY',3.36,3.92),('PUES…',4.0,4.56),('¡TROPIKOOOOONG,',4.79,5.96),('MÁNDAME',6.08,6.48),('ALGODOOOÓN!',6.6,7.84)]
C6G=[(0,4),(4,7),(7,9),(9,10),(10,12)]   # grupos de palabras por pantalla
T_TROPI=S['C6']+C6W[9][1]
def prop(k,txt,n):
    w=txt.split(); s0=S[k]; d=D(k); per=max(1,-(-len(w)//n)); out=[]; tot=len(txt); acc=0
    for i in range(0,len(w),per):
        c=' '.join(w[i:i+per]); out.append((s0+d*acc/tot,s0+d*(acc+len(c))/tot,c)); acc+=len(c)+1
    return out
SUBS=prop('J7','Desde la UCA, les informo. Las remesas ya superan el 30 % del PIB de Nicaragua. Es decir…',6)
SUBS[-1]=(SUBS[-1][0],T_CIN+0.2,SUBS[-1][2])
SUBS+=[(S['C1'],S['C1']+D('C1'),'¡Ideay, dejame hablar!'),(S['J8'],S['J8']+D('J8'),'¡Habla, pues!')]
for a,b in C6G:
    SUBS.append((S['C6']+C6W[a][1]-0.05,S['C6']+(C6W[b][1]-0.05 if b<len(C6W) else D('C6')+0.3),' '.join(x[0] for x in C6W[a:b])))
KW={'UCA','REMESAS','30','%','PIB','IDEAY','JALAR','TROPIKOOOOONG','ALGODOOOÓN','HABLA'}
# ---------- audio ----------
mix=np.zeros(int(T*SR)+SR,np.float32); spk={'J':np.zeros_like(mix),'C':np.zeros_like(mix)}
for s,k in ev:
    a=L[k]; i=int(s*SR); mix[i:i+len(a)]+=a; spk[k[0]][i:i+len(a)]+=a
def put(a,s,g=1.0):
    i=int(s*SR); a=a[:len(mix)-i]; mix[i:i+len(a)]+=a*g
tt=lambda d: np.arange(int(d*SR))/SR
rng=np.random.RandomState(7)
def thump(): x=tt(0.22); return (np.sin(2*np.pi*(70-40*x)*x)*np.exp(-x*22)+0.25*rng.randn(len(x))*np.exp(-x*60)).astype(np.float32)
def pop(f=900): x=tt(0.12); return (np.sin(2*np.pi*(f+2500*x)*x)*np.exp(-x*35)*0.5).astype(np.float32)
def whoosh(d=0.5): x=tt(d); n=np.convolve(rng.randn(len(x)),np.ones(40)/40,'same'); return (n*np.sin(np.pi*x/d)**2*0.7).astype(np.float32)
def coin(): x=tt(0.35); return (sum(np.sin(2*np.pi*f*x) for f in (2093,2637,3136))*np.exp(-x*12)*0.12).astype(np.float32)
def scratch(): x=tt(0.3); return (np.sin(2*np.pi*(900-2400*x)*x)*0.3*np.exp(-x*6)+0.15*rng.randn(len(x))*np.exp(-x*9)).astype(np.float32)
def amb(d):  # ambiente de calle: ruido rosa suave + pájaros ocasionales
    n=np.cumsum(rng.randn(int(d*SR))).astype(np.float32); n-=np.convolve(n,np.ones(4800)/4800,'same'); n/=np.abs(n).max()+1e-6
    out=n*0.035
    for s in np.arange(1.0,d-1,2.7):
        x=tt(0.18); i=int(s*SR); out[i:i+len(x)]+=np.sin(2*np.pi*(3200+900*np.sin(40*x))*x)*np.exp(-x*18)*0.03
    return out
put(whoosh(0.45),T_CIN-0.2,0.6); put(thump(),T_CIN+0.25,0.9)
put(scratch(),S['C1']-0.12,0.5); put(pop(700),S['J8'],0.4)
put(whoosh(0.6),T_TROPI-0.2,0.5)
COINS=[T_COINS+j*0.11 for j in range(14)]
for c in COINS: put(coin(),c,0.6)
put(pop(1200),T_IDEAY,0.6); put(thump(),T_IDEAY+0.05,0.7)
bg=amb(T+1)[:len(mix)]
notes=[392,440,494,523,587,523,494,440]; bed=np.zeros_like(mix); beat=0.36
for b in range(int(T/beat)):
    x=tt(0.3); f=notes[b%8]*(0.5 if b%2 else 1); i=int(b*beat*SR)
    if i+len(x)<len(bed): bed[i:i+len(x)]+=(np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))*np.exp(-x*9)*0.045
env=np.convolve(np.abs(spk['J']+spk['C']),np.ones(SR//5)/(SR//5),'same'); duck=1/(1+env*25)
mix+=bed*duck+bg; mix=np.tanh(mix*1.1)*0.92
wv=wave.open(TMP+'/mix.wav','w'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix[:int(T*SR)]*32767).astype(np.int16).tobytes()); wv.close()
hop=SR//FPS
def openv(x):  # boca con histéresis y cierre forzado breve
    r=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(NF)]); o=np.zeros(NF,bool); st=False; run=0
    for i in range(NF):
        st = r[i]>0.03 if not st else r[i]>0.018
        run = run+1 if st else 0
        o[i]=st and not (run>0 and run%6==0)
    return o,r
OJ,RJ=openv(spk['J']); OC,RC=openv(spk['C'])
# ---------- imágenes ----------
def cover(im):
    s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    return im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
BG=cover(Image.open(R+'fondos/uca-foto.png').convert('RGB')).filter(ImageFilter.GaussianBlur(1.6))  # leve profundidad de campo
BG=ImageEnhance.Contrast(BG).enhance(1.04)
def fig(path,h):
    im=Image.open(path).convert('RGBA'); a=im.split()[-1].point(lambda v:0 if v<40 else v); im.putalpha(a); im=im.crop(a.getbbox())
    im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    rgb=ImageEnhance.Color(im.convert('RGB')).enhance(1.05); r,g,b=rgb.split()
    r=r.point(lambda v:min(255,int(v*1.03))); b=b.point(lambda v:int(v*0.96))  # tono cálido para casar con la foto
    out=Image.merge('RGB',(r,g,b)).convert('RGBA'); out.putalpha(im.split()[-1]); return out
P=R+'personajes/'
JH=int(H*0.50); JC=fig(P+'jimmy_reportero_recorte.png',JH); JO=fig(P+'jimmy_reportero_boca_A_recorte.png',JH)
CH=int(H*0.44); CC=fig(P+'caperucita_boca_cerrada_recorte.png',CH); CO=fig(P+'caperucita_boca_A_recorte.png',CH)
GROUND=int(H*0.955)
def contact(w):
    s=Image.new('RGBA',(int(w*1.3),110),(0,0,0,0)); ImageDraw.Draw(s).ellipse((0,20,s.width,90),fill=(0,0,0,150)); return s.filter(ImageFilter.GaussianBlur(16))
JSH,CSH=contact(JC.width),contact(CC.width)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):  # overshoot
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
    pad=Image.new('RGBA',(src.width+200,src.height+200),(0,0,0,0)); pad.alpha_composite(src,(100,100))
    r=pad.rotate(ang,resample=Image.BICUBIC,center=(pivot[0]+100,pivot[1]+100)); im.alpha_composite(r,(int(x)-100,int(y)-100))
# cámara: (t, zoom, foco_x, foco_y)
J_FOC=(0.40,0.52); C_FOC=(0.70,0.62); TWO=(0.52,0.62)
KEYS=[(0,1.0,0.5,0.6),(S['J7'],1.0,0.5,0.6),(T_CIN,1.06,0.5,0.6),(T_CIN+0.5,1.0,*TWO),
      (S['C1'],1.0,*TWO),(S['C1']+0.12,1.22,*C_FOC),(S['J8']-0.05,1.22,*C_FOC),(S['J8']+0.1,1.24,*J_FOC),(S['C6']-0.05,1.24,*J_FOC),
      (S['C6']+0.25,1.0,*TWO),(S['C6']+2.0,1.0,*TWO),(S['C6']+2.2,1.18,*C_FOC),(S['C6']+3.4,1.18,*C_FOC),(S['C6']+3.6,1.05,*TWO),
      (T_TROPI-0.05,1.05,*TWO),(T_TROPI+0.25,1.32,0.70,0.55),(S['C6']+6.5,1.32,0.70,0.55),(S['C6']+6.9,1.0,*TWO),(T,1.0,*TWO)]
def cam(t):
    for a,b in zip(KEYS,KEYS[1:]):
        if a[0]<=t<=b[0]:
            k=ease((t-a[0])/max(1e-3,b[0]-a[0])) if b[0]-a[0]<0.6 else (t-a[0])/(b[0]-a[0])
            return tuple(a[j]+(b[j]-a[j])*k for j in (1,2,3))
    return KEYS[-1][1:]
def apply_cam(im,z,fx,fy,shake=(0,0)):
    if z<=1.001 and shake==(0,0): return im
    cw,chh=W/z,H/z; x0=min(max(fx*W-cw/2+shake[0],0),W-cw); y0=min(max(fy*H-chh/2+shake[1],0),H-chh)
    return im.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+cw,y0+chh))
# ---------- render ----------
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',TMP+'/mix.wav',
    '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',OUT],stdin=subprocess.PIPE)
lab='EN EL LUGAR DE LOS HECHOS · UCA, MANAGUA'
coinrng=np.random.RandomState(3); COINXY=[(coinrng.uniform(0.08,0.92),coinrng.uniform(-0.1,0.0),coinrng.uniform(0.7,1.2)) for _ in COINS]
for i in range(NF):
    t=i/FPS
    # cámara con micro-movimiento de mano (estilo reportaje)
    z,fx,fy=cam(t); hand=(3*np.sin(t*1.3),2*np.sin(t*1.7+1))
    sh=(0,0)
    if T_TROPI<=t<T_TROPI+1.0: a=14*(1-(t-T_TROPI)); sh=(a*np.sin(t*70),a*np.cos(t*63))
    if T_CIN+0.25<=t<T_CIN+0.55: a=10*(1-(t-T_CIN-0.25)/0.3); sh=(a*np.sin(t*80),a*np.cos(t*71))
    im=BG.convert('RGBA'); d=ImageDraw.Draw(im)
    # --- Jimmy: solo y centrado; se corre a la izquierda cuando entra Caperucita
    k=ease((t-T_CIN)/0.6)
    jx=(W-JC.width)/2*(1-k) + (W*0.04)*k; jy=GROUND-JH
    lean = 0
    if S['C1']<=t<S['J8']: lean=-3*ease((t-S['C1'])/0.15)               # se echa para atrás (lo interrumpen)
    elif S['J8']<=t<S['J8']+D('J8'): lean=4*np.sin(min(1,(t-S['J8'])/0.25)*np.pi)  # «¡Habla, pues!» con ademán
    elif t>=S['C6']: lean=-2.5*ease((t-S['C6'])/0.3)                     # escucha, inclinado hacia ella con el micrófono
    jb=int(4*np.sin(t*17)) if OJ[i] else 0
    im.alpha_composite(JSH,(int(jx+JC.width/2-JSH.width/2),GROUND-70))
    paste_rot(im,JO if OJ[i] else JC,jx,jy+jb,lean,(JC.width//2,JH))
    # --- Caperucita: salta desde la derecha
    if t>=T_CIN:
        u=(t-T_CIN)/0.55; cx=W*0.48+(1-back(u))*W*0.75
        hopy=-np.sin(min(1,u)*np.pi)*160 if u<1 else 0
        if u>=1 and u<1.4: hopy=8*np.sin((u-1)*25)*(1.4-u)*2.5   # rebote al aterrizar
        cy=GROUND-CH+hopy
        ang=0
        if S['C6']+1.9<=t<S['C6']+3.2: ang=6*np.sin((t-S['C6']-1.9)*9)          # «¡me quería jalar!»: zarandeo
        if T_TROPI<=t<S['C6']+D('C6'): ang=-5*ease((t-T_TROPI)/0.3)             # grita al cielo
        cb=int(4*np.sin(t*18)) if OC[i] else 0
        sc_=1-min(0.35,abs(hopy)/600)
        sx=int(CSH.width*sc_); im.alpha_composite(CSH.resize((max(1,sx),CSH.height)),(int(cx+CC.width/2-sx/2),GROUND-72))
        paste_rot(im,CO if OC[i] else CC,cx,cy+cb,ang,(CC.width//2,CH))
    # --- monedas («algodón» = dinero) que no llegan
    for (cx0,cy0,sp),c0 in zip(COINXY,COINS):
        if c0<=t<c0+2.2:
            q=(t-c0)*sp; yy=(cy0+q*0.55)*H; xx=cx0*W+20*np.sin(q*6); r_=26*abs(np.cos(q*8))+6
            d.ellipse((xx-r_,yy-26,xx+r_,yy+26),fill=(240,190,40),outline=(150,100,10),width=4)
    im=apply_cam(im,z,fx,fy,(hand[0]+sh[0],hand[1]+sh[1])) if True else im
    d=ImageDraw.Draw(im)
    # --- dato en pantalla durante J7
    js=S['J7']
    if js+3.0<=t<T_CIN+0.1:
        sc=back((t-js-3.0)/0.35); cx_,cy_=W*0.5,H*0.385
        bw,bh=640*sc,250*sc
        d.rounded_rectangle((cx_-bw/2,cy_-bh/2,cx_+bw/2,cy_+bh/2),int(28*sc),fill=(255,255,255,240),outline=BLUE,width=max(1,int(8*sc)))
        d.text((cx_,cy_-50*sc),'+30 %',font=F(110*sc),fill=BLUE,anchor='mm')
        d.text((cx_,cy_+28*sc),'DEL PIB EN REMESAS',font=F(40*sc),fill='black',anchor='mm')
        d.text((cx_,cy_+85*sc),'Fuente: estimación BID 2025',font=F(26*sc),fill=(90,90,90),anchor='mm')
    # --- placa ¡TROPIKOOONG!
    if T_TROPI<=t<T_TROPI+1.3:
        sc=back((t-T_TROPI)/0.25); f=F(118*sc)
        d.text((W/2,H*0.43),'¡TROPIKOOONG!',font=f,fill=YEL,anchor='mm',stroke_width=max(1,int(10*sc)),stroke_fill='black')
    # --- placa ¡IDEAY!
    if T_IDEAY<=t<T_END:
        sc=back((t-T_IDEAY)/0.25); im.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(100*min(1,(t-T_IDEAY)/0.2))))); d=ImageDraw.Draw(im)
        d.rounded_rectangle((W/2-440*sc,H*0.42-130*sc,W/2+440*sc,H*0.42+130*sc),int(40*sc),fill=YEL,outline='black',width=max(1,int(10*sc)))
        d.text((W/2,H*0.42),'¡IDEAY!',font=F(190*sc),fill='black',anchor='mm')
    # --- barra superior y etiqueta en vivo
    d.rectangle((0,0,W,120),fill=(0,0,0,235)); d.text((48,60),'¡IDEAY! · NICARAGUA EN BLOQUES',font=F(40),fill='white',anchor='lm')
    for j,c in enumerate((YEL,(255,255,255),BLUE)): cx_=W-120+j*40; d.ellipse((cx_-11,49,cx_+11,71),fill=c)
    if t<T_IDEAY:
        lw=d.textlength(lab,font=F(34)); d.rounded_rectangle((40,150,40+lw+80,210),12,fill=BLUE)
        d.ellipse((60,170,80,190),fill=RED if int(t*2)%2==0 else (120,20,20)); d.text((96,180),lab,font=F(34),fill='white',anchor='lm')
    # --- subtítulos con palabra clave en amarillo
    if t<T_IDEAY and not (T_TROPI<=t<T_TROPI+1.3):
        for s,e,txt in SUBS:
            if s<=t<e:
                pp=ease((t-s)/0.12); fs=F(64*(0.88+0.12*pp)); y=int(H*0.255)
                for r in wrap(d,txt.upper(),fs,W-140):
                    xx=(W-d.textlength(r,font=fs))/2
                    for wd in r.split():
                        d.text((xx,y),wd,font=fs,fill=YEL if clean(wd) in KW else 'white',stroke_width=7,stroke_fill='black'); xx+=d.textlength(wd+' ',font=fs)
                    y+=int(fs.size*1.2)
                break
    # --- cierre
    if t>=T_END:
        k=ease((t-T_END)/0.4); im.alpha_composite(Image.new('RGBA',(W,H),NAVY+(int(255*k),))); d=ImageDraw.Draw(im)
        d.text((W/2,H*0.40),'¡IDEAY!',font=F(170),fill=YEL,anchor='mm',stroke_width=8,stroke_fill='black')
        d.text((W/2,H*0.49),'NICARAGUA EN BLOQUES',font=F(56),fill='white',anchor='mm')
        d.text((W/2,H*0.58),'¿Y vos qué pensás?',font=F(50),fill=YEL,anchor='mm')
        d.text((W/2,H*0.62),'Contanos en los comentarios',font=F(38),fill=(210,210,210),anchor='mm')
        d.text((W/2,H*0.71),'#RenacerEsOrganización',font=F(42),fill='white',anchor='mm')
    enc.stdin.write(im.convert('RGB').tobytes())
enc.stdin.close(); enc.wait()
print('ok',NF,'frames',round(T,1),'s',{k:round(s,2) for s,k in ev})

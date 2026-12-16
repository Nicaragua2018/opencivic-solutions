"""Render del sketch ¡IDEAY! «Yo me quería jalar» (UCA). Vertical 1080x1920, 30 fps.
Uso: python3 render_sketch_uca.py salida.mp4 [carpeta_temporal]"""
import subprocess, numpy as np, os, sys, wave, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
OUT=sys.argv[1]; TMP=sys.argv[2] if len(sys.argv)>2 else '/tmp/sketch_uca'; os.makedirs(TMP,exist_ok=True)
FONT=os.environ.get('FONT','/tmp/claude-0/-home-user-opencivic-solutions/71faba20-2380-51b2-b700-f1de51a9100c/scratchpad/fonts/M.ttf')
W,H,FPS,SR=1080,1920,30,48000
YEL=(255,206,0); BLUE=(11,52,150); NAVY=(5,26,82)
_fc={}
def F(s):
    if s not in _fc: _fc[s]=ImageFont.truetype(FONT,s)
    return _fc[s]
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar',str(SR),TMP+'/_t.wav'],check=True)
    w=wave.open(TMP+'/_t.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
JA=R+'audio/jimmy/'; CA=R+'audio/caperucita/'
L={k:load(v) for k,v in dict(
 J1=JA+'1-desde-la-uca.wav',J2=JA+'2-beca.wav',J3=JA+'3-freelancer.wav',J4=JA+'4-oro-puro.wav',J5=JA+'5-ideay.wav',J6=JA+'6-reflexion.wav',
 C1=CA+'1-ideay-dejame-hablar.mp3',C2=CA+'2-me-queria-jalar.mp3',C3=CA+'3-algodon-chicles.mp3',C4=CA+'4-me-huele-a-cobre.mp3',C5=CA+'5-reportandose-clases.mp3').items()}
L['C0']=L['C1'][:int(0.72*SR)]*np.linspace(1,0.6,int(0.72*SR))  # «¡Ideay!» de Caperucita para el grito final
D=lambda k: len(L[k])/SR
TXT=dict(J1='Desde la UCA, les informo. Las remesas ya representan más de una cuarta parte del PIB de Nicaragua. Es decir…',
 C1='¡Ideay, dejame hablar!',C2='Yo no quería remesas… ¡yo me quería jalar!',C3='Pero si no me ayudan a irme… que por lo menos nos manden algodón para los chicles.',
 J2='Bro… mejor te consigo una beca de estudio.',J3='Para que seás freelancer, trabajés en remoto o vendás por internet. Ganás en dólares… sin jalarte.',
 C4='Me huele a cobre… ¿estás seguro?',J4='Oro puro, bro. Lo que aprendés, nadie te lo quita.',C5='¡Comandante Caperucita… reportándose a clases!',
 J6='Mucha gente no se va porque quiere, sino porque aquí no ve futuro. La remesa ayuda… pero lo que necesitamos es poder quedarnos.')
KW={'IDEAY','JALAR','ALGODÓN','COBRE','CLASES','REMESAS','REMESA','PIB','BECA','FREELANCER','REMOTO','INTERNET','DÓLARES','ORO','FUTURO','QUEDARNOS'}
# ---------- línea de tiempo ----------
ev=[]; t=0.5
def say(k,gap=0.45):
    global t; ev.append((t,k)); t+=D(k)+gap
say('J1',0.15); T_BOOTS=t; t+=0.9; T_CIN=T_BOOTS
say('C1',0.4); say('C2',0.5); say('C3',0.55); say('J2',0.3); T_J3=t; say('J3',0.45)
say('C4',0.4); T_J4=t; say('J4',0.4); say('C5',0.45)
T_IDEAY=t; ev.append((t,'J5')); ev.append((t+0.02,'C0')); t+=2.0
T_SUN=t; t+=0.9; say('J6',0.4); T_CARD=t; t+=4.6; T_END=t; t+=2.6; T=t
NF=int(T*FPS)
# ---------- audio ----------
mix=np.zeros(int(T*SR)+SR,np.float32); spk={'J':np.zeros_like(mix),'C':np.zeros_like(mix)}
for s,k in ev:
    a=L[k]; i=int(s*SR); mix[i:i+len(a)]+=a; spk[k[0]][i:i+len(a)]+=a
def put(a,s,g=1.0):
    i=int(s*SR); mix[i:i+len(a)]+=a*g
tt=lambda d: np.arange(int(d*SR))/SR
def thump(): x=tt(0.22); return (np.sin(2*np.pi*(70-40*x)*x)*np.exp(-x*22)+0.25*np.random.randn(len(x))*np.exp(-x*60)).astype(np.float32)
def pop(f=900): x=tt(0.12); return (np.sin(2*np.pi*(f+2500*x)*x)*np.exp(-x*35)*0.5).astype(np.float32)
def whoosh(d=0.6): x=tt(d); n=np.random.randn(len(x)).astype(np.float32); n=np.convolve(n,np.ones(40)/40,'same'); return n*np.sin(np.pi*x/d)**2*0.6
def chime(): x=tt(1.6); return sum(np.sin(2*np.pi*f*x)*np.exp(-x*(2.5+i)) for i,f in enumerate((523.25,659.25,783.99)))*0.18
for j in range(3): put(thump(),T_BOOTS+j*0.28,0.9)
J3s=[s for s,k in ev if k=='J3'][0]; ICONS=[J3s+D('J3')*f for f in (0.12,0.36,0.62)]
for s in ICONS: put(pop(),s,0.6)
J4s=[s for s,k in ev if k=='J4'][0]; ITEMS=[J4s+D('J4')*f for f in (0.45,0.62,0.79)]
for s in ITEMS: put(pop(1300),s,0.5)
put(whoosh(),T_IDEAY-0.25,0.5); put(whoosh(0.9),T_SUN,0.35); put(chime(),T_CARD,0.8)
# cama musical suave (marimba sintetizada)
notes=[392,440,494,523,587,523,494,440]; bed=np.zeros_like(mix); beat=0.42
for b in range(int(T/beat)):
    x=tt(0.35); f=notes[b%8]*(0.5 if b%2 else 1); i=int(b*beat*SR)
    bed[i:i+len(x)]+=(np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))*np.exp(-x*9)*0.05
env=np.convolve(np.abs(spk['J']+spk['C']),np.ones(SR//5)/(SR//5),'same'); duck=1/(1+env*25)
mix+=bed*duck; mix=np.tanh(mix*1.1)*0.92
wv=wave.open(TMP+'/mix.wav','w'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix[:int(T*SR)]*32767).astype(np.int16).tobytes()); wv.close()
hop=SR//FPS
def openv(x):
    r=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(NF)]); o=r>0.035
    return np.array([o[i] and (i%5!=4) for i in range(NF)])
OJ,OC=openv(spk['J']),openv(spk['C'])
# ---------- imágenes ----------
def cover(im):
    s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    return im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
BG=cover(Image.open(R+'fondos/uca-dia.png').convert('RGB'))
g=Image.new('RGB',(W,H)); gd=ImageDraw.Draw(g)
for y in range(H): k=y/H; gd.line((0,y,W,y),fill=(int(255-60*k),int(140-70*k),int(70-20*k)))
SUN=Image.blend(ImageEnhance.Brightness(BG).enhance(0.72),g,0.38)
def fig(path,h):
    im=Image.open(path).convert('RGBA'); a=im.split()[-1].point(lambda v:0 if v<40 else v); im.putalpha(a); im=im.crop(a.getbbox())
    return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
JH=int(H*0.47); JC=fig(R+'personajes/jimmy_boca_cerrada_rgba.png',JH); JO=fig(R+'personajes/jimmy_boca_A_rgba.png',JH)
CH=int(H*0.43); CC=fig(R+'personajes/caperucita_boca_cerrada_recorte.png',CH); CO=fig(R+'personajes/caperucita_boca_A_recorte.png',CH)
def shadow(im):
    s=Image.new('RGBA',im.size,(0,0,0,0)); s.putalpha(im.split()[-1].point(lambda v:int(v*0.35))); return s.filter(ImageFilter.GaussianBlur(12))
JS,CS=shadow(JC),shadow(CC)
# subtítulos por fragmentos
def chunks(k):
    words=TXT[k].split(); n=len(words); per=6 if n>8 else n; out=[]; i=0
    while i<n: out.append(words[i:i+per]); i+=per
    if len(out)>1 and len(out[-1])<3: out[-2]+=out[-1]; out.pop()
    s0=[s for s,kk in ev if kk==k][0]; d=D(k); acc=0; res=[]
    tot=sum(len(' '.join(c)) for c in out)
    for c in out:
        l=len(' '.join(c)); res.append((s0+d*acc/tot,s0+d*(acc+l)/tot,' '.join(c))); acc+=l
    return res
SUBS=[x for s,k in ev if k in TXT for x in chunks(k)]
SUBS.append((T_IDEAY,T_IDEAY+1.6,'¡IDEAY!'))
def clean(w): return re.sub(r'[¡!¿?…,.]','',w).upper()
def wrap(d,txt,font,maxw):
    out=[];cur=''
    for wd in txt.split():
        t2=(cur+' '+wd).strip()
        if d.textlength(t2,font=font)<=maxw: cur=t2
        else: out.append(cur); cur=wd
    out.append(cur); return out
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def badge(d,cx,cy,txt,sc,fill=BLUE,fs=40):
    f=F(max(8,int(fs*sc))); tw=d.textlength(txt,font=f); pw,ph=tw+50*sc,f.size+34*sc
    d.rounded_rectangle((cx-pw/2,cy-ph/2,cx+pw/2,cy+ph/2),int(18*sc),fill=fill,outline='white',width=max(1,int(4*sc)))
    d.text((cx,cy),txt,font=f,fill='white',anchor='mm')
def item(d,kind,cx,cy,sc):
    s=70*sc
    if kind=='laptop':
        d.rounded_rectangle((cx-s,cy-s*0.8,cx+s,cy+s*0.4),8,fill=(40,44,52),outline='white',width=4); d.rectangle((cx-s*0.85,cy-s*0.65,cx+s*0.85,cy+s*0.25),fill=(80,160,255))
        d.polygon([(cx-s*1.25,cy+s*0.45),(cx+s*1.25,cy+s*0.45),(cx+s*1.05,cy+s*0.7),(cx-s*1.05,cy+s*0.7)],fill=(180,184,190),outline='white')
    elif kind=='phone':
        d.rounded_rectangle((cx-s*0.45,cy-s*0.85,cx+s*0.45,cy+s*0.85),14,fill=(30,30,34),outline='white',width=4); d.rectangle((cx-s*0.36,cy-s*0.68,cx+s*0.36,cy+s*0.62),fill=(255,206,0))
    else:
        for j in range(3):
            o=j*10*sc; d.rounded_rectangle((cx-s+o,cy-s*0.45-o,cx+s+o,cy+s*0.45-o),6,fill=(70,160,90),outline='white',width=3)
        d.text((cx+20*sc,cy-20*sc),'$',font=F(max(8,int(56*sc))),fill='white',anchor='mm')
# ---------- render ----------
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',TMP+'/mix.wav',
    '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',OUT],stdin=subprocess.PIPE)
lab='EN EL LUGAR DE LOS HECHOS · UCA, MANAGUA'
for i in range(NF):
    t=i/FPS
    if t<T_SUN: base=BG
    elif t<T_SUN+0.9: base=Image.blend(BG,SUN,(t-T_SUN)/0.9)
    else: base=SUN
    im=base.convert('RGBA'); d=ImageDraw.Draw(im)
    # Jimmy (izquierda), entra al inicio
    jx=int(-0.02*W - (1-ease(t/0.5))*W*0.5); jy=H-JH-int(H*0.07)
    if t>=T_SUN+0.9: jx=int(jx+ease((t-T_SUN-0.9)/0.8)*W*0.22)   # al centro en la reflexión
    jb=int(5*np.sin(t*17)) if OJ[i] else 0
    im.alpha_composite(JS,(jx+18,jy+22)); im.alpha_composite(JO if OJ[i] else JC,(jx,jy+jb))
    # Caperucita (derecha): entra con las botas, sale en el atardecer
    if T_CIN<=t<T_SUN+0.9:
        k=ease((t-T_CIN)/0.5); out=ease((t-T_SUN)/0.8) if t>=T_SUN else 0
        cx=int(W*0.47+(1-k)*W*0.7+out*W*0.8); cy=H-CH-int(H*0.065)
        hop_=int(-abs(np.sin((t-T_CIN)*11))*30) if t<T_CIN+0.9 else 0
        cb=int(5*np.sin(t*18)) if OC[i] else 0
        im.alpha_composite(CS,(cx+18,cy+22)); im.alpha_composite(CO if OC[i] else CC,(cx,cy+cb+hop_))
    d=ImageDraw.Draw(im)
    # dato +25 % PIB durante J1
    j1s=ev[0][0]
    if j1s+3.0<=t<j1s+D('J1')+0.3:
        sc=ease((t-j1s-3.0)/0.25); bx,by=int(W*0.70),int(H*0.47)
        for b in range(4):
            hh=int((40+b*45)*sc); d.rectangle((bx+b*58-110,by-hh,bx+b*58-70,by),fill=YEL if b==3 else (255,255,255),outline='black',width=3)
        d.text((bx-30,by+40),'+25 % DEL PIB',font=F(44),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
        d.text((bx-30,by+88),'[dato por verificar: BCN]',font=F(22),fill=(255,255,255),anchor='mm',stroke_width=3,stroke_fill='black')
    # íconos de J3
    for n,(s,txt) in enumerate(zip(ICONS,('FREELANCER','TRABAJO REMOTO','VENDER EN INTERNET'))):
        if s<=t<J3s+D('J3')+0.6:
            sc=ease((t-s)/0.18)*1.0+0.12*np.exp(-(t-s)*8)*np.sin((t-s)*30); badge(d,W*0.66,H*0.47+n*105,txt,max(0.05,sc))
    # objetos que llenan el galón de Caperucita
    for n,(s,kind) in enumerate(zip(ITEMS,('laptop','phone','money'))):
        if s<=t<T_IDEAY:
            sc=ease((t-s)/0.2); item(d,kind,W*0.62+n*120-120,H*0.50-n*40,sc)
    # placa ¡IDEAY!
    if T_IDEAY<=t<T_IDEAY+1.8:
        sc=ease((t-T_IDEAY)/0.2); ov=Image.new('RGBA',(W,H),(0,0,0,int(90*sc))); im.alpha_composite(ov); d=ImageDraw.Draw(im)
        f=F(int(190*(0.6+0.4*sc))); d.rounded_rectangle((90,H*0.33-130,W-90,H*0.33+130),40,fill=YEL,outline='black',width=10)
        d.text((W/2,H*0.33),'¡IDEAY!',font=f,fill='black',anchor='mm')
    # barra superior y etiqueta
    d.rectangle((0,0,W,120),fill=(0,0,0,235)); d.text((48,60),'¡IDEAY! · NICARAGUA EN BLOQUES',font=F(40),fill='white',anchor='lm')
    for j,c in enumerate((YEL,(255,255,255),BLUE)): cx_=W-120+j*40; d.ellipse((cx_-11,49,cx_+11,71),fill=c)
    if t<T_SUN:
        lw=d.textlength(lab,font=F(34)); d.rounded_rectangle((40,150,40+lw+80,210),12,fill=BLUE+(235,))
        d.ellipse((60,170,80,190),fill=(230,40,40) if int(t*2)%2==0 else (120,20,20)); d.text((96,180),lab,font=F(34),fill='white',anchor='lm')
    # subtítulos
    if not (T_IDEAY<=t<T_IDEAY+1.8):
        for s,e,txt in SUBS:
            if s<=t<e+0.12:
                pop_=ease((t-s)/0.12); fs=F(int(64*(0.88+0.12*pop_))); y=int(H*0.255)
                for r in wrap(d,txt.upper(),fs,W-140):
                    xx=(W-d.textlength(r,font=fs))/2
                    for wd in r.split():
                        d.text((xx,y),wd,font=fs,fill=YEL if clean(wd) in KW else 'white',stroke_width=7,stroke_fill='black'); xx+=d.textlength(wd+' ',font=fs)
                    y+=int(fs.size*1.2)
                break
    # placa de reflexión
    if T_CARD<=t<T_END:
        k=ease((t-T_CARD)/0.4); ov=Image.new('RGBA',(W,H),(0,0,0,int(215*k))); im.alpha_composite(ov); d=ImageDraw.Draw(im)
        d.text((W/2,H*0.36),'¿Y VOS QUÉ PENSÁS?',font=F(78),fill=YEL,anchor='mm')
        y=H*0.45
        for r in wrap(d,'¿Qué necesitarías para no tener que irte de Nicaragua?',F(58),W-160):
            d.text((W/2,y),r,font=F(58),fill='white',anchor='mm'); y+=74
        d.text((W/2,y+60),'Contanos en los comentarios 👇'.replace(' 👇',''),font=F(38),fill=(200,200,200),anchor='mm')
    # cierre
    if t>=T_END:
        k=ease((t-T_END)/0.4); im.alpha_composite(Image.new('RGBA',(W,H),NAVY+(int(255*k),))); d=ImageDraw.Draw(im)
        d.text((W/2,H*0.40),'¡IDEAY!',font=F(170),fill=YEL,anchor='mm',stroke_width=8,stroke_fill='black')
        d.text((W/2,H*0.49),'NICARAGUA EN BLOQUES',font=F(56),fill='white',anchor='mm')
        d.text((W/2,H*0.57),'Mirá la serie completa:',font=F(38),fill=(210,210,210),anchor='mm')
        d.text((W/2,H*0.61),'De las remesas a la productividad',font=F(44),fill=YEL,anchor='mm')
        d.text((W/2,H*0.70),'#RenacerEsOrganización',font=F(42),fill='white',anchor='mm')
    enc.stdin.write(im.convert('RGB').tobytes())
enc.stdin.close(); enc.wait()
print('ok',NF,'frames',round(T,1),'s', {k:round(s,2) for s,k in ev})

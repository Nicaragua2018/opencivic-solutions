"""«Las estacas rojas» versión larga en inglés con subtítulos en español.
Uso: python3 render_largo.py c1            -> build/sec_c1.mp4 (sin audio)
     python3 render_largo.py still c1 t,t  -> build/still_c1_t.jpg
Reutiliza el mundo, el porche y el busto de Carlos del piloto (../piloto_en/render_piloto.py).
Versión con narrador en español: correr desde ../largo_es con COLMENA_ES=1
(textos en pantalla en español, Honey en lugar del avatar de Carlos).
"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PIL_DIR = os.path.join(HERE, "..", "piloto_en")
_cwd = os.getcwd(); os.chdir(PIL_DIR); sys.path.insert(0, PIL_DIR)
import render_piloto as rp
rp.WORLD = rp.build_world().convert("RGBA"); rp.WORLD_AGED = rp.build_world(True).convert("RGBA")
PORCH = rp.build_porch().convert("RGBA")
os.chdir(_cwd)
from guion_en import CAPS
ES = os.environ.get("COLMENA_ES") == "1"
if ES:
    _LES = json.load(open(os.path.join(HERE, "..", "largo_es", "lineas_es.json")))
    CAPS = {c: [(None, es) for es in _LES[c]] for c in CAPS}

W, H, FPS, CAM = 1280, 720, 24, 12
SR = 48000
TT = json.load(open("build/tiempos.json"))
AMBER, NAVY, BG, RED = (255, 184, 0), (44, 74, 112), (18, 18, 18), (214, 40, 40)
font = rp.font
lerp, ease = rp.lerp, rp.ease

# textos en pantalla: inglés -> (español principal, segunda línea o None)
TR = {
 "SIGNED": ("FIRMADO", None), "NEVER BUILT": ("NUNCA SE CONSTRUYÓ", None), "BOYCOTT": ("BOICOT", None), "LEFT OUT": ("EXCLUIDA", None), "NO": ("NO", None),
 "50 + 50": ("50 + 50", "años, renovables"), "100 YEARS\nONE NIGHT": ("100 AÑOS\nUNA NOCHE", None),
 "LAW 840 · 2013": ("LEY 840 · 2013", "Nicaragua"), "50 + 50 YEARS": ("50 + 50 AÑOS", "Prorrogables"),
 "EXPROPRIATION": ("EXPROPIACIÓN", "Las tierras en la ruta"), "THE DANGER": ("EL PELIGRO", None),
 "100 YEARS\nIN ONE NIGHT": ("100 AÑOS\nEN UNA NOCHE", None),
 "G20 · ~85% OF WORLD GDP": ("G20 · ~85% DEL PIB MUNDIAL", "Veinte economías"), "JOHANNESBURG · NOV 2025": ("JOHANNESBURGO · NOV. 2025", "Primera cumbre en África"),
 "DORAL, FLORIDA · DEC 2026": ("DORAL, FLORIDA · DIC. 2026", None), "LEGAL FORCE: 0": ("FUERZA LEGAL: 0", None),
 "ESTONIA · 2007": ("ESTONIA · 2007", "Ciberataque contra un país"), "NOT ONE METER LOST": ("SIN PERDER UN METRO", "de territorio"),
 "DATA EMBASSY · 2017": ("EMBAJADA DE DATOS · 2017", "Estonia y Luxemburgo"),
 "BANK": ("BANCO", None), "MINISTRY": ("MINISTERIO", None), "NEWS": ("PERIÓDICO", None), "OFFLINE": ("SIN CONEXIÓN", None),
 "TALLINN": ("TALLIN", "Estonia"), "LUXEMBOURG": ("LUXEMBURGO", None),
 "WHO HAS ACCESS": ("QUIÉN ACCEDE", None), "WHICH LAW RULES": ("QUÉ LEY MANDA", None), "WHO AUDITS": ("QUIÉN AUDITA", None), "HOW YOU GET OUT": ("CÓMO TE SALÍS", None),
 "THOMAS SEELEY": ("THOMAS SEELEY", "Biólogo · Universidad de Cornell"), "STOP SIGNAL": ("SEÑAL DE ALTO", "Science, 2012"),
 "REVELATION 18": ("APOCALIPSIS 18", None), "GOLD": ("ORO", None), "SILVER": ("PLATA", None), "SILK": ("SEDA", None), "SPICES": ("ESPECIAS", None), "WHEAT": ("TRIGO", None),
 "\u201c…and bodies,\nand souls of men.\u201d": ("«…y cuerpos\ny almas de hombres.»", "Apocalipsis 18:13"),
 "MIAMI": ("MIAMI", "Esto pasó hace poco"), "Names protected at their community's request": ("Nombres protegidos a petición de su comunidad", None),
 "WHOEVER IS IN THE ROOM": ("EL QUE ESTÁ EN LA SALA", None), "DAVOS": ("DAVOS", None), "G20": ("G20", None), "THE COUNCIL": ("EL CONSEJO", None),
 "SHOW": ("MOSTRAR", None), "VERIFY": ("VERIFICAR", None), "DECIDE TOGETHER": ("DECIDIR CON OTROS", None),
 "THOUSANDS OF FARMERS": ("MILES DE CAMPESINOS", "Marcharon durante años"), "PROMISES": ("PROMESAS", "Firmadas… y no cumplidas"),
 "LICENSE": ("LICENCIA", None), "INSURANCE": ("SEGURO", None), "EVERYTHING IN ORDER": ("TODO EN REGLA", None),
 "INFORMATION IN THE OPEN": ("INFORMACIÓN A LA VISTA", None), "NO ONE INSISTS FOREVER": ("NADIE INSISTE PARA SIEMPRE", None), "A CLEAR THRESHOLD": ("UN UMBRAL CLARO", None),
 "THE HIVE IS ALREADY MOVING": ("LA COLMENA YA ESTÁ EN MARCHA", None), "DO YOU DARE TO JOIN THE SWARM?": ("¿TE ATREVÉS A FORMAR PARTE\nDEL ENJAMBRE?", None),
 "CONCESSION": ("CONCESIÓN", None), "PACIFIC": ("PACÍFICO", None), "CARIBBEAN": ("CARIBE", None),
}
def tr(en, es=None):
    """En la versión ES devuelve (texto principal en español, segunda línea o None)."""
    if not ES: return en, es
    if en not in TR: print("FALTA TRADUCCIÓN:", repr(en)); return en, es
    return TR[en]

CAP_TITLES = {
 "c1": ("CHAPTER 1", "THE GOLDEN CONTRACT", "El contrato dorado"),
 "c2": ("CHAPTER 2", "THE BANQUET OF THE TWENTY", "El banquete de los veinte"),
 "c3": ("CHAPTER 3", "THE VILLAGE THAT WENT DARK", "El pueblo que se apagó"),
 "c4": ("CHAPTER 4", "DOÑA CHEPA'S SECRET", "El secreto de Doña Chepa"),
 "c5": ("CHAPTER 5", "THE LIST", "La lista"),
 "c6": ("CHAPTER 6", "HE DID EVERYTHING RIGHT", "El que hizo todo bien"),
 "c7": ("EPILOGUE", "THE STAKES", "Las estacas"),
}

# ---------------------------------------------------------------- utilidades
def comp(im, ov):
    if im.mode == "RGBA": im.alpha_composite(ov)
    else: im.paste(ov, (0, 0), ov)
def layer(im):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); return ov, ImageDraw.Draw(ov)
def dark_bg(tint=(18, 18, 18)):
    im = Image.new("RGB", (W, H), tint); d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(255, 255, 255, 4))
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-200, -150, W + 200, H + 150], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120))
    im.paste((0, 0, 0), (0, 0), Image.eval(v, lambda x: 255 - x)); return im

def ctext(d, y, txt, f, fill, x=None, stroke=0, sfill=(0, 0, 0)):
    tw = d.textlength(txt, font=f); xx = (W - tw) / 2 if x is None else x
    d.text((xx, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return tw

def card(im, t, en, es, y=250, col=(255, 255, 255), size=64, delay=0.0):
    k = ease((t - delay) / 0.35)
    if k <= 0: return
    en, es = tr(en, es)
    ov, d = layer(im); f1, f2 = font(size, 900), font(int(size * 0.42), 500)
    lines = en.split("\n")
    for i, ln in enumerate(lines):
        ctext(d, y + i * (size + 12) - (1 - k) * 18, ln, f1, col[:3] + (int(255 * k),), stroke=3, sfill=(0, 0, 0))
    if es: ctext(d, y + len(lines) * (size + 12) + 6, es, f2, (220, 220, 220, int(255 * k)), stroke=2, sfill=(0, 0, 0))
    comp(im, ov)

def stamp(im, t, txt, cx, cy, col=RED, size=58, angle=-12, t0=0.0):
    if t < t0: return
    txt = tr(txt)[0]
    k = min(1, (t - t0) / 0.18); s = 1.6 - 0.6 * k
    f = font(int(size * s), 900)
    tmp = Image.new("RGBA", (W + 400, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    tw = d.textlength(txt, font=f)
    TW = W + 400
    d.rounded_rectangle([TW / 2 - tw / 2 - 24, 150 - size * s * 0.75, TW / 2 + tw / 2 + 24, 150 + size * s * 0.75], radius=10, outline=col + (int(230 * k),), width=7)
    d.text((TW / 2 - tw / 2, 150 - size * s * 0.62), txt, font=f, fill=col + (int(230 * k),))
    tmp = tmp.rotate(angle, resample=Image.BICUBIC)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ov.paste(tmp, (int(cx - TW / 2), int(cy - 150)), tmp); comp(im, ov)

def kb(img, t, dur, z0, z1, c0, c1, step=True):
    """Ken Burns a saltos de stop motion sobre una imagen de cualquier tamaño."""
    tc = math.floor(t * CAM) / CAM if step else t
    k = ease(tc / max(0.01, dur)); z = lerp(z0, z1, k)
    cx, cy = lerp(c0[0], c1[0], k) * img.width, lerp(c0[1], c1[1], k) * img.height
    cw = img.width / z; ch = cw * H / W
    if ch > img.height: ch = img.height / z; cw = ch * W / H
    x0 = min(max(0, cx - cw / 2), img.width - cw); y0 = min(max(0, cy - ch / 2), img.height - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")

def night(im, a=0.55):
    ov = Image.new("RGBA", im.size, (15, 25, 60, int(255 * a))); im = im.convert("RGBA").copy(); im.alpha_composite(ov); return im

def paper(im, amt=8, seed=1): return rp.paper(im.convert("RGB"), amt, seed).convert("RGBA")

def person(d, x, y, s, kind, **kw):
    hair = kw.get("hair", "#1d1d1d"); shirt = kw.get("shirt", "#f2c230"); skirt = kw.get("skirt", "#3d6fb0")
    rp.block_person(d, x, y, s, hair, shirt, skirt, kind)

def man(d, x, y, s, suit="#2b2b2b", shirt="#f0f0f0", hat=None, tie=None, skin="#e2b48a", hair="#2a2a2a"):
    d.rectangle([x - 40*s, y - 130*s, x - 5*s, y], fill=suit); d.rectangle([x + 5*s, y - 130*s, x + 40*s, y], fill=suit)
    d.rectangle([x - 52*s, y - 260*s, x + 52*s, y - 125*s], fill=suit)
    d.polygon([(x - 18*s, y - 260*s), (x + 18*s, y - 260*s), (x, y - 200*s)], fill=shirt)
    if tie: d.polygon([(x - 6*s, y - 255*s), (x + 6*s, y - 255*s), (x + 8*s, y - 190*s), (x, y - 180*s), (x - 8*s, y - 190*s)], fill=tie)
    d.rectangle([x - 82*s, y - 255*s, x - 54*s, y - 150*s], fill=suit); d.rectangle([x + 54*s, y - 255*s, x + 82*s, y - 150*s], fill=suit)
    d.rectangle([x - 82*s, y - 150*s, x - 54*s, y - 125*s], fill=skin); d.rectangle([x + 54*s, y - 150*s, x + 82*s, y - 125*s], fill=skin)
    d.rounded_rectangle([x - 45*s, y - 355*s, x + 45*s, y - 265*s], radius=14*s, fill=skin)
    d.rectangle([x - 14*s, y - 268*s, x + 14*s, y - 258*s], fill=skin)
    d.rounded_rectangle([x - 48*s, y - 368*s, x + 48*s, y - 335*s], radius=14*s, fill=hair)
    if hat: d.rectangle([x - 70*s, y - 365*s, x + 70*s, y - 352*s], fill=hat); d.rectangle([x - 42*s, y - 405*s, x + 42*s, y - 360*s], fill=hat)
    ey = y - 315*s
    d.ellipse([x - 22*s, ey - 6*s, x - 10*s, ey + 6*s], fill="#1b1b1b"); d.ellipse([x + 10*s, ey - 6*s, x + 22*s, ey + 6*s], fill="#1b1b1b")
    d.line([(x - 14*s, y - 288*s), (x + 14*s, y - 288*s)], fill="#3a2a20", width=max(2, int(3*s)))

def silhouette(d, x, y, s, col=(10, 10, 14, 255)):
    d.rounded_rectangle([x - 40*s, y - 330*s, x + 40*s, y - 250*s], radius=12*s, fill=col)
    d.rectangle([x - 52*s, y - 250*s, x + 52*s, y - 120*s], fill=col)
    d.rectangle([x - 40*s, y - 120*s, x + 40*s, y], fill=col)

# ---------------------------------------------------------------- escenarios (se dibujan una vez)
CACHE = {}
def once(name, fn):
    if name not in CACHE: CACHE[name] = fn()
    return CACHE[name]

def hall():
    im = rp.vgrad(1600, 900, [(0, "#3b2f2a"), (1, "#5a4636")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, 1600, 60): d.line([(x, 0), (x + 30, 120)], fill=(160, 160, 170, 90), width=8)      # techo de zinc
    d.rectangle([0, 0, 1600, 120], fill=(130, 130, 140, 140))
    d.rectangle([0, 600, 1600, 900], fill="#6b4a2b")
    d.polygon([(560, 900), (720, 190), (880, 190), (1040, 900)], fill=(255, 220, 140, 28)); d.ellipse([740, 150, 860, 195], fill=(255, 220, 140, 255))
    d.rectangle([380, 560, 1220, 600], fill="#4a3020"); d.rectangle([400, 600, 420, 720], fill="#4a3020"); d.rectangle([1180, 600, 1200, 720], fill="#4a3020")
    for i, x in enumerate((560, 800, 1040)):                     # tres sillas altas y el Consejo
        d.rectangle([x - 70, 220, x + 70, 560], fill="#2e1d12")
        man(d, x, 640, 0.95, suit=["#3a3a4a", "#2b3a2b", "#4a2b2b"][i], tie="#8c2f39")
    man(d, 1370, 860, 1.25, suit="#e8e2d0", shirt="#ffffff", tie="#d4a017", hair="#c9b07a")   # el forastero
    d.rectangle([600, 548, 1000, 566], fill="#d4a017"); d.ellipse([585, 545, 615, 570], fill="#b8860b"); d.ellipse([985, 545, 1015, 570], fill="#b8860b")
    return paper(im, 9, 11)

def scroll_img(signed_k=0.0):
    im = Image.new("RGB", (W, H), (40, 28, 20)); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([240, 90, 1040, 640], radius=20, fill=(242, 220, 160, 255))
    d.rectangle([220, 70, 1060, 110], fill="#b8860b"); d.rectangle([220, 620, 1060, 660], fill="#b8860b")
    f = font(30, 700); f2 = font(22, 500)
    d.text((300, 140), tr("CONCESSION")[0], font=font(44, 900), fill=(90, 60, 20))
    for i in range(9): d.line([(300, 220 + i * 34), (980 - (i % 3) * 60, 220 + i * 34)], fill=(150, 120, 80), width=4)
    d.text((300, 540), "50 + 50", font=font(60, 900), fill=(140, 40, 30))
    if signed_k > 0:
        pts = [(720 + i * 6, 560 + 18 * math.sin(i / 3.0) - i * 0.6) for i in range(int(40 * signed_k))]
        if len(pts) > 1: d.line(pts, fill=(20, 20, 60), width=5)
    return paper(im, 7, 4)

def nica_map(route_k=0.0, dots=0, never=False):
    im = dark_bg((14, 22, 34)); d = ImageDraw.Draw(im, "RGBA")
    # Nicaragua estilizada (aprox.)
    P = lambda lon, lat: (300 + (lon + 88) * 140, 50 + (15.3 - lat) * 140)
    nic = [(-87.69, 13.0), (-87.3, 12.98), (-86.7, 13.3), (-86.0, 13.9), (-85.6, 14.0), (-85.0, 14.5), (-84.5, 14.8), (-83.15, 15.0), (-83.4, 14.3),
           (-83.2, 13.5), (-83.55, 12.9), (-83.5, 12.4), (-83.75, 12.0), (-83.65, 11.4), (-83.7, 10.93), (-84.2, 10.85), (-84.7, 11.05), (-85.7, 11.07),
           (-86.0, 11.4), (-86.5, 11.9), (-86.8, 12.2), (-87.2, 12.5)]
    d.polygon([P(*p) for p in nic], fill=(40, 60, 70, 255), outline=(120, 160, 170, 255))
    lake = [(-86.0, 12.05), (-85.7, 12.1), (-85.3, 11.9), (-84.85, 11.35), (-84.9, 11.1), (-85.2, 11.15), (-85.7, 11.45), (-85.95, 11.75)]
    d.polygon([P(*p) for p in lake], fill=(60, 100, 140, 255))
    d.polygon([P(*p) for p in [(-86.75, 12.45), (-86.4, 12.45), (-86.2, 12.2), (-86.55, 12.15)]], fill=(60, 100, 140, 255))
    f = font(20, 600)
    d.text((330, 520), tr("PACIFIC")[0], font=f, fill=(120, 150, 170)); d.text((1000, 400), tr("CARIBBEAN")[0], font=f, fill=(120, 150, 170))
    d.text((P(-86.3, 12.6)[0] - 30, P(-86.3, 12.6)[1] - 26), "Managua", font=font(16, 500), fill=(160, 180, 190))
    route = [P(*p) for p in [(-86.0, 11.32), (-85.75, 11.45), (-85.3, 11.5), (-84.95, 11.5), (-84.5, 11.55), (-83.78, 11.52)]]
    if route_k > 0:
        n = route_k * (len(route) - 1); pts = []
        for i in range(len(route) - 1):
            if i > n: break
            k = min(1, n - i); a, b = route[i], route[i + 1]; pts += [a, (lerp(a[0], b[0], k), lerp(a[1], b[1], k))]
        d.line(pts, fill=RED + (255,), width=7)
    rng = random.Random(5)
    for i in range(dots):
        u = rng.uniform(0, 1); a_ = route[int(u * (len(route) - 1.001))]; b_ = route[int(u * (len(route) - 1.001)) + 1]; f_ = (u * (len(route) - 1)) % 1
        x = lerp(a_[0], b_[0], f_) + rng.uniform(-20, 20); y = lerp(a_[1], b_[1], f_) + rng.uniform(-28, 28)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=AMBER + (230,))
    return im

def road_dusk():
    im = rp.vgrad(1800, 1000, [(0, "#2b2a55"), (0.5, "#d0745a"), (0.62, "#f3a96a"), (1, "#5b6b3a")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(0, 620), (1800, 600), (1800, 1000), (0, 1000)], fill="#6f8a43")
    d.polygon([(700, 1000), (1100, 1000), (940, 620), (900, 620)], fill="#c9a57a")
    d.rectangle([1350, 470, 1650, 610], fill="#2a2236"); d.polygon([(1320, 470), (1500, 380), (1680, 470)], fill="#1f1a2a")
    for wx in range(1370, 1640, 45):
        for wy in (490, 540): d.rectangle([wx, wy, wx + 22, wy + 28], fill=(255, 214, 120, 255))
    person(d, 820, 930, 0.6, "nina")
    d.rectangle([862, 650, 870, 760], fill="#aa8255"); d.rectangle([862, 650, 870, 690], fill="#d62828")
    return paper(im, 9, 21)

def banquet():
    im = rp.vgrad(1600, 900, [(0, "#1a1420"), (1, "#3a2a2a")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    for x in (300, 800, 1300): d.ellipse([x - 70, 60, x + 70, 110], fill=(255, 210, 130, 255)); d.polygon([(x - 200, 900), (x - 30, 100), (x + 30, 100), (x + 200, 900)], fill=(255, 210, 130, 25))
    d.polygon([(200, 520), (1400, 520), (1550, 700), (50, 700)], fill="#5a1f1f")
    for i in range(10):
        x = 200 + i * 130
        silhouette(d, x, 520, 0.55, (25, 20, 25, 255)); d.ellipse([x - 30, 560, x + 30, 580], fill="#d4a017")
        silhouette(d, x + 30, 720, 0.7, (12, 10, 14, 255))
    return paper(im, 7, 31)

def mule_road():
    im = rp.vgrad(1600, 900, [(0, "#f6c28b"), (1, "#e8a36a")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 560, 1600, 900], fill="#c9a57a"); d.rectangle([0, 520, 1600, 560], fill="#7aa64b")
    rp.tree(d, 200, 560, 1.3); rp.tree(d, 1450, 560, 1.1)
    d.rounded_rectangle([900, 560, 1280, 700], radius=40, fill="#7a5a3a")        # mula
    d.rectangle([1230, 470, 1300, 600], fill="#7a5a3a"); d.rectangle([1220, 440, 1320, 500], fill="#7a5a3a")
    for lx in (930, 990, 1180, 1240): d.rectangle([lx, 690, lx + 26, 820], fill="#6a4a2a")
    d.rectangle([950, 520, 1200, 580], fill="#d8c08a")
    man(d, 780, 850, 1.0, suit="#e0d6c0", shirt="#e0d6c0", hat="#d8c08a", skin="#c9905e")
    person(d, 480, 850, 0.95, "nina")
    d.rectangle([546, 530, 562, 720], fill="#aa8255"); d.rectangle([546, 530, 562, 595], fill="#d62828")
    return paper(im, 8, 41)

def night_village():
    w = rp.WORLD.copy(); rp.draw_stakes(w, 999)
    im = night(w, 0.62); d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([300, 120, 380, 200], fill=(240, 240, 220, 255))
    for i in range(80): x, y = random.Random(i).uniform(0, 2560), random.Random(i + 99).uniform(0, 500); d.point((x, y), fill=(255, 255, 255, 200))
    return im

def mill(spin):
    im = rp.vgrad(1280, 720, [(0, "#0f1838"), (1, "#26355e")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 560, 1280, 720], fill="#1d2b1d"); d.polygon([(560, 560), (720, 560), (690, 300), (590, 300)], fill="#5a4a3a")
    cx, cy = 640, 300
    for k in range(4):
        a = spin + k * math.pi / 2
        pts = [(cx, cy), (cx + 220 * math.cos(a) - 25 * math.sin(a), cy + 220 * math.sin(a) + 25 * math.cos(a)), (cx + 220 * math.cos(a), cy + 220 * math.sin(a))]
        d.polygon(pts, fill="#cfc6b0")
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill="#3a2a20")
    return paper(im, 7, 51)

def ledger(fade):
    im = rp.vgrad(1280, 720, [(0, "#2a1f18"), (1, "#3a2a20")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(260, 140), (640, 170), (640, 640), (240, 600)], fill="#efe3c4"); d.polygon([(640, 170), (1020, 140), (1040, 600), (640, 640)], fill="#f3e8cc")
    d.line([(640, 170), (640, 640)], fill="#b9a57a", width=4)
    a = int(255 * (1 - fade))
    if a > 0:
        rng = random.Random(3)
        for side in (0, 1):
            for i in range(11):
                x0 = 300 + side * 380; y = 210 + i * 36
                d.line([(x0, y), (x0 + rng.uniform(180, 300), y)], fill=(60, 40, 30, a), width=4)
    return paper(im, 7, 61)

def two_villages(k):
    im = night(rp.WORLD.copy(), 0.4).resize((W, H)).filter(ImageFilter.GaussianBlur(3)); d = ImageDraw.Draw(im, "RGBA")
    a, b = (260, 470), (1020, 300)
    pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 220 * math.sin(math.pi * u)) for u in np.linspace(0, k, 40)]
    if len(pts) > 1: d.line(pts, fill=AMBER + (255,), width=6)
    for (x, y) in (a, b):
        d.rectangle([x - 40, y - 50, x + 40, y + 10], fill=(240, 225, 190, 255)); d.line([(x, y - 50), (x, y + 10)], fill=(150, 120, 80), width=3)
    return im

def screens(t, off_times):
    im = dark_bg((10, 12, 18)); d = ImageDraw.Draw(im, "RGBA"); f = font(26, 800)
    labels = [("BANK", "Banco"), ("MINISTRY", "Ministerio"), ("NEWS", "Periódico")]
    for i, (en, es) in enumerate(labels):
        en, es = tr(en, es); x = 140 + i * 360; on = t < off_times[i]
        d.rounded_rectangle([x, 200, x + 300, 400], radius=14, fill=(30, 40, 60) if on else (8, 8, 10), outline=(90, 110, 140), width=4)
        if on:
            for k in range(5): d.rectangle([x + 30, 230 + k * 30, x + 30 + 240 - k * 30, 245 + k * 30], fill=(80, 160, 220))
        else:
            if t - off_times[i] < 0.5:
                for k in range(8): yy = random.uniform(200, 400); d.rectangle([x, yy, x + 300, yy + random.uniform(2, 10)], fill=(255, 255, 255, 120))
            fo = font(30 if not ES else 26, 900); ctext(d, 280, tr("OFFLINE")[0], fo, RED + (255,), x=x + 150 - d.textlength(tr("OFFLINE")[0], font=fo) / 2)
        d.rectangle([x + 130, 400, x + 170, 440], fill=(60, 70, 90)); d.rectangle([x + 90, 440, x + 210, 452], fill=(60, 70, 90))
        tw = d.textlength(en, font=f); d.text((x + 150 - tw / 2, 470), en, font=f, fill=(230, 230, 230))
        if es: f2 = font(18, 500); tw = d.textlength(es, font=f2); d.text((x + 150 - tw / 2, 505), es, font=f2, fill=(160, 160, 160))
    return im

def arc_map(k):
    im = dark_bg((12, 18, 30)); d = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(9)
    for i in range(900):        # Europa de puntos (silueta aproximada)
        x, y = rng.uniform(250, 1050), rng.uniform(120, 620)
        if (x - 640) ** 2 / 380 ** 2 + (y - 380) ** 2 / 260 ** 2 < 1 and not (x > 820 and y > 520): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(70, 100, 130, 255))
    a, b = (860, 200), (560, 470)
    pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 120 * math.sin(math.pi * u)) for u in np.linspace(0, k, 40)]
    if len(pts) > 1: d.line(pts, fill=AMBER + (255,), width=6)
    f = font(28, 800); f2 = font(18, 500)
    for (x, y), en, es in ((a, "TALLINN", "Estonia"), (b, "LUXEMBOURG", "Luxemburgo")):
        en, es = tr(en, es); es = es or ""
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=AMBER + (255,)); d.text((x + 18, y - 22), en, font=f, fill=(255, 255, 255)); d.text((x + 18, y + 10), es, font=f2, fill=(180, 180, 180))
    if k >= 1:
        x, y = b; d.rectangle([x - 70, y + 40, x - 10, y + 120], fill=(40, 50, 70), outline=AMBER, width=3)
        for j in range(3): d.ellipse([x - 60, y + 55 + j * 22, x - 50, y + 65 + j * 22], fill=(90, 220, 120))
    return im

def data_abroad(t):
    im = dark_bg((12, 14, 22)); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([140, 220, 300, 520], radius=24, fill=(30, 30, 40), outline=(200, 200, 210), width=5)   # teléfono
    for k, (icon, c) in enumerate((("$", (90, 200, 120)), ("+", (230, 80, 80)), ("@", (90, 160, 230)))):
        d.text((190, 260 + k * 80), icon, font=font(50, 900), fill=c)
    for i, x in enumerate((760, 920, 1080)):
        d.rectangle([x, 230, x + 120, 470], fill=(40, 50, 70), outline=(120, 140, 170), width=3)
        for j in range(5): d.ellipse([x + 14, 250 + j * 42, x + 26, 262 + j * 42], fill=(90, 220, 120) if (int(t * 4) + j + i) % 3 else (40, 80, 50))
    for k in range(3):
        u = (t * 0.6 + k / 3) % 1
        x = lerp(300, 760, u); y = 360 - 80 * math.sin(math.pi * u)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=AMBER + (255,))
    return im

def locks(t, starts):
    im = dark_bg(); d = ImageDraw.Draw(im, "RGBA")
    items = [("WHO HAS ACCESS", "Quién accede"), ("WHICH LAW RULES", "Qué ley manda"), ("WHO AUDITS", "Quién audita"), ("HOW YOU GET OUT", "Cómo te salís")]
    for i, (en, es) in enumerate(items):
        en, es = tr(en, es); es = es or ""; x = 110 + i * 270; k = ease((t - starts[i]) / 0.3)
        col = AMBER if k > 0.5 else (90, 90, 100)
        d.rounded_rectangle([x + 40, 230, x + 180, 360], radius=16, fill=col + (255,))
        sh = 30 * (1 - k)
        d.arc([x + 62, 150 - sh, x + 158, 270 - sh], 180, 360, fill=col + (255,), width=16)
        d.ellipse([x + 98, 270, x + 122, 294], fill=(30, 30, 30)); d.rectangle([x + 106, 286, x + 114, 320], fill=(30, 30, 30))
        f = font(22, 800); tw = d.textlength(en, font=f); d.text((x + 110 - tw / 2, 390), en, font=f, fill=(255, 255, 255, 255 if k > 0 else 90))
        f2 = font(18, 500); tw = d.textlength(es, font=f2); d.text((x + 110 - tw / 2, 422), es, font=f2, fill=(180, 180, 180, 255 if k > 0 else 90))
    return im

def apiary():
    im = rp.vgrad(1600, 900, [(0, "#bfe0f0"), (0.6, "#f3e3b0"), (1, "#8aa64b")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 620, 1600, 900], fill="#7aa64b")
    d.line([(950, 0), (1100, 160), (1500, 220)], fill="#5a3a20", width=26)            # rama
    for i in range(500):                                                                 # racimo de abejas
        rng = random.Random(i); a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 1) ** 0.5
        x = 1180 + 90 * r * math.cos(a); y = 300 + 150 * r * math.sin(a) * 1.0 + 40
        d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=(212, 160, 23, 255)); d.line([(x - 2, y - 4), (x - 2, y + 4)], fill=(40, 30, 10, 255), width=2)
    for hx in (180, 330): d.rectangle([hx, 520, hx + 110, 640], fill="#f2d17a"); d.rectangle([hx - 6, 510, hx + 116, 524], fill="#b98a3a")
    person(d, 760, 860, 1.05, "abuela", hair="#cfcfcf", shirt="#f4f1ea", skirt="#2c4a70")
    d.rectangle([690, 420, 830, 436], fill="#e8e2c8"); d.polygon([(700, 436), (820, 436), (835, 560), (685, 560)], fill=(240, 240, 230, 150))   # velo
    person(d, 470, 860, 0.85, "nina")
    return paper(im, 8, 71)

def queen_card(t):
    im = dark_bg(); d = ImageDraw.Draw(im, "RGBA")
    cx, cy = 640, 300
    d.polygon([(cx - 140, cy + 60), (cx - 160, cy - 80), (cx - 80, cy), (cx, cy - 110), (cx + 80, cy), (cx + 160, cy - 80), (cx + 140, cy + 60)], fill=AMBER + (255,))
    d.rectangle([cx - 140, cy + 60, cx + 140, cy + 100], fill=(220, 150, 0))
    stamp(im, t, "NO", cx, cy, t0=0.6, size=80)
    return im

class Swarm:
    def __init__(self):
        rng = np.random.default_rng(4)
        self.n = 260; self.base = rng.normal(0, 1, (self.n, 2)) * [70, 50] + [640, 330]
        self.ph = rng.uniform(0, 6.28, self.n)
        self.sites = [(180, 140), (1120, 160), (200, 560), (1100, 560), (640, 620)]
        self.best = 1
    def frame(self, t, mode):
        im = dark_bg((16, 14, 8)); d = ImageDraw.Draw(im, "RGBA")
        for i, (x, y) in enumerate(self.sites):
            good = i == self.best
            d.rounded_rectangle([x - 46, y - 34, x + 46, y + 34], radius=12, outline=(AMBER if good else (120, 110, 90)) + (255,), width=4)
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(60, 40, 10, 255))
        pos = self.base + np.stack([np.sin(t * 2 + self.ph), np.cos(t * 1.7 + self.ph)], 1) * 6
        if mode == "takeoff":
            k = ease(t / 3.5); tgt = np.array(self.sites[self.best], float)
            pos = pos * (1 - k) + (tgt + (self.base - [640, 330]) * 0.35) * k
        for x, y in pos: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=AMBER + (230,))
        if mode in ("scouts", "dance", "butt"):
            for j, s in enumerate(self.sites):
                u = ((t * 0.35 + j * 0.21) % 1); u = math.sin(math.pi * u)
                x = lerp(640, s[0], u); y = lerp(330, s[1], u)
                d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 230, 120, 255))
        if mode in ("dance", "butt"):
            for j, (amp, col) in enumerate(((1.0, AMBER), (0.45, (170, 150, 110)))):
                cx = 560 + j * 160; cy = 330
                pts = [(cx + 34 * amp * math.sin(t * 9 + k * 0.6), cy - 40 + k * 8) for k in range(11)]
                d.line(pts, fill=col + (255,), width=5)
        if mode == "butt":
            x, y = 720 + 10 * math.sin(t * 14), 330
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 255, 255, 255))
            if int(t * 4) % 2 == 0: d.ellipse([x - 28, y - 28, x + 28, y + 28], outline=RED + (255,), width=4)
        return im

def candle_book():
    im = Image.new("RGB", (1600, 900), (20, 14, 10)); d = ImageDraw.Draw(im, "RGBA")
    for r, a in ((420, 25), (260, 45), (140, 70)): d.ellipse([1150 - r, 330 - r, 1150 + r, 330 + r], fill=(255, 190, 90, a))
    d.rectangle([1130, 340, 1170, 520], fill="#efe6d0"); d.ellipse([1138, 290, 1162, 345], fill=(255, 200, 80, 255))
    d.rectangle([0, 600, 1600, 900], fill="#3a2414")
    d.polygon([(500, 640), (800, 610), (800, 840), (480, 860)], fill="#e9dcb8"); d.polygon([(800, 610), (1100, 640), (1120, 860), (800, 840)], fill="#efe3c4")
    person(d, 420, 900, 0.95, "nina"); person(d, 980, 900, 1.05, "abuela", hair="#cfcfcf", shirt="#f4f1ea", skirt="#2c4a70")
    return paper(im, 8, 81)

def parchment(t, words, t0s):
    im = Image.new("RGB", (W, H), (25, 18, 12)); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([160, 70, 1120, 650], radius=24, fill=(226, 205, 160, 255))
    d.text((220, 100), tr("REVELATION 18")[0], font=font(30, 900), fill=(110, 70, 30))
    if not ES: d.text((220, 140), "Apocalipsis 18", font=font(20, 500), fill=(130, 100, 60))
    f = font(46, 800); f2 = font(20, 500)
    for i, ((en, es), ts) in enumerate(zip(words, t0s)):
        k = ease((t - ts) / 0.35)
        if k <= 0: continue
        en, es = tr(en, es); es = es or ""
        x = 230 + (i % 2) * 440; y = 210 + (i // 2) * 105
        d.text((x, y), en, font=f, fill=(70, 45, 20, int(255 * k))); d.text((x, y + 54), es, font=f2, fill=(120, 90, 60, int(255 * k)))
    return paper(im, 6, 91)

def letter_table():
    im = Image.new("RGB", (1600, 900), (50, 34, 22)); d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, 900, 70): d.line([(0, y), (1600, y + 20)], fill=(70, 48, 30, 255), width=3)
    d.polygon([(400, 260), (900, 230), (930, 640), (380, 670)], fill="#efe6d0")
    for i in range(10): d.line([(450, 300 + i * 32), (860 - (i % 3) * 50, 290 + i * 32)], fill=(80, 70, 110), width=3)
    d.rectangle([1000, 300, 1300, 620], fill="#e8dcc0"); d.rectangle([1020, 320, 1280, 560], fill="#9aa8a8")    # foto vieja
    d.rectangle([1020, 480, 1280, 560], fill="#7a8a6a")
    silhouette(d, 1150, 560, 0.62, (60, 60, 70, 255)); d.rectangle([1118, 420, 1182, 500], fill=(90, 70, 50, 255))   # de espaldas con mochila
    return paper(im, 8, 101)

def car_scene(t, lights):
    im = rp.vgrad(1280, 720, [(0, "#9ab8d0"), (0.55, "#e8d8b8"), (0.56, "#5a5a5a"), (1, "#3a3a3a")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    for x in range(-200, 1400, 160): d.rectangle([x + (t * 40) % 160, 560, x + 80 + (t * 40) % 160, 572], fill=(230, 230, 200, 255))
    for i, bx in enumerate(range(-100, 1400, 230)):
        d.rectangle([bx, 220 + (i % 3) * 30, bx + 180, 400], fill=(170 - i * 4, 175 - i * 4, 185 - i * 4, 255))
    cx = 640
    d.rounded_rectangle([cx - 300, 440, cx + 300, 560], radius=30, fill=(40, 40, 48, 255))
    d.polygon([(cx - 190, 440), (cx - 120, 360), (cx + 150, 360), (cx + 220, 440)], fill=(40, 40, 48, 255))
    d.polygon([(cx - 170, 438), (cx - 112, 372), (cx + 10, 372), (cx + 10, 438)], fill=(150, 170, 190, 255)); d.polygon([(cx + 24, 438), (cx + 24, 372), (cx + 142, 372), (cx + 200, 438)], fill=(150, 170, 190, 255))
    silhouette(d, cx - 60, 445, 0.25, (20, 20, 26, 255)); silhouette(d, cx + 90, 445, 0.25, (20, 20, 26, 255))
    for wx in (cx - 190, cx + 190): d.ellipse([wx - 50, 510, wx + 50, 610], fill=(15, 15, 15, 255)); d.ellipse([wx - 20, 540, wx + 20, 580], fill=(120, 120, 120, 255))
    if lights:
        on = int(t * 5) % 2 == 0
        ov = Image.new("RGBA", (W, H), ((40, 80, 255, 70) if on else (255, 40, 40, 50))); comp(im, ov)
    return paper(im, 6, 111)

def grown_tomasa():
    w = rp.WORLD_AGED.copy(); rp.draw_stakes(w, 999, aged=True, pop=False)
    d = ImageDraw.Draw(w, "RGBA")
    person(d, 1250, 1330, 1.25, "abuela", hair="#1d1d1d", shirt="#f2c230", skirt="#3d6fb0")    # Tomasa ya grande (silueta adulta)
    return w

def last_stake(t):
    im = rp.vgrad(1280, 720, [(0, "#f9d9a0"), (0.6, "#f6b26b"), (0.61, "#7aa64b"), (1, "#5a8a3a")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    up = ease((t - 1.0) / 1.5) * 120
    d.rectangle([700, 330 - up, 722, 560 - up], fill="#aa8255"); d.rectangle([700, 330 - up, 722, 400 - up], fill="#d62828")
    person(d, 560, 690, 1.0, "abuela", hair="#1d1d1d", shirt="#f2c230", skirt="#3d6fb0")
    honey = once("honey", lambda: Image.open(os.path.join(HERE, "..", "assets", "honey_rgba.png")).convert("RGBA"))
    k = ease((t - 2.2) / 2.0)
    if k > 0:
        hs = honey.resize((int(honey.width * 0.12), int(honey.height * 0.12)))
        x = lerp(1300, 640, k); y = lerp(80, 250, k) + 8 * math.sin(t * 6)
        im.paste(hs, (int(x), int(y)), hs)
    return paper(im, 6, 121)

def honeycomb(t):
    im = Image.new("RGB", (W, H), (30, 20, 5)); d = ImageDraw.Draw(im, "RGBA")
    r = 46; rot = t * 0.02
    for row in range(-1, 12):
        for colm in range(-1, 18):
            x = colm * r * 1.75 + (row % 2) * r * 0.875; y = row * r * 1.52
            g = 0.55 + 0.45 * math.sin(x * 0.01 + y * 0.013 + t * 0.8)
            pts = [(x + r * math.cos(a + rot), y + r * math.sin(a + rot)) for a in np.linspace(0, 2 * math.pi, 7)[:-1] + math.pi / 6]
            d.polygon(pts, fill=(int(230 * g), int(160 * g), int(20 * g), 255), outline=(120, 80, 10, 255))
    return im

# --- clips de video ya generados (T1 cumbres, T6 velo)
def load_clip(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    fps = float(eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()))
    return fr, fps
def clip_frame(name, path, ts):
    fr, fps = once(name, lambda: load_clip(path))
    i = int(max(0, min(len(fr) - 1, ts * fps)))
    return Image.fromarray(fr[i]).convert("RGBA")
T1 = os.path.join(HERE, "..", "generados", "t1_cumbres_v2.mp4")
T6 = os.path.join(HERE, "..", "generados", "t6_quitar_el_velo.mp4")

def lower(im, t, en, es, t0=0.0):
    k = ease((t - t0) / 0.3)
    if k <= 0: return
    en, es = tr(en, es); es = es or ""
    ov, d = layer(im); f = font(28, 800); f2 = font(20, 500)
    w = max(d.textlength(en, font=f), d.textlength(es, font=f2)) + 60
    x = 50 - (1 - k) * 40; y0 = 40
    d.rectangle([x, y0, x + w, y0 + 78], fill=NAVY + (int(235 * k),)); d.rectangle([x, y0, x + 8, y0 + 78], fill=AMBER + (int(255 * k),))
    d.text((x + 28, y0 + 10), en, font=f, fill=(255, 255, 255, int(255 * k))); d.text((x + 28, y0 + 46), es, font=f2, fill=(255, 210, 120, int(255 * k)))
    comp(im, ov)

# ---------------------------------------------------------------- Carlos presentador
def carlos_big(t, chips=()):
    im = once("cbg", lambda: Image.blend(rp.WORLD.resize((W, int(W * WH_ratio))).crop((0, 80, W, 80 + H)).convert("RGB").filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", (W, H), BG), 0.75).convert("RGBA")).copy()
    if ES:
        hf = rp.honey_frame(t, 440); im.alpha_composite(hf, (W // 2 - hf.width // 2, 40 + int(8 * math.sin(t * 2.3))))
    else:
        bob = int(3 * math.sin(t * 2.1)); bf = rp.bust_frame(t, 420); im.alpha_composite(bf, (W // 2 - bf.width // 2, 60 + bob))
    ov, d = layer(im)
    for i, (en, es, ts) in enumerate(chips):
        k = ease((t - ts) / 0.3)
        if k <= 0: continue
        en, es = tr(en, es); es = es or ""
        f = font(26, 800); tw = max(d.textlength(en, font=f), d.textlength(es, font=font(18, 500)))
        x = [150, 1130 - tw][i % 2]; y = 200 + (i // 2) * 120
        d.rounded_rectangle([x - 18, y - 10, x + tw + 18, y + 64], radius=12, fill=NAVY + (int(230 * k),), outline=AMBER + (int(255 * k),), width=3)
        d.text((x, y), en, font=f, fill=(255, 255, 255, int(255 * k))); d.text((x, y + 34), es, font=font(18, 500), fill=(255, 210, 120, int(255 * k)))
    comp(im, ov); return im
WH_ratio = rp.WH / rp.WW

# ---------------------------------------------------------------- guion visual por capítulo
# Cada escena: (línea en que empieza, función(t_local, dur, ctx) -> RGBA, estilo) ; estilo "fab" muestra a Carlos chico
def L(cap, i): return TT[cap]["lineas"][i][0]

def S_world(z0, z1, c0, c1, aged=False, nightv=False):
    def f(t, dur, ctx):
        if nightv: base = once("nv", night_village)
        elif aged: base = once("aged", lambda: (lambda w: (rp.draw_stakes(w, 999, aged=True, pop=False), w)[1])(rp.WORLD_AGED.copy()))
        else: base = once("wst", lambda: (lambda w: (rp.draw_stakes(w, 999), w)[1])(rp.WORLD.copy()))
        return kb(base, t, dur, z0, z1, c0, c1)
    return f
def S_img(name, fn, z0, z1, c0=(0.5, 0.5), c1=(0.5, 0.5)):
    return lambda t, dur, ctx: kb(once(name, fn), t, dur, z0, z1, c0, c1)

def chapter_card(cap):
    def f(t, dur, ctx):
        im = dark_bg(); d = ImageDraw.Draw(im, "RGBA"); a, b, c = CAP_TITLES[cap]
        if ES: a, b, c = a.replace("CHAPTER", "CAPÍTULO").replace("EPILOGUE", "EPÍLOGO"), c.upper(), ""
        k = ease(t / 0.5) * (1 - ease((t - dur + 0.4) / 0.4))
        ctext(d, 260, a, font(26, 700), AMBER + (int(255 * k),))
        ctext(d, 300, b, font(58, 900), (255, 255, 255, int(255 * k)))
        ctext(d, 378, c, font(26, 500), (190, 190, 190, int(255 * k)))
        d.line([(560, 430), (720, 430)], fill=AMBER + (int(255 * k),), width=3)
        return im
    return f

def build_scenes(cap):
    lt = TT[cap]["lineas"]; S = [(0.0, chapter_card(cap), "card")]
    a = lambda i: lt[i][0] - 0.15
    if cap == "c1":
        S += [(a(0), S_img("hall", hall, 1.0, 1.25, (0.5, 0.55), (0.62, 0.6)), "fab"),
              (a(3), S_img("hall", hall, 1.3, 1.5, (0.5, 0.45), (0.5, 0.42)), "fab"),
              (a(4), lambda t, d_, c: (lambda im: (stamp(im, t, "SIGNED", 640, 360, t0=1.2), im)[1])(scroll_img(min(1, t / 1.2))), "fab"),
              (a(5), lambda t, d_, c: (lambda im: (card(im, t, "50 + 50", "cincuenta + cincuenta años", y=230, col=AMBER, size=110), im)[1])(night(scroll_img(1), 0.7)), "fab"),
              (a(6), lambda t, d_, c: (lambda im: (card(im, t, "100 YEARS\nONE NIGHT", "Cien años. Una noche.", y=200, col=AMBER, size=96), im)[1])(night(scroll_img(1), 0.78)), "fab"),
              (a(7), S_world(1.0, 1.3, (0.5, 0.55), (0.45, 0.62)), "fab"),
              (a(8), lambda t, d_, c: carlos_big(t), "carlos"),
              (a(9), lambda t, d_, c: (lambda im: (lower(im, t, "LAW 840 · 2013", "Ley 840 · Nicaragua", 0.3), im)[1])(nica_map(min(1, t / 6))), "real"),
              (a(10), lambda t, d_, c: (lambda im: (card(im, t, "50 + 50 YEARS", "Cincuenta años, prorrogables por otros cincuenta", y=40, col=AMBER, size=60), im)[1])(nica_map(1)), "real"),
              (a(11), lambda t, d_, c: (lambda im: (card(im, t, "EXPROPRIATION", "Expropiación en la ruta", y=40, col=RED, size=60), im)[1])(nica_map(1, dots=int(min(60, t * 18)))), "real"),
              (a(12), lambda t, d_, c: marchers(t), "real"),
              (a(14), lambda t, d_, c: (lambda im: (stamp(im, t, "NEVER BUILT", 660, 330, t0=1.0, size=64), im)[1])(nica_map(1, dots=60)), "real"),
              (a(15), lambda t, d_, c: carlos_big(t, [("THE DANGER", "El peligro", 3.2)]), "carlos"),
              (a(17), lambda t, d_, c: (lambda im: (card(im, t, "100 YEARS\nIN ONE NIGHT", "Cien años en una noche", y=220, col=AMBER, size=92), im)[1])(dark_bg()), "card")]
    elif cap == "c2":
        S += [(a(0), S_img("road", road_dusk, 1.0, 1.3, (0.45, 0.6), (0.7, 0.5)), "fab"),
              (a(1), S_img("banq", banquet, 1.0, 1.35, (0.5, 0.5), (0.5, 0.55)), "fab"),
              (a(2), S_img("mule", mule_road, 1.05, 1.3, (0.4, 0.55), (0.45, 0.5)), "fab"),
              (a(4), S_img("mule", mule_road, 1.4, 1.6, (0.5, 0.45), (0.5, 0.42)), "fab"),
              (a(5), lambda t, d_, c: (lambda im: (lower(im, t, "G20 · ~85% OF WORLD GDP", "Veinte economías, la mayor parte de la riqueza mundial", 0.4), im)[1])(clip_frame("t1", T1, 0.5 + t * 0.5)), "real"),
              (a(6), lambda t, d_, c: (lambda im: (lower(im, t, "JOHANNESBURG · NOV 2025", "Johannesburgo · nov. 2025", 0.2), im)[1])(clip_frame("t1", T1, 6.6 + t * 0.45)), "real"),
              (a(7), lambda t, d_, c: (lambda im: (stamp(im, t, "BOYCOTT", 640, 300, t0=0.9), im)[1])(clip_frame("t1", T1, 6.6 + (L(cap, 7) - L(cap, 6)) * 0.45 + t * 0.3)), "real"),
              (a(8), lambda t, d_, c: (lambda im: (lower(im, t, "DORAL, FLORIDA · DEC 2026", "Doral, Florida · dic. 2026", 0.3), im)[1])(clip_frame("t1", T1, 18.6 + t * 0.45)), "real"),
              (a(9), lambda t, d_, c: (lambda im: (stamp(im, t, "LEFT OUT", 640, 300, t0=1.0), im)[1])(clip_frame("t1", T1, 21.5 + t * 0.3)), "real"),
              (a(10), lambda t, d_, c: S_img("mule", mule_road, 1.5, 1.6, (0.5, 0.45), (0.5, 0.45))(t, d_, c), "fab"),
              (a(11), lambda t, d_, c: (lambda im: (card(im, t, "LEGAL FORCE: 0", "Fuerza legal: cero", y=270, col=RED, size=96), im)[1])(dark_bg()), "card"),
              (a(12), lambda t, d_, c: promises(t), "real"),
              (a(13), lambda t, d_, c: night(kb(once("banq", banquet), t, d_, 1.3, 1.6, (0.5, 0.5), (0.5, 0.45)), min(0.7, t * 0.08)), "fab"),
              (a(15), S_world(1.2, 1.0, (0.5, 0.5), (0.5, 0.5), nightv=True), "fab")]
    elif cap == "c3":
        S += [(a(0), S_world(1.0, 1.3, (0.5, 0.5), (0.65, 0.6), nightv=True), "fab"),
              (a(1), S_world(2.1, 2.3, (0.7, 0.62), (0.7, 0.6), nightv=True), "fab"),
              (a(2), lambda t, d_, c: mill(max(0, 1.2 - t) * 1.2 + 0.4), "fab"),
              (a(3), lambda t, d_, c: ledger(min(1, t / 2.5)), "fab"),
              (a(4), S_world(1.0, 1.15, (0.5, 0.55), (0.5, 0.5), nightv=True), "fab"),
              (a(6), lambda t, d_, c: two_villages(min(1, t / 3)), "fab"),
              (a(7), lambda t, d_, c: carlos_big(t), "carlos"),
              (a(8), lambda t, d_, c: (lambda im: (lower(im, t, "ESTONIA · 2007", "Ciberataque contra un país", 0.2), im)[1])(screens(t, (2.5, 4.5, 6.5))), "real"),
              (a(9), lambda t, d_, c: (lambda im: (card(im, t, "NOT ONE METER LOST", "Sin perder un metro de territorio", y=280, col=(255, 255, 255), size=70), im)[1])(screens(99, (0, 0, 0))), "real"),
              (a(10), lambda t, d_, c: (lambda im: (lower(im, t, "DATA EMBASSY · 2017", "Embajada de datos · 2017", 2.0), im)[1])(arc_map(min(1, t / 3))), "real"),
              (a(11), lambda t, d_, c: data_abroad(t), "real"),
              (a(13), lambda t, d_, c: locks(t, (99, 99, 99, 99)), "real"),
              (a(14), lambda t, d_, c: locks(t, (0.1, 1.0, 1.9, 2.8)), "real"),
              (a(15), lambda t, d_, c: kb(PORCH, t, d_, 1.0, 1.15, (0.45, 0.5), (0.5, 0.5)), "fab")]
    elif cap == "c4":
        S += [(a(0), S_img("api", apiary, 1.0, 1.25, (0.5, 0.55), (0.65, 0.4)), "fab"),
              (a(2), S_img("api", apiary, 1.4, 1.5, (0.4, 0.6), (0.45, 0.6)), "fab"),
              (a(4), lambda t, d_, c: queen_card(t), "card"),
              (a(5), lambda t, d_, c: (lambda im: (lower(im, t, "THOMAS SEELEY", "Biólogo · Universidad de Cornell", 0.5), im)[1])(SW.frame(t, "rest")), "real"),
              (a(6), lambda t, d_, c: SW.frame(t, "scouts"), "real"),
              (a(7), lambda t, d_, c: SW.frame(t, "dance"), "real"),
              (a(9), lambda t, d_, c: SW.frame(t, "dance"), "real"),
              (a(10), lambda t, d_, c: (lambda im: (lower(im, t, "STOP SIGNAL", "Señal de alto · Science, 2012", 1.0), im)[1])(SW.frame(t, "butt")), "real"),
              (a(11), lambda t, d_, c: SW.frame(t, "dance"), "real"),
              (a(12), lambda t, d_, c: SW.frame(t, "takeoff"), "real"),
              (a(14), lambda t, d_, c: rules(t), "fab")]
    elif cap == "c5":
        words = [("GOLD", "oro"), ("SILVER", "plata"), ("SILK", "seda"), ("SPICES", "especias"), ("WHEAT", "trigo")]
        t5 = TT[cap]["lineas"][4]; ts = [0.6 + k * (t5[1] - t5[0] - 0.8) / 5 for k in range(5)]
        S += [(a(0), S_img("cb", candle_book, 1.0, 1.3, (0.5, 0.6), (0.5, 0.65)), "fab"),
              (a(2), lambda t, d_, c: parchment(t, words, [99] * 5), "real"),
              (a(4), lambda t, d_, c: parchment(t, words, ts), "real"),
              (a(5), lambda t, d_, c: night(parchment(99, words, [0] * 5), min(0.9, t * 0.5)), "real"),
              (a(6), lambda t, d_, c: (lambda im: (card(im, t, "\u201c…and bodies,\nand souls of men.\u201d", "«…y cuerpos y almas de hombres.» — Ap 18:13", y=230, col=(255, 255, 255), size=62, delay=0.2), im)[1])(Image.new("RGBA", (W, H), (0, 0, 0, 255))), "card"),
              (a(7), lambda t, d_, c: night(parchment(99, words, [0] * 5), 0.5), "real"),
              (a(9), lambda t, d_, c: clip_frame("t6", T6, t * 0.9), "real")]
    elif cap == "c6":
        S += [(a(0), S_img("lt", letter_table, 1.0, 1.3, (0.5, 0.5), (0.55, 0.45)), "fab"),
              (a(2), S_img("lt", letter_table, 1.5, 1.7, (0.72, 0.5), (0.72, 0.5)), "fab"),
              (a(3), S_img("lt", letter_table, 1.6, 1.8, (0.42, 0.5), (0.4, 0.5)), "fab"),
              (a(4), lambda t, d_, c: (lambda im: (card(im, t, "MIAMI", "Esto pasó hace poco", y=220, col=AMBER, size=110), card(im, t, "Names protected at their community's request", "Nombres protegidos a petición de su comunidad", y=420, col=(220, 220, 220), size=30, delay=0.6), im)[2])(dark_bg()), "card"),
              (a(5), lambda t, d_, c: car_scene(t, False), "real"),
              (a(7), lambda t, d_, c: (lambda im: (check_items(im, t), im)[1])(car_scene(t, False)), "real"),
              (a(8), lambda t, d_, c: car_scene(t, True), "real"),
              (a(9), lambda t, d_, c: night(car_scene(99, False), 0.6), "real"),
              (a(11), lambda t, d_, c: night(kb(once("wst2", lambda: rp.WORLD.copy()), t, d_, 1.2, 1.0, (0.65, 0.4), (0.65, 0.4)), max(0, 0.6 - t * 0.15)), "fab")]
    elif cap == "c7":
        S += [(a(0), S_world(1.0, 1.25, (0.5, 0.5), (0.55, 0.6), aged=True), "fab"),
              (a(2), S_img("lt", letter_table, 1.3, 1.4, (0.4, 0.5), (0.4, 0.5)), "fab"),
              (a(3), S_world(1.8, 2.2, (0.4, 0.8), (0.42, 0.82), aged=True), "fab"),
              (a(5), S_img("gt", grown_tomasa, 1.3, 1.6, (0.5, 0.75), (0.49, 0.8)), "fab"),
              (a(8), lambda t, d_, c: carlos_big(t), "carlos"),
              (a(9), lambda t, d_, c: carlos_big(t, [("WHOEVER IS IN THE ROOM", "El que está en la sala", 0.2)]), "carlos"),
              (a(10), lambda t, d_, c: carlos_big(t, [("DAVOS", "Davos", 0.2), ("G20", "El banquete de los veinte", 1.0), ("THE COUNCIL", "El Consejo", 2.2)]), "carlos"),
              (a(11), lambda t, d_, c: carlos_big(t), "carlos"),
              (a(12), lambda t, d_, c: carlos_big(t, [("SHOW", "Mostrar", 3.0), ("VERIFY", "Verificar", 3.8), ("DECIDE TOGETHER", "Decidir juntos", 4.6)]), "carlos"),
              (a(13), lambda t, d_, c: last_stake(t), "fab"),
              (a(14), lambda t, d_, c: endcard(t), "card")]
    return S

def marchers(t):
    im = rp.vgrad(1280, 720, [(0, "#2b3040"), (1, "#4a4a40")]).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 520, 1280, 720], fill="#6a5a40")
    off = (t * 60) % 120
    for i in range(14):
        x = -100 + i * 110 + off; s = 0.55 + (i % 3) * 0.04
        silhouette(d, x, 640 + (i % 2) * 20, s, (25, 25, 30, 255))
        if i % 3 == 0:
            d.rectangle([x + 24, 330, x + 30, 470], fill=(80, 60, 40, 255)); d.rectangle([x + 30, 330, x + 120, 390], fill=(36, 80, 160, 255)); d.rectangle([x + 30, 350, x + 120, 370], fill=(240, 240, 240, 255))
    lower(im, t, "THOUSANDS OF FARMERS", "Miles de campesinos marcharon durante años", 0.3)
    return paper(im, 6, 131)

def promises(t):
    im = dark_bg(); d = ImageDraw.Draw(im, "RGBA")
    for i in range(10):
        x = 170 + i * 98; kept = i % 5 not in (1, 3, 4) or i < 2
        k = ease((t - 0.2 - i * 0.18) / 0.3)
        d.rectangle([x, 260, x + 70, 360], fill=((240, 240, 230) if kept else (90, 90, 95)) + (int(255 * k),))
        for j in range(4): d.line([(x + 10, 280 + j * 18), (x + 60, 280 + j * 18)], fill=(150, 150, 150, int(255 * k)), width=3)
        if not kept and t > 2.4 + i * 0.1: d.line([(x - 6, 250), (x + 76, 370)], fill=RED + (255,), width=6)
    card(im, t, "PROMISES", "Promesas firmadas… y no cumplidas", y=120, col=(255, 255, 255), size=52)
    return im

def check_items(im, t):
    ov, d = layer(im)
    for i, (en, es) in enumerate((("LICENSE", "Licencia"), ("INSURANCE", "Seguro"), ("EVERYTHING IN ORDER", "Todo en regla"))):
        k = ease((t - 0.8 - i * 0.9) / 0.3)
        if k <= 0: continue
        en, es = tr(en, es); es = es or ""
        y = 70 + i * 66
        d.rounded_rectangle([70, y, 470, y + 54], radius=10, fill=(20, 60, 30, int(220 * k)))
        d.text((88, y + 4), "\u2713", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40), fill=(120, 230, 140, int(255 * k)))
        d.text((140, y + 6), en, font=font(24, 800), fill=(255, 255, 255, int(255 * k))); d.text((140, y + 32), es, font=font(15, 500), fill=(200, 230, 200, int(255 * k)))
    comp(im, ov)

def rules(t):
    im = kb(once("api", apiary), 99, 1, 1.0, 1.0, (0.5, 0.5), (0.5, 0.5)); im = night(im, 0.6); ov, d = layer(im)
    for i, (en, es) in enumerate((("INFORMATION IN THE OPEN", "Información a la vista"), ("NO ONE INSISTS FOREVER", "Nadie impone por cansancio"), ("A CLEAR THRESHOLD", "Umbral claro para decidir"))):
        k = ease((t - 0.3 - i * 0.7) / 0.3)
        if k <= 0: continue
        en, es = tr(en, es); es = es or ""
        y = 130 + i * 110
        d.rounded_rectangle([300, y, 980, y + 86], radius=14, fill=NAVY + (int(230 * k),), outline=AMBER + (255,), width=3)
        ctext(d, y + (24 if ES else 10), en, font(32, 900), (255, 255, 255, int(255 * k)))
        if es: ctext(d, y + 52, es, font(20, 500), (255, 210, 120, int(255 * k)))
    comp(im, ov); return im

def endcard(t):
    im = honeycomb(t).convert("RGBA"); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * ease(t / 1.0)))))
    ov, d = layer(im)
    card(im, t, "THE HIVE IS ALREADY MOVING", "La colmena ya está en marcha.", y=200, col=(255, 255, 255), size=52, delay=0.2)
    card(im, t, "DO YOU DARE TO JOIN THE SWARM?", "¿Te atrevés a formar parte del enjambre?", y=330, col=AMBER, size=48, delay=(1.2 if ES else 2.0))
    k = ease((t - 4.0) / 0.5)
    if k > 0: ctext(d, 600 if ES else 560, "LA COLMENA OPENCIVIC", font(30, 900), (255, 255, 255, int(255 * k)))
    comp(im, ov); return im

SW = Swarm()

# ---------------------------------------------------------------- subtítulos y render
FSUB = font(34, 700)
def subtitle(im, t, cap):
    lt = TT[cap]["lineas"]; subs = [es for en, es in CAPS[cap]]   # en ES: el texto que dice el narrador
    idx = next((i for i, (a, b) in enumerate(lt) if a - 0.05 <= t <= b + 0.3), None)
    if idx is None: return
    d = ImageDraw.Draw(im); lines = rp.wrap(d, subs[idx], FSUB, 1000)
    y = H - 36 - len(lines) * 44
    for ln in lines:
        tw = d.textlength(ln, font=FSUB)
        d.text(((W - tw) / 2, y), ln, font=FSUB, fill=(255, 255, 255), stroke_width=4, stroke_fill=(10, 10, 10)); y += 44

def voice_env(cap):
    v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"build/voz_{cap}.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32)
    win = SR // FPS; n = len(v) // win + 2
    e = np.array([np.sqrt(np.mean(v[i * win:(i + 1) * win] ** 2)) if (i + 1) * win <= len(v) else 0 for i in range(n)])
    return e / (np.percentile(e[e > 0], 95) + 1e-6)

def render(cap, stills=None):
    rp.env = voice_env(cap)
    dur = TT[cap]["dur"]; S = build_scenes(cap)
    starts = [s[0] for s in S] + [dur]
    def frame(t):
        j = max(i for i, s in enumerate(S) if s[0] <= t)
        t0, fn, style = S[j]; sd = starts[j + 1] - t0
        im = fn(t - t0, sd, None).convert("RGBA")
        if style in ("fab", "real") and not ES:
            bf = rp.bust_frame(t, 140); im.alpha_composite(bf, (24, H - bf.height - 150))
        if cap == "c7" and t > dur - 1.2: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * min(1, (t - dur + 1.2) / 1.0)))))
        if t < 0.3 and cap != "c1": pass
        subtitle(im, t, cap)
        return im.convert("RGB")
    if stills:
        for s in stills: frame(s).save(f"build/still_{cap}_{s}.jpg", quality=85)
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", f"build/sec_{cap}.mp4"], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("ok", cap)

if __name__ == "__main__":
    if sys.argv[1] == "still": render(sys.argv[2], [float(x) for x in sys.argv[3].split(",")])
    else: render(sys.argv[1])

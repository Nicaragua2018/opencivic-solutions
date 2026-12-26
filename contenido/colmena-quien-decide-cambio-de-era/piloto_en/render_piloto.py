"""Piloto «Las estacas rojas» (cold open): avatar de Carlos narrando en inglés, subtítulos en español.
Uso: python3 render_piloto.py [still t1,t2,...]   -> piloto_coldopen_video.mp4 (sin audio) o stills
"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, FPS, CAM_FPS = 1280, 720, 24, 12
# COLMENA_ES=1: versión con narrador profesional en español (sin el avatar de Carlos)
ES = os.environ.get("COLMENA_ES") == "1"
_HERE = os.path.dirname(os.path.abspath(__file__))
if ES:
    _TES = json.load(open(os.path.join(_HERE, "..", "largo_es", "build", "tiempos.json")))["c0"]
    DUR = _TES["dur"]; T = _TES["lineas"]
else:
    DUR = 64.0
    T = json.load(open(os.path.join(_HERE, "tiempos.json")))
FONT = "../scripts/fonts/Montserrat.ttf"
SR = 48000

def font(size, wght=700):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f

SUBS = [
 "Una mañana, en un pueblo a la orilla de un lago, la gente despertó y encontró estacas rojas clavadas en sus milpas.",
 "En los patios.", "Junto al pozo.", "Una incluso frente a la escuela.",
 "Nadie las vio llegar.", "Nadie sabía qué significaban.",
 "Tomasa, de diez años, arrancó una y se la llevó a su abuela.",
 "—Abuela, ¿quién puso esto?",
 "Doña Chepa la miró un largo rato y le dijo algo que Tomasa no entendería hasta muchos años después:",
 "—Eso no importa, mija.", "Lo que importa es quién dejó que la pusieran.",
 "Soy Carlos, y soy de Nicaragua.", "Esta historia es inventada.",
 "Pero cada pieza tiene un caso real detrás.",
 "Y al final vas a entender por qué esas estacas siguen clavadas…",
 "…aunque lo que anunciaban nunca llegó.",
 "¿Quién decide el cambio de era?", "Vamos a averiguarlo.",
]

def lerp(a, b, k): return a + (b - a) * k
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def col(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# ---------------- mundo: pueblo junto al lago (2560x1440) ----------------
WW, WH = 2560, 1440
random.seed(7)

def vgrad(w, h, stops):
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, 1, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (ys >= p0) & (ys <= p1)
        k = np.clip((ys - p0) / max(1e-6, p1 - p0), 0, 1)
        c = np.array(col(c0)) * (1 - k) + np.array(col(c1)) * k
        out = np.where(m[..., None], c[:, None, :] if c.ndim == 2 else c, out)
    return Image.fromarray(np.repeat(out, w, 1).astype(np.uint8))

def paper(im, amt=10, seed=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (im.height // 4, im.width // 4)).astype(np.float32)
    n = np.array(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32) - 128
    a = np.array(im, np.float32) + n[..., None] * amt / 30
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def block_house(d, x, y, s, wall="#e9c99a", roof="#b5452e"):
    w, h = 170 * s, 110 * s
    d.rectangle([x - w/2, y - h, x + w/2, y], fill=wall)
    d.polygon([(x - w/2 - 18*s, y - h), (x, y - h - 70*s), (x + w/2 + 18*s, y - h)], fill=roof)
    d.rectangle([x - 18*s, y - 60*s, x + 18*s, y], fill="#7a4b2a")
    d.rectangle([x + 35*s, y - 75*s, x + 65*s, y - 45*s], fill="#4b6b8a")
    d.rectangle([x - w/2, y - 8*s, x + w/2, y], fill="#c9a77a")

def tree(d, x, y, s):
    d.rectangle([x - 8*s, y - 60*s, x + 8*s, y], fill="#6b4a2b")
    for dx, dy, r in [(0, -95, 55), (-38, -70, 40), (38, -70, 42), (0, -130, 38)]:
        d.ellipse([x + dx*s - r*s, y + dy*s - r*s, x + dx*s + r*s, y + dy*s + r*s], fill="#3f7d3a")
    d.ellipse([x - 20*s, y - 150*s, x + 10*s, y - 120*s], fill="#5a9a4c")

def build_world(aged=False):
    sky = vgrad(WW, 600, [(0, "#2b3a67"), (0.55, "#c76b5a"), (1, "#f6b26b")])
    im = Image.new("RGB", (WW, WH), "#000"); im.paste(sky, (0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    # sol
    for r, a in [(260, 30), (170, 50), (95, 255)]:
        d.ellipse([1700 - r, 585 - r, 1700 + r, 585 + r], fill=(255, 214, 140, a))
    # volcanes
    d.polygon([(1450, 610), (1900, 285), (1960, 285), (2400, 610)], fill=(92, 74, 110, 255))
    d.polygon([(1880, 300), (1900, 285), (1960, 285), (1985, 305), (1930, 330)], fill=(120, 100, 135, 255))
    d.polygon([(450, 610), (760, 430), (1080, 610)], fill=(110, 92, 125, 255))
    # lago
    lake = vgrad(WW, 200, [(0, "#e8a36a"), (0.4, "#7f8fb0"), (1, "#4f6f96")])
    im.paste(lake, (0, 600)); d = ImageDraw.Draw(im, "RGBA")
    for i in range(26):
        yy = 610 + i * 7; ww = 300 - i * 9
        d.rectangle([1700 - ww/2 + random.uniform(-20, 20), yy, 1700 + ww/2, yy + 2], fill=(255, 225, 160, 140))
    # orilla y campos
    d.polygon([(0, 800), (600, 780), (1300, 800), (2000, 785), (2560, 800), (2560, 1440), (0, 1440)], fill="#7aa64b")
    for y in range(820, 1440, 22):
        k = (y - 800) / 640
        d.line([(0, y), (WW, y + 30 * math.sin(y / 70))], fill=(90, 140, 60, 90), width=int(2 + 4 * k))
    # milpa (filas de maíz)
    for row in range(14):
        y = 1180 + row * 18
        for x in range(60 + (row % 2) * 30, 1250, 60):
            h = 30 + row * 2.5
            d.line([(x, y), (x + 4, y - h)], fill="#4f7f2e", width=4)
            d.line([(x + 2, y - h * .6), (x + 16, y - h * .8)], fill="#6fa040", width=3)
            d.line([(x + 2, y - h * .4), (x - 12, y - h * .6)], fill="#6fa040", width=3)
    # camino
    d.polygon([(1250, 1440), (1450, 1440), (1380, 1100), (1330, 860), (1300, 860), (1300, 1100)], fill="#c9a57a")
    # casas, pozo, escuela, árboles
    for x, y, s in [(560, 960, 1.0), (880, 905, 0.8), (2250, 990, 1.05), (2050, 900, 0.7), (300, 900, 0.7)]:
        block_house(d, x, y, s)
    tree(d, 420, 990, 1.1); tree(d, 1150, 930, 0.9); tree(d, 2420, 1000, 1.2); tree(d, 1550, 900, 0.8)
    # pozo
    d.ellipse([1060, 1080, 1220, 1130], fill="#8a8a8a"); d.rectangle([1060, 1030, 1220, 1105], fill="#9c9c9c")
    for i in range(5): d.line([(1060, 1045 + i * 14), (1220, 1045 + i * 14)], fill="#7a7a7a", width=2)
    d.ellipse([1060, 1010, 1220, 1055], fill="#5a5a5a"); d.ellipse([1075, 1018, 1205, 1048], fill="#22303f")
    d.rectangle([1068, 930, 1078, 1035], fill="#6b4a2b"); d.rectangle([1202, 930, 1212, 1035], fill="#6b4a2b")
    d.polygon([(1040, 935), (1140, 885), (1240, 935)], fill="#b5452e")
    # escuela
    d.rectangle([1640, 880, 1960, 1010], fill="#f1e3c2"); d.polygon([(1620, 880), (1800, 790), (1980, 880)], fill="#2f5f8a")
    d.rectangle([1775, 930, 1825, 1010], fill="#7a4b2a")
    for wx in (1675, 1725, 1860, 1910): d.rectangle([wx - 18, 905, wx + 18, 945], fill="#4b6b8a")
    d.rectangle([1790, 760, 1810, 800], fill="#6b4a2b"); d.ellipse([1785, 745, 1815, 770], fill="#d4a017")
    d.rectangle([1640, 1000, 1960, 1010], fill="#c9b48a")
    # neblina
    mist = Image.new("RGBA", (WW, WH), (0, 0, 0, 0)); md = ImageDraw.Draw(mist)
    for y, a in [(790, 70), (860, 40), (640, 35)]:
        md.rectangle([0, y, WW, y + 40], fill=(255, 240, 230, a))
    im = Image.alpha_composite(im.convert("RGBA"), mist.filter(ImageFilter.GaussianBlur(18))).convert("RGB")
    im = paper(im, 9, 3)
    if aged:
        g = im.convert("L").convert("RGB")
        im = Image.blend(im, g, 0.55)
        im = Image.blend(im, Image.new("RGB", im.size, (90, 110, 70)), 0.15)
    return im

def stake_sprite(scale, aged=False):
    w, h = int(16 * scale) + 2, int(110 * scale) + 4
    s = Image.new("RGBA", (w + 30, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    wood = (170, 130, 90) if not aged else (150, 140, 120)
    red = (214, 40, 40) if not aged else (160, 90, 80)
    d.rectangle([2, 4, w, h], fill=wood)
    d.polygon([(2, h), (w, h), ((2 + w) / 2, h + 8 * scale)], fill=wood)
    d.rectangle([2, 4, w, 4 + h * 0.38], fill=red)
    d.polygon([(w, 8), (w + 26 * scale, 14 * scale), (w, 22 * scale)], fill=(255, 120, 150) if not aged else (170, 140, 140))
    return s

# estacas: (x, y, tiempo de aparición)
STAKES = []
s1 = T[0]
STAKES += [(700, 1215, s1[0] + 4.6), (980, 1260, s1[0] + 4.9), (300, 1290, s1[0] + 5.2), (1180, 1330, s1[0] + 5.5)]
STAKES += [(650, 1000, T[1][0] + 0.2), (1250, 1110, T[2][0] + 0.2), (1720, 1040, T[3][0] + 0.6)]
# la ruta: una línea de estacas que cruza todo el pueblo (presagio del canal)
for i in range(34):
    x = 40 + i * 76; y = 845 + 40 * math.sin(i / 5) + (i % 3) * 6
    STAKES.append((x, y, T[4][0] + 0.15 + i * 0.09))
rng = random.Random(3)
for i in range(40):
    STAKES.append((rng.uniform(50, 2500), rng.uniform(1000, 1420), T[5][0] + rng.uniform(0, 1.3)))
STAKES.sort(key=lambda s: s[1])

def stake_scale(y): return 0.35 + (y - 800) / 640 * 1.25

_spr = {}
def draw_stakes(im, t, aged=False, pop=True):
    for x, y, ta in STAKES:
        if t < ta: continue
        sc = round(stake_scale(y), 2)
        k = min(1, (t - ta) / 0.18) if pop else 1
        key = (sc, aged)
        if key not in _spr: _spr[key] = stake_sprite(sc, aged)
        sp = _spr[key]
        drop = int((1 - k) * 60 * sc)
        im.alpha_composite(sp, (int(x - sp.width / 2 + 10), int(y - sp.height + 6 - drop)))

WORLD = None; WORLD_AGED = None
def world_at(t, aged=False):
    global WORLD, WORLD_AGED
    if aged:
        if WORLD_AGED is None: WORLD_AGED = build_world(True).convert("RGBA")
        base = WORLD_AGED.copy()
    else:
        if WORLD is None: WORLD = build_world().convert("RGBA")
        base = WORLD.copy()
    draw_stakes(base, t if not aged else 999, aged, pop=not aged)
    return base

def cam(world, cx, cy, z):
    cw, ch = WW / z, WW / z * H / W
    x0 = min(max(0, cx - cw / 2), WW - cw); y0 = min(max(0, cy - ch / 2), WH - ch)
    return world.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)

# ---------------- porche: Tomasa y Doña Chepa ----------------
def block_person(d, x, y, s, hair, shirt, skirt, kind):
    skin = "#e2b48a"
    d.rectangle([x - 42*s, y - 120*s, x - 6*s, y], fill=skirt if kind == "nina" else "#6a5a4a")
    d.rectangle([x + 6*s, y - 120*s, x + 42*s, y], fill=skirt if kind == "nina" else "#6a5a4a")
    if kind == "abuela":
        d.polygon([(x - 70*s, y - 20*s), (x + 70*s, y - 20*s), (x + 50*s, y - 150*s), (x - 50*s, y - 150*s)], fill=skirt)
    else:
        d.polygon([(x - 60*s, y - 90*s), (x + 60*s, y - 90*s), (x + 45*s, y - 160*s), (x - 45*s, y - 160*s)], fill=skirt)
    d.rectangle([x - 50*s, y - 250*s, x + 50*s, y - 140*s], fill=shirt)
    d.rectangle([x - 80*s, y - 245*s, x - 52*s, y - 150*s], fill=shirt); d.rectangle([x + 52*s, y - 245*s, x + 80*s, y - 150*s], fill=shirt)
    d.rectangle([x - 80*s, y - 150*s, x - 52*s, y - 125*s], fill=skin); d.rectangle([x + 52*s, y - 150*s, x + 80*s, y - 125*s], fill=skin)
    d.rounded_rectangle([x - 45*s, y - 345*s, x + 45*s, y - 255*s], radius=14*s, fill=skin)
    d.rectangle([x - 14*s, y - 258*s, x + 14*s, y - 248*s], fill=skin)
    if kind == "nina":
        d.rounded_rectangle([x - 50*s, y - 360*s, x + 50*s, y - 318*s], radius=16*s, fill=hair)
        d.rectangle([x - 52*s, y - 330*s, x - 40*s, y - 280*s], fill=hair); d.rectangle([x + 40*s, y - 330*s, x + 52*s, y - 280*s], fill=hair)
        for sx in (-1, 1):
            d.ellipse([x + sx*58*s - 10*s, y - 300*s, x + sx*58*s + 10*s, y - 270*s], fill=hair)
            d.ellipse([x + sx*60*s - 9*s, y - 272*s, x + sx*60*s + 9*s, y - 244*s], fill=hair)
            d.rectangle([x + sx*60*s - 7*s, y - 250*s, x + sx*60*s + 7*s, y - 242*s], fill="#d62828")
    else:
        d.rounded_rectangle([x - 50*s, y - 362*s, x + 50*s, y - 322*s], radius=18*s, fill=hair)
        d.ellipse([x - 26*s, y - 392*s, x + 26*s, y - 350*s], fill=hair)
        d.rectangle([x - 52*s, y - 335*s, x - 42*s, y - 300*s], fill=hair); d.rectangle([x + 42*s, y - 335*s, x + 52*s, y - 300*s], fill=hair)
        d.polygon([(x - 55*s, y - 250*s), (x + 55*s, y - 250*s), (x, y - 175*s)], fill="#8c2f39")  # rebozo
    ey = y - 305*s
    d.ellipse([x - 22*s, ey - 6*s, x - 10*s, ey + 6*s], fill="#1b1b1b"); d.ellipse([x + 10*s, ey - 6*s, x + 22*s, ey + 6*s], fill="#1b1b1b")
    d.arc([x - 16*s, y - 295*s, x + 16*s, y - 275*s], 20, 160, fill="#3a2a20", width=max(2, int(3*s)))

def build_porch():
    im = vgrad(W, H, [(0, "#f3c98b"), (1, "#d98f5c")]).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 470, W, H], fill="#9b6b43")
    for x in range(0, W, 90): d.line([(x, 470), (x - 60, H)], fill=(120, 80, 50, 120), width=3)
    d.rectangle([0, 0, W, 60], fill="#7a4b2a"); d.rectangle([120, 60, 150, 470], fill="#7a4b2a"); d.rectangle([1130, 60, 1160, 470], fill="#7a4b2a")
    # colmenas al fondo (Doña Chepa es apicultora)
    for i, hx in enumerate((900, 1010)):
        d.rectangle([hx, 360, hx + 90, 470], fill="#f2d17a"); d.rectangle([hx - 6, 350, hx + 96, 362], fill="#b98a3a")
        for k in range(3): d.line([(hx, 392 + k * 26), (hx + 90, 392 + k * 26)], fill="#c9a24a", width=3)
    # lago a lo lejos con estacas
    d.rectangle([180, 260, 860, 470], fill="#86a9c9"); d.rectangle([180, 380, 860, 470], fill="#7aa64b")
    for i in range(12):
        x = 200 + i * 56; d.rectangle([x, 395, x + 6, 425], fill="#aa8255"); d.rectangle([x, 395, x + 6, 405], fill="#d62828")
    block_person(d, 470, 650, 0.95, "#1d1d1d", "#f2c230", "#3d6fb0", "nina")
    block_person(d, 760, 660, 1.08, "#cfcfcf", "#f4f1ea", "#2c4a70", "abuela")
    # estaca en la mano de Tomasa
    d.rectangle([536, 330, 552, 520], fill="#aa8255"); d.rectangle([536, 330, 552, 395], fill="#d62828")
    d.polygon([(552, 336), (586, 344), (552, 356)], fill="#ff7896")
    return paper(im.convert("RGB"), 8, 5)

if ES: SUBS[11] = "Esto es La Colmena OpenCivic."
PORCH = None

# ---------------- Carlos: busto con boca animada ----------------
SRC = Image.open("assets/carlos_src.png").convert("RGB")
BUST = SRC.crop((96, 10, 466, 380))           # 370x370, cabeza y hombros
MOUTH_C = (278 - 96, 205 - 10)

voice = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", (os.path.join(_HERE, "..", "largo_es", "build", "voz_c0.wav") if ES else os.path.join(_HERE, "voz_retime.wav")), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32)
win = SR // FPS
env = np.array([np.sqrt(np.mean(voice[i*win:(i+1)*win] ** 2)) if (i+1)*win <= len(voice) else 0 for i in range(int(DUR * FPS) + 2)])
env = env / (np.percentile(env[env > 0], 95) + 1e-6)

def mouth_open(t):
    i = int(t * FPS); v = env[i] if i < len(env) else 0
    return 0 if v < 0.12 else min(1, (v - 0.12) / 0.6)

def bust_frame(t, size):
    b = BUST.copy(); d = ImageDraw.Draw(b)
    o = mouth_open(t)
    if o > 0.05:
        cx, cy = MOUTH_C
        d.rectangle([cx - 34, cy - 6, cx + 34, cy + 7], fill=(196, 150, 114))   # tapa la sonrisa
        hgt = 3 + 15 * o; wdt = 24 + 6 * o
        d.rounded_rectangle([cx - wdt, cy - 4, cx + wdt, cy - 4 + hgt], radius=int(min(wdt, hgt) / 2) + 1, fill=(55, 22, 22))
        if hgt > 8: d.rectangle([cx - wdt + 6, cy - 4, cx + wdt - 6, cy - 1], fill=(240, 236, 230))
    b = b.resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    out = Image.new("RGBA", (size + 16, size + 16), (0, 0, 0, 0)); od = ImageDraw.Draw(out)
    od.ellipse([0, 0, size + 15, size + 15], fill=(255, 184, 0, 255))
    out.paste(b, (8, 8), m)
    return out

# ---------------- texto ----------------
def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        tst = (cur + " " + w_).strip()
        if d.textlength(tst, font=f) <= maxw: cur = tst
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

FSUB = font(34, 700)
def subtitle(im, t):
    idx = next((i for i, (a, b) in enumerate(T) if a - 0.05 <= t <= b + 0.35), None)
    if idx is None: return
    d = ImageDraw.Draw(im)
    lines = wrap(d, SUBS[idx], FSUB, 980)
    y = H - 40 - len(lines) * 44
    for ln in lines:
        tw = d.textlength(ln, font=FSUB); x = (W - tw) / 2
        d.text((x, y), ln, font=FSUB, fill=(255, 255, 255), stroke_width=4, stroke_fill=(10, 10, 10))
        y += 44

def title_card(im, t, t0):
    k = ease((t - t0) / 0.4)
    ov = Image.new("RGBA", im.size, (12, 12, 12, int(215 * k))); im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    f1, f2 = font(64, 900), font(30, 500)
    for i, ln in enumerate(["¿QUIÉN DECIDE", "EL CAMBIO DE ERA?"] if ES else ["WHO DECIDES", "THE CHANGE OF AN ERA?"]):
        tw = d.textlength(ln, font=f1)
        d.text(((W - tw) / 2, 250 + i * 78 - (1 - k) * 20), ln, font=f1, fill=(255, 184, 0, int(255 * k)) if i else (255, 255, 255, int(255 * k)))
    ln = "Un cuento con casos reales" if ES else "¿Quién decide el cambio de era?"
    tw = d.textlength(ln, font=f2); d.text(((W - tw) / 2, 430), ln, font=f2, fill=(200, 200, 200, int(255 * k)))

# ---------------- guion visual ----------------
def shot(t):
    tc = math.floor(t * CAM_FPS) / CAM_FPS       # cámara a saltos de stop motion
    # 1: panorama al amanecer, se acerca a la milpa
    if t < T[1][0]:
        k = ease((tc - 0) / T[1][0])
        return cam(world_at(t), lerp(1500, 900, k), lerp(820, 1100, k), lerp(1.0, 1.55, k)), "fable"
    if t < T[2][0]: return cam(world_at(t), 640, 960, 2.4), "fable"          # patio
    if t < T[3][0]: return cam(world_at(t), 1170, 1040, 2.6), "fable"        # pozo
    if t < T[4][0]: return cam(world_at(t), 1790, 950, 2.2), "fable"         # escuela
    if t < T[6][0] - 0.2:                                                    # se abre: la ruta
        k = ease((tc - T[4][0]) / (T[6][0] - T[4][0]))
        return cam(world_at(t), lerp(1600, 1280, k), lerp(950, 860, k), lerp(1.7, 1.0, k)), "fable"
    if t < T[11][0] - 3.0:                                                   # porche
        global PORCH
        if PORCH is None: PORCH = build_porch().convert("RGBA")
        if t < T[8][0] - 0.2:   z, cx, cy = lerp(1.0, 1.18, ease((tc - T[6][0]) / 6)), 560, 380
        elif t < T[10][0]:      z, cx, cy = lerp(1.25, 1.45, ease((tc - T[8][0]) / 8)), 700, 360
        else:                   z, cx, cy = lerp(1.6, 1.8, ease((tc - T[10][0]) / 4)), 760, 330
        cw, ch = W / z, H / z
        x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch / 2), H - ch)
        return PORCH.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC), "fable"
    if t < T[11][0] - 0.1:                                                   # título
        return cam(world_at(99), 1280, 860, 1.0), "title"
    if t < T[14][0] - 0.1: return None, "carlos"
    if t < T[16][0] - 0.1:                                                   # años después: estacas viejas
        k = ease((tc - T[14][0]) / (T[16][0] - T[14][0]))
        return cam(world_at(0, aged=True), lerp(900, 1300, k), lerp(1150, 900, k), lerp(1.9, 1.3, k)), "aged"
    return None, "carlos"

HEX = None
def carlos_bg():
    global HEX
    if HEX is None:
        bg = cam(world_at(99), 1280, 860, 1.0).convert("RGB").filter(ImageFilter.GaussianBlur(10))
        bg = Image.blend(bg, Image.new("RGB", bg.size, (18, 18, 18)), 0.72)
        HEX = bg.convert("RGBA")
    return HEX.copy()

HONEY = None
def honey_frame(t, h):
    """Honey, la mascota de La Colmena, flotando (reemplaza al avatar de Carlos en la versión ES)."""
    global HONEY
    if HONEY is None: HONEY = Image.open(os.path.join(_HERE, "..", "assets", "honey_rgba.png")).convert("RGBA")
    hs = HONEY.resize((int(HONEY.width * h / HONEY.height), h), Image.LANCZOS)
    return hs.rotate(2.5 * math.sin(t * 1.7), resample=Image.BICUBIC, expand=True)

def frame(t):
    im, kind = shot(t)
    if kind == "carlos" and ES:
        im = carlos_bg()
        hf = honey_frame(t, 470); im.alpha_composite(hf, (W // 2 - hf.width // 2, 40 + int(8 * math.sin(t * 2.3))))
        d = ImageDraw.Draw(im); f = font(26, 800); f2 = font(20, 500)
        if T[11][0] - 0.1 <= t < T[11][0] + 4.5:
            d.rectangle([60, 470, 440, 550], fill=(44, 74, 112)); d.rectangle([60, 470, 68, 550], fill=(255, 184, 0))
            d.text((86, 480), "LA COLMENA OPENCIVIC", font=f, fill=(255, 255, 255)); d.text((86, 515), "Un cuento con casos reales", font=f2, fill=(255, 210, 120))
    elif kind == "carlos":
        im = carlos_bg()
        bob = int(3 * math.sin(t * 2.1))
        bf = bust_frame(t, 430); im.alpha_composite(bf, (W // 2 - bf.width // 2, 70 + bob))
        d = ImageDraw.Draw(im); f = font(26, 800); f2 = font(20, 500)
        if T[11][0] - 0.1 <= t < T[11][0] + 4.5:
            d.rectangle([60, 520, 420, 600], fill=(44, 74, 112)); d.rectangle([60, 520, 68, 600], fill=(255, 184, 0))
            d.text((86, 530), "CARLOS ROBLETO", font=f, fill=(255, 255, 255)); d.text((86, 565), "La Colmena OpenCivic", font=f2, fill=(255, 210, 120))
    else:
        im = im.convert("RGBA")
        if kind == "title": title_card(im, t, T[10][1] + 0.4)
        if kind in ("fable", "aged") and not ES:
            bf = bust_frame(t, 150); im.alpha_composite(bf, (26, H - bf.height - 150))
    # fundidos
    if t < 1.0: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * (1 - t / 1.0)))))
    if t > DUR - 1.5: im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * min(1, (t - DUR + 1.5) / 1.2)))))
    if kind != "title": subtitle(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        for s in sys.argv[2].split(","):
            frame(float(s)).save(("../largo_es/build/" if ES else "") + f"still_{s}.jpg", quality=88)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", ("../largo_es/build/video_piloto_es.mp4" if ES else "video_piloto.mp4")], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("ok")

#!/usr/bin/env python3
"""Primer corte de «¿Quién decide el cambio de era?» (La Colmena OpenCivic).

Uso:  python3 render_corte1.py <n_seccion 1..7>   -> build/sec_N.mp4 (solo video)
      python3 render_corte1.py timeline            -> imprime la línea de tiempo

Los tiempos de cada gráfico salen de las pausas de la narración (silencedetect).
"""
import os, sys, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, 'build')
W, H, FPS = 1280, 720, 24

AMBER = (255, 184, 0)
NAVY = (44, 74, 112)
BG = (18, 18, 18)
WHITE = (245, 245, 240)
GRAY = (170, 170, 165)
RED = (230, 90, 70)

# (archivo de narración, duración narración, pre, post)
SECTIONS = [
    ('01_gancho.mp3', 30.20, 1.0, 3.5),
    ('02_cumbres.mp3', 113.79, 0.6, 1.0),
    ('03_soberania.mp3', 81.08, 0.6, 1.0),
    ('04_enjambre.mp3', 77.01, 0.6, 1.0),
    ('05_embajadas.mp3', 117.89, 0.6, 1.0),
    ('06_velo.mp3', 97.31, 0.6, 0.6),
    ('07_cierre.mp3', 21.55, 0.3, 6.0),
]


def sec_len(i):
    _, d, pre, post = SECTIONS[i]
    return pre + d + post

# ---------------------------------------------------------------- utilidades

FONT = os.path.join(HERE, 'fonts', 'Montserrat.ttf')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SYMBOLS = {'✓', '✗', '→'}


@functools.lru_cache(maxsize=None)
def font(size, weight=800):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def fade(t, a, b=None, fi=0.45, fo=0.45):
    """opacidad 0..1: entra en a, sale en b."""
    if t < a:
        return 0.0
    v = ease((t - a) / fi)
    if b is not None:
        v = min(v, ease((b - t) / fo))
    return v


def wrap(text, f, maxw):
    lines = []
    for para in text.split('\n'):
        words, cur = para.split(' '), ''
        for w_ in words:
            test = (cur + ' ' + w_).strip()
            if f.getlength(test) <= maxw or not cur:
                cur = test
            else:
                lines.append(cur)
                cur = w_
        lines.append(cur)
    return lines


@functools.lru_cache(maxsize=512)
def text_layer(text, size, color=WHITE, weight=800, maxw=1100, align='left', shadow=True, spacing=1.18):
    f = font(size, weight) if text not in SYMBOLS else ImageFont.truetype(DEJAVU, size)
    lines = wrap(text, f, maxw)
    lh = int(size * spacing)
    widths = [int(f.getlength(l)) for l in lines]
    tw, th = max(widths) + 24, lh * len(lines) + int(size * 0.35) + 24
    img = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k, l in enumerate(lines):
        x = 12 + (0 if align == 'left' else (tw - 24 - widths[k]) // (2 if align == 'center' else 1))
        d.text((x, 12 + k * lh), l, font=f, fill=color + (255,))
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        a = img.getchannel('A').filter(ImageFilter.GaussianBlur(5))
        sh.putalpha(a.point(lambda v: int(v * 0.85)))
        sh.alpha_composite(img)
        img = sh
    return img


def with_alpha(layer, a):
    if a >= 0.999:
        return layer
    l = layer.copy()
    l.putalpha(l.getchannel('A').point(lambda v: int(v * a)))
    return l


def put(img, layer, x, y, a=1.0, anchor='lt', slide=14):
    if a <= 0.003:
        return
    lw, lh = layer.size
    if anchor[0] == 'm':
        x -= lw // 2
    elif anchor[0] == 'r':
        x -= lw
    if anchor[1] == 'm':
        y -= lh // 2
    elif anchor[1] == 'b':
        y -= lh
    y += int((1 - a) * slide)
    img.alpha_composite(with_alpha(layer, a), (int(x), int(y)))


def text(img, s, x, y, size=40, a=1.0, color=WHITE, weight=800, anchor='lt', maxw=1100, align='left'):
    put(img, text_layer(s, size, color, weight, maxw, align), x - 12, y - 12 if anchor[1] == 't' else y, a, anchor)


@functools.lru_cache(maxsize=128)
def card_layer(w, h, fill=(14, 14, 14, 205), r=18, border=None, bw=2):
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=border, width=bw if border else 0)
    return img


def card(img, x, y, w, h, a=1.0, fill=(14, 14, 14, 205), border=None):
    put(img, card_layer(w, h, fill, 18, border), x, y, a, slide=8)


def lower_third(img, t, t0, t1, title, sub=None):
    a = fade(t, t0, t1, 0.5, 0.5)
    if a <= 0:
        return
    off = int((1 - ease((t - t0) / 0.6)) * -60)
    f1 = font(34, 800)
    w = int(max(f1.getlength(title), font(22, 500).getlength(sub or '')) + 70)
    card(img, 48 + off, 560, w, 104 if sub else 70, a, fill=(10, 10, 10, 200))
    put(img, card_layer(8, 104 if sub else 70, AMBER + (255,), 3), 48 + off, 560, a, slide=0)
    text(img, title, 76 + off, 574, 34, a, AMBER)
    if sub:
        text(img, sub, 76 + off, 620, 22, a, WHITE, 500)


def bullet_list(img, t, items, x, y, size=30, gap=50, t_end=None, color=WHITE, mark='•', mark_color=AMBER):
    for k, (tt, s) in enumerate(items):
        a = fade(t, tt, t_end)
        text(img, mark, x, y + k * gap, size, a, mark_color)
        text(img, s, x + size + 6, y + k * gap, size, a, color, 600, maxw=1180 - x)


# ---------------------------------------------------------------- fondos

@functools.lru_cache(maxsize=None)
def hex_pattern():
    pw, ph = W + 200, H + 200
    img = Image.new('RGBA', (pw, ph), BG + (255,))
    d = ImageDraw.Draw(img)
    r = 46
    dx, dy = r * math.sqrt(3), r * 1.5
    for row in range(-1, int(ph / dy) + 2):
        for col in range(-1, int(pw / dx) + 2):
            cx = col * dx + (dx / 2 if row % 2 else 0)
            cy = row * dy
            pts = [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
            d.polygon(pts, outline=(34, 34, 34, 255))
    return img


@functools.lru_cache(maxsize=None)
def vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    a = np.clip((r - 0.55) / 0.9, 0, 1) ** 1.5 * 200
    v = np.zeros((H, W, 4), np.uint8)
    v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, 'RGBA')


def bg_hex(t, tint=None):
    p = hex_pattern()
    ox = int(100 + 60 * math.sin(t * 0.05))
    oy = int(100 + 40 * math.cos(t * 0.04))
    img = p.crop((ox, oy, ox + W, oy + H))
    if tint:
        img = Image.blend(img, Image.new('RGBA', (W, H), tint + (255,)), 0.10)
    img.alpha_composite(vignette())
    return img


def darken(img, k):
    """k=0 sin cambio, k=1 negro"""
    if k <= 0:
        return img
    img.alpha_composite(Image.new('RGBA', img.size, (0, 0, 0, int(255 * clamp(k)))))
    return img

# ---------------------------------------------------------------- video fuente


@functools.lru_cache(maxsize=None)
def load_video(name):
    path = os.path.join(ROOT, 'generados', name)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return arr


def vframe(name, s):
    """frame con mezcla entre vecinos en tiempo s (segundos de la fuente)."""
    arr = load_video(name)
    fpos = clamp(s * FPS, 0, len(arr) - 1.001)
    i = int(fpos)
    w = fpos - i
    if w < 0.08:
        out = arr[i]
    elif w > 0.92:
        out = arr[i + 1]
    else:
        out = ((arr[i].astype(np.uint16) * int(256 * (1 - w)) + arr[i + 1].astype(np.uint16) * int(256 * w)) >> 8).astype(np.uint8)
    return Image.fromarray(out, 'RGB').convert('RGBA')


def pingpong(t, s0, s1, speed=0.5):
    L = s1 - s0
    u = (t * speed) % (2 * L)
    return s0 + (u if u < L else 2 * L - u)


def zoom(img, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 0.002:
        return img
    cw, ch = W / z, H / z
    x0 = clamp(cx * W - cw / 2, 0, W - cw)
    y0 = clamp(cy * H - ch / 2, 0, H - ch)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


@functools.lru_cache(maxsize=16)
def blurred_still(name, s, radius=14, dark=0.55):
    im = vframe(name, s).filter(ImageFilter.GaussianBlur(radius))
    return darken(im, dark)


@functools.lru_cache(maxsize=None)
def honey(h):
    im = Image.open(os.path.join(ROOT, 'assets', 'honey_rgba.png'))
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def put_honey(img, x, y, h, a=1.0, t=0.0):
    bob = int(8 * math.sin(t * 2.1))
    put(img, honey(h), x, y + bob, a, 'mm', slide=30)

T1 = 't1_cumbres_v2.mp4'
T6 = 't6_quitar_el_velo.mp4'
ROOMS = {'davos25': (0.0, 5.6), 'jhb': (6.45, 11.6), 'davos26': (12.45, 17.35), 'doral': (18.45, 24.0)}


def room(name, t, speed=0.5, z=1.0):
    s0, s1 = ROOMS[name]
    return zoom(vframe(T1, pingpong(t, s0, s1, speed)), z)

# ---------------------------------------------------------------- secciones
# Cada función recibe n = segundos desde que empieza la narración del bloque.


def s1_gancho(n):
    if n < 6.1:
        img = room('davos25', n + 1.0, 0.35, 1.0 + 0.012 * (n + 1))
        darken(img, 0.15)
        card(img, 56, 70, 420, 130, fade(n, 0.3, 6.0), fill=(10, 10, 10, 170))
        text(img, 'Cada enero', 80, 90, 30, fade(n, 0.4, 6.0), GRAY, 600)
        text(img, 'Davos, Suiza', 80, 130, 52, fade(n, 0.6, 6.0), WHITE)
    elif n < 12.6:
        img = room('doral', n - 6.1, 0.35, 1.03 + 0.01 * (n - 6.1))
        darken(img, 0.15)
        card(img, 56, 70, 870, 130, fade(n, 6.3, 12.4), fill=(10, 10, 10, 170))
        text(img, 'Cada fin de año', 80, 90, 30, fade(n, 6.4, 12.4), GRAY, 600)
        text(img, 'Otra cumbre. Otro documento.', 80, 130, 52, fade(n, 6.6, 12.4), WHITE)
    else:
        img = blurred_still(T6, 0.6, 3, 0.35).copy()
        img = zoom(img, 1.0 + 0.01 * (n - 12.6))
        darken(img, 0.25 + 0.2 * fade(n, 21.6))
        a = fade(n, 12.8, 21.9)
        text(img, 'Entre una reunión y otra se decide algo que te toca a vos:', W // 2, 170, 32, a, WHITE, 600, 'mt', 1000, 'center')
        for k, (tt, s) in enumerate([(16.4, 'Deudas'), (17.9, 'Energía'), (19.7, 'Inteligencia artificial')]):
            text(img, s, W // 2, 290 + k * 80, 60, fade(n, tt, 21.9), AMBER, 800, 'mt', 1200, 'center')
        a2 = fade(n, 22.3)
        text(img, 'La pregunta de este video', W // 2, 190, 30, a2 * (1 - fade(n, 26.0, None, 0.4)), GRAY, 600, 'mt')
        text(img, '¿Quién decide', W // 2, 250, 96, fade(n, 26.05), AMBER, 900, 'mt', 1200, 'center')
        text(img, 'el cambio de era?', W // 2, 360, 96, fade(n, 26.9), AMBER, 900, 'mt', 1200, 'center')
        text(img, '¿Y quién decide en tu nombre?', W // 2, 500, 44, fade(n, 28.4), WHITE, 700, 'mt', 1200, 'center')
        text(img, 'LA COLMENA OPENCIVIC', W // 2, 600, 22, fade(n, 30.4), GRAY, 600, 'mt')
    return img


def s2_cumbres(n):
    if n < 25.9:
        img = room('davos25', n, 0.45, 1.02)
        lower_third(img, n, 0.3, 7.0, 'DAVOS · ENERO 2025', 'Foro Económico Mundial')
        a = fade(n, 7.4, 25.5)
        card(img, 700, 70, 540, 330, a)
        text(img, 'Agenda de Sudáfrica para el G20', 730, 92, 24, a, AMBER, 700, maxw=480)
        bullet_list(img, n, [(8.4, 'Deudas sostenibles'), (10.2, 'Transición energética justa'),
                             (12.0, 'Financiamiento para desastres'), (13.8, 'Más valor por minerales críticos')],
                    730, 150, 26, 54, 25.5)
        a2 = fade(n, 19.6, 25.5)
        card(img, 700, 420, 540, 110, a2, fill=(40, 20, 16, 215))
        text(img, 'Estados Unidos:', 730, 438, 22, a2, GRAY, 600)
        text(img, 'menos regulación, más energía', 730, 470, 28, a2, WHITE, 700, maxw=480)
    elif n < 40.0:
        m = n - 25.9
        img = room('jhb', m, 0.45, 1.02)
        lower_third(img, m, 0.3, 7.5, 'JOHANNESBURGO · NOV 2025', 'Cumbre de líderes del G20')
        a = fade(m, 3.2, 13.8)
        card(img, 760, 80, 470, 90, a)
        text(img, '✓', 785, 104, 26, a, AMBER)
        text(img, 'Agenda escrita en la declaración', 820, 106, 24, a, WHITE, 600, maxw=440)
        a = fade(m, 6.2, 13.8)
        card(img, 760, 190, 470, 90, a, fill=(40, 20, 16, 215))
        text(img, '✗', 785, 214, 26, a, RED)
        text(img, 'Estados Unidos no participa', 820, 216, 24, a, WHITE, 600, maxw=440)
        text(img, 'Hay texto, pero no hay mesa completa.', W // 2, 470, 40, fade(m, 9.3, 13.8), AMBER, 800, 'mt', 1100, 'center')
    elif n < 54.75:
        m = n - 40.0
        img = blurred_still(T1, 9.0).copy()
        text(img, 'Compromiso', 300, 150, 64, fade(m, 0.6), WHITE, 900, 'mt')
        text(img, '≠', W // 2, 150, 64, fade(m, 1.4), AMBER, 900, 'mt')
        text(img, 'Cumplimiento', 980, 150, 64, fade(m, 1.6), WHITE, 900, 'mt')
        a = fade(m, 4.0)
        prog = ease((m - 7.0) / 6.0) * 0.61
        ring = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(ring)
        d.ellipse((10, 10, 290, 290), outline=(60, 60, 60, 255), width=22)
        if prog > 0:
            d.arc((10, 10, 290, 290), -90, -90 + 360 * prog, fill=AMBER + (255,), width=22)
        put(img, ring, W // 2, 420, a, 'mm', 0)
        text(img, f'{int(round(prog * 100))} %', W // 2, 420, 72, a, WHITE, 900, 'mm')
        text(img, '10 compromisos seleccionados · evaluación de la Universidad de Toronto', W // 2, 600, 22, fade(m, 5.0), GRAY, 500, 'mt', 1200, 'center')
    elif n < 68.8:
        m = n - 54.75
        img = room('davos26', m, 0.45, 1.02)
        lower_third(img, m, 0.3, 6.5, 'DAVOS · ENERO 2026', 'La IA deja de ser abstracta')
        for k, (tt, s) in enumerate([(5.2, '¿Quién tiene electricidad?'), (7.3, '¿Quién tiene servidores?'), (9.2, '¿Quién tiene gente preparada?')]):
            a = fade(m, tt, 13.8)
            card(img, 760, 90 + k * 100, 480, 80, a)
            text(img, s, 785, 112 + k * 100, 26, a, WHITE if k else AMBER, 700, maxw=450)
    elif n < 94.8:
        m = n - 68.8
        img = room('doral', m, 0.45, 1.02)
        lower_third(img, m, 0.3, 7.0, 'DORAL, FLORIDA · DIC 2026', 'Cumbre del G20 — presidencia de EE. UU.')
        a = fade(m, 6.0, 25.6)
        card(img, 730, 60, 510, 250, a)
        text(img, 'El acento cambia', 760, 80, 24, a, AMBER, 700)
        bullet_list(img, m, [(6.8, 'Menos trabas regulatorias'), (8.6, 'Energía y suministros seguros'),
                             (10.6, 'IA para la productividad'), (13.4, 'Deudas: sigue la reestructuración')],
                    760, 125, 23, 44, 25.6, mark='+')
        a = fade(m, 15.5, 25.6)
        card(img, 730, 330, 510, 200, a, fill=(40, 20, 16, 215))
        bullet_list(img, m, [(16.0, 'Clima: sin mención explícita'), (19.6, 'Brasil no respalda el texto'),
                             (21.6, 'Sudáfrica, fuera de la cumbre')],
                    760, 355, 23, 50, 25.6, mark='–', mark_color=RED)
    else:
        m = n - 94.8
        img = bg_hex(n)
        text(img, '¿Ves el patrón?', W // 2, 80, 44, fade(m, 0.2, 15.6), WHITE, 800, 'mt')
        cols = [(1.8, 'VITRINA', 'Davos', 'Cada quien muestra\nlo que quiere'),
                (6.2, 'INVENTARIO', 'G20', 'Qué quedó en papel\ny quién lo firmó'),
                (10.6, 'PRUEBA REAL', 'Cumplimiento', 'La que casi\nnadie mira')]
        for k, (tt, a1, a2, a3) in enumerate(cols):
            a = fade(m, tt, 15.6)
            x = 110 + k * 370
            card(img, x, 200, 320, 300, a, border=AMBER + (255,) if k == 2 else (70, 70, 70, 255))
            text(img, a1, x + 160, 230, 34, a, AMBER, 900, 'mt')
            text(img, a2, x + 160, 285, 26, a, WHITE, 600, 'mt')
            text(img, a3, x + 160, 360, 24, a, GRAY, 500, 'mt', 280, 'center')
        text(img, 'Podemos confiar,', W // 2, 260, 64, fade(m, 15.9), WHITE, 900, 'mt')
        text(img, 'pero siempre hay que verificar.', W // 2, 350, 56, fade(m, 17.0), AMBER, 900, 'mt', 1200, 'center')
    return img


def s3_soberania(n):
    img = bg_hex(n + 200, NAVY)
    if n < 20.2:
        text(img, 'SOBERANÍA', W // 2, 70, 54, fade(n, 0.2, 19.8), AMBER, 900, 'mt')
        a = fade(n, 2.2, 19.8)
        card(img, 90, 190, 520, 330, a)
        text(img, 'Hacia afuera', 350, 215, 34, a, WHITE, 800, 'mt')
        text(img, 'Que otro país no decida por nosotros', 350, 290, 28, a, GRAY, 600, 'mt', 440, 'center')
        a = fade(n, 8.8, 19.8)
        card(img, 670, 190, 520, 330, a, border=AMBER + (255,))
        text(img, 'Hacia adentro', 930, 215, 34, a, AMBER, 800, 'mt')
        text(img, 'Que la propia gente pueda decidir de verdad', 930, 290, 28, a, WHITE, 600, 'mt', 440, 'center')
        text(img, 'La mitad que casi nunca se dice', W // 2, 580, 26, fade(n, 9.0, 19.8), GRAY, 600, 'mt')
    elif n < 38.2:
        m = n - 20.2
        text(img, 'Nicaragua conoce esa pregunta', W // 2, 60, 36, fade(m, 0.2, 17.6), WHITE, 800, 'mt')
        a = fade(m, 1.5, 17.6)
        card(img, 300, 140, 680, 420, a, fill=(236, 226, 200, 235))
        text(img, 'LEY DE CONCESIÓN DEL CANAL', W // 2, 175, 30, a, (40, 34, 24), 900, 'mt')
        text(img, '2013', W // 2, 220, 26, a, (90, 70, 40), 700, 'mt')
        rows = [(2.6, 'Aprobada en:', 'cuestión de días'), (8.0, 'Compromete:', 'territorio, recursos, reglas'),
                (9.6, 'Plazo:', '50 años + 50 prorrogables')]
        for k, (tt, l, r) in enumerate(rows):
            b = min(a, fade(m, tt))
            text(img, l, 340, 290 + k * 60, 26, b, (90, 70, 40), 600)
            text(img, r, 560, 290 + k * 60, 26, b, (30, 26, 20), 800, maxw=400)
        b = fade(m, 14.2, 17.6, 0.25)
        if b > 0:
            st = text_layer('CERRADA', 64, (200, 40, 30), 900, shadow=False)
            st = st.rotate(12, expand=True, resample=Image.BICUBIC)
            put(img, st, 820, 500, b * a, 'mm', 0)
        text(img, 'La mayoría se enteró cuando ya estaba cerrada.', W // 2, 600, 28, fade(m, 14.2, 17.6), AMBER, 700, 'mt')
    elif n < 60.6:
        m = n - 38.2
        text(img, 'No hace falta un referendo para cada negociación.', W // 2, 70, 30, fade(m, 0.2, 22.0), GRAY, 600, 'mt')
        text(img, 'Pero si un acuerdo compromete recursos, deuda o reglas por años:', W // 2, 125, 30, fade(m, 3.0, 22.0), WHITE, 700, 'mt', 1100, 'center')
        for k, (tt, s, _) in enumerate([(7.6, 'CONOCER', 'qué se negocia, antes de que se cierre'),
                                     (11.8, 'DISCUTIR', 'sin miedo'), (15.9, 'FISCALIZAR', 'o impugnar')]):
            a = fade(m, tt, 22.0)
            x = 110 + k * 370
            card(img, x, 230, 320, 210, a, border=AMBER + (255,))
            text(img, '✓', x + 160, 245, 44, a, AMBER, 900, 'mt')
            text(img, s, x + 160, 310, 34, a, WHITE, 900, 'mt')
            text(img, ['qué se negocia, antes de que se cierre', 'sin miedo', 'o impugnarlo'][k], x + 160, 365, 22, a, GRAY, 500, 'mt', 280, 'center')
        text(img, 'El exilio tiene voz en esa conversación,', W // 2, 510, 28, fade(m, 19.5, 22.0), WHITE, 600, 'mt')
        text(img, 'pero no habla en nombre de quienes siguen dentro.', W // 2, 555, 28, fade(m, 20.0, 22.0), AMBER, 700, 'mt')
    elif n < 71.3:
        m = n - 60.6
        a = fade(m, 0.1, 10.4)
        card(img, 120, 150, 1040, 420, a, border=AMBER + (255,))
        text(img, '“', 170, 140, 140, a, AMBER, 900)
        text(img, 'La soberanía no se defiende solo evitando que otros países decidan por nosotros.', 230, 220, 38, a, WHITE, 800, maxw=860)
        text(img, 'También se defiende evitando que alguien decida en nuestro nombre, sin que podamos intervenir.', 230, 370, 38, fade(m, 5.0, 10.4), AMBER, 800, maxw=860)
    else:
        m = n - 71.3
        a = fade(m, 0.2, 9.0)
        text(img, '¿Cómo se decide algo grande', W // 2, 230, 50, a, WHITE, 900, 'mt')
        text(img, 'sin que una sola cabeza decida por todas?', W // 2, 300, 44, a, AMBER, 800, 'mt', 1200, 'center')
        put_honey(img, W // 2 + int((1 - ease((m - 5.5) / 3.0)) * 800), 520, 230, fade(m, 5.4, 9.6), m)
    return img


# enjambre: partículas con posiciones fijas por semilla
RNG = np.random.default_rng(7)
NB = 260
OFF = RNG.normal(0, 1, (NB, 2)) * np.array([70, 52])
PH = RNG.uniform(0, 2 * np.pi, NB)
SCOUT = RNG.choice(NB, 36, replace=False)
SITES = [(180, 170), (1100, 150), (1120, 560), (170, 560)]
BEST = 1
CLUSTER = (640, 330)


def swarm_positions(m):
    pos = np.array(CLUSTER, float) + OFF + np.stack([np.sin(m * 3 + PH), np.cos(m * 2.6 + PH)], 1) * 3
    # exploradoras: desde 15 s salen y vuelven
    if m > 15:
        for j, b in enumerate(SCOUT):
            site = SITES[j % 4]
            period = 6.0 + (j % 5)
            u = ((m - 15) / period + j * 0.13) % 1.0
            k = math.sin(u * math.pi)  # 0 -> 1 -> 0
            pos[b] = pos[b] * (1 - k) + (np.array(site) + OFF[b] * 0.4) * k
    # quórum: desde 57 s el enjambre entero vuela al mejor sitio
    q = ease((m - 59.0) / 5.0)
    if q > 0:
        tgt = np.array(SITES[BEST], float) + OFF * 0.6
        pos = pos * (1 - q) + tgt * q
    return pos


def s4_enjambre(n):
    img = bg_hex(n + 400, (120, 80, 0))
    d = ImageDraw.Draw(img)
    # rama
    a_branch = 1 - ease((n - 59) / 3)
    d.line([(420, 262), (860, 250)], fill=(90, 62, 40, int(255 * a_branch)), width=10)
    # sitios candidatos
    if n > 14.4:
        for k, (sx, sy) in enumerate(SITES):
            a = fade(n, 15 + k * 0.7)
            good = (k == BEST)
            col = (AMBER if good and n > 24 else (120, 120, 120)) + (int(200 * a),)
            d.ellipse((sx - 52, sy - 40, sx + 52, sy + 40), outline=col, width=4)
        for k, s in enumerate(['hueco', 'mejor sitio', 'hueco', 'hueco']):
            sx, sy = SITES[k]
            text(img, s, sx, sy + 50, 18, fade(n, 24.5, 64.0) if k == BEST else fade(n, 16, 64.0) * 0.7, AMBER if k == BEST else GRAY, 600, 'mt')
    pos = swarm_positions(n)
    for (x, y) in pos:
        d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(255, 190, 30, 235))
    # textos
    text(img, 'A finales de la primavera, la colmena se divide', W // 2, 40, 30, fade(n, 0.3, 14.0), WHITE, 700, 'mt')
    text(img, 'Pocos días para encontrar un nuevo hogar', W // 2, 600, 28, fade(n, 8.4, 14.0), GRAY, 600, 'mt')
    text(img, '¿Quién decide?  No es la reina.', W // 2, 40, 34, fade(n, 14.6, 31.8), AMBER, 800, 'mt')
    text(img, 'Unos cientos de exploradoras · la danza del meneo', W // 2, 620, 26, fade(n, 18.2, 31.8), WHITE, 600, 'mt')
    text(img, 'Mejor sitio  →  danza más larga y entusiasta', W // 2, 660, 22, fade(n, 28.3, 31.8), GRAY, 500, 'mt')
    lower_third(img, n, 32.6, 38.0, 'THOMAS SEELEY', 'Biólogo · «Honeybee Democracy»')
    rules = [(38.2, '1', 'La información está a la vista', 'La danza es pública: cualquiera puede ir a verificar.'),
             (46.4, '2', 'Nadie defiende su propuesta para siempre', 'Cada vuelta se baila un poco menos.'),
             (56.4, '3', 'Se decide por quórum', 'Cuando suficientes coinciden, el enjambre levanta vuelo.')]
    for tt, num, title, sub in rules:
        nxt = {'1': 46.2, '2': 56.2, '3': 64.6}[num]
        a = fade(n, tt, nxt)
        card(img, 60, 560, 820, 120, a, fill=(12, 12, 12, 225), border=AMBER + (255,))
        text(img, num, 100, 575, 64, a, AMBER, 900)
        text(img, title, 170, 580, 30, a, WHITE, 800, maxw=690)
        text(img, sub, 170, 628, 22, a, GRAY, 500, maxw=690)
    if 38 < n < 64.8:
        put_honey(img, 1110, 560, 220, fade(n, 38.5, 64.6), n)
    m = n - 64.9
    if m > 0:
        darken(img, 0.55 * fade(m, 0))
        for k, s in enumerate(['Información abierta', 'Propuestas revisables', 'Umbral claro para decidir']):
            a = fade(m, 0.4 + k * 1.3)
            card(img, 120 + k * 360, 220, 320, 120, a, border=AMBER + (255,))
            text(img, s, 280 + k * 360, 280, 28, a, WHITE, 800, 'mm', 290, 'center')
        text(img, 'Lo contrario de una cumbre a puertas cerradas.', W // 2, 420, 34, fade(m, 5.2), AMBER, 800, 'mt')
        text(img, 'Y casi siempre, el enjambre elige el mejor sitio disponible.', W // 2, 490, 26, fade(m, 8.0), GRAY, 600, 'mt')
    return img


def server_icon(img, x, y, a, scale=1.0, col=(90, 120, 160)):
    if a <= 0:
        return
    lay = Image.new('RGBA', (int(120 * scale), int(160 * scale)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(4):
        y0 = int(k * 40 * scale)
        d.rounded_rectangle((0, y0, int(118 * scale), y0 + int(34 * scale)), 6, fill=(30, 36, 48, 255), outline=col + (255,), width=2)
        d.ellipse((int(12 * scale), y0 + int(12 * scale), int(22 * scale), y0 + int(22 * scale)), fill=AMBER + (255,))
    put(img, lay, x, y, a, 'mm', 0)


def s5_embajadas(n):
    if 67.1 <= n < 97.3:
        img = zoom(vframe(T6, 0.2 + (n - 67.1) * 0.03), 1.05)
        darken(img, 0.35)
    else:
        img = bg_hex(n + 600, NAVY)
    if n < 12.1:
        text(img, 'La soberanía de este siglo', W // 2, 80, 48, fade(n, 0.2, 11.8), AMBER, 900, 'mt')
        server_icon(img, 380, 380, fade(n, 2.8, 11.8))
        text(img, '→', W // 2, 380, 80, fade(n, 6.4, 11.8), AMBER, 900, 'mm')
        server_icon(img, 900, 380, fade(n, 6.6, 11.8), 1.3, (180, 140, 60))
        text(img, 'Tu país: pocos servidores', 380, 500, 24, fade(n, 3.0, 11.8), GRAY, 600, 'mt')
        text(img, 'Capacidad en otro país', 900, 520, 24, fade(n, 6.8, 11.8), WHITE, 700, 'mt')
    elif n < 26.7:
        m = n - 12.1
        text(img, 'Antes hay que pactar cuatro cosas', W // 2, 60, 40, fade(m, 0.1, 14.2), WHITE, 800, 'mt')
        items = [(2.2, 'ACCESO', '¿Quién ve los datos?'), (5.1, 'LEY', '¿Qué ley se aplica?'),
                 (6.8, 'AUDITORÍA', '¿Quién revisa el servicio?'), (8.3, 'SALIDA', '¿Cómo recuperás datos y modelo?')]
        for k, (tt, a1, a2) in enumerate(items):
            a = fade(m, tt, 14.2)
            y = 150 + k * 120
            card(img, 220, y, 840, 100, a, border=AMBER + (255,))
            text(img, f'{k + 1}', 260, y + 22, 48, a, AMBER, 900)
            text(img, a1, 330, y + 18, 32, a, WHITE, 900)
            text(img, a2, 330, y + 58, 22, a, GRAY, 500)
    elif n < 47.5:
        m = n - 26.7
        text(img, 'EMBAJADA DIGITAL', W // 2, 90, 64, fade(m, 0.2, 20.4), AMBER, 900, 'mt')
        text(img, 'Davos: se anuncia el trabajo · el Foro lo publica meses después', W // 2, 190, 26, fade(m, 3.0, 20.4), WHITE, 600, 'mt', 1100, 'center')
        text(img, 'Ojo con dos cosas:', W // 2, 280, 30, fade(m, 6.7, 20.4), GRAY, 600, 'mt')
        for k, (tt, s) in enumerate([(10.2, 'No es un tratado ni una red que ya funcione'),
                                     (14.9, 'No es territorio propio ni da inmunidad automática')]):
            a = fade(m, tt, 20.4)
            card(img, 200, 340 + k * 120, 880, 96, a, fill=(40, 20, 16, 215))
            text(img, '✗', 240, 360 + k * 120, 44, a, RED, 900)
            text(img, s, 300, 368 + k * 120, 28, a, WHITE, 700, maxw=760)
    elif n < 67.1:
        m = n - 47.5
        text(img, 'Un precedente real · 2017', W // 2, 70, 40, fade(m, 0.2, 19.2), WHITE, 800, 'mt')
        a = fade(m, 1.8, 19.2)
        d = ImageDraw.Draw(img)
        ex, ey, lx, ly = 900, 260, 380, 430
        if a > 0:
            prog = ease((m - 3.0) / 2.5)
            pts = []
            for k in range(41):
                u = k / 40 * prog
                pts.append((ex + (lx - ex) * u, ey + (ly - ey) * u - math.sin(u * math.pi) * 130))
            if len(pts) > 1:
                d.line(pts, fill=AMBER + (int(255 * a),), width=4)
            for (x, y) in [(ex, ey), (lx, ly)]:
                d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=AMBER + (int(255 * a),))
        text(img, 'ESTONIA', ex, ey + 30, 30, a, WHITE, 900, 'mt')
        text(img, 'LUXEMBURGO', lx, ly + 30, 30, fade(m, 4.0, 19.2), WHITE, 900, 'mt')
        text(img, 'Copia de los datos y servicios críticos del Estado, fuera de su territorio', W // 2, 560, 26, fade(m, 5.0, 19.2), GRAY, 600, 'mt', 1100, 'center')
        text(img, 'No era para IA: era para que el Estado siga funcionando.', W // 2, 625, 28, fade(m, 11.2, 19.2), AMBER, 800, 'mt', 1150, 'center')
    elif n < 97.3:
        m = n - 67.1
        text(img, '¿Y Centroamérica?', W // 2, 50, 48, fade(m, 0.1, 29.8), AMBER, 900, 'mt')
        text(img, 'No hace falta empezar comprando un centro de datos.', W // 2, 120, 28, fade(m, 1.3, 29.8), WHITE, 700, 'mt')
        d = ImageDraw.Draw(img)
        a = fade(m, 4.4, 29.8)
        (ux, uy), (vx, vy) = (470, 360), (810, 330)
        if a > 0:
            pulse = 0.5 + 0.5 * math.sin(m * 3)
            d.line([(ux, uy), (vx, vy)], fill=AMBER + (int(200 * a),), width=3)
            for (x, y) in [(ux, uy), (vx, vy)]:
                r = 16 + 6 * pulse
                d.ellipse((x - r, y - r, x + r, y + r), outline=AMBER + (int(255 * a),), width=3)
                d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=AMBER + (int(255 * a),))
        text(img, 'Universidad A', ux, uy + 34, 22, a, WHITE, 700, 'mt')
        text(img, 'Universidad B', vx, vy + 34, 22, a, WHITE, 700, 'mt')
        a = fade(m, 6.0, 15.6)
        card(img, 260, 470, 760, 120, a)
        text(img, 'Capacidad que ya existe · datos públicos', W // 2, 490, 26, a, WHITE, 700, 'mt')
        text(img, 'p. ej. pronóstico de inundaciones · un equipo capaz de operarlo y migrarlo', W // 2, 535, 20, a, GRAY, 500, 'mt', 740, 'center')
        a = fade(m, 15.7, 21.8)
        card(img, 260, 470, 760, 120, a)
        text(img, 'Antecedente regional', W // 2, 490, 22, a, GRAY, 600, 'mt')
        text(img, 'Banco de pruebas de supercómputo RedCLARA + SCALAC', W // 2, 530, 26, a, WHITE, 800, 'mt', 740, 'center')
        for k, (tt, s) in enumerate([(22.0, '1 · Medir costo, disponibilidad y quién lo sostiene'), (26.5, '2 · Decidir qué conviene tener en casa')]):
            a = fade(m, tt, 29.8)
            card(img, 220, 470 + k * 80, 840, 66, a, border=AMBER + (255,))
            text(img, s, 250, 486 + k * 80, 26, a, WHITE, 700, maxw=800)
    else:
        m = n - 97.3
        text(img, 'La lógica de la colmena', W // 2, 60, 46, fade(m, 0.1), AMBER, 900, 'mt')
        for k, s in enumerate(['Información abierta', 'Acuerdos revisables', 'Regla clara para salir']):
            a = fade(m, 1.2 + k * 1.6, 10.6)
            card(img, 120 + k * 360, 170, 320, 110, a, border=AMBER + (255,))
            text(img, s, 280 + k * 360, 225, 28, a, WHITE, 800, 'mm', 290, 'center')
        text(img, 'Costos que se reducen · beneficios que aumentan', W // 2, 320, 28, fade(m, 7.2, 10.6), GRAY, 600, 'mt')
        a = fade(m, 10.8)
        card(img, 140, 220, 1000, 300, a, border=AMBER + (255,))
        text(img, 'Si cooperás con otro país:', W // 2, 250, 30, a, GRAY, 600, 'mt')
        text(img, '¿Qué capacidad construís vos?', W // 2, 320, 44, fade(m, 14.2), WHITE, 900, 'mt')
        text(img, '¿Qué parte del valor se queda en casa?', W // 2, 400, 44, fade(m, 16.2), AMBER, 900, 'mt', 1000, 'center')
    return img


VELO_T6 = 78.3   # aquí empieza «La palabra griega…» y entra el plano T6


def s6_velo(n):
    if n >= VELO_T6 - 0.6:
        m = n - (VELO_T6 - 0.6)
        dur = SECTIONS[5][1] + SECTIONS[5][3] - (VELO_T6 - 0.6)
        s = clamp(m / dur, 0, 1) * 11.95
        img = vframe(T6, s)
        a_in = fade(m, 0, None, 0.6)
        if a_in < 1:
            img = Image.blend(bg_hex(n + 800, (60, 40, 10)), img, a_in)
        text(img, 'apokálypsis', 400, 230, 70, fade(m, 1.0, 7.6), AMBER, 900, 'mt')
        text(img, '= revelación = quitar el velo', 400, 330, 40, fade(m, 4.0, 7.6), WHITE, 800, 'mt')
        qs = [(11.0, '¿Quién controla la infraestructura?'), (13.4, '¿Quién pone las reglas de acceso?'),
              (15.6, '¿Quién puede intervenir antes de que todo quede cerrado?')]
        for k, (tt, q) in enumerate(qs):
            a = fade(m, tt)
            card(img, 140, 90 + k * 90, 1000, 72, a, fill=(10, 10, 10, 190))
            text(img, q, W // 2, 126 + k * 90, 28, a, WHITE if k < 2 else AMBER, 800, 'mm', 980, 'center')
        return img
    img = bg_hex(n + 800, (60, 40, 10))
    if n < 22.7:
        text(img, 'APOCALIPSIS', W // 2, 90, 64, fade(n, 0.3, 22.3), AMBER, 900, 'mt')
        text(img, 'Un libro de hace casi dos mil años', W // 2, 180, 28, fade(n, 0.8, 22.3), GRAY, 600, 'mt')
        for k, (tt, s) in enumerate([(5.0, 'Para millones: texto de fe'), (10.6, 'También: literatura de su tiempo'), (14.6, 'Comunidades bajo el Imperio romano')]):
            a = fade(n, tt, 22.3)
            card(img, 290, 260 + k * 100, 700, 80, a)
            text(img, s, W // 2, 300 + k * 100, 30, a, WHITE, 700, 'mm', 680, 'center')
    elif n < 37.1:
        m = n - 22.7
        text(img, 'Capítulo 13 · tres capas que se sostienen', W // 2, 70, 36, fade(m, 0.2, 14.0), WHITE, 800, 'mt')
        layers = [(2.4, 'FUERZA', 'impone el orden'), (5.0, 'NARRATIVA', 'lo hace parecer legítimo'), (7.8, 'MERCADO', 'sin aceptar las reglas, no comprás ni vendés')]
        for k, (tt, a1, a2) in enumerate(layers):
            a = fade(m, tt, 14.0)
            y = 470 - k * 125
            card(img, 240, y, 800, 105, a, border=AMBER + (255,))
            text(img, a1, 280, y + 18, 36, a, AMBER, 900)
            text(img, a2, 280, y + 64, 22, a, WHITE, 600, maxw=740)
    elif n < 58.9:
        m = n - 37.1
        text(img, 'Capítulo 18 · cuando el sistema cae', W // 2, 60, 36, fade(m, 0.2, 21.4), WHITE, 800, 'mt')
        text(img, 'Los primeros en llorar no son los sabios:', W // 2, 130, 28, fade(m, 2.0, 21.4), GRAY, 600, 'mt')
        for k, (tt, s) in enumerate([(4.6, 'reyes'), (5.4, 'mercaderes'), (6.3, 'dueños de barcos')]):
            text(img, s, 300 + k * 340, 200, 38, fade(m, tt, 21.4), AMBER, 900, 'mt')
        text(img, 'Lloran porque ya nadie compra su mercancía.', W // 2, 270, 28, fade(m, 8.0, 21.4), WHITE, 700, 'mt')
        inv = [(11.8, 'oro'), (12.6, 'seda'), (13.3, 'especias'), (14.0, 'trigo'), (15.0, '…')]
        for k, (tt, s) in enumerate(inv):
            text(img, s, 260 + k * 190, 380, 34, fade(m, tt, 21.4), (220, 200, 160), 700, 'mt')
        text(img, '«cuerpos y almas de hombres»', W // 2, 480, 44, fade(m, 16.6, 21.4), WHITE, 900, 'mt')
        text(img, 'Apocalipsis 18:13', W // 2, 550, 22, fade(m, 17.0, 21.4), GRAY, 500, 'mt')
    else:
        m = n - 58.9
        text(img, 'Este patrón no señala a un país', W // 2, 140, 44, fade(m, 0.2, 18.8), WHITE, 900, 'mt')
        text(img, 'ni a un gobierno de hoy.', W // 2, 205, 44, fade(m, 0.8, 18.8), WHITE, 900, 'mt')
        a = fade(m, 4.4, 18.8)
        card(img, 160, 300, 960, 150, a, border=AMBER + (255,))
        text(img, 'Ningún orden se sostiene solo con fuerza:', W // 2, 330, 30, a, WHITE, 700, 'mt')
        text(img, 'necesita un relato y control del mercado.', W // 2, 385, 34, a, AMBER, 900, 'mt')
        text(img, 'Cuando el centro cambia, se reacomodan primero los que dependen del flujo.', W // 2, 510, 24, fade(m, 12.0, 18.8), GRAY, 600, 'mt', 1100, 'center')
    return img


def s7_cierre(n):
    img = vframe(T6, 11.95)
    img = zoom(img, 1.0 + 0.006 * (n + 0.3), 0.55, 0.45)
    darken(img, 0.15 + 0.35 * fade(n, 8.0, None, 1.5) + 0.25 * fade(n, 22.0, None, 1.0))
    text(img, 'Muestran · verifican · deciden juntas', W // 2, 80, 34, fade(n, 4.2, 15.0), WHITE, 800, 'mt')
    for k, (tt, s) in enumerate([(10.7, 'el barrio'), (11.5, 'la cooperativa'), (12.6, 'la universidad'), (13.9, 'el exilio')]):
        a = fade(n, tt, 15.6)
        card(img, 80 + k * 285, 560, 260, 70, a, fill=(10, 10, 10, 200), border=AMBER + (255,))
        text(img, s, 210 + k * 285, 595, 26, a, WHITE, 800, 'mm')
    a = fade(n, 15.9)
    text(img, 'La colmena ya está en marcha.', W // 2, 230, 56, a, WHITE, 900, 'mt')
    text(img, '¿Te atrevés a formar parte', W // 2, 330, 56, fade(n, 19.2), AMBER, 900, 'mt')
    text(img, 'del enjambre?', W // 2, 400, 56, fade(n, 19.9), AMBER, 900, 'mt')
    e = fade(n, 22.4, None, 0.8)
    if e > 0:
        text(img, 'LA COLMENA OPENCIVIC', W // 2, 530, 30, e, AMBER, 900, 'mt')
        text(img, 'Fuentes y capítulos en la descripción', W // 2, 580, 22, e, GRAY, 500, 'mt')
    return img


FUNCS = [s1_gancho, s2_cumbres, s3_soberania, s4_enjambre, s5_embajadas, s6_velo, s7_cierre]


def render(i):
    os.makedirs(BUILD, exist_ok=True)
    _, d, pre, post = SECTIONS[i]
    total = pre + d + post
    nfr = int(round(total * FPS))
    out = os.path.join(BUILD, f'sec_{i + 1}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    only = os.environ.get('ONLY')  # "t0,t1" para previsualizar un tramo
    rng = range(nfr)
    if only:
        a, b = map(float, only.split(','))
        rng = range(int(a * FPS), int(b * FPS))
    for f in rng:
        t = f / FPS
        img = FUNCS[i](t - pre)
        # fundido de entrada / salida de la sección (no entre velo y cierre)
        k = 1.0
        if not (i == 6):
            k = min(k, ease(t / 0.5))
        if not (i == 5):
            k = min(k, ease((total - t) / 0.5))
        if k < 1:
            darken(img, 1 - k)
        p.stdin.write(img.convert('RGB').tobytes())
        if f % (FPS * 10) == 0:
            print(f'sec{i + 1} {t:6.1f}/{total:.1f}', flush=True)
    p.stdin.close()
    p.wait()


if __name__ == '__main__':
    arg = sys.argv[1]
    if arg == 'timeline':
        t = 0
        for i, s in enumerate(SECTIONS):
            print(f'{i + 1} {s[0]:18s} {t:7.2f}  narr@{t + s[2]:7.2f}  len {sec_len(i):6.2f}')
            t += sec_len(i)
        print('total', t)
    elif arg == 'still':
        # still <sec> <t1,t2,...>  -> build/still_<sec>_<t>.jpg
        i = int(sys.argv[2]) - 1
        os.makedirs(BUILD, exist_ok=True)
        for tt in sys.argv[3].split(','):
            FUNCS[i](float(tt)).convert('RGB').save(os.path.join(BUILD, f'still_{i + 1}_{tt}.jpg'), quality=85)
    else:
        render(int(arg) - 1)

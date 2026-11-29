#!/usr/bin/env python3
"""A3-05 · motion graphics MOFU 'piedra sólida vs alumbre líquido'. Reutiliza las piezas de a107/mg.py (fondo que siempre
se mueve, producto = recorte REAL, frasco genérico) y agrega: VS, lupa sobre una etiqueta genérica 'ALUMBRE', regalo con '?',
spray genérico 'ALUMBRE', tres empaques genéricos, la tabla comparativa que se llena fila por fila, calendario de 12 meses
y los cuidados (sécala / fuera de la ducha). Empaques genéricos sin marca; cada fila es verdadera.
uso: mg305.py todas durs.json -> tmp/mg_305_<escena>.mp4"""
import os, sys, math, json, random, importlib.util
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
MG = f'{G}/a107/mg.py' if os.path.exists(f'{G}/a107/mg.py') else '/home/user/Claude/geoda/videos/GEO-MOFU-A1-07/mg.py'
spec = importlib.util.spec_from_file_location('mg', MG); mg = importlib.util.module_from_spec(spec); spec.loader.exec_module(mg)
mg.T = f'{G}/a305/tmp'; os.makedirs(mg.T, exist_ok=True)
from build_a102 import FONT_BLACK, NAVY, TEAL, YEL, WHITE
RED, GREEN, W, H = mg.RED, mg.GREEN, mg.W, mg.H
SNOW = (255, 255, 255)
def F(s): return ImageFont.truetype(FONT_BLACK, int(s))

# ---------------------------------------------------------------- empaques genéricos (sin marca)
def _label(d, box, S, size=34, text='ALUMBRE'):
    x0, y0, x1, y1 = box; d.rounded_rectangle(box, 10 * S, fill=(255, 255, 255, 255))
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=F(size * S), fill=NAVY + (255,), anchor='mm')

def can(h=520, text='ALUMBRE'):   # aerosol genérico
    S = 2; w = int(h * 0.36); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([w * .18 * S, h * .02 * S, w * .82 * S, h * .14 * S], 12 * S, fill=(235, 238, 242, 255))          # tapa
    d.rectangle([w * .44 * S, 0, w * .56 * S, h * .04 * S], fill=(200, 205, 210, 255))
    d.rounded_rectangle([0, h * .12 * S, w * S, h * S], 30 * S, fill=(150, 175, 200, 255))                                  # cuerpo
    d.rectangle([w * .08 * S, h * .14 * S, w * .2 * S, h * .96 * S], fill=(185, 205, 225, 255))                          # brillo
    _label(d, (w * .1 * S, h * .42 * S, w * .9 * S, h * .62 * S), S, size=h * 0.055, text=text)
    return im.resize((w, h), Image.LANCZOS)

def rollon(h=520, text='ALUMBRE'):   # roll-on líquido genérico
    S = 2; w = int(h * 0.42); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([w * .2 * S, 0, w * .8 * S, h * .28 * S], 26 * S, fill=(120, 130, 145, 255))                      # tapa
    d.rounded_rectangle([w * .05 * S, h * .24 * S, w * .95 * S, h * S], 50 * S, fill=(225, 210, 235, 255))                # frasco
    d.rectangle([w * .14 * S, h * .3 * S, w * .24 * S, h * .92 * S], fill=(240, 232, 246, 255))
    _label(d, (w * .12 * S, h * .5 * S, w * .88 * S, h * .7 * S), S, size=h * 0.05, text=text)
    return im.resize((w, h), Image.LANCZOS)

def tube(h=520, text='ALUMBRE'):   # crema/gel en tubo genérico
    S = 2; w = int(h * 0.42); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(w * .02 * S, 0), (w * .98 * S, 0), (w * .8 * S, h * .82 * S), (w * .2 * S, h * .82 * S)], fill=(200, 235, 225, 255))
    d.rectangle([0, 0, w * S, h * .05 * S], fill=(170, 215, 200, 255))
    d.rounded_rectangle([w * .24 * S, h * .8 * S, w * .76 * S, h * S], 14 * S, fill=(90, 150, 135, 255))                 # tapa abajo
    _label(d, (w * .14 * S, h * .32 * S, w * .86 * S, h * .5 * S), S, size=h * 0.05, text=text)
    return im.resize((w, h), Image.LANCZOS)

CAN, ROLL, TUBE = can(), rollon(), tube()

def burst(im, cx, cy, r0, r1, n=14, col=YEL, width=14, rot=0.0):
    dd = ImageDraw.Draw(im)
    for k in range(n):
        a = rot + k * 2 * math.pi / n
        dd.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)], fill=col, width=width)

def stroke_text(text, size, fill=YEL, stroke=NAVY, sw=14):
    f = F(size); tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1))); bb = tmp.textbbox((0, 0), text, font=f, stroke_width=sw)
    im = Image.new('RGBA', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im
VS = stroke_text('VS', 300)
QM = stroke_text('?', 330)

def warn(size=230):
    S = 2; s = size * S; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(s / 2, 8), (s - 8, s - 14), (8, s - 14)], fill=(255, 255, 255, 255))
    d.polygon([(s / 2, 40), (s - 44, s - 34), (44, s - 34)], fill=YEL + (255,))
    d.text((s / 2, s * 0.62), '!', font=F(s * 0.48), fill=NAVY + (255,), anchor='mm')
    return im.resize((size, size), Image.LANCZOS)
WARN = warn()

# ---------------------------------------------------------------- hooks
def s_ha(t, d):   # la piedra real y un frasco genérico chocan en el centro con destello 'VS'
    im = mg.background(t); hit = 0.42
    u = mg.ease(min(t, hit) / hit)
    if t < hit:
        xp, xb = 60 + (430 - 60) * u, 1020 - (1020 - 650) * u
    else:
        v = mg.ease(min(1, (t - hit) / 0.35)); xp, xb = 430 - 130 * v, 650 + 160 * v
    dx, dy = mg.shake(t, hit, 26, 0.4); y = 1080 + mg.bob(t)
    mg.paste(im, mg.scaled(mg.GB, 560), xb + dx, y + dy, angle=8 * math.sin(t * 3))
    mg.product(im, xp + dx, y + dy, 520)
    if t >= hit:
        w = (t - hit)
        if w < 0.3:   # destello
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - w / 0.3)))); im.alpha_composite(fl)
        burst(im, 545, 1060, 60 + 140 * min(1, w * 3), 120 + 180 * min(1, w * 3), n=16, rot=t * 0.8, width=10)
        mg.paste(im, VS, 545, 730, scale=0.68 * (mg.back(w / 0.3) if w < 0.3 else 1 + 0.05 * math.sin(t * 7)), angle=-6)
    return im

def s_hb(t, d):   # lupa gigante sobre una etiqueta genérica 'ALUMBRE' + alerta
    im = mg.background(t); bottle = rollon(760); bx, by = 540, 1130 + mg.bob(t)
    mg.paste(im, bottle, bx, by)
    lx0, ly0 = bx - 30, by + 0.1 * 760   # centro de la etiqueta
    u = mg.ease(min(1, t / 0.7)); cx = 1250 - (1250 - lx0) * u + 25 * math.sin(t * 2.2); cy = ly0 + 40 * math.sin(t * 1.7)
    R = 190; lens = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0))
    src = im.crop((int(cx - R / 1.8), int(cy - R / 1.8), int(cx + R / 1.8), int(cy + R / 1.8))).resize((2 * R, 2 * R), Image.LANCZOS)
    m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R, 2 * R], fill=255); lens.paste(src, (0, 0), m)
    dd = ImageDraw.Draw(im)
    dd.line([cx + R * 0.7, cy + R * 0.7, cx + R * 1.55, cy + R * 1.55], fill=(60, 60, 70), width=46)
    im.alpha_composite(lens, (int(cx - R), int(cy - R)))
    dd.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(60, 60, 70), width=22)
    dd.arc([cx - R * 0.75, cy - R * 0.75, cx + R * 0.2, cy + R * 0.2], 200, 260, fill=(255, 255, 255), width=12)
    if t > 0.85:
        w = t - 0.85; dx, dy = mg.shake(t, 0.85, 14, 0.35)
        mg.paste(im, WARN, 820 + dx, 760 + dy, scale=mg.back(w / 0.3) if w < 0.3 else 1 + 0.04 * math.sin(t * 8))
    return im

def gift(size=430, lid_up=0.0):
    S = 2; s = size * S; im = Image.new('RGBA', (s, int(s * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = s * 0.5; red, dark = (205, 35, 45, 255), (170, 25, 35, 255)
    d.rectangle([s * .06, top + s * .25, s * .94, top + s * .98], fill=red)                     # caja
    d.rectangle([s * .44, top + s * .25, s * .56, top + s * .98], fill=YEL + (255,))
    ly = top + s * .08 - lid_up * s * .32
    d.rectangle([0, ly, s, ly + s * .2], fill=dark); d.rectangle([s * .44, ly, s * .56, ly + s * .2], fill=YEL + (255,))   # tapa
    d.ellipse([s * .26, ly - s * .2, s * .5, ly + s * .03], outline=YEL + (255,), width=int(s * .05))
    d.ellipse([s * .5, ly - s * .2, s * .74, ly + s * .03], outline=YEL + (255,), width=int(s * .05))
    return im.resize((size, int(size * 1.5)), Image.LANCZOS)

def snow(im, t, n=70, seed=4):
    dd = ImageDraw.Draw(im); rnd = random.Random(seed)
    for _ in range(n):
        x0 = rnd.uniform(0, W); v = rnd.uniform(120, 260); r = rnd.uniform(5, 13)
        y = (rnd.uniform(0, H) + t * v) % (H + 40) - 20; x = x0 + 30 * math.sin(t * 1.5 + x0)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=SNOW)

def s_hc(t, d):   # regalo navideño que tiembla, se abre la tapa y salta un '?' (antes de regalar 'alumbre', mira esto)
    im = mg.background(t, tint=((20, 60, 50), 0.55)); snow(im, t)
    op = 0.75; lid = mg.ease(min(1, max(0, (t - op) / 0.25)))
    dx, dy = (6 * math.sin(t * 40), 0) if t < op else mg.shake(t, op, 18, 0.3)
    g = gift(440, lid); mg.paste(im, g, 540 + dx, 1180 + dy)
    if t > op + 0.05:
        w = t - op - 0.05; y = 1050 - 330 * mg.back(min(1, w / 0.35))
        mg.paste(im, QM, 540, y + 10 * math.sin(t * 5), scale=0.4 + 0.6 * mg.ease(min(1, w / 0.3)), angle=8 * math.sin(t * 4))
    return im

def s_hd(t, d):   # spray genérico 'ALUMBRE' que rocía una nube + 🤔
    im = mg.background(t); c = can(640); cx, cy = 360, 1150 + mg.bob(t)
    mg.paste(im, c, cx, cy, angle=-12)
    nx, ny = cx + 105, cy - 315   # boquilla
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay); rnd = random.Random(9)
    if t > 0.15:
        for k in range(160):
            age = ((t - 0.15) * 1.6 + rnd.uniform(0, 1)) % 1.0; a = rnd.uniform(-0.55, 0.25)
            dist = 40 + age * rnd.uniform(380, 620); x = nx + dist * math.cos(a); y = ny + dist * math.sin(a) - 60 * age
            r = 6 + 34 * age; al = int(150 * (1 - age))
            dd.ellipse([x - r, y - r, x + r, y + r], fill=(205, 225, 245, al))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    if t > 0.9:
        w = t - 0.9; mg.paste(im, mg.emoji('🤔', 230), 800, 1250, scale=mg.back(w / 0.3) if w < 0.3 else 1 + 0.04 * math.sin(t * 5))
    return im

# ---------------------------------------------------------------- cuerpo
def s_b1(t, d):   # la palabra ALUMBRE en tres empaques genéricos; ninguno es una piedra
    im = mg.background(t); items = [(CAN, 220, 1.0, 0.05), (ROLL, 540, 1.05, 0.3), (TUBE, 860, 1.0, 0.55)]
    for k, (src, x, sc, t0) in enumerate(items):
        u = (t - t0) / 0.3
        if u < 0: continue
        y = 1020 + 10 * math.sin(t * 2.4 + k)
        mg.paste(im, src, x, y, scale=sc * (mg.back(u) if u < 1 else 1.0), angle=3 * math.sin(t * 2 + k))
    hl = (t - 1.0) / 0.5   # el marcador amarillo resalta 'ALUMBRE' en los tres
    if hl > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        for k, (x, yy) in enumerate([(220, 1020 + 0.02 * 520), (540, 1020 + 0.1 * 546), (860, 1020 - 0.1 * 520)]):
            v = mg.ease(min(1, hl - k * 0.25)) if hl - k * 0.25 > 0 else 0
            if v > 0: dd.rounded_rectangle([x - 100, yy - 30, x - 100 + 200 * v, yy + 30], 10, outline=RED + (255,), width=7)
        im.alpha_composite(lay)
    return im

# --- tabla comparativa (se llena fila por fila; zona segura y = 500..1235, x = 50..930)
TX0, TX1, TY0, HDR, RH = 50, 930, 530, 160, 110
C1, C2 = 300, 615   # divisiones de columnas: etiqueta | líquido | piedra
ROWS = [('Formato', 'Líquido', 'Sólida'),
        ('¿Se riega?', 'Puede regarse', 'No ✅'),
        ('¿Perfume?', 'Depende', 'No lleva ✅'),
        ('Uso', 'Se rocía', 'Mojar y pasar'),
        ('Duración', '🔒', '🔒')]
def row_y(i): return TY0 + HDR + i * RH

def table_base():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([TX0 + 8, TY0 + 12, TX1 + 8, row_y(5) + 12], 36, fill=(0, 0, 0, 40))
    d.rounded_rectangle([TX0, TY0, TX1, row_y(5)], 36, fill=(255, 255, 255, 245), outline=(215, 218, 214, 255), width=4)
    d.rounded_rectangle([TX0, TY0, TX1, TY0 + HDR], 36, fill=NAVY + (255,)); d.rectangle([TX0, TY0 + HDR - 40, TX1, TY0 + HDR], fill=NAVY + (255,))
    d.rectangle([C2, TY0, TX1, TY0 + HDR], fill=TEAL + (255,))
    d.rounded_rectangle([C2, TY0, TX1, TY0 + HDR], 36, fill=TEAL + (255,)); d.rectangle([C2, TY0, TX1 - 40, TY0 + HDR], fill=TEAL + (255,))
    d.rectangle([C2, TY0 + HDR - 40, TX1, TY0 + HDR], fill=TEAL + (255,))
    gb = mg.scaled(mg.GB, 120); im.alpha_composite(gb, (C1 + 30, TY0 + 20))
    d.text((C1 + 200, TY0 + HDR / 2), 'Frasco', font=F(44), fill=(255, 255, 255, 255), anchor='mm')
    pr = mg.scaled(mg.PROD, 126); im.alpha_composite(pr, (C2 + 22, TY0 + 17))
    d.text((C2 + 200, TY0 + HDR / 2), 'Piedra', font=F(44), fill=(255, 255, 255, 255), anchor='mm')
    d.text(((TX0 + C1) / 2, TY0 + HDR / 2), 'VS', font=F(64), fill=YEL + (255,), anchor='mm')
    for i in range(1, 5): d.line([TX0 + 20, row_y(i), TX1 - 20, row_y(i)], fill=(225, 228, 224, 255), width=3)
    d.line([C1, TY0 + HDR + 10, C1, row_y(5) - 10], fill=(225, 228, 224, 255), width=3)
    d.line([C2, TY0 + HDR + 10, C2, row_y(5) - 10], fill=(225, 228, 224, 255), width=3)
    return im
TBASE = table_base()

from build_a102 import render_runs
def cell(txt, size=42, col=NAVY, maxw=290):
    im = render_runs(txt, size, col, FONT_BLACK)
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im

CELLS = [[cell(a, 40, NAVY), cell(b, 42, (90, 95, 105)), cell(c, 42, (20, 120, 70))] for a, b, c in ROWS]
CELLS[4][1] = cell('🔒', 70); CELLS[4][2] = cell('🔒', 70)

def draw_row(im, i, t_in, t, d, active):
    """t_in: (t_label, t_izq, t_der) en segundos desde el inicio de la escena; None = fila ya completa."""
    y0, y1 = row_y(i), row_y(i) + RH; cy = (y0 + y1) / 2
    if active:
        pul = 0.5 + 0.5 * math.sin(t * 6)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle([TX0 - 10, y0 - 4, TX1 + 10, y1 + 4], 24, fill=YEL + (int(70 + 40 * pul),), outline=YEL + (255,), width=6)
        im.alpha_composite(lay)
    xs = [(TX0 + C1) / 2, (C1 + C2) / 2, (C2 + TX1) / 2]
    for k in range(3):
        t0 = None if t_in is None else t_in[k]
        if t0 is not None and t < t0: continue
        sc = 1.0 if t0 is None else (mg.back((t - t0) / 0.28) if t - t0 < 0.28 else 1.0)
        ang = 12 * math.sin(t * 17 + k) if (i == 4 and k > 0 and active) else 0.0
        mg.paste(im, CELLS[i][k], xs[k], cy, scale=sc, angle=ang)

def mini(im, i, t, d, t_in):   # mini animaciones dentro de la fila activa (sin tapar el texto de la celda)
    y0 = row_y(i); dd = ImageDraw.Draw(im)
    if i == 1 and t > t_in[1]:      # gota que cae del frasco
        for k in range(3):
            u = ((t - t_in[1]) * 1.4 + k / 3) % 1.0; x = C1 + 40; y = y0 + 12 + u * (RH - 24)
            dd.ellipse([x - 9, y - 12, x + 9, y + 12], fill=(110, 170, 225))
    if i == 2 and t > t_in[2]:      # nube de perfume tachada
        x, y = TX1 - 40, y0 + 34
        for ox, oy, r in ((-14, 4, 16), (6, -4, 20), (24, 6, 14)): dd.ellipse([x + ox - r, y + oy - r, x + ox + r, y + oy + r], fill=(245, 190, 215))
        v = mg.ease(min(1, (t - t_in[2]) / 0.3)); dd.line([x - 34, y - 26, x - 34 + 70 * v, y - 26 + 56 * v], fill=RED, width=8)
    if i == 3:
        if t > t_in[1]:             # rocío
            rnd = random.Random(int(t * 15))
            for _ in range(14):
                a = rnd.uniform(-0.6, 0.6); r = rnd.uniform(10, 60); x = C1 + 28 + r * math.cos(a); y = y0 + 30 + r * math.sin(a)
                dd.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(170, 200, 230))
        if t > t_in[2]:             # gota de agua sobre la piedra
            u = ((t - t_in[2]) * 1.2) % 1.0; x = TX1 - 34; y = y0 + 14 + u * 70
            dd.ellipse([x - 9, y - 12, x + 9, y + 12], fill=(110, 170, 225))

def table_scene(row, intro=False, times=(0.05, 0.35, 0.65)):
    def fn(t, d):
        im = mg.background(t); bobY = 4 * math.sin(t * 1.8)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if intro:   # la tabla entra (escala) y la cabecera aparece
            u = min(1, t / 0.45)
            if u < 1:
                s = 0.6 + 0.4 * mg.back(u); tb = TBASE.resize((int(W * s), int(H * s)), Image.LANCZOS)
                lay.alpha_composite(tb, (int(540 - W * s / 2), int((TY0 + row_y(5)) / 2 - (TY0 + row_y(5)) / 2 * s)))
            else:
                lay.alpha_composite(TBASE)
        else:
            lay.alpha_composite(TBASE)
        shift = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shift.alpha_composite(lay, (0, int(bobY)))
        im.alpha_composite(shift)
        for i in range(row if row >= 0 else 0):
            draw_row(im, i, None, t, d, False)
        if row >= 0:
            t_in = tuple(max(0.0, x * d) + (0.45 if intro else 0.0) for x in times)
            if row == 4:   # candados que tiemblan
                t_in = (t_in[0], t_in[0] + 0.15, t_in[0] + 0.3)
            draw_row(im, row, t_in, t, d, True); mini(im, row, t, d, t_in)
        return im
    return fn

def s_b2(t, d):   # la tabla aparece vacía
    return table_scene(-1, intro=True)(t, d)

def lock_scene(t, d):
    im = table_scene(4, times=(0.05, 0.2, 0.3))(t, d)
    return im

CAL_M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
def s_b8(t, d):   # calendario de 12 meses que se va marcando junto a la piedra real
    im = mg.background(t); py = 960 + mg.bob(t); mg.product(im, 265, py, 560); mg.shine(im, t, 265, py, 560, period=1.8, t0=0.4)
    x0, y0, cw, ch = 540, 640, 130, 112; dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([x0 - 22, y0 - 26, x0 + 3 * cw + 8, y0 + 4 * ch + 8], 30, fill=(255, 255, 255), outline=(218, 220, 216), width=4)
    sp = (d - 0.5) / 12
    for i, m in enumerate(CAL_M):
        cx, cy = x0 + (i % 3) * cw + cw / 2 - 7, y0 + (i // 3) * ch + ch / 2 - 9
        u = (t - 0.15 - i * sp) / 0.2; done = u >= 0
        s = mg.back(min(1, u)) if done else 1.0
        fill = (220, 245, 228) if done else (244, 244, 240)
        dd.rounded_rectangle([cx - 56 * s, cy - 46 * s, cx + 56 * s, cy + 46 * s], 16, fill=fill)
        dd.text((cx, cy - (12 if done else 0)), m, font=F(34), fill=NAVY if done else (150, 155, 160), anchor='mm')
        if done: dd.line([cx - 18 * s, cy + 22, cx - 4 * s, cy + 34, cx + 20 * s, cy + 12], fill=GREEN, width=7, joint='curve')
    return im

def shower(t):
    S = 2; im = Image.new('RGBA', (300 * S, 260 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = (140, 150, 160, 255)
    d.rounded_rectangle([40 * S, 20 * S, 190 * S, 44 * S], 12 * S, fill=g); d.rounded_rectangle([166 * S, 20 * S, 190 * S, 90 * S], 12 * S, fill=g)
    d.pieslice([110 * S, 70 * S, 250 * S, 170 * S], 180, 360, fill=(165, 175, 185, 255))
    for k in range(6):
        x = (128 + k * 22) * S; ph = (t * 2.2 + k * 0.17) % 1.0
        for j in range(3):
            y = (125 + ((ph + j / 3) % 1.0) * 120) * S; d.line([x - 4 * S * (k - 2.5) * 0.3, y, x - 4 * S * (k - 2.5) * 0.3 - 3 * S, y + 22 * S], fill=(110, 170, 225, 255), width=7 * S)
    return im.resize((300, 260), Image.LANCZOS)

def s_b9(t, d):   # cuidados: sécala (las gotas desaparecen) y guárdala fuera de la ducha
    im = mg.background(t); f = F(50); ta, tb = 0.3 * d, 0.55 * d
    tiles = [(275, 'Sécala', ta), (735, 'Fuera de\nla ducha', tb)]
    for k, (cx, lab, t0) in enumerate(tiles):
        tile = Image.new('RGBA', (430, 560), (0, 0, 0, 0)); td = ImageDraw.Draw(tile)
        td.rounded_rectangle([0, 0, 430, 560], 50, fill=(255, 255, 255, 255), outline=TEAL + (255,), width=8)
        if k == 0:
            p = mg.scaled(mg.PROD, 300); tile.alpha_composite(p, ((430 - p.width) // 2, 40))
            dry = mg.ease(min(1, max(0, (t - t0) / 0.6))); rnd = random.Random(2)
            for _ in range(14):
                x = 215 + rnd.uniform(-70, 70); y = 70 + rnd.uniform(0, 240); r = 10 * (1 - dry)
                if r > 1: td.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=(120, 180, 230, 255))
            if t > t0:   # toalla que pasa
                v = ((t - t0) / 0.6); xx = -120 + v * 640
                if v < 1: td.rounded_rectangle([xx - 70, 120, xx + 70, 300], 24, fill=(240, 210, 150, 235))
        else:
            sh = shower(t); tile.alpha_composite(sh, ((430 - sh.width) // 2, 50))
            if t > t0:
                v = mg.ease(min(1, (t - t0) / 0.3)); X = mg.big_x(220); X = X.resize((max(1, int(X.width * v)), max(1, int(X.height * v))))
                tile.alpha_composite(X, ((430 - X.width) // 2, 175 - X.height // 2))
        for j, ln in enumerate(lab.split('\n')):
            td.text((215, 410 + j * 62 - (31 if '\n' in lab else 0)), ln, font=f, fill=NAVY + (255,), anchor='mm')
        u = (t - (t0 - 0.35)) / 0.3
        sc = mg.back(min(1, u)) if u >= 0 else 0
        if sc > 0: mg.paste(im, tile, cx, 920 + 6 * math.sin(t * 3 + k), scale=sc * 0.86)
    return im

SCENES = dict(ha=s_ha, hb=s_hb, hc=s_hc, hd=s_hd, b1=s_b1, b2=s_b2,
              b3=table_scene(0), b3i=table_scene(0, intro=True), b4=table_scene(1), b5=table_scene(2), b6=table_scene(3),
              b7=lock_scene, b8=s_b8, b9=s_b9)
if __name__ == '__main__':
    for k, v in json.load(open(sys.argv[2])).items(): mg.write('305_' + k, v, SCENES[k])

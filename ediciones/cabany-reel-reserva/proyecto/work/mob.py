"""Mobile recreation of cabanypanama.com (booking flow) for the 'reserva hasta el pago' reel.
Layout follows the client's own screen recording of the site (green banner, white header, dark-green
pills/buttons, listing cards, booking card, calendar). Payment screen is a styled recreation."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from lib import ROOT, rgb, GREEN, GREEN_D, LIME_B, WHITE, INK, rounded_mask, cover

RS = 3
SW, SH = 390, 844
G_LIGHT = rgb('EAF5E3'); G_LINE = rgb('E2E8E4'); GREY = rgb('6B7280'); GREY_L = rgb('A3A9B1'); BG = rgb('F5F7F5')
NAVY = rgb('1A1F71'); YAP = rgb('0A5BD7')

@functools.lru_cache(maxsize=128)
def mf(w, size): return ImageFont.truetype(f'{ROOT}/fonts/Montserrat-{w}.ttf', int(round(size * RS)))
def S(v): return int(round(v * RS))

@functools.lru_cache(maxsize=48)
def photo_cached(name, w, h, fx=0.5, fy=0.5):
    return cover(Image.open(f'{ROOT}/site/img/{name}').convert('RGB'), w, h, fx, fy)

class Scr:
    def __init__(self, bg=WHITE):
        self.im = Image.new('RGBA', (S(SW), S(SH)), bg + (255,)); self.d = ImageDraw.Draw(self.im)
    def rr(self, box, r, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], S(r), fill=fill, outline=outline, width=S(width) if outline else 0)
    def text(self, xy, s, w=600, size=14, fill=INK, anchor='la'):
        self.d.text((S(xy[0]), S(xy[1])), s, font=mf(w, size), fill=fill, anchor=anchor)
    def tlen(self, s, w=600, size=14): return mf(w, size).getlength(s) / RS
    def line(self, pts, fill, width=2): self.d.line([(S(x), S(y)) for x, y in pts], fill=fill, width=S(width), joint='curve')
    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse([S(v) for v in box], fill=fill, outline=outline, width=S(width) if outline else 0)
    def photo(self, name, box, r=14, fx=0.5, fy=0.5, dx=0):
        x0, y0, x1, y1 = box
        w, h = S(x1 - x0), S(y1 - y0)
        ph = photo_cached(name, w, h, fx, fy)
        m = rounded_mask(w, h, S(r)) if r else Image.new('L', (w, h), 255)
        self.im.paste(ph, (S(x0) + S(dx), S(y0)), m)
    def shadow_box(self, box, r, blur=10, alpha=40, dy=4):
        x0, y0, x1, y1 = box
        sh = Image.new('L', self.im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([S(x0), S(y0 + dy), S(x1), S(y1 + dy)], S(r), fill=alpha)
        sh = sh.filter(ImageFilter.GaussianBlur(S(blur)))
        blk = Image.new('RGBA', self.im.size, (0, 30, 18, 255)); blk.putalpha(sh)
        self.im.alpha_composite(blk); self.d = ImageDraw.Draw(self.im)
    def logo(self, kind, x, y, width):
        lg = _logo(kind, S(width)); self.im.alpha_composite(lg, (S(x), S(y)))
    def done(self): return self.im

@functools.lru_cache(maxsize=8)
def _logo(kind, width):
    im = Image.open(f'{ROOT}/brand/logo-{kind}.png').convert('RGBA'); im = im.crop(im.getbbox())
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)

# ------------------------------------------------------------------ icons
def icon(c, name, cx, cy, size, col, width=1.9):
    s = size / 2
    L = lambda pts: c.line([(cx + x * s, cy + y * s) for x, y in pts], col, width)
    E = lambda x0, y0, x1, y1: c.ellipse((cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s), outline=col, width=width)
    if name == 'pin':
        L([(0, .95), (-.6, .1), (-.7, -.35), (-.45, -.8), (0, -.95), (.45, -.8), (.7, -.35), (.6, .1), (0, .95)]); E(-.22, -.55, .22, -.11)
    elif name == 'cal':
        c.rr((cx - s * .9, cy - s * .75, cx + s * .9, cy + s * .9), s * .15, outline=col, width=width); L([(-.9, -.3), (.9, -.3)]); L([(-.45, -.95), (-.45, -.6)]); L([(.45, -.95), (.45, -.6)])
    elif name == 'users':
        E(-.75, -.9, -.15, -.3); E(.15, -.9, .75, -.3); L([(-1, .8), (-.85, .1), (-.45, -.1), (-.1, .1), (0, .8)]); L([(0, .8), (.1, .1), (.45, -.1), (.85, .1), (1, .8)])
    elif name == 'search':
        E(-.8, -.8, .35, .35); L([(.25, .25), (.85, .85)])
    elif name == 'heart':
        L([(0, .85), (-.8, .05), (-.85, -.4), (-.55, -.8), (-.15, -.75), (0, -.45), (.15, -.75), (.55, -.8), (.85, -.4), (.8, .05), (0, .85)])
    elif name == 'share':
        L([(0, -.9), (0, .3)]); L([(-.4, -.5), (0, -.9), (.4, -.5)]); L([(-.7, -.1), (-.8, .9), (.8, .9), (.7, -.1)])
    elif name == 'back':
        L([(.35, -.75), (-.4, 0), (.35, .75)])
    elif name == 'check':
        L([(-.65, .05), (-.2, .5), (.7, -.5)])
    elif name == 'lock':
        c.rr((cx - s * .75, cy - s * .1, cx + s * .75, cy + s * .9), s * .15, outline=col, width=width)
        L([(-.45, -.1), (-.45, -.45), (-.3, -.8), (0, -.92), (.3, -.8), (.45, -.45), (.45, -.1)])
    elif name == 'kitchen':
        c.rr((cx - s * .9, cy - s * .55, cx + s * .9, cy + s * .9), s * .12, outline=col, width=width)
        L([(-.9, -.05), (.9, -.05)]); E(-.55, -.95, -.15, -.6); E(.15, -.95, .55, -.6)
    elif name == 'snow':
        for a in range(3):
            an = a * math.pi / 3; dx, dy = math.cos(an), math.sin(an)
            L([(-dx * .9, -dy * .9), (dx * .9, dy * .9)])
    elif name == 'balcony':
        L([(-.95, -.2), (.95, -.2)]); L([(-.95, .9), (.95, .9)])
        for x in (-.65, -.22, .22, .65): L([(x, -.2), (x, .9)])
        L([(-.5, -.2), (-.5, -.85), (.5, -.85), (.5, -.2)])
    elif name == 'fire':
        L([(0, -.95), (.45, -.3), (.5, .25), (.2, .7), (-.2, .7), (-.5, .25), (-.45, -.3), (0, -.95)]); L([(-.8, .9), (.8, .9)])
    elif name == 'tv':
        c.rr((cx - s * .95, cy - s * .7, cx + s * .95, cy + s * .55), s * .1, outline=col, width=width); L([(-.4, .9), (.4, .9)])
    elif name == 'car':
        c.rr((cx - s * .95, cy - s * .15, cx + s * .95, cy + s * .6), s * .2, outline=col, width=width)
        L([(-.65, -.15), (-.4, -.7), (.4, -.7), (.65, -.15)]); E(-.7, .45, -.3, .85); E(.3, .45, .7, .85)
    elif name == 'card':
        c.rr((cx - s * .95, cy - s * .65, cx + s * .95, cy + s * .65), s * .15, outline=col, width=width); L([(-.95, -.25), (.95, -.25)]); L([(-.6, .3), (-.1, .3)])
    elif name == 'phone':
        c.rr((cx - s * .5, cy - s * .95, cx + s * .5, cy + s * .95), s * .2, outline=col, width=width); L([(-.15, .7), (.15, .7)])
    elif name == 'user':
        E(-.4, -.95, .4, -.15); L([(-.85, .9), (-.7, .35), (-.3, .1), (.3, .1), (.7, .35), (.85, .9)])
    elif name == 'mail':
        c.rr((cx - s * .95, cy - s * .65, cx + s * .95, cy + s * .65), s * .15, outline=col, width=width); L([(-.95, -.6), (0, .1), (.95, -.6)])
    elif name == 'star':
        pts = []
        for k in range(11):
            r = 1 if k % 2 == 0 else .45; a = -math.pi / 2 + k * math.pi / 5
            pts.append((math.cos(a) * r * .95, math.sin(a) * r * .95))
        L(pts)

def new_badge(c, x, y):
    c.rr((x, y, x + 64, y + 20), 10, fill=LIME_B + (255,))
    icon(c, 'star', x + 13, y + 10, 10, GREEN + (255,), 1.4)
    c.text((x + 22, y + 10), 'Nuevo', 700, 10, GREEN + (255,), 'lm')

# ------------------------------------------------------------------ chrome
def chrome(c, url='cabanypanama.com', focus=False, caret=False):
    c.rr((0, 0, SW, 96), 0, fill=rgb('F2F2F4') + (255,))
    c.text((32, 24), '9:41', 700, 15, INK + (255,), 'lm')
    for k in range(4): c.rr((300 + k * 5, 28 - k * 2.5, 303 + k * 5, 32), 1, fill=INK + (255,))
    c.rr((326, 19, 350, 30), 3, outline=INK + (255,), width=1.2); c.rr((328, 21, 344, 28), 2, fill=INK + (255,))
    c.rr((14, 46, SW - 14, 84), 12, fill=WHITE + (255,), outline=(LIME_B if focus else G_LINE) + (255,), width=2 if focus else 1)
    tw = c.tlen(url, 600, 14)
    x0 = SW / 2 - tw / 2 if not focus else 44
    if not focus: icon(c, 'lock', x0 - 14, 65, 11, GREY + (255,), 1.5)
    c.text((x0, 65), url, 600, 14, INK + (255,), 'lm')
    if caret: c.line([(x0 + tw + 2, 56), (x0 + tw + 2, 74)], rgb('1D6FE8') + (255,), 1.8)

def site_header(c, y=96):
    c.rr((0, y, SW, y + 26), 0, fill=GREEN + (255,))
    c.text((SW / 2, y + 13), 'Descubre, reserva y vive Tierras Altas.', 600, 10.5, WHITE + (235,), 'mm')
    c.rr((0, y + 26, SW, y + 82), 0, fill=WHITE + (255,))
    c.logo('green', 18, y + 38, 96)
    for k, ic in enumerate(['search', 'user']):
        cx = SW - 66 + k * 36
        c.ellipse((cx - 14, y + 40, cx + 14, y + 68), outline=G_LINE + (255,), width=1.2)
        icon(c, ic, cx, y + 54, 11, INK + (255,), 1.5)
    c.line([(0, y + 82), (SW, y + 82)], G_LINE + (255,), 1)
    return y + 82

def bottom_nav(c, active=0):
    y = SH - 72
    c.rr((0, y, SW, SH), 0, fill=WHITE + (255,)); c.line([(0, y), (SW, y)], G_LINE + (255,), 1)
    for k, (ic, lab) in enumerate([('search', 'Explorar'), ('pin', 'Tours'), ('heart', 'Favoritos'), ('user', 'Acceder')]):
        cx = 48 + k * 98; col = (GREEN if k == active else GREY) + (255,)
        icon(c, ic, cx, y + 24, 16, col, 1.7); c.text((cx, y + 46), lab, 600, 9.5, col, 'mm')

# ------------------------------------------------------------------ screens
@functools.lru_cache(maxsize=40)
def s_url(n):
    c = Scr(WHITE)
    url = 'cabanypanama.com'[:n]
    chrome(c, url if n else 'Buscar o escribir sitio web', focus=True, caret=True)
    for k, (a, b) in enumerate([('cabanypanama.com', 'Cabany | Descubre, reserva y vive Tierras Altas'), ]):
        if n >= 4:
            c.rr((14, 100, SW - 14, 160), 12, fill=BG + (255,))
            icon(c, 'search', 36, 130, 14, GREY + (255,), 1.6)
            c.text((56, 120), a, 700, 13.5, INK + (255,), 'lm'); c.text((56, 141), b, 500, 11, GREY + (255,), 'lm')
    # keyboard
    ky = SH - 290
    c.rr((0, ky, SW, SH), 0, fill=rgb('D2D5DB') + (255,))
    rows = ['qwertyuiop', 'asdfghjklñ', 'zxcvbnm']
    for r, row in enumerate(rows):
        kw = 33.5; x0 = (SW - len(row) * (kw + 4.4)) / 2
        for k, ch in enumerate(row):
            x = x0 + k * (kw + 4.4); y = ky + 14 + r * 56
            hit = n > 0 and n <= 16 and 'cabanypanama.com'[n - 1] == ch
            c.rr((x, y, x + kw, y + 44), 6, fill=(LIME_B if hit else WHITE) + (255,))
            c.text((x + kw / 2, y + 22), ch, 500, 18, INK + (255,), 'mm')
    c.rr((96, ky + 182, 294, ky + 226), 6, fill=WHITE + (255,)); c.text((195, ky + 204), 'espacio', 500, 14, INK + (255,), 'mm')
    c.rr((300, ky + 182, 380, ky + 226), 6, fill=rgb('1D6FE8') + (255,)); c.text((340, ky + 204), 'ir', 700, 15, WHITE + (255,), 'mm')
    return c.done()

SEARCH = [('pin', 'Dónde', '¿A dónde vas?', 'Boquete, Chiriquí'), ('cal', 'Fechas', 'Agrega fechas', '19 dic – 21 dic'), ('users', 'Huéspedes', '¿Cuántos van?', '2 huéspedes')]
@functools.lru_cache(maxsize=40)
def s_home(filled, hl, pressed, typed=99):
    c = Scr(WHITE); chrome(c); y = site_header(c)
    c.photo('verde_vista.jpg', (0, y, SW, y + 250), 0, 0.5, 0.55)
    sh = Image.new('RGBA', (S(SW), S(250)), (0, 24, 14, 110)); c.im.alpha_composite(sh, (0, S(y))); c.d = ImageDraw.Draw(c.im)
    c.text((SW / 2, y + 46), 'Descubre. Reserva.', 800, 24, WHITE + (255,), 'mm')
    c.text((SW / 2, y + 76), 'Vive Panamá', 800, 24, LIME_B + (255,), 'mm')
    cy = y + 112
    c.shadow_box((16, cy, SW - 16, cy + 268), 22, 12, 70, 6)
    c.rr((16, cy, SW - 16, cy + 268), 22, fill=WHITE + (255,))
    for k, (ic, lab, ph, val) in enumerate(SEARCH):
        fy = cy + 16 + k * 62
        on = k < filled
        c.rr((30, fy, SW - 30, fy + 52), 14, fill=(G_LIGHT if k == hl else BG) + (255,), outline=(LIME_B if k == hl else G_LINE) + (255,), width=2.4 if k == hl else 1)
        icon(c, ic, 54, fy + 26, 15, GREEN + (255,), 1.8)
        c.text((76, fy + 16), lab, 700, 10, GREY + (255,), 'lm')
        v = val if on else ph
        if on and k == 0 and typed < len(val): v = val[:typed]
        c.text((76, fy + 35), v, 700 if on else 500, 14, (INK if on else GREY_L) + (255,), 'lm')
        if on: c.ellipse((SW - 62, fy + 16, SW - 42, fy + 36), fill=LIME_B + (255,)); icon(c, 'check', SW - 52, fy + 26, 9, GREEN + (255,), 1.8)
    by = cy + 206
    c.rr((30, by, SW - 30, by + 48), 24, fill=(rgb('0E5A3C') if pressed else GREEN) + (255,))
    icon(c, 'search', 168, by + 24, 14, WHITE + (255,), 2); c.text((186, by + 24), 'Buscar', 700, 15, WHITE + (255,), 'lm')
    py = cy + 290
    for k, lab in enumerate(['Todos', 'Cabañas', 'Casas', 'Hoteles']):
        x = 16 + sum(c.tlen(l, 700, 12) + 40 for l in ['Todos', 'Cabañas', 'Casas', 'Hoteles'][:k])
        w = c.tlen(lab, 700, 12) + 30
        c.rr((x, py, x + w, py + 32), 16, fill=(GREEN if k == 0 else WHITE) + (255,), outline=None if k == 0 else G_LINE + (255,), width=1)
        c.text((x + w / 2, py + 16), lab, 700, 12, (WHITE if k == 0 else INK) + (255,), 'mm')
    c.text((16, py + 58), 'Populares en Tierras Altas', 800, 15, INK + (255,), 'lm')
    for k, (img, nm, pr) in enumerate([('verde_ext.jpg', 'Cabaña Mirador Verde', '$120'), ('IMG_3244.jpg', 'Luxury Canyon Suites', '$150')]):
        x = 16 + k * 186
        c.photo(img, (x, py + 76, x + 172, py + 160), 12, 0.5, 0.45)
    bottom_nav(c, 0)
    return c.done()

RESULTS = [('verde_ext.jpg', 'Cabaña Mirador Verde', 'Boquete, Chiriquí', '$120', True, 0.5, 0.42),
           ('IMG_3244.jpg', 'Luxury Canyon Suites', 'Alto Boquete', '$150', False, 0.5, 0.6),
           ('IMG_3047.jpg', 'Luxury Canyon Suites · Jacuzzi', 'Alto Boquete', '$150', False, 0.5, 0.5)]
@functools.lru_cache(maxsize=40)
def s_results(hl, pressed, heart):
    c = Scr(WHITE); chrome(c); y = site_header(c)
    c.rr((16, y + 12, SW - 16, y + 52), 20, fill=BG + (255,), outline=G_LINE + (255,), width=1)
    icon(c, 'search', 38, y + 32, 13, GREEN + (255,), 1.8)
    c.text((56, y + 32), 'Boquete · 19–21 dic · 2 huéspedes', 700, 12, INK + (255,), 'lm')
    c.text((16, y + 74), '8 alojamientos disponibles', 800, 16, INK + (255,), 'lm')
    yy = y + 94
    for k, (img, name, loc, price, new, fx, fy) in enumerate(RESULTS):
        h_img = 196
        box = (16, yy, SW - 16, yy + h_img)
        if k == 0 and hl > 0:
            g = int(255 * hl)
            c.rr((box[0] - 6, box[1] - 6, box[2] + 6, yy + h_img + 82), 24, outline=LIME_B + (g,), width=4)
        c.photo(img, box, 18, fx, fy)
        c.rr((28, yy + 12, 96, yy + 36), 12, fill=WHITE + (240,)); c.text((62, yy + 24), 'Cabaña' if k == 0 else 'Hotel', 700, 11, GREEN + (255,), 'mm')
        hx, hy = SW - 44, yy + 26
        c.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=WHITE + (235,))
        if k == 0 and heart:
            hc = rgb('E0245E')
            for dd in (0.0, 0.25, 0.5): icon(c, 'heart', hx, hy + 1, 15 - dd * 8, hc + (255,), 2.6)
        icon(c, 'heart', hx, hy + 1, 15, (rgb('E0245E') if (k == 0 and heart) else INK) + (255,), 1.7)
        c.text((20, yy + h_img + 20), name, 800, 15, INK + (255,), 'lm')
        if new:
            nx = 20 + c.tlen(name, 800, 15) + 10
            new_badge(c, nx, yy + h_img + 10)
        icon(c, 'pin', 26, yy + h_img + 42, 11, GREY + (255,), 1.5); c.text((36, yy + h_img + 42), loc, 500, 12, GREY + (255,), 'lm')
        c.text((20, yy + h_img + 64), price, 800, 15, INK + (255,), 'lm'); c.text((20 + c.tlen(price, 800, 15) + 4, yy + h_img + 64), '/ noche', 500, 12, GREY + (255,), 'lm')
        yy += h_img + 96
    bottom_nav(c, 0)
    return c.done()

PHOTOS = ['verde_ext.jpg', 'verde_comedor.jpg', 'verde_cocina.jpg', 'verde_habitacion.jpg', 'verde_balcon.jpg', 'verde_vista.jpg']
AMEN = [('kitchen', 'Cocina equipada'), ('snow', 'Aire acondicionado'), ('balcony', 'Balcón con vista a la cordillera'),
        ('fire', 'Área de fogata'), ('tv', 'TV'), ('car', 'Estacionamiento')]
@functools.lru_cache(maxsize=80)
def s_listing(idx_q, n_amen, hl_amen, scroll_q, btn_pressed):
    """idx_q: carousel position*20 (float index quantized); scroll_q: page scroll in px/4."""
    idx = idx_q / 20.0; scroll = scroll_q * 4
    c = Scr(WHITE)
    page = Scr(WHITE)  # draw page on its own canvas, then paste with scroll
    ph_h = 300
    i0 = int(math.floor(idx)); fr = idx - i0
    for j in (i0, i0 + 1):
        if 0 <= j < len(PHOTOS):
            dx = (j - idx) * SW
            if -SW < dx < SW: page.photo(PHOTOS[j], (0, 0, SW, ph_h), 0, 0.5, 0.45, dx)
    for k, ic in enumerate(['back', 'share', 'heart']):
        cx = 34 if k == 0 else SW - 84 + (k - 1) * 46
        page.ellipse((cx - 17, 16, cx + 17, 50), fill=WHITE + (240,)); icon(page, ic, cx, 33, 13, INK + (255,), 1.8)
    cur = int(round(idx)) + 1
    page.rr((SW - 66, ph_h - 38, SW - 16, ph_h - 14), 12, fill=(0, 0, 0, 150)); page.text((SW - 41, ph_h - 26), f'{cur} / {len(PHOTOS)}', 700, 11, WHITE + (255,), 'mm')
    for k in range(len(PHOTOS)):
        x = SW / 2 - (len(PHOTOS) - 1) * 7 + k * 14
        page.ellipse((x - 3.2, ph_h - 22, x + 3.2, ph_h - 15.6), fill=(WHITE + (255,)) if k == cur - 1 else (255, 255, 255, 130))
    y = ph_h + 22
    page.text((20, y + 4), 'Cabaña Mirador Verde', 800, 22, INK + (255,), 'lm')
    new_badge(page, 20, y + 26)
    icon(page, 'pin', 98, y + 36, 11, GREY + (255,), 1.5); page.text((108, y + 36), 'Boquete, Chiriquí', 600, 12, GREY + (255,), 'lm')
    page.rr((20, y + 58, SW - 20, y + 96), 12, fill=G_LIGHT + (255,))
    icon(page, 'car', 42, y + 77, 14, GREEN + (255,), 1.6); page.text((60, y + 77), 'A solo 10 min del parque de Boquete', 700, 12, GREEN + (255,), 'lm')
    page.line([(20, y + 114), (SW - 20, y + 114)], G_LINE + (255,), 1)
    page.text((20, y + 138), 'Lo que ofrece este lugar', 800, 16, INK + (255,), 'lm')
    for k, (ic, lab) in enumerate(AMEN):
        ay = y + 172 + k * 44
        if k < n_amen:
            if k == hl_amen: page.rr((12, ay - 19, SW - 12, ay + 19), 12, fill=G_LIGHT + (255,), outline=LIME_B + (255,), width=2)
            icon(page, ic, 40, ay, 16, GREEN + (255,), 1.7); page.text((64, ay), lab, 600, 13.5, INK + (255,), 'lm')
    pim = page.im.crop((0, S(scroll), S(SW), S(scroll + SH - 96 - 78)))
    c.im.paste(pim, (0, S(96)))
    c.d = ImageDraw.Draw(c.im); chrome(c)
    by = SH - 78
    c.rr((0, by, SW, SH), 0, fill=WHITE + (255,)); c.line([(0, by), (SW, by)], G_LINE + (255,), 1)
    c.text((20, by + 28), '$120', 800, 18, INK + (255,), 'lm'); c.text((20 + c.tlen('$120', 800, 18) + 4, by + 29), '/ noche', 500, 12, GREY + (255,), 'lm')
    icon(c, 'star', 26, by + 50, 10, GREY + (255,), 1.3); c.text((34, by + 50), 'Nuevo · Boquete', 600, 11, GREY + (255,), 'lm')
    c.rr((SW - 156, by + 16, SW - 18, by + 62), 23, fill=(LIME_B if btn_pressed else GREEN) + (255,))
    c.text((SW - 87, by + 39), 'Reservar', 800, 15, (GREEN if btn_pressed else WHITE) + (255,), 'mm')
    return c.done()

def _cal(c, x0, y0, w, start, end, pick):
    c.text((x0 + w / 2, y0 + 10), 'diciembre 2026', 800, 15, INK + (255,), 'mm')
    icon(c, 'back', x0 + 14, y0 + 10, 12, GREY + (255,), 1.8)
    cw = w / 7
    for k, dname in enumerate(['Lu', 'Ma', 'Mi', 'Ju', 'Vi', 'Sá', 'Do']):
        c.text((x0 + cw * (k + .5), y0 + 40), dname, 600, 10.5, GREY + (255,), 'mm')
    first = 1  # Dec 1 2026 = Tuesday -> column 1
    for d_ in range(1, 32):
        pos = first + d_ - 1; col, row = pos % 7, pos // 7
        cx = x0 + cw * (col + .5); cy = y0 + 68 + row * 38
        if start and end and start < d_ < end:
            c.rr((cx - cw / 2, cy - 16, cx + cw / 2, cy + 16), 0, fill=G_LIGHT + (255,))
        if (start and d_ == start) or (end and d_ == end):
            if start and end:
                if d_ == start: c.rr((cx, cy - 16, cx + cw / 2, cy + 16), 0, fill=G_LIGHT + (255,))
                else: c.rr((cx - cw / 2, cy - 16, cx, cy + 16), 0, fill=G_LIGHT + (255,))
            c.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), fill=GREEN + (255,))
            c.text((cx, cy), str(d_), 800, 13, WHITE + (255,), 'mm')
        else:
            past = d_ < 15
            c.text((cx, cy), str(d_), 600, 13, (GREY_L if past else INK) + (255,), 'mm')
        if d_ == pick:
            c.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), outline=LIME_B + (255,), width=2.5)

@functools.lru_cache(maxsize=60)
def s_booking(n_dates, guests, total_q, pressed, hl):
    """hl: 0 dates, 1 guests, 2 total"""
    c = Scr(rgb('7A7F7C'))
    chrome(c)
    c.rr((0, 120, SW, SH + 30), 26, fill=WHITE + (255,))
    c.rr((SW / 2 - 22, 130, SW / 2 + 22, 135), 3, fill=G_LINE + (255,))
    c.text((20, 160), '$120', 800, 20, INK + (255,), 'lm'); c.text((20 + c.tlen('$120', 800, 20) + 4, 161), '/ noche', 500, 13, GREY + (255,), 'lm')
    by = 182
    c.rr((20, by, SW - 20, by + 58), 14, outline=(LIME_B if hl == 0 else G_LINE) + (255,), width=2.4 if hl == 0 else 1.2)
    c.line([(SW / 2, by), (SW / 2, by + 58)], G_LINE + (255,), 1)
    for k, (lab, val) in enumerate([('LLEGADA', '19 dic'), ('SALIDA', '21 dic')]):
        x = 34 + k * (SW / 2 - 20)
        c.text((x, by + 18), lab, 800, 9.5, INK + (255,), 'lm')
        on = n_dates > k
        c.text((x, by + 39), val if on else 'Agrega fecha', 700 if on else 500, 13.5, (INK if on else GREY_L) + (255,), 'lm')
    start = 19 if n_dates >= 1 else None; end = 21 if n_dates >= 2 else None
    _cal(c, 22, by + 76, SW - 44, start, end, 19 if n_dates == 1 else (21 if n_dates == 2 else None))
    gy = by + 340
    c.rr((20, gy, SW - 20, gy + 60), 14, outline=(LIME_B if hl == 1 else G_LINE) + (255,), width=2.4 if hl == 1 else 1.2)
    c.text((36, gy + 20), 'Adultos', 700, 14, INK + (255,), 'lm'); c.text((36, gy + 40), 'Más de 13 años', 500, 11, GREY + (255,), 'lm')
    for k, sym in enumerate(['−', '+']):
        cx = SW - 132 + k * 84
        c.ellipse((cx - 16, gy + 14, cx + 16, gy + 46), outline=(GREEN if k == 1 else G_LINE) + (255,), width=1.5)
        c.text((cx, gy + 29), sym, 600, 18, (GREEN if k == 1 else GREY_L) + (255,), 'mm')
    c.text((SW - 90, gy + 30), str(guests), 800, 16, INK + (255,), 'mm')
    ty = gy + 78
    tot = total_q / 2.0
    if n_dates >= 2 and total_q >= 0:
        if hl == 2: c.rr((14, ty - 8, SW - 14, ty + 72), 14, fill=G_LIGHT + (255,), outline=LIME_B + (255,), width=2)
        c.text((24, ty + 12), '$120 x 2 noches', 500, 13, GREY + (255,), 'lm'); c.text((SW - 24, ty + 12), f'${tot:,.2f}', 600, 13, GREY + (255,), 'rm')
        c.text((24, ty + 46), 'Total', 800, 16, INK + (255,), 'lm'); c.text((SW - 24, ty + 46), f'${tot:,.2f} USD', 800, 16, INK + (255,), 'rm')
    b2 = SH - 96
    c.rr((20, b2, SW - 20, b2 + 52), 26, fill=(LIME_B if pressed else GREEN) + (255,))
    c.text((SW / 2, b2 + 26), 'Reservar', 800, 16, (GREEN if pressed else WHITE) + (255,), 'mm')
    return c.done()

@functools.lru_cache(maxsize=80)
def s_checkout(n_data, sel, n_card, n_phone, pay_state, spin_q, scroll_q):
    """sel: -1 none, 0 visa, 1 yappy; pay_state 0 idle, 1 pressed, 2 loading"""
    scroll = scroll_q * 4
    page = Scr(BG)
    y = 14
    page.text((20, y + 14), 'Confirma y paga', 800, 22, INK + (255,), 'lm')
    y += 44
    page.rr((16, y, SW - 16, y + 104), 18, fill=WHITE + (255,), outline=G_LINE + (255,), width=1)
    page.photo('verde_ext.jpg', (28, y + 12, 108, y + 92), 12, 0.5, 0.42)
    page.text((122, y + 26), 'Cabaña Mirador Verde', 800, 14, INK + (255,), 'lm')
    page.text((122, y + 48), '19 – 21 dic · 2 noches', 600, 12, GREY + (255,), 'lm')
    page.text((122, y + 68), '2 huéspedes', 600, 12, GREY + (255,), 'lm')
    page.text((SW - 30, y + 88), 'Total  $240.00', 800, 13, GREEN + (255,), 'rm')
    y += 120
    page.text((20, y + 10), 'Tus datos', 800, 15, INK + (255,), 'lm'); y += 26
    page.rr((16, y, SW - 16, y + 132), 18, fill=WHITE + (255,), outline=G_LINE + (255,), width=1)
    for k, (ic, val) in enumerate([('user', 'Juan Pérez'), ('mail', 'juan@correo.com'), ('phone', '+507 6123-4567')]):
        ry = y + 24 + k * 42
        icon(page, ic, 40, ry, 13, GREY + (255,), 1.5); page.text((60, ry), val, 600, 13, INK + (255,), 'lm')
        if k < n_data:
            page.ellipse((SW - 52, ry - 10, SW - 32, ry + 10), fill=LIME_B + (255,)); icon(page, 'check', SW - 42, ry, 9, GREEN + (255,), 1.8)
    y += 148
    page.text((20, y + 10), 'Elige cómo pagar', 800, 15, INK + (255,), 'lm'); y += 26
    for k in range(2):
        on = sel == k
        hh = 62
        if on: hh = 62 + (150 if k == 0 else 116)
        page.rr((16, y, SW - 16, y + hh), 18, fill=WHITE + (255,), outline=(GREEN if on else G_LINE) + (255,), width=2.2 if on else 1)
        page.ellipse((30, y + 21, 50, y + 41), outline=(GREEN if on else GREY_L) + (255,), width=2)
        if on: page.ellipse((35, y + 26, 45, y + 36), fill=GREEN + (255,))
        if k == 0:
            page.text((62, y + 22), 'Tarjeta de crédito o débito', 700, 13, INK + (255,), 'lm')
            page.text((62, y + 42), 'Pago seguro', 500, 11, GREY + (255,), 'lm')
            page.rr((SW - 92, y + 18, SW - 32, y + 44), 6, fill=WHITE + (255,), outline=G_LINE + (255,), width=1)
            page.d.text((S(SW - 62), S(y + 31)), 'VISA', font=ImageFont.truetype(f'{ROOT}/fonts/Poppins-900Italic.ttf', S(15)), fill=NAVY + (255,), anchor='mm')
            if on:
                num = '4821 5530 1290 7743'; shown = num[:n_card]
                fy = y + 70
                page.rr((30, fy, SW - 30, fy + 40), 10, fill=BG + (255,), outline=G_LINE + (255,), width=1)
                icon(page, 'card', 50, fy + 20, 14, GREY + (255,), 1.5)
                page.text((70, fy + 20), shown if shown else 'Número de tarjeta', 700 if shown else 500, 13, (INK if shown else GREY_L) + (255,), 'lm')
                for j, (lab, v) in enumerate([('MM/AA', '08/29'), ('CVV', '•••')]):
                    x0 = 30 + j * ((SW - 60) / 2 + 4); x1 = x0 + (SW - 60) / 2 - 4
                    page.rr((x0, fy + 50, x1, fy + 90), 10, fill=BG + (255,), outline=G_LINE + (255,), width=1)
                    filled = n_card >= 19
                    page.text((x0 + 14, fy + 70), v if filled else lab, 700 if filled else 500, 13, (INK if filled else GREY_L) + (255,), 'lm')
        else:
            page.rr((62, y + 17, 90, y + 45), 8, fill=YAP + (255,))
            icon(page, 'phone', 76, y + 31, 13, WHITE + (255,), 1.6)
            page.text((100, y + 22), 'Yappy', 800, 14, INK + (255,), 'lm')
            page.text((100, y + 42), 'Paga desde tu celular', 500, 11, GREY + (255,), 'lm')
            if on:
                ph = '6123-4567'; shown = ph[:n_phone]
                fy = y + 70
                page.rr((30, fy, SW - 30, fy + 40), 10, fill=BG + (255,), outline=G_LINE + (255,), width=1)
                page.text((44, fy + 20), '+507', 700, 13, GREY + (255,), 'lm')
                page.text((86, fy + 20), shown if shown else 'Número de celular', 700 if shown else 500, 13, (INK if shown else GREY_L) + (255,), 'lm')
                page.text((30, fy + 60), 'Recibirás la solicitud de pago en tu app Yappy.', 500, 10.5, GREY + (255,), 'lm')
        y += hh + 12
    c = Scr(BG)
    pim = page.im.crop((0, S(scroll), S(SW), S(scroll + SH - 96 - 92)))
    c.im.paste(pim, (0, S(96))); c.d = ImageDraw.Draw(c.im); chrome(c)
    by = SH - 92
    c.rr((0, by, SW, SH), 0, fill=WHITE + (255,)); c.line([(0, by), (SW, by)], G_LINE + (255,), 1)
    col = LIME_B if pay_state == 1 else GREEN
    c.rr((20, by + 16, SW - 20, by + 66), 25, fill=col + (255,))
    if pay_state == 2:
        a0 = spin_q * 24
        c.d.arc([S(SW / 2 - 12), S(by + 29), S(SW / 2 + 12), S(by + 53)], a0, a0 + 270, fill=WHITE + (255,), width=S(3))
    else:
        icon(c, 'lock', SW / 2 - 64, by + 41, 12, ((GREEN if pay_state == 1 else WHITE)) + (255,), 1.7)
        c.text((SW / 2 + 8, by + 41), 'Pagar $240.00', 800, 15, (GREEN if pay_state == 1 else WHITE) + (255,), 'mm')
    c.text((SW / 2, by + 80), 'Pago procesado de forma segura', 500, 9.5, GREY + (255,), 'mm')
    return c.done()

@functools.lru_cache(maxsize=40)
def s_success(p_q, method):
    p = p_q / 20.0
    c = Scr(WHITE); chrome(c)
    cx, cy = SW / 2, 260
    r = 58 * min(1, 0.4 + 0.6 * p * 1.4)
    c.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16), fill=G_LIGHT + (255,))
    c.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN + (255,))
    if p > 0.3:
        q = min(1, (p - 0.3) / 0.4)
        pts = [(-.45, .02), (-.12, .34), (.48, -.3)]
        seg = [(cx + x * r, cy + y * r) for x, y in pts]
        L1 = q * 2
        if L1 <= 1: c.line([seg[0], (seg[0][0] + (seg[1][0] - seg[0][0]) * L1, seg[0][1] + (seg[1][1] - seg[0][1]) * L1)], LIME_B + (255,), 8)
        else:
            c.line([seg[0], seg[1]], LIME_B + (255,), 8); k = L1 - 1
            c.line([seg[1], (seg[1][0] + (seg[2][0] - seg[1][0]) * k, seg[1][1] + (seg[2][1] - seg[1][1]) * k)], LIME_B + (255,), 8)
    c.text((SW / 2, 372), '¡Reserva confirmada!', 800, 24, INK + (255,), 'mm')
    c.text((SW / 2, 402), 'Te enviamos los detalles a tu correo.', 500, 12.5, GREY + (255,), 'mm')
    y = 432
    c.rr((20, y, SW - 20, y + 210), 18, fill=BG + (255,), outline=G_LINE + (255,), width=1)
    c.photo('verde_ext.jpg', (34, y + 14, 110, y + 90), 12, 0.5, 0.42)
    c.text((124, y + 36), 'Cabaña Mirador Verde', 800, 14, INK + (255,), 'lm')
    c.text((124, y + 60), 'Boquete, Chiriquí', 600, 12, GREY + (255,), 'lm')
    rows = [('Fechas', '19 – 21 dic 2026'), ('Huéspedes', '2 adultos'), ('Pagado con', 'Yappy' if method == 1 else 'Tarjeta Visa'), ('Total', '$240.00 USD')]
    for k, (a, b) in enumerate(rows):
        ry = y + 112 + k * 24
        c.text((34, ry), a, 500, 12, GREY + (255,), 'lm'); c.text((SW - 34, ry), b, 800 if k == 3 else 700, 12.5, (GREEN if k == 3 else INK) + (255,), 'rm')
    c.rr((20, y + 232, SW - 20, y + 282), 25, fill=GREEN + (255,)); c.text((SW / 2, y + 257), 'Ver mi reserva', 800, 15, WHITE + (255,), 'mm')
    c.text((SW / 2, y + 306), 'Código de reserva: CBY-48217', 600, 11, GREY + (255,), 'mm')
    return c.done()

@functools.lru_cache(maxsize=4)
def yappy_notif():
    w, h = 340, 86
    im = Image.new('RGBA', (S(w), S(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S(w) - 1, S(h) - 1], S(22), fill=(250, 250, 252, 248))
    d.rounded_rectangle([S(14), S(18), S(64), S(68)], S(12), fill=YAP + (255,))
    c = Scr.__new__(Scr); c.im = im; c.d = d
    icon(c, 'phone', 39, 43, 22, WHITE + (255,), 2.2)
    d.text((S(78), S(26)), 'Yappy', font=mf(800, 13), fill=INK + (255,), anchor='lm')
    d.text((S(w - 16), S(26)), 'ahora', font=mf(500, 11), fill=GREY + (255,), anchor='rm')
    d.text((S(78), S(46)), 'Solicitud de pago: $240.00', font=mf(700, 12.5), fill=INK + (255,), anchor='lm')
    d.text((S(78), S(64)), 'Cabany Panamá · Toca para aprobar', font=mf(500, 11), fill=GREY + (255,), anchor='lm')
    return im

@functools.lru_cache(maxsize=4)
def confirm_notif():
    w, h = 340, 86
    im = Image.new('RGBA', (S(w), S(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S(w) - 1, S(h) - 1], S(22), fill=(250, 250, 252, 248))
    d.rounded_rectangle([S(14), S(18), S(64), S(68)], S(12), fill=GREEN + (255,))
    lg = _logo('white', S(44)); im.alpha_composite(lg, (S(17), S(43) - lg.height // 2))
    d.text((S(78), S(26)), 'Cabany', font=mf(800, 13), fill=INK + (255,), anchor='lm')
    d.text((S(w - 16), S(26)), 'ahora', font=mf(500, 11), fill=GREY + (255,), anchor='rm')
    d.text((S(78), S(46)), '¡Tu reserva está confirmada!', font=mf(700, 12.5), fill=INK + (255,), anchor='lm')
    d.text((S(78), S(64)), 'Cabaña Mirador Verde · 19–21 dic', font=mf(500, 11), fill=GREY + (255,), anchor='lm')
    return im

"""Desktop host panel for the YouTube registration tutorial (based on the client's official 'Paso 3' graphic),
plus small extra cards. Built on the ui5 canvas helpers (RS = 2)."""
import functools
from PIL import Image, ImageDraw
from lib import rgb, GREEN, LIME_B, WHITE, INK, rounded_mask
import ui5 as U
from ui5 import Canvas, icon, S, G_DARK, G_MID, G_LIGHT, G_LINE, GREY, GREY_L, BG

U.GRID[:] = [('IMG_3244.jpg', 'Luxury Canyon Suites', 'Alto Boquete', '$150'), ('IMG_3414.jpg', 'Suite Jacuzzi', 'Alto Boquete', '$180'),
             ('caba_a_alpina.webp', 'Cabaña Brisas del Volcán', 'Volcán, Chiriquí', 'B/. 120'), ('IMG_3058.jpg', 'Villa Piscina', 'Boquete', '$95')]

PW, PH = 1200, 760          # logical panel size
SB = 232                    # sidebar width
TOP = 48 + 64               # chrome + main title bar
MENU = [('home', 'Inicio'), ('plus', 'Publicar propiedad'), ('home', 'Mis propiedades'), ('cal', 'Reservas'),
        ('mail', 'Mensajes'), ('user', 'Mi cuenta'), ('phone', 'Soporte')]
MENU_Y0, MENU_DY = 178, 50
NAME = 'Cabaña Brisas del Volcán'
LOC = 'Volcán, Chiriquí'
DESC = ['Acogedora cabaña en Tierras Altas, ideal', 'para familias y grupos. Rodeada de naturaleza', 'y con una hermosa vista.']
CAP = 'Hasta 8 personas'
PRICE = 'B/. 120.00'
SERV = ['Wi-Fi', 'Cocina equipada', 'Estacionamiento', 'Piscina', 'Jardín / Áreas verdes', 'Jacuzzi', 'Pet friendly']
PHOTOS = ['verde_ext.jpg', 'verde_habitacion.jpg', 'verde_comedor.jpg', 'verde_vista.jpg']
AV_DAYS = [d for d in range(1, 32) if d >= 4]          # days marked available, in order
FORM_H = 960

def menu_pt(k):
    return SB / 2, MENU_Y0 + k * MENU_DY

# content-space y centres (main area, before scroll) used for camera targets
SEC = {'name': 66, 'desc': 172, 'cap': 278, 'serv': 372, 'photos': 510, 'avail': 720, 'buttons': 898}
def sec_pt(sec, scroll):
    xs = {'name': SB + 250, 'desc': SB + 485, 'cap': SB + 250, 'serv': SB + 470, 'photos': SB + 420, 'avail': SB + 300, 'buttons': SB + 700}
    return xs[sec], TOP + SEC[sec] - scroll

def _chrome(c, url):
    c.rr((0, 0, PW, 48), 22, fill=rgb('E9EDEA') + (255,)); c.rr((0, 24, PW, 48), 0, fill=rgb('E9EDEA') + (255,))
    for k, col in enumerate([rgb('FF5F57'), rgb('FEBC2E'), rgb('28C840')]):
        c.ellipse((20 + k * 22, 17, 34 + k * 22, 31), fill=col + (255,))
    c.rr((300, 9, 900, 39), 15, fill=WHITE + (255,))
    icon(c, 'lock', 322, 24, 13, GREY + (255,), 1.8)
    c.text((338, 24), url, 600, 14, INK + (255,), 'lm')

def _sidebar(c, active, hover, pressed):
    c.rr((0, 48, SB, PH), 0, fill=GREEN + (255,))
    c.rr((0, PH - 30, SB, PH), 22, fill=GREEN + (255,))
    c.logo('white', 34, 70, 150)
    c.text((SB / 2, 132), 'PANEL ANFITRIÓN', 700, 11, LIME_B + (255,), 'mm')
    for k, (ic, name) in enumerate(MENU):
        x, y = menu_pt(k)
        act = k == active
        hl = k == 1 and (hover or pressed)
        if act or hl:
            c.rr((14, y - 21, SB - 14, y + 21), 21, fill=((LIME_B if pressed else rgb('0E5B3D')) if (hl and not act) or pressed else rgb('0E5B3D')) + (255,),
                 outline=LIME_B + (255,), width=2.2 if (hl or act) else 0)
        col = (GREEN if pressed and hl else WHITE) + (255,)
        icon(c, ic, 40, y, 17, col, 2.0)
        c.text((62, y), name, 700 if (act or hl) else 600, 14, col, 'lm')

def _topbar(c, title, icon_name):
    c.rr((SB, 48, PW, TOP), 0, fill=WHITE + (255,))
    c.line([(SB, TOP), (PW, TOP)], G_LINE + (255,), 1.5)
    icon(c, icon_name, SB + 36, 80, 22, GREEN + (255,), 2.2)
    c.text((SB + 60, 80), title, 800, 19, INK + (255,), 'lm')
    c.ellipse((PW - 196, 62, PW - 160, 98), fill=G_LIGHT + (255,))
    c.text((PW - 178, 80), 'JP', 800, 13, GREEN + (255,), 'mm')
    c.text((PW - 148, 80), 'Juan Pérez', 700, 14, INK + (255,), 'lm')

def _home(c, hover, pressed):
    x0 = SB + 40
    c.text((x0, TOP + 52), '¡Hola, Juan!', 800, 26, INK + (255,), 'lm')
    c.text((x0, TOP + 86), 'Bienvenido a tu panel de anfitrión.', 500, 15, GREY + (255,), 'lm')
    cw = (PW - SB - 80 - 40) / 3
    for k, (ic, lab, val) in enumerate([('home', 'Propiedades', '0'), ('cal', 'Reservas', '0'), ('wallet', 'Ingresos', 'B/. 0.00')]):
        bx = x0 + k * (cw + 20)
        c.rr((bx, TOP + 118, bx + cw, TOP + 214), 18, fill=WHITE + (255,), outline=G_LINE + (255,), width=1.5)
        c.rr((bx + 18, TOP + 140, bx + 66, TOP + 188), 14, fill=G_LIGHT + (255,))
        icon(c, ic, bx + 42, TOP + 164, 22, GREEN + (255,), 2.2)
        c.text((bx + 82, TOP + 150), lab, 600, 13, GREY + (255,), 'lm')
        c.text((bx + 82, TOP + 178), val, 800, 22, INK + (255,), 'lm')
    ey0, ey1 = TOP + 244, PH - 40
    c.rr((x0, ey0, PW - 40, ey1), 22, fill=WHITE + (255,), outline=G_LINE + (255,), width=1.5)
    cx = (x0 + PW - 40) / 2
    c.ellipse((cx - 46, ey0 + 40, cx + 46, ey0 + 132), fill=G_LIGHT + (255,))
    icon(c, 'home', cx, ey0 + 86, 46, GREEN + (255,), 3.0)
    c.text((cx, ey0 + 170), 'Aún no tienes propiedades publicadas', 800, 20, INK + (255,), 'mm')
    c.text((cx, ey0 + 202), 'Publica tu primera cabaña y empieza a recibir reservas.', 500, 14, GREY + (255,), 'mm')
    bw = 250; by = ey0 + 240
    if hover or pressed:
        c.rr((cx - bw / 2 - 6, by - 6, cx + bw / 2 + 6, by + 56), 28, outline=LIME_B + (255,), width=3)
    c.rr((cx - bw / 2, by, cx + bw / 2, by + 50), 25, fill=(G_DARK if pressed else GREEN) + (255,))
    icon(c, 'plus', cx - 84, by + 25, 16, WHITE + (255,), 2.4)
    c.text((cx + 10, by + 25), 'Publicar propiedad', 700, 15, WHITE + (255,), 'mm')

def home_btn_pt():
    x0 = SB + 40; cx = (x0 + PW - 40) / 2
    return cx, TOP + 244 + 240 + 25

@functools.lru_cache(maxsize=4)
def _photo_tile(name, w, h):
    from lib import cover, ROOT
    im = cover(Image.open(f'{ROOT}/site/img/{name}').convert('RGB'), S(w), S(h))
    return im

def _form(name_n, loc_n, desc_n, cap_on, price_n, n_serv, n_photos, n_avail, focus, pressed):
    MW = PW - SB
    c = Canvas(MW, FORM_H, bg=BG + (255,), radius=0)
    x0, x1 = 28, MW - 28
    c.rr((x0, 18, x1, FORM_H - 18), 20, fill=WHITE + (255,), outline=G_LINE + (255,), width=1.5)
    L = x0 + 26; R_ = x1 - 26; mid = (L + R_) / 2
    def label(x, y, s): c.text((x, y), s, 700, 13.5, INK + (255,), 'lm')
    def box(bx0, by0, bx1, by1, foc):
        c.rr((bx0, by0, bx1, by1), 12, fill=(rgb('F3FBF1') if foc else WHITE) + (255,), outline=(G_MID if foc else G_LINE) + (255,), width=2.4 if foc else 1.5)
    def caret(x, y0, y1): c.line([(x, y0), (x, y1)], GREEN + (255,), 2)
    # row 1: name + location
    y = 46
    label(L, y, 'Nombre de la cabaña *'); label(mid + 14, y, 'Ubicación *')
    box(L, y + 16, mid - 14, y + 60, focus == 'name'); box(mid + 14, y + 16, R_, y + 60, focus == 'loc')
    s = NAME[:name_n]
    c.text((L + 16, y + 38), s if name_n else 'Ej. Cabaña del Bosque', 600 if name_n else 500, 15, (INK if name_n else GREY_L) + (255,), 'lm')
    if focus == 'name' and name_n < len(NAME): caret(L + 16 + (c.tlen(s, 600, 15) if name_n else 0) + 2, y + 26, y + 50)
    icon(c, 'pin', mid + 34, y + 38, 16, (GREEN if loc_n else GREY_L) + (255,), 2)
    s = LOC[:loc_n]
    c.text((mid + 52, y + 38), s if loc_n else 'Ej. Volcán, Chiriquí', 600 if loc_n else 500, 15, (INK if loc_n else GREY_L) + (255,), 'lm')
    if focus == 'loc' and loc_n < len(LOC): caret(mid + 52 + (c.tlen(s, 600, 15) if loc_n else 0) + 2, y + 26, y + 50)
    # description
    y = 126
    label(L, y, 'Descripción *'); box(L, y + 16, R_, y + 104, focus == 'desc')
    left = desc_n
    for k, ln in enumerate(DESC):
        part = ln[:max(0, left)]; left -= len(ln)
        if part: c.text((L + 16, y + 38 + k * 24), part, 500, 14.5, INK + (255,), 'lm')
        if focus == 'desc' and 0 < len(part) < len(ln): caret(L + 16 + c.tlen(part, 500, 14.5) + 2, y + 28 + k * 24, y + 48 + k * 24)
    if desc_n == 0: c.text((L + 16, y + 38), 'Cuéntales a los viajeros cómo es tu cabaña…', 500, 14.5, GREY_L + (255,), 'lm')
    # capacity + price
    y = 256
    label(L, y, 'Capacidad *'); label(mid + 14, y, 'Precio por noche *')
    box(L, y + 16, mid - 14, y + 60, focus == 'cap'); box(mid + 14, y + 16, R_, y + 60, focus == 'price')
    icon(c, 'users', L + 22, y + 38, 16, (GREEN if cap_on else GREY_L) + (255,), 1.8)
    c.text((L + 42, y + 38), CAP if cap_on else 'Selecciona', 600 if cap_on else 500, 15, (INK if cap_on else GREY_L) + (255,), 'lm')
    c.line([(mid - 44, y + 33), (mid - 37, y + 40), (mid - 30, y + 33)], GREY + (255,), 2)
    icon(c, 'tag', mid + 34, y + 38, 16, (GREEN if price_n else GREY_L) + (255,), 1.8)
    s = PRICE[:price_n]
    c.text((mid + 52, y + 38), s if price_n else 'B/. 0.00', 700 if price_n else 500, 15, (INK if price_n else GREY_L) + (255,), 'lm')
    if focus == 'price' and price_n < len(PRICE): caret(mid + 52 + (c.tlen(s, 700, 15) if price_n else 0) + 2, y + 26, y + 50)
    # services
    y = 346
    label(L, y, 'Servicios / Amenidades *')
    cols_x = [L, L + 190, L + 410, L + 620]
    for k, sv in enumerate(SERV):
        xx = cols_x[k % 4]; yy = y + 20 + (k // 4) * 38
        on = k < n_serv
        c.rr((xx, yy, xx + 22, yy + 22), 6, fill=(G_MID if on else WHITE) + (255,), outline=(G_MID if on else G_LINE) + (255,), width=1.8)
        if on: icon(c, 'check', xx + 11, yy + 11, 12, WHITE + (255,), 2.2)
        c.text((xx + 32, yy + 11), sv, 600, 13.5, (INK if on else GREY) + (255,), 'lm')
    if focus == 'serv': c.rr((L - 12, y - 14, R_ + 12, y + 90), 14, outline=G_MID + (255,), width=2.2)
    # photos
    y = 458
    label(L, y, 'Fotografías *')
    tw, th = 150, 112
    fx = L
    c.rr((fx, y + 18, fx + tw, y + 18 + th), 14, fill=BG + (255,), outline=(G_MID if focus == 'photos' else G_LINE) + (255,), width=2)
    icon(c, 'plus', fx + tw / 2, y + 18 + th / 2 - 12, 22, GREEN + (255,), 2.4)
    c.text((fx + tw / 2, y + 18 + th / 2 + 20), 'Subir fotos', 600, 12.5, GREY + (255,), 'mm')
    for k in range(4):
        xx = fx + (k + 1) * (tw + 16)
        if k < n_photos:
            ph = _photo_tile(PHOTOS[k], tw, th)
            c.im.paste(ph, (S(xx), S(y + 18)), rounded_mask(S(tw), S(th), S(14)))
            c.ellipse((xx + tw - 24, y + 24, xx + tw - 6, y + 42), fill=WHITE + (255,))
            c.line([(xx + tw - 19, y + 29), (xx + tw - 11, y + 37)], INK + (255,), 1.6); c.line([(xx + tw - 11, y + 29), (xx + tw - 19, y + 37)], INK + (255,), 1.6)
        else:
            c.rr((xx, y + 18, xx + tw, y + 18 + th), 14, outline=G_LINE + (255,), width=1.5)
    # availability calendar
    y = 618
    label(L, y, 'Disponibilidad *')
    cx0, cy0, cw_, ch_ = L, y + 18, 420, 236
    c.rr((cx0, cy0, cx0 + cw_, cy0 + ch_), 14, outline=(G_MID if focus == 'avail' else G_LINE) + (255,), width=2.2 if focus == 'avail' else 1.5)
    c.text((cx0 + cw_ / 2, cy0 + 22), 'Enero 2027', 700, 13.5, INK + (255,), 'mm')
    dw = (cw_ - 24) / 7
    for k, dn in enumerate('LMMJVSD'):
        c.text((cx0 + 12 + dw * k + dw / 2, cy0 + 48), dn, 700, 11, GREY + (255,), 'mm')
    first = 4     # Jan 1 2027 = Friday (Monday-first index 4)
    for d in range(1, 32):
        idx = first + d - 1; r, col = idx // 7, idx % 7
        xx, yy = cx0 + 12 + dw * col + dw / 2, cy0 + 74 + r * 30
        on = d in AV_DAYS[:n_avail]
        if on: c.ellipse((xx - 13, yy - 13, xx + 13, yy + 13), fill=G_LIGHT + (255,), outline=G_MID + (255,), width=1.5)
        c.text((xx, yy), str(d), 700 if on else 500, 12, (GREEN if on else INK) + (255,), 'mm')
    lx = cx0 + cw_ + 30
    c.rr((lx, cy0, R_, cy0 + 110), 14, fill=G_LIGHT + (255,))
    c.text((lx + 20, cy0 + 30), 'Días disponibles', 700, 13.5, GREEN + (255,), 'lm')
    c.text((lx + 20, cy0 + 66), f'{n_avail}', 800, 30, INK + (255,), 'lm')
    c.text((lx + 20 + c.tlen(f'{n_avail}', 800, 30) + 10, cy0 + 70), 'días este mes', 500, 13, GREY + (255,), 'lm')
    c.text((lx, cy0 + 140), 'Los viajeros solo podrán reservar', 500, 12.5, GREY + (255,), 'lm')
    c.text((lx, cy0 + 160), 'en los días que marques.', 500, 12.5, GREY + (255,), 'lm')
    # buttons
    y = 878
    c.rr((R_ - 470, y, R_ - 270, y + 50), 18, outline=G_LINE + (255,), width=1.6)
    c.text((R_ - 370, y + 25), 'Cancelar', 700, 14, GREY + (255,), 'mm')
    c.rr((R_ - 250, y, R_, y + 50), 18, fill=(G_DARK if pressed else GREEN) + (255,))
    icon(c, 'send', R_ - 216, y + 25, 16, WHITE + (255,), 2)
    c.text((R_ - 115, y + 25), 'Publicar propiedad', 700, 14, WHITE + (255,), 'mm')
    return c.im

@functools.lru_cache(maxsize=96)
def host_panel(view, hover, pressed, name_n=0, loc_n=0, desc_n=0, cap_on=False, price_n=0, n_serv=0, n_photos=0, n_avail=0,
               focus='', scroll=0, pub_pressed=False):
    c = Canvas(PW, PH, bg=BG + (255,), radius=22)
    _chrome(c, 'cabanypanama.com/panel' if view == 0 else 'cabanypanama.com/panel/publicar')
    if view == 0:
        _sidebar(c, 0, hover, pressed); _topbar(c, 'Inicio', 'home'); _home(c, hover, pressed)
    else:
        _sidebar(c, 1, False, False); _topbar(c, 'Agregar nueva propiedad', 'home')
        f = _form(name_n, loc_n, desc_n, cap_on, price_n, n_serv, n_photos, n_avail, focus, pub_pressed)
        vis = PH - TOP - 2
        crop = f.crop((0, S(scroll), f.width, S(scroll) + S(vis)))
        c.im.paste(crop, (S(SB), S(TOP + 1)))
        c.d = ImageDraw.Draw(c.im)
    m = rounded_mask(S(PW), S(PH), S(22))
    import numpy as np
    a = np.asarray(c.im)[..., 3].astype(np.float32) * (np.asarray(m).astype(np.float32) / 255)
    c.im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return c.im

# ------------------------------------------------------------------ small cards
@functools.lru_cache(maxsize=4)
def chapter_list(active):
    """YouTube-style chapter card: 0 none, 1 part 1 highlighted, 2 part 2."""
    W_, H_ = 620, 300
    c = Canvas(W_, H_, bg=WHITE + (245,), radius=26)
    c.text((30, 42), 'En este tutorial', 800, 20, INK + (255,), 'lm')
    rows = [('00:26', 'Parte 1', 'Registra tu cabaña u hospedaje'), ('01:30', 'Parte 2', 'Registra tu negocio turístico')]
    for k, (ts, p, d) in enumerate(rows):
        y = 92 + k * 100
        on = active == k + 1
        c.rr((20, y - 8, W_ - 20, y + 78), 18, fill=(G_LIGHT if on else WHITE) + (255,), outline=(G_MID if on else G_LINE) + (255,), width=2.4 if on else 1.5)
        c.rr((38, y + 12, 130, y + 58), 14, fill=(GREEN if on else BG) + (255,))
        c.text((84, y + 35), ts, 800, 17, (WHITE if on else GREEN) + (255,), 'mm')
        c.text((150, y + 22), p, 800, 18, INK + (255,), 'lm')
        c.text((150, y + 50), d, 500, 14.5, GREY + (255,), 'lm')
    return c.im

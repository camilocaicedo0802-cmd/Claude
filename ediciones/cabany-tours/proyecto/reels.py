"""The four Cabany tour reels. G=general, V=Volcan Baru, R=River tubing, A=Aguas calientes."""
import sys
from eng import *
from ph import flow, draw_phone
P = .495868
VO = {k: json.load(open(f'{ROOT}/voice/vo_{k}.json')) for k in 'GVRA'}
DUR = {'G': 46.4, 'V': 39.8, 'R': 25.6, 'A': 34.6}

def tube(a, v, z, oy=.0, rot=0, d=(.35, .35), g='river', x=None, punch=0, dim=0):
    """camera that follows the red tube"""
    def f(t, t0, t1, want_M=False):
        lt = v(t - t0) if callable(v) else a + (t - t0) * v; cx, cy = tube_xy(lt * 60)
        sp = dict(n='tube', v=(lambda _: lt), z=z, x=cx / 1080 if x is None else x, y=cy / 1920 + oy, rot=rot(t - t0) if callable(rot) else rot, g=g, d=d, punch=punch, dim=dim)
        r = shot(t, t0, t1, sp, want_M)
        return (*r, lt) if want_M else r
    return f

def tinted(spec, mix=.62, blur=16):
    """blurred, brand-green version of a clip for phone / end backgrounds"""
    def f(t, t0, t1):
        c = shot(t, t0, t1, spec); s = cv2.GaussianBlur(cv2.resize(c, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), blur / 4); s = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC)
        return s * (1 - mix) * .9 + grad_bg('dark') * mix
    return f

# ------------------------------------------------------------------ triptych (3 tours side by side)
TRI = [dict(n='sea', a=.6, v=.6, z=1.25, x=.62, y=.42, g='sea'), None, dict(n='g_wide', a=4.4, v=.5, z=1.05, x=.50, g='lush')]
NAMES = [('Volcán', 'Barú'), ('River', 'tubing'), ('Aguas', 'calientes')]
def tri_mask(k, grow=0.0):
    x = np.arange(W, dtype=np.float32)[None]; y = np.arange(H, dtype=np.float32)[:, None]; sk = 70 * (1 - 2 * y / H)
    a = k * 360 + (sk if k else -400) - grow; b = (k + 1) * 360 + (sk if k < 2 else 400) + grow
    return np.clip(x - a, 0, 1) * np.clip(b - x, 0, 1)
def triptych(tin, zoom_to=None, tz=None, lab=None, a_tube=4.2, v_tube=.8):
    def f(t, t0, t1):
        c = grad_bg('dark').copy()
        for k in range(3):
            p = e_out5(prog(t, tin + k * .11, tin + k * .11 + .5)); 
            if p <= 0: continue
            im = tube(a_tube, v_tube, 1.35, .02, d=None)(t, t0, t1) if k == 1 else shot(t, t0, t1, TRI[k])
            dx = (k - 1) * 360; im = aff(im, dx, (1 - p) * (H if k % 2 else -H), 1.0)
            g = 0
            if zoom_to == k and t > tz: g = 1300 * e_in(prog(t, tz, t1))
            m = tri_mask(k, g); 
            if p < 1: m = np.roll(m, int((1 - p) * (H if k % 2 else -H)), 0) * (np.arange(H)[:, None] >= (1 - p) * H if k % 2 else np.arange(H)[:, None] < p * H)
            c = c * (1 - m[..., None]) + im * m[..., None]
            if k and not (g > 0): 
                x0 = k * 360 + 70 * (1 - 2 * np.arange(H, dtype=np.float32)[:, None] / H); ln = np.clip(5 - np.abs(np.arange(W, dtype=np.float32)[None] - x0), 0, 1) * clamp((p - .6) / .4); c = c * (1 - ln[..., None]) + ln[..., None] * LIMEf
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; c *= 1 - .45 * np.clip(1 - y / .45, 0, 1) - .55 * np.clip((y - .55) / .45, 0, 1)
        return c
    return f
def tri_labels(c, t, times, t1, y=1290, nums=True):
    for k, ti in enumerate(times):
        x = 180 + 360 * k - (22 if k == 0 else -22 if k == 2 else 0) - 20
        if nums: txt(c, t, str(k + 1), 'xig', y, ti, t1, 210, x=x, mode='slam')
        txt(c, t, NAMES[k][0], 'wb', y + 84, ti + .08, t1, 50, x=x, mx=320); txt(c, t, NAMES[k][1], 'wb', y + 146, ti + .14, t1, 50, x=x, mx=320)

# ------------------------------------------------------------------ shared bits
@functools.lru_cache(maxsize=12)
def notif(em, a, b, w=760):
    h = 150; im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 76, fill=(255, 255, 255, 242))
    d.rounded_rectangle([44, 60, 224, 240], 48, fill=GREEN + (255,)); e = emoji_img(em, 116); im.alpha_composite(e, (134 - e.width // 2, 150 - e.height // 2))
    d.text((262, 108), a, font=pfont(700, False, 62), fill=GREEN + (255,), anchor='lm'); d.text((262, 194), b, font=pfont(500, False, 52), fill=(90, 100, 96, 255), anchor='lm')
    return pil_premul(add_shadow(im.resize((w, h), Image.LANCZOS), blur=22, off=(0, 14), alpha=.35, pad=46)[0])
@functools.lru_cache(maxsize=4)
def stamp(a, b):
    im = Image.new('RGBA', (820, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, 811, 321], 46, fill=LIME_B + (255,)); d.rounded_rectangle([26, 26, 793, 303], 34, outline=GREEN + (255,), width=7)
    d.text((410, 112), a, font=pfont(800, False, 92), fill=GREEN + (255,), anchor='mm'); d.text((410, 220), b, font=pfont(900, True, 118), fill=GREEN + (255,), anchor='mm')
    return pil_premul(add_shadow(im, blur=26, off=(0, 18), alpha=.45, pad=60)[0])
def slam_item(c, t, t0, arr, x, y, rot=-7, s=1.0, t1=None):
    if t < t0: return
    p = prog(t, t0, t0 + .16); sc = s * (1 + 1.6 * (1 - e_out(p))); op = clamp((t - t0) / .05)
    if t1 and t > t1: op *= 1 - prog(t, t1, t1 + .15)
    paste(c, arr, x, y, sc, rot, op)
def shake(c, t, t0, amp=26, dur=.4):
    q = prog(t, t0, t0 + dur)
    if q <= 0 or q >= 1: return c
    k = (1 - q) ** 2; return aff(c, amp * k * math.sin(t * 91), amp * k * math.cos(t * 73), 1 + .05 * k)
@functools.lru_cache(maxsize=2)
def url_pill(w=820):
    im = Image.new('RGBA', (w * 2, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 20, w * 2 - 1, 260], 120, fill=LIME_B + (255,)); d.text((w, 142), 'cabanypanama.com', font=pfont(800, False, 128), fill=GREEN + (255,), anchor='mm')
    return pil_premul(add_shadow(im.resize((w, 150), Image.LANCZOS), blur=24, off=(0, 16), alpha=.45, pad=56)[0])
def end_card(c, t, t0, top, big, sub='Reserva tu tour en', y=0):
    """logo + url"""
    lg = logo_arr('white', 620); p = prog(t, t0 + .08, t0 + .5)
    if p > 0: paste(c, lg, 540, 600 + y - 60 * (1 - e_back(p, 1.6)), .7 + .3 * e_back(p, 1.6), 0, clamp(p * 3))
    if top: txt(c, t, top, 'w', 900 + y, t0 + .30, 99, 66); txt(c, t, big, 'big', 1050 + y, t0 + .42, 99, 150)
    txt(c, t, sub, 'w', 1230 + y, t0 + .62, 99, 54)
    pop_item(c, t, t0 + .75, url_pill(), 540, 1345 + y, s=1 + .02 * math.sin(t * 6), fl=0)
    cu = fx3.cursor_img(); q = e_io(prog(t, t0 + 1.05, t0 + 1.5)); pr = 1 - .14 * math.sin(math.pi * prog(t, t0 + 1.55, t0 + 1.8))
    if q > 0: paste(c, cu, 1000 - 170 * q, 1760 - 330 * q + y, 1.0 * pr, 0, clamp(q * 4)); burst(c, t, t0 + 1.62, 800, 1360 + y, (255, 255, 255), 120, 10)
def plates(c, t, t0, t1, y=1130):
    for k, (n, x, r, ry) in enumerate([('plate1', 300, -8, 14), ('plate2', 790, 7, -14)]):
        pop_item(c, t, t0 + k * .22, card(n, 470, 640), x, y + k * 50, t1, 1.0, 9, r + 1.5 * math.sin(t * 1.3 + k), 0, ry * math.cos(t * 1.1))
def leaves(c, t, op=1.0): pass

# ================================================================== G general
def G_shots():
    B = lambda k: k * P
    return [(0, tube(5.4, 1.15, 1.9, -.06, punch=.25), 'cut'), (B(1), dict(n='hang', a=.4, z=(1.12, 1.2), y=.46, g='vivid', d=(.3, .4), punch=.12), 'whipL'), (B(2), dict(n='sea', a=1.0, z=(1.05, 1.15), g='sea', d=(.3, .3)), 'whipU'),
            (B(3), dict(n='g_in', a=6.4, z=(1.05, 1.15), x=.63, g='lush', d=(.3, .4)), 'zoom'), (B(4), triptych(B(4) - .26, 0, 5.55), 'punch'),
            (B(12), dict(n='drone', a=0, v=1.0, z=(1.06, 1.20), x=.52, y=(.40, .34), g='drone', e=e_out, oy=190), 'flash'), (B(17), dict(n='car', a=0, v=1.25, z=(1.0, 1.12), g='car', d=(.35, .3)), 'zoom'),
            (B(20), dict(n='flag', a=0, z=(1.04, 1.12), g='gold', d=(.35, .35)), 'whipR'), (B(22), dict(n='red', a=.55, z=(1.05, 1.25), g='vivid', d=(.2, .35)), 'gold'), (B(23.5), dict(n='sea', a=.9, z=(1.2, 1.08), g='sea', d=(.2, .4)), 'dis', .35),
            (B(25), dict(n='img:table', z=(1.05, 1.22), y=(.52, .62), g='vivid', d=(.3, .3)), 'whipU'), (B(27), dict(n='img:table', z=(1.7, 1.9), y=.72, g='vivid', dim=.38), 'zoom'), (B(30), dict(n='couple', a=0, z=(1.05, 1.12), g='gold', d=(.2, .3)), 'whipL'), (B(31), dict(n='hang', a=.2, z=(1.08, 1.14), y=.46, g='vivid', d=(.2, .4)), 'whipR'),
            (B(32), tube(4.7, 1.0, 1.32, .0), 'wave', .5), (B(35), tube(6.0, .55, 2.5, -.03, punch=.1), 'zoom'), (B(37.5), dict(n='tube', a=1.2, v=1.7, z=(1.02, 1.25), y=(.45, .6), g='river', d=(.4, .4)), 'whipD'), (B(40), tube(6.5, 1.0, 1.75, -.05, rot=lambda s: 9 * math.sin(s * 7)), 'spin'), (B(42), tube(7.55, .42, 1.5, -.12), 'punch'),
            (B(44), dict(n='g_wide', a=2.7, v=.9, z=(1.0, 1.06), x=(.43, .54), g='lush', d=(.55, .4)), 'wave', .6), (B(49), dict(n='g_stone', a=1.3, v=1.4, z=(1.02, 1.12), x=(.50, .70), g='lush', d=(.2, .4)), 'dis', .3), (B(51), dict(n='g_forest', a=4.9, z=(1.0, 1.06), x=(.38, .46), g='lush', d=(.2, .4)), 'whipL'), (B(52), dict(n='g_enter', a=5.0, z=(1.0, 1.08), x=(.40, .44), g='lush', d=(.2, .4)), 'whipL'),
            (B(54), dict(n='g_in', a=6.0, v=1.0, z=(1.0, 1.08), x=(.60, .66), g='lush', d=(.25, .4)), 'dis', .4), (B(57), dict(n='g_ref', a=2.2, z=(1.0, 1.15), x=(.55, .75), g='lush', d=(.2, .3)), 'dis', .5),
            (B(60), tinted(dict(n='sea', a=.8, v=.35, z=1.3, g='sea')), 'zoom'), (B(76), dict(n='hang', a=.2, z=(1.05, 1.18), y=.46, g='vivid', d=(.25, .4), punch=.12), 'zoom'), (B(77), tube(5.7, .9, 2.1, -.05, punch=.15), 'whipD'), (B(78), dict(n='g_in', a=6.2, z=(1.0, 1.1), x=(.60, .64), g='lush', d=(.45, .3)), 'whipL'), (B(79), dict(n='red', a=.8, z=(1.0, 1.35), y=.48, g='vivid', d=(.2, .3)), 'zoom'), (B(80), triptych(B(80) - .26, a_tube=4.0, v_tube=.56), 'flash')]
def G_over(c, t):
    w = lambda i: VO['G'][i][1]; B = lambda k: k * P
    if t < B(4) + .1:
        txt(c, t, '¿Y si este', 'wb', 1420, -.4, 1.12, 84); txt(c, t, 'fin de semana', 'big', 1570, .55, 1.12, 140)
        txt(c, t, 'te vas de', 'wb', 700, 1.16, 1.98, 84, mode='pop'); txt(c, t, 'AVENTURA?', 'xlg', 890, 1.55, 1.98, 190, mode='slam')
    elif t < B(12):
        txt(c, t, 'En Chiriquí hay', 'wb', 430, w(10), 5.5, 70); txt(c, t, '3 TOURS', 'xl', 640, w(13), 5.5, 215, mode='slam'); txt(c, t, 'que tienes que vivir', 'w', 745, w(15), 5.5, 62)
        tri_labels(c, t, [4.30, 4.62, 4.94], 5.5)
    elif t < B(17): pass   # depth title handled in frame()
    elif t < B(20):
        altimeter(c, t, 1200 + 2200 * e_io(prog(t, B(17) + .1, B(20) - .1)), e_out(prog(t, B(17), B(17) + .25)))
        txt(c, t, 'Subes al', 'wb', 1290, w(24), B(20) - .1, 74); txt(c, t, 'punto más alto', 'big', 1430, w(26), B(20) - .1, 122)
    elif t < B(22): txt(c, t, 'de', 'li', 1230, B(20), B(22) - .1, 74); txt(c, t, 'PANAMÁ', 'xlg', 1430, w(30), B(22) - .1, 225, mode='slam')
    elif t < B(25): txt(c, t, 'ves salir', 'wb', 1240, w(31), 11.7, 78); txt(c, t, 'EL SOL', 'xlg', 1440, w(34), 11.7, 230, mode='slam'); txt(c, t, 'sobre las', 'wb', 480, w(35) + .4, B(25) - .1, 78); txt(c, t, 'NUBES', 'xl', 690, w(37), B(25) - .1, 240, mode='soft')
    elif t < B(27): txt(c, t, 'y desayunas', 'wb', 470, w(39), B(27) - .1, 80); txt(c, t, 'en la cima', 'big', 625, w(41), B(27) - .1, 160)
    elif t < B(30): plates(c, t, B(27) + .02, B(30) - .1, 1190); slam_item(c, t, w(45), stamp('Desayuno', 'INCLUIDO'), 540, 560, -6, 1.0, B(30) - .1); burst(c, t, w(45) + .1, 540, 560, r=420)
    elif t < B(32): pass
    elif t < B(35): txt(c, t, 'River', 'xi', 560, w(49), B(35) - .1, 190); txt(c, t, 'TUBING', 'xig', 750, w(50), B(35) - .1, 215)
    elif t < B(37.5): txt(c, t, 'y un flotador', 'wb', 1520, w(52), B(37.5) - .1, 80)
    elif t < B(40): txt(c, t, 'la corriente', 'wb', 640, w(56), B(40) - .08, 84); txt(c, t, 'del RÍO', 'xi', 830, w(57), B(40) - .08, 200)
    elif t < B(42) + .1: txt(c, t, '¡Pura', 'wb', 480, w(59), 21.4, 96, mode='pop'); txt(c, t, 'ADRENALINA!', 'xig', 640, w(60), 21.4, 170, mode='slam')
    if B(42) + .1 <= t < 21.5: txt(c, t, '¡Pura', 'wb', 480, w(59), 21.4, 96, mode='pop'); txt(c, t, 'ADRENALINA!', 'xig', 640, w(60), 21.4, 170, mode='slam')
    if B(44) <= t < B(49): ripple(c, t, 'AGUAS', 'xl', 560, w(63) + .06, 24.1, 215, False); ripple(c, t, 'CALIENTES', 'xll', 740, w(64), 24.1, 172, False); txt(c, t, 'de Gualaca', 'wb', 850, w(65) - .1, 24.1, 88)
    if B(49) - .1 <= t < B(54): txt(c, t, 'Pozas naturales', 'big', 1420, w(67), 25.15, 112); txt(c, t, 'entre árboles', 'wb', 1420, w(69), 25.7, 92); txt(c, t, 'y piedras', 'wb', 450, w(72), 26.6, 100)
    if B(54) - .2 <= t < B(60): txt(c, t, 'para relajarte y', 'wb', 410, w(73), 29.4, 80, mode='soft'); ripple(c, t, 'DESCONECTARTE', 'xl', 570, w(76), 29.4, 150, False); txt(c, t, 'de todo', 'wb', 680, w(77), 29.4, 92, mode='soft')
    if B(60) <= t < 31.0: txt(c, t, '¿Y cómo los', 'wb', 860, 29.80, 30.85, 88); txt(c, t, 'RESERVAS?', 'xlg', 1050, w(82), 30.85, 190, mode='slam')
    if 30.8 <= t < B(76):
        flow(c, t, G_PH, 1, cy=1010 + 0)
        txt(c, t, '¡Facilísimo!', 'big', 250, w(83), 31.8, 130, mode='slam')
        if t > w(95) - .1:
            for k, (n, x, y, r) in enumerate([('volcan2', 190, 560, -9), ('gualaca2', 890, 640, 8), ('sunrise', 170, 1400, 7), ('plate1', 910, 1420, -8)]): pop_item(c, t, w(95) + k * .16, card(n, 300, 380, 10, 28), x, y, B(76) - .1, 1.0, 14, r, 0, 16 * math.sin(t + k))
        pop_item(c, t, w(97), pill('Todo en la misma plataforma', '✅', 40, 'lime'), 540, 1730, B(76) - .1)
    for j, (a, b) in enumerate([('VOLCÁN', 'BARÚ'), ('RIVER', 'TUBING'), ('AGUAS', 'CALIENTES')]):
        if B(76 + j) <= t < B(77 + j): txt(c, t, a, 'xl', 470, B(76 + j) - .04, B(77 + j) + .2, 200, mode='slam', mx=960); txt(c, t, b, 'xlg', 660, B(76 + j) + .02, B(77 + j) + .2, 200, mode='slam', mx=960)
    if t >= B(80):
        txt(c, t, '3 aventuras', 'big', 480, w(100), 41.85, 140, mode='slam'); txt(c, t, 'una sola página', 'wb', 610, w(102), 41.85, 84)
        txt(c, t, '¿Con cuál', 'wb', 420, w(105), 99, 88); txt(c, t, 'EMPIEZAS?', 'xlg', 600, w(107), 99, 168, mode='slam')
        tri_labels(c, t, [B(80) + .12, B(80) + .30, B(80) + .48], 99, 1120)
        q = (t - 42.9)
        if q > 0:
            k = int(q / .5) % 3; burst(c, t, 42.9 + int(q / .5) * .5, 160 + 360 * k + (-22 if k == 0 else 22 if k == 2 else 0) + 0, 1050, r=170) if q < 1.5 else None
        pop_item(c, t, 42.85, pill('Comenta 1, 2 o 3', '👇', 52, 'white'), 540, 1420, fl=8)
        lg = logo_arr('white', 380); p = prog(t, 43.4, 43.8)
        if p > 0: paste(c, lg, 540, 215, .8 + .2 * e_back(p), 0, clamp(p * 3))
        pop_item(c, t, 43.5, url_pill(720), 540, 1590, fl=0, s=1 + .02 * math.sin(t * 6))
G_PH = {'in': 30.85, 'u0': 31.85, 'u1': 33.0, 'home': 33.15, 'tt': 34.0, 'list': 34.16, 's0': 34.45, 's1': 34.95, 'tc': 35.12, 'det': 35.26, 'tr': 35.72, 'ok': 35.92}

# ================================================================== V volcan
def V_shots():
    return [(0, dict(n='sea', a=1.0, z=(1.22, 1.08), g='sea', d=(.2, .3)), 'cut'), (1.02, dict(n='night', a=.35, v=1.0, z=(1.05, 1.2), g='night', d=(.2, .2)), 'glitch'), (3.0, dict(n='fog', a=.6, z=(1.1, 1.3), y=.6, g='fognight', d=(.2, .2)), 'whipU'),
            (4.75, dict(n='drone', a=0, v=1.0, z=(1.05, 1.20), x=.5, y=(.40, .34), g='drone', e=e_out, oy=190), 'zoom'), (7.05, dict(n='drone', a=6.5, v=1.2, z=(1.6, 1.85), x=(.55, .62), y=.24, g='drone', d=(0, .35), oy=170), 'whipL'),
            (9.0, dict(n='car', a=0, v=1.0, z=(1.0, 1.1), g='car', d=(.35, .3), dim=.18), 'zoom'), (11.55, dict(n='car', a=3.6, v=1.5, z=(1.45, 1.7), y=.56, x=.5, g='car', d=(.3, .3)), 'whipL'), (12.55, dict(n='car', a=6.3, v=1.5, z=(1.7, 2.0), x=(.66, .80), y=.56, g='car', d=(.45, .3), punch=.12), 'zoom'),
            (13.6, dict(n='sea', a=.7, v=1.0, z=(1.05, 1.18), g='sea', d=(.25, .3)), 'dis', .6), (16.45, dict(n='dawn', a=.3, v=1.0, z=(1.15, 1.55), x=.5, y=.53, g='vivid'), 'dis', .4),
            (18.0, dict(n='red', a=.5, v=1.0, z=(1.0, 1.25), y=.48, g='vivid'), 'gold', .9), (19.5, dict(n='flag', a=0, z=(1.04, 1.14), g='gold', d=(.2, .3)), 'zoom'), (20.45, dict(n='view1', a=0, v=.55, z=(1.02, 1.12), g='vivid', d=(.3, .2)), 'whipL'), (22.4, dict(n='cross', a=0, v=.42, z=(1.0, 1.08), g='vivid', d=(.15, .35)), 'whipU'),
            (23.65, dict(n='view2', a=0, v=.5, z=(1.05, 1.15), g='vivid', d=(.2, .4)), 'whipL'), (24.95, dict(n='sea', a=4.2, v=1.0, z=(1.05, 1.15), g='sea', d=(.2, .4)), 'whipR'), (26.0, dict(n='stairs', a=.4, v=1.0, z=(1.05, 1.15), g='cold', d=(.2, .4)), 'glitch'),
            (27.5, dict(n='img:table', z=(1.0, 1.16), y=(.5, .6), g='vivid', d=(.35, .2)), 'gold', .5), (28.5, dict(n='img:table', z=(1.7, 1.9), y=.72, g='vivid', dim=.4), 'zoom'), (30.2, dict(n='couple', a=0, z=(1.04, 1.14), g='gold', d=(.2, .3)), 'whipL'),
            (31.0, dict(n='hang', a=.1, z=(1.08, 1.16), y=.46, g='vivid', d=(.2, .4)), 'whipR'), (32.0, dict(n='selfie', a=.3, z=(1.02, 1.1), g='vivid', d=(.2, .4)), 'whipU'), (32.5, dict(n='img:cape', z=(1.05, 1.15), g='vivid', d=(.2, .4)), 'whipL'), (33.0, dict(n='walk', a=0, z=(1.04, 1.1), g='vivid', d=(.2, .4)), 'whipR'),
            (33.35, dict(n='red', a=2.6, z=(1.1, 1.3), y=.47, g='vivid', d=(.1, .2)), 'gold', .5), (34.4, tinted(dict(n='sea', a=.8, v=.4, z=1.3, g='sea')), 'zoom'), (36.6, tinted(dict(n='red', a=.6, v=.8, z=1.2, g='vivid'), .5, 10), 'gold', .5)]
def V_over(c, t):
    w = lambda i: VO['V'][i][1]
    if t < 1.05: txt(c, t, '¿Madrugarías', 'wb', 640, -.5, .98, 100, mode='pop'); txt(c, t, 'por ESTO?', 'xlg', 840, .16, .98, 180, mode='slam')
    elif t < 3.0: txt(c, t, 'Mientras todos', 'w', 460, w(0), 2.95, 74, mode='soft'); txt(c, t, 'duermen…', 'big', 615, w(2), 2.95, 150, mode='soft')
    elif t < 4.75: txt(c, t, 'tú vas camino', 'wb', 480, w(3), 4.68, 84); txt(c, t, 'a la CIMA', 'xi', 670, w(6), 4.68, 200, mode='slam')
    elif 7.05 <= t < 9.0: txt(c, t, 'El punto', 'w', 1240, w(14), 8.92, 76); txt(c, t, 'más alto', 'big', 1390, w(16), 8.92, 160); txt(c, t, 'de PANAMÁ', 'xi', 1560, w(18), 8.92, 150)
    if 9.0 <= t < 13.6:
        m = 1000 + 2400 * e_io(prog(t, 9.1, 10.9)); altimeter(c, t, m, e_out(prog(t, 9.0, 9.3)) * (1 - prog(t, 11.45, 11.6)))
        if t < 11.6: txt(c, t, 'Más de', 'w', 560, w(20), 11.45, 80); txt(c, t, f'{int(m):,}' if t < 10.9 else '3,400', 'xlg', 780, w(22), 11.45, 215, mode='pop', x=580); txt(c, t, 'metros', 'wb', 890, w(24), 11.45, 92)
        else: txt(c, t, 'y los subes en', 'wb', 370, w(25), 13.5, 80); txt(c, t, '4X4', 'xig', 660, w(29), 13.5, 330, mode='slam')
    if 13.6 <= t < 16.5: txt(c, t, 'Arriba, las nubes', 'wb', 470, w(30), 16.35, 84, mode='soft'); txt(c, t, 'A TUS PIES', 'xl', 1500, w(34), 16.35, 190, mode='soft')
    if 16.45 <= t < 18.0: txt(c, t, 'Y de repente…', 'l', 760, w(37), 17.78, 88, mode='soft')
    if 18.0 <= t < 19.5: txt(c, t, 'SALE', 'xl', 560, 18.02, 19.4, 260, mode='slam'); txt(c, t, 'EL SOL', 'xlg', 1430, 18.42, 19.4, 260, mode='slam')
    if 20.45 <= t < 26.0:
        txt(c, t, 'Con el cielo', 'w', 470, w(43), 22.35, 78); txt(c, t, 'despejado', 'big', 620, w(46), 22.35, 150); txt(c, t, 'alcanzas a ver', 'wb', 1290, w(47), 23.58, 80); txt(c, t, '2 OCÉANOS', 'xlg', 1480, w(50), 23.58, 200, mode='slam')
        txt(c, t, 'PACÍFICO', 'xl', 1330, w(53) - .1, 24.88, 190); pop_item(c, t, w(53) + .15, pill('Hacia el sur', '👈', 44, 'lime'), 540, 1450, 24.85)
        txt(c, t, 'CARIBE', 'xl', 1330, w(55), 25.92, 220); pop_item(c, t, w(56) + .12, pill('Hacia el norte', '👉', 44, 'lime'), 540, 1450, 25.92)
    if 26.0 <= t < 27.5: txt(c, t, '¿Y con ese', 'wb', 380, w(57), 27.42, 84); txt(c, t, 'FRÍO?', 'xl', 640, w(60), 27.42, 270, mode='slam'); [pop_item(c, t, w(60) + .06 * k, emo('❄️', s), x, y, 27.4, 1, 18, 20 * math.sin(t + k)) for k, (x, y, s) in enumerate([(170, 860, 150), (880, 820, 110), (240, 1300, 90), (900, 1250, 130)])]
    if 27.5 <= t < 28.5: txt(c, t, '¡Desayuno', 'wb', 470, w(61), 28.42, 100); txt(c, t, 'en la cima!', 'big', 625, w(62), 28.42, 160)
    if 28.5 <= t < 30.2: plates(c, t, 28.5, 30.1, 1190); slam_item(c, t, w(65) + .15, stamp('Incluido', 'EN TU TOUR'), 540, 560, -6, 1.0, 30.1); burst(c, t, w(65) + .25, 540, 560, r=420)
    if 31.0 <= t < 34.4: txt(c, t, 'Vívelo una vez', 'wb', 1500, w(69), 32.22, 100); txt(c, t, 'y no lo olvidas', 'wb', 1290, 32.56, 34.3, 90); txt(c, t, 'NUNCA', 'xlg', 1530, w(76), 34.3, 270, mode='slam')
    if 34.4 <= t < 36.6: flow(c, t, {'in': 34.35, 'det': 34.0, 'tr': 35.45, 'ok': 35.68}, 0)
    if t >= 36.6: end_card(c, t, 36.6, 'Tu amanecer en el', 'Volcán Barú')

# ================================================================== R river
def rew(tl): return 8.6 - 6.4 * e_io(clamp(tl / 1.9))
def R_shots():
    return [(0, tube(2.4, .35, (2.9, 2.6)[0], 0), 'cut'), (1.42, tube(3.0, .35, 2.25, 0, punch=.15), 'punch'), (2.62, tube(3.6, .3, 1.7, 0, punch=.2), 'punch'),
            (4.0, tube(3.9, 1.7, 1.12, .02), 'flash'), (6.45, dict(n='tube', a=0, v=1.5, z=(1.05, 1.3), y=(.4, .55), g='river', d=(.35, .35), rot=(0, -5)), 'whipD'), (7.3, tube(5.2, .8, 2.2, 0), 'zoom'),
            (9.0, tube(5.6, 1.3, 1.6, -.02), 'whipU'), (9.75, tube(6.4, 1.0, 1.75, -.02, rot=lambda s: 360 * e_io(clamp(s / .5))), 'cut'), (10.25, tube(6.8, .75, 1.35, -.06), 'zoom'), (11.5, tube(7.0, .55, 1.9, -.04, punch=.15), 'zoom'),
            (14.0, tube(0, rew, 1.15, 0), 'glitch'), (16.0, dict(n='tube', a=9.2, v=1.15, z=(1.85, 2.0), x=(.53, .58), y=(.28, .42), g='river', d=(.4, .4)), 'wave', .45), (18.1, tinted(dict(n='tube', a=1, v=.5, z=1.3, g='river'), .55), 'zoom'),
            (21.55, tube(6.9, .8, 1.45, -.05, punch=.2), 'wave', .4), (22.75, tinted(dict(n='tube', a=2, v=.6, z=1.2, g='river'), .5, 10), 'wave', .5)]
def flow_text(c, t, t0, t1):
    """repeating text that slides down the river"""
    if not t0 <= t < t1: return
    im, pad, by, adv, cap = get('EL RÍO MANDA', 'xi', 118)
    for k in range(-1, 5): y = 200 + k * 330 + ((t - t0) * 760) % 330; paste(c, im, 500 + (y - 900) * .05, y, .8 + y / 4200, 0, (.95 if k == 2 else .35) * clamp((t - t0) * 8) * clamp((t1 - t) * 10))
def vhs(c, t, t0):
    i = int(t * 30); c = glitch(c, .55, i); y = np.arange(H); band = (np.sin(y / 3.0) * .06)[:, None, None].astype(np.float32); c = c * (1 - .10) + band
    yy = int((t * 1500) % H); c[max(0, yy - 40):yy + 40] = np.clip(c[max(0, yy - 40):yy + 40] * 1.3 + .12, 0, 1)
    if int(t * 5) % 2 == 0 or True: txt(c, t, '◀◀' if False else 'REBOBINANDO', 'wb', 300, t0, 15.9, 58, mode='pop')
    for k in range(2):
        x = 540 - 60 + k * 74 - 14 * math.sin(t * 16); cv2.fillConvexPoly(c, np.int32([(x + 60, 350), (x + 60, 450), (x - 8, 400)]), (1, 1, 1), cv2.LINE_AA)
    return c
def R_over(c, t):
    w = lambda i: VO['R'][i][1]
    if t < 4.0:
        txt(c, t, 'SIÉNTATE', 'xl', 560, w(0) - .1, 1.38, 210, mode='slam'); txt(c, t, 'AGÁRRATE', 'xl', 520, w(1), 2.55, 200, mode='slam'); txt(c, t, 'FUERTE', 'xlg', 720, w(2), 2.55, 230, mode='slam'); txt(c, t, '¡Y SUÉLTATE!', 'xig', 600, w(4) - .1, 3.86, 190, mode='slam')
        for k in range(3): 
            on = t > [w(0), w(1), w(4)][k]; cv2.circle(c, (450 + k * 90, 1640), 24, tuple(map(float, LIMEf)) if on else (1., 1., 1.), -1 if on else 4, cv2.LINE_AA)
    elif t < 6.45: txt(c, t, 'RIVER', 'xi', 560, w(7) - .1, 6.38, 270, mode='slam'); txt(c, t, 'TUBING', 'xig', 790, w(8), 6.38, 250, mode='slam'); txt(c, t, 'en Chiriquí', 'wb', 910, w(9), 6.38, 84)
    elif t < 7.3: flow_text(c, t, 6.45, 7.3)
    elif t < 9.0: txt(c, t, 'solo disfrutas', 'big', 1530, w(15), 8.92, 125)
    elif t < 11.5:
        txt(c, t, 'RÁPIDOS', 'xl', 520, w(17), 9.7, 220, mode='slam'); txt(c, t, 'GIROS', 'xlg', 520, w(18), 10.2, 270, mode='slam'); txt(c, t, 'AGUA', 'xl', 520, w(19), 11.42, 290, mode='slam'); txt(c, t, 'por todos lados', 'wb', 640, w(21), 11.42, 88)
    elif t < 14.0: txt(c, t, 'Esas ganas de gritar', 'wb', 440, w(23), 13.9, 80); txt(c, t, '¡OTRA VEZ!', 'xig', 660, w(28), 13.9, 215, mode='slam'); burst(c, t, w(28) + .08, 540, 590, r=460, n=20)
    elif 16.0 <= t < 18.1:
        txt(c, t, 'Llama a tus', 'wb', 420, w(30), 18.0, 84); txt(c, t, 'AMIGOS', 'xlg', 610, w(33), 18.0, 230, mode='slam')
        for k, (e, a, b, x, y) in enumerate([('🛟', 'Plan de fin de semana', '¿Quién se apunta?', 500, 1240), ('🙋', '¡Yo!', 'Salimos temprano', 560, 1410), ('🔥', '¡Me sumo!', 'Ya estoy listo', 520, 1580)]): pop_item(c, t, 16.7 + k * .3, notif(e, a, b), x, y, 18.0, 1, 4, [-2, 2, -1][k])
    elif 18.1 <= t < 21.6: flow(c, t, {'in': 18.05, 'u0': 18.5, 'u1': 19.35, 'home': 19.45, 'tt': 20.22, 'list': 20.36, 's0': 20.45, 's1': 20.72, 'tc': 20.82, 'det': 20.92, 'tr': 21.25}, 1)
    elif 21.55 <= t < 22.8: txt(c, t, '¡AL AGUA!', 'xl', 620, w(46), 22.7, 220, mode='slam')
    if t >= 22.75: end_card(c, t, 22.75, 'Tu próxima aventura:', 'River tubing')

# ================================================================== A aguas
def A_shots():
    L = lambda **k: dict(g='lush', d=(.55, .45), **k)
    return [(0, L(n='g_leaf', a=0, v=.75, z=(1.25, 1.05), x=.5), 'cut'), (2.45, L(n='g_ref', a=.2, v=.8, z=(1.0, 1.12), x=(.45, .6)), 'dis', .9), (5.0, L(n='g_wide', a=2.6, v=.9, z=(1.0, 1.08), x=(.43, .56)), 'leak', .9), (8.45, L(n='g_open', a=.95, v=.70, z=(1.0, 1.10), x=(.42, .60)), 'dis', .8),
            (10.65, L(n='g_stone', a=.4, v=1.0, z=(1.0, 1.1), x=(.42, .68)), 'wave', .9), (13.1, L(n='g_feet', a=.5, v=.48, z=(1.0, 1.05), x=(.36, .44)), 'dis', .7), (15.4, L(n='g_path', a=.3, v=1.25, z=(1.0, 1.10), x=(.52, .60)), 'leak', .8), (17.3, L(n='g_forest', a=4.6, v=1.0, z=(1.0, 1.08), x=(.36, .48)), 'dis', .6),
            (18.75, L(n='g_enter', a=5.0, v=.9, z=(1.0, 1.08), x=(.40, .44)), 'wave', .7), (20.45, L(n='g_stone', a=3.0, v=.75, z=(1.0, 1.12), x=(.66, .74)), 'dis', .8), (23.45, L(n='g_in', a=5.0, v=.9, z=(1.0, 1.1), x=(.56, .66)), 'leak', .9), (26.0, L(n='g_ref', a=2.4, v=.9, z=(1.0, 1.15), x=(.6, .8)), 'dis', .8),
            (28.3, tinted(dict(n='g_ref', a=1.0, v=.5, z=1.2, g='lush')), 'wave', .8), (31.35, tinted(dict(n='g_wide', a=5, v=.5, z=1.2, x=.5, g='lush'), .5, 10), 'leak', .9)]
def breath(c, t, t0, t1):
    if not t0 <= t < t1: return
    op = e_out(prog(t, t0, t0 + .6)) * (1 - e_in(prog(t, t1 - .5, t1))); k = .5 - .5 * math.cos((t - t0) * 2 * math.pi / 3.6); ov = np.zeros((H // 2, W // 2), np.float32)
    for i in range(4): cv2.circle(ov, (270, 440), int(212 + 40 * k + i * (10 + 16 * k)), (.55 - .12 * i), 2 if i else 4, cv2.LINE_AA)
    g = cv2.GaussianBlur(ov, (0, 0), 7) * 1.2 + ov; g = cv2.resize(g, (W, H))[..., None]; c[:] = c + (1 - c) * np.clip(g * op, 0, 1) * np.array([.85, 1, .7], np.float32)
def strike(c, t, t0, x0, x1, y):
    p = e_io(prog(t, t0, t0 + .28))
    if p > 0: ov = (c * 255).astype(np.uint8); cv2.line(ov, (int(x0), int(y)), (int(x0 + (x1 - x0) * p), int(y - 14 * p)), LIME_B, 13, cv2.LINE_AA); c[:] = ov.astype(np.float32) / 255
def A_over(c, t):
    w = lambda i: VO['A'][i][1]
    breath(c, t, .15, 4.9)
    if t < 2.7: txt(c, t, 'Respira', 'w', 860, w(0), 2.45, 96, mode='soft'); txt(c, t, 'profundo', 'bigl', 985, w(1), 2.45, 150, mode='soft')
    elif t < 5.0: txt(c, t, 'Hoy', 'w', 850, w(2), 4.7, 90, mode='soft'); txt(c, t, 'no hay prisa', 'bigl', 975, w(3), 4.7, 130, mode='soft')
    if 5.0 <= t < 8.7: txt(c, t, 'Bienvenido a las', 'w', 420, w(6), 8.2, 74, mode='soft'); ripple(c, t, 'AGUAS', 'xl', 600, w(9), 8.2, 215, False); ripple(c, t, 'CALIENTES', 'xll', 780, w(10), 8.2, 172, False); txt(c, t, 'de Gualaca', 'wb', 890, w(12) - .1, 8.2, 92, mode='soft')
    if 8.45 <= t < 10.9: txt(c, t, 'Un rincón', 'w', 1290, w(13), 10.6, 84, mode='soft'); txt(c, t, 'VERDE', 'xll', 1480, w(15), 10.6, 240, mode='soft'); pop_item(c, t, w(17), pill('Chiriquí, Panamá', '📍', 46, 'white'), 540, 420, 10.6)
    if 10.7 <= t < 13.2: txt(c, t, 'donde el agua tibia', 'wb', 440, w(18) + .1, 12.95, 78, mode='soft'); txt(c, t, 'forma', 'w', 1290, w(22), 12.95, 76, mode='soft'); ripple(c, t, 'POZAS', 'xl', 1470, w(23), 12.95, 230)
    if 13.1 <= t < 15.5: txt(c, t, 'naturales', 'bigl', 400, w(24) + .15, 15.1, 140, mode='soft'); txt(c, t, 'entre las piedras', 'wb', 500, w(25), 15.1, 78, mode='soft')
    if 15.4 <= t < 17.4: txt(c, t, 'Caminas por', 'w', 420, w(28), 17.2, 84, mode='soft'); txt(c, t, 'el sendero', 'bigl', 570, w(30), 17.2, 150, mode='soft'); [pop_item(c, t, 15.75 + .24 * k, emo('👣', 84), 330 + 60 * k + 40 * (k % 2), 1560 - 95 * k, 17.1, .9, 0, 18) for k in range(5)]
    if 17.3 <= t < 18.9:
        txt(c, t, 'escuchas', 'w', 420, w(32), 18.75, 84, mode='soft'); txt(c, t, 'el bosque', 'bigl', 570, w(33), 18.75, 150, mode='soft')
        o = e_out(prog(t, 17.5, 17.8)) * (1 - prog(t, 18.6, 18.8))
        for k in range(27): h = 16 + 78 * abs(math.sin(t * 5 + k * .9) * math.sin(t * 2.3 + k * .35)) * math.exp(-((k - 13) / 8.5) ** 2); x = 540 + (k - 13) * 26; yy0, yy1 = int(1480 - h * o), int(1480 + h * o); c[yy0:yy1, x - 6:x + 6] = c[yy0:yy1, x - 6:x + 6] * (1 - .92 * o) + .92 * o * (LIMEf if k % 3 == 0 else 1)
    if 18.75 <= t < 20.6: txt(c, t, 'y te metes', 'w', 350, w(36), 20.3, 84, mode='soft'); ripple(c, t, 'AL AGUA', 'xl', 540, w(38), 20.3, 220)
    if 20.45 <= t < 21.8: txt(c, t, 'Sin tráfico', 'wb', 700, w(40), 21.7, 118, mode='rise'); strike(c, t, w(41) + .25, 440, 860, 672) if t < 21.7 else None; pop_item(c, t, w(41) - .1, emo('🚗', 190), 540, 480, 21.7)
    if 21.8 <= t < 23.7:
        txt(c, t, 'Sin notificaciones', 'wb', 620, w(42), 23.4, 98)
        for k, (e, a, b) in enumerate([('💬', 'Grupo del trabajo', '12 mensajes nuevos'), ('📧', 'Correo', 'Reunión urgente'), ('📞', 'Llamada perdida', 'Oficina')]):
            q = e_in(prog(t, 22.75 + k * .07, 23.15 + k * .07)); s0 = 21.9 + k * .16
            if t > s0 and q < 1: p = e_back(prog(t, s0, s0 + .3), 1.6); paste(c, notif(e, a, b), 540 + [1, -1, 1][k] * 1100 * q, 850 + k * 165 - 60 * (1 - p), .8 + .2 * p, [1, -1, 1][k] * 16 * q, clamp((t - s0) * 8))
    if 23.45 <= t < 26.2: txt(c, t, 'Solo tú', 'bigl', 430, w(44), 25.9, 160, mode='soft'); txt(c, t, 'y la naturaleza', 'wb', 545, w(46), 25.9, 84, mode='soft')
    if 26.0 <= t < 28.5: txt(c, t, 'Regálate', 'w', 830, w(49) + .1, 28.2, 96, mode='soft'); ripple(c, t, 'UN DÍA ASÍ', 'xl', 1010, w(50), 28.2, 190)
    if 28.3 <= t < 31.5: flow(c, t, {'in': 28.35, 'list': 28.0, 's0': 28.75, 's1': 29.2, 'tc': 29.4, 'det': 29.55, 'tr': 30.15, 'ok': 30.4}, 2)
    if t >= 31.35: end_card(c, t, 31.35, 'Regálate las', 'Aguas calientes')

# ================================================================== frames
RL = {'G': (G_shots, G_over), 'V': (V_shots, V_over), 'R': (R_shots, R_over), 'A': (A_shots, A_over)}
SH = {k: f[0]() for k, f in RL.items()}
def depth_title(c, t, k):
    """giant VOLCAN BARU standing behind the mountain"""
    if k == 'G': t0, t1, a, b, u = 12 * P, 17 * P, VO['G'][20][1], VO['G'][21][1], VO['G'][22][1]
    else: t0, t1, a, b, u = 4.75, 7.05, VO['V'][12][1] - .25, VO['V'][13][1] - .15, None
    if not (t0 + .02 <= t < t1 - PRE): return
    _, Mx, idx = shot(t, t0, t1, SH[k][[s[0] for s in SH[k]].index(t0)][1], True)
    def draw(l):
        z = 1 + .03 * (t - t0); 
        txt(l, t, 'VOLCÁN', 'xl', 455 - 6 * (t - t0), a, 99, 225, mode='rise'); txt(l, t, 'BARÚ', 'xlg', 792 - 8 * (t - t0), b, 99, 375, mode='rise', mx=1060)
    behind_ridge(c, Mx, idx, draw)
    if u: pop_item(c, t, u + .1, pill('en 4x4', '🚙', 66, 'lime'), 540, 1180, t1 - .15); txt(c, t, '1', 'xig', 1560, t0 + .03, a + .4, 330, x=540, mode='slam')
    else: txt(c, t, 'Este es el', 'wb', 212, VO['V'][9][1], t1 - .15, 74)
def beat_pulse(k, t):
    if k == 'G' and t > 5.95 and not 29.75 < t < 39.67: d = (t - 12 * P) % P; return .014 * math.exp(-10 * d)
    if k == 'R' and 4 < t < 14 or k == 'R' and t > 16: d = t % .5; return .018 * math.exp(-10 * d)
    if k == 'V' and t > 18: d = t % .5; return .010 * math.exp(-9 * d)
    return 0
def frame(k, t):
    c = timeline(t, SH[k], DUR[k])
    if k == 'R':
        if 4.0 <= t < 5.4: c = lens_drops(c, clamp((t - 4.0) * 12) * (1 - prog(t, 4.6, 5.4)), 9, (t - 4) * 60)
        if 10.25 <= t < 11.5: c = lens_drops(c, clamp((t - 10.25) * 12) * (1 - prog(t, 11.2, 11.5)), 5, (t - 10.25) * 50)
        if 22.0 <= t < 22.75: c = lens_drops(c, 1 - prog(t, 22.45, 22.75), 9, (t - 21.5) * 60)
        c = shake(c, t, 4.0, 40, .6); c = shake(c, t, VO['R'][28][1], 30, .45)
        if 14.0 <= t < 15.95: c = vhs(c.copy(), t, 14.0)
    if k == 'G':
        if 40 * P <= t < 42 * P + .6: c = lens_drops(c, clamp((t - 40 * P) * 12) * (1 - prog(t, 21.0, 21.4)), 5, (t - 40 * P) * 60)
        c = shake(c, t, 12 * P, 34, .5); c = shake(c, t, VO['G'][60][1], 24, .5)
    if k == 'V': c = shake(c, t, 18.0, 30, .6)
    bp = beat_pulse(k, t)
    if bp > .001: c = aff(c, s=1 + bp)
    c = np.ascontiguousarray(c, dtype=np.float32)
    if k in 'GV': depth_title(c, t, k)
    # tracked labels
    if k == 'G' and 32 * P <= t < 35 * P: txt(c, t, '2', 'xig', 1560, 32 * P + .22, VO['G'][49][1] + .3, 330, mode='slam')
    if k == 'G' and 44 * P <= t < 49 * P: txt(c, t, '3', 'xig', 620, 44 * P + .26, VO['G'][63][1] - .02, 330, mode='slam')
    for K, a, b, t0, i in (('G', 35 * P, 37.5 * P, VO['G'][51][1], 15), ('R', 7.3, 9.0, VO['R'][14][1], 5)):
        if k == K and a <= t < b - .1:
            _, Mx, idx, lt = SH[K][i][1](t, a, b, True); x, y = to_scr(Mx, *tube_xy(lt * 60)); callout(c, t, t0, b - .12, x, y, x + 210, y - 420, pill('TÚ', None, 84, 'lime'), 190)
    RL[k][1](c, t)
    end = {'G': 80 * P, 'V': 36.6, 'R': 22.75, 'A': 31.35}[k]; pho = {'G': (60 * P, 76 * P), 'V': (34.4, 36.6), 'R': (18.1, 21.6), 'A': (28.3, 31.4)}[k]
    if t < end and not pho[0] <= t < pho[1] and not (k == 'G' and 12 * P <= t < 17 * P) and not (k == 'V' and 4.75 <= t < 7.05): watermark(c, .55)
    c = finish(c, t)
    f = prog(t, DUR[k] - .35, DUR[k]); return c * (1 - f * .9) if f > 0 else c
def render(k, j, n, out):
    os.makedirs(out, exist_ok=True); N = int(round(DUR[k] * FPS)); ch = 24
    for i in range(N):
        if (i // ch) % n != j: continue
        p = f'{out}/{i:05d}.jpg'
        if os.path.exists(p): continue
        save(frame(k, i / FPS), p + '.tmp.jpg'); os.rename(p + '.tmp.jpg', p)
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        import time
        k = sys.argv[2]; ims = []; s = time.time()
        for x in sys.argv[4:]: f = frame(k, float(x)); f = (np.clip(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA), 0, 1) * 255).astype(np.uint8).copy(); cv2.putText(f, x, (4, 16), 0, .5, (255, 255, 0), 1); ims.append(f.astype(np.float32) / 255)
        while len(ims) % 7 and len(ims) > 7: ims.append(np.zeros_like(ims[0]))
        n = min(7, len(ims)); save(np.vstack([np.hstack(ims[r:r + n]) for r in range(0, len(ims), n)]), sys.argv[3]); print(k, round((time.time() - s) / len(sys.argv[4:]), 2), 's/frame')
    else: render(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])

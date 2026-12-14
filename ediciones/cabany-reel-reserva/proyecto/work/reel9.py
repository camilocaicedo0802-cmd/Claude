"""Cabany reel: 'Reserva tu cabaña hasta el pago' — booking flow on cabanypanama.com (mobile recreation)
with the green A-frame cabin footage. Voice: Gemini TTS (Puck)."""
import sys, os, json, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
from fx3 import get, put, pop_state, pfont, STY, cursor_img
import mob as M

WORDS = []
for seg in json.load(open(f'{ROOT}/voice/words.json')):
    for w in seg['words']: WORDS.append((w['w'].strip(), w['s'], w['e']))
def T_(i): return WORDS[i][1]
DUR = round(WORDS[-1][2] + 1.7, 2)
LIMEf = tuple(v / 255 for v in LIME_B)
CLIPS = f'{ROOT}/../clips'

# ------------------------------------------------------------------ footage
@functools.lru_cache(maxsize=24)
def clip_raw(name, i):
    fs = CLIP_N[name]
    i = int(min(max(i, 0), fs - 1))
    im = cv2.imread(f'{CLIPS}/{name}/{i + 1:04d}.jpg')
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
CLIP_N = {d: len(os.listdir(f'{CLIPS}/{d}')) for d in os.listdir(CLIPS)}

def footage(t, name, t0, start=0.0, speed=1.0, z0=1.04, z1=1.14, dur=3.0, dark=0.0, fy=0.5):
    lt = (t - t0) * speed + start
    img = clip_raw(name, int(lt * 30))
    p = clamp((t - t0) / dur)
    z = z0 + (z1 - z0) * e_io(p) if dur > 0 else z0
    c = shift_img(img, 0, (0.5 - fy) * 200 * (z - 1), z)
    c = np.clip((c - 0.5) * 1.06 + 0.5 + 0.01, 0, 1)
    if dark > 0: c = c * (1 - dark)
    return c

@functools.lru_cache(maxsize=1)
def vign():
    y = np.linspace(-1, 1, H, dtype=np.float32)[:, None]; x = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    v = 1 - 0.32 * np.clip((x ** 2 * 0.6 + y ** 2) - 0.35, 0, 1)
    return v[..., None]

def grade(c, top=0.0, bot=0.0):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    m = 1 - top * np.clip(1 - y / 0.45, 0, 1) ** 1.5 - bot * np.clip((y - 0.55) / 0.45, 0, 1) ** 1.5
    return c * m * vign()

# ------------------------------------------------------------------ backgrounds
@functools.lru_cache(maxsize=6)
def photo_bg(img, blur):
    im = cover(Image.open(f'{ROOT}/site/img/{img}').convert('RGB'), W, H)
    a = np.asarray(im).astype(np.float32) / 255
    return cv2.GaussianBlur(a, (0, 0), blur) if blur else a

BLOBS = [(160, 420, 360, LIMEf, 0.16, 0.5), (940, 1400, 380, LIMEf, 0.12, 2.5), (880, 300, 220, LIMEf, 0.08, 4.2)]
def bg(t, photo='verde_ext.jpg', mix=0.30):
    c = grad_bg('dark').copy()
    c = c * (1 - mix) + photo_bg(photo, 30) * mix
    blobs(c, t, BLOBS)
    return c

# ------------------------------------------------------------------ phone
BZ = 14; PWL, PHL = M.SW + 2 * BZ, M.SH + 2 * BZ
RS = M.RS
BASE = 1420 / (PHL * RS)

@functools.lru_cache(maxsize=1)
def bezel():
    w, h = PWL * RS, PHL * RS
    ss = 2
    im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], 64 * RS * ss, fill=(58, 62, 66, 255))
    e = 3 * RS * ss
    d.rounded_rectangle([e, e, w * ss - 1 - e, h * ss - 1 - e], 61 * RS * ss, fill=(12, 12, 14, 255))
    im = im.resize((w, h), Image.LANCZOS)
    m = rounded_mask(M.SW * RS, M.SH * RS, 50 * RS)
    isl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); di = ImageDraw.Draw(isl)
    iw, ih = 112 * RS, 32 * RS
    di.rounded_rectangle([w / 2 - iw / 2, (BZ + 10) * RS, w / 2 + iw / 2, (BZ + 10) * RS + ih], ih // 2, fill=(0, 0, 0, 255))
    return im, m, isl

@functools.lru_cache(maxsize=5)
def phone(name, *args):
    scr = getattr(M, name)(*args)
    im, m, isl = bezel()
    out = im.copy(); out.paste(scr, (BZ * RS, BZ * RS), m); out.alpha_composite(isl)
    return pil_premul(out)

def draw_phone(c, key, cam, op=1.0):
    fx, fy, z, rx, ry, rz, cx, cy = cam
    arr = phone(*key)
    h, w = arr.shape[:2]
    q = quad3d(w, h, cx, cy, BASE * z, rx, ry, rz, (BZ + fx) / PWL, (BZ + fy) / PHL)
    sc = quad_scale(q, w, h)
    shadow_quad(c, q, blur=60 + 40 * sc, alpha=0.45 * op, off=(16 * sc, 50 * sc))
    warp(c, arr, q, op)
    return q

def scr_pt(q, x, y):
    w, h = PWL * RS, PHL * RS
    Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q.astype(np.float32))
    p = Mx @ np.array([(BZ + x) * RS, (BZ + y) * RS, 1.0])
    return p[0] / p[2], p[1] / p[2]

def cam_at(t, keys, cx=540, cy=1090, wob=1.0):
    fx, fy, z = kf(t, [(k[0], (k[1], k[2], k[3]), k[4] if len(k) > 4 else e_io) for k in keys])
    rx = 5 * math.sin(t * 0.7 + 1.0) * wob; ry = -7 * math.sin(t * 0.55) * wob; rz = 1.2 * math.sin(t * 0.4) * wob
    return (fx, fy, z, rx, ry, rz, cx, cy)

def tap(c, q, t, t0, x, y):
    p = prog(t, t0, t0 + 0.5)
    if p <= 0 or p >= 1: return
    X, Y = scr_pt(q, x, y)
    ov = (c * 255).astype(np.uint8)
    r = int(24 + 80 * e_out(p))
    cv2.circle(ov, (int(X), int(Y)), r, LIME_B, max(2, int(10 * (1 - p))), cv2.LINE_AA)
    if p < 0.45:
        cv2.circle(ov, (int(X), int(Y)), int(30 * (1 - 0.3 * p)), (255, 255, 255), -1, cv2.LINE_AA)
    a = 1 - p
    c[:] = c * (1 - a * 0.85) + ov.astype(np.float32) / 255 * a * 0.85

# ------------------------------------------------------------------ overlays
def text_at(c, t, text, style, y, t0, t1, size=None, x=540, out=0.07):
    img = get(text, style, size)
    sz = size or STY[style]['size']
    while img[3] > 980 and sz > 40:
        sz = int(sz * 0.92); img = get(text, style, sz)
    ps = pop_state(t, t0, t1, out=out)
    if ps: put(c, img, x - img[3] / 2, y, ps[0], ps[1], ps[2])

@functools.lru_cache(maxsize=40)
def pill(text, emo=None, size=40, style='lime'):
    f = pfont(700, False, size); tw = f.getlength(text)
    h = int(size * 2.0); ic = int(h * 0.62) if emo else 0
    w = int(tw + h * 0.9 + (ic + h * 0.2 if emo else 0))
    bgc, fg = {'lime': (LIME_B, GREEN), 'white': (WHITE, GREEN), 'dark': (GREEN, WHITE)}[style]
    im = Image.new('RGBA', (w * 3, h * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], h * 3 // 2, fill=bgc + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    x = h * 0.45
    if emo:
        e = emoji_img(emo, ic); im.alpha_composite(e, (int(x), int(h / 2 - e.height / 2))); x += ic + h * 0.2
    d.text((x, h / 2 + 1), text, font=f, fill=fg + (255,), anchor='lm')
    im, _ = add_shadow(im, blur=14, off=(0, 9), alpha=0.33, pad=34)
    return pil_premul(im)

def pop_item(c, t, t0, arr, x, y, t1=None, s=1.0, float_amp=6, rot=0):
    if t < t0: return
    p = prog(t, t0, t0 + 0.3)
    sc = s * (0.25 + 0.75 * e_back(p, 2.4)) if p < 1 else s
    op = clamp((t - t0) / 0.06)
    if t1 is not None and t >= t1:
        q = prog(t, t1, t1 + 0.18); sc *= 1 - 0.6 * e_in(q); op *= 1 - q
        if q >= 1: return
    paste(c, arr, x, y + float_amp * math.sin((t - t0) * 2.7 + x * 0.01), sc, rot, op)

@functools.lru_cache(maxsize=8)
def label(text):
    return pill(text, None, 34, 'lime')

def top_label(c, t, text, t0, t1, hold=1.7):
    t1 = min(t1, t0 + hold)
    if not (t0 <= t < t1 + 0.2): return
    p = prog(t, t0, t0 + 0.3); q = prog(t, t1, t1 + 0.2)
    arr = label(text)
    paste(c, arr, 540, 205 - 40 * (1 - e_out(p)) - 30 * e_in(q), 1.0 - 0.15 * q, 0, clamp(p * 3) * (1 - q))

@functools.lru_cache(maxsize=4)
def notif_arr(kind):
    im = M.yappy_notif() if kind == 'yappy' else M.confirm_notif()
    im = im.resize((im.width * 900 // im.width, im.height * 900 // im.width), Image.LANCZOS)
    im, _ = add_shadow(im, blur=26, off=(0, 16), alpha=0.4, pad=50)
    return pil_premul(im)

def notif(c, t, t0, kind, y=250, t1=None):
    if t < t0: return
    p = prog(t, t0, t0 + 0.45)
    yy = y - 260 * (1 - e_back(p, 1.6))
    op = clamp(p * 3)
    if t1 is not None and t > t1:
        q = prog(t, t1, t1 + 0.25); yy -= 260 * e_in(q); op *= 1 - q
    paste(c, notif_arr(kind), 540, yy, 1.0, 0, op)

def confetti(c, t, t0, cx, cy, n=60, seed=3):
    g = t - t0
    if g < 0 or g > 1.3: return
    rng = np.random.default_rng(seed)
    ov = (c * 255).astype(np.uint8)
    cols = [(169, 233, 58), (255, 255, 255), (248, 210, 74), (46, 139, 87)]
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi); v = rng.uniform(500, 1200)
        x = cx + math.cos(a) * v * g; y = cy + math.sin(a) * v * g + 1300 * g * g
        s = rng.uniform(8, 16); r = rng.uniform(0, 3.14) + g * 8
        pts = cv2.boxPoints(((x, y), (s * 2, s * 1.2), math.degrees(r))).astype(np.int32)
        cv2.fillConvexPoly(ov, pts, cols[k % 4], cv2.LINE_AA)
    a = 1 - clamp((g - 0.9) / 0.4)
    c[:] = c * (1 - a) + ov.astype(np.float32) / 255 * a

@functools.lru_cache(maxsize=4)
def logo_arr(kind, width):
    im = Image.open(f'{ROOT}/brand/logo-{kind}.png').convert('RGBA'); im = im.crop(im.getbbox())
    return pil_premul(im.resize((width, int(im.height * width / im.width)), Image.LANCZOS))

# ================================================================== scenes
def sc_hook(t):
    c = grade(footage(t, 'view', 0.0, 0.0, 1.0, 1.08, 1.2, 2.3), top=0.35, bot=0.25)
    text_at(c, t, '¿Quieres reservar', 'wb', 600, T_(0), T_(6) - 0.02, 78)
    text_at(c, t, 'una cabaña', 'big', 770, T_(3), T_(6) - 0.02, 150)
    text_at(c, t, 'en Boquete?', 'wb', 900, T_(4), T_(6) - 0.02, 78)
    return c

def sc_intro(t):
    c = grade(footage(t, 'dining', T_(6), 0.3, 1.0, 1.05, 1.16, 3.6), top=0.5, bot=0.45)
    text_at(c, t, 'Te enseño cómo', 'w', 560, T_(6), T_(18) - 0.02, 70)
    text_at(c, t, 'paso a paso', 'big', 720, T_(12), T_(18) - 0.02, 140)
    text_at(c, t, 'hasta el pago', 'wc', 860, T_(15), T_(18) - 0.02, 92)
    pop_item(c, t, T_(16), pill('Tarjeta Visa', '💳', 44, 'white'), 330, 1080, s=1.0)
    pop_item(c, t, T_(17) - 0.1, pill('Yappy', '📱', 44, 'lime'), 760, 1080, s=1.0)
    return c

HOME_BTN = (195, 520)
def sc_phone_a(t):
    c = bg(t)
    # fly in
    p = prog(t, 5.77, 6.30)
    keys = [(5.77, 195, 422, 0.9), (6.9, 195, 422, 1.0), (7.45, 195, 418, 1.42), (9.95, 195, 418, 1.42),
            (10.25, 195, 422, 1.05), (10.6, 195, 410, 1.3), (11.2, 195, 400, 1.36)]
    cam = list(cam_at(t, keys))
    cam[7] = 1090 + 1500 * (1 - e_out5(p)); cam[3] += 40 * (1 - e_out(p)); cam[5] += -10 * (1 - e_out(p))
    if t < 6.95:
        n = int(round(16 * prog(t, 5.98, 6.78)))
        key = ('s_url', n)
    elif t < 10.25:
        hl = -1
        if t >= T_(24) - 0.05: hl = 0
        if t >= T_(26) - 0.05: hl = 1
        if t >= T_(28) - 0.05: hl = 2
        if t >= 9.95: hl = -1
        filled = (t >= T_(24) + 0.05) + (t >= T_(26) + 0.3) + (t >= T_(28) + 0.3)
        typed = int(17 * prog(t, T_(24) + 0.05, T_(24) + 0.6))
        key = ('s_home', int(filled), hl, 9.95 <= t < 10.15, typed)
    else:
        hl = round(prog(t, 10.3, 10.55), 2)
        key = ('s_results', hl, False, t >= 10.78)
    q = draw_phone(c, key, tuple(cam))
    if 6.95 <= t < 10.25: tap(c, q, t, 9.95, *HOME_BTN)
    if t >= 10.25: tap(c, q, t, 10.76, 346, 298)
    top_label(c, t, '1 · Entra a la web', 5.95, T_(22))
    top_label(c, t, '2 · Busca tu cabaña', T_(22), 11.17)
    pop_item(c, t, T_(24) + 0.05, pill('Boquete', '📍', 40, 'white'), 250, 1700, t1=10.2)
    pop_item(c, t, T_(26) + 0.1, pill('19 – 21 dic', '📅', 40, 'white'), 540, 1800, t1=10.2)
    pop_item(c, t, T_(28) + 0.1, pill('2 personas', '👥', 40, 'white'), 820, 1700, t1=10.2)
    return c

def sc_name(t):
    c = grade(footage(t, 'ext', T_(34), 1.6, 1.0, 1.02, 1.16, 3.4, fy=0.45), top=0.55, bot=0.4)
    text_at(c, t, 'Cabaña', 'wb', 380, T_(35), T_(46) - 0.02, 84)
    text_at(c, t, 'Mirador Verde', 'big', 530, T_(36), T_(46) - 0.02, 130)
    pop_item(c, t, T_(38), pill('A 10 min del parque de Boquete', '📍', 40, 'lime'), 540, 1660)
    pop_item(c, t, T_(34) + 0.3, pill('Nuevo en Cabany', '✨', 34, 'white'), 540, 230, s=1.0, float_amp=3)
    return c

def sc_listing(t):
    c = bg(t, 'verde_comedor.jpg')
    keys = [(T_(46) - 0.05, 195, 260, 1.15), (T_(46) + 0.4, 195, 240, 1.45)]
    cam = cam_at(t, keys)
    idx = 2 * e_io(prog(t, T_(46) + 0.1, T_(46) + 0.45)) if t < T_(48) else 2 + e_io(prog(t, T_(48), T_(48) + 0.4))
    idx = min(idx, 3)
    q = draw_phone(c, ('s_listing', int(round(idx * 20)), 6, -1, 0, False), cam)
    if T_(46) + 0.05 <= t < T_(46) + 0.5:
        X, Y = scr_pt(q, 300 - 200 * prog(t, T_(46) + 0.1, T_(46) + 0.45), 180)
        paste(c, touch_dot(), X, Y, 1.0, 0, 0.9)
    top_label(c, t, '3 · Mira las fotos', T_(46), T_(49))
    return c

@functools.lru_cache(maxsize=1)
def touch_dot():
    im = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 20, 100, 100], fill=(255, 255, 255, 170), outline=LIME_B + (255,), width=6)
    return pil_premul(im)

def sc_amen(name, t0, txt, emo, start=0.0, t_end=None, fy=0.5):
    def f(t):
        c = grade(footage(t, name, t0, start, 1.0, 1.06, 1.18, (t_end or t0 + 1.2) - t0, fy=fy), top=0.25, bot=0.5)
        pop_item(c, t, t0 + 0.05, pill(txt, emo, 46, 'lime'), 540, 1600, float_amp=4)
        return c
    return f

D1, D2, GUEST = (294, 402), (47, 440), (342, 552)
RES_BTN = (195, M.SH - 70)
def sc_booking(t):
    c = bg(t, 'verde_habitacion.jpg')
    keys = [(T_(62), 195, 380, 1.25), (T_(62) + 0.5, 195, 380, 1.38), (22.3, 195, 410, 1.38), (22.55, 195, 560, 1.42),
            (23.15, 195, 560, 1.42), (23.5, 195, 650, 1.5), (25.2, 195, 650, 1.5), (25.55, 195, 700, 1.3)]
    cam = cam_at(t, keys)
    p_in = prog(t, T_(62), T_(62) + 0.4)
    cam = list(cam); cam[7] += 900 * (1 - e_out5(p_in))
    n_dates = (t >= T_(67)) + (t >= T_(69))
    guests = 2 if t >= T_(72) + 0.05 else 1
    hl = 0 if t < 22.3 else (1 if t < T_(73) else 2)
    tot = -1 if t < T_(73) else int(round(480 * e_out(prog(t, T_(73) + 0.15, T_(74) + 0.6))))
    pressed = 25.6 <= t < 25.85
    q = draw_phone(c, ('s_booking', int(n_dates), guests, tot, pressed, hl), tuple(cam))
    tap(c, q, t, T_(67) - 0.05, *D1); tap(c, q, t, T_(69) - 0.05, *D2); tap(c, q, t, T_(72) - 0.02, *GUEST)
    tap(c, q, t, 25.6, *RES_BTN)
    top_label(c, t, '4 · Fechas y huéspedes', T_(62), 25.9)
    pop_item(c, t, T_(69) + 0.1, pill('19 – 21 dic', '📅', 40, 'white'), 270, 1700, t1=25.6)
    pop_item(c, t, T_(72) + 0.1, pill('2 huéspedes', '👥', 40, 'white'), 800, 1700, t1=25.6)
    pop_item(c, t, T_(78), pill('Sin sorpresas', '✅', 44, 'lime'), 540, 1560, t1=25.6)
    return c

VISA_ROW, YAP_ROW, PAY_BTN = (195, 305), (195, 529), (195, M.SH - 51)
def sc_checkout(t):
    c = bg(t, 'verde_vista.jpg')
    keys = [(25.85, 195, 300, 1.15), (26.4, 195, 330, 1.42), (27.5, 195, 330, 1.42), (28.3, 195, 400, 1.35),
            (30.4, 195, 440, 1.35), (31.6, 195, 560, 1.18), (32.6, 195, 600, 1.12)]
    cam = cam_at(t, keys)
    n_data = (t >= 26.72) + (t >= 26.88) + (t >= 27.04)
    sel = -1
    if t >= 28.85: sel = 0
    if t >= 29.95: sel = 1
    n_card = int(19 * prog(t, 28.98, 29.62))
    n_phone = int(9 * prog(t, 30.08, 30.5))
    scroll = int(round(50 * e_io(prog(t, 27.55, 28.25))))
    ps = 0
    if t >= 31.95: ps = 1
    if t >= 32.15: ps = 2
    spin = int(t * 30) % 15
    q = draw_phone(c, ('s_checkout', int(n_data), sel, n_card, n_phone, ps, spin, scroll), cam)
    tap(c, q, t, 28.85, *VISA_ROW); tap(c, q, t, 29.95, *YAP_ROW); tap(c, q, t, 31.95, *PAY_BTN)
    top_label(c, t, '5 · Paga seguro', 25.85, 33.2)
    pop_item(c, t, T_(91) - 0.05, pill('Visa', '💳', 42, 'white'), 270, 1720, t1=31.9)
    pop_item(c, t, T_(94), pill('Yappy', '📱', 42, 'lime'), 800, 1720, t1=31.9)
    notif(c, t, T_(95), 'yappy', 380, t1=31.75)
    return c

def sc_success(t):
    c = bg(t, 'verde_ext.jpg', 0.35)
    keys = [(32.75, 195, 420, 1.12), (33.3, 195, 420, 1.0), (34.5, 195, 430, 1.04)]
    cam = cam_at(t, keys)
    p = prog(t, 32.78, 33.3)
    q = draw_phone(c, ('s_success', int(round(20 * p)), 1), cam)
    confetti(c, t, T_(104), 540, 900)
    notif(c, t, T_(104) + 0.05, 'confirm', 250)
    return c

def sc_end(t):
    c = grade(footage(t, 'path', T_(108), 0.2, 1.0, 1.04, 1.14, 3.9), top=0.45, bot=0.55)
    text_at(c, t, '¡Así de fácil!', 'big', 640, T_(108), DUR + 1, 130)
    text_at(c, t, 'Reserva hoy', 'wb', 800, T_(111), DUR + 1, 84)
    if t >= T_(114): pop_item(c, t, T_(114), pill('cabanypanama.com', '🌐', 46, 'lime'), 540, 950, float_amp=3)
    p = prog(t, T_(111), T_(111) + 0.4)
    paste(c, logo_arr('white', 520), 540, 1480, 0.7 + 0.3 * e_back(p, 1.8), 0, clamp(p * 3))
    return c

SCENES = [(0.0, sc_hook), (T_(6), sc_intro), (T_(18), sc_phone_a), (T_(34), sc_name), (T_(46), sc_listing),
          (T_(49), sc_amen('kitchen', T_(49), 'Cocina equipada', '🍳', 0.2, T_(51))),
          (T_(51), sc_amen('bed', T_(51), 'Habitaciones cómodas', '🛏️', 0.6, T_(54))),
          (T_(54), sc_amen('balcony', T_(54), 'Balcón con vista a la cordillera', '⛰️', 0.0, T_(62), 0.4)),
          (T_(62), sc_booking), (25.85, sc_checkout), (32.75, sc_success), (T_(108), sc_end)]
CUTS = [T_(6), T_(18), T_(34), T_(46), T_(49), T_(51), T_(54), T_(62), T_(108)]
SOFT = [25.85, 32.75]   # in-phone screen changes (flash only)
END_T = T_(108)

def scene(t):
    fn = SCENES[0][1]
    for t0, f in SCENES:
        if t >= t0: fn = f
    return fn(t)

def frame(t):
    c = None
    for k, tc in enumerate(CUTS):
        if abs(t - tc) < 0.12:
            if k % 3 == 1:
                p = prog(t, tc - 0.12, tc + 0.12); kk = e_io(p)
                A = scene(min(t, tc - 1e-3)); B = scene(max(t, tc))
                A = shift_img(A, -W * kk, 0); B = shift_img(B, W * (1 - kk), 0)
                cut = int(W * (1 - kk)); c = A.copy(); c[:, cut:] = B[:, cut:]
                c = motion_blur(c, 120 * math.sin(math.pi * p), 0)
            elif k % 3 == 0:
                if t < tc: p = e_in(prog(t, tc - 0.12, tc)); c = zoom_blur(shift_img(scene(t), 0, 0, 1 + 0.2 * p), 0.3 * p)
                else: p = 1 - e_out(prog(t, tc, tc + 0.12)); c = zoom_blur(shift_img(scene(t), 0, 0, 1 + 0.15 * p), 0.3 * p)
            else:
                kk = 1 - abs(t - tc) / 0.12
                c = scene(t); b = gblur(c, 2 + 24 * kk); c = np.clip((b * (1 - 0.5 * kk) + 0.5 * kk) * (1 + 0.4 * kk), 0, 1)
            break
    if c is None:
        c = scene(t)
        for tc in SOFT:
            if abs(t - tc) < 0.08:
                kk = 1 - abs(t - tc) / 0.08; c = np.clip(c + 0.35 * kk, 0, 1)
    if t < END_T - 0.2:
        lum = float(c[40:115, 870:1030].mean())
        k = clamp((lum - 0.55) / 0.15)
        if k < 1: paste(c, logo_arr('white', 150), 950, 76, 1.0, 0, 0.55 * (1 - k))
        if k > 0: paste(c, logo_arr('green', 150), 950, 76, 1.0, 0, 0.6 * k)
    if t > DUR - 0.3: c = c * clamp((DUR - t) / 0.3)
    return np.clip(c, 0, 1)

def save(c, path, q=94):
    cv2.imwrite(path, cv2.cvtColor((c * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])

def render_worker(k, n, out):
    os.makedirs(out, exist_ok=True)
    for i in range(k, int(DUR * FPS), n):
        p = f'{out}/{i:05d}.jpg'
        if not os.path.exists(p): save(frame(i / FPS), p, 95)

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/test', exist_ok=True)
    for a in sys.argv[1:]:
        t = float(a); save(frame(t), f'{ROOT}/test/t_{t:06.2f}.jpg')

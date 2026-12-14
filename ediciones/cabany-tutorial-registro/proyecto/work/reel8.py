"""Cabany YouTube tutorial: how to register a cabin (part 1) and a tourism business (part 2).
One timeline, two formats: FMT=h -> 1920x1080 (YouTube), FMT=v -> 1080x1920 (Shorts / phones).
Voice: Gemini TTS (Puck). Screens: animated recreations of the client's official step graphics."""
import sys, os, json, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
from fx3 import get, put, pop_state, cursor_img, pfont, STY
import ui5, ui6, ui8

HZ = W > H                     # horizontal (YouTube) layout
F = 'h' if HZ else 'v'
LIMEf = tuple(v / 255 for v in LIME_B)
VO = json.load(open(f'{ROOT}/voice/words.json'))
WORDS = [(w['w'].strip(), w['s'], w['e']) for s in VO['segs'] for w in s['words']]
def T_(i): return WORDS[i][1]
P1, P2, P_END = VO['offs'][1], VO['offs'][2], VO['offs'][3]
DUR = round(WORDS[-1][2] + 1.9, 2)
def Y(v, h): return h if HZ else v
TS = 0.74 if HZ else 1.0       # text scale
RS = ui5.RS

# ------------------------------------------------------------------ footage
CLIPS = f'{ROOT}/clips_{F}'
CLIP_N = {d: len(os.listdir(f'{CLIPS}/{d}')) for d in os.listdir(CLIPS)}
@functools.lru_cache(maxsize=16)
def clip_raw(name, i):
    i = int(min(max(i, 0), CLIP_N[name] - 1))
    im = cv2.imread(f'{CLIPS}/{name}/{i + 1:04d}.jpg')
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255

def footage(t, name, t0, start=0.0, z0=1.04, z1=1.14, dur=3.0):
    img = clip_raw(name, int(((t - t0) + start) * 30))
    z = z0 + (z1 - z0) * e_io(clamp((t - t0) / dur))
    c = shift_img(img, 0, 0, z)
    return np.clip((c - 0.5) * 1.06 + 0.51, 0, 1)

@functools.lru_cache(maxsize=1)
def vign():
    y = np.linspace(-1, 1, H, dtype=np.float32)[:, None]; x = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    return (1 - 0.32 * np.clip((x ** 2 * 0.6 + y ** 2) - 0.35, 0, 1))[..., None]

def grade(c, top=0.0, bot=0.0, all_=0.0):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    m = 1 - top * np.clip(1 - y / 0.45, 0, 1) ** 1.5 - bot * np.clip((y - 0.55) / 0.45, 0, 1) ** 1.5
    return c * m * vign() * (1 - all_)

@functools.lru_cache(maxsize=6)
def photo_bg(img, blur):
    im = cover(Image.open(f'{ROOT}/site/img/{img}').convert('RGB'), W, H)
    a = np.asarray(im).astype(np.float32) / 255
    return cv2.GaussianBlur(a, (0, 0), blur) if blur else a

BLOBS = [(160 * W / 1080, 420 * H / 1920, 360, LIMEf, 0.16, 0.5), (940 * W / 1080, 1400 * H / 1920, 380, LIMEf, 0.12, 2.5),
         (880 * W / 1080, 300 * H / 1920, 220, LIMEf, 0.08, 4.2)]
def bg(t, photo='verde_ext.jpg', mix=0.28):
    c = grad_bg('dark').copy()
    c = c * (1 - mix) + photo_bg(photo, 30) * mix
    blobs(c, t, BLOBS)
    return c

# ------------------------------------------------------------------ text + sprites
def fit_text(text, style, size, maxw):
    img = get(text, style, size); sz = size
    while img[3] > maxw and sz > 30:
        sz = int(sz * 0.93); img = get(text, style, sz)
    return img

def text_at(c, t, text, style, y, t0, t1, size, x=None, maxw=None, left=False):
    size = int(size * TS)
    img = fit_text(text, style, size, maxw or (W - 120))
    ps = pop_state(t, t0, t1)
    if ps:
        xl = x if left else (W / 2 if x is None else x) - img[3] / 2
        put(c, img, xl, y, ps[0], ps[1], ps[2])
    return img

@functools.lru_cache(maxsize=48)
def emoji_arr(ch, size): return pil_premul(emoji_img(ch, size))

def pop_item(c, t, t0, arr, x, y, t1=None, s=1.0, float_amp=6, rot=0):
    if t < t0: return
    p = prog(t, t0, t0 + 0.3)
    sc = s * (0.25 + 0.75 * e_back(p, 2.4)) if p < 1 else s
    op = clamp((t - t0) / 0.06)
    if t1 is not None and t >= t1:
        q = prog(t, t1, t1 + 0.18); sc *= 1 - 0.6 * e_in(q); op *= 1 - q
        if q >= 1: return
    paste(c, arr, x, y + float_amp * math.sin((t - t0) * 2.7 + x * 0.01), sc, rot, op)

@functools.lru_cache(maxsize=60)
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

@functools.lru_cache(maxsize=12)
def icon_disc(emo, size=150):
    im = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size * 2 - 1, size * 2 - 1], fill=LIME_B + (255,))
    im = im.resize((size, size), Image.LANCZOS)
    e = emoji_img(emo, int(size * 0.56)); im.alpha_composite(e, (size // 2 - e.width // 2, size // 2 - e.height // 2))
    im, _ = add_shadow(im, blur=16, off=(0, 10), alpha=0.35, pad=36)
    return pil_premul(im)

@functools.lru_cache(maxsize=4)
def logo_arr(kind, width):
    im = Image.open(f'{ROOT}/brand/logo-{kind}.png').convert('RGBA'); im = im.crop(im.getbbox())
    return pil_premul(im.resize((width, int(im.height * width / im.width)), Image.LANCZOS))

@functools.lru_cache(maxsize=2)
def stamp():
    w, h = 560, 200
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, w * 2 - 12, h * 2 - 12], 40, outline=LIME_B + (255,), width=20)
    d.text((w, h + 4), 'GRATIS', font=pfont(900, False, 190), fill=LIME_B + (255,), anchor='mm')
    return pil_premul(im.resize((w, h), Image.LANCZOS))

@functools.lru_cache(maxsize=12)
def badge(text, size=30):
    f = pfont(800, False, size); tw = f.getlength(text)
    w, h = int(tw + size * 2.1), int(size * 2.05)
    im = Image.new('RGBA', (w * 3, h * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], h * 3 // 2, fill=LIME_B + (255,))
    im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((w / 2, h / 2 + 1), text, font=f, fill=GREEN + (255,), anchor='mm')
    im, _ = add_shadow(im, blur=12, off=(0, 8), alpha=0.35, pad=30)
    return pil_premul(im)

@functools.lru_cache(maxsize=16)
def tracker(step, n, scale=1.0):
    gap = 76; w, h = int(40 * 2 + gap * (n - 1)), 70
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    xs = [40 + k * gap for k in range(n)]
    d.line([(xs[0] * 2, 70), (xs[-1] * 2, 70)], fill=(255, 255, 255, 70), width=6)
    if step > 1: d.line([(xs[0] * 2, 70), (xs[min(step, n) - 1] * 2, 70)], fill=LIME_B + (255,), width=6)
    f = pfont(800, False, 34)
    for k, x in enumerate(xs):
        m = k + 1; r = 30 if m == step else 22
        if m < step:
            d.ellipse([x * 2 - r, 70 - r, x * 2 + r, 70 + r], fill=LIME_B + (255,))
            d.line([(x * 2 - 11, 70), (x * 2 - 3, 79), (x * 2 + 12, 61)], fill=GREEN + (255,), width=6)
        elif m == step:
            d.ellipse([x * 2 - r, 70 - r, x * 2 + r, 70 + r], fill=LIME_B + (255,))
            d.text((x * 2, 72), str(m), font=f, fill=GREEN + (255,), anchor='mm')
        else:
            d.ellipse([x * 2 - r, 70 - r, x * 2 + r, 70 + r], fill=GREEN_D + (255,), outline=(255, 255, 255, 110), width=4)
            d.text((x * 2, 72), str(m), font=f, fill=(255, 255, 255, 150), anchor='mm')
    im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    return pil_premul(im)

@functools.lru_cache(maxsize=4)
def check_dot(on, size=40):
    ss = 3; S_ = size * ss
    im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if on:
        d.ellipse([2, 2, S_ - 2, S_ - 2], fill=LIME_B + (255,))
        d.line([(S_ * .28, S_ * .52), (S_ * .44, S_ * .68), (S_ * .73, S_ * .36)], fill=GREEN + (255,), width=int(S_ * .1), joint='curve')
    else:
        d.ellipse([4, 4, S_ - 4, S_ - 4], outline=(255, 255, 255, 120), width=int(S_ * .07))
    return pil_premul(im.resize((size, size), Image.LANCZOS))

# ------------------------------------------------------------------ cards / camera
ZONE = (1290, 548, 1060, 840) if HZ else (540, 1160, 980, 1060)
@functools.lru_cache(maxsize=10)
def ui(mod, name, *state):
    return pil_premul(getattr({'u5': ui5, 'u6': ui6, 'u8': ui8}[mod], name)(*state))

def card(c, arr, cam, op=1.0, shadow=0.42):
    cx, cy, dw, rx, ry, rz, ax, ay = cam
    h, w = arr.shape[:2]
    q = quad3d(w, h, cx, cy, dw / w, rx, ry, rz, ax, ay)
    if shadow > 0 and op > 0.05:
        sc = quad_scale(q, w, h)
        shadow_quad(c, q, blur=50 + 30 * sc, alpha=shadow * op, off=(14, 34))
    warp(c, arr, q, op)
    return q

def card_pt(q, arr, x, y):
    h, w = arr.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q.astype(np.float32))
    p = M @ np.array([x * RS, y * RS, 1.0])
    return p[0] / p[2], p[1] / p[2]

def show_card(c, t, arr, keys, t_in, vz=1.0, op=1.0, wob=1.0, fly=True):
    """keys: [(t, fx, fy, z)] in card logical coords; z = 1 fits the zone. vz boosts zoom in the vertical format."""
    h, w = arr.shape[:2]; wl, hl = w / RS, h / RS
    fit = min(ZONE[2] / wl, ZONE[3] / hl)
    fx, fy, z = kf(t, [(k[0], (k[1], k[2], k[3]), k[4] if len(k) > 4 else e_io) for k in keys])
    if not HZ: z = 1 + (z - 1) * vz
    p = prog(t, t_in, t_in + 0.5)
    cy = ZONE[1] + (H * 0.55 * (1 - e_out5(p)) if fly else 0)
    rx = 6 + 30 * (1 - e_out(p)) if fly else 6
    ry = wob * 6 * math.sin((t - t_in) * 0.7) + (-14 * (1 - e_out(p)) if fly else 0)
    dw, dh = wl * fit * z, hl * fit * z
    def lim(a, zs, ds):  # keep the card covering the zone (if larger) or inside it (if smaller)
        lo, hi = zs / (2 * ds), 1 - zs / (2 * ds)
        return min(max(a, min(lo, hi)), max(lo, hi))
    ax, ay = lim(fx / wl, ZONE[2], dw), lim(fy / hl, ZONE[3], dh)
    return card(c, arr, (ZONE[0], cy, dw, rx, ry, 0, ax, ay), op=op * (clamp(p * 4) if fly else 1))

def ripple(c, t, t0, x, y):
    p = prog(t, t0, t0 + 0.45)
    if p <= 0 or p >= 1: return
    ov = (c * 255).astype(np.uint8)
    cv2.circle(ov, (int(x), int(y)), int(18 + 70 * e_out(p)), LIME_B, max(2, int(9 * (1 - p))), cv2.LINE_AA)
    a = 1 - p
    c[:] = c * (1 - a) + ov.astype(np.float32) / 255 * a

CUR_S = 1.0 if HZ else 1.25
def cursor_to(c, t, t0, t1, start, target, t_click=None, t_end=None):
    """glide from a fixed screen point to a (moving) target, optional click."""
    t_end = t_end if t_end is not None else t1 + 0.6
    if t < t0 or t > t_end: return
    p = e_io(prog(t, t0, t1))
    x = start[0] + (target[0] - start[0]) * p; y = start[1] + (target[1] - start[1]) * p
    s = CUR_S * (0.85 if t_click is not None and t_click <= t < t_click + 0.12 else 1.0)
    paste(c, cursor_img(), x + 18 * s, y + 22 * s, s, 0, clamp((t - t0) / 0.12))
    if t_click is not None: ripple(c, t, t_click, target[0], target[1])

CUR_START = (1700, 1000) if HZ else (900, 1780)

def confetti(c, t, t0, cx, cy, n=50, seed=3):
    g = t - t0
    if g < 0 or g > 1.2: return
    rng = np.random.default_rng(seed)
    ov = (c * 255).astype(np.uint8)
    cols = [(169, 233, 58), (255, 255, 255), (248, 210, 74), (46, 139, 87)]
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi); v = rng.uniform(420, 980)
        x = cx + math.cos(a) * v * g; y = cy + math.sin(a) * v * g + 1100 * g * g
        s = rng.uniform(7, 14); r = rng.uniform(0, 3.14) + g * 8
        pts = cv2.boxPoints(((x, y), (s * 2, s * 1.2), math.degrees(r))).astype(np.int32)
        cv2.fillConvexPoly(ov, pts, cols[k % 4], cv2.LINE_AA)
    a = 1 - clamp((g - 0.8) / 0.4)
    c[:] = c * (1 - a) + ov.astype(np.float32) / 255 * a

@functools.lru_cache(maxsize=8)
def notif_arr(title, sub): return pil_premul(ui5.notif(title, sub))

def plane(c, t, t0, x0, y0):
    if t < t0: return
    p = prog(t, t0, t0 + 0.8)
    if p >= 1: return
    x = x0 - 100 + 900 * e_in(p); y = y0 - 700 * e_in(p) - 60 * math.sin(p * math.pi)
    paste(c, emoji_arr('✈️', 120), x, y, (1.0 - 0.4 * p) * CUR_S, -30, 1 - clamp((p - 0.8) / 0.2))

# ------------------------------------------------------------------ step layout: header + checklist
COLX = 112
@functools.lru_cache(maxsize=1)
def left_alpha():
    x = np.arange(W, dtype=np.float32)
    return (np.clip((960 - x) / 300, 0, 1) ** 0.8 * 0.985)[None, :, None]

@functools.lru_cache(maxsize=1)
def band_alpha():
    y = np.arange(H, dtype=np.float32)
    return np.clip(1 - (y - 480) / 120, 0, 1)[:, None, None]

def header(c, t, part, step, nsteps, t0, t1, l1, l2, tag=None):
    op = clamp((t - t0) / 0.15)
    p = prog(t, t0 + 0.05, t0 + 0.35)
    plabel = 'PARTE 1 · TU CABAÑA' if part == 1 else 'PARTE 2 · TU NEGOCIO TURÍSTICO'
    btxt = tag or f'PASO {step}'
    if HZ:
        a = left_alpha(); c[:] = c * (1 - a) + grad_bg('dark') * a
        txt = get(plabel, 'w', 22); put(c, txt, COLX, 112, 0.7 * op, 1.0, 0)
        tr = tracker(min(step, nsteps + 1), nsteps, 0.8)
        paste(c, tr, COLX + tr.shape[1] / 2 - 26, 168, 1.0, 0, op)
        bd = badge(btxt, 24)
        paste(c, bd, COLX + bd.shape[1] / 2 - 30, 238, 0.6 + 0.4 * e_back(p, 2.2), 0, op * clamp(p * 4))
        text_at(c, t, l1, 'wb', 338, t0 + 0.12, t1 + 1, 74, x=COLX, maxw=720, left=True)
        text_at(c, t, l2, 'g', 430, t0 + 0.22, t1 + 1, 100, x=COLX, maxw=720, left=True)
    else:
        a = band_alpha()[:640] * 0.96
        c[:640] = c[:640] * (1 - a) + grad_bg('dark')[:640] * a
        txt = get(plabel, 'w', 26); put(c, txt, 540 - txt[3] / 2, 112, 0.7 * op, 1.0, 0)
        paste(c, tracker(min(step, nsteps + 1), nsteps), 540, 182, 1.0, 0, op)
        paste(c, badge(btxt), 540, 272, 0.6 + 0.4 * e_back(p, 2.2), 0, op * clamp(p * 4))
        text_at(c, t, l1, 'wb', 384, t0 + 0.12, t1 + 1, 66)
        text_at(c, t, l2, 'g', 466, t0 + 0.22, t1 + 1, 82)

def checklist(c, t, items, t_end):
    """items: [(t_show, t_done, emoji, text)]. HZ: list under the header; vertical: one pill at a time."""
    if HZ:
        for k, (ts, td, emo, txt) in enumerate(items):
            if t < ts: continue
            p = prog(t, ts, ts + 0.3)
            y = 548 + k * 64
            dx = -40 * (1 - e_out(p)); op = clamp(p * 3)
            on = t >= td
            q = prog(t, td, td + 0.25)
            paste(c, check_dot(on, 40), COLX + 20 + dx, y - 11, 1.0 + (0.35 * math.sin(math.pi * q) if on else 0), 0, op)
            img = fit_text(txt, 'w', 33, 640)
            put(c, img, COLX + 60 + dx, y, op * (1.0 if on or k == len([i for i in items if t >= i[0]]) - 1 else 0.75), 1.0, 0)
    else:
        for k, (ts, td, emo, txt) in enumerate(items):
            t1 = items[k + 1][0] - 0.05 if k + 1 < len(items) else t_end - 0.1
            if ts <= t < t1 + 0.2:
                pop_item(c, t, ts, pill(txt, '✅' if t >= td else emo, 40, 'lime'), 540, 1760, t1=t1, float_amp=3)

# ------------------------------------------------------------------ progress bar (YouTube-style chapters)
SEGS = [(0.0, 'Introducción'), (P1, 'Parte 1 · Registra tu cabaña'), (P2, 'Parte 2 · Registra tu negocio turístico'), (P_END, 'Cierre')]
def progress_bar(c, t):
    x0, x1 = (60, W - 60)
    y = H - 22 if HZ else H - 34
    tot = DUR
    ov = (c * 255).astype(np.uint8)
    for k, (ts, lab) in enumerate(SEGS):
        te = SEGS[k + 1][0] if k + 1 < len(SEGS) else tot
        a = x0 + (x1 - x0) * ts / tot + (3 if k else 0); b = x0 + (x1 - x0) * te / tot - 3
        cv2.rectangle(ov, (int(a), y - 3), (int(b), y + 3), (255, 255, 255), -1)
        if t > ts:
            f = min(1, (t - ts) / (te - ts)); bb = a + (b - a) * f
            cv2.rectangle(ov, (int(a), y - 3), (int(bb), y + 3), LIME_B, -1)
    c[y - 6:y + 7] = c[y - 6:y + 7] * 0.35 + ov[y - 6:y + 7].astype(np.float32) / 255 * 0.65
    if HZ:
        lab = next(l for ts, l in reversed(SEGS) if t >= ts)
        img = get(lab, 'w', 20); put(c, img, x0, y - 18, 0.75, 1.0, 0)

# ================================================================== INTRO
def sc_open(t):
    c = grade(footage(t, 'aerial', 0, 0.0, 1.10, 1.02, 2.9), top=0.3, bot=0.35, all_=0.12)
    text_at(c, t, '¡Hola!', 'big', Y(900, 560), T_(0), T_(1) - 0.05, 170)
    text_at(c, t, 'Bienvenido a', 'wb', Y(780, 400), T_(1), 2.8, 70)
    if t >= T_(3) - 0.08:
        p = prog(t, T_(3) - 0.08, T_(3) + 0.3)
        paste(c, logo_arr('white', 640 if not HZ else 560), W / 2, Y(930, 530), 0.6 + 0.4 * e_back(p, 2.0), 0, clamp(p * 3))
    return c

TYPES = [(2.80, 'cabin', T_(8), '🏡', 'una cabaña', 'Si tienes'), (T_(9), 'hotel', T_(10), '🏨', 'un hospedaje', 'Si tienes'),
         (T_(11), 'road', T_(12), '🧳', 'agencia de viajes', 'Si tienes una'), (T_(15), 'mount', T_(17), '🗺️', 'tour operador', 'o eres'),
         (T_(18), 'pony', T_(18) + 0.04, '🥾', 'guía turístico', 'o eres'), (T_(20), 'fog', T_(21), '🚐', 'transportista', 'o eres')]
def sc_type(k):
    t0, clip, tw, emo, word, pre = TYPES[k]
    t1 = TYPES[k + 1][0] if k + 1 < len(TYPES) else T_(22)
    def f(t):
        c = grade(footage(t, clip, t0, 0.2, 1.06, 1.16, t1 - t0), top=0.35, bot=0.45, all_=0.08)
        text_at(c, t, pre, 'wb', Y(820, 440), t0, t1, 72)
        text_at(c, t, word, 'big', Y(990, 590), tw, t1, 140)
        pop_item(c, t, t0 + 0.02, icon_disc(emo, 170 if not HZ else 140), W / 2, Y(620, 270))
        return c
    return f

NOTI = [('¡Nueva reserva!', 'María (Panamá) · 2 noches'), ('¡Nueva reserva!', 'Tour Volcán Barú · 4 personas'), ('¡Nueva reserva!', 'John (USA) · 3 noches')]
def sc_explain(t):
    c = bg(t, 'verde_vista.jpg', 0.3)
    cx = 560 if HZ else 540
    text_at(c, t, 'En este video', 'w', Y(500, 300), T_(22), T_(44) - 0.05, 60, x=cx)
    text_at(c, t, 'paso a paso', 'big', Y(660, 430), T_(27), T_(44) - 0.05, 150, x=cx)
    text_at(c, t, 'registra tu negocio', 'wb', Y(780, 540), T_(31), T_(44) - 0.05, 72, x=cx)
    text_at(c, t, 'y recibe reservas', 'g', Y(890, 640), T_(40), T_(44) - 0.05, 90, x=cx)
    for k, (a, b) in enumerate(NOTI):
        tk = T_(37) + k * 0.55
        if t < tk: continue
        p = prog(t, tk, tk + 0.35)
        x, y = (1420, 330 + k * 175) if HZ else (540, 1150 + k * 190)
        paste(c, notif_arr(a, b), x, y + 40 * (1 - e_back(p, 1.6)), (0.78 if HZ else 1.0) * (0.7 + 0.3 * e_back(p, 2)), 0, clamp(p * 4))
    return c

def sc_free(t):
    c = bg(t, 'verde_ext.jpg', 0.3)
    text_at(c, t, 'Y lo mejor:', 'wb', Y(640, 300), T_(44), T_(52) - 0.05, 80)
    text_at(c, t, 'publicar tu negocio', 'w', Y(760, 400), T_(47), T_(52) - 0.05, 64)
    if t >= T_(49):
        p = prog(t, T_(49), T_(49) + 0.3)
        paste(c, stamp(), W / 2, Y(980, 600), (1.5 if not HZ else 1.15) * (1.8 - 0.8 * e_out(p)), -6, clamp(p * 4))
    text_at(c, t, 'no tiene ningún costo', 'g', Y(1230, 810), T_(50), T_(52) - 0.05, 84)
    return c

def sc_parts(t):
    c = bg(t, 'IMG_3244.jpg', 0.25)
    cx = 520 if HZ else 540
    text_at(c, t, 'Este tutorial tiene', 'wb', Y(420, 380), T_(52), P1, 70, x=cx)
    text_at(c, t, 'dos partes', 'big', Y(580, 540), T_(55), P1, 150, x=cx)
    active = 0 if t < T_(57) else (1 if t < T_(65) else 2)
    arr = ui('u8', 'chapter_list', active)
    p = prog(t, T_(56), T_(56) + 0.5)
    q = card(c, arr, ((1330, 560 + 400 * (1 - e_out5(p))) if HZ else (540, 1060 + 500 * (1 - e_out5(p)))) + (820 if HZ else 960, 6, 6 * math.sin(t - 19), 0, .5, .5),
             op=clamp(p * 4))
    if t >= T_(71):
        pop_item(c, t, T_(71), pill('Ve directo a la parte que necesites', '⏱️', 30 if HZ else 38, 'lime'), (520 if HZ else 540), Y(1500, 720), float_amp=3)
    return c

def sc_chapter(part):
    if part == 1: t0, clip, l1, l2, i1, i2, t1 = P1, 'path', 'Registra', 'tu cabaña', 80, 81, T_(83)
    else: t0, clip, l1, l2, i1, i2, t1 = P2, 'trout', 'Registra tu', 'negocio turístico', 295, 297, T_(299)
    def f(t):
        c = grade(footage(t, clip, t0, 0.0, 1.04, 1.14, t1 - t0), top=0.4, bot=0.4, all_=0.25)
        p = prog(t, t0 + 0.02, t0 + 0.35)
        paste(c, badge(f'PARTE {part}', 40 if not HZ else 34), W / 2, Y(720, 340), 0.6 + 0.4 * e_back(p, 2.2), 0, clamp(p * 4))
        text_at(c, t, l1, 'wb', Y(880, 480), T_(i1), t1 + 1, 84)
        text_at(c, t, l2, 'big', Y(1040, 610), T_(i2), t1 + 1, 140)
        return c
    return f

# ================================================================== PART 1 (cabin)
def s1(t):
    c = bg(t, 'verde_ext.jpg', 0.22)
    t_in = T_(83); t_click = T_(97) + 0.05
    url_n = int(round(16 * prog(t, T_(87) - 0.1, T_(88) + 0.45)))
    arr = ui('u5', 'browser_home', url_n, T_(93) <= t, t_click <= t < t_click + 0.16)
    keys = [(t_in, 500, 320, 1.0), (T_(86), 500, 320, 1.0), (T_(87), 330, 26, 1.7), (T_(88) + 0.5, 330, 26, 1.7),
            (T_(90), 500, 320, 1.0), (T_(93), 847, 86, 1.9), (P1 + 7.5, 847, 86, 1.9)]
    q = show_card(c, t, arr, keys, t_in, vz=1.3)
    cursor_to(c, t, T_(93) - 0.2, t_click - 0.1, CUR_START, card_pt(q, arr, 847, 86), t_click, T_(98))
    header(c, t, 1, 1, 5, t_in, T_(98), 'Entra y', 'regístrate')
    checklist(c, t, [(T_(85), T_(88) + 0.5, '🌐', 'Entra a cabanypanama.com'), (T_(94), t_click + 0.1, '👤', 'Clic en «Registrarse»')], T_(98))
    return c

F2 = [(T_(107), T_(107) + 0.55), (T_(110), T_(110) + 0.65), (T_(113), T_(113) + 0.5), (T_(117), T_(117) + 0.6)]
def s2(t):
    c = bg(t, 'verde_habitacion.jpg', 0.22)
    t_in = T_(98)
    typed = tuple(int(round(len(ui5.FORM_FIELDS[k][2]) * prog(t, a, b))) for k, (a, b) in enumerate(F2))
    active = next((k for k, (a, b) in enumerate(F2) if a - 0.15 <= t < b + 0.05), -1)
    if T_(100) <= t < F2[0][0] - 0.15: active = 0
    t_btn = T_(128) + 0.05
    arr = ui('u5', 'form_card', typed, active, t_btn <= t < t_btn + 0.15, t >= t_btn + 0.15)
    fy = [130 + 41 + k * 102 for k in range(4)]
    keys = [(t_in, 230, 320, 1.0), (T_(104), 230, 320, 1.0)] + [(a - 0.2, 230, fy[k], 1.4) for k, (a, b) in enumerate(F2)] + \
           [(T_(118), 230, fy[3], 1.4), (T_(119), 230, 330, 1.02), (T_(124), 230, 330, 1.02), (T_(128) - 0.2, 230, 563, 1.45)]
    q = show_card(c, t, arr, keys, t_in, vz=1.05)
    bx, by = card_pt(q, arr, 230, 563)
    cursor_to(c, t, T_(124), t_btn - 0.08, CUR_START, (bx, by), t_btn, T_(130))
    if t >= t_btn + 0.15: confetti(c, t, t_btn + 0.15, bx, by, 30, 5)
    header(c, t, 1, 2, 5, t_in, T_(130), 'Completa el', 'registro')
    checklist(c, t, [(T_(107), F2[0][1], '👤', 'Nombre completo'), (T_(110), F2[1][1], '✉️', 'Correo electrónico'), (T_(113), F2[2][1], '📞', 'Teléfono'),
                     (T_(117), F2[3][1], '🔒', 'Contraseña segura'), (T_(128) - 0.3, t_btn + 0.1, '✅', 'Clic en «Crear cuenta»')], T_(130))
    return c

# step 3 timing (host panel)
S3_CLICK = T_(140) + 0.02
S3_FORM = S3_CLICK + 0.25
TY_NAME = (T_(149), T_(150) + 0.45); TY_LOC = (T_(152), T_(152) + 0.5); TY_DESC = (T_(156) - 0.15, T_(157) + 0.4)
TY_PRICE = (T_(165), T_(165) + 0.45)
SERV_T = [T_(174) + 0.05, T_(176) + 0.05, T_(178) + 0.05, T_(180) + 0.05]
PHOTO_T = [T_(182) + 0.05 + 0.25 * k for k in range(4)]
SCROLL_T = (T_(188), T_(190) + 0.1)
AV_T = (T_(192) + 0.1, T_(195) + 0.35)
PUB_T = T_(196) - 0.3
def s3(t):
    c = bg(t, 'verde_comedor.jpg', 0.22)
    t_in = T_(130)
    if t < S3_FORM:
        arr = ui('u8', 'host_panel', 0, t >= T_(137), S3_CLICK <= t < S3_CLICK + 0.16)
    else:
        n = lambda a, b, L: int(round(L * prog(t, a, b)))
        dl = sum(len(s) for s in ui8.DESC)
        focus = ''
        for sec, a, b in [('name', TY_NAME[0] - 0.2, TY_NAME[1] + 0.1), ('loc', TY_LOC[0] - 0.1, TY_LOC[1] + 0.15), ('desc', TY_DESC[0] - 0.1, TY_DESC[1] + 0.15),
                          ('cap', T_(160) - 0.1, T_(162) + 0.2), ('price', TY_PRICE[0] - 0.15, TY_PRICE[1] + 0.2), ('serv', T_(170) - 0.1, SERV_T[3] + 0.4),
                          ('photos', T_(181) - 0.1, PHOTO_T[3] + 0.4), ('avail', AV_T[0] - 0.3, PUB_T - 0.3)]:
            if a <= t < b: focus = sec
        scroll = int(round(300 * e_io(prog(t, *SCROLL_T)) / 4)) * 4
        arr = ui('u8', 'host_panel', 1, False, False, n(*TY_NAME, len(ui8.NAME)), n(*TY_LOC, len(ui8.LOC)), n(*TY_DESC, dl),
                 t >= T_(160) + 0.25, n(*TY_PRICE, len(ui8.PRICE)), sum(t >= x for x in SERV_T), sum(t >= x for x in PHOTO_T),
                 int(round(len(ui8.AV_DAYS) * prog(t, *AV_T))), focus, scroll, PUB_T <= t < PUB_T + 0.16)
    hb = ui8.home_btn_pt()
    sp = lambda sec, sc: ui8.sec_pt(sec, sc)
    pub = (1021, ui8.TOP + 903 - 300)
    keys = [(t_in, 600, 380, 1.0), (T_(136), 600, 380, 1.0), (T_(138), hb[0], hb[1], 1.7), (S3_FORM - 0.05, hb[0], hb[1], 1.7, e_io),
            (S3_FORM + 0.35, 600, 380, 1.0), (TY_NAME[0] - 0.35, *sp('name', 0), 1.75), (TY_LOC[0] - 0.25, ui8.SB + 700, ui8.TOP + 66, 1.75),
            (TY_DESC[0] - 0.3, *sp('desc', 0), 1.5), (T_(160) - 0.3, *sp('cap', 0), 1.75), (TY_PRICE[0] - 0.3, ui8.SB + 700, ui8.TOP + 278, 1.75),
            (T_(170) - 0.3, *sp('serv', 0), 1.45), (SERV_T[3] + 0.3, *sp('serv', 0), 1.45), (T_(181) - 0.2, *sp('photos', 0), 1.45),
            (SCROLL_T[0], *sp('photos', 0), 1.45), (SCROLL_T[1], *sp('avail', 300), 1.5), (PUB_T - 0.45, *pub, 1.6)]
    q = show_card(c, t, arr, keys, t_in, vz=1.55, wob=0.7)
    if t < S3_FORM:
        cursor_to(c, t, T_(137) - 0.2, S3_CLICK - 0.1, CUR_START, card_pt(q, arr, *hb), S3_CLICK, S3_FORM)
    else:
        cursor_to(c, t, PUB_T - 0.7, PUB_T - 0.08, CUR_START, card_pt(q, arr, *pub), PUB_T, T_(196))
    header(c, t, 1, 3, 5, t_in, T_(196), 'Publica', 'tu cabaña')
    checklist(c, t, [(T_(137), S3_CLICK + 0.1, '➕', 'Clic en «Publicar propiedad»'), (T_(150), TY_DESC[1], '📝', 'Nombre, ubicación y descripción'),
                     (T_(160), TY_PRICE[1], '👥', 'Capacidad y precio por noche'), (T_(170), SERV_T[3], '✅', 'Servicios que ofreces'),
                     (T_(181), PHOTO_T[3], '📸', 'Fotografías claras'), (T_(189), AV_T[1], '📅', 'Días disponibles')], T_(196))
    return c

def s4(t):
    c = bg(t, 'verde_vista.jpg', 0.22)
    t_in = T_(196)
    oks = [T_(205), T_(207), T_(209), T_(209) + 0.3]
    t_send = T_(214) + 0.1
    arr = ui('u5', 'review_card', sum(t >= x for x in oks), t_send <= t < t_send + 0.15, t >= t_send + 0.15)
    keys = [(t_in, 240, 360, 1.0), (T_(203), 240, 330, 1.2), (T_(210), 240, 562, 1.5)]
    q = show_card(c, t, arr, keys, t_in, vz=1.05)
    bx, by = card_pt(q, arr, 240, 562)
    cursor_to(c, t, T_(211) - 0.2, t_send - 0.08, CUR_START, (bx, by), t_send, T_(217))
    plane(c, t, t_send + 0.15, bx, by)
    header(c, t, 1, 4, 5, t_in, T_(217), 'Revisa y', 'envía')
    checklist(c, t, [(T_(203), oks[3], '🔎', 'Verifica que todo esté correcto'), (T_(211), t_send + 0.1, '📨', 'Clic en «Enviar para verificación»')], T_(217))
    return c

def s5(t):
    c = bg(t, 'IMG_3244.jpg', 0.22)
    t_in = T_(217); t_ok = T_(234); t_grid = T_(240) - 0.1
    if t < t_grid:
        if t < t_ok: arr = ui('u5', 'status_card', 0, round(((t * 1.4) % 1) * 12) / 12)
        else: arr = ui('u5', 'status_card', 1, 0)
        q = show_card(c, t, arr, [(t_in, 230, 210, 1.0)], t_in, wob=1.0)
        if t >= t_ok: confetti(c, t, t_ok, ZONE[0], ZONE[1] - 100, 50, 7)
    else:
        show = t >= T_(242) + 0.15
        arr = ui('u5', 'listing_grid', show)
        q = show_card(c, t, arr, [(t_grid, 250, 320, 1.0), (T_(242), 250, 320, 1.0), (T_(242) + 0.5, 135, 420, 1.35)], t_grid)
        if show:
            x, y = card_pt(q, arr, 135, 476); ripple(c, t, T_(242) + 0.15, x, y)
        if t >= T_(246):
            p = prog(t, T_(246), T_(246) + 0.4)
            nx, ny = (ZONE[0], 150) if HZ else (540, 700)
            paste(c, notif_arr('¡Nueva reserva!', 'Cabaña Brisas del Volcán · 2 noches'), nx, ny + 50 * (1 - e_back(p, 1.6)),
                  (0.8 if HZ else 1.0) * (0.7 + 0.3 * e_back(p, 2)), 0, clamp(p * 4))
    header(c, t, 1, 5, 5, t_in, T_(250), 'Espera la', 'verificación')
    checklist(c, t, [(T_(222), T_(227), '🔍', 'El equipo revisa tu información'), (T_(228), t_ok + 0.1, '🔔', 'Te notificamos la aprobación'),
                     (T_(240), T_(242) + 0.2, '🏡', 'Tu cabaña aparece en la plataforma'), (T_(246), T_(248), '📅', 'Lista para recibir reservas')], T_(250))
    return c

def s_pay(t):
    c = bg(t, 'verde_atardecer.jpg', 0.22)
    t_in = T_(250); tb = T_(262) - 0.1; tt = T_(271) - 0.1
    if t < tb:
        arr = ui('u5', 'booking_card', int(t >= T_(256)))
        q = show_card(c, t, arr, [(t_in, 230, 125, 1.0)], t_in)
    elif t < tt:
        n_mon = int(round(5 * prog(t, T_(268), T_(270) + 0.3)))
        arr = ui('u5', 'calendar_card', n_mon)
        q = show_card(c, t, arr, [(tb, 240, 230, 1.0)], tb)
    else:
        nodes = sum(t >= x for x in (T_(271) + 0.1, T_(277), T_(280), T_(292) - 0.1))
        pq = int(round(60 * prog(t, T_(271) + 0.1, T_(292))))
        arr = ui('u5', 'timeline_card', pq, nodes)
        q = show_card(c, t, arr, [(tt, 250, 180, 1.0)], tt)
    header(c, t, 1, 6, 5, t_in, P2, '¿Cómo recibes', 'tus pagos?', tag='PAGOS')
    checklist(c, t, [(T_(255), T_(258), '💳', 'Cabany gestiona el cobro'), (T_(262), T_(270) + 0.3, '📅', 'Cortes de pago: todos los lunes'),
                     (T_(271), T_(280), '⏳', 'Hasta 4 días en hacerse efectivas'), (T_(283), T_(292), '✅', 'Pago con fondos disponibles')], P2)
    return c

# ================================================================== PART 2 (tourism business)
B1_CLICK = T_(308) + 0.1
B1_ACC = B1_CLICK + 0.3
ACC_W = [(T_(310), T_(311), 13), (T_(311), T_(313), 22), (T_(313), T_(314) + 0.05, 9), (T_(314) + 0.05, T_(315) + 0.2, 10)]
def b1(t):
    c = bg(t, 'IMG_3047.jpg', 0.22)
    t_in = T_(299)
    if t < B1_ACC:
        url_n = int(round(16 * prog(t, T_(303) - 0.1, T_(304) + 0.4)))
        arr = ui('u6', 'browser_home', url_n, t >= T_(306) - 0.2, B1_CLICK <= t < B1_CLICK + 0.16)
        keys = [(t_in, 500, 320, 1.0), (T_(302), 500, 320, 1.0), (T_(303), 330, 26, 1.7), (T_(304) + 0.4, 330, 26, 1.7),
                (T_(305), 500, 320, 1.0), (T_(306) + 0.1, 796, 86, 1.9)]
        q = show_card(c, t, arr, keys, t_in, vz=1.3)
        cursor_to(c, t, T_(306) - 0.2, B1_CLICK - 0.08, CUR_START, card_pt(q, arr, 796, 86), B1_CLICK, B1_ACC)
    else:
        typed = tuple(int(round(n * prog(t, a, b))) for a, b, n in ACC_W)
        active = next((k for k, (a, b, n) in enumerate(ACC_W) if a - 0.05 <= t < b + 0.02), -1)
        t_btn = T_(315) + 0.25
        arr = ui('u6', 'account_card', typed, active, t_btn <= t < t_btn + 0.14, t >= t_btn + 0.14)
        q = show_card(c, t, arr, [(B1_ACC, 230, 330, 1.0), (B1_ACC + 0.5, 230, 330, 1.08)], B1_ACC)
        bx, by = card_pt(q, arr, 230, 563)
        cursor_to(c, t, t_btn - 0.5, t_btn - 0.06, CUR_START, (bx, by), t_btn, T_(316) + 0.4)
    header(c, t, 2, 1, 6, t_in, T_(316), 'Entra y crea', 'tu cuenta')
    checklist(c, t, [(T_(301), T_(304) + 0.4, '🌐', 'Entra a cabanypanama.com'), (T_(306), B1_CLICK + 0.1, '🧭', 'Clic en «Ofrecer mis servicios»'),
                     (T_(310), T_(315) + 0.3, '👤', 'Crea tu cuenta con tus datos')], T_(316))
    return c

TIPO_HL = [(0, T_(323), T_(325)), (1, T_(325), T_(326)), (2, T_(326), T_(328)), (3, T_(328), T_(329))]
TIPO_CK = [T_(334) + 0.05, T_(335) + 0.1, T_(337) + 0.15]
def b2(t):
    c = bg(t, 'IMG_3135.jpg', 0.22)
    t_in = T_(316)
    hl = next((k for k, a, b in TIPO_HL if a <= t < b), -1)
    checked = (False, t >= TIPO_CK[0], t >= TIPO_CK[1], t >= TIPO_CK[2])
    t_btn = T_(343) + 0.05
    arr = ui('u6', 'tipo_card', checked, t_btn <= t < t_btn + 0.15, hl)
    yk = lambda k: 276 + k * 98 + 42
    keys = [(t_in, 260, 380, 1.0), (T_(322), 260, 380, 1.0)] + [(a - 0.15, 260, yk(k), 1.3) for k, a, b in TIPO_HL] + \
           [(T_(330), 260, 430, 1.1), (T_(338), 260, 430, 1.1), (T_(340), 408, 711, 1.55)]
    q = show_card(c, t, arr, keys, t_in, vz=1.05)
    for k, tk in zip((1, 2, 3), TIPO_CK):
        x, y = card_pt(q, arr, 53, yk(k)); ripple(c, t, tk, x, y)
    cursor_to(c, t, T_(340) - 0.2, t_btn - 0.08, CUR_START, card_pt(q, arr, 408, 711), t_btn, T_(344))
    header(c, t, 2, 2, 6, t_in, T_(344), 'Selecciona tu', 'tipo de negocio')
    checklist(c, t, [(T_(320), T_(329), '🏷️', 'Agencia, operador, guía o transporte'), (T_(333), TIPO_CK[2], '✅', 'Puedes marcar más de una'),
                     (T_(340), t_btn + 0.1, '➡️', 'Clic en «Continuar»')], T_(344))
    return c

DW = [(T_(353), 0.55, 19), (T_(355), 1.0, 40), (T_(360), 0.55, 17), (T_(366), 0.45, 14), (T_(367), 0.4, 20), (T_(369), 0.3, 14)]
EXTRAS = [(T_(372), '🖼️'), (T_(374), '📷'), (T_(381), '💲'), (T_(383), '🕘'), (T_(388), '📅')]
def b3(t):
    c = bg(t, 'IMG_3414.jpg', 0.22)
    t_in = T_(344)
    typed = tuple(int(round(n * prog(t, a, a + d))) for a, d, n in DW)
    focus = next((k for k, (a, d, n) in enumerate(DW) if a - 0.1 <= t < a + d + 0.15), -1)
    t_btn = T_(389) - 0.3
    arr = ui('u6', 'datos_card', typed, focus, t_btn <= t < t_btn + 0.15)
    keys = [(t_in, 260, 420, 1.0), (T_(351), 260, 420, 1.0)] + [(a - 0.2, 260, ui6.datos_y(k), 1.35) for k, (a, d, n) in enumerate(DW)] + \
           [(T_(370), 260, 430, 1.0), (T_(387), 260, 430, 1.0), (t_btn - 0.3, 408, 809, 1.4)]
    q = show_card(c, t, arr, keys, t_in, vz=1.05)
    cursor_to(c, t, t_btn - 0.6, t_btn - 0.08, CUR_START, card_pt(q, arr, 408, 809), t_btn, T_(389) + 0.3)
    for k, (te, emo) in enumerate(EXTRAS):
        if HZ: x, y = (1880 - 110, 220 + k * 150)
        else: x, y = (90 if k % 2 == 0 else 990, 760 + k * 170)
        pop_item(c, t, te, icon_disc(emo, 120), x, y, t1=T_(389) + 0.2)
    header(c, t, 2, 3, 6, t_in, T_(389), 'Completa los', 'datos')
    checklist(c, t, [(T_(352), DW[1][0] + DW[1][1], '🏪', 'Nombre y descripción'), (T_(359), DW[2][0] + DW[2][1], '📍', 'Ubicación'),
                     (T_(362), DW[5][0] + DW[5][1], '📞', 'Teléfono, correo y WhatsApp'), (T_(370), T_(377), '🖼️', 'Logo y fotos de tu negocio'),
                     (T_(379), T_(385), '💲', 'Tarifas y horario de atención'), (T_(387), T_(388) + 0.4, '📅', 'Disponibilidad')], T_(389))
    return c

UP = [(T_(396) - 0.05, 0.55), (T_(398), 0.6), (T_(404) - 0.05, 0.5)]
def b4(t):
    c = bg(t, 'IMG_3421.jpg', 0.22)
    t_in = T_(389)
    progress = tuple(int(round(20 * prog(t, a, a + d))) for a, d in UP)
    t_btn = T_(411) - 0.3
    arr = ui('u6', 'cred_card', progress, t_btn <= t < t_btn + 0.15)
    yk = lambda k: 274 + k * 118 + 52
    keys = [(t_in, 260, 350, 1.0), (T_(393), 260, 350, 1.0)] + [(a - 0.2, 260, yk(k), 1.3) for k, (a, d) in enumerate(UP)] + \
           [(T_(406), 260, 380, 1.05), (t_btn - 0.4, 408, 649, 1.4)]
    q = show_card(c, t, arr, keys, t_in, vz=1.05)
    for k, (a, d) in enumerate(UP):
        x, y = card_pt(q, arr, 450, yk(k)); ripple(c, t, a + d, x, y)
    cursor_to(c, t, t_btn - 0.6, t_btn - 0.08, CUR_START, card_pt(q, arr, 408, 649), t_btn, T_(411) + 0.2)
    header(c, t, 2, 4, 6, t_in, T_(411), 'Sube tus', 'documentos')
    checklist(c, t, [(UP[0][0], sum(UP[0]), '📄', 'RUC'), (UP[1][0], sum(UP[1]), '🪪', 'Licencia de la ATP'), (UP[2][0], sum(UP[2]), '🛡️', 'Seguro vigente')], T_(411))
    return c

B5_SEND = T_(425) + 0.15
B5_STATUS = T_(427) - 0.15
B5_OK = T_(444)
def b5(t):
    c = bg(t, 'IMG_3431.jpg', 0.22)
    t_in = T_(411)
    if t < B5_STATUS:
        oks = [T_(416) + 0.1 + 0.22 * k for k in range(4)]
        arr = ui('u6', 'rev_card', sum(t >= x for x in oks), B5_SEND <= t < B5_SEND + 0.15, t >= B5_SEND + 0.15)
        q = show_card(c, t, arr, [(t_in, 260, 380, 1.0), (T_(416), 260, 400, 1.15), (T_(421), 260, 694, 1.5)], t_in, vz=1.05)
        bx, by = card_pt(q, arr, 260, 694)
        cursor_to(c, t, B5_SEND - 0.6, B5_SEND - 0.08, CUR_START, (bx, by), B5_SEND, B5_STATUS)
        plane(c, t, B5_SEND + 0.15, bx, by)
    else:
        if t < B5_OK: arr = ui('u6', 'status6', 0, round(((t * 1.2) % 1) * 12) / 12)
        else: arr = ui('u6', 'status6', 1, 0)
        show_card(c, t, arr, [(B5_STATUS, 235, 215, 1.0)], B5_STATUS)
        if t >= B5_OK: confetti(c, t, B5_OK, ZONE[0], ZONE[1] - 100, 50, 7)
    header(c, t, 2, 5, 6, t_in, T_(447), 'Envía tu', 'solicitud')
    checklist(c, t, [(T_(416), T_(416) + 0.8, '🔎', 'Revisa que todo esté correcto'), (T_(422), B5_SEND + 0.1, '📨', 'Clic en «Enviar solicitud»'),
                     (T_(427), T_(436), '🔍', 'Revisión y verificación'), (T_(439), B5_OK + 0.1, '🔔', 'Te avisamos cuando se apruebe')], T_(447))
    return c

NOTI6 = [('¡Nueva reserva!', 'Tour Volcán Barú · 4 personas'), ('¡Nueva reserva!', 'Traslado aeropuerto · 6 personas'), ('¡Nueva reserva!', 'Sendero Los Quetzales · 2 personas')]
B6_DASH = T_(461) - 0.1
def b6(t):
    c = bg(t, 'IMG_3058.jpg', 0.22)
    t_in = T_(447)
    if t < B6_DASH:
        arr = ui('u6', 'status6', 1, 0)
        show_card(c, t, arr, [(t_in, 235, 215, 0.9)], t_in)
        for k, (a, b) in enumerate(NOTI6):
            tk = T_(455) + k * 0.45
            if t < tk: continue
            p = prog(t, tk, tk + 0.35)
            x, y = (ZONE[0], 300 + k * 170) if HZ else (540, 760 + k * 200)
            paste(c, notif_arr(a, b), x, y + 40 * (1 - e_back(p, 1.6)), (0.85 if HZ else 1.0) * (0.7 + 0.3 * e_back(p, 2)), 0, clamp(p * 4))
    else:
        k = int(round(24 * prog(t, B6_DASH, B6_DASH + 2.2)))
        arr = ui('u6', 'dash_card', k)
        keys = [(B6_DASH, 270, 410, 1.0), (T_(469), 270, 410, 1.0), (T_(471) - 0.1, 270, 200, 1.35), (T_(477), 270, 460, 1.25),
                (T_(481), 270, 650, 1.25), (T_(485), 270, 410, 1.0)]
        show_card(c, t, arr, keys, B6_DASH, vz=1.05)
    header(c, t, 2, 6, 6, t_in, P_END, '¡Comienza', 'a crecer!')
    checklist(c, t, [(T_(455), T_(457), '🚀', 'Tus servicios aparecen en Cabany'), (T_(463), T_(467), '💻', 'Tu panel de administración'),
                     (T_(470), T_(473) + 0.3, '📅', 'Reservas y disponibilidad'), (T_(474), T_(478) + 0.3, '👥', 'Servicios y clientes'),
                     (T_(480), T_(484), '💰', 'Pagos y cortes'), (T_(485), T_(489), '✨', 'Todo desde un solo lugar')], P_END)
    return c

# ================================================================== CLOSE
def sc_close(t):
    f = footage(t, 'aerial2', P_END, 0.0, 1.03, 1.15, 5.0)
    k = e_io(prog(t, T_(494) - 0.3, T_(494) + 0.3))          # once the closing lines start, push the footage back
    if k > 0: f = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2)), (0, 0), 1 + 5 * k), (W, H))
    c = grade(f, top=0.35, bot=0.35, all_=0.2 + 0.32 * k)
    text_at(c, t, 'Y eso es todo', 'wb', Y(820, 460), T_(490), T_(494) - 0.05, 84)
    text_at(c, t, 'Tú pones la experiencia', 'wb', Y(760, 400), T_(494), T_(505) - 0.05, 72)
    text_at(c, t, 'nosotros te ayudamos', 'w', Y(870, 490), T_(498), T_(505) - 0.05, 62)
    text_at(c, t, 'a conseguir clientes', 'big', Y(1020, 610), T_(502), T_(505) - 0.05, 120)
    return c

def sc_cta(t):
    c = bg(t, 'verde_ext.jpg', 0.3)
    cx = 520 if HZ else 540
    text_at(c, t, 'Regístrate', 'big', Y(430, 470), T_(505), T_(510), 150, x=cx)
    text_at(c, t, 'hoy mismo', 'wb', Y(550, 580), T_(506), T_(510), 76, x=cx)
    n = int(round(16 * prog(t, T_(508) - 0.1, T_(509) + 0.3)))
    arr = ui('u5', 'browser_home', n, False, False)
    p = prog(t, T_(505), T_(505) + 0.45)
    if HZ: cam = (1330, 560 + 400 * (1 - e_out5(p)), 960, 8, -8 + 6 * math.sin(t - 162), 0, .5, .5)
    else: cam = (540, 1180 + 500 * (1 - e_out5(p)), 980, 8, -8 + 6 * math.sin(t - 162), 0, .5, .5)
    card(c, arr, cam, op=clamp(p * 4))
    return c

def sc_end(t):
    f = footage(t, 'bridge', T_(510), 0.0, 1.04, 1.12, 4.0)
    bl = 2 + 14 * e_out(prog(t, T_(510), T_(510) + 0.6))
    f = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2)), (0, 0), bl / 2), (W, H))
    c = grade(f, top=0.3, bot=0.3, all_=0.5)
    p = prog(t, T_(510) - 0.05, T_(510) + 0.35)
    paste(c, logo_arr('white', 640 if not HZ else 520), W / 2, Y(760, 330), 0.6 + 0.4 * e_back(p, 1.8), 0, clamp(p * 3))
    text_at(c, t, 'Descubre.', 'wb', Y(990, 540), T_(511), DUR + 1, 76)
    text_at(c, t, 'Reserva.', 'wb', Y(1090, 620), T_(512), DUR + 1, 76)
    text_at(c, t, 'Y vive Panamá.', 'g', Y(1210, 720), T_(513), DUR + 1, 96)
    if t >= T_(515) + 0.2: pop_item(c, t, T_(515) + 0.2, pill('cabanypanama.com', '🌐', 44 if not HZ else 34, 'lime'), W / 2, Y(1400, 850), float_amp=3)
    return c

# ================================================================== timeline
SCENES = [(0.0, sc_open)] + [(TYPES[k][0], sc_type(k)) for k in range(len(TYPES))] + \
         [(T_(22), sc_explain), (T_(44), sc_free), (T_(52), sc_parts), (P1, sc_chapter(1)),
          (T_(83), s1), (T_(98), s2), (T_(130), s3), (T_(196), s4), (T_(217), s5), (T_(250), s_pay),
          (P2, sc_chapter(2)), (T_(299), b1), (T_(316), b2), (T_(344), b3), (T_(389), b4), (T_(411), b5), (T_(447), b6),
          (P_END, sc_close), (T_(505), sc_cta), (T_(510), sc_end)]
CUTS = [s[0] for s in SCENES[1:]]
SOFT = [S3_FORM, B1_ACC, B5_STATUS, B6_DASH, T_(240) - 0.1, T_(262) - 0.1, T_(271) - 0.1]

def scene(t):
    fn = SCENES[0][1]
    for t0, f in SCENES:
        if t >= t0: fn = f
    return fn(t)

def frame(t):
    c = None
    for k, tc in enumerate(CUTS):
        if abs(t - tc) < 0.12:
            kind = k % 3
            if kind == 1:
                p = prog(t, tc - 0.12, tc + 0.12); kk = e_io(p)
                A = scene(min(t, tc - 1e-3)); B = scene(max(t, tc))
                A = shift_img(A, -W * kk, 0); B = shift_img(B, W * (1 - kk), 0)
                cut = int(W * (1 - kk)); c = A.copy(); c[:, cut:] = B[:, cut:]
                c = motion_blur(c, 120 * math.sin(math.pi * p), 0)
            elif kind == 0:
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
                kk = 1 - abs(t - tc) / 0.08; c = np.clip(c + 0.3 * kk, 0, 1)
    if t < T_(510) - 0.2:
        wx, wy = (W - 130, 64) if HZ else (950, 76)
        lum = float(c[wy - 36:wy + 39, wx - 80:wx + 80].mean())
        kq = clamp((lum - 0.55) / 0.15)
        if kq < 1: paste(c, logo_arr('white', 150), wx, wy, 1.0, 0, 0.55 * (1 - kq))
        if kq > 0: paste(c, logo_arr('green', 150), wx, wy, 1.0, 0, 0.6 * kq)
    progress_bar(c, t)
    if t > DUR - 0.4: c = c * clamp((DUR - t) / 0.4)
    return np.clip(c, 0, 1)

def save(c, path, q=94):
    cv2.imwrite(path, cv2.cvtColor((c * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])

def render_worker(k, n, out):
    os.makedirs(out, exist_ok=True)
    for i in range(k, int(DUR * FPS), n):
        p = f'{out}/{i:05d}.jpg'
        if not os.path.exists(p): save(frame(i / FPS), p, 94)

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/test_{F}', exist_ok=True)
    for a in sys.argv[1:]:
        t = float(a); save(frame(t), f'{ROOT}/test_{F}/t_{t:06.2f}.jpg')

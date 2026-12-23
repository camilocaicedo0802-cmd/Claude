"""Engine for the Cabany tour reels: footage with grades + transitions, kinetic type, depth text, tracked labels, HUDs."""
import os, json, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import fx3
from fx3 import get, put, pop_state, pfont, STY
cv2.setNumThreads(1)
LIMEf = np.array(LIME_B, np.float32) / 255
STY.update({'xl': dict(weight=900, size=230, track=-0.03, shadow=0.45), 'xlg': dict(weight=900, size=230, fill='green', track=-0.03, glow=0.3),
            'xi': dict(weight=900, italic=True, size=200, track=-0.02), 'xig': dict(weight=900, italic=True, size=200, fill='green', track=-0.02, glow=0.3),
            'bigl': dict(weight=800, size=150, fill='lime', track=-0.02, glow=0.55, shadow=.8), 'xll': dict(weight=900, size=230, fill='lime', track=-0.03, glow=0.5, shadow=.8),
            'l': dict(weight=400, size=64), 'li': dict(weight=600, italic=True, size=64)})
CL = f'{ROOT}/clips'
RIDGE = np.load(f'{ROOT}/work/ridge.npy')
FPSC = {'tube': 60}
NCL = {d: len(os.listdir(f'{CL}/{d}')) for d in os.listdir(CL)}

@functools.lru_cache(maxsize=14)
def raw(name, i):
    p = f'{ROOT}/site/img/{name[4:]}.jpg' if name.startswith('img:') else f'{CL}/{name}/{i + 1:04d}.jpg'
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)

# ------------------------------------------------------------------ grades
def sat(c, s):
    l = (c @ np.array([.299, .587, .114], np.float32))[..., None]
    return l + (c - l) * s
def grade(c, g):
    if g == 'drone': pass   # graded in drone_grade (sky and land separately)
    elif g == 'car':
        c = (c - .22) * 1.75 + .34; c = sat(c, 1.9); c = c * np.array([1.14, 1.02, .84], np.float32)
    elif g == 'vivid': c = sat((c - .5) * 1.10 + .52, 1.16)
    elif g == 'gold': c = sat((c - .45) * 1.12 + .50, 1.22) * np.array([1.07, 1.0, .92], np.float32)
    elif g == 'sea': c = sat((c - .4) * 1.18 + .50, 1.3) * np.array([1.05, 1.0, .98], np.float32)
    elif g == 'night': c = np.clip(c, 0, 1) ** .72 * 1.12 * np.array([.90, 1.0, 1.16], np.float32)
    elif g == 'fognight': c = ((c - .5) * 1.25 + .30) * np.array([.72, .88, 1.12], np.float32)
    elif g == 'river': c = sat((c - .42) * 1.18 + .44, 1.35) * np.array([.97, 1.02, 1.05], np.float32)
    elif g == 'lush': c = sat((c - .45) * 1.05 + .49, .98) * np.array([1.0, 1.0, 1.0], np.float32)
    elif g == 'cold': c = sat((c - .5) * 1.12 + .48, .8) * np.array([.92, 1.0, 1.12], np.float32)
    return np.clip(c, 0, 1)

def drone_grade(im, idx):
    r = np.interp(np.arange(W), np.arange(270) * 4 + 2, RIDGE[min(idx, len(RIDGE) - 1)]).astype(np.float32); y = np.arange(H, dtype=np.float32)[:, None]
    m = np.clip((r[None] - y) / 5 + .5, 0, 1)[..., None]; yy = np.clip(y / 620, 0, 1)[..., None]
    sky = sat((im - .55) * 1.35 + .50, 2.0) * (np.array([.62, .78, 1.0], np.float32) * (1 - yy) + np.array([1.08, .92, .90], np.float32) * yy)
    land = (im - .24) * 1.55 + .30; land = sat(land, 1.65) * np.array([1.10, 1.0, .88], np.float32); land = np.where(land > .75, .75 + (land - .75) * .45, land)
    return (np.clip(sky, 0, 1) * m + np.clip(land, 0, 1) * (1 - m)).astype(np.float32)
def lerp(a, p): return a[0] + (a[1] - a[0]) * p if isinstance(a, (tuple, list)) else a

def shot(t, t0, t1, s, want_M=False):
    p = clamp((t - t0) / max(.01, t1 - t0)); pe = s.get('e', lin)(p)
    n = s['n']; tl = t - t0
    if n.startswith('img:'): im = raw(n, 0).astype(np.float32) / 255; idx = 0
    else:
        v = s.get('v', 1.0); lt = v(tl) if callable(v) else s.get('a', 0) + tl * v
        fi = min(max(lt * FPSC.get(n, 30), 0), NCL[n] - 1); i0 = int(fi); fr = fi - i0; idx = i0
        slow = (not callable(v)) and abs(v) < .72
        if slow and i0 + 1 < NCL[n]: im = cv2.addWeighted(raw(n, i0), 1 - fr, raw(n, i0 + 1), fr, 0).astype(np.float32) / 255
        else: idx = min(int(round(fi)), NCL[n] - 1); im = raw(n, idx).astype(np.float32) / 255
    if n == 'drone': im = drone_grade(im, idx)
    h, w = im.shape[:2]; base = max(W / w, H / h); z = base * lerp(s.get('z', (1.04, 1.12)), pe)
    z *= 1 + s.get('punch', 0) * math.exp(-9 * tl)
    vw, vh = W / z, H / z
    cx = min(max(lerp(s.get('x', .5), pe) * w, vw / 2), w - vw / 2); cy = min(max(lerp(s.get('y', .5), pe) * h, vh / 2), h - vh / 2)
    a = math.radians(lerp(s.get('rot', 0), pe)); ca, sa = math.cos(a) * z, math.sin(a) * z
    Mx = np.array([[ca, -sa, W / 2 - ca * cx + sa * cy], [sa, ca, H / 2 - sa * cx - ca * cy + s.get('oy', 0)]], np.float32)
    c = cv2.warpAffine(im, Mx, (W, H), flags=cv2.INTER_CUBIC if z > 1.25 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if s.get('flip'): c = c[:, ::-1].copy()
    c = grade(c, s.get('g', 'vivid'))
    d = s.get('d')
    if d:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        c *= 1 - d[0] * np.clip(1 - y / .5, 0, 1) ** 1.3 - d[1] * np.clip((y - .5) / .5, 0, 1) ** 1.3
    if s.get('dim'): c *= 1 - s['dim']
    return (c, Mx, idx) if want_M else c

# ------------------------------------------------------------------ transitions
def aff(c, dx=0, dy=0, s=1.0, r=0.0):
    a = math.radians(r); ca, sa = math.cos(a) * s, math.sin(a) * s
    Mx = np.array([[ca, -sa, W / 2 - ca * W / 2 + sa * H / 2 + dx], [sa, ca, H / 2 - sa * W / 2 - ca * H / 2 + dy]], np.float32)
    return cv2.warpAffine(c, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def dblur(c, k, vert=False):
    k = int(k) | 1
    if k < 3: return c
    ks = (1, k) if vert else (k, 1)
    return cv2.blur(cv2.blur(c, ks), ks)
def glitch(c, amt, seed):
    rng = np.random.default_rng(seed); o = c.copy(); d = int(26 * amt)
    if d: o[..., 0] = np.roll(c[..., 0], d, 1); o[..., 2] = np.roll(c[..., 2], -d, 1)
    for _ in range(int(9 * amt)):
        y = rng.integers(0, H - 160); hh = rng.integers(20, 160); o[y:y + hh] = np.roll(o[y:y + hh], int(rng.integers(-140, 140) * amt), 1)
    return o
DIRS = {'L': (-1, 0), 'R': (1, 0), 'U': (0, -1), 'D': (0, 1)}
PRE = .10
def leave(c, q, k):
    if k.startswith('whip'):
        dx, dy = DIRS[k[4]]; e = q ** 2.5; c = aff(c, dx * 620 * e, dy * 900 * e, 1.02); return dblur(c, 150 * e, dy != 0)
    if k == 'zoom': e = q ** 2; return zoom_blur(aff(c, s=1 + .55 * e), .22 * e, n=6)
    if k == 'spin': e = q ** 2; return zoom_blur(aff(c, s=1 + .5 * e, r=22 * e), .15 * e, n=5)
    return c
def enter(c, p, k, seed=0):
    if k.startswith('whip'):
        dx, dy = DIRS[k[4]]; e = 1 - e_out5(p); c = aff(c, -dx * 620 * e, -dy * 900 * e, 1.0 + .06 * e); return dblur(c, 170 * e, dy != 0)
    if k == 'zoom': e = 1 - e_out5(p); return zoom_blur(aff(c, s=1 + .30 * e), .18 * e, n=6)
    if k == 'spin': e = 1 - e_out5(p); return zoom_blur(aff(c, s=1 + .4 * e, r=-26 * e), .12 * e, n=5)
    if k == 'flash': a = (1 - p) ** 2; return c * (1 - a * .9) + a * .95
    if k == 'gold': a = (1 - p) ** 1.8; return c * (1 - a * .85) + a * np.array([1.0, .82, .5], np.float32)
    if k == 'glitch': return glitch(c, 1 - p, seed + int(p * 9)) if p < 1 else c
    if k == 'punch': return aff(c, s=1 + .16 * (1 - e_out(p)))
    return c
DUR_IN = {'zoom': .30, 'spin': .34, 'flash': .30, 'gold': .55, 'glitch': .20, 'punch': .26}
def mix_in(a, b, p, k, t):
    """long blends: a=previous, b=next"""
    if k == 'dis': e = e_io(p); return a * (1 - e) + b * e
    if k == 'leak':
        e = e_io(p); c = a * (1 - e) + b * e; g = math.sin(math.pi * p) ** 1.4
        x = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]; m = np.exp(-((x - (1.25 - 1.5 * p)) / .34) ** 2) * g * .75
        return 1 - (1 - c) * (1 - m * np.array([1.0, .72, .34], np.float32))
    if k == 'wave':
        x = np.arange(W, dtype=np.float32)[None]; y = np.arange(H, dtype=np.float32)[:, None]; e = e_io(p)
        edge = H * (1.12 - 1.26 * e) + 46 * np.sin(x / 150 + t * 9) + 26 * np.sin(x / 61 - t * 13)
        d = y - edge; m = np.clip(d / 6, 0, 1)[..., None]; foam = np.exp(-(np.clip(np.abs(d - 10), 0, 400) / 26) ** 1.3)[..., None] * .85
        c = a * (1 - m) + b * m
        return c * (1 - foam) + foam * np.array([.93, 1.0, 1.0], np.float32)
    return b

def timeline(t, shots, end):
    """shots: [(t0, spec|callable, trans, L)]"""
    i = max(k for k, s in enumerate(shots) if t >= s[0] - 1e-6); s = shots[i]; t1 = shots[i + 1][0] if i + 1 < len(shots) else end
    def draw(j, t):
        sp = shots[j]; te = shots[j + 1][0] if j + 1 < len(shots) else end
        return sp[1](t, sp[0], te) if callable(sp[1]) else shot(t, sp[0], te, sp[1])
    c = draw(i, t); k = s[2]; L = s[3] if len(s) > 3 else DUR_IN.get(k, .26)
    if i and t - s[0] < L:
        p = (t - s[0]) / L
        c = mix_in(draw(i - 1, t), c, p, k, t) if k in ('dis', 'leak', 'wave') else enter(c, p, k, int(s[0] * 100))
    if i + 1 < len(shots) and t > t1 - PRE: c = leave(c, (t - t1 + PRE) / PRE, shots[i + 1][2])
    return c

# ------------------------------------------------------------------ blits + type
def blit(c, im, x, y, op=1.0):
    x, y = int(round(x)), int(round(y)); h, w = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or op <= .003: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; r = c[y0:y1, x0:x1]
    r *= 1 - s[..., 3:4] * op; r += s[..., :3] * op
def fit(text, style, size=None, mx=980):
    sz = size or STY[style]['size']; im = get(text, style, sz)
    while im[3] > mx and sz > 34: sz = int(sz * .95); im = get(text, style, sz)
    return im, sz
@functools.lru_cache(maxsize=128)
def slices(text, style, size):
    im, pad, by, adv, cap = get(text, style, size); kw = STY[style]; tx = text.upper() if style in ('gc', 'wc') else text
    f = pfont(kw['weight'], kw.get('italic', False), size); tr = kw.get('track', -.01) * f.size
    xs = [pad + f.getlength(tx[:i]) + i * tr for i in range(len(tx))]; xs[0] = 0; xs.append(im.shape[1])
    return [(im[:, int(a):int(b)], int(a)) for a, b in zip(xs, xs[1:])]
def txt(c, t, text, style, y, t0, t1, size=None, x=540, mode='rise', out=.12, mx=980, al='c'):
    if t < t0 or t >= t1 + out: return
    (im, pad, by, adv, cap), sz = fit(text, style, size, mx)
    xl = x - adv / 2 if al == 'c' else x; q = prog(t, t1, t1 + out); op = 1 - q; tl = t - t0
    if mode == 'pop':
        a = pop_state(t, t0, t1, out=out); 
        if a: put(c, (im, pad, by, adv, cap), xl, y, a[0], a[1], a[2])
        return
    if mode == 'slam':
        p = prog(t, t0, t0 + .20); s = 1 + 1.3 * (1 - e_out(p)); s *= 1 + .02 * tl
        put(c, (im, pad, by, adv, cap), xl, y, clamp(tl / .06) * op, s, 9 * (1 - p) + 8 * q); return
    if mode == 'soft':
        p = e_out(prog(t, t0, t0 + .7)); put(c, (im, pad, by, adv, cap), xl, y + 26 * (1 - p), p * op, 1 + .015 * tl, 10 * (1 - p) + 8 * q); return
    sl = slices(text, style, sz); st = min(.028, .30 / len(sl)); tot = st * len(sl) + .28
    if tl > tot and q == 0: blit(c, im, xl - pad, y - by); return
    for i, (s, xo) in enumerate(sl):
        p = prog(tl, i * st, i * st + .28)
        if p <= 0: continue
        e = e_back(p, 1.5); blit(c, s, xl - pad + xo, y - by + (1 - e) * cap * .9 - q * 40, clamp(p * 3) * op)

def ripple_layer(text, style, size, y, t, amt, mx=980):
    """full-frame text layer (premult) distorted like a water surface"""
    (im, pad, by, adv, cap), sz = fit(text, style, size, mx); h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mx_ = xx + amt * (14 * np.sin(yy / 17 + t * 6) + 8 * np.sin(yy / 7.5 - t * 9)); my_ = yy + amt * 9 * np.sin(xx / 34 + t * 5)
    return cv2.remap(im, mx_, my_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT), 540 - adv / 2 - pad, y - by
def ripple(c, t, text, style, y, t0, t1, size=None, reflect=True, mx=980):
    if t < t0 or t >= t1 + .4: return
    p = prog(t, t0, t0 + 1.1); q = prog(t, t1, t1 + .4); amt = 1.6 * (1 - e_out(p)) + .10 + 1.4 * e_in(q); op = e_out(p) * (1 - q)
    im, x, yy = ripple_layer(text, style, size, y, t, amt, mx); blit(c, im, x, yy, op)
    if reflect:
        r, x, yy = ripple_layer(text, style, size, y, t + 1.3, amt + .55, mx); r = r[::-1].copy(); (g, pad, by, adv, cap), _ = fit(text, style, size, mx)
        r = cv2.GaussianBlur(r, (0, 0), 2.2); m = np.linspace(.42, 0, r.shape[0], dtype=np.float32)[:, None, None]; m = np.clip(m * 1.3 - .06, 0, 1)
        blit(c, r * m, x, y + 14 - (r.shape[0] - by), op)

def behind_ridge(c, Mx, idx, draw):
    """draw(layer) paints premult text on a 4-ch layer; it is kept only where the drone frame is sky"""
    r = np.interp(np.arange(W), np.arange(270) * 4 + 2, RIDGE[min(idx, len(RIDGE) - 1)]); y = np.arange(H, dtype=np.float32)[:, None]
    m = np.clip((r[None] - y) / 3 + .5, 0, 1).astype(np.float32); m = cv2.warpAffine(m, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    k = c.copy(); draw(k); c[:] = c * (1 - m) + k * m

# ------------------------------------------------------------------ stickers, cards, HUD
@functools.lru_cache(maxsize=60)
def pill(text, emo=None, size=40, style='lime'):
    f = pfont(700, False, size); tw = f.getlength(text); h = int(size * 2.0); ic = int(h * .62) if emo else 0
    w = int(tw + h * .9 + (ic + h * .2 if emo else 0)); bgc, fg = {'lime': (LIME_B, GREEN), 'white': (WHITE, GREEN), 'dark': (GREEN, WHITE), 'red': ((226, 50, 50), WHITE)}[style]
    im = Image.new('RGBA', (w * 3, h * 3), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], h * 3 // 2, fill=bgc + (255,))
    im = im.resize((w, h), Image.LANCZOS); x = h * .45
    if emo: e = emoji_img(emo, ic); im.alpha_composite(e, (int(x), int(h / 2 - e.height / 2))); x += ic + h * .2
    ImageDraw.Draw(im).text((x, h / 2 + 1), text, font=f, fill=fg + (255,), anchor='lm')
    return pil_premul(add_shadow(im, blur=14, off=(0, 9), alpha=.33, pad=34)[0])
@functools.lru_cache(maxsize=24)
def emo(ch, size): return pil_premul(add_shadow(emoji_img(ch, size), blur=12, off=(0, 8), alpha=.35, pad=30)[0])
@functools.lru_cache(maxsize=16)
def card(name, w, h, border=14, r=34, fx=.5, fy=.5):
    im = Image.new('RGBA', (w, h), WHITE + (255,)); ph = cover(Image.open(f'{ROOT}/site/img/{name}.jpg').convert('RGB'), w - 2 * border, h - 2 * border, fx, fy)
    im.paste(ph, (border, border), rounded_mask(w - 2 * border, h - 2 * border, max(4, r - border))); im.putalpha(rounded_mask(w, h, r))
    return pil_premul(add_shadow(im, blur=30, off=(0, 22), alpha=.5, pad=70)[0])
def pop_item(c, t, t0, arr, x, y, t1=None, s=1.0, fl=6, rot=0, rx=0, ry=0, d=.32):
    if t < t0: return
    p = prog(t, t0, t0 + d); sc = s * (.25 + .75 * e_back(p, 2.2)) if p < 1 else s; op = clamp((t - t0) / .07)
    if t1 is not None and t >= t1:
        q = prog(t, t1, t1 + .18); sc *= 1 - .5 * e_in(q); op *= 1 - q
        if q >= 1: return
    paste(c, arr, x, y + fl * math.sin((t - t0) * 2.7 + x * .01), sc, rot + (1 - p) * 10, op, rx, ry)
def burst(c, t, t0, x, y, col=LIME_B, r=230, n=14):
    p = prog(t, t0, t0 + .45)
    if p <= 0 or p >= 1: return
    ov = (c * 255).astype(np.uint8); e = e_out(p)
    for k in range(n):
        a = k / n * 6.283; r0, r1 = r * (.45 + .55 * e), r * (.55 + .85 * e)
        cv2.line(ov, (int(x + math.cos(a) * r0), int(y + math.sin(a) * r0)), (int(x + math.cos(a) * r1), int(y + math.sin(a) * r1)), col, max(1, int(9 * (1 - p))), cv2.LINE_AA)
    c[:] = c * p + ov.astype(np.float32) / 255 * (1 - p) if p > .5 else ov.astype(np.float32) / 255
def confetti(c, t, t0, cx, cy, n=60, seed=3):
    g = t - t0
    if g < 0 or g > 1.3: return
    rng = np.random.default_rng(seed); ov = (c * 255).astype(np.uint8); cols = [(169, 233, 58), (255, 255, 255), (248, 210, 74), (46, 139, 87)]
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi); v = rng.uniform(500, 1200); x = cx + math.cos(a) * v * g; y = cy + math.sin(a) * v * g + 1300 * g * g
        s = rng.uniform(8, 16); r = rng.uniform(0, 3.14) + g * 8
        cv2.fillConvexPoly(ov, cv2.boxPoints(((x, y), (s * 2, s * 1.2), math.degrees(r))).astype(np.int32), cols[k % 4], cv2.LINE_AA)
    a = 1 - clamp((g - .9) / .4); c[:] = c * (1 - a) + ov.astype(np.float32) / 255 * a

def altimeter(c, t, m, op=1.0, x=60, y0=560, h=760):
    """vertical scrolling scale with the current altitude"""
    if op <= 0: return
    ov = Image.new('RGBA', (330, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); px = .62
    lo = int((m - h / 2 / px) // 50 * 50)
    for v in range(lo, lo + int(h / px) + 100, 50):
        y = h / 2 - (v - m) * px; big = v % 250 == 0; a = int(235 * (1 - abs(y - h / 2) / (h / 2)) ** .8) if 0 < y < h else 0
        if v < 0 or a <= 0: continue
        d.line([(0, y), (54 if big else 26, y)], fill=(255, 255, 255, a), width=5 if big else 3)
        if big and abs(y - h / 2) > 62: d.text((68, y), f'{v:,}', font=pfont(600, False, 27), fill=(255, 255, 255, a), anchor='lm')
    d.rounded_rectangle([0, h / 2 - 42, 250, h / 2 + 42], 42, fill=LIME_B + (255,)); d.text((125, h / 2 + 1), f'{int(m):,} m', font=pfont(800, False, 42), fill=GREEN + (255,), anchor='mm')
    blit(c, pil_premul(ov), x, y0, op)

TRACK = {a[0]: a[1:] for a in json.load(open(f'{ROOT}/work/tube_track.json')) if a[1] is not None}
_tk = sorted(TRACK)
def tube_xy(frame60):
    xs = np.interp(frame60, _tk, [TRACK[k][0] for k in _tk]); ys = np.interp(frame60, _tk, [TRACK[k][1] for k in _tk]); return float(xs), float(ys)
def to_scr(Mx, x, y): return Mx[0, 0] * x + Mx[0, 1] * y + Mx[0, 2], Mx[1, 0] * x + Mx[1, 1] * y + Mx[1, 2]
def callout(c, t, t0, t1, x, y, lx, ly, arr, r=92):
    """ring on (x,y), line to label at (lx,ly)"""
    if not t0 <= t < t1: return
    p = prog(t, t0, t0 + .28); ov = (c * 255).astype(np.uint8); e = e_out(p); rr = int(r * (1.8 - .8 * e) + 4 * math.sin(t * 8))
    cv2.ellipse(ov, (int(x), int(y)), (rr, rr), t * 120, 0, 300 * e, LIME_B, 7, cv2.LINE_AA)
    d = math.hypot(lx - x, ly - y); ux, uy = (lx - x) / d, (ly - y) / d; a = (x + ux * rr, y + uy * rr); b = (a[0] + (lx - a[0]) * e, a[1] + (ly - a[1]) * e)
    cv2.line(ov, tuple(map(int, a)), tuple(map(int, b)), LIME_B, 6, cv2.LINE_AA); o = clamp(p * 4); c[:] = c * (1 - o) + ov.astype(np.float32) / 255 * o
    pop_item(c, t, t0 + .10, arr, lx, ly, fl=2)

@functools.lru_cache(maxsize=2)
def _drops(seed):
    rng = np.random.default_rng(seed); mx = np.tile(np.arange(W, dtype=np.float32), (H, 1)); my = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W)); hl = np.zeros((H, W), np.float32); al = np.zeros((H, W), np.float32)
    for _ in range(46):
        r = rng.choice([14, 20, 28, 40, 58, 76], p=[.28, .24, .2, .14, .09, .05]) * rng.uniform(.8, 1.2); cx, cy = rng.uniform(0, W), rng.uniform(0, H); ry = r * rng.uniform(1.0, 1.35)
        x0, x1, y0, y1 = int(max(0, cx - r)), int(min(W, cx + r)), int(max(0, cy - ry)), int(min(H, cy + ry)); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt(((xx - cx) / r) ** 2 + ((yy - cy) / ry) ** 2); m = d < 1; k = -1.7 * (1 - .35 * d)
        mx[y0:y1, x0:x1][m] = (cx + (xx - cx) * k)[m]; my[y0:y1, x0:x1][m] = (cy + (yy - cy) * k)[m]
        a = np.clip((1 - d) * r / 3, 0, 1); al[y0:y1, x0:x1] = np.maximum(al[y0:y1, x0:x1], a)
        s = np.exp(-(((xx - cx + r * .35) / (r * .22)) ** 2 + ((yy - cy + ry * .4) / (ry * .16)) ** 2)); rim = np.clip((d - .72) / .28, 0, 1) * (yy > cy) * .35
        hl[y0:y1, x0:x1] += (s * .9 + rim) * m
    return np.clip(mx, 0, W - 1), np.clip(my, 0, H - 1), al[..., None], np.clip(hl, 0, 1)[..., None]
def lens_drops(c, op, seed=5, dy=0):
    if op <= .01: return c
    mx, my, al, hl = _drops(seed)
    if dy: al = np.roll(al, int(dy), 0); hl = np.roll(hl, int(dy), 0); mx = np.roll(mx, int(dy), 0); my = np.roll(my, int(dy), 0) + dy; my = np.clip(my, 0, H - 1)
    k = cv2.remap(c, mx, my, cv2.INTER_LINEAR) * .94 + hl * .8
    return c * (1 - al * op) + np.clip(k, 0, 1) * al * op

# ------------------------------------------------------------------ finishing
@functools.lru_cache(maxsize=1)
def vign():
    y = np.linspace(-1, 1, H, dtype=np.float32)[:, None]; x = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    return (1 - .30 * np.clip((x ** 2 * .6 + y ** 2) - .38, 0, 1))[..., None]
@functools.lru_cache(maxsize=1)
def _grain(): return np.random.default_rng(1).normal(0, 1, (H + 64, W + 64)).astype(np.float32)[..., None]
def finish(c, t, grain=.010):
    i = int(t * 30); g = _grain(); a, b = (i * 37) % 64, (i * 53) % 64
    return np.clip(c * vign() + g[a:a + H, b:b + W] * grain, 0, 1)
@functools.lru_cache(maxsize=4)
def logo_arr(kind, width):
    im = Image.open(f'{ROOT}/brand/logo-{kind}.png').convert('RGBA'); im = im.crop(im.getbbox())
    return pil_premul(im.resize((width, int(im.height * width / im.width)), Image.LANCZOS))
def watermark(c, op=.5): a = logo_arr('white', 168); blit(c, a, W - 168 - 48, 176, op)
def save(c, path, q=95): cv2.imwrite(path, cv2.cvtColor((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [1, q])

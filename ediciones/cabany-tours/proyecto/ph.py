"""3D phone + scripted walk through the Tours section."""
from eng import *
import mob as M, ui
BZ = 14; PWL, PHL = M.SW + 2 * BZ, M.SH + 2 * BZ; RS = M.RS; BASE = 1420 / (PHL * RS)
@functools.lru_cache(maxsize=1)
def bezel():
    w, h = PWL * RS, PHL * RS; ss = 2
    im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im); e = 3 * RS * ss
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], 64 * RS * ss, fill=(58, 62, 66, 255)); d.rounded_rectangle([e, e, w * ss - 1 - e, h * ss - 1 - e], 61 * RS * ss, fill=(12, 12, 14, 255))
    im = im.resize((w, h), Image.LANCZOS); m = rounded_mask(M.SW * RS, M.SH * RS, 50 * RS)
    isl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); iw, ih = 112 * RS, 32 * RS
    ImageDraw.Draw(isl).rounded_rectangle([w / 2 - iw / 2, (BZ + 10) * RS, w / 2 + iw / 2, (BZ + 10) * RS + ih], ih // 2, fill=(0, 0, 0, 255))
    return im, m, isl
@functools.lru_cache(maxsize=5)
def phone(mod, name, *args):
    scr = getattr(M if mod == 'M' else ui, name)(*args); im, m, isl = bezel()
    out = im.copy(); out.paste(scr, (BZ * RS, BZ * RS), m); out.alpha_composite(isl); return pil_premul(out)
def draw_phone(c, key, cam, op=1.0):
    fx, fy, z, rx, ry, rz, cx, cy = cam; arr = phone(*key); h, w = arr.shape[:2]
    q = quad3d(w, h, cx, cy, BASE * z, rx, ry, rz, (BZ + fx) / PWL, (BZ + fy) / PHL); sc = quad_scale(q, w, h)
    shadow_quad(c, q, blur=60 + 40 * sc, alpha=.45 * op, off=(16 * sc, 50 * sc)); warp(c, arr, q, op); return q
def scr_pt(q, x, y):
    w, h = PWL * RS, PHL * RS; Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q.astype(np.float32))
    p = Mx @ np.array([(BZ + x) * RS, (BZ + y) * RS, 1.0]); return p[0] / p[2], p[1] / p[2]
def tap(c, q, t, t0, x, y):
    p = prog(t, t0, t0 + .5)
    if p <= 0 or p >= 1: return
    X, Y = scr_pt(q, x, y); ov = (c * 255).astype(np.uint8)
    cv2.circle(ov, (int(X), int(Y)), int(24 + 90 * e_out(p)), LIME_B, max(2, int(11 * (1 - p))), cv2.LINE_AA)
    if p < .45: cv2.circle(ov, (int(X), int(Y)), int(30 * (1 - .3 * p)), (255, 255, 255), -1, cv2.LINE_AA)
    a = (1 - p) * .85; c[:] = c * (1 - a) + ov.astype(np.float32) / 255 * a
TOURS_PT = (146, M.SH - 40)
def flow(c, t, tm, k, cy=1000):
    """tm keys: in,u0,u1,home,tt,list,s0,s1,tc,det,tr,ok,out (missing ones are skipped)"""
    g = lambda n: tm.get(n, 1e9); off_max = [0, 236, 330][k]
    off = int(round(off_max * e_io(prog(t, g('s0'), g('s1'))) / 6) * 6) if 's0' in tm else 0
    if t >= g('ok'): key = ('ui', 's_ok', k, int(round(8 * e_out(prog(t, g('ok') + .05, g('ok') + .35)))))
    elif t >= g('det'): key = ('ui', 's_tour', k, t >= g('tr'))
    elif t >= g('list'): key = ('ui', 's_tours', off, k if t >= g('tc') - .25 else -1, t >= g('tc'))
    elif t >= g('home'): key = ('M', 's_home', 0, -1, False)
    else: key = ('M', 's_url', int(round(16 * prog(t, g('u0'), g('u1')))))
    K = [(tm['in'], 195, 422, .92, e_io), (tm['in'] + .5, 195, 422, 1.0, e_io)]
    if 'u0' in tm: K += [(g('u0'), 195, 380, 1.02, e_io), (g('u0') + .35, 195, 250, 1.35, e_io), (g('u1'), 195, 250, 1.38, e_io)]
    if 'tt' in tm: K += [(g('home') + .02, 195, 470, 1.05, e_io), (g('tt') - .05, 190, 640, 1.45, e_io), (g('tt') + .12, 190, 640, 1.48, e_io)]
    if 'list' in tm: K += [(g('list') + .25, 195, 430, 1.06, e_io)]
    if 's0' in tm: K += [(g('s1'), 195, 440, 1.14, e_io)]
    if 'tc' in tm: K += [(g('tc') + .02, 195, 450, 1.20, e_io)]
    if 'det' in tm: K += [(g('det') + .2, 195, 430, 1.04, e_io), (g('tr') - .02, 195, 600, 1.34, e_io), (g('tr') + .15, 195, 600, 1.36, e_io)]
    if 'ok' in tm: K += [(g('ok') + .3, 195, 400, 1.08, e_io), (g('ok') + 1.6, 195, 400, 1.12, e_io)]
    K = sorted(K, key=lambda a: a[0]); fx, fy, z = kf(t, [(a[0], (a[1], a[2], a[3]), a[4]) for a in K])
    p = prog(t, tm['in'], tm['in'] + .55); o = prog(t, g('out') - .02, g('out') + .3) if 'out' in tm else 0
    cam = (fx, fy, z, 6 * math.sin(t * .9 + 1) + 34 * (1 - e_out(p)), -9 * math.sin(t * .8) + 46 * (1 - e_out(p)), 1.6 * math.sin(t * .6) - 14 * (1 - e_out(p)), 540, cy + 1500 * (1 - e_out5(p)))
    q = draw_phone(c, key, cam, 1.0)
    if 'tt' in tm: tap(c, q, t, g('tt'), *TOURS_PT)
    if 'tc' in tm: tap(c, q, t, g('tc'), *ui.card_pt(k, off_max))
    if 'tr' in tm: tap(c, q, t, g('tr'), *ui.RES_PT)
    if 'ok' in tm: confetti(c, t, g('ok') + .1, 540, cy - 260, 70)
    for n in ('home', 'list', 'det', 'ok'):
        if n in tm and 0 <= t - tm[n] < .16: a = .30 * (1 - (t - tm[n]) / .16); c[:] = c * (1 - a) + a
    return q

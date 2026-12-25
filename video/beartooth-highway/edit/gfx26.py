"""Eisenhower Tunnel (I-70, Colorado): diagrams drawn in code for this episode.

The mountain in section (the old road over Loveland Pass and the tunnel 800 ft below), hairpins seen from above,
the 1941 pilot bore, the fault, the stuck shield, the thirteen small drifts, the letter, the portal, the hazmat rule,
the fire system and the tanker convoy. Small helpers come from earlier episodes (gfx2, gfx12, gfx19, gfx20, gfx24)."""
import math

import cv2
import numpy as np

from engine import H, RED, W, WHITE, YELLOW, clamp, ease_back, ease_in, ease_io, ease_out, lerp, prog
from gfx2 import GREY, aa_poly, fill_poly, label, partial_line
from gfx19 import _arrow, _vgrad
from gfx20 import _glow, _man
from gfx24 import topcar

TAG = "RECREACIÓN · ESQUEMA"
RED_ = (232, 64, 56)
ORANGE = (236, 128, 40)
GREEN_ = (90, 200, 120)
CYAN_ = (120, 200, 240)
BLUE_ = (110, 170, 220)
SNOW = (226, 232, 240)
SNOW_SH = (170, 182, 198)
ROCK = (84, 80, 76)
ROCK_DK = (56, 54, 52)
ROCK_HI = (112, 106, 98)
FAR = (64, 70, 84)
ASPH = (52, 52, 56)
CONC = (176, 174, 166)
CONC_DK = (118, 116, 110)
MUD = (110, 88, 62)
MUD_DK = (78, 62, 46)
STEEL = (140, 146, 154)
STEEL_DK = (92, 96, 104)
FUEL = (226, 168, 60)
PAPER = (236, 228, 208)
INK = (40, 36, 32)
SKY_T, SKY_B = (14, 20, 34), (52, 66, 92)
_CACHE = {}


def _cached(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key].copy()


def _snowfall(img, t, n=160, seed=3, speed=120, wind=60, size=2, a=1.0, y1=H):
    if a <= 0:
        return
    rng = np.random.default_rng(seed)
    xs, ys, ph = rng.uniform(0, W, n), rng.uniform(0, H, n), rng.uniform(0, 6.28, n)
    layer = img.copy()
    for x, y, p in zip(xs, ys, ph):
        yy = (y + t * speed * (0.7 + 0.3 * math.sin(p))) % H
        xx = (x + t * wind + 14 * math.sin(t * 1.3 + p)) % W
        if yy < y1:
            cv2.circle(layer, (int(xx), int(yy)), size, SNOW, -1, cv2.LINE_AA)
    _blend(img, layer, a)


def _tag(img, txt=TAG, a=0.75):
    label(img, txt, W - 230, H - 44, a, 30, GREY)


def _title(img, txt, t, t0=0.2, col=WHITE, y=110, size=62, t1=None):
    a = ease_out(prog(t, t0, 0.4))
    if t1 is not None:
        a *= 1 - prog(t, t1, 0.3)
    if a > 0.01:
        label(img, txt, W / 2, y, a, size, col)


def _sub(img, txt, t, t0, y=176, size=40, col=(200, 204, 212), t1=None):
    a = ease_out(prog(t, t0, 0.4))
    if t1 is not None:
        a *= 1 - prog(t, t1, 0.3)
    if a > 0.01:
        label(img, txt, W / 2, y, a, size, col)


def _sky(night=False):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (8, 12, 22) if night else SKY_T, (30, 38, 56) if night else SKY_B)
    return img


def _fade_in(t, t0, d=0.4):
    return ease_out(prog(t, t0, d))


def _blend(img, layer, a):
    if a > 0.001:
        cv2.addWeighted(layer, min(a, 1.0), img, 1 - min(a, 1.0), 0, img)


def _x(img, x, y, r, a=1.0, col=RED_, w=12):
    if a <= 0.02:
        return
    ov = img.copy()
    for s in (-1, 1):
        cv2.line(ov, (int(x - r), int(y - s * r)), (int(x + r), int(y + s * r)), col, w, cv2.LINE_AA)
    _blend(img, ov, a)


def _stamp(img, txt, t, t0, x=W / 2, y=H / 2, size=110, col=RED_, ang=-8):
    k = prog(t, t0, 0.25)
    if k <= 0:
        return
    s = lerp(1.6, 1.0, ease_out(k))
    lay = np.zeros((H, W, 3), np.uint8)
    label(lay, txt, W / 2, H / 2, 1.0, int(size * s), col)
    tw = int(len(txt) * size * s * 0.42) + 60
    cv2.rectangle(lay, (int(W / 2 - tw / 2), int(H / 2 - size * s * 0.62)), (int(W / 2 + tw / 2), int(H / 2 + size * s * 0.62)), col, 8)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, 1.0)
    M[0, 2] += x - W / 2
    M[1, 2] += y - H / 2
    lay = cv2.warpAffine(lay, M, (W, H))
    m = lay.max(axis=2) > 10
    a = min(1.0, k * 2.5)
    img[m] = (img[m] * (1 - a) + lay[m] * a).astype(np.uint8)


# ---------------------------------------------------------------- vehicles seen from the side
def tanker(img, x, y, s=1.0, facing=1, col=(206, 206, 210), cab=(170, 40, 36), a=1.0, lights=False, placard=True):
    """Tractor + fuel tank trailer standing on (x = rear of the trailer, y = road)."""
    tgt = img if a >= 0.999 else img.copy()
    f = facing
    def X(v):
        return x + f * v * s
    tl = 190
    # tank
    cv2.ellipse(tgt, (int(X(tl / 2)), int(y - 44 * s)), (int(tl / 2 * s), int(26 * s)), 0, 0, 360, col, -1, cv2.LINE_AA)
    cv2.ellipse(tgt, (int(X(tl / 2)), int(y - 44 * s)), (int(tl / 2 * s), int(26 * s)), 0, 0, 360, (120, 120, 126), 2, cv2.LINE_AA)
    cv2.line(tgt, (int(X(8)), int(y - 22 * s)), (int(X(tl + 20)), int(y - 22 * s)), (40, 40, 44), max(2, int(5 * s)))
    if placard:
        px, py, r = X(tl * 0.78), y - 44 * s, 11 * s
        fill_poly(tgt, [[px, py - r], [px + r, py], [px, py + r], [px - r, py]], RED_)
    # cab
    c0, c1 = tl + 18, tl + 70
    cabp = [[X(c0), y - 14 * s], [X(c1), y - 14 * s], [X(c1), y - 46 * s], [X(c1 - 12), y - 70 * s], [X(c0), y - 74 * s]]
    fill_poly(tgt, cabp, cab)
    fill_poly(tgt, [[X(c1 - 20), y - 48 * s], [X(c1 - 4), y - 48 * s], [X(c1 - 13), y - 66 * s], [X(c1 - 20), y - 67 * s]], (46, 58, 72))
    for wx in (20, 46, tl + 4, c1 - 14):
        cv2.circle(tgt, (int(X(wx)), int(y - 10 * s)), int(11 * s), (20, 20, 22), -1, cv2.LINE_AA)
        cv2.circle(tgt, (int(X(wx)), int(y - 10 * s)), int(4 * s), (130, 130, 136), -1, cv2.LINE_AA)
    if tgt is not img:
        cv2.addWeighted(tgt, a, img, 1 - a, 0, dst=img)
    if lights:
        _glow(img, X(c1 + 2), y - 26 * s, 60 * s, (255, 236, 190), 0.6 * a)


def car_side(img, x, y, s=1.0, col=(150, 40, 36), facing=1, lights=False, a=1.0):
    tgt = img if a >= 0.999 else img.copy()
    w, h = 96 * s, 30 * s
    x0 = x - w / 2
    P = lambda u, v: [x0 + (u if facing > 0 else w - u), y - v]
    fill_poly(tgt, [P(0, 4 * s), P(0, h * 0.6), P(w * 0.22, h * 0.64), P(w * 0.34, h), P(w * 0.70, h), P(w * 0.84, h * 0.62),
                    P(w, h * 0.55), P(w, 4 * s)], col)
    fill_poly(tgt, [P(w * 0.37, h * 0.92), P(w * 0.52, h * 0.92), P(w * 0.52, h * 0.66), P(w * 0.30, h * 0.66)], (40, 50, 62))
    for u in (w * 0.2, w * 0.8):
        cx = x0 + (u if facing > 0 else w - u)
        cv2.circle(tgt, (int(cx), int(y - 4 * s)), int(10 * s), (18, 18, 20), -1, cv2.LINE_AA)
    if tgt is not img:
        cv2.addWeighted(tgt, a, img, 1 - a, 0, dst=img)
    if lights:
        fx = x0 + (w if facing > 0 else 0)
        _glow(img, fx, y - h * 0.42, 46 * s, (255, 240, 200), 0.5 * a)


# ---------------------------------------------------------------- 1. the mountain in section
E0, E1 = 9800.0, 13200.0
PY0, PY1 = 960, 150


def sy(e):
    return PY0 + (e - E0) / (E1 - E0) * (PY1 - PY0)


XE, XW = 640, 1290                  # east and west portals (Denver is on the left)
YE, YW = sy(11013), sy(11158)       # portal elevations (ft)
XP = 965                            # the pass, right above the middle of the tunnel
YP = sy(11990)


def _surf(x):
    """Near ridge: the saddle the old road climbs over, top at Loveland Pass (11,990 ft)."""
    x = np.asarray(x, np.float64)
    k = np.clip(1 - np.abs(x - XP) / 760.0, 0, 1)
    e = 10300 + (11990 - 10300) * (0.5 - 0.5 * np.cos(np.pi * k)) ** 0.9
    e += 40 * np.sin(x / 37.0) + 25 * np.sin(x / 13.0 + 1.3)
    return sy(e)


def _far(x):
    x = np.asarray(x, np.float64)
    e = 11200 + 1300 * np.exp(-((x - 760) / 260.0) ** 2) + 1150 * np.exp(-((x - 1230) / 220.0) ** 2) \
        + 700 * np.exp(-((x - 1600) / 200.0) ** 2) + 60 * np.sin(x / 23.0)
    return sy(e)


def _profile_bg():
    img = _sky()
    xs = np.linspace(0, W, 480)
    far = _far(xs)
    fill_poly(img, np.vstack([np.stack([xs, far], 1), [[W, H], [0, H]]]), FAR)
    m = far < sy(12250)
    if m.sum() > 2:
        bot = far + 55
        pts = np.vstack([np.stack([xs[m], far[m]], 1), np.stack([xs[m][::-1], bot[m][::-1]], 1)])
        fill_poly(img, pts, (128, 136, 152))
    g = _surf(xs)
    fill_poly(img, np.vstack([np.stack([xs, g], 1), [[W, H], [0, H]]]), ROCK)
    rng = np.random.default_rng(5)
    for _ in range(260):
        x = rng.uniform(0, W)
        y = rng.uniform(_surf(x) + 30, H)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(2, 7)), ROCK_DK if rng.random() < 0.6 else ROCK_HI, -1, cv2.LINE_AA)
    # snow above treeline on the near ridge
    m = g < sy(11400)
    if m.sum() > 2:
        top = g[m]
        pts = np.vstack([np.stack([xs[m], top], 1), np.stack([xs[m][::-1], np.minimum(top[::-1] + 26, sy(11400))], 1)])
        fill_poly(img, pts, SNOW)
    aa_poly(img, np.stack([xs, g], 1), (150, 146, 140), 3)
    # dark trees low on both sides
    for x in np.linspace(0, W, 120):
        y = float(_surf(x))
        if y > sy(11000):
            h = rng.uniform(18, 34)
            fill_poly(img, [[x - 9, y + 4], [x, y - h], [x + 9, y + 4]], (30, 48, 36))
    # elevation ticks
    for ft in range(10000, 13001, 1000):
        y = sy(ft)
        cv2.line(img, (50, int(y)), (74, int(y)), (130, 134, 140), 2)
        label(img, f"{ft:,} PIES".replace(",", "."), 86, y, 0.75, 26, (160, 164, 170), anchor="l")
    label(img, "ESTE · DENVER", 200, 64, 0.7, 30, GREY)
    label(img, "OESTE · DILLON", W - 220, 64, 0.7, 30, GREY)
    return img


def _road_path():
    """US 6 over the pass, drawn on the ridge with switchbacks (a hook every so often)."""
    s = np.linspace(0, 1, 900)
    xb = lerp(380, 1560, s)
    env = np.clip(1 - np.abs(xb - XP) / 640.0, 0, 1) ** 0.6
    hooks = 50 * np.sin(2 * np.pi * 10 * s) * env
    x = xb + hooks
    y = _surf(xb) + 10 + 8 * env * np.cos(2 * np.pi * 10 * s)
    return np.stack([x, y], 1)


_ROAD = None


def _road():
    global _ROAD
    if _ROAD is None:
        _ROAD = _road_path()
    return _ROAD


def _bore(img, k=1.0, y_off=0.0, col=(14, 14, 16), edge=YELLOW, w=26, a=1.0):
    pts = np.array([[XE, YE + y_off], [XW, YW + y_off]])
    part = partial_line(pts, k)
    if len(part) > 1:
        ov = img.copy()
        aa_poly(ov, part, (0, 0, 0), w + 8)
        aa_poly(ov, part, col, w)
        aa_poly(ov, part + [0, -w / 2], edge, 2)
        aa_poly(ov, part + [0, w / 2], edge, 2)
        _blend(img, ov, a)


def _on_bore(u, y_off=0.0):
    return lerp(XE, XW, u), lerp(YE, YW, u) + y_off


def profile(t, dur, mode="road", t0=0.3, **kw):
    """modes: road (US 6 over Loveland Pass), tunnel (the bore), both (truck up top, cars below, 800 ft),
    pilot (the 1941 test bore under the pass), fault (the Loveland fault, 1,000 ft above), two (the second bore),
    hazmat (cars inside, the tanker sent over the top), closed (the pass closed, tankers through the empty tunnel)."""
    img = _cached("profile", _profile_bg)
    tt = t - t0
    road = _road()
    show_road = mode in ("road", "both", "hazmat", "closed", "pilot")
    if show_road:
        k = 1.0 if mode != "road" else ease_io(prog(tt, 0.0, 2.2))
        part = partial_line(road, k)
        if len(part) > 1:
            aa_poly(img, part, (0, 0, 0), 9)
            aa_poly(img, part, YELLOW if mode in ("road", "both", "pilot") else (200, 170, 70), 4)
        a = _fade_in(tt, 0.8 if mode == "road" else 0.1)
        label(img, "LOVELAND PASS · 11.990 PIES", XP, YP - 74, a, 50, YELLOW)
        label(img, "US 6 · UN CARRIL POR SENTIDO", XP, YP - 30, a * 0.9, 30, WHITE)
        if mode in ("road", "both", "hazmat"):
            # a truck crawling up, then down
            u = ((tt - 0.6) / (14.0 if mode != "road" else 9.0)) % 1.0 if tt > 0.6 else 0.0
            p = partial_line(road, max(0.01, u))[-1]
            col = RED_ if mode == "hazmat" else ORANGE
            cv2.circle(img, (int(p[0]), int(p[1] - 6)), 13, (0, 0, 0), -1, cv2.LINE_AA)
            cv2.circle(img, (int(p[0]), int(p[1] - 6)), 10, col, -1, cv2.LINE_AA)
        if mode == "closed":
            a2 = _fade_in(tt, 0.3)
            _x(img, XP, YP + 22, 26, a2, RED_, 10)
            label(img, "PASO CERRADO", XP, YP + 84, a2, 44, RED_)
    show_bore = mode in ("tunnel", "both", "fault", "two", "hazmat", "closed")
    if show_bore:
        k = 1.0 if mode != "tunnel" else ease_io(prog(tt, 0.0, 1.6))
        _bore(img, k)
        if mode == "two":
            _bore(img, ease_io(prog(tt, 0.6, 1.4)), 40, edge=CYAN_)
        a = _fade_in(tt, 0.6 if mode == "tunnel" else 0.2)
        if mode == "two":
            label(img, "EISENHOWER · 1973", (XE + XW) / 2, YE - 60, a, 40, YELLOW)
            label(img, "EDWIN C. JOHNSON · 1979", (XE + XW) / 2, YE + 108, _fade_in(tt, 1.4), 40, CYAN_)
        elif mode == "fault":
            label(img, "TÚNEL", XE + 160, YE + 60, a, 40, WHITE)
        elif mode != "closed":
            label(img, "TÚNEL EISENHOWER · I-70", (XE + XW) / 2, YE + 66, a, 44, WHITE)
            if mode == "tunnel":
                label(img, "1,7 MILLAS", (XE + XW) / 2, YE + 108, a, 34, (200, 204, 210))
        for x, y, tx in ((XE, YE, "BOCA ESTE"), (XW, YW, "BOCA OESTE")):
            cv2.circle(img, (int(x), int(y)), 9, YELLOW, -1, cv2.LINE_AA)
        # traffic inside
        if mode in ("tunnel", "both", "two", "hazmat"):
            for i in range(6):
                u = ((tt * 0.22 + i / 6.0) % 1.0)
                if tt < 0.8 and mode == "tunnel":
                    break
                x, y = _on_bore(u)
                cv2.circle(img, (int(x), int(y)), 6, (255, 236, 190), -1, cv2.LINE_AA)
        if mode == "closed":
            for i in range(3):
                u = clamp((tt - 0.8 - i * 0.7) / 3.2, 0, 1)
                if u <= 0 or u >= 1:
                    continue
                x, y = _on_bore(u)
                cv2.circle(img, (int(x), int(y)), 9, RED_, -1, cv2.LINE_AA)
            label(img, "EL TÚNEL, VACÍO PARA LAS CISTERNAS", (XE + XW) / 2, YE + 66, _fade_in(tt, 1.0), 40, YELLOW)
    if mode == "both":
        a = _fade_in(tt, 1.0)
        xa = XP + 250
        ya0, ya1 = YP + 6, lerp(YE, YW, (xa - XE) / (XW - XE)) - 18
        if a > 0.02:
            cv2.arrowedLine(img, (int(xa), int(ya1)), (int(xa), int(ya0)), YELLOW, 5, cv2.LINE_AA, tipLength=0.08)
            cv2.arrowedLine(img, (int(xa), int(ya0)), (int(xa), int(ya1)), YELLOW, 5, cv2.LINE_AA, tipLength=0.08)
            label(img, "≈ 800 PIES", xa + 30, (ya0 + ya1) / 2 - 18, a, 52, YELLOW, anchor="l")
            label(img, "MÁS ABAJO", xa + 30, (ya0 + ya1) / 2 + 26, a, 34, WHITE, anchor="l")
    if mode == "hazmat":
        a = _fade_in(tt, 0.6)
        x, y = XE - 70, YE - 40
        _x(img, XE - 20, YE, 30, a, RED_, 10)
        label(img, "CON CARGA PELIGROSA NO SE ENTRA", W / 2, 980, a, 46, RED_)
    if mode == "pilot":
        k = ease_io(prog(tt, 0.5, 2.0))
        y = sy(11050)
        x0, x1 = XP - 330, XP + 330
        if k > 0:
            cv2.line(img, (int(x0), int(y)), (int(lerp(x0, x1, k)), int(y)), (0, 0, 0), 9, cv2.LINE_AA)
            cv2.line(img, (int(x0), int(y)), (int(lerp(x0, x1, k)), int(y)), (240, 240, 240), 4, cv2.LINE_AA)
        a = _fade_in(tt, 1.2)
        label(img, "1941 · TÚNEL DE PRUEBA", XP, y + 52, a, 46, WHITE)
        label(img, "7 × 7 PIES · MÁS DE UNA MILLA", XP, y + 96, a, 32, (200, 204, 210))
    if mode == "fault":
        a = _fade_in(tt, 0.4)
        fx = 1090
        band = np.array([[fx - 40, 300], [fx + 70, 300], [fx + 170, H], [fx + 60, H]], np.float64)
        ov = img.copy()
        fill_poly(ov, band, MUD)
        rng = np.random.default_rng(2)
        for _ in range(90):
            yy = rng.uniform(320, H)
            xx = lerp(fx - 40, fx + 60, (yy - 300) / (H - 300)) + rng.uniform(0, 110)
            if yy > _surf(xx) + 8:
                cv2.circle(ov, (int(xx), int(yy)), int(rng.uniform(2, 6)), MUD_DK, -1, cv2.LINE_AA)
        xs_ = np.arange(W)
        below = np.arange(H)[:, None] > (_surf(xs_)[None, :] + 4)
        ov = np.where(below[..., None], ov, img)
        _blend(img, ov, a * 0.9)
        _bore(img, 1.0)
        label(img, "FALLA DE LOVELAND", fx + 200, 760, a, 50, ORANGE, anchor="l")
        label(img, "ROCA MOLIDA", fx + 200, 808, a, 32, WHITE, anchor="l")
        a2 = _fade_in(tt, 1.4)
        xa = fx - 150
        y0, y1 = float(_surf(xa)) + 8, lerp(YE, YW, (xa - XE) / (XW - XE)) - 18
        if a2 > 0.02:
            cv2.arrowedLine(img, (int(xa), int(y0)), (int(xa), int(y1)), YELLOW, 5, cv2.LINE_AA, tipLength=0.08)
            label(img, "≈ 1.000 PIES", xa - 24, (y0 + y1) / 2 + 30, a2, 46, YELLOW, anchor="r")
            label(img, "DE MONTAÑA ENCIMA", xa - 24, (y0 + y1) / 2 + 70, a2, 30, WHITE, anchor="r")
    _tag(img, "ESQUEMA · ALTURAS EXAGERADAS")
    return img


# ---------------------------------------------------------------- 2. hairpins seen from above
SLOPE = (92, 86, 78)
SLOPE_DK = (70, 66, 60)


def _slope_bg():
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (118, 112, 104), (74, 70, 64))
    rng = np.random.default_rng(11)
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(2, 9)
        cv2.circle(img, (int(x), int(y)), int(r), (int(rng.uniform(60, 130)),) * 3, -1, cv2.LINE_AA)
    for _ in range(26):  # snow patches
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.6)
        cv2.ellipse(img, (int(x), int(y)), (int(rng.uniform(40, 140)), int(rng.uniform(14, 40))), rng.uniform(-30, 30), 0, 360,
                    SNOW_SH if rng.random() < 0.5 else SNOW, -1, cv2.LINE_AA)
    return img


def _hairpin_pts(cx, cy, r, legs=420, n=160, up=True):
    """A U-turn: two straight legs going left, joined by a half circle on the right (centre cx, cy, radius r)."""
    th = np.linspace(-math.pi / 2, math.pi / 2, n)
    arc = np.stack([cx + r * np.cos(th), cy + r * np.sin(th)], 1)
    top = np.stack([np.linspace(cx - legs, cx, 40), np.full(40, cy - r)], 1)
    bot = np.stack([np.linspace(cx, cx - legs, 40), np.full(40, cy + r)], 1)
    return np.vstack([top, arc, bot])


def _road_band(img, pts, w, col=ASPH, edge=(200, 200, 196), center=True, dash_col=YELLOW):
    aa_poly(img, pts, (30, 30, 32), int(w + 10))
    aa_poly(img, pts, col, int(w))
    if center:
        # dashed centre line
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        on = (d // 28) % 2 == 0
        for i in range(len(pts) - 1):
            if on[i]:
                cv2.line(img, (int(pts[i][0]), int(pts[i][1])), (int(pts[i + 1][0]), int(pts[i + 1][1])), dash_col, 3, cv2.LINE_AA)


def _at(pts, s):
    """Point and heading at arc length s along a polyline."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    s = clamp(s, 0, d[-1] - 0.01)
    i = int(np.searchsorted(d, s) - 1)
    i = max(0, min(i, len(pts) - 2))
    k = (s - d[i]) / max(1e-6, d[i + 1] - d[i])
    p = pts[i] + (pts[i + 1] - pts[i]) * k
    a = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
    return p, a, d[-1]


def _semi(img, pts, s, scale=1.0, col=(230, 230, 232), cab=ORANGE):
    """Tractor-trailer from above following a path: cab at s, trailer behind it."""
    Lc, Lt = 46 * scale, 150 * scale
    p_cab, a_cab, _ = _at(pts, s)
    p_pin, _, _ = _at(pts, s - Lc * 0.7)
    p_rear, _, _ = _at(pts, s - Lc * 0.7 - Lt)
    a_tr = math.atan2(p_pin[1] - p_rear[1], p_pin[0] - p_rear[0])
    mid = (p_pin + p_rear) / 2
    Lr = float(np.hypot(*(p_pin - p_rear)))
    wtr = 26 * scale
    c, s_ = math.cos(a_tr), math.sin(a_tr)
    box = np.array([[-Lr / 2, -wtr / 2], [Lr / 2, -wtr / 2], [Lr / 2, wtr / 2], [-Lr / 2, wtr / 2]])
    rot = np.stack([mid[0] + box[:, 0] * c - box[:, 1] * s_, mid[1] + box[:, 0] * s_ + box[:, 1] * c], 1)
    fill_poly(img, rot, (16, 16, 18))
    fill_poly(img, (rot - mid) * [0.94, 0.86] + mid if False else rot, col)
    aa_poly(img, rot, (60, 60, 64), 2, closed=True)
    topcar(img, p_cab[0], p_cab[1], a_cab, 1.0 * scale, cab, truck=True)


def hairpin(t, dur, mode="truck", t0=0.2):
    """modes: truck (a trailer takes a hairpin and almost sees its own tail), widen (four lanes: cut the slope, and the
    curve below gets more rock and snow hanging over it), chain (three hairpins, widened one after another)."""
    img = _cached("slope", _slope_bg)
    tt = t - t0
    if mode == "truck":
        pts = _hairpin_pts(1180, 600, 135, legs=1300)
        _road_band(img, pts, 76)
        d = float(np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))][-1])
        mid = 1300 + math.pi * 135 / 2
        u = prog(tt, 0.2, max(2.5, dur - 0.6))
        s = mid - 330 + 820 * (u + 0.22 * math.sin(2 * math.pi * u) / (2 * math.pi) * -1.0 * 0 ) if False else \
            mid - 330 + 820 * (0.5 - 0.5 * math.cos(math.pi * u)) * 0.5 + 820 * 0.5 * u
        _semi(img, pts, s, 1.5)
        a = _fade_in(tt, 0.6)
        label(img, "CURVA DE HERRADURA", 560, 140, a, 60, YELLOW)
        label(img, "UN CARRIL POR SENTIDO", 560, 196, a, 34, WHITE)
        _tag(img)
        return img
    # widen / chain: three hairpins stacked down the slope (zig-zag), widened one after another
    legs = 980
    cys = (200, 540, 880)
    rs = (82, 82, 82)
    paths = []
    for i, cy in enumerate(cys):
        cx = 1240 if i % 2 == 0 else 680
        if i % 2 == 0:
            paths.append(_hairpin_pts(cx, cy, rs[i], legs))
        else:
            p = _hairpin_pts(W - cx, cy, rs[i], legs)
            p[:, 0] = W - p[:, 0]
            paths.append(p)
    if mode == "widen":
        order = [0]
    else:
        order = [0, 1, 2]
    for i, pts in enumerate(paths):
        if i in order:
            k = ease_io(prog(tt, 0.6 + order.index(i) * 1.6, 1.2))
        else:
            k = 0.0
        w = lerp(56, 112, k)
        # the cut into the slope above the curve: a scar that grows with the road
        if k > 0.01:
            ov = img.copy()
            top = pts[pts[:, 1] < pts[:, 1].mean() + 1]
            aa_poly(ov, top + [0, -w * 0.5 - 10], (150, 120, 92), int(26 * k))
            _blend(img, ov, 0.85)
        _road_band(img, pts, w, center=k < 0.5)
        if k > 0.5:  # four lanes: two dashed white lines and a yellow median
            for off in (-w * 0.25, w * 0.25):
                q = pts + [0, 0]
                aa_poly(img, q + [0, off * 0.0], YELLOW, 3)
    a1 = _fade_in(tt, 0.8)
    label(img, "4 CARRILES", 1240 + 200, 120, a1, 52, YELLOW, anchor="l")
    label(img, "HAY QUE COMERSE LA LADERA", 1240 + 200, 168, a1, 32, WHITE, anchor="l")
    # rocks and snow hanging over the next curve
    if mode in ("widen", "chain"):
        a2 = _fade_in(tt, 2.0)
        if a2 > 0.02:
            for j, x in enumerate((760, 980, 1200)):
                _arrow(img, x, 330, x - 12, 400, RED_, 6, 22)
            label(img, "MÁS ROCA Y NIEVE SOBRE LA CURVA DE ABAJO", W / 2, 362, a2, 38, RED_, box=(0, 0, 0))
    if mode == "chain":
        a3 = _fade_in(tt, 4.4)
        label(img, "Y ASÍ HASTA LA CIMA", W / 2, 1030, a3, 56, YELLOW, box=(0, 0, 0))
    _tag(img)
    return img


# ---------------------------------------------------------------- 3. the 1941 pilot bore next to a garage door
def pilot(t, dur, t0=0.2):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (64, 60, 56), (40, 38, 36))
    rng = np.random.default_rng(4)
    for _ in range(700):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(3, 12)), (int(rng.uniform(46, 96)),) * 3, -1, cv2.LINE_AA)
    tt = t - t0
    ppf = 78                         # px per foot
    gy = 900
    cv2.rectangle(img, (0, gy), (W, H), (34, 30, 28), -1)
    # the hole: 7 x 7 ft
    x0 = 520
    k = ease_out(prog(tt, 0.2, 0.8))
    hw = 7 * ppf
    cv2.rectangle(img, (int(x0), int(gy - 7 * ppf * k)), (int(x0 + hw), gy), (10, 10, 12), -1)
    if k > 0.98:
        for x in (x0, x0 + hw):
            cv2.line(img, (int(x), int(gy - 7 * ppf)), (int(x), gy), (120, 96, 66), 8)
        cv2.line(img, (int(x0 - 8), int(gy - 7 * ppf)), (int(x0 + hw + 8), int(gy - 7 * ppf)), (120, 96, 66), 10)
    # a man for scale (6 ft)
    a = _fade_in(tt, 0.8)
    if a > 0.02:
        _man(img, x0 + hw * 0.5, gy, s=6 * ppf / 70.0, col=(200, 196, 186), lamp=True, lamp_a=a)
    # dimensions
    a2 = _fade_in(tt, 1.0)
    if a2 > 0.02:
        cv2.line(img, (int(x0), gy + 40), (int(x0 + hw), gy + 40), YELLOW, 4)
        label(img, "7 PIES", x0 + hw / 2, gy + 80, a2, 44, YELLOW)
        cv2.line(img, (int(x0 - 40), int(gy - 7 * ppf)), (int(x0 - 40), gy), YELLOW, 4)
        label(img, "7 PIES", x0 - 60, gy - 3.5 * ppf, a2, 44, YELLOW, anchor="r")
    # the garage door, drawn as a dashed outline: 9 x 8 ft
    a3 = _fade_in(tt, 1.8)
    if a3 > 0.02:
        gx0 = 1180
        gw, gh = 9 * ppf, 8 * ppf
        ov = img.copy()
        cv2.rectangle(ov, (gx0, int(gy - gh)), (int(gx0 + gw), gy), (70, 74, 82), -1)
        for j in range(1, 5):
            yy = int(gy - gh * j / 5)
            cv2.line(ov, (gx0 + 6, yy), (int(gx0 + gw - 6), yy), (110, 116, 126), 3)
        cv2.rectangle(ov, (gx0, int(gy - gh)), (int(gx0 + gw), gy), WHITE, 3)
        _blend(img, ov, a3)
        label(img, "PUERTA DE COCHERA", gx0 + gw / 2, gy - gh - 40, a3, 44, WHITE)
        label(img, "9 × 8 PIES", gx0 + gw / 2, gy + 60, a3, 36, (200, 204, 210))
    _title(img, "1941 · EL TÚNEL DE PRUEBA", tt, 0.1, YELLOW, 92, 66)
    _sub(img, "MÁS CHICO QUE LA PUERTA DE UNA COCHERA", tt, 2.4, 156, 40, WHITE)
    _tag(img)
    return img


# ---------------------------------------------------------------- 4. the bids of 1947
def _envelope(img, x, y, w=420, h=260, a=1.0, txt=None, open_=0.0):
    ov = img.copy()
    cv2.rectangle(ov, (int(x - w / 2), int(y - h / 2)), (int(x + w / 2), int(y + h / 2)), PAPER, -1)
    fill_poly(ov, [[x - w / 2, y - h / 2], [x, y + h * (0.05 - 0.55 * open_)], [x + w / 2, y - h / 2]], (210, 200, 178))
    aa_poly(ov, np.array([[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]]), (150, 140, 120), 3,
            closed=True)
    _blend(img, ov, a)
    if txt and a > 0.05:
        label(img, txt, x, y + h * 0.26, a, 46, INK)


def bids(t, dur, mode="one", t0=0.2):
    """one: a single bid, 10 million dollars, thrown out; none: December 1947, no envelope at all."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (40, 32, 26), (22, 18, 16))
    cv2.rectangle(img, (0, 640), (W, H), (78, 56, 38), -1)
    for y in range(660, H, 40):
        cv2.line(img, (0, y), (W, y + 14), (68, 48, 32), 2, cv2.LINE_AA)
    tt = t - t0
    if mode == "one":
        _title(img, "1947 · LLEGÓ UNA SOLA OFERTA", tt, 0.1, YELLOW, 120, 64)
        k = ease_out(prog(tt, 0.3, 0.7))
        _envelope(img, W / 2, lerp(-200, 560, k), 520, 320, 1.0, "US$ 10.000.000", open_=ease_io(prog(tt, 1.2, 0.6)))
        _stamp(img, "NI LA TOMARON EN CUENTA", tt, 2.2, W / 2, 860, 70, RED_, -6)
    else:
        _title(img, "DICIEMBRE DE 1947 · LA APERTURA DE SOBRES", tt, 0.1, YELLOW, 120, 60)
        # an empty tray
        x0, x1, y = 660, 1260, 600
        fill_poly(img, [[x0, y], [x1, y], [x1 - 30, y + 70], [x0 + 30, y + 70]], (120, 120, 126))
        fill_poly(img, [[x0 + 14, y + 6], [x1 - 14, y + 6], [x1 - 40, y + 60], [x0 + 40, y + 60]], (60, 60, 64))
        a = _fade_in(tt, 1.0)
        label(img, "0 SOBRES", W / 2, 420, a, 150, WHITE)
        label(img, "NINGUNA CONSTRUCTORA QUISO METERSE EN ESA MONTAÑA", W / 2, 860, _fade_in(tt, 1.8), 44, (220, 210, 190))
    return img


# ---------------------------------------------------------------- 5. the continental divide
def divide(t, dur, t0=0.2):
    img = _sky()
    tt = t - t0
    xs = np.linspace(0, W, 400)
    ridge = 330 + 560 * (np.abs(xs - W / 2) / (W / 2)) ** 1.3 + 18 * np.sin(xs / 31.0)
    fill_poly(img, np.vstack([np.stack([xs, ridge], 1), [[W, H], [0, H]]]), ROCK)
    cap = ridge < 520
    if cap.sum() > 2:
        fill_poly(img, np.vstack([np.stack([xs[cap], ridge[cap]], 1), np.stack([xs[cap][::-1], np.minimum(ridge[cap][::-1] + 50, 540)], 1)]),
                  SNOW)
    aa_poly(img, np.stack([xs, ridge], 1), (160, 156, 150), 3)
    a = _fade_in(tt, 0.3)
    # the crest line itself
    if a > 0.02:
        cv2.line(img, (int(W / 2), 300), (int(W / 2), 250), YELLOW, 4)
        label(img, "DIVISORIA CONTINENTAL", W / 2, 200, a, 60, YELLOW)
    # melt water running down both sides
    for side, col, txt in ((-1, BLUE_, "AL ATLÁNTICO"), (1, CYAN_, "AL PACÍFICO")):
        k = ease_io(prog(tt, 1.0, 2.2))
        if k <= 0:
            continue
        xx = W / 2 + side * np.linspace(10, 900 * k, 120)
        yy = np.interp(xx, xs, ridge) + 18 + 10 * np.sin(np.linspace(0, 9, 120))
        aa_poly(img, np.stack([xx, yy], 1), col, 7)
        for j in range(8):
            u = ((tt * 0.35 + j / 8.0) % 1.0) * k
            px = W / 2 + side * (10 + 890 * u)
            py = float(np.interp(px, xs, ridge)) + 18
            cv2.circle(img, (int(px), int(py)), 7, WHITE, -1, cv2.LINE_AA)
        a2 = _fade_in(tt, 2.6)
        if a2 > 0.02:
            ax = W / 2 + side * 640
            _arrow(img, ax, 980, ax + side * 220, 980, col, 6, 26)
            label(img, txt, ax + side * 110, 930, a2, 56, col)
    _tag(img, "ESQUEMA")
    return img


# ---------------------------------------------------------------- 6. Pavlo's eight routes
def routes(t, dur, t0=0.2, x_t=None, under_t=None):
    img = _cached("slope", _slope_bg)
    tt = t - t0
    ov = img.copy()
    # the divide crossing the screen top to bottom, as a ridge of snow
    ys = np.linspace(0, H, 200)
    xr = W / 2 + 60 * np.sin(ys / 140.0) + 20 * np.sin(ys / 37.0)
    aa_poly(ov, np.stack([xr, ys], 1), SNOW, 46)
    aa_poly(ov, np.stack([xr, ys], 1), (250, 250, 252), 10)
    _blend(img, ov, 0.9)
    label(img, "ESTE", 200, 80, 0.8, 44, WHITE)
    label(img, "OESTE", W - 200, 80, 0.8, 44, WHITE)
    label(img, "LA DIVISORIA", W / 2 + 110, 1020, 0.85, 40, YELLOW, anchor="l")
    xt = x_t if x_t is not None else 5.0
    for i in range(8):
        k = ease_io(prog(tt, 0.3 + i * 0.32, 0.6))
        if k <= 0:
            continue
        y = 150 + i * 110
        pts = np.array([[160, y + 30], [W / 2 - 200, y - 10], [W / 2, y + 12 * math.sin(i)], [W / 2 + 220, y + 20], [W - 160, y - 20]])
        from maps import catmull
        sm = catmull(pts, 14)
        part = partial_line(sm, k)
        if len(part) > 1:
            aa_poly(img, part, (0, 0, 0), 9)
            aa_poly(img, part, YELLOW, 5)
        label(img, str(i + 1), 120, y + 30, k, 44, YELLOW)
        a = ease_out(prog(tt, xt + i * 0.12, 0.25))
        _x(img, W / 2, y + 10, 34, a, RED_, 10)
    a = _fade_in(tt, xt + 1.2)
    if a > 0.02:
        label(img, "POR ARRIBA: IMPOSIBLE", W / 2, 60, a, 66, RED_, box=(0, 0, 0))
    if under_t is not None:
        k = ease_io(prog(tt, under_t, 1.2))
        if k > 0:
            y = 536
            x0, x1 = W / 2 - 360, W / 2 + 360
            cv2.line(img, (int(x0), int(y)), (int(lerp(x0, x1, k)), int(y)), (0, 0, 0), 22, cv2.LINE_AA)
            cv2.line(img, (int(x0), int(y)), (int(lerp(x0, x1, k)), int(y)), CYAN_, 12, cv2.LINE_AA)
            label(img, "POR ADENTRO", W / 2, y + 60, k, 56, CYAN_, box=(0, 0, 0))
    _tag(img, "ESQUEMA")
    return img


# ---------------------------------------------------------------- 7. the two bores seen from the portal: small and big
def _rock_face(seed=8, tint=(0, 0, 0)):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (70, 66, 62), (46, 44, 42))
    rng = np.random.default_rng(seed)
    for _ in range(800):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        c = int(rng.uniform(40, 100))
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(3, 12)), (c + tint[0], c + tint[1], c + tint[2]), -1, cv2.LINE_AA)
    return img


def _horseshoe(cx, by, w, h, n=90):
    r = w / 2
    th = np.linspace(math.pi, 2 * math.pi, n)
    arc = np.stack([cx + r * np.cos(th), by - (h - r) + r * np.sin(th)], 1)
    return np.vstack([[[cx - r, by]], arc, [[cx + r, by]]])


def offset(t, dur, t0=0.2):
    """The pilot bore (small square) and the real bore (≈50 ft tall) 100-200 ft to the north: the rock changes."""
    img = _cached("rockface", _rock_face)
    tt = t - t0
    # rock bands that change between the two
    ov = img.copy()
    fill_poly(ov, [[760, 0], [1060, 0], [1220, H], [900, H]], (96, 78, 58))
    fill_poly(ov, [[1060, 0], [1180, 0], [1340, H], [1220, H]], (60, 52, 46))
    _blend(img, ov, 0.55 * _fade_in(tt, 1.6))
    gy = 900
    cv2.rectangle(img, (0, gy), (W, H), (30, 28, 26), -1)
    ppf = 12.0
    # pilot bore: about 8 x 8 ft
    a = _fade_in(tt, 0.2)
    px = 360
    cv2.rectangle(img, (int(px - 4 * ppf), int(gy - 8 * ppf)), (int(px + 4 * ppf), gy), (8, 8, 10), -1)
    label(img, "TÚNEL DE PRUEBA", px, gy - 8 * ppf - 50, a, 40, WHITE)
    # main bore: 40 ft wide, 48 ft tall
    k = ease_out(prog(tt, 0.8, 0.8))
    bx = 1300
    hs = _horseshoe(bx, gy, 40 * ppf * k + 1, 48 * ppf * k + 1)
    fill_poly(img, hs, (8, 8, 10))
    aa_poly(img, hs, YELLOW, 3, closed=True)
    a2 = _fade_in(tt, 1.2)
    label(img, "TÚNEL GRANDE", bx, gy - 48 * ppf - 50, a2, 44, YELLOW)
    if a2 > 0.02:
        x = bx + 20 * ppf + 40
        cv2.line(img, (int(x), int(gy - 48 * ppf)), (int(x), gy), YELLOW, 4)
        label(img, "≈ 50 PIES", x + 20, gy - 24 * ppf, a2, 44, YELLOW, anchor="l")
        _man(img, bx - 14 * ppf, gy, s=6 * ppf / 70.0, col=(210, 206, 196))
    a3 = _fade_in(tt, 1.8)
    if a3 > 0.02:
        y = 980
        cv2.line(img, (int(px), y), (int(bx), y), WHITE, 3)
        for x in (px, bx):
            cv2.line(img, (int(x), y - 14), (int(x), y + 14), WHITE, 3)
        label(img, "100 A 200 PIES MÁS AL NORTE", (px + bx) / 2, y + 44, a3, 40, WHITE)
        label(img, "Y LA MONTAÑA CAMBIABA", (px + bx) / 2, 140, a3, 56, ORANGE)
    _tag(img, "ESQUEMA · ESCALA APROXIMADA")
    return img


# ---------------------------------------------------------------- 8. the fault: rock that turns to mud, the toothpaste tube
def _tube(img, x, y, sq, t, a=1.0):
    """A toothpaste tube lying on its side, cap to the right, squeezed by sq in [0, 1]."""
    if a <= 0.02:
        return
    ov = img.copy()
    L, h = 420, 110
    pinch = 1 - 0.55 * sq
    top = [[x - L / 2, y - h / 2 * 0.2], [x - L / 2 + 40, y - h / 2], [x + 40, y - h / 2 * pinch], [x + L / 2 - 50, y - h / 2 * 0.7],
           [x + L / 2 - 50, y + h / 2 * 0.7], [x + 40, y + h / 2 * pinch], [x - L / 2 + 40, y + h / 2], [x - L / 2, y + h / 2 * 0.2]]
    fill_poly(ov, top, (220, 226, 236))
    cv2.rectangle(ov, (int(x + L / 2 - 50), int(y - 26)), (int(x + L / 2), int(y + 26)), (60, 120, 200), -1)
    if sq > 0.05:
        ln = 240 * sq
        aa_poly(ov, np.array([[x + L / 2, y], [x + L / 2 + ln * 0.5, y - 6], [x + L / 2 + ln, y + 10]]), (240, 240, 246), 30)
    for s_ in (-1, 1):
        _arrow(ov, x + 40, y + s_ * (h / 2 + 110), x + 40, y + s_ * (h / 2 * pinch + 18), RED_, 8, 26)
    _blend(img, ov, a)


def squeeze(t, dur, mode="mud", t0=0.2):
    """mud: a rock comes out whole and falls apart in the air; tube: the mountain presses the mud into the tunnel."""
    tt = t - t0
    if mode == "mud":
        img = np.zeros((H, W, 3), np.uint8)
        _vgrad(img, 0, H, (40, 38, 36), (20, 18, 18))
        k = ease_io(prog(tt, 1.2, 2.0))
        rng = np.random.default_rng(3)
        cx, cy = W / 2, 560
        pts = []
        for i in range(40):
            a = i / 40 * 2 * math.pi
            r = 230 * (1 + 0.12 * math.sin(3 * a) + 0.06 * math.sin(7 * a))
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a) * 0.8])
        pts = np.array(pts)
        # whole rock, slumping into a puddle of mud
        sl = np.array([0, 1]) * 0
        rock = pts.copy()
        rock[:, 1] = cy + (rock[:, 1] - cy) * (1 - 0.65 * k) + 170 * k
        rock[:, 0] = cx + (rock[:, 0] - cx) * (1 + 0.6 * k)
        col = tuple(int(lerp(c0, c1, k)) for c0, c1 in zip((104, 100, 94), MUD))
        fill_poly(img, rock, col)
        for j in range(50):
            x, y = rng.uniform(-200, 200), rng.uniform(-150, 150)
            cv2.circle(img, (int(cx + x * (1 + 0.6 * k)), int(cy + y * (1 - 0.65 * k) + 170 * k)), int(rng.uniform(4, 14) * (1 - k * 0.7)),
                       tuple(int(lerp(c0, c1, k)) for c0, c1 in zip((76, 74, 70), MUD_DK)), -1, cv2.LINE_AA)
        _title(img, "SALÍA ENTERA…", tt, 0.2, WHITE, 150, 70)
        _title(img, "…Y CON EL AIRE SE DESHACÍA EN LODO", tt, 1.8, ORANGE, 940, 60)
        _tag(img, "RECREACIÓN")
        return img
    # tube: side section of the heading inside the fault, mud squeezing in
    img = _cached("rockface_m", lambda: _rock_face(13, (8, 2, -6)))
    tt = t - t0
    yt, yb = 560, 820
    x_head = 1100
    cv2.rectangle(img, (0, yt), (x_head, yb), (14, 14, 16), -1)
    aa_poly(img, np.array([[0, yt], [x_head, yt]]), YELLOW, 3)
    aa_poly(img, np.array([[0, yb], [x_head, yb]]), YELLOW, 3)
    ov = img.copy()
    fill_poly(ov, [[x_head - 80, 0], [W, 0], [W, H], [x_head - 80, H]], MUD)
    _blend(img, ov, 0.7)
    k = ease_io(prog(tt, 1.0, 2.6))
    ooze = np.array([[x_head, yt + 10], [x_head - 260 * k, yt + 60 + 30 * math.sin(tt * 2)], [x_head - 360 * k, yb - 30],
                     [x_head - 360 * k, yb], [x_head, yb]])
    fill_poly(img, ooze, MUD_DK)
    for x in (250, 550, 850):
        _arrow(img, x, 260, x, yt - 20, RED_, 7, 24)
    label(img, "1.000 PIES DE MONTAÑA ENCIMA", 700, 200, _fade_in(tt, 0.3), 46, WHITE, box=(0, 0, 0))
    label(img, "FALLA DE LOVELAND", x_head + 380, 960, _fade_in(tt, 0.5), 46, ORANGE, box=(0, 0, 0))
    label(img, "EL TÚNEL", 400, yb + 60, _fade_in(tt, 0.5), 40, YELLOW)
    _tube(img, 1480, 330, ease_io(prog(tt, 1.6, 1.8)), tt, _fade_in(tt, 1.4))
    label(img, "EL TÚNEL ERA LA BOCA DEL TUBO", W / 2, 1020, _fade_in(tt, 3.0), 52, YELLOW, box=(0, 0, 0))
    _tag(img)
    return img


# ---------------------------------------------------------------- 9. the shield
def shield(t, dur, mode="advance", t0=0.2):
    """advance: the steel shield holds the roof while the men dig inside, and moves a few yards; stuck: loose rock
    falls on it, the pressure squeezes its sides, and it stays there."""
    img = _cached("rockface_s", lambda: _rock_face(21))
    tt = t - t0
    yt, yb = 470, 860
    cv2.rectangle(img, (0, yt), (W, yb), (16, 16, 18), -1)
    x_face = 1500
    ov = img.copy()
    cv2.rectangle(ov, (x_face, yt - 40), (W, yb), (66, 62, 58), -1)
    _blend(img, ov, 1.0)
    if mode == "advance":
        dx = 110 * ease_io(prog(tt, 1.4, 2.4))
    else:
        dx = 110
    x1 = 1480 + dx
    x0 = x1 - 760
    sq = ease_io(prog(tt, 1.0, 1.8)) if mode == "stuck" else 0.0
    # rock falling on it
    if mode == "stuck":
        rng = np.random.default_rng(6)
        for j in range(40):
            x = rng.uniform(x0 - 100, x1 + 40)
            f = prog(tt, 0.2 + rng.uniform(0, 1.2), 0.6)
            if f <= 0:
                continue
            y = lerp(200, yt - 30 - rng.uniform(0, 60), ease_in(f))
            cv2.circle(img, (int(x), int(y)), int(rng.uniform(10, 26)), (96, 88, 78), -1, cv2.LINE_AA)
    pinch = 26 * sq
    body = np.array([[x0, yt + 6 + pinch * 0.4], [x0 + 380, yt + 6 + pinch], [x1, yt + 6 + pinch * 0.6], [x1, yb - 6 - pinch * 0.6],
                     [x0 + 380, yb - 6 - pinch], [x0, yb - 6 - pinch * 0.4]])
    fill_poly(img, body, STEEL)
    for x in np.linspace(x0 + 40, x1 - 40, 9):
        cv2.line(img, (int(x), int(yt + 14 + pinch)), (int(x), int(yb - 14 - pinch)), STEEL_DK, 3)
    cv2.rectangle(img, (int(x0 + 60), int(yt + 70)), (int(x1 - 60), int(yb - 70)), (40, 42, 46), -1)
    for i, x in enumerate(np.linspace(x0 + 140, x1 - 140, 4)):
        _man(img, x, yb - 72, s=1.6, col=(230, 200, 120), lamp=True, arms="up" if (i + int(tt * 2)) % 2 else "down")
    if mode == "stuck":
        a = _fade_in(tt, 0.9)
        for y, s_ in ((yt - 120, 1), (yb + 120, -1)):
            for x in (x0 + 200, x0 + 500):
                _arrow(img, x, y, x, y + s_ * 90, RED_, 8, 26)
        _stamp(img, "ATORADO", tt, 2.4, W / 2, 230, 120, RED_, -6)
        label(img, "NO VOLVIÓ A SERVIR", W / 2, 990, _fade_in(tt, 3.0), 54, WHITE)
    else:
        _title(img, "EL ESCUDO · CIENTOS DE TONELADAS", tt, 0.2, YELLOW, 120, 62)
        _sub(img, "SOSTIENE EL TECHO MIENTRAS LOS HOMBRES CAVAN ADENTRO", tt, 0.7, 184, 38, WHITE)
        if dx > 2:
            cv2.arrowedLine(img, (int(x1 - dx), 400), (int(x1), 400), YELLOW, 5, cv2.LINE_AA, tipLength=0.3)
            label(img, "UNAS CUANTAS YARDAS", x1 - dx / 2 - 60, 345, _fade_in(tt, 1.8), 40, YELLOW)
    _tag(img)
    return img


# ---------------------------------------------------------------- 10. thirteen small tunnels around the arch
DBY, DHH = 950, 700


def _drift_slots():
    """13 slots along the perimeter of the final bore (face view): 6 up each side and one at the crown."""
    cx, by, w, h = W / 2, DBY, 640, DHH
    r = w / 2
    hs0 = _horseshoe(cx, by, w, h, 400)
    wall_l = np.stack([np.full(120, cx - r), np.linspace(by, by - (h - r), 120)], 1)
    wall_r = np.stack([np.full(120, cx + r), np.linspace(by - (h - r), by, 120)], 1)
    hs = np.vstack([wall_l, hs0[1:-1], wall_r])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(hs, axis=0).T))]
    L = d[-1]
    us = np.linspace(0.04, 0.96, 13)
    pts = [hs[min(len(hs) - 1, int(np.searchsorted(d, u * L)))] for u in us]
    # order: left 1, right 1, left 2, right 2, ..., crown last
    left = pts[:6]
    right = pts[7:][::-1]
    crown = pts[6]
    order = []
    for i in range(6):
        order += [left[i], right[i]]
    order.append(crown)
    return order, hs


def drifts(t, dur, mode="build", t0=0.2, step=None):
    """build: thirteen drifts, each dug and filled with concrete, the next one dug on top of it; core: with the arch
    closed, the rock in the middle comes out; door: the door frame first, the wall afterwards."""
    img = _cached("rockface_d", lambda: _rock_face(31))
    tt = t - t0
    slots, hs = _drift_slots()
    if mode == "door":
        img = np.zeros((H, W, 3), np.uint8)
        _vgrad(img, 0, H, (52, 46, 40), (30, 26, 24))
        cv2.rectangle(img, (520, 160), (1400, 940), (150, 96, 70), -1)
        for y in range(180, 940, 44):
            for x in range(520 + (0 if (y // 44) % 2 else 40), 1400, 80):
                cv2.rectangle(img, (x, y), (min(1400, x + 76), y + 40), (170, 110, 80), -1)
        k = ease_io(prog(tt, 0.4, 1.0))
        fr = [[820, 940], [820, 940 - 560 * k], [1100 if k > 0.6 else 820 + 280 * min(1, k / 0.6), 940 - 560 * k], [1100, 940 - 560 * k], [1100, 940]]
        aa_poly(img, np.array([[820, 940], [820, 380], [1100, 380], [1100, 940]], np.float64)[: 1 + int(3 * k)], (240, 240, 240), 22)
        k2 = ease_io(prog(tt, 1.8, 1.0))
        if k2 > 0:
            ov = img.copy()
            cv2.rectangle(ov, (831, 391), (1089, 940), (14, 14, 16), -1)
            _blend(img, ov, k2)
        label(img, "PRIMERO EL MARCO…", W / 2, 90, _fade_in(tt, 0.3), 60, YELLOW)
        label(img, "…Y DESPUÉS SE TIRA LA PARED", W / 2, 1010, _fade_in(tt, 1.8), 56, WHITE)
        _tag(img, "ESQUEMA")
        return img
    aa_poly(img, hs, (150, 150, 150), 2, closed=False)
    n_steps = 13
    st = step if step is not None else 0.42
    k_core = ease_io(prog(tt, 0.3 + n_steps * st + 0.4, 1.2)) if mode == "core" else 0.0
    if mode == "core":
        st = 0.0
    done = 0
    for i, (x, y) in enumerate(slots):
        k = prog(tt, 0.3 + i * st, st * 0.5 if st > 0 else 0.01) if mode == "build" else 1.0
        if k <= 0:
            continue
        kc = prog(tt, 0.3 + i * st + st * 0.5, st * 0.45 if st > 0 else 0.01) if mode == "build" else 1.0
        sz = 64 * ease_out(k)
        col = tuple(int(lerp(a, b, kc)) for a, b in zip((10, 10, 12), CONC))
        cv2.rectangle(img, (int(x - sz / 2), int(y - sz / 2)), (int(x + sz / 2), int(y + sz / 2)), col, -1)
        cv2.rectangle(img, (int(x - sz / 2), int(y - sz / 2)), (int(x + sz / 2), int(y + sz / 2)), YELLOW if kc < 1 else CONC_DK, 3)
        if kc >= 1:
            done += 1
        label(img, str(i + 1), x, y + 2, 0.9 * ease_out(k), 36, INK if kc > 0.5 else WHITE)
    if mode == "build":
        label(img, f"{done} DE 13", W / 2, 1010, 0.95, 60, YELLOW)
        _title(img, "PARA ABRIR UN TÚNEL, ABRIRÍAN 13", tt, 0.1, WHITE, 90, 60)
        _sub(img, "CADA UNO DE 6 A 8 PIES · RELLENO DE CONCRETO", tt, 0.5, 150, 36)
    if mode == "core":
        # concrete arch joins up, then the rock in the middle goes
        aa_poly(img, hs, CONC, 70)
        inner = _horseshoe(W / 2, DBY, 640 - 70, DHH - 70, 200)
        if k_core > 0:
            ov = img.copy()
            fill_poly(ov, inner, (12, 12, 14))
            _blend(img, ov, k_core)
        label(img, "EL ARCO, CERRADO", W / 2, 90, _fade_in(tt, 0.2), 60, YELLOW)
        label(img, "SOLO ENTONCES SACARON LA ROCA DE EN MEDIO", W / 2, 1010, _fade_in(tt, 0.9), 50, WHITE)
    _tag(img)
    return img


# ---------------------------------------------------------------- 11. three shifts, six days, 11,000 ft
def shifts(t, dur, t0=0.2):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (22, 24, 30), (12, 12, 16))
    tt = t - t0
    cx, cy, r = 560, 560, 260
    cols = (YELLOW, ORANGE, BLUE_)
    for i in range(3):
        k = ease_out(prog(tt, 0.3 + i * 0.4, 0.5))
        if k <= 0:
            continue
        a0 = -90 + i * 120
        cv2.ellipse(img, (cx, cy), (r, r), 0, a0, a0 + 118 * k, cols[i], 60, cv2.LINE_AA)
    label(img, "3 TURNOS", cx, cy - 20, _fade_in(tt, 0.4), 80, WHITE)
    label(img, "DÍA Y NOCHE", cx, cy + 50, _fade_in(tt, 0.8), 40, (200, 204, 210))
    days = ("L", "M", "M", "J", "V", "S", "D")
    for i, d_ in enumerate(days):
        k = ease_out(prog(tt, 1.4 + i * 0.15, 0.3))
        x = 1020 + i * 120
        y = 470
        on = i < 6
        cv2.rectangle(img, (x, y), (x + 96, y + 96), (YELLOW if on else (60, 60, 66)) if k > 0.5 else (30, 30, 34), -1)
        label(img, d_, x + 48, y + 50, max(0.3, k), 50, INK if on else (140, 140, 140))
    label(img, "6 DÍAS A LA SEMANA", 1020 + 3.5 * 120 - 12, 640, _fade_in(tt, 2.4), 50, YELLOW)
    label(img, "A 11.000 PIES DE ALTURA", 1020 + 3.5 * 120 - 12, 760, _fade_in(tt, 3.0), 50, WHITE)
    label(img, "DONDE SUBIR UNA ESCALERA YA CANSA", 1020 + 3.5 * 120 - 12, 816, _fade_in(tt, 3.4), 34, (200, 204, 210))
    return img


# ---------------------------------------------------------------- 12. the ramp, November 1971 (no impact shown)
def _mixer(img, x, y, s=1.0, facing=-1, rev=0.0):
    """Concrete mixer truck from the side; facing -1 = cab on the left; it reverses towards the right."""
    f = facing
    X = lambda v: x + f * v * s
    fill_poly(img, [[X(-60), y - 18 * s], [X(150), y - 18 * s], [X(150), y - 30 * s], [X(-60), y - 30 * s]], (40, 40, 44))
    cab = [[X(150), y - 14 * s], [X(210), y - 14 * s], [X(210), y - 60 * s], [X(196), y - 90 * s], [X(150), y - 94 * s]]
    fill_poly(img, cab, (210, 200, 90))
    fill_poly(img, [[X(190), y - 62 * s], [X(206), y - 62 * s], [X(196), y - 86 * s], [X(186), y - 86 * s]], (46, 58, 72))
    drum = [[X(-50), y - 40 * s], [X(20), y - 110 * s], [X(120), y - 100 * s], [X(140), y - 50 * s], [X(60), y - 34 * s]]
    fill_poly(img, drum, (200, 200, 204))
    for k in range(4):
        cv2.line(img, (int(X(-20 + k * 34)), int(y - 44 * s)), (int(X(30 + k * 30)), int(y - 104 * s)), (150, 150, 156), 4, cv2.LINE_AA)
    for wx in (-30, 10, 180):
        cv2.circle(img, (int(X(wx)), int(y - 10 * s)), int(14 * s), (18, 18, 20), -1, cv2.LINE_AA)
    if rev > 0.01:
        _glow(img, X(-64), y - 26 * s, 40 * s, (255, 250, 240), 0.8 * rev)


def ramp(t, dur, mode="reverse", t0=0.2):
    """reverse: inside the works a mixer backs up a dirt ramp; a worker is on its way. The shot ends before anything
    happens. aisle: three days later the inspectors find no separate walkway. fine: the fine was 150 dollars."""
    img = _cached("works", lambda: _rock_face(41))
    tt = t - t0
    ov = img.copy()
    cv2.rectangle(ov, (0, 260), (W, 900), (16, 16, 18), -1)
    _blend(img, ov, 0.92)
    for x in range(160, W, 320):
        _glow(img, x, 290, 80, (255, 210, 140), 0.35)
    # the dirt ramp rising to the right
    x0, x1, yb, yt = 300, 1700, 900, 640
    fill_poly(img, [[x0, yb], [x1, yt], [x1, yb]], (100, 82, 60))
    fill_poly(img, [[x1, yt], [W, yt], [W, yb], [x1, yb]], (100, 82, 60))
    ang = math.atan2(yt - yb, x1 - x0)
    if mode == "reverse":
        u = ease_in(prog(tt, 0.3, max(1.5, dur - 1.2))) * 0.55
        mx = lerp(x0 + 160, x1, u)
        my = lerp(yb, yt, (mx - x0) / (x1 - x0))
        layer = np.zeros((H, W, 3), np.uint8)
        _mixer(layer, 400, 600, 1.3, -1, 0.0)
        if int(tt * 3) % 2:
            cv2.rectangle(layer, (int(400 + 60 * 1.3), 560), (int(400 + 70 * 1.3), 580), (255, 250, 230), -1)
        M = cv2.getRotationMatrix2D((400, 600), -math.degrees(ang), 1.0)
        M[0, 2] += mx - 400
        M[1, 2] += my - 600
        lay = cv2.warpAffine(layer, M, (W, H))
        m = lay.max(axis=2) > 0
        img[m] = lay[m]
        wx = x0 + (x1 - x0) * 0.78
        wy = lerp(yb, yt, 0.78)
        _man(img, wx, wy, 1.5, (230, 200, 120), lamp=True)
        label(img, "NOVIEMBRE DE 1971", W / 2, 120, _fade_in(tt, 0.1), 66, YELLOW)
        label(img, "UN CAMIÓN DE CONCRETO SUBE EN REVERSA", W / 2, 186, _fade_in(tt, 0.5), 40, WHITE)
        # the shot fades to dark before the truck gets to him
        if dur > 2:
            k = prog(t, dur - 0.9, 0.7)
            if k > 0:
                ov = np.zeros_like(img)
                _blend(img, ov, k * 0.85)
    elif mode == "aisle":
        k = _fade_in(tt, 0.4)
        y = 960
        ov = img.copy()
        cv2.rectangle(ov, (0, 905), (W, 1000), (30, 30, 32), -1)
        _blend(img, ov, k)
        for x in range(40, W, 90):
            cv2.line(img, (x, y), (x + 50, y), (240, 240, 240), 4)
        _x(img, W / 2, y, 40, _fade_in(tt, 1.2), RED_, 12)
        label(img, "NO HABÍA UN PASILLO SEPARADO PARA LA GENTE DE A PIE", W / 2, 140, _fade_in(tt, 0.6), 50, WHITE, box=(0, 0, 0))
        label(img, "TRES DÍAS DESPUÉS · LOS INSPECTORES", W / 2, 76, _fade_in(tt, 0.2), 36, YELLOW)
    else:
        ov = np.zeros_like(img)
        _blend(img, ov, 0.7)
        label(img, "LA MULTA", W / 2, 300, _fade_in(tt, 0.2), 70, WHITE)
        v = int(150 * ease_out(prog(tt, 0.6, 1.0)))
        label(img, f"{v} DÓLARES", W / 2, 520, _fade_in(tt, 0.5), 200, YELLOW)
        label(img, "MÁS DE DOS AÑOS DESPUÉS · COMISIÓN FEDERAL", W / 2, 760, _fade_in(tt, 1.6), 40, (200, 204, 210))
    _tag(img)
    return img


# ---------------------------------------------------------------- 13. seven hard hats
def _helmet(img, x, y, s=1.0, col=(230, 200, 60), a=1.0):
    ov = img.copy()
    cv2.ellipse(ov, (int(x), int(y)), (int(70 * s), int(62 * s)), 0, 180, 360, col, -1, cv2.LINE_AA)
    cv2.ellipse(ov, (int(x), int(y)), (int(92 * s), int(16 * s)), 0, 0, 360, col, -1, cv2.LINE_AA)
    cv2.rectangle(ov, (int(x - 8 * s), int(y - 64 * s)), (int(x + 8 * s), int(y - 4 * s)), tuple(int(c * 0.8) for c in col), -1)
    cv2.circle(ov, (int(x), int(y - 30 * s)), int(14 * s), (250, 240, 200), -1, cv2.LINE_AA)
    _blend(img, ov, a)


def helmets(t, dur, mode="three", t0=0.2):
    """three: three men died in the first bore; seven: four more in the second, seven in all."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (20, 20, 24), (8, 8, 10))
    tt = t - t0
    n_on = 3 if mode == "three" else 7
    for i in range(7):
        x = 300 + i * 220
        y = 600
        if i < 3:
            k = 1.0 if mode == "seven" else ease_out(prog(tt, 0.4 + i * 0.4, 0.5))
        else:
            k = ease_out(prog(tt, 0.6 + (i - 3) * 0.35, 0.5)) if mode == "seven" else 0.0
        _helmet(img, x, y, 1.0, (70, 70, 74), 1.0)
        if k > 0:
            _helmet(img, x, y, 1.0, (230, 200, 60), k)
    if mode == "three":
        label(img, "3", W / 2, 300, _fade_in(tt, 1.6), 160, WHITE)
        label(img, "MUERTOS EN LA PRIMERA OBRA", W / 2, 820, _fade_in(tt, 1.8), 56, WHITE)
    else:
        label(img, "7", W / 2, 300, _fade_in(tt, 2.0), 160, YELLOW)
        label(img, "3 EN EL PRIMER TÚNEL · 4 EN EL SEGUNDO", W / 2, 820, _fade_in(tt, 1.0), 52, WHITE)
    return img


# ---------------------------------------------------------------- 14. the letter to "Mr. Jamet Bonnema" (recreated, in Spanish)
def letter(t, dur, t0=0.2, fix_t=1.6):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (46, 40, 34), (24, 20, 18))
    tt = t - t0
    z = lerp(1.0, 1.08, prog(t, 0, dur))
    pw, ph = 1300, 820
    paper = np.full((ph, pw, 3), PAPER, np.uint8)
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 4, (ph, pw, 1))
    paper = np.clip(paper + noise, 0, 255).astype(np.uint8)
    lines = [("1970", 90), ("Estimado Sr. Jamet Bonnema:", 250),
             ("Tenemos el gusto de informarle que ha sido", 380), ("seleccionado para el puesto de técnico de", 440),
             ("ingeniería en el proyecto del túnel de", 500), ("Straight Creek.", 560)]
    from engine import text_sprite
    for txt, y in lines:
        if not txt:
            continue
        sp = text_sprite(txt, "type", 44, INK, False)
        _paste_sprite(paper, sp, 90, y)
    # the typo, circled; the correction above it
    from engine import font
    f_ = font("type", 44)
    x_j = 90 + 24 + f_.getlength("Estimado Sr. ")
    w_j = f_.getlength("Jamet")
    sx, sy_ = int(x_j + w_j / 2), 250 + 24 + 30
    k = ease_out(prog(tt, fix_t, 0.5))
    if k > 0:
        cv2.ellipse(paper, (sx, sy_), (int((w_j / 2 + 26) * k + 1), 40), -3, 0, 360 * k, (200, 40, 36), 5, cv2.LINE_AA)
    k2 = ease_out(prog(tt, fix_t + 0.6, 0.4))
    if k2 > 0:
        sp = text_sprite("Janet", "type", 54, (200, 40, 36), False)
        _paste_sprite(paper, sp, sx - 90, 150, k2)
    big = cv2.resize(paper, (int(pw * 1.0 * z), int(ph * 1.0 * z)))
    bh, bw = big.shape[:2]
    x0, y0 = int(W / 2 - bw / 2), int(H / 2 - bh / 2 + 60)
    ys0, ys1 = max(0, y0), min(H, y0 + bh)
    xs0, xs1 = max(0, x0), min(W, x0 + bw)
    img[ys0:ys1, xs0:xs1] = big[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    label(img, "LA CARTA · 1970", W / 2, 70, _fade_in(tt, 0.1), 54, YELLOW, box=(0, 0, 0))
    _tag(img, "RECREACIÓN · TRADUCCIÓN")
    return img


def _paste_sprite(dst, sp, x, y, a=1.0):
    """Paste an engine text sprite onto an RGB array with its top-left at (x, y)."""
    from engine import over
    over(dst, sp, int(x), int(y), a)


# ---------------------------------------------------------------- 15. the portal: she stays outside, then walks in
def _person(img, x, y, s=1.0, col=(220, 220, 220), hat=None, walk=0.0, a=1.0):
    """Simple standing figure (an icon, no face) on (x, y)."""
    tgt = img if a >= 0.999 else img.copy()
    h = 120 * s
    cv2.circle(tgt, (int(x), int(y - h + 12 * s)), int(12 * s), col, -1, cv2.LINE_AA)
    if hat:
        cv2.ellipse(tgt, (int(x), int(y - h + 6 * s)), (int(16 * s), int(8 * s)), 0, 180, 360, hat, -1, cv2.LINE_AA)
    aa_poly(tgt, [[x, y - h + 26 * s], [x, y - 46 * s]], col, max(2, int(10 * s)))
    sw = 10 * s * math.sin(walk)
    aa_poly(tgt, [[x, y - 46 * s], [x - 10 * s + sw, y]], col, max(2, int(8 * s)))
    aa_poly(tgt, [[x, y - 46 * s], [x + 10 * s - sw, y]], col, max(2, int(8 * s)))
    aa_poly(tgt, [[x - 16 * s - sw * 0.5, y - 56 * s], [x, y - h + 34 * s], [x + 16 * s + sw * 0.5, y - 56 * s]], col, max(2, int(7 * s)))
    if tgt is not img:
        cv2.addWeighted(tgt, a, img, 1 - a, 0, dst=img)


def _portal_bg():
    img = _sky()
    xs = np.linspace(0, W, 300)
    ridge = 240 + 60 * np.sin(xs / 260.0) + 20 * np.sin(xs / 61.0)
    fill_poly(img, np.vstack([np.stack([xs, ridge], 1), [[W, H], [0, H]]]), ROCK)
    fill_poly(img, np.vstack([np.stack([xs, ridge], 1), np.stack([xs[::-1], ridge[::-1] + 60], 1)]), SNOW)
    cv2.rectangle(img, (0, 880), (W, H), (66, 60, 54), -1)
    # concrete portal face and the dark mouth
    cv2.rectangle(img, (560, 320), (1360, 880), CONC_DK, -1)
    hs = _horseshoe(W / 2, 880, 560, 460)
    fill_poly(img, hs, (12, 12, 14))
    for x in range(W // 2 - 220, W // 2 + 240, 110):
        _glow(img, x, 520, 50, (255, 210, 140), 0.25)
    return img


def portal(t, dur, mode="out", t0=0.2):
    """out: she works outside, the others go in; enter: 9 Nov 1972, she walks in, the men walk out;
    back: the next day all came back but one."""
    img = _cached("portal", _portal_bg)
    tt = t - t0
    gy = 960
    HAT = (230, 200, 60)
    if mode == "out":
        cv2.line(img, (560, 900), (1360, 900), RED_, 6)
        for i in range(4):
            u = ((tt * 0.12 + i / 4.0) % 1.0)
            x = lerp(300, W / 2, u)
            _person(img, x, gy, 1.2, (190, 190, 196), HAT, tt * 6 + i, 1.0 - prog(u, 0.85, 0.15))
        _person(img, 1560, gy, 1.3, YELLOW, HAT)
        label(img, "ELLA, DESDE AFUERA", 1560, gy - 200, _fade_in(tt, 0.5), 44, YELLOW)
        label(img, "NO LA DEJABAN PASAR DE LA PUERTA", W / 2, 120, _fade_in(tt, 1.0), 54, WHITE, box=(0, 0, 0))
    elif mode == "enter":
        u = ease_io(prog(tt, 0.4, 2.4))
        x = lerp(1560, W / 2 + 40, u)
        _person(img, x, gy, 1.3 * (1 - 0.3 * u), YELLOW, HAT, tt * 6, 1.0)
        for j in range(3):
            _person(img, x + 140 + j * 90, gy, 1.1 * (1 - 0.25 * u), (150, 156, 170), None, tt * 6 + j)
        for i in range(10):
            k = prog(tt, 1.6 + i * 0.15, 1.6)
            if k <= 0:
                continue
            xx = lerp(W / 2 - 80 + (i % 3) * 30, 200 + (i % 5) * 60, ease_in(k))
            _person(img, xx, gy, lerp(0.7, 1.15, k), (190, 190, 196), HAT, tt * 7 + i)
        label(img, "9 DE NOVIEMBRE DE 1972", W / 2, 110, _fade_in(tt, 0.1), 60, YELLOW, box=(0, 0, 0))
        label(img, "MÁS DE 60 MINEROS SE FUERON", 520, 260, _fade_in(tt, 2.4), 48, WHITE, box=(0, 0, 0))
    else:
        for i in range(10):
            k = ease_io(prog(tt, 0.4 + i * 0.12, 1.6))
            xx = lerp(200 + (i % 5) * 60, W / 2 - 80 + (i % 3) * 30, k)
            _person(img, xx, gy, lerp(1.15, 0.7, k), (190, 190, 196), HAT, tt * 7 + i, 1.0 - prog(k, 0.92, 0.08))
        _person(img, 180, gy, 1.2, (120, 120, 126), HAT)
        label(img, "AL DÍA SIGUIENTE VOLVIERON TODOS…", W / 2, 120, _fade_in(tt, 0.2), 56, WHITE, box=(0, 0, 0))
        label(img, "…MENOS UNO", 260, 700, _fade_in(tt, 2.0), 54, YELLOW, box=(0, 0, 0))
    _tag(img)
    return img


# ---------------------------------------------------------------- 16. the instrument at the top of the tunnel
def gauge(t, dur, t0=0.2):
    img = _cached("rockface_g", lambda: _rock_face(51))
    tt = t - t0
    hs = _horseshoe(W / 2, 960, 900, 820)
    fill_poly(img, hs, (16, 16, 18))
    aa_poly(img, hs, CONC, 26)
    top_y = 960 - 820 + 13
    # ladder up to the crown
    lx = W / 2 - 60
    for x in (lx - 30, lx + 30):
        cv2.line(img, (int(x), 960), (int(x), int(top_y + 60)), (150, 112, 70), 6)
    for y in range(int(top_y + 80), 960, 50):
        cv2.line(img, (int(lx - 30), y), (int(lx + 30), y), (150, 112, 70), 5)
    u = ease_io(prog(tt, 0.3, 1.8))
    _person(img, lx, lerp(960, top_y + 160, u), 1.0, YELLOW, (230, 200, 60))
    # the rod into the rock and the dial
    k = ease_out(prog(tt, 2.0, 0.6))
    if k > 0:
        cv2.line(img, (int(W / 2 + 40), int(top_y)), (int(W / 2 + 40), int(top_y - 160 * k)), STEEL, 8)
        cx, cy = W / 2 + 40, top_y + 56
        cv2.circle(img, (int(cx), int(cy)), 46, (240, 240, 236), -1, cv2.LINE_AA)
        cv2.circle(img, (int(cx), int(cy)), 46, (40, 40, 44), 4, cv2.LINE_AA)
        ang = -math.pi / 2 + 0.6 * math.sin(tt * 2.4)
        cv2.line(img, (int(cx), int(cy)), (int(cx + 36 * math.cos(ang)), int(cy + 36 * math.sin(ang))), RED_, 4, cv2.LINE_AA)
    label(img, "UN APARATO QUE MIDE CÓMO SE MUEVE LA TIERRA", W / 2, 1030, _fade_in(tt, 2.2), 46, WHITE, box=(0, 0, 0))
    label(img, "LO MÁS ALTO DEL TÚNEL", W / 2 + 120, top_y - 70, _fade_in(tt, 1.2), 40, YELLOW, anchor="l", box=(0, 0, 0))
    _tag(img)
    return img


# ---------------------------------------------------------------- 17. comparison bars
def bars(t, dur, title="", rows=(), t0=0.2, unit="", sub=None, big_=None, big_t=None, big_col=YELLOW):
    """rows: (label, value, colour, text shown at the end of the bar). Values are scaled to the largest."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (22, 24, 30), (10, 10, 14))
    tt = t - t0
    _title(img, title, tt, 0.05, WHITE, 140, 66)
    if sub:
        _sub(img, sub, tt, 0.3, 210, 40)
    vmax = max(v for _, v, _, _ in rows) or 1
    n = len(rows)
    y0 = 420 if n == 2 else 360
    for i, (lab, v, col, txt) in enumerate(rows):
        col = tuple(col)
        y = y0 + i * 210
        k = ease_out(prog(tt, 0.4 + i * 0.6, 1.0))
        x0, x1 = 300, 300 + 1300 * v / vmax * k
        label(img, lab, x0, y - 54, _fade_in(tt, 0.3 + i * 0.6), 44, (210, 212, 218), anchor="l")
        cv2.rectangle(img, (x0, int(y - 28)), (int(max(x0 + 4, x1)), int(y + 40)), col, -1)
        if k > 0.95:
            if x1 > 1250:
                label(img, txt, x1 - 24, y + 6, _fade_in(tt, 1.2 + i * 0.6), 60, (16, 16, 18), anchor="r")
            else:
                label(img, txt, x1 + 30, y + 6, _fade_in(tt, 1.2 + i * 0.6), 60, col, anchor="l")
    if big_:
        label(img, big_, W / 2, 940, _fade_in(tt, big_t if big_t is not None else 2.2), 90, big_col)
    return img


# ---------------------------------------------------------------- 18. one bore with traffic both ways; then two
def tubes(t, dur, mode="one", t0=0.2):
    img = _cached("rockface_t", lambda: _rock_face(61))
    tt = t - t0
    def bore(y, a=1.0, lab=None, col=YELLOW):
        ov = img.copy()
        cv2.rectangle(ov, (0, int(y - 70)), (W, int(y + 70)), ASPH, -1)
        cv2.line(ov, (0, int(y - 70)), (W, int(y - 70)), col, 4)
        cv2.line(ov, (0, int(y + 70)), (W, int(y + 70)), col, 4)
        _blend(img, ov, a)
    if mode == "one":
        y = H / 2
        bore(y)
        for x in range(0, W, 70):
            cv2.line(img, (x, int(y)), (x + 36, int(y)), YELLOW, 4)
        for i in range(5):
            x = (tt * 260 + i * 420) % (W + 200) - 100
            topcar(img, x, y + 34, 0.0, 1.5, (196, 196, 200), lights=True)
            x2 = W - ((tt * 260 + i * 420 + 210) % (W + 200) - 100)
            topcar(img, x2, y - 34, math.pi, 1.5, (150, 40, 36), lights=True)
        label(img, "UN SOLO TUBO", W / 2, 200, _fade_in(tt, 0.2), 70, YELLOW)
        label(img, "LOS QUE IBAN SE CRUZABAN DE FRENTE CON LOS QUE VENÍAN", W / 2, 880, _fade_in(tt, 0.8), 44, WHITE)
    else:
        k = ease_out(prog(tt, 0.4, 0.8))
        bore(380)
        bore(700, k, col=CYAN_)
        for i in range(5):
            x = W - ((tt * 300 + i * 420) % (W + 200) - 100)
            topcar(img, x, 380, math.pi, 1.5, (150, 40, 36), lights=True)
            if k > 0.9:
                x2 = (tt * 300 + i * 420 + 200) % (W + 200) - 100
                topcar(img, x2, 700, 0.0, 1.5, (196, 196, 200), lights=True)
        label(img, "EISENHOWER · 1973", W / 2, 250, _fade_in(tt, 0.2), 54, YELLOW, box=(0, 0, 0))
        label(img, "EDWIN C. JOHNSON · DICIEMBRE DE 1979", W / 2, 840, _fade_in(tt, 0.9), 54, CYAN_, box=(0, 0, 0))
    _tag(img, "ESQUEMA · VISTO DESDE ARRIBA")
    return img


# ---------------------------------------------------------------- 19. the exit before the portal (top view)
def _exit_paths():
    main = np.stack([np.linspace(-100, 1560, 120), np.full(120, 700.0)], 1)
    t_ = np.linspace(0, 1, 120)
    # exit ramp: leaves the right lane at x≈700 and curves up and away to the top right (US 6)
    ex = np.stack([lerp(700, 1500, t_), 760 - 0 * t_], 1)
    ex[:, 1] = 760 - 520 * (t_ ** 1.6)
    ex[:, 0] = 700 + 900 * t_ - 160 * t_ ** 3
    return main, ex


def exit_(t, dur, mode="rule", t0=0.2):
    """rule: cars go into the tunnel, the tanker takes the exit and climbs (no hazmat in the tunnel);
    end: the last scene, a truck taking the exit while you go under."""
    img = _cached("slope", _slope_bg)
    tt = t - t0
    main, ex = _exit_paths()
    _road_band(img, ex, 60, center=False)
    ov = img.copy()
    cv2.rectangle(ov, (-10, 610), (1560, 790), ASPH, -1)
    _blend(img, ov, 1.0)
    for y in (612, 788):
        cv2.line(img, (0, y), (1560, y), (230, 230, 226), 4)
    for x in range(0, 1560, 80):
        cv2.line(img, (x, 700), (x + 44, 700), (230, 230, 226), 4)
    # portal: concrete face and the dark mouth on the right
    cv2.rectangle(img, (1560, 560), (1700, 840), CONC_DK, -1)
    cv2.rectangle(img, (1560, 610), (1700, 790), (10, 10, 12), -1)
    fill_poly(img, [[1700, 0], [W, 0], [W, H], [1700, H]], ROCK)
    label(img, "TÚNEL", 1630, 520, 0.9, 44, WHITE)
    label(img, "US 6 · LOVELAND PASS", 1240, 160, 0.9, 44, YELLOW, box=(0, 0, 0))
    label(img, "I-70", 200, 560, 0.9, 50, WHITE, box=(0, 0, 0))
    # cars into the tunnel
    for i in range(7):
        x = (tt * 240 + i * 260) % 1800 - 200
        if x > 1640:
            continue
        lane_y = 655 if i % 2 else 745
        topcar(img, x, lane_y, 0.0, 1.6, (196, 196, 200) if i % 3 else (60, 90, 150), lights=True)
    # the tanker taking the exit
    k = prog(tt, 0.3, max(2.5, dur - 0.8))
    d = float(np.r_[0, np.cumsum(np.hypot(*np.diff(ex, axis=0).T))][-1])
    if k <= 0.12:
        x = lerp(300, 700, k / 0.12)
        _semi(img, np.vstack([[[x - 400, 745]], [[x, 745]]]), 399, 1.4, (214, 214, 220), RED_)
    else:
        path = np.vstack([np.stack([np.linspace(300, 700, 30), np.full(30, 745.0)], 1), ex])
        dd = float(np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))][-1])
        _semi(img, path, lerp(400, dd - 60, (k - 0.12) / 0.88), 1.4, (214, 214, 220), RED_)
    if mode == "rule":
        label(img, "CON CARGA PELIGROSA NO SE ENTRA", W / 2 - 120, 960, _fade_in(tt, 0.6), 56, RED_, box=(0, 0, 0))
    else:
        label(img, "SUBE ÉL PARA QUE TÚ PUEDAS PASAR POR ABAJO", W / 2 - 120, 960, _fade_in(tt, 0.8), 52, YELLOW, box=(0, 0, 0))
    _tag(img, "ESQUEMA · VISTO DESDE ARRIBA")
    return img


# ---------------------------------------------------------------- 20. the 2013 spill running down the roadside
def spill(t, dur, t0=0.2):
    img = _sky()
    tt = t - t0
    xs = np.linspace(0, W, 400)
    gnd = np.where(xs < 1400, 300 + 0.40 * xs + 18 * np.sin(xs / 90.0), 860 + 18 * math.sin(1400 / 90.0))
    fill_poly(img, np.vstack([np.stack([xs, gnd], 1), [[W, H], [0, H]]]), ROCK)
    fill_poly(img, np.vstack([np.stack([xs, gnd], 1), np.stack([xs[::-1], gnd[::-1] + 36], 1)]), SNOW_SH)
    aa_poly(img, np.stack([xs, gnd - 4], 1), ASPH, 14)
    # the creek in the valley
    cv2.rectangle(img, (1380, 930), (W, 985), BLUE_, -1)
    label(img, "AGUA QUE BEBE LA CIUDAD", 1650, 800, _fade_in(tt, 2.2), 40, CYAN_, box=(0, 0, 0))
    # the tanker lying on the slope, near the top
    tx = 330
    ty = float(np.interp(tx, xs, gnd))
    ang = math.degrees(math.atan(0.40))
    layer = np.zeros((H, W, 3), np.uint8)
    tanker(layer, 600, 600, 1.2, 1, placard=True)
    M = cv2.getRotationMatrix2D((760, 600), -ang - 8, 1.0)
    M[0, 2] += tx - 760
    M[1, 2] += ty - 600 - 6
    lay = cv2.warpAffine(layer, M, (W, H))
    m = lay.max(axis=2) > 0
    img[m] = lay[m]
    k = ease_io(prog(tt, 0.6, 2.6))
    if k > 0:
        x0 = tx + 60
        x1 = lerp(x0, 1700, k)
        fx = np.linspace(x0, x1, 160)
        fy = np.interp(fx, xs, gnd) + 12
        aa_poly(img, np.stack([fx, fy], 1), FUEL, 10)
    label(img, "AGOSTO DE 2013", 1180, 150, _fade_in(tt, 0.1), 64, YELLOW)
    label(img, "≈ 6.000 GALONES DE COMBUSTIBLE, CUESTA ABAJO", 1180, 220, _fade_in(tt, 0.6), 44, WHITE)
    _tag(img)
    return img


# ---------------------------------------------------------------- 21. the 2016 fire system
def firesys(t, dur, mode="system", t0=0.2):
    """system: pipes along the tunnel, the water tank and heat sensors; car: a car fire, the system copes;
    tanker: a tanker fire, five times the heat the tunnel was built for: it cannot."""
    img = _cached("rockface_f", lambda: _rock_face(71))
    tt = t - t0
    yt, yb = 380, 820
    cv2.rectangle(img, (0, yt), (W, yb), (20, 20, 24), -1)
    cv2.rectangle(img, (0, yb), (W, yb + 30), ASPH, -1)
    for x in range(0, W, 300):
        _glow(img, x + 150, yt + 30, 60, (255, 214, 150), 0.25)
    k = ease_io(prog(tt, 0.2, 1.4)) if mode == "system" else 1.0
    cv2.line(img, (0, yt + 40), (int(W * k), yt + 40), (200, 60, 50), 10)
    for x in range(80, int(W * k), 160):
        cv2.line(img, (x, yt + 40), (x, yt + 60), (200, 60, 50), 6)
    for i, x in enumerate(range(160, W, 320)):
        on = (int(tt * 3) + i) % 3 == 0
        cv2.circle(img, (x, yt + 80), 10, (255, 90, 60) if on else (120, 60, 50), -1, cv2.LINE_AA)
    fire_x = 980
    spray = 0.0
    if mode == "system":
        label(img, "2016 · 25 MILLONES DE DÓLARES", W / 2, 120, _fade_in(tt, 0.1), 62, YELLOW)
        label(img, "≈ 2 MILLAS DE TUBERÍA", 360, yt + 130, _fade_in(tt, 0.8), 40, WHITE, anchor="l")
        label(img, "30.000 GALONES DE AGUA", 360, yt + 186, _fade_in(tt, 1.3), 40, WHITE, anchor="l")
        label(img, "SENSORES QUE DETECTAN EL CALOR", 360, yt + 242, _fade_in(tt, 1.8), 40, WHITE, anchor="l")
    else:
        if mode == "car":
            car_side(img, fire_x, yb, 1.6, (150, 40, 36))
            fh, fw = 120, 160
        else:
            tanker(img, fire_x - 200, yb, 1.5, 1)
            fh, fw = 420, 520
        from gfx20 import _flames
        _flames(img, fire_x - fw / 2, fire_x + fw / 2, yb - 30, fh * ease_out(prog(tt, 0.2, 0.8)), tt, n=16, a=0.95)
        spray = _fade_in(tt, 0.8)
        if spray > 0:
            ov = img.copy()
            for x in range(fire_x - 300, fire_x + 320, 60):
                for j in range(6):
                    yy = yt + 60 + ((tt * 300 + j * 60 + x) % 300)
                    cv2.line(ov, (x, int(yy)), (x + 6, int(yy + 22)), (170, 210, 240), 3, cv2.LINE_AA)
            _blend(img, ov, 0.7 * spray)
        if mode == "car":
            label(img, "SI SE QUEMA UN CARRO, AYUDA", W / 2, 140, _fade_in(tt, 0.6), 60, GREEN_)
        else:
            label(img, "CON UNA CISTERNA, NO PUEDE", W / 2, 140, _fade_in(tt, 0.8), 60, RED_)
            label(img, "HASTA 5 VECES EL CALOR QUE EL TÚNEL AGUANTA", W / 2, 960, _fade_in(tt, 1.4), 46, WHITE, box=(0, 0, 0))
    _tag(img)
    return img


# ---------------------------------------------------------------- 22. the red light and the tanker convoy (top view)
def convoy(t, dur, mode="red", t0=0.2):
    """red: you stop at the portal, the light turns red for everyone; pass: tankers with an escort go by in the empty
    lane and into the tunnel; swap: they go in and you stay outside."""
    img = _cached("slope", _slope_bg)
    tt = t - t0
    ov = img.copy()
    cv2.rectangle(ov, (-10, 560), (1640, 840), ASPH, -1)
    _blend(img, ov, 1.0)
    for y in (562, 838):
        cv2.line(img, (0, y), (1640, y), (230, 230, 226), 4)
    for x in range(0, 1640, 80):
        cv2.line(img, (x, 700), (x + 44, 700), (230, 230, 226), 4)
    cv2.rectangle(img, (1640, 500), (1780, 900), CONC_DK, -1)
    cv2.rectangle(img, (1640, 560), (1780, 840), (10, 10, 12), -1)
    fill_poly(img, [[1780, 0], [W, 0], [W, H], [1780, H]], ROCK)
    # the light
    lx, ly = 1560, 470
    cv2.rectangle(img, (lx - 26, ly - 70), (lx + 26, ly + 70), (20, 20, 22), -1)
    red_on = mode in ("red", "pass", "swap")
    cv2.circle(img, (lx, ly - 34), 20, (255, 50, 40) if red_on else (70, 30, 30), -1, cv2.LINE_AA)
    cv2.circle(img, (lx, ly + 34), 20, (60, 70, 60), -1, cv2.LINE_AA)
    if red_on:
        _glow(img, lx, ly - 34, 70, (255, 60, 40), 0.6)
    # the queue in the right lane (your car first, yellow outline)
    for i in range(7):
        x = 1400 - i * 150
        if mode == "red":
            x += 160 * (1 - ease_out(prog(tt, 0.2, 1.4)))
        topcar(img, x, 770, 0.0, 1.6, (196, 196, 200) if i else (60, 90, 150), brake=1.0, lights=True)
    label(img, "TÚ", 1400, 870, 0.9, 40, YELLOW)
    if mode == "red":
        label(img, "EL SEMÁFORO SE PONE EN ROJO PARA TODOS", W / 2 - 120, 140, _fade_in(tt, 0.6), 54, WHITE, box=(0, 0, 0))
    else:
        lane = np.stack([np.linspace(-600, 1760, 60), np.full(60, 630.0)], 1)
        u = prog(tt, 0.2, max(3.0, dur - 0.4))
        lead = lerp(200, 2700, u)
        # escort car with flashing lights, then three tankers
        p, a, _ = _at(lane, lead)
        if p[0] < 1700:
            topcar(img, p[0], p[1], 0.0, 1.6, (230, 230, 230))
            col = (255, 60, 40) if int(tt * 6) % 2 else (60, 120, 255)
            _glow(img, p[0], p[1], 40, col, 0.9)
        for j in range(3):
            s_ = lead - 220 - j * 420
            if s_ < 260:
                continue
            p, a, _ = _at(lane, s_)
            if p[0] > 1720:
                continue
            _semi(lane_img := img, lane, s_, 1.5, (214, 214, 220), RED_)
        if mode == "pass":
            label(img, "PASAN A TU LADO, CON ESCOLTA", W / 2 - 120, 140, _fade_in(tt, 0.4), 54, WHITE, box=(0, 0, 0))
        else:
            label(img, "ENTRAN ELLOS…", W / 2 - 120, 140, _fade_in(tt, 0.3), 60, WHITE, box=(0, 0, 0))
            label(img, "…Y EL QUE SE QUEDA AFUERA ERES TÚ", W / 2 - 120, 980, _fade_in(tt, 1.4), 56, YELLOW, box=(0, 0, 0))
    _tag(img, "RECREACIÓN · VISTO DESDE ARRIBA")
    return img


# ---------------------------------------------------------------- 23. one in five vehicles is a truck
def trucks5(t, dur, t0=0.2):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (22, 24, 30), (10, 10, 14))
    tt = t - t0
    for i in range(5):
        k = ease_out(prog(tt, 0.2 + i * 0.25, 0.4))
        x = 280 + i * 340
        if i == 2:
            tanker(img, x - 150, 620, 1.2 * k + 0.01, 1, a=k)
        else:
            car_side(img, x, 620, 2.0 * k + 0.01, (120, 124, 130), a=k)
    label(img, "1 DE CADA 5 VEHÍCULOS ES UN CAMIÓN", W / 2, 260, _fade_in(tt, 1.4), 64, WHITE)
    label(img, "Y LA MAYORÍA LLEVA COMBUSTIBLE", W / 2, 820, _fade_in(tt, 2.4), 54, YELLOW)
    return img

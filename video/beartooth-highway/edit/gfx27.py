"""Beartooth Highway (US 212, Montana - Wyoming): diagrams drawn in code for this episode.

The climb in section with its two thermometers, the switchbacks turned into an electrocardiogram, the road edge without
shoulder, the curve seen from above (looking at the line / at the exit), braking while leaned over, wind chill, oxygen, the
house that closes its far rooms, the pinky test, half a second in feet, the crash calendar, the 1930s brochure and the barrier."""
import json
import math
import os

import cv2
import numpy as np

from engine import H, RED, ROOT, W, WHITE, YELLOW, clamp, ease_back, ease_in, ease_io, ease_out, lerp, prog
from gfx2 import GREY, aa_poly, fill_poly, label, partial_line
from gfx19 import _arrow, _vgrad
from gfx20 import _glow
from gfx24 import topcar
from gfx26 import (ASPH, SNOW, SNOW_SH, _at, _blend, _cached, _fade_in, _hairpin_pts, _road_band, _snowfall, _stamp, _sub, _tag, _title, _x,
                   car_side)

TAG = "RECREACIÓN · ESQUEMA"
RED_ = (232, 64, 56)
ORANGE = (240, 150, 60)
GREEN_ = (90, 200, 120)
CYAN_ = (120, 200, 240)
BLUE_ = (90, 150, 220)
WARM = (236, 120, 60)
COLD = (90, 140, 210)
PAPER = (236, 226, 200)
INK = (44, 38, 32)
SKY1, SKY2 = (70, 120, 176), (176, 206, 226)
TUN1, TUN2 = (96, 104, 70), (70, 78, 54)
BG1, BG2 = (20, 24, 34), (34, 42, 58)


def _bg():
    def mk():
        img = np.zeros((H, W, 3), np.uint8)
        _vgrad(img, 0, H, BG1, BG2)
        return img
    return _cached("bt_bg", mk)


def _rot(pts, a, x, y):
    c, s = math.cos(a), math.sin(a)
    return [[x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c] for p in pts]


# ------------------------------------------------------------------ motorcycles
def topmoto(img, x, y, ang, s=1.0, col=(206, 60, 50), lean=0.0, a=1.0, brake=0.0):
    """Motorcycle and rider from above, nose at angle ang; lean (-1..1) shifts the rider sideways."""
    tgt = img if a >= 0.999 else img.copy()
    fill_poly(tgt, _rot([[-36 * s, -4 * s], [-14 * s, -5 * s], [-14 * s, 5 * s], [-36 * s, 4 * s]], ang, x, y), (14, 14, 16))
    fill_poly(tgt, _rot([[18 * s, -4 * s], [40 * s, -3 * s], [40 * s, 3 * s], [18 * s, 4 * s]], ang, x, y), (14, 14, 16))
    fill_poly(tgt, _rot([[-28 * s, -7 * s], [22 * s, -9 * s], [30 * s, 0], [22 * s, 9 * s], [-28 * s, 7 * s]], ang, x, y), col)
    fill_poly(tgt, _rot([[-34 * s, -13 * s], [-16 * s, -13 * s], [-16 * s, 13 * s], [-34 * s, 13 * s]], ang, x, y), (40, 40, 44))
    aa_poly(tgt, _rot([[15 * s, -19 * s], [20 * s, -8 * s], [20 * s, 8 * s], [15 * s, 19 * s]], ang, x, y), (30, 30, 34), max(2, int(4 * s)))
    d = lean * 7 * s
    aa_poly(tgt, _rot([[15 * s, -18 * s], [-2 * s, -12 * s + d], [-2 * s, 12 * s + d], [15 * s, 18 * s]], ang, x, y), (52, 56, 66), max(3, int(7 * s)))
    p = _rot([[-6 * s, d]], ang, x, y)[0]
    cv2.ellipse(tgt, (int(p[0]), int(p[1])), (int(11 * s), int(15 * s)), math.degrees(ang), 0, 360, (52, 56, 66), -1, cv2.LINE_AA)
    p = _rot([[4 * s, d * 1.2]], ang, x, y)[0]
    cv2.circle(tgt, (int(p[0]), int(p[1])), int(8.5 * s), (232, 232, 230), -1, cv2.LINE_AA)
    if tgt is not img:
        cv2.addWeighted(tgt, a, img, 1 - a, 0, dst=img)
    if brake > 0.01:
        p = _rot([[-37 * s, 0]], ang, x, y)[0]
        _glow(img, p[0], p[1], 34 * s, (255, 40, 40), 0.9 * brake * a)


def sidemoto(img, x, y, s=1.0, facing=1, col=(200, 58, 48), ang=0.0, a=1.0, rider=(46, 50, 60)):
    """Touring motorcycle with rider from the side; (x, y) = ground point under its middle, ang = slope (radians, + = climbs)."""
    tgt = img if a >= 0.999 else img.copy()
    f = 1 if facing >= 0 else -1

    def Q(pts):
        c, sn = math.cos(-ang * f), math.sin(-ang * f)
        return [[x + (f * px * c - (-py) * sn) * s, y + (f * px * sn + (-py) * c) * s] for px, py in pts]
    for wx in (-46, 46):
        q = Q([(wx, 18)])[0]
        cv2.circle(tgt, (int(q[0]), int(q[1])), int(18 * s), (16, 16, 18), -1, cv2.LINE_AA)
        cv2.circle(tgt, (int(q[0]), int(q[1])), int(11 * s), (120, 122, 128), max(1, int(2 * s)), cv2.LINE_AA)
    lw = max(2, int(5 * s))
    aa_poly(tgt, Q([(46, 18), (30, 62)]), (150, 152, 158), lw)
    aa_poly(tgt, Q([(-46, 18), (-6, 24)]), (110, 112, 118), lw)
    fill_poly(tgt, Q([(-14, 14), (18, 14), (22, 36), (-14, 38)]), (70, 72, 78))
    fill_poly(tgt, Q([(-52, 42), (-14, 38), (6, 44), (26, 44), (34, 60), (10, 62), (-8, 50), (-50, 50)]), col)
    fill_poly(tgt, Q([(-66, 34), (-40, 34), (-40, 58), (-66, 58)]), (44, 46, 52))
    fill_poly(tgt, Q([(28, 60), (40, 58), (34, 84), (28, 84)]), (150, 176, 196))
    aa_poly(tgt, Q([(-14, 52), (10, 40), (4, 18)]), rider, max(3, int(11 * s)))
    aa_poly(tgt, Q([(-16, 54), (-8, 88)]), rider, max(4, int(18 * s)))
    aa_poly(tgt, Q([(-8, 86), (10, 68), (28, 66)]), rider, max(3, int(8 * s)))
    q = Q([(-3, 107)])[0]
    cv2.circle(tgt, (int(q[0]), int(q[1])), int(12 * s), (234, 234, 232), -1, cv2.LINE_AA)
    q2 = Q([(5, 107)])[0]
    cv2.ellipse(tgt, (int(q2[0]), int(q2[1])), (int(6 * s), int(5 * s)), 0, 0, 360, (36, 40, 48), -1, cv2.LINE_AA)
    if tgt is not img:
        cv2.addWeighted(tgt, a, img, 1 - a, 0, dst=img)


def _therm(img, x, y, h, v, vmin, vmax, col, txt=None, a=1.0, size=64, side="r"):
    """Thermometer: bulb at (x, y), column h px tall, reading v."""
    k = clamp((v - vmin) / (vmax - vmin))
    cv2.line(img, (int(x), int(y)), (int(x), int(y - h)), (226, 230, 236), 34, cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), 34, (226, 230, 236), -1, cv2.LINE_AA)
    cv2.line(img, (int(x), int(y)), (int(x), int(y - h * k)), col, 18, cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), 25, col, -1, cv2.LINE_AA)
    for i in range(6):
        yy = y - h * (0.12 + 0.86 * i / 5)
        cv2.line(img, (int(x + 22), int(yy)), (int(x + 36), int(yy)), (150, 156, 166), 3, cv2.LINE_AA)
    if txt:
        dx = 64 if side == "r" else -64
        label(img, txt, x + dx, y - h * k, a, size, col, anchor="l" if side == "r" else "r")


# ------------------------------------------------------------------ 1. the climb in section
def _mount_y(x):
    """Ground line of the section: valley on the left, plateau on the right."""
    u = clamp((x - 360) / 1050.0)
    base = 930 - 560 * (u * u * (3 - 2 * u))
    return base + 9 * math.sin(x / 53.0) + 6 * math.sin(x / 21.0 + 1.0)


def _climb_bg():
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, SKY1, SKY2)
    far = [[0, H]] + [[x, 640 - 200 * math.exp(-((x - 900) / 420.0) ** 2) - 260 * math.exp(-((x - 1650) / 380.0) ** 2)
                       + 18 * math.sin(x / 47.0) + 10 * math.sin(x / 17.0)] for x in range(0, W + 20, 12)] + [[W, H]]
    fill_poly(img, far, (112, 138, 164))
    xs = list(range(0, W + 12, 10))
    fill_poly(img, [[0, H]] + [[x, _mount_y(x)] for x in xs] + [[W, H]], (92, 88, 80))
    # tundra on top, forest below
    rng = np.random.default_rng(4)
    for x in xs:
        y = _mount_y(x)
        cv2.line(img, (x, int(y)), (x + 10, int(_mount_y(x + 10))), TUN1 if x > 980 else (70, 96, 58), 14, cv2.LINE_AA)
    for _ in range(90):
        x = rng.uniform(0, 960)
        y = _mount_y(x) + rng.uniform(6, 60)
        h = rng.uniform(24, 46)
        fill_poly(img, [[x - h * 0.24, y], [x + h * 0.24, y], [x, y - h]], (44, 66, 46))
    for _ in range(16):
        x = rng.uniform(1100, W)
        y = _mount_y(x) + rng.uniform(14, 90)
        cv2.ellipse(img, (int(x), int(y)), (int(rng.uniform(24, 70)), int(rng.uniform(5, 12))), 0, 0, 360, SNOW, -1, cv2.LINE_AA)
    # the town
    for i, (x, w, h, c) in enumerate(((70, 60, 44, (150, 84, 66)), (140, 70, 58, (190, 170, 140)), (220, 56, 40, (120, 100, 90)), (286, 64, 50, (170, 120, 80)))):
        y = _mount_y(x + w / 2) + 6
        fill_poly(img, [[x, y], [x + w, y], [x + w, y - h], [x, y - h]], c)
        for k in range(3):
            cv2.rectangle(img, (int(x + 8 + k * w / 3.3), int(y - h + 12)), (int(x + 18 + k * w / 3.3), int(y - h + 24)), (250, 226, 160), -1)
    return img


def climb(t, dur, mode="temp", t0=0.2):
    """modes: temp (town 100 F, summit in the 50s), ft (5,000 ft of climb), trip (hot below, 45 F and wind above),
    snow (June: snow on the summit road, 90 F forecast in the valleys)."""
    img = _cached("climb", _climb_bg)
    tt = t - t0
    u = ease_io(prog(tt, 0.0, max(1.6, dur - 1.2)))
    x = lerp(330, 1420, u)
    path = np.array([[xx, _mount_y(xx) - 6] for xx in np.linspace(300, 1560, 160)])
    aa_poly(img, path, (40, 40, 44), 16)
    aa_poly(img, partial_line(path, (x - 300) / 1260), YELLOW, 7)
    a = math.atan2(_mount_y(x - 24) - _mount_y(x + 24), 48)
    sidemoto(img, x, _mount_y(x) - 6, 0.95, 1, ang=a)
    if mode == "snow":
        ov = img.copy()
        for xx in range(1120, W, 14):
            cv2.circle(ov, (xx, int(_mount_y(xx) + 6)), 22, SNOW, -1, cv2.LINE_AA)
        _blend(img, ov, _fade_in(tt, 0.3))
        _snowfall(img, t, 90, a=0.8, y1=520)
    lo = {"temp": (100, "100 °F"), "trip": (92, "SOL Y CALOR"), "snow": (90, "CASI 90 °F"), "ft": (None, None)}[mode]
    hi = {"temp": (54, "50 Y TANTOS °F"), "trip": (45, "45 °F"), "snow": (30, "3 PULGADAS DE NIEVE"), "ft": (None, None)}[mode]
    if lo[0] is not None:
        _therm(img, 120, 760, 300, lerp(20, lo[0], ease_out(prog(tt, 0.1, 0.8))), 0, 110, RED_)
        label(img, lo[1], 176, 480, _fade_in(tt, 0.4), 62, WHITE, anchor="l", box=(150, 40, 34))
        a2 = _fade_in(tt, 0.3 + max(1.0, dur * 0.42))
        if a2 > 0.02:
            ov = img.copy()
            _therm(ov, 1810, 560, 300, hi[0], 0, 110, CYAN_ if hi[0] > 32 else (200, 226, 250))
            _blend(img, ov, a2)
            label(img, hi[1], 1756, 170, a2, 62, WHITE, anchor="r", box=(30, 80, 130))
    label(img, "RED LODGE", 210, 1006, 1.0, 44, WHITE, box=(20, 22, 28))
    label(img, "5.500 PIES", 210, 1050, 1.0, 34, YELLOW)
    label(img, "LA CIMA", 1560, 470, 1.0, 44, WHITE, box=(20, 22, 28))
    label(img, "10.947 PIES", 1560, 518, 1.0, 34, YELLOW)
    if mode == "ft":
        a3 = _fade_in(tt, 0.5)
        yl, yh = _mount_y(300), _mount_y(1500)
        cv2.line(img, (980, int(yl)), (980, int(yl + (yh - yl) * ease_out(prog(tt, 0.3, 1.0)))), YELLOW, 6, cv2.LINE_AA)
        label(img, "MÁS DE 5.000 PIES", 700, 250, a3, 110, YELLOW, box=(18, 20, 26))
        label(img, "DE SUBIDA", 700, 340, a3, 60, WHITE, box=(18, 20, 26))
    if mode == "trip":
        aw = _fade_in(tt, dur * 0.55)
        for j in range(9):
            yy = 110 + j * 26
            xx = (1180 + j * 67 + t * 420) % 700 + 1150
            if aw > 0.05:
                cv2.line(img, (int(xx), yy), (int(xx + 90), yy), (236, 240, 246), 3, cv2.LINE_AA)
    _tag(img)
    return img


# ------------------------------------------------------------------ 2. switchbacks -> electrocardiogram
def _switch():
    p = np.array(json.load(open(os.path.join(ROOT, "work", "bt_lines.json")))["us212"])
    m = (p[:, 0] > -109.452) & (p[:, 0] < -109.385) & (p[:, 1] > 44.995) & (p[:, 1] < 45.075)
    q = p[m]
    x = (q[:, 0] - q[:, 0].min()) * math.cos(math.radians(45)) * 111.2
    y = (q[:, 1].max() - q[:, 1]) * 111.2
    d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    u = np.linspace(0, d[-1], 700)
    x, y = np.interp(u, d, x), np.interp(u, d, y)
    k = min(1500 / (x.max() - x.min()), 800 / (y.max() - y.min()))
    return np.stack([W / 2 + (x - (x.max() + x.min()) / 2) * k, 560 + (y - (y.max() + y.min()) / 2) * k], 1)


def _ekg_pts(n=700):
    xs = np.linspace(120, W - 120, n)
    y = np.zeros(n)
    beat = 230.0
    ph = ((xs - 120) % beat) / beat
    for c, wd, amp in ((0.18, 0.035, 34), (0.40, 0.012, -44), (0.45, 0.014, 300), (0.50, 0.014, -96), (0.70, 0.05, 58)):
        y += amp * np.exp(-((ph - c) / wd) ** 2)
    return np.stack([xs, 600 - y], 1)


def ekg(t, dur, t0=0.2, morph_t=None):
    img = _bg()
    for x in range(0, W, 48):
        cv2.line(img, (x, 0), (x, H), (32, 42, 50) if x % 240 else (44, 58, 66), 1)
    for y in range(0, H, 48):
        cv2.line(img, (0, y), (W, y), (32, 42, 50) if y % 240 else (44, 58, 66), 1)
    tt = t - t0
    A = _cached("switch", _switch)
    A = A[::-1] if A[0, 0] > A[-1, 0] else A
    B = _ekg_pts(len(A))
    mt = morph_t if morph_t is not None else dur * 0.48
    k = ease_io(prog(tt, mt, 1.1))
    P = A * (1 - k) + B * k
    dr = ease_io(prog(tt, 0.0, min(1.6, mt * 0.9)))
    q = partial_line(P, dr)
    col = tuple(int(lerp(a, b, k)) for a, b in zip(YELLOW, GREEN_))
    aa_poly(img, q, tuple(int(c * 0.35) for c in col), 16)
    aa_poly(img, q, col, 6)
    if dr < 1:
        _glow(img, q[-1][0], q[-1][1], 46, (255, 240, 180), 0.9)
    if k > 0.98:
        u = ((tt - mt - 1.1) * 0.45) % 1.0
        p = P[int(u * (len(P) - 1))]
        _glow(img, p[0], p[1], 60, (200, 255, 210), 1.0)
    label(img, "EL TRAZADO REAL, VISTO EN EL MAPA", W / 2, 90, _fade_in(tt, 0.1) * (1 - k), 56, WHITE)
    label(img, "PARECE UN ELECTROCARDIOGRAMA", W / 2, 90, k, 72, GREEN_)
    label(img, "TRAZADO: U.S. CENSUS BUREAU", W - 250, H - 44, 0.75, 30, GREY)
    return img


# ------------------------------------------------------------------ 3. hairpins stacked like a hose on a staircase
def _stack_bg():
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (124, 122, 96), (84, 88, 62))
    rng = np.random.default_rng(12)
    for _ in range(1200):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 6)
        g = rng.uniform(-22, 22)
        cv2.circle(img, (int(x), int(y)), int(r), (int(104 + g), int(104 + g), int(80 + g)), -1, cv2.LINE_AA)
    for yy in (330, 580, 830):
        for x in range(0, W, 26):
            cv2.line(img, (x, yy + int(6 * math.sin(x / 40))), (x + 26, yy + int(6 * math.sin((x + 26) / 40))), (64, 62, 48), 10, cv2.LINE_AA)
    return img


def _stack_path():
    ys = (960, 710, 460, 210)
    xl, xr = 470, 1450
    r = 125
    pts = [np.stack([np.linspace(-60, xr, 60), np.full(60, ys[0])], 1)]
    side = 1
    for i in range(3):
        cx = xr if side > 0 else xl
        cy = (ys[i] + ys[i + 1]) / 2
        th = np.linspace(math.pi / 2, -math.pi / 2, 50) * 1.0
        pts.append(np.stack([cx + side * r * np.cos(th), cy + r * np.sin(th)], 1))
        x1 = xl if side > 0 else xr
        if i == 2:
            x1 = -60 if side > 0 else W + 60
        pts.append(np.stack([np.linspace(cx, x1, 60), np.full(60, ys[i + 1])], 1))
        side = -side
    return np.vstack(pts)


def stack(t, dur, t0=0.1, txt="UNA HERRADURA ENCIMA DE OTRA", sub=None, moto=True):
    img = _cached("stack", _stack_bg)
    tt = t - t0
    P = _cached("stackp", _stack_path)
    k = ease_io(prog(tt, 0.0, max(1.4, dur * 0.7)))
    q = partial_line(P, k)
    if len(q) > 2:
        _road_band(img, np.asarray(q), 62)
        aa_poly(img, q, (236, 236, 232), 0) if False else None
    if moto and len(q) > 2:
        p, a, L = _at(np.asarray(q), 1e9)
        topmoto(img, p[0], p[1], a, 1.25)
    label(img, txt, W / 2, 585, _fade_in(tt, 0.4), 84, YELLOW, box=(18, 20, 24))
    if sub:
        label(img, sub, W / 2, 670, _fade_in(tt, 0.8), 46, WHITE, box=(18, 20, 24))
    _tag(img)
    return img


# ------------------------------------------------------------------ 4. the edge: no shoulder
def edge(t, dur, mode="line", t0=0.1):
    """Cross-section of the road at the edge. mode line: white line = end of the road; compare: usual highway vs here."""
    img = _cached("edge_bg", lambda: _climb_sky())
    tt = t - t0

    def slab(x0, x1, y, line_x, shoulder, a=1.0):
        rock = [[x0, H], [x0, y + 34], [x1, y + 34], [x1 + 16, y + 90], [x1 - 8, y + 190], [x1 + 30, y + 330], [x1 + 6, H]]
        fill_poly(img, rock, (92, 86, 78))
        aa_poly(img, [[x1, y + 34], [x1 + 16, y + 90], [x1 - 8, y + 190], [x1 + 30, y + 330], [x1 + 6, H]], (62, 58, 54), 8)
        fill_poly(img, [[x0, y], [x1, y], [x1, y + 36], [x0, y + 36]], (54, 54, 58))
        cv2.rectangle(img, (int(line_x - 14), int(y - 3)), (int(line_x + 14), int(y + 5)), (244, 244, 240), -1)
    if mode == "line":
        ex = 1180
        slab(0, ex + 10, 600, ex - 24, 0)
        sidebike = lerp(200, 520, ease_out(prog(tt, 0, max(1.5, dur * 0.8))))
        _rear(img, sidebike, 600, 1.75, 0.0)
        a = _fade_in(tt, 0.3)
        label(img, "LA RAYA BLANCA", ex - 60, 470, a, 60, WHITE, anchor="r", box=(18, 20, 26))
        _arrow(img, ex - 60, 510, ex - 26, 582, WHITE, 6, 22)
        a2 = _fade_in(tt, max(0.8, dur * 0.4))
        label(img, "Y EL VACÍO", 1560, 760, a2, 100, YELLOW)
        if a2 > 0.05:
            _arrow(img, 1560, 830, 1560, 980, YELLOW, 8, 34)
        label(img, "SIN ACOTAMIENTO · SIN BARANDAL", W / 2, 90, a, 70, YELLOW, box=(18, 20, 26))
    else:
        slab(0, 760, 640, 470, 1)
        fill_poly(img, [[486, 640], [760, 640], [760, 652], [486, 652]], (92, 92, 90))
        label(img, "CARRETERA NORMAL", 400, 180, 1.0, 62, WHITE, box=(18, 20, 26))
        label(img, "ACOTAMIENTO", 625, 560, _fade_in(tt, 0.3), 46, GREEN_, box=(18, 20, 26))
        img2 = img
        fill_poly(img2, [[1000, H], [1000, 640], [1500, 640], [1516, 720], [1496, 840], [1530, H]], (92, 86, 78))
        fill_poly(img2, [[1000, 640], [1500, 640], [1500, 676], [1000, 676]], (54, 54, 58))
        cv2.rectangle(img2, (1462, 637), (1490, 645), (244, 244, 240), -1)
        label(img, "LA BEARTOOTH", 1360, 180, 1.0, 62, YELLOW, box=(18, 20, 26))
        a2 = _fade_in(tt, 0.8)
        label(img, "NADA", 1660, 560, a2, 80, RED_, box=(18, 20, 26))
    _tag(img)
    return img


def _climb_sky():
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, SKY1, SKY2)
    fill_poly(img, [[900, H]] + [[x, 800 - 120 * math.exp(-((x - 1500) / 260.0) ** 2) + 14 * math.sin(x / 33.0)] for x in range(900, W + 20, 14)] + [[W, H]], (124, 150, 172))
    fill_poly(img, [[900, H]] + [[x, 940 + 20 * math.sin(x / 60.0)] for x in range(900, W + 20, 14)] + [[W, H]], (92, 118, 110))
    return img


def _rear_sprite():
    im = np.zeros((420, 300, 4), np.uint8)
    c = im[:, :, :3].copy()
    m = np.zeros((420, 300), np.uint8)

    def poly(p, col):
        fill_poly(c, p, col)
        cv2.fillPoly(m, [np.array(p, np.int32)], 255, cv2.LINE_AA)

    def circ(x, y, r, col):
        cv2.circle(c, (x, y), r, col, -1, cv2.LINE_AA)
        cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    poly([[136, 410], [164, 410], [166, 300], [134, 300]], (18, 18, 20))
    poly([[108, 312], [192, 312], [186, 250], [114, 250]], (190, 56, 46))
    poly([[70, 330], [112, 330], [112, 256], [70, 256]], (46, 48, 54))
    poly([[188, 330], [230, 330], [230, 256], [188, 256]], (46, 48, 54))
    poly([[136, 306], [164, 306], [164, 292], [136, 292]], (255, 70, 60))
    poly([[112, 262], [188, 262], [200, 150], [178, 122], [122, 122], [100, 150]], (52, 58, 72))
    poly([[104, 146], [72, 200], [48, 214], [58, 232], [92, 216], [122, 172]], (52, 58, 72))
    poly([[196, 146], [228, 200], [252, 214], [242, 232], [208, 216], [178, 172]], (52, 58, 72))
    poly([[30, 212], [96, 206], [96, 214], [30, 222]], (26, 26, 30))
    poly([[204, 206], [270, 212], [270, 222], [204, 214]], (26, 26, 30))
    circ(150, 88, 36, (232, 232, 230))
    poly([[126, 106], [174, 106], [168, 124], [132, 124]], (40, 44, 52))
    im[:, :, :3] = c
    im[:, :, 3] = m
    return im


def _rear(img, x, y, s=1.0, lean=0.0, a=1.0):
    """Motorcycle from behind, tyre touching (x, y), lean in radians (+ = to the right)."""
    sp = _cached("rear", _rear_sprite)
    c, sn = math.cos(lean), math.sin(lean)
    k = s * 0.62
    M = np.array([[k * c, -k * sn, x - k * (150 * c - 410 * sn)], [k * sn, k * c, y - k * (150 * sn + 410 * c)]], np.float32)
    # rotation is about the contact point: rows are screen x, y
    warp = cv2.warpAffine(sp, M, (W, H), flags=cv2.INTER_LINEAR)
    al = warp[:, :, 3:4].astype(np.float32) / 255 * a
    ys = np.where(al.max(axis=(1, 2)) > 0)[0]
    if len(ys) == 0:
        return
    r = slice(ys[0], ys[-1] + 1)
    img[r] = (img[r] * (1 - al[r]) + warp[r, :, :3] * al[r]).astype(np.uint8)


# ------------------------------------------------------------------ 5. the curve from above
RHW = 92.0          # half width of the road, px


def _curve_path(R=700.0, cx=640.0, cy=60.0):
    a = np.stack([np.linspace(-120, cx, 60), np.full(60, cy + R)], 1)
    th = np.linspace(math.pi / 2, 0, 160)
    b = np.stack([cx + R * np.cos(th), cy + R * np.sin(th)], 1)
    c = np.stack([np.full(60, cx + R), np.linspace(cy, cy - 700, 60)], 1)
    return np.vstack([a, b[1:], c[1:]])


def _offset(P, d):
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-6)[:, None]
    return P + np.stack([-T[:, 1], T[:, 0]], 1) * d       # +d = right-hand side of travel (screen y down)


def _curve_bg(R=700.0, cx=640.0, cy=60.0, flowers=True, seed=5):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (112, 120, 76), (92, 102, 64))
    rng = np.random.default_rng(seed)
    for _ in range(1500):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 6)
        g = rng.uniform(-20, 20)
        cv2.circle(img, (int(x), int(y)), int(r), (int(104 + g), int(112 + g), int(72 + g)), -1, cv2.LINE_AA)
    if flowers:
        cols = [(230, 200, 80), (196, 120, 190), (236, 236, 226), (150, 130, 210)]
        for _ in range(700):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            cv2.circle(img, (int(x), int(y)), int(rng.uniform(2, 4.5)), cols[int(rng.integers(4))], -1, cv2.LINE_AA)
    P = _curve_path(R, cx, cy)
    # the void beyond the right edge
    E = _offset(P, RHW + 12)
    void = np.vstack([E, [[W + 400, -900], [W + 400, H + 400], [-300, H + 400]]])
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.round(void * 8).astype(np.int32)], 255, cv2.LINE_AA, shift=3)
    deep = np.zeros((H, W, 3), np.uint8)
    dist = cv2.distanceTransform((mask > 127).astype(np.uint8), cv2.DIST_L2, 5)
    k = np.clip(dist / 420.0, 0, 1)[..., None]
    deep = (np.array([98, 92, 84], np.float32) * (1 - k) ** 2 + np.array([24, 40, 58], np.float32) * (1 - (1 - k) ** 2)).astype(np.uint8)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        d = dist[int(min(H - 1, y)), int(min(W - 1, x))]
        if d > 160:
            r = rng.uniform(3, 8)
            fill_poly(deep, [[x - r * 0.6, y + r], [x + r * 0.6, y + r], [x, y - r]], (26, 52, 50))
    for j in range(4):
        aa_poly(deep, _offset(P, RHW + 30 + j * 26), (70 - j * 8, 68 - j * 7, 64 - j * 5), 4)
    al = mask[..., None].astype(np.float32) / 255
    img = (img * (1 - al) + deep * al).astype(np.uint8)
    # asphalt and paint
    aa_poly(img, P, (30, 30, 32), int(2 * RHW + 14))
    aa_poly(img, P, ASPH, int(2 * RHW))
    for d in (-RHW + 10, RHW - 10):
        aa_poly(img, _offset(P, d), (240, 240, 236), 6)
    for d in (-5, 5):
        aa_poly(img, _offset(P, d), (232, 186, 60), 4)
    return img


def _cone(img, p, q, col, a, w=40):
    if a <= 0.02:
        return
    ov = img.copy()
    d = np.array(q, np.float64) - p
    n = np.array([-d[1], d[0]]) / max(1.0, np.hypot(*d))
    fill_poly(ov, [p, np.array(q) + n * w, np.array(q) - n * w], col)
    _blend(img, ov, 0.42 * a)
    cv2.line(img, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), col, 4, cv2.LINE_AA)
    cv2.circle(img, (int(q[0]), int(q[1])), 22, col, 5, cv2.LINE_AA)


def _fit(txt, size, maxw):
    """Bebas is about 0.40 em wide: shrink a label so that it fits in maxw px."""
    return int(min(size, maxw / max(1.0, 0.41 * len(txt))))


def gaze(t, dur, mode="line", t0=0.1, txt=None, sub=None, v0=0.0, v1=1.0):
    """modes: line (eyes on the white line: the bike follows and leaves the road), exit (eyes on the way out), soft (the empty
    gentle curve), empty_tight, wide (fingers asleep: drifts to the line and comes back), tight (2019: a tight left-hander, straight on)."""
    tight = mode in ("tight", "empty_tight")
    soft = mode in ("soft", "wide")
    geo = (330.0, 900.0, 390.0) if tight else (1500.0, 300.0, -760.0) if soft else (700.0, 640.0, 60.0)
    gk = 1 if tight else 2 if soft else 0
    img = _cached("curve%d" % gk, lambda: _curve_bg(*geo, flowers=not tight))
    P = _cached("curvep%d" % gk, lambda: _curve_path(*geo))
    tt = t - t0
    lane = _offset(P, 46)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(lane, axis=0).T))]
    L = d[-1]
    if mode in ("soft", "empty_tight"):
        a = _fade_in(tt, 0.2)
        if txt:
            label(img, txt, 560, 300, a, _fit(txt, 92, 980), YELLOW, box=(18, 20, 24))
        if sub:
            label(img, sub, 560, 394, _fade_in(tt, 0.7), _fit(sub, 50, 980), WHITE, box=(18, 20, 24))
        _tag(img, "ESQUEMA")
        return img
    s0, s1 = 260.0, (1420.0 if not tight else 1500.0)
    v = lerp(v0, v1, prog(tt, 0.0, max(1.6, dur - 0.4)))

    def pos(s):
        """Lateral offset along the arc for this mode (46 = centre of the lane)."""
        if mode in ("line",):
            k = clamp((s - 700) / 620.0)
            return 46 + 150 * k ** 1.7
        if mode == "tight":
            k = clamp((s - 960) / 330.0)
            return 46 + 210 * k ** 1.6
        if mode == "wide":
            k = clamp((s - 560) / 820.0)
            return 46 + 38 * math.sin(math.pi * k) ** 1.2
        return 46 - 12 * math.sin(math.pi * clamp((s - 600) / 900.0))

    def at(s):
        i = clamp(np.interp(s, d, np.arange(len(d))), 1, len(d) - 2)
        i0 = int(i)
        O = _offset(P, pos(s))
        O2 = _offset(P, pos(s + 14))
        j = min(len(P) - 1, int(np.interp(s + 14, d, np.arange(len(d)))) + 1)
        p = O[i0] * (1 - (i - i0)) + O[i0 + 1] * (i - i0)
        q = O2[j]
        return p, math.atan2(q[1] - p[1], q[0] - p[0])
    s = lerp(s0, s1, v)
    if tight:
        s = lerp(420, 1330, v)
    if soft:
        s = lerp(300, 1700, v)
    # the line it follows
    tr = np.array([at(x)[0] for x in np.linspace(s0 if not tight else 420, s, 40)])
    col = GREEN_ if mode in ("exit",) else ORANGE if mode == "wide" else RED_
    for i in range(0, len(tr) - 1, 2):
        cv2.line(img, (int(tr[i][0]), int(tr[i][1])), (int(tr[i + 1][0]), int(tr[i + 1][1])), col, 6, cv2.LINE_AA)
    p, a = at(s)
    off = pos(s) - (RHW + 12)
    fade = 1.0 - clamp(off / 60.0) if off > 0 else 1.0
    if mode == "line":
        q = _offset(P, RHW - 10)[min(len(P) - 1, int(np.interp(s + 250, d, np.arange(len(d)))))]
        _cone(img, p, q, YELLOW, _fade_in(tt, 0.4) * fade)
    elif mode == "exit":
        q = _offset(P, 30)[min(len(P) - 1, int(np.interp(min(s + 720, L - 420), d, np.arange(len(d)))))]
        _cone(img, p, q, GREEN_, _fade_in(tt, 0.3) * (1 - prog(tt, dur - 0.8, 0.4)))
    if fade > 0.02:
        topmoto(img, p[0], p[1], a, 1.5 * (0.7 + 0.3 * fade), lean=-0.6, a=fade)
    if fade < 0.4 and mode in ("line", "tight"):
        _x(img, p[0], p[1], 34, 1 - fade)
    if txt:
        label(img, txt, 560, 300, _fade_in(tt, 0.2), _fit(txt, 86, 980), col if mode != "wide" else YELLOW, box=(18, 20, 24))
    if sub:
        label(img, sub, 560, 390, _fade_in(tt, max(0.8, dur * 0.35)), _fit(sub, 48, 980), WHITE, box=(18, 20, 24))
    _tag(img)
    return img


# ------------------------------------------------------------------ 6. braking while leaned over
def brake(t, dur, mode="moto", t0=0.1):
    """moto: leaned -> brakes -> stands up and runs wide; car: brakes mid-curve, gets a fright and stays; before: slows first."""
    img = _cached("edge_bg", _climb_sky)
    tt = t - t0
    y = 760
    fill_poly(img, [[0, H], [0, y], [1330, y], [1346, y + 70], [1322, y + 180], [1350, H]], (92, 86, 78))
    fill_poly(img, [[0, y], [1330, y], [1330, y + 34], [0, y + 34]], (54, 54, 58))
    cv2.rectangle(img, (1282, y - 3), (1312, y + 6), (244, 244, 240), -1)
    if mode == "moto":
        k = ease_io(prog(tt, dur * 0.42, 0.7))
        lean = lerp(-0.62, 0.0, k)
        out = ease_in(prog(tt, dur * 0.42 + 0.4, max(1.0, dur * 0.45)))
        x = 620 + 830 * out
        yy = y + max(0.0, (x - 1330)) * 1.6
        _rear(img, x, yy, 1.95, lean + 0.35 * clamp((x - 1300) / 200), 1 - clamp((x - 1400) / 60))
        label(img, "INCLINADA", 420, 100, _fade_in(tt, 0.1) * (1 - k), 90, WHITE, box=(18, 20, 26))
        label(img, "FRENAZO: SE ENDEREZA…", 560, 100, k, 90, RED_, box=(18, 20, 26))
        label(img, "…Y SE VA DERECHO HACIA AFUERA", 660, 198, _fade_in(tt, dur * 0.42 + 0.8), 60, YELLOW, box=(18, 20, 26))
        if k > 0.1:
            _arrow(img, 760, 640, 760 + 330 * k, 640, RED_, 9, 34)
    elif mode == "car":
        k = ease_out(prog(tt, 0.2, max(1.4, dur * 0.6)))
        x = lerp(420, 1050, k)
        sh = 5 * math.sin(tt * 40) * (1 - k)
        _car_rear(img, x + sh, y, 2.2)
        label(img, "EN UN CARRO: UN SUSTO", 560, 200, _fade_in(tt, 0.1), 90, GREEN_, box=(18, 20, 26))
    else:
        k = ease_io(prog(tt, 0.2, max(1.4, dur * 0.7)))
        _rear(img, 640, y, 1.95, lerp(0.0, -0.5, k))
        label(img, "PRIMERO SE FRENA", 480, 90, _fade_in(tt, 0.1), 90, GREEN_, box=(18, 20, 26))
        label(img, "DESPUÉS SE INCLINA", 480, 198, _fade_in(tt, dur * 0.45), 90, YELLOW, box=(18, 20, 26))
    _tag(img)
    return img


def _car_rear(img, x, y, s):
    P = lambda u, v: [x + u * s, y - v * s]
    for u in (-60, 42):
        fill_poly(img, [P(u, 0), P(u + 20, 0), P(u + 20, 26), P(u, 26)], (18, 18, 20))
    fill_poly(img, [P(-68, 14), P(68, 14), P(70, 62), P(-70, 62)], (70, 104, 150))
    fill_poly(img, [P(-58, 62), P(58, 62), P(44, 100), P(-44, 100)], (56, 86, 128))
    fill_poly(img, [P(-48, 66), P(48, 66), P(38, 94), P(-38, 94)], (36, 46, 58))
    for u in (-66, 48):
        fill_poly(img, [P(u, 44), P(u + 18, 44), P(u + 18, 56), P(u, 56)], (255, 70, 60))
        _glow(img, x + (u + 9) * s, y - 50 * s, 40 * s / 2, (255, 50, 40), 0.8)


# ------------------------------------------------------------------ 7. wind chill, 8. oxygen
def windchill(t, dur, t0=0.1, go=None):
    """45 F standing still; at 50 mph the skin feels 33 F (NWS formula: 32.8)."""
    img = _bg()
    tt = t - t0
    go = dur * 0.35 if go is None else go
    k = ease_io(prog(tt, go, 1.6))
    mph = 50 * k
    for j in range(26):
        yy = 210 + (j * 83) % 700
        sp = 300 + (j * 71) % 500
        xx = W - ((j * 211 + t * sp * (0.15 + 3.0 * k)) % (W + 300))
        if k > 0.02:
            cv2.line(img, (int(xx), yy), (int(xx + 60 + 160 * k), yy), (70, 100, 130), 3, cv2.LINE_AA)
    # speedometer
    cx, cy, r = 560, 640, 250
    cv2.circle(img, (cx, cy), r + 18, (12, 14, 18), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r + 18, (120, 126, 138), 5, cv2.LINE_AA)
    for m in range(0, 81, 10):
        a = math.radians(210 - 240 * m / 80)
        p0, p1 = (cx + (r - 30) * math.cos(a), cy - (r - 30) * math.sin(a)), (cx + r * math.cos(a), cy - r * math.sin(a))
        cv2.line(img, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), WHITE, 5, cv2.LINE_AA)
        label(img, str(m), cx + (r - 64) * math.cos(a), cy - (r - 64) * math.sin(a), 1.0, 36, (200, 204, 212))
    a = math.radians(210 - 240 * mph / 80)
    cv2.line(img, (cx, cy), (int(cx + (r - 48) * math.cos(a)), int(cy - (r - 48) * math.sin(a))), RED_, 10, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), 18, RED_, -1, cv2.LINE_AA)
    label(img, "{:.0f} MPH".format(mph), cx, cy + 150, 1.0, 76, YELLOW)
    # felt temperature (NWS wind chill, valid above 3 mph)
    felt = 45.0 if mph < 3 else min(45.0, 35.74 + 0.6215 * 45 - 35.75 * mph ** 0.16 + 0.4275 * 45 * mph ** 0.16)
    col = tuple(int(lerp(c0, c1, k)) for c0, c1 in zip(GREEN_, (130, 190, 250)))
    _therm(img, 1240, 860, 520, felt, 10, 60, col)
    label(img, "{:.0f} °F".format(felt), 1560, 520, 1.0, 190, col)
    label(img, "PARADO" if k < 0.5 else "LO QUE SIENTE LA PIEL", 1560, 360, 1.0, 54, WHITE)
    yy = 860 - 520 * (32 - 10) / 50.0
    cv2.line(img, (1180, int(yy)), (1360, int(yy)), CYAN_, 4, cv2.LINE_AA)
    label(img, "CONGELACIÓN: 32", 1380, yy + 6, _fade_in(tt, go + 1.0), 40, CYAN_, anchor="l")
    label(img, "EL VIENTO LO HACES TÚ AL AVANZAR", W / 2, 110, _fade_in(tt, 0.1), 66, WHITE)
    label(img, "FÓRMULA DEL SERVICIO METEOROLÓGICO DE EE. UU.", W - 330, H - 44, 0.75, 30, GREY)
    return img


def oxygen(t, dur, t0=0.1):
    img = _bg()
    tt = t - t0
    rng = np.random.default_rng(8)
    k = ease_io(prog(tt, 0.5, 1.4))
    for side, (x0, ttl, sub) in enumerate(((300, "EN LA PLAYA", "0 PIES"), (1080, "EN LA CIMA", "10.947 PIES"))):
        cv2.rectangle(img, (x0, 260), (x0 + 540, 840), (14, 18, 26), -1)
        cv2.rectangle(img, (x0, 260), (x0 + 540, 840), (110, 118, 130), 4, cv2.LINE_AA)
        pts = [(x0 + 45 + 75 * (i % 7), 310 + 80 * (i // 7)) for i in range(42 + 7)]
        gone = set(rng.permutation(len(pts))[:len(pts) // 3].tolist()) if side else set()
        for i, (px, py) in enumerate(pts):
            dx, dy = 8 * math.sin(t * 2 + i), 8 * math.cos(t * 1.7 + i * 2)
            c = CYAN_
            if i in gone:
                if k > 0.98:
                    cv2.circle(img, (int(px + dx), int(py + dy)), 20, (52, 60, 72), 2, cv2.LINE_AA)
                    continue
                c = tuple(int(v * (1 - k) + 40 * k) for v in CYAN_)
            cv2.circle(img, (int(px + dx), int(py + dy)), 22, c, -1, cv2.LINE_AA)
        label(img, ttl, x0 + 270, 200, 1.0, 68, WHITE if not side else YELLOW)
        label(img, sub, x0 + 270, 890, 1.0, 44, GREY)
    label(img, "UN TERCIO MENOS DE OXÍGENO", W / 2, 980, _fade_in(tt, 1.0), 84, YELLOW)
    label(img, "EL QUE ENTRA EN CADA RESPIRACIÓN", W / 2, 100, _fade_in(tt, 0.1), 50, WHITE)
    return img


# ------------------------------------------------------------------ 9. the old house and the body
def _house_bg():
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (16, 22, 40), (44, 58, 86))
    cv2.rectangle(img, (0, 930), (W, H), (206, 216, 230), -1)
    fill_poly(img, [[330, 330], [960, 110], [1590, 330]], (70, 56, 50))
    aa_poly(img, [[300, 340], [960, 104], [1620, 340]], (222, 230, 240), 26)
    cv2.rectangle(img, (380, 330), (1540, 940), (112, 86, 66), -1)
    return img


ROOMS = [(400, 350, 740, 620), (760, 350, 1160, 620), (1180, 350, 1520, 620), (400, 640, 740, 920), (760, 640, 1160, 920), (1180, 640, 1520, 920)]


def house(t, dur, t0=0.1, order=(0, 2, 1, 3, 5), step=None):
    img = _cached("house", _house_bg)
    tt = t - t0
    step = step or max(0.35, (dur - 1.8) / 6)
    for i, (x0, y0, x1, y1) in enumerate(ROOMS):
        k = ease_io(prog(tt, 0.5 + order.index(i) * step, 0.5)) if i in order else 0.0
        warm = np.array([206, 150, 92], np.float32)
        cold = np.array([44, 66, 104], np.float32)
        c = warm * (1 - k) + cold * k
        cv2.rectangle(img, (x0, y0), (x1, y1), tuple(int(v) for v in c), -1)
        if i in order:
            # a door that closes
            cx = (x0 + x1) // 2
            w = int(90 * k)
            cv2.rectangle(img, (cx - 45, y1 - 170), (cx + 45, y1), (28, 24, 24), -1)
            if w > 2:
                cv2.rectangle(img, (cx - 45, y1 - 170), (cx - 45 + w, y1), (128, 92, 62), -1)
                cv2.circle(img, (cx - 45 + max(8, w - 14), y1 - 84), 6, (230, 200, 120), -1, cv2.LINE_AA)
            if k > 0.6:
                cv2.line(img, (x0 + 26, y0 + 40), (x0 + 60, y0 + 40), (190, 214, 240), 3, cv2.LINE_AA)
    # the living room keeps the stove
    x0, y0, x1, y1 = ROOMS[4]
    cv2.rectangle(img, (x0 + 60, y1 - 130), (x0 + 160, y1 - 10), (30, 30, 32), -1)
    cv2.rectangle(img, (x0 + 98, y0), (x0 + 122, y1 - 130), (40, 40, 44), -1)
    cv2.rectangle(img, (x0 + 78, y1 - 104), (x0 + 142, y1 - 50), (255, 170, 60), -1)
    _glow(img, x0 + 110, y1 - 76, 260 + 12 * math.sin(t * 9), (255, 190, 90), 0.7)
    n = 2 + int(3 * prog(tt, 0.5, step * 5))
    for j in range(n):
        px = x0 + 206 + j * 42
        cv2.circle(img, (px, y1 - 92), 15, (54, 40, 34), -1, cv2.LINE_AA)
        fill_poly(img, [[px - 20, y1 - 8], [px + 20, y1 - 8], [px + 15, y1 - 74], [px - 15, y1 - 74]], (54, 40, 34))
    _snowfall(img, t, 120, a=0.7)
    label(img, "SE CERRABAN LOS CUARTOS DEL FONDO", W / 2, 52, _fade_in(tt, 0.3), 62, WHITE)
    label(img, "LA SALA", 960, 690, 1.0, 46, YELLOW)
    _tag(img, "ESQUEMA")
    return img


def _body_mask():
    m = np.zeros((H, W), np.uint8)
    cx = 960
    cv2.circle(m, (cx, 210), 78, 255, -1, cv2.LINE_AA)
    cv2.line(m, (cx, 280), (cx, 330), 255, 56, cv2.LINE_AA)
    cv2.fillPoly(m, [np.array([[cx - 150, 340], [cx + 150, 340], [cx + 120, 700], [cx - 120, 700]], np.int32)], 255, cv2.LINE_AA)
    for s in (-1, 1):
        cv2.circle(m, (cx + s * 140, 370), 44, 255, -1, cv2.LINE_AA)
        cv2.line(m, (cx + s * 150, 380), (cx + s * 270, 560), 255, 70, cv2.LINE_AA)
        cv2.line(m, (cx + s * 270, 560), (cx + s * 400, 690), 255, 56, cv2.LINE_AA)
        cv2.circle(m, (cx + s * 425, 716), 44, 255, -1, cv2.LINE_AA)
        for a in (-0.35, 0.05, 0.45, 0.85):
            ex, ey = cx + s * (425 + 82 * math.cos(a)), 716 + 82 * math.sin(a)
            cv2.line(m, (cx + s * 430, 720), (int(ex), int(ey)), 255, 20, cv2.LINE_AA)
        cv2.line(m, (cx + s * 62, 690), (cx + s * 76, 1100), 255, 100, cv2.LINE_AA)
    return m


def body(t, dur, t0=0.1, mode="cool"):
    """The chest and head keep the heat; the hands lose it little by little."""
    img = _bg()
    m = _cached("body", _body_mask)
    tt = t - t0
    k = ease_io(prog(tt, 0.6, max(1.8, dur * 0.6)))
    yy, xx = _cached("body_xy", lambda: np.stack(np.mgrid[0:H, 0:W].astype(np.float32)))
    d = np.minimum(np.hypot((xx - 960) / 1.0, (yy - 440) / 1.5), np.hypot(xx - 960, yy - 210) * 1.2)
    r = lerp(900, 250, k)
    h = np.clip(1.15 - d / r, 0, 1)[..., None]
    c = np.array(COLD, np.float32) * (1 - h) + np.array(WARM, np.float32) * h
    al = (m.astype(np.float32) / 255)[..., None]
    img = (img * (1 - al) + c * al).astype(np.uint8)
    beat = 0.5 + 0.5 * math.sin(t * 6.5)
    _glow(img, 960, 440, 170 + 26 * beat, (255, 190, 120), 0.75)
    for s in (-1, 1):      # blood going back to the chest
        for j in range(5):
            u = (j / 5 + t * 0.35) % 1.0
            px, py = lerp(960 + s * 400, 960 + s * 150, u), lerp(690, 400, u)
            if k > 0.15:
                cv2.circle(img, (int(px), int(py)), 9, (250, 90, 80), -1, cv2.LINE_AA)
    label(img, "PECHO Y CABEZA", 960, 60, _fade_in(tt, 0.2), 62, YELLOW)
    a2 = _fade_in(tt, 1.0)
    label(img, "LAS MANOS SE QUEDAN SIN SANGRE CALIENTE", 960, 880, a2, 60, CYAN_, box=(18, 20, 26))
    if a2 > 0.05:
        for s in (-1, 1):
            cv2.circle(img, (960 + s * 440, 730), int(118 + 6 * beat), CYAN_, 5, cv2.LINE_AA)
    _tag(img, "ESQUEMA")
    return img


# ------------------------------------------------------------------ 10. hands: the pinky test, the zip
def _hand(img, cx, cy, s, touch=0.0, col=(222, 176, 146), shake=0.0, t=0.0, bend=None):
    """Open right palm facing us; touch 0..1 brings the thumb and the little finger together."""
    j = shake * 5 * math.sin(t * 38)
    out = tuple(int(c * 0.62) for c in col)
    bend = touch if bend is None else bend
    X = lambda u, v: (int(cx + (u) * s + j), int(cy + v * s))
    fingers = [((-78, -40), (-96, -250), 46), ((-26, -56), (-32, -300), 50), ((30, -56), (34, -284), 48)]
    pb = (84, -34)
    pt = (lerp(116, 74, bend), lerp(-212, -120, bend))
    pm = (lerp(100, 116, bend), lerp(-124, -118, bend))
    tb = (-104, 70)
    tm = (lerp(-176, -84, touch), lerp(10, 6, touch))
    tp = (lerp(-228, 44, touch), lerp(-74, -96, touch))
    for pas, grow in ((0, 10), (1, 0)):
        c = out if pas == 0 else col
        cv2.ellipse(img, X(0, 60), (int((126 + grow / 2) * s), int((140 + grow / 2) * s)), 0, 0, 360, c, -1, cv2.LINE_AA)
        cv2.line(img, X(0, 150), X(0, 420), c, int((150 + grow) * s), cv2.LINE_AA)
        for b, e, w in fingers:
            cv2.line(img, X(*b), X(*e), c, int((w + grow) * s), cv2.LINE_AA)
        cv2.line(img, X(*pb), X(*pm), c, int((42 + grow) * s), cv2.LINE_AA)
        cv2.line(img, X(*pm), X(*pt), c, int((40 + grow) * s), cv2.LINE_AA)
    for pas, grow in ((0, 10), (1, 0)):
        c = out if pas == 0 else col
        cv2.line(img, X(*tb), X(*tm), c, int((62 + grow) * s), cv2.LINE_AA)
        cv2.line(img, X(*tm), X(*tp), c, int((52 + grow) * s), cv2.LINE_AA)
    return X(*tp)


def pinky(t, dur, mode="ok", t0=0.1, sub="PARA · ABRÍGATE · ESPERA", title="LA PRUEBA DE LOS 2 SEGUNDOS"):
    """ok: thumb touches the little finger (warm hand); cold: it does not get there; both: side by side."""
    img = _bg()
    tt = t - t0
    if mode in ("ok", "both"):
        cx = 960 if mode == "ok" else 560
        cyc = 0.5 - 0.5 * math.cos(clamp((tt - 0.4) % 2.0 / 1.6) * 2 * math.pi)
        p = _hand(img, cx, 640, 1.35 if mode == "ok" else 1.1, ease_io(cyc))
        if cyc > 0.85:
            _glow(img, p[0], p[1], 120, (150, 255, 170), 0.9)
    if mode in ("cold", "both"):
        cx = 960 if mode == "cold" else 1360
        cyc = 0.45 * (0.5 - 0.5 * math.cos(clamp((tt - 0.3) % 2.4 / 2.2) * 2 * math.pi))
        _hand(img, cx, 640, 1.35 if mode == "cold" else 1.1, cyc, (150, 172, 204), 1.0, t, bend=cyc * 0.5)
        _snowfall(img, t, 60, a=0.35)
    if mode == "ok":
        label(img, title, W / 2, 80, _fade_in(tt, 0.1), 80, YELLOW, box=(18, 20, 26))
        label(img, "PULGAR CON MEÑIQUE, LA MISMA MANO", W / 2, 1000, _fade_in(tt, 0.7), 60, WHITE, box=(18, 20, 26))
    elif mode == "cold":
        label(img, "SI NO PUEDES, EL FRÍO YA GANÓ", W / 2, 80, _fade_in(tt, 0.1), 84, CYAN_, box=(18, 20, 26))
        label(img, sub, W / 2, 1000, _fade_in(tt, dur * 0.45), 66, YELLOW, box=(18, 20, 26))
    else:
        label(img, "ABAJO", 560, 90, 1.0, 72, WHITE, box=(18, 20, 26))
        label(img, "EN LA CIMA", 1360, 90, 1.0, 72, CYAN_, box=(18, 20, 26))
    _tag(img, "ESQUEMA")
    return img


def zipper(t, dur, t0=0.1):
    """The zip of a jacket: the fingers slip off the pull tab three times."""
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = (46, 54, 68)
    for x in range(0, W, 7):
        cv2.line(img, (x, 0), (x, H), (43, 51, 64) if (x // 7) % 2 else (50, 58, 73), 3)
    tt = t - t0
    cyc = 1.5
    n = int(tt // cyc)
    ph = (tt % cyc) / cyc
    up = ease_out(clamp(ph / 0.35)) * (1 - ease_in(clamp((ph - 0.45) / 0.2)))
    y = 800 - 60 * up * (1 if n < 3 else 0.4)
    for yy in range(-10, H, 26):
        op = clamp((y - yy) / 700.0) * 170 if yy < y else 0
        for s in (-1, 1):
            cv2.rectangle(img, (int(960 + s * op - (0 if s > 0 else 26)), yy), (int(960 + s * op + (26 if s > 0 else 0)), yy + 14), (176, 180, 188), -1)
        if op > 2:
            cv2.rectangle(img, (int(960 - op + 1), yy - 6), (int(960 + op - 1), yy + 20), (150, 60, 50), -1)
    fill_poly(img, [[925, y - 40], [995, y - 40], [984, y + 44], [936, y + 44]], (206, 208, 214))
    cv2.line(img, (960, int(y + 40)), (960, int(y + 150)), (190, 192, 198), 22, cv2.LINE_AA)
    # gloved fingers
    grab = clamp(ph / 0.12) * (1 - clamp((ph - 0.42) / 0.12))
    fx = 960 + 120 * (1 - grab) + 5 * math.sin(t * 34)
    fy = y + 118 + 60 * clamp((ph - 0.42) / 0.3)
    for k, (dx, dy, c) in enumerate(((34, -26, (150, 170, 200)), (30, 26, (140, 160, 190)))):
        cv2.line(img, (int(fx + dx + 330), int(fy + dy * 4 + 90)), (int(fx + dx), int(fy + dy)), tuple(int(v * 0.6) for v in c), 84, cv2.LINE_AA)
        cv2.line(img, (int(fx + dx + 330), int(fy + dy * 4 + 90)), (int(fx + dx), int(fy + dy)), c, 72, cv2.LINE_AA)
        cv2.ellipse(img, (int(fx + dx + 6), int(fy + dy - 4)), (24, 17), 14 if k == 0 else 28, 0, 360, (206, 218, 236), -1, cv2.LINE_AA)
    label(img, "LOS DEDOS NO LO AGARRAN", W / 2, 110, _fade_in(tt, 0.2), 84, YELLOW, box=(18, 20, 26))
    lab = "INTENTO " + str(min(3, n + 1))
    label(img, lab, 380, 520, 1.0, 72, WHITE, box=(18, 20, 26))
    _tag(img)
    return img


# ------------------------------------------------------------------ 11. half a second
def halfsec(t, dur, t0=0.1):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, 700, SKY1, SKY2)
    cv2.rectangle(img, (0, 700), (W, H), (60, 60, 64), -1)
    cv2.rectangle(img, (0, 690), (W, 704), (226, 226, 222), -1)
    tt = t - t0
    ft = 38.0                                  # px per foot
    x0 = 210
    k = prog(tt, 0.5, max(1.2, dur * 0.35))
    # school bus: 35 ft long, sits behind as a ruler
    a = _fade_in(tt, max(1.2, dur * 0.42))
    if a > 0.02:
        ov = img.copy()
        bx0, bx1, yb = x0, x0 + 35 * ft, 672
        cv2.rectangle(ov, (int(bx0), yb - 300), (int(bx1 - 150), yb - 40), (236, 176, 40), -1)
        fill_poly(ov, [[bx1 - 150, yb - 40], [bx1, yb - 40], [bx1, yb - 150], [bx1 - 60, yb - 170], [bx1 - 150, yb - 260]], (236, 176, 40))
        for j in range(9):
            cv2.rectangle(ov, (int(bx0 + 40 + j * 118), yb - 270), (int(bx0 + 130 + j * 118), yb - 180), (50, 64, 80), -1)
        for yy in (yb - 150, yb - 110):
            cv2.line(ov, (int(bx0), yy), (int(bx1 - 150), yy), (30, 30, 30), 6)
        for wx in (bx0 + 250, bx1 - 190):
            cv2.circle(ov, (int(wx), yb - 36), 54, (22, 22, 24), -1, cv2.LINE_AA)
            cv2.circle(ov, (int(wx), yb - 36), 24, (150, 150, 154), -1, cv2.LINE_AA)
        _blend(img, ov, a)
        label(img, "CASI UN AUTOBÚS ESCOLAR", (bx0 + bx1) / 2, yb - 350, a, 66, WHITE, box=(18, 20, 26))
    dist = 36.7 * k
    x = x0 + dist * ft
    cv2.line(img, (x0, 900), (int(x), 900), YELLOW, 10, cv2.LINE_AA)
    for xx in (x0, x):
        cv2.line(img, (int(xx), 874), (int(xx), 926), YELLOW, 8, cv2.LINE_AA)
    sidemoto(img, x - 60, 850, 1.5)
    label(img, "{:.0f} PIES".format(dist), (x0 + max(x, x0 + 300)) / 2, 980, 1.0, 100, YELLOW)
    label(img, "MEDIO SEGUNDO DE MÁS · A 50 MPH", W / 2, 90, _fade_in(tt, 0.1), 76, WHITE, box=(18, 20, 26))
    _tag(img, "ESQUEMA")
    return img


# ------------------------------------------------------------------ 12. calendar of crashes
def calendar(t, dur, mode="full", t0=0.1):
    """Motorcycle crashes in the area in 2026: May 0, June 0, July 7. mode maju: only May and June."""
    img = _bg()
    tt = t - t0
    cols = ((330, "MAYO", 0, "NIEVE EN LA ORILLA", CYAN_), (960, "JUNIO", 0, "NIEVE EN LA ORILLA", CYAN_), (1590, "JULIO", 7, "SOL Y FLORES", RED_))
    jt = max(1.0, dur * 0.35) if mode == "full" else (0.2 if mode == "july" else 99.0)
    for i, (x, m, n, sub, c) in enumerate(cols):
        a = _fade_in(tt, 0.05 + i * 0.25) if i < 2 else _fade_in(tt, min(jt, 0.5) if mode != "maju" else 0.5)
        if a <= 0.02:
            continue
        ov = img.copy()
        cv2.rectangle(ov, (x - 260, 230), (x + 260, 830), (238, 234, 224), -1)
        cv2.rectangle(ov, (x - 260, 230), (x + 260, 350), c, -1)
        for hx in (-130, 130):
            cv2.line(ov, (x + hx, 200), (x + hx, 262), (90, 94, 102), 14, cv2.LINE_AA)
        _blend(img, ov, a)
        label(img, m, x, 292, a, 90, WHITE)
        if n == 0:
            label(img, "0", x, 590, a, 330, (70, 74, 84))
        else:
            k = prog(tt, jt, 1.5)
            v = int(round(7 * k)) if mode != "maju" else 0
            if mode != "maju":
                label(img, str(v), x, 590, 1.0, 330 + int(40 * math.sin(math.pi * min(1, k * 1.01))), RED_)
            else:
                label(img, "?", x, 590, a, 330, (150, 150, 156))
        label(img, sub, x, 780, a, 42, (90, 90, 96))
    label(img, "CHOQUES DE MOTO EN LA ZONA · 2026", W / 2, 100, _fade_in(tt, 0.05), 70, WHITE)
    label(img, "SEGÚN LA PATRULLA DE WYOMING · US 212 Y WY 296", W / 2, 920, _fade_in(tt, 0.4), 44, GREY)
    return img


# ------------------------------------------------------------------ 13. the reasons board
NAMES = ("LA CURVA", "EL FRÍO", "EL PUEBLO", "LA CONFIANZA")


def _ico(img, i, x, y, s, col):
    if i == 0:
        th = np.linspace(math.pi, 0, 30)
        P = np.vstack([[[x - 34 * s, y + 46 * s]], np.stack([x + 34 * s * np.cos(th), y - 10 * s - 34 * s * np.sin(th)], 1), [[x + 34 * s, y + 46 * s]]])
        aa_poly(img, P, col, int(18 * s))
    elif i == 1:
        for k in range(3):
            a = k * math.pi / 3
            c, sn = math.cos(a), math.sin(a)
            cv2.line(img, (int(x - 48 * s * c), int(y - 48 * s * sn)), (int(x + 48 * s * c), int(y + 48 * s * sn)), col, int(7 * s), cv2.LINE_AA)
            for e in (-1, 1):
                for b in (-0.5, 0.5):
                    px, py = x + e * 30 * s * c, y + e * 30 * s * sn
                    cv2.line(img, (int(px), int(py)), (int(px + e * 18 * s * math.cos(a + b)), int(py + e * 18 * s * math.sin(a + b))), col, int(5 * s), cv2.LINE_AA)
    elif i == 2:
        for dx, h in ((-44, 50), (0, 72), (40, 44)):
            fill_poly(img, [[x + (dx - 18) * s, y + 46 * s], [x + (dx + 18) * s, y + 46 * s], [x + (dx + 18) * s, y + (46 - h) * s], [x + dx * s, y + (46 - h - 18) * s], [x + (dx - 18) * s, y + (46 - h) * s]], col)
    else:
        cv2.circle(img, (int(x), int(y - 26 * s)), int(22 * s), col, -1, cv2.LINE_AA)
        cv2.ellipse(img, (int(x), int(y + 50 * s)), (int(44 * s), int(46 * s)), 0, 180, 360, col, -1, cv2.LINE_AA)


def board(t, dur, mode="bet", t0=0.1, focus=None, notes=None, step=0.7, title=None, times=None):
    """Scoreboard of the reasons. mode bet: three cards + a hidden fourth; result: verdict under each card (notes = {i: (txt, color)})."""
    img = _bg()
    tt = t - t0
    notes = notes or {}
    n = 4
    for i in range(n):
        x = 300 + i * 440
        a = _fade_in(tt, 0.05 + (i * step if mode == "bet" else i * 0.08))
        hidden = i == 3 and not (mode == "all" or (focus == 3))
        if mode == "bet3" and i == 3:
            continue
        if mode == "bet3":
            x = 420 + i * 540
            a = _fade_in(tt, 0.05 + i * step)
        if times and i < len(times):
            a = _fade_in(tt, times[i])
        if a <= 0.02:
            continue
        on = focus is None or focus == i or i in notes
        ov = img.copy()
        cv2.rectangle(ov, (x - 190, 300), (x + 190, 760), (44, 54, 74) if on else (28, 34, 46), -1)
        cv2.rectangle(ov, (x - 190, 300), (x + 190, 760), YELLOW if (focus == i) else (110, 120, 138), 6 if focus == i else 3, cv2.LINE_AA)
        c = WHITE if on else (104, 112, 126)
        if hidden:
            label(ov, "?", x, 480, 1.0, 230, YELLOW)
        else:
            _ico(ov, i, x, 470, 1.7, YELLOW if focus == i else c)
        label(ov, NAMES[i] if not hidden else "LA CUARTA", x, 690, 1.0, 62, c)
        _blend(img, ov, a)
        if i in notes:
            txt, col = notes[i]
            a2 = _fade_in(tt, 0.5 if focus == i else 0.1)
            for q, ln in enumerate(txt.split("|")):
                label(img, ln, x, 820 + q * 54, a2, 44, col)
    ttl = {"bet": "HAZ TU APUESTA", "bet3": "TRES RAZONES", "result": "TU APUESTA", "all": "JULIO LAS JUNTA TODAS"}[mode]
    label(img, title or ttl, W / 2, 150, _fade_in(tt, 0.05), _fit(title or ttl, 110, 1600), YELLOW)
    return img


# ------------------------------------------------------------------ 14. the brochure, the barrier, the snow wall, the signs
def brochure(t, dur, t0=0.1, txt_t=0.9):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (74, 52, 36), (48, 34, 26))
    for y in range(0, H, 130):
        cv2.line(img, (0, y), (W, y), (40, 28, 20), 4)
    tt = t - t0
    k = ease_out(prog(tt, 0.0, 0.6))
    x0, y0, x1, y1 = 560, int(lerp(1200, 70, k)), 1360, int(lerp(2200, 1040, k))
    cv2.rectangle(img, (x0 + 16, y0 + 18), (x1 + 16, y1 + 18), (22, 16, 12), -1)
    cv2.rectangle(img, (x0, y0), (x1, y1), PAPER, -1)
    cv2.rectangle(img, (x0 + 22, y0 + 22), (x1 - 22, y1 - 22), (150, 60, 44), 5, cv2.LINE_AA)
    # poster-style mountain with a zig-zag road
    px0, py0, px1, py1 = x0 + 50, y0 + 170, x1 - 50, y0 + 620
    if py0 < H:
        sub = img[max(0, py0):min(H, py1), px0:px1]
        sub[:] = (236, 190, 110)
        X = lambda u, v: [px0 + u * (px1 - px0), py0 + v * (py1 - py0)]
        cv2.circle(img, tuple(int(v) for v in X(0.76, 0.24)), 46, (250, 232, 180), -1, cv2.LINE_AA)
        fill_poly(img, [X(0, 1), X(0, 0.62), X(0.2, 0.34), X(0.34, 0.5), X(0.56, 0.1), X(0.78, 0.5), X(1, 0.36), X(1, 1)], (78, 104, 120))
        fill_poly(img, [X(0.47, 0.26), X(0.56, 0.1), X(0.645, 0.255), X(0.6, 0.24), X(0.56, 0.3), X(0.52, 0.23)], (240, 240, 232))
        fill_poly(img, [X(0, 1), X(0, 0.8), X(0.3, 0.62), X(0.6, 0.74), X(1, 0.6), X(1, 1)], (64, 92, 66))
        aa_poly(img, [X(0.1, 1.0), X(0.5, 0.9), X(0.2, 0.8), X(0.6, 0.72), X(0.36, 0.62), X(0.62, 0.52), X(0.48, 0.42), X(0.58, 0.32)], (240, 226, 190), 9)
    if y0 < 900:
        label(img, "BEARTOOTH HIGHWAY", (x0 + x1) / 2, y0 + 100, 1.0, 84, (150, 60, 44), box=PAPER)
        a = _fade_in(tt, txt_t)
        label(img, "«LA CARRETERA MÁS SEGURA", (x0 + x1) / 2, y0 + 700, a, 62, INK, box=PAPER)
        label(img, "DE CUALQUIER REGIÓN MONTAÑOSA»", (x0 + x1) / 2, y0 + 775, a, 52, INK, box=PAPER)
        label(img, "RED LODGE, MONTANA · AÑOS 30", (x0 + x1) / 2, y0 + 880, _fade_in(tt, txt_t + 0.4), 40, (150, 60, 44), box=PAPER)
    _tag(img, "RECREACIÓN DEL FOLLETO")
    return img


MES = ("ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC")


def barrier(t, dur, mode="closed", t0=0.1, txt=None):
    """The gate: seven months down, five up (open roughly from the end of May to mid October)."""
    img = _cached("edge_bg", _climb_sky)
    tt = t - t0
    snow = mode == "closed"
    cv2.rectangle(img, (0, 780), (W, H), (214, 222, 232) if snow else (96, 104, 72), -1)
    fill_poly(img, [[620, H], [1300, H], [1040, 780], [900, 780]], (180, 190, 204) if snow else ASPH)
    if not snow:
        aa_poly(img, [[960, H], [968, 780]], YELLOW, 6)
    ang = 0.0 if snow else lerp(0.0, 1.25, ease_io(prog(tt, 0.3, 1.2)))
    px, py = 470, 700
    cv2.rectangle(img, (px - 34, py - 60), (px + 34, py + 210), (92, 96, 104), -1)
    Lb = 1010
    for j in range(10):
        r0, r1 = Lb * j / 10, Lb * (j + 1) / 10
        c, s = math.cos(ang), -math.sin(ang)
        q = [[px + r0 * c + 17 * s, py + r0 * s - 17 * c], [px + r1 * c + 17 * s, py + r1 * s - 17 * c],
             [px + r1 * c - 17 * s, py + r1 * s + 17 * c], [px + r0 * c - 17 * s, py + r0 * s + 17 * c]]
        fill_poly(img, q, RED_ if j % 2 == 0 else (244, 244, 240))
    cv2.circle(img, (px, py), 26, (60, 62, 70), -1, cv2.LINE_AA)
    if snow:
        _snowfall(img, t, 140, a=0.9)
    closed = {0, 1, 2, 3, 4, 10, 11} if False else {0, 1, 2, 3, 10, 11, 9}
    for i, m in enumerate(MES):
        a = _fade_in(tt, 0.1 + i * 0.05)
        x = 150 + i * 147
        c = (52, 84, 128) if i in closed else GREEN_
        if a > 0.02:
            cv2.rectangle(img, (x - 64, 70), (x + 64, 170), tuple(int(v * a) for v in c), -1)
            label(img, m, x, 118, a, 52, WHITE)
    label(img, txt or ("7 MESES CERRADA" if snow else "5 MESES: LA ÚNICA BARRERA ERES TÚ"), W / 2, 260, _fade_in(tt, 0.5), 92, WHITE if snow else YELLOW, box=(18, 20, 26))
    _tag(img, "ESQUEMA")
    return img


def snowwall(t, dur, t0=0.1):
    """Snow left by the plows on both sides of the road, against a two-storey house."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (60, 112, 172), (170, 204, 228))
    tt = t - t0
    k = ease_out(prog(tt, 0.1, 1.1))
    g = 930
    cv2.rectangle(img, (0, g), (W, H), (62, 62, 66), -1)
    rng = np.random.default_rng(2)
    top = lambda x: g - 700 * k + 16 * math.sin(x / 60.0) + 9 * math.sin(x / 23.0)
    fill_poly(img, [[0, g]] + [[x, top(x)] for x in range(0, 841, 14)] + [[860, g]], SNOW)
    for j in range(12):
        yy = g - 700 * k * (j + 0.5) / 12
        aa_poly(img, [[x, yy + 6 * math.sin(x / 40.0 + j)] for x in range(0, 850, 30)], SNOW_SH, 3)
    sidemoto(img, 470, g + 44, 0.95)
    # two-storey house at the same scale (about 25 ft)
    a = _fade_in(tt, 0.7)
    if a > 0.02:
        ov = img.copy()
        cv2.rectangle(ov, (1120, g - 440), (1640, g), (190, 160, 120), -1)
        fill_poly(ov, [[1080, g - 440], [1380, g - 620], [1680, g - 440]], (110, 62, 50))
        for r in (0, 1):
            for c in range(3):
                cv2.rectangle(ov, (1170 + c * 160, g - 400 + r * 210), (1260 + c * 160, g - 290 + r * 210), (60, 80, 104), -1)
        cv2.rectangle(ov, (1340, g - 160), (1420, g), (96, 60, 44), -1)
        cv2.line(ov, (860, g - 700), (1760, g - 700), YELLOW, 4, cv2.LINE_AA)
        _blend(img, ov, a)
        label(img, "UNA CASA DE DOS PISOS", 1230, g + 80, a, 56, WHITE)
    label(img, "LA NIEVE JUNTO A LA CARRETERA", 430, 130, _fade_in(tt, 0.2), 62, YELLOW, box=(18, 20, 26))
    _tag(img)
    return img


def signs(t, dur, t0=0.1, mode="gps", gps_t=None):
    """Two closed-road signs against a phone that says the road is open."""
    img = _cached("edge_bg", _climb_sky)
    tt = t - t0
    cv2.rectangle(img, (0, 860), (W, H), (120, 124, 108), -1)
    fill_poly(img, [[300, H], [1500, H], [1010, 860], [900, 860]], ASPH)
    for i, x in enumerate((330, 830)):
        k = ease_back(prog(tt, 0.1 + i * 0.5, 0.45))
        if k <= 0.02:
            continue
        w, h = 210 * k, 120 * k
        cy = 560
        for s in (-1, 1):
            cv2.line(img, (int(x + s * 120), cy), (int(x + s * 120), 900), (110, 112, 118), 12, cv2.LINE_AA)
        cv2.rectangle(img, (int(x - w), int(cy - h)), (int(x + w), int(cy + h)), (244, 244, 240), -1)
        cv2.rectangle(img, (int(x - w + 10), int(cy - h + 10)), (int(x + w - 10), int(cy + h - 10)), (24, 24, 26), 5, cv2.LINE_AA)
        label(img, "ROAD", x, cy - 42, clamp(k), 84, (24, 24, 26), box=(244, 244, 240))
        label(img, "CLOSED", x, cy + 42, clamp(k), 84, (24, 24, 26), box=(244, 244, 240))
    a = _fade_in(tt, gps_t if gps_t is not None else max(1.2, dur * 0.4))
    if a > 0.02 and mode == "gps":
        ov = img.copy()
        cv2.rectangle(ov, (1270, 170), (1710, 970), (16, 16, 18), -1)
        cv2.rectangle(ov, (1290, 210), (1690, 930), (206, 222, 206), -1)
        for j in range(5):
            cv2.line(ov, (1290, 300 + j * 140), (1690, 250 + j * 150), (236, 240, 236), 12, cv2.LINE_AA)
        aa_poly(ov, [[1400, 920], [1420, 760], [1560, 660], [1450, 540], [1580, 420], [1520, 320]], (52, 110, 220), 18)
        cv2.rectangle(ov, (1290, 210), (1690, 330), (40, 130, 70), -1)
        _blend(img, ov, a)
        label(img, "RUTA ABIERTA", 1490, 272, a, 62, WHITE)
        label(img, "EL NAVEGADOR", 1490, 110, a, 58, YELLOW, box=(18, 20, 26))
    label(img, "2 LETREROS", 580, 330, _fade_in(tt, 0.3), 84, WHITE, box=(18, 20, 26))
    _tag(img)
    return img


# ------------------------------------------------------------------ 15. how many ride: May vs July; seven; the morning of 30 July
def crowd(t, dur, mode="both", t0=0.1):
    img = _bg()
    tt = t - t0
    rows = (("MAYO", 5, CYAN_, 250), ("JULIO", 60, YELLOW, 520)) if mode == "both" else (("JULIO", 60, YELLOW, 420),)
    for r, (m, n, c, y) in enumerate(rows):
        label(img, m, 210, y + 60, 1.0, 96, c)
        k = prog(tt, 0.2 + r * max(0.8, dur * 0.25), 1.4)
        for i in range(int(n * k)):
            sidemoto(img, 440 + (i % 15) * 96, y + 60 + (i // 15) * 108, 0.62, col=c)
    label(img, "MÁS MOTOS, MÁS CHOQUES" if mode == "both" else "", W / 2, 110, _fade_in(tt, max(1.0, dur * 0.5)), 88, RED_)
    label(img, "PROPORCIÓN ILUSTRATIVA: NO HAY CONTEO DE MOTOS", W - 420, H - 44, 0.75, 30, GREY)
    return img


def seven(t, dur, t0=0.1, txt="SIETE EN UN MES", sub="TANTOS COMO EN TODO SU PEOR AÑO"):
    img = _bg()
    tt = t - t0
    for i in range(7):
        k = prog(tt, 0.1 + i * 0.13, 0.25)
        x = 300 + i * 220
        if k <= 0:
            continue
        cv2.circle(img, (x, 540), int(96 * ease_back(k)), (150, 40, 36), -1, cv2.LINE_AA)
        sidemoto(img, x, 592, 0.95 * clamp(k), col=(240, 236, 226), rider=(30, 30, 34))
    label(img, txt, W / 2, 250, _fade_in(tt, 0.1), 130, YELLOW)
    label(img, sub, W / 2, 780, _fade_in(tt, 1.0), 70, WHITE)
    return img


def morning(t, dur, upto=4, t0=0.1, hold=0):
    """30 July 2026, what the patrol and the sheriff reported. upto = how many marks, hold = marks already there at t = 0."""
    img = _bg()
    tt = t - t0
    ev = [("POR LA MAÑANA", "UNA MOTO SE SALE", RED_), ("MÁS DE 50 MINUTOS", "REANIMACIÓN", ORANGE), ("11:15", "ATERRIZA EL HELICÓPTERO", CYAN_), ("11:22", "PASA AL FORENSE", WHITE)]
    xs = (280, 760, 1220, 1660)
    n = 0
    for i in range(upto):
        n = i + 1
    k = lerp(xs[max(0, hold - 1)] if hold else 120, xs[upto - 1] + 60, ease_io(prog(tt, 0.0, max(1.0, dur * 0.45))))
    cv2.line(img, (120, 560), (1800, 560), (70, 78, 92), 8, cv2.LINE_AA)
    cv2.line(img, (120, 560), (int(k), 560), YELLOW, 10, cv2.LINE_AA)
    for i in range(n):
        a = 1.0 if i < hold else clamp((k - xs[i]) / 40.0 + 0.4)
        if a <= 0.02:
            continue
        cv2.circle(img, (xs[i], 560), 26, ev[i][2], -1, cv2.LINE_AA)
        label(img, ev[i][0], xs[i], 440 if i % 2 == 0 else 690, a, 76, ev[i][2])
        label(img, ev[i][1], xs[i], 366 if i % 2 == 0 else 764, a, 46, WHITE)
    label(img, "JUEVES 30 DE JULIO DE 2026", W / 2, 140, 1.0, 84, YELLOW)
    label(img, "SEGÚN LA PATRULLA DE WYOMING", W / 2, 960, _fade_in(tt, 0.3), 40, GREY)
    return img


def three(t, dur, times=(0.2, 1.4, 2.6), t0=0.0, title="LO QUE HACEN LOS QUE YA LA CONOCEN", rows=None):
    img = _bg()
    tt = t - t0
    rows = rows or ("GUANTES GRUESOS DESDE EL PUEBLO", "FRENAR ANTES DE LA CURVA, NUNCA DENTRO", "MIRAR A LA SALIDA, NO A LA RAYA")
    label(img, title, W / 2, 150, _fade_in(tt, 0.0), 72, WHITE)
    for i, s in enumerate(rows):
        n = str(i + 1)
        k = ease_out(prog(tt, times[i], 0.45))
        if k <= 0.02:
            continue
        y = 360 + i * 210
        x = lerp(-300, 330, k)
        cv2.circle(img, (int(x), y), 70, YELLOW, -1, cv2.LINE_AA)
        label(img, n, x, y + 4, 1.0, 100, (24, 24, 28))
        label(img, s, x + 120, y, k, 82, WHITE, anchor="l")
    return img


# ------------------------------------------------------------------ 16. hands that go numb, breath, police lights, no signal
def _puff(img, x, y, r, a):
    ov = img.copy()
    cv2.circle(ov, (int(x), int(y)), int(r), (226, 234, 244), -1, cv2.LINE_AA)
    _blend(img, ov, a)


def breath(t, dur, t0=0.1, sub_t=None):
    """Blowing on two cold hands."""
    img = _bg()
    tt = t - t0
    _hand(img, 1240, 640, 1.05, 0.12, (160, 178, 206), 0.8, t, bend=0.3)
    img[:, :W // 2] = img[:, W // 2:][:, ::-1].copy()
    n = int(tt / 1.3) if tt > 0 else 0
    ph = clamp((tt - n * 1.3) / 1.2)
    for j in range(7):
        q = clamp(ph * 1.25 - j * 0.05)
        if q > 0:
            _puff(img, 960 + (j - 3) * 90 * q, 1000 - 640 * q + 30 * math.sin(j * 2.1), 40 + 90 * q, 0.30 * (1 - q))
    label(img, "TE SOPLAS LAS MANOS", W / 2, 90, _fade_in(tt, 0.1), 90, CYAN_, box=(18, 20, 26))
    if sub_t is not None:
        label(img, "LAS METES BAJO LOS BRAZOS", W / 2, 990, _fade_in(tt, sub_t), 62, WHITE, box=(18, 20, 26))
    _tag(img, "ESQUEMA")
    return img


def fingers(t, dur, times=(0.0, 1.6, 3.0), t0=0.1):
    """First they hurt, then they stop hurting, and one thinks he got used to it."""
    img = _bg()
    tt = t - t0
    k = ease_io(prog(tt, times[1] - 0.2, 0.9))
    col = tuple(int(lerp(a, b, k)) for a, b in zip((226, 150, 124), (128, 142, 164)))
    _hand(img, 640, 640, 1.3, 0.05, col, 0.0, t)
    beat = (0.5 + 0.5 * math.sin(t * 9)) * (1 - k)
    if beat > 0.02:
        for px, py in ((515, 315), (598, 250), (684, 270), (790, 365), (345, 545)):
            _glow(img, px, py, 80, (255, 60, 50), 0.9 * beat)
    for i, (s, c) in enumerate((("DUELEN", RED_), ("DEJAN DE DOLER", WHITE), ("«YA ME ACOSTUMBRÉ»", CYAN_))):
        a = _fade_in(tt, times[i])
        label(img, s, 1000, 360 + i * 180, a, 96, c, anchor="l")
    _tag(img, "ESQUEMA")
    return img


def cops(img, t, dur, t0=0.0, x=0.5, y=0.42):
    """Overlay: red and blue flashes of a patrol car behind."""
    p = (t * 2.6) % 1.0
    r = 1.0 if p < 0.22 or 0.30 < p < 0.42 else 0.0
    b = 1.0 if 0.5 < p < 0.72 or 0.80 < p < 0.92 else 0.0
    if r:
        _glow(img, W * x - 130, H * y, 420, (255, 40, 40), 0.85)
    if b:
        _glow(img, W * x + 130, H * y, 420, (60, 90, 255), 0.95)
    return img


def nosignal(img, t, dur, t0=0.2):
    """Overlay: phone bars crossed out."""
    k = ease_back(prog(t - t0, 0.0, 0.4))
    if k <= 0.02:
        return img
    x0, y0 = W / 2 - 150 * k, 560
    ov = img.copy()
    cv2.rectangle(ov, (int(W / 2 - 230 * k), int(y0 - 300 * k)), (int(W / 2 + 230 * k), int(y0 + 60 * k)), (18, 20, 26), -1)
    _blend(img, ov, 0.75)
    for i in range(4):
        h = (60 + 50 * i) * k
        cv2.rectangle(img, (int(x0 + i * 80 * k), int(y0 - h)), (int(x0 + i * 80 * k + 52 * k), int(y0)), (120, 126, 138), -1)
    cv2.line(img, (int(W / 2 - 170 * k), int(y0 + 20 * k)), (int(W / 2 + 170 * k), int(y0 - 250 * k)), RED_, 16, cv2.LINE_AA)
    return img

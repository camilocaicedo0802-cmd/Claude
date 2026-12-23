"""Highway 17: diagrams drawn in code for this episode (all schematic, labelled ESQUEMA or RECREACIÓN).

The Valley Surprise curve seen from above (the median wall, almost no shoulder, the scraped inner face, the
pinball crash), the reverse camber in cross-section, shoulder vs wall, the three-lane road and its suicide lane,
the Laurel Curve median gap (the turn, the crash, the barrier, the U-turn, the puma tunnel), "one in N" icon rows,
the 2019 rain calendar, the four causes, the simulator study, the memorial sign, the half-staff flag, the New
Year's Eve scene with flares, the EFD T-shirt, the traffic camera overlay and the registration fee.
"""
import math

import cv2
import numpy as np

from engine import H, W, WHITE, YELLOW, clamp, ease_in, ease_io, ease_out, ease_back, lerp, prog
from gfx import background
from gfx2 import GREY, aa_poly, fill_poly, label
from gfx19 import _arrow, _vgrad
from gfx20 import _blend_poly, _glow, _tag

RED_ = (232, 64, 56)
ORANGE = (236, 128, 40)
GREEN_ = (90, 200, 120)
BLUE_ = (110, 170, 220)
BOX = (18, 18, 20)
ASPH = (58, 58, 62)
ASPH_WET = (40, 44, 50)
CONC = (176, 174, 166)
CONC_DK = (118, 116, 110)
FOREST = (34, 52, 36)
FOREST_HI = (52, 76, 50)
DIRT = (92, 80, 62)
LINE_W = (226, 226, 220)
LINE_Y = (226, 190, 60)
CAR_COLS = [(196, 196, 200), (150, 40, 36), (60, 90, 150), (40, 40, 44), (120, 124, 130), (210, 200, 180), (70, 110, 80)]


# ------------------------------------------------------------------ small drawing helpers
def _rot(pts, ang, cx, cy):
    c, s = math.cos(ang), math.sin(ang)
    p = np.asarray(pts, np.float64)
    return np.stack([cx + p[:, 0] * c - p[:, 1] * s, cy + p[:, 0] * s + p[:, 1] * c], 1)


def topcar(img, x, y, ang, s=1.0, col=(196, 196, 200), brake=0.0, lights=False, a=1.0, truck=False):
    """Car seen from above, centred on (x, y), nose pointing at angle ang (radians, screen coords)."""
    tgt = img if a >= 0.999 else img.copy()
    L, Wd = (64 if truck else 44) * s, (24 if truck else 20) * s
    body = [[-L / 2, -Wd / 2], [L / 2 - 6 * s, -Wd / 2], [L / 2, -Wd / 2 + 5 * s], [L / 2, Wd / 2 - 5 * s], [L / 2 - 6 * s, Wd / 2],
            [-L / 2, Wd / 2]]
    fill_poly(tgt, _rot(body, ang, x, y), (12, 12, 14))
    inner = [[p[0] * 0.92, p[1] * 0.84] for p in body]
    fill_poly(tgt, _rot(inner, ang, x, y), col)
    if not truck:
        wind = [[L * 0.12, -Wd * 0.36], [L * 0.30, -Wd * 0.32], [L * 0.30, Wd * 0.32], [L * 0.12, Wd * 0.36]]
        fill_poly(tgt, _rot(wind, ang, x, y), (40, 50, 62))
        rear = [[-L * 0.34, -Wd * 0.34], [-L * 0.24, -Wd * 0.36], [-L * 0.24, Wd * 0.36], [-L * 0.34, Wd * 0.34]]
        fill_poly(tgt, _rot(rear, ang, x, y), (40, 50, 62))
    else:
        fill_poly(tgt, _rot([[L * 0.22, -Wd * 0.4], [L * 0.42, -Wd * 0.4], [L * 0.42, Wd * 0.4], [L * 0.22, Wd * 0.4]], ang, x, y), (40, 50, 62))
    if tgt is not img:
        cv2.addWeighted(tgt, a, img, 1 - a, 0, dst=img)
    c, s_ = math.cos(ang), math.sin(ang)
    if brake > 0.01:
        for side in (-1, 1):
            bx = x - c * L / 2 - s_ * side * Wd * 0.32
            by = y - s_ * L / 2 + c * side * Wd * 0.32
            _glow(img, bx, by, 26 * s * (0.6 + 0.4 * brake), (255, 40, 40), 0.85 * brake * a)
    if lights:
        for side in (-1, 1):
            hx = x + c * L / 2 + s_ * side * Wd * 0.3
            hy = y + s_ * L / 2 - c * side * Wd * 0.3
            _glow(img, hx, hy, 22 * s, (255, 244, 230), 0.7 * a)


def _spark(img, x, y, t, a=1.0, n=14, seed=0):
    rng = np.random.default_rng(seed + int(t * 30))
    for _ in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(8, 46)
        cv2.line(img, (int(x), int(y)), (int(x + math.cos(ang) * r), int(y + math.sin(ang) * r)), (255, 210, 90), 2, cv2.LINE_AA)
    _glow(img, x, y, 70, (255, 220, 120), 0.8 * a)


def _flash(img, a):
    if a > 0.01:
        cv2.addWeighted(np.full_like(img, 255), a, img, 1 - a, 0, dst=img)


def _forest(img, seed=3, col=FOREST, hi=FOREST_HI):
    img[:] = col
    rng = np.random.default_rng(seed)
    for _ in range(420):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(14, 46)
        c = tuple(int(v * rng.uniform(0.75, 1.2)) for v in hi)
        cv2.circle(img, (int(x), int(y)), int(r), c, -1, cv2.LINE_AA)
    img[:] = cv2.GaussianBlur(img, (0, 0), 1.2)


_CACHE = {}


def _bg_cached(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key].copy()


# ------------------------------------------------------------------ the Valley Surprise, from above
# A long right-hand curve going downhill (towards the valley) from top-left to bottom-right. Downhill lanes are on the
# inside; the median wall is on the driver's left, i.e. on the outside of the curve; the uphill lanes beyond it.
CX, CY = 700, 1470
R_SH0, R_SH1 = 905, 922            # downhill shoulder (barely any)
R_L2 = 994                          # dashed line between the two downhill lanes
R_W0, R_W1 = 1066, 1090            # the median wall
R_U0, R_U2 = 1090, 1234            # two uphill lanes
TH0, TH1 = math.radians(-162), math.radians(-18)


def _arc(r, th0=TH0, th1=TH1, n=160):
    th = np.linspace(th0, th1, n)
    return np.stack([CX + r * np.cos(th), CY + r * np.sin(th)], 1)


def _band(img, r0, r1, col, th0=TH0, th1=TH1):
    pts = np.vstack([_arc(r0, th0, th1), _arc(r1, th0, th1)[::-1]])
    fill_poly(img, pts, col)


def _dash_arc(img, r, col, on=36, off=44, w=4, th0=TH0, th1=TH1):
    arc = _arc(r, th0, th1, 600)
    seg = np.hypot(*np.diff(arc, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    for i in range(len(arc) - 1):
        if (cum[i] % (on + off)) < on:
            cv2.line(img, tuple(arc[i].astype(int)), tuple(arc[i + 1].astype(int)), col, w, cv2.LINE_AA)


def _curve_base(wet=False):
    img = np.zeros((H, W, 3), np.uint8)
    _forest(img, 7)
    _band(img, R_SH0 - 30, R_SH0, DIRT)
    _band(img, R_SH0, R_U2 + 16, ASPH_WET if wet else ASPH)
    _band(img, R_W0, R_W1, CONC)
    aa_poly(img, _arc(R_W0), CONC_DK, 3)
    aa_poly(img, _arc(R_W1), CONC_DK, 3)
    aa_poly(img, _arc(R_W0 - 8), LINE_Y, 4)
    aa_poly(img, _arc(R_W1 + 8), LINE_Y, 4)
    aa_poly(img, _arc(R_SH1), LINE_W, 4)
    aa_poly(img, _arc(R_U2), LINE_W, 4)
    _dash_arc(img, R_L2, LINE_W)
    _dash_arc(img, (R_U0 + R_U2) / 2, LINE_W)
    _band(img, R_U2 + 16, R_U2 + 44, DIRT)
    if wet:
        rng = np.random.default_rng(2)
        ov = img.copy()
        for _ in range(160):
            th = rng.uniform(TH0, TH1)
            r = rng.uniform(R_SH0, R_U2)
            x, y = CX + r * math.cos(th), CY + r * math.sin(th)
            cv2.ellipse(ov, (int(x), int(y)), (int(rng.uniform(20, 60)), int(rng.uniform(4, 10))), math.degrees(th) + 90, 0, 360,
                        (86, 92, 100), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.35, img, 0.65, 0, dst=img)
    return img


def _pos(r, th):
    return CX + r * math.cos(th), CY + r * math.sin(th), th + math.pi / 2   # heading for increasing theta (downhill)


def _marks(img, k, seed=11):
    """Black scrape marks on the inner (downhill) face of the wall, mostly in the tightest part of the curve."""
    if k <= 0:
        return
    rng = np.random.default_rng(seed)
    n = int(140 * k)
    ov = img.copy()
    for i in range(n):
        th = rng.normal(math.radians(-76), math.radians(12))
        ln = rng.uniform(0.02, 0.09)
        r = R_W0 + rng.uniform(1, 9)
        pts = _arc(r, th, th + ln, 12)
        cv2.polylines(ov, [pts.astype(np.int32)], False, (14, 14, 14), int(rng.uniform(2, 6)), cv2.LINE_AA)
    cv2.addWeighted(ov, 0.85, img, 0.15, 0, dst=img)


def curve(t, dur, mode="map", t0=0.2, marks=None):
    """modes: map (the curve, the wall, almost no shoulder, traffic both ways), camber (the curve with an arrow pushing
    cars outwards), scrape (a fast car drifts into the wall: sparks, and the marks pile up), pinball (it bounces back
    across the lanes into the traffic behind), brake (wet morning: brake lights come on, the car ahead touches the wall)."""
    tt = t - t0
    wet = mode in ("brake", "pinball")
    img = _bg_cached(("curve", wet), lambda: _curve_base(wet))
    mk = marks if marks is not None else {"map": 0.6, "camber": 0.6, "scrape": None, "pinball": 0.8, "brake": 0.8}[mode]
    if mk is None:
        mk = 0.15 + 0.85 * ease_io(prog(tt, 0.6, max(dur - 1.2, 1.0)))
    _marks(img, mk)
    lane_r = [(R_SH1 + R_L2) / 2, (R_L2 + R_W0) / 2]
    up_r = [(R_U0 + (R_U0 + R_U2) / 2) / 2, ((R_U0 + R_U2) / 2 + R_U2) / 2]
    span = TH1 - TH0
    # uphill traffic (decreasing theta), always flowing
    for i in range(7):
        ph = (tt * 0.045 + i / 7.0) % 1.0
        th = TH1 - ph * span
        r = up_r[i % 2]
        x, y, hd = _pos(r, th)
        topcar(img, x, y, hd + math.pi, 1.5, CAR_COLS[(i + 3) % len(CAR_COLS)], lights=wet)
    if mode in ("map", "camber"):
        for i in range(6):
            ph = (tt * 0.05 + i / 6.0) % 1.0
            th = TH0 + ph * span
            x, y, hd = _pos(lane_r[i % 2], th)
            topcar(img, x, y, hd, 1.5, CAR_COLS[i % len(CAR_COLS)])
        if mode == "map":
            a = ease_out(prog(tt, 0.4, 0.5))
            x, y, _ = _pos(R_U2 + 80, math.radians(-104))
            label(img, "MURO DE CONCRETO", x, y - 20, a, 44, WHITE, box=BOX)
            if a > 0.5:
                _arrow(img, x + 20, y + 10, *_pos((R_W0 + R_W1) / 2, math.radians(-100))[:2], WHITE, 4, 18)
            b = ease_out(prog(tt, 1.2, 0.5))
            x, y, _ = _pos(R_SH0 - 120, math.radians(-40))
            label(img, "CASI SIN ORILLA", x - 40, y + 30, b, 44, YELLOW, box=BOX)
            if b > 0.5:
                _arrow(img, x + 40, y + 6, *_pos(R_SH0 + 4, math.radians(-44))[:2], YELLOW, 4, 18)
            c = ease_out(prog(tt, 2.0, 0.5))
            x, y, _ = _pos(lane_r[0], math.radians(-112))
            label(img, "BAJANDO HACIA EL VALLE", x + 80, y + 110, c, 38, WHITE, box=BOX)
        else:
            k = ease_out(prog(tt, 0.5, 0.6))
            for j, thd in enumerate((-86, -64, -42)):
                x0, y0, _ = _pos(lane_r[0], math.radians(thd))
                x1, y1, _ = _pos(R_W0 - 6, math.radians(thd + 2))
                xm, ym = lerp(x0, x1, k), lerp(y0, y1, k)
                if k > 0.05:
                    _arrow(img, x0, y0, xm, ym, RED_, 7, 26)
            label(img, "LA CURVA EMPUJA HACIA EL MURO", W / 2 + 260, 120, ease_out(prog(tt, 0.9, 0.5)), 50, WHITE, box=BOX)
    elif mode == "scrape":
        for i in range(3):
            ph = (tt * 0.05 + i / 3.0) % 1.0
            x, y, hd = _pos(lane_r[0], TH0 + ph * span)
            topcar(img, x, y, hd, 1.5, CAR_COLS[(i + 4) % len(CAR_COLS)])
        n_cars = 3
        for i in range(n_cars):
            c0 = 0.3 + i * (max(dur - 0.8, 2.4) / n_cars)
            p = prog(tt, c0, 2.2)
            if p <= 0 or p >= 1:
                continue
            th = TH0 + span * (0.35 * p + 0.65 * p * p)
            drift = clamp((th - math.radians(-102)) / math.radians(18))
            r = lerp(lane_r[1], R_W0 - 10, ease_out(drift))
            x, y, hd = _pos(r, th)
            topcar(img, x, y, hd - 0.08 * drift, 1.5, CAR_COLS[(i + 1) % len(CAR_COLS)])
            if 0.15 < drift <= 1.0 and th < math.radians(-50):
                _spark(img, *_pos(R_W0, th + 0.01)[:2], t, 1.0, seed=i)
    elif mode in ("pinball", "brake"):
        # the car ahead enters a bit fast, touches the wall, bounces back across the lanes and stops there
        D = math.radians
        hit = D(-70)
        p = prog(tt, 0.0, 1.4)
        if p < 1:
            th = lerp(D(-128), hit, p)
            r = lerp(lane_r[1], R_W0 - 12, clamp((th - D(-96)) / D(26)))
            x, y, hd = _pos(r, th)
            topcar(img, x, y, hd - 0.12 * clamp((th - D(-96)) / D(26)), 1.5, CAR_COLS[1])
        else:
            q = ease_out(prog(tt, 1.4, 0.8))
            x, y, hd = _pos(lerp(R_W0 - 12, lane_r[0], q), lerp(hit, D(-63), q))
            topcar(img, x, y, hd + 1.1 * q, 1.5, CAR_COLS[1], brake=1.0)
            if q < 0.3:
                _spark(img, *_pos(R_W0, hit)[:2], t, 1 - q / 0.3, seed=3)
        # the traffic behind: brake lights come on; in pinball mode the first one does not stop in time
        brake = ease_out(prog(tt, 1.45, 0.2))
        end0 = D(-69) if mode == "pinball" else D(-100)
        ths = [(lane_r[0], lerp(D(-124), end0, ease_out(clamp(tt / 2.3)))),
               (lane_r[1], lerp(D(-134), D(-108), ease_out(clamp(tt / 2.3)))),
               (lane_r[0], lerp(D(-146), D(-122), ease_out(clamp(tt / 2.4)))),
               (lane_r[1], lerp(D(-158), D(-136), ease_out(clamp(tt / 2.4))))]
        for j, (r, th_j) in enumerate(ths):
            x, y, hd = _pos(r, th_j)
            topcar(img, x, y, hd, 1.5, CAR_COLS[(j + 2) % len(CAR_COLS)], brake=brake)
        if mode == "pinball" and tt > 2.25:
            xx, yy, _ = _pos(lane_r[0], D(-66))
            _glow(img, xx, yy, 170, (255, 220, 180), 0.9 * (1 - prog(tt, 2.3, 0.7)))
            label(img, "EL QUE VENÍA DETRÁS NO ALCANZA A FRENAR", W / 2, 1000, ease_out(prog(tt, 2.4, 0.4)), 46, WHITE, box=BOX)
    _tag(img)
    return img


# ------------------------------------------------------------------ reverse camber, cross-section
def _rear_car(img, x, y, ang, s=1.0, col=(150, 40, 36)):
    body = [[-90, -10], [90, -10], [96, -60], [70, -70], [60, -110], [-60, -110], [-70, -70], [-96, -60]]
    fill_poly(img, _rot([[p[0] * s, p[1] * s] for p in body], ang, x, y), col)
    fill_poly(img, _rot([[-48 * s, -104 * s], [48 * s, -104 * s], [56 * s, -76 * s], [-56 * s, -76 * s]], ang, x, y), (40, 50, 62))
    for wx in (-64, 64):
        c = _rot([[wx * s, -6 * s]], ang, x, y)[0]
        cv2.ellipse(img, (int(c[0]), int(c[1])), (int(20 * s), int(18 * s)), 0, 0, 360, (16, 16, 16), -1, cv2.LINE_AA)
    for side in (-1, 1):
        c = _rot([[side * 70 * s, -52 * s]], ang, x, y)[0]
        cv2.circle(img, (int(c[0]), int(c[1])), int(9 * s), (230, 40, 40), -1, cv2.LINE_AA)


def camber(t, dur, t0=0.2):
    """Left: a curve banked the right way (the inside lower) helps the car turn. Right: the Valley Surprise, tilted
    the wrong way, pushes the car outwards, towards the wall."""
    tt = t - t0
    img = background("dark_grid", t)
    for side, (cx, title, sgn, col, txt) in enumerate(((480, "ASÍ AYUDA", -1, GREEN_, "HACIA DENTRO DE LA CURVA"),
                                                       (1440, "VALLEY SURPRISE", 1, RED_, "HACIA AFUERA: AL MURO"))):
        a = ease_out(prog(tt, side * 1.2, 0.6))
        if a <= 0:
            continue
        tilt = math.radians(7.5) * sgn * ease_io(prog(tt, side * 1.2 + 0.3, 0.8))
        cy = 700
        slab = _rot([[-360, 0], [360, 0], [360, 46], [-360, 46]], tilt, cx, cy)
        _blend_poly(img, slab, (70, 70, 74), a)
        aa_poly(img, _rot([[-360, 0], [360, 0]], tilt, cx, cy), (200, 200, 196), 4)
        # the wall on the outer side (right of the drawing for the right panel, left for the left one)
        wx = 360 if sgn > 0 else -360
        wall = _rot([[wx - 18 * (1 if sgn > 0 else -1), 0], [wx, 0], [wx, -120], [wx - 18 * (1 if sgn > 0 else -1), -120]], tilt, cx, cy)
        if sgn > 0:
            _blend_poly(img, wall, CONC, a)
        label(img, "AFUERA DE LA CURVA", cx + 250, cy + 130, a * 0.8, 30, GREY)
        label(img, "ADENTRO", cx - 290, cy + 130, a * 0.8, 30, GREY)
        _rear_car(img, *_rot([[0, 0]], tilt, cx, cy)[0], tilt, 1.0)
        label(img, title, cx, 260, a, 64, col)
        k = ease_out(prog(tt, side * 1.2 + 1.0, 0.6))
        if k > 0:
            x0, y0 = cx, cy - 150
            dx = (-220 if sgn < 0 else 220) * k
            _arrow(img, x0, y0, x0 + dx, y0, col, 9, 30)
            label(img, txt, cx, 380, k, 40, WHITE, box=BOX)
    cv2.line(img, (960, 300), (960, 940), (60, 60, 64), 3)
    label(img, "LA CARRETERA, VISTA DE FRENTE", W / 2, 1000, ease_out(prog(tt, 0.2, 0.5)), 40, GREY)
    _tag(img)
    return img


# ------------------------------------------------------------------ shoulder vs wall
def shoulder(t, dur, t0=0.2):
    """Two straight roads from above. Top: a normal freeway, the car drifts onto a wide shoulder and comes back.
    Bottom: Highway 17, the same drift ends against the concrete."""
    tt = t - t0
    img = background("dark_grid", t)
    rows = ((300, "AUTOPISTA NORMAL", True), (760, "LA 17", False))
    for i, (yc, name, soft) in enumerate(rows):
        a = ease_out(prog(tt, i * 0.5, 0.5))
        if a <= 0:
            continue
        top, bot = yc - 110, yc + 110
        cv2.rectangle(img, (120, top), (1800, bot), ASPH, -1)
        if soft:
            cv2.rectangle(img, (120, top - 70), (1800, top), (70, 96, 70), -1)
            label(img, "ORILLA: UN COLCHÓN", 1500, top - 36, ease_out(prog(tt, 1.6, 0.4)), 38, GREEN_)
        else:
            cv2.rectangle(img, (120, top - 26), (1800, top), CONC, -1)
            label(img, "MURO", 1660, top - 50, ease_out(prog(tt, 2.0, 0.4)), 38, CONC)
        cv2.line(img, (120, top + 4), (1800, top + 4), LINE_Y, 4)
        for x in range(140, 1800, 90):
            cv2.line(img, (x, yc), (x + 46, yc), LINE_W, 4)
        label(img, name, 120, top - (110 if soft else 64), a, 52, WHITE, anchor="l")
        p = prog(tt, 0.6 + i * 0.4, 2.6)
        x = lerp(200, 1600, p)
        lane_y = yc - 55
        if soft:
            dy = -95 * math.sin(math.pi * clamp((p - 0.25) / 0.5)) if 0.25 < p < 0.75 else 0
            topcar(img, x, lane_y + dy, -0.25 * math.cos(math.pi * clamp((p - 0.25) / 0.5)) * (1 if 0.25 < p < 0.75 else 0), 1.3,
                   CAR_COLS[0])
        else:
            if p < 0.42:
                dy = -58 * ease_in(clamp((p - 0.25) / 0.17)) if p > 0.25 else 0
                topcar(img, x, lane_y + dy, -0.22 * (1 if p > 0.25 else 0), 1.3, CAR_COLS[1])
            else:
                q = clamp((p - 0.42) / 0.58)
                xx = lerp(200, 1600, 0.42) + 260 * ease_out(q)
                topcar(img, xx, lane_y - 58 + 150 * ease_out(q), 0.9 * ease_out(q), 1.3, CAR_COLS[1], brake=1.0)
                if q < 0.3:
                    _spark(img, lerp(200, 1600, 0.42) + 20, top, t, 1 - q * 3, seed=4)
    _tag(img)
    return img


# ------------------------------------------------------------------ three lanes and the suicide lane
def three_lanes(t, dur, mode="crash", t0=0.2, title=True):
    """modes: crash (one lane each way and a shared middle lane: two cars pull out at the same moment), wall (the
    middle lane is gone and a concrete wall runs where it was)."""
    tt = t - t0
    img = background("dark_grid", t)
    y0, lw = 400, 110
    cv2.rectangle(img, (0, y0), (W, y0 + 3 * lw), ASPH, -1)
    cv2.line(img, (0, y0 + 4), (W, y0 + 4), LINE_W, 4)
    cv2.line(img, (0, y0 + 3 * lw - 4), (W, y0 + 3 * lw - 4), LINE_W, 4)
    if mode in ("crash", "intro"):
        for yy in (y0 + lw, y0 + 2 * lw):
            for x in range(0, W, 100):
                cv2.line(img, (x, yy), (x + 50, yy), LINE_W, 4)
        label(img, "CARRIL DEL MEDIO: PARA REBASAR, EN LOS DOS SENTIDOS", W / 2, y0 - 60, ease_out(prog(tt, 0.1, 0.5)), 44, WHITE, box=BOX)
        # slow trucks and the two impatient cars
        p = prog(tt, 0.4, 2.4)
        xa = lerp(120, 760, p)            # eastbound (bottom lane), moving right
        xb = lerp(1800, 1160, p)          # westbound (top lane), moving left
        topcar(img, xa + 260, y0 + 2.5 * lw, 0, 1.6, (150, 150, 140), truck=True)
        topcar(img, xb - 260, y0 + 0.5 * lw, math.pi, 1.6, (150, 150, 140), truck=True)
        pull = ease_io(prog(tt, 1.6, 0.9)) if mode == "crash" else 0.0
        ya = lerp(y0 + 2.5 * lw, y0 + 1.5 * lw, pull)
        yb = lerp(y0 + 0.5 * lw, y0 + 1.5 * lw, pull)
        q = prog(tt, 2.4, 0.8) if mode == "crash" else 0.0
        xa2 = xa + 300 * ease_in(q)
        xb2 = xb - 300 * ease_in(q)
        meet = xa2 >= xb2 - 80
        if not meet:
            topcar(img, xa2, ya, -0.3 * math.sin(math.pi * pull), 1.6, CAR_COLS[1])
            topcar(img, xb2, yb, math.pi - 0.3 * math.sin(math.pi * pull), 1.6, CAR_COLS[2])
        else:
            xm = (xa2 + xb2) / 2
            topcar(img, xm - 40, y0 + 1.5 * lw, 0.3, 1.6, CAR_COLS[1])
            topcar(img, xm + 40, y0 + 1.5 * lw, math.pi - 0.3, 1.6, CAR_COLS[2])
            _glow(img, xm, y0 + 1.5 * lw, 260, (255, 230, 200), 0.9 * (1 - prog(tt, 3.2, 0.8)))
            if title:
                label(img, "EL CARRIL SUICIDA", W / 2, 900, ease_out(prog(tt, 3.3, 0.4)), 96, RED_)
    else:
        k = ease_io(prog(tt, 0.3, 1.4))
        cv2.rectangle(img, (0, y0 + lw), (W, y0 + 2 * lw), (30, 30, 32), -1)
        cv2.rectangle(img, (0, int(y0 + 1.5 * lw - 14)), (int(W * k), int(y0 + 1.5 * lw + 14)), CONC, -1)
        cv2.line(img, (0, y0 + lw + 6), (W, y0 + lw + 6), LINE_Y, 4)
        cv2.line(img, (0, y0 + 2 * lw - 6), (W, y0 + 2 * lw - 6), LINE_Y, 4)
        for i in range(4):
            ph = (tt * 0.12 + i / 4) % 1.0
            topcar(img, -100 + ph * (W + 200), y0 + 2.5 * lw, 0, 1.5, CAR_COLS[i % 5])
            topcar(img, W + 100 - ph * (W + 200), y0 + 0.5 * lw, math.pi, 1.5, CAR_COLS[(i + 2) % 5])
        label(img, "YA NO SE PUEDEN ENCONTRAR DE FRENTE", W / 2, 900, ease_out(prog(tt, 1.6, 0.5)), 60, WHITE, box=BOX)
    _tag(img)
    return img


# ------------------------------------------------------------------ Laurel Curve: the gap in the median
def laurel(t, dur, mode="gap", t0=0.2):
    """modes: gap (a car turns left through the gap, across the other lanes, into Laurel Road), crash (a car sliding
    downhill goes through the gap and meets a van coming up), closed (a week later: concrete in the gap, then grippy
    asphalt on the curve), uturn (now the neighbours go on and turn back further down), puma (a tunnel under the road)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _forest(img, 5)
    yN0, yN1 = 330, 530          # northbound (uphill, to the valley) lanes: top
    yS0, yS1 = 556, 756          # southbound (downhill, to Santa Cruz) lanes: bottom
    gx0, gx1 = 900, 1020
    cv2.rectangle(img, (0, yN0 - 14), (W, yS1 + 14), ASPH_WET if mode == "crash" else ASPH, -1)
    # Laurel Road leaving to the north at the gap
    fill_poly(img, [[gx0 - 30, yN0], [gx1 + 30, yN0], [gx1 + 120, 0], [gx0 + 30, 0]], ASPH)
    label(img, "LAUREL ROAD", gx1 + 180, 140, 1.0, 40, WHITE, box=BOX)
    closed = mode in ("closed", "uturn", "puma")
    kc = ease_out(prog(tt, 0.4, 0.6)) if mode == "closed" else 1.0 if closed else 0.0
    cv2.rectangle(img, (0, 530), (gx0, 556), CONC, -1)
    cv2.rectangle(img, (gx1, 530), (W, 556), CONC, -1)
    if kc > 0:
        cv2.rectangle(img, (gx0, int(543 - 13 * kc)), (gx1, int(543 + 13 * kc)), (206, 200, 186), -1)
    for yy in ((yN0 + yN1) // 2, (yS0 + yS1) // 2):
        for x in range(0, W, 110):
            cv2.line(img, (x, yy), (x + 56, yy), LINE_W, 4)
    cv2.line(img, (0, yN0 - 10), (W, yN0 - 10), LINE_W, 4)
    cv2.line(img, (0, yS1 + 10), (W, yS1 + 10), LINE_W, 4)
    label(img, "HACIA EL VALLE", 180, yN0 - 44, 1.0, 34, WHITE, box=BOX)
    label(img, "HACIA SANTA CRUZ", W - 210, yS1 + 44, 1.0, 34, WHITE, box=BOX)
    if mode == "closed":
        g = ease_out(prog(tt, 1.6, 0.8))
        if g > 0:
            ov = img.copy()
            cv2.rectangle(ov, (300, yN0 - 10), (1650, yS1 + 10), (30, 30, 34), -1)
            cv2.addWeighted(ov, 0.35 * g, img, 1 - 0.35 * g, 0, dst=img)
            label(img, "ASFALTO QUE AGARRA MÁS EN MOJADO", W / 2, 900, g, 50, WHITE, box=BOX)
        label(img, "A LA SEMANA SIGUIENTE: CONCRETO EN EL HUECO", W / 2, 1000, ease_out(prog(tt, 0.6, 0.4)), 46, YELLOW, box=BOX)
    lanes_n = [yN0 + 50, yN1 - 50]
    lanes_s = [yS0 + 50, yS1 - 50]
    for i in range(4):
        ph = (tt * 0.09 + i / 4) % 1.0
        if mode == "crash" and tt > 1.6:
            ph = (1.6 * 0.09 + i / 4) % 1.0
        topcar(img, W + 80 - ph * (W + 160), lanes_n[i % 2], math.pi, 1.4, CAR_COLS[(i + 2) % 6])
    if mode == "gap":
        p = prog(tt, 0.4, 3.2)
        if p < 0.35:
            x, y, ang = lerp(200, gx0 - 20, p / 0.35), lanes_s[0], 0.0
        else:
            q = (p - 0.35) / 0.65
            x = lerp(gx0 - 20, gx0 + 60, q)
            y = lerp(lanes_s[0], -40, ease_in(q))
            ang = -math.pi / 2 * ease_out(min(1, q * 2.5))
        topcar(img, x, y, ang, 1.4, CAR_COLS[0])
        label(img, "VUELTA A LA IZQUIERDA, CRUZANDO LA AUTOPISTA", W / 2, 960, ease_out(prog(tt, 0.8, 0.4)), 48, YELLOW, box=BOX)
        for i in range(3):
            ph = (tt * 0.08 + i / 3) % 1.0
            topcar(img, -80 + ph * (W + 160), lanes_s[1], 0, 1.4, CAR_COLS[(i + 4) % 6])
    elif mode == "crash":
        p = prog(tt, 0.3, 1.6)
        x = lerp(80, gx0 + 40, ease_in(p))
        y = lerp(lanes_s[1], lanes_s[1] - 40 * p, p)
        if p < 1:
            topcar(img, x, y, -0.15 * p, 1.4, CAR_COLS[3])
        else:
            q = prog(tt, 1.9, 0.5)
            xx, yy = gx0 + 40 + 80 * q, lerp(lanes_s[1] - 40, lanes_n[1], ease_out(q))
            topcar(img, xx, yy, -0.9 * ease_out(q), 1.4, CAR_COLS[3])
            vx = lerp(gx1 + 420, xx + 70, ease_out(q))
            topcar(img, vx, lanes_n[1], math.pi, 1.6, (190, 190, 180), truck=True)
            if q >= 1:
                _glow(img, xx + 30, lanes_n[1], 240, (255, 230, 200), 0.9 * (1 - prog(tt, 2.4, 0.8)))
                label(img, "DE FRENTE", W / 2, 960, ease_out(prog(tt, 2.5, 0.4)), 96, RED_)
    elif mode == "uturn":
        k = ease_io(prog(tt, 0.3, 2.6))
        path = [(gx0 + 70, 20), (gx0 + 70, yN0 + 30), (gx0 - 200, lanes_n[0]), (300, lanes_n[0]), (120, 540), (300, lanes_s[0]),
                (gx0 - 100, lanes_s[0]), (gx0 + 300, lanes_s[0])]
        pts = np.array(path, np.float64)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        cum = np.concatenate([[0], np.cumsum(seg)])
        L_ = cum[-1] * k
        for i in range(len(pts) - 1):
            if cum[i] >= L_:
                break
            e = pts[i + 1] if cum[i + 1] <= L_ else pts[i] + (pts[i + 1] - pts[i]) * (L_ - cum[i]) / seg[i]
            cv2.line(img, tuple(pts[i].astype(int)), tuple(e.astype(int)), YELLOW, 8, cv2.LINE_AA)
        label(img, "VUELTA EN U MÁS ADELANTE", W / 2, 900, ease_out(prog(tt, 0.8, 0.4)), 54, YELLOW, box=BOX)
        label(img, "≈ MEDIA HORA MÁS POR VIAJE", W / 2, 990, ease_out(prog(tt, 1.8, 0.4)), 50, WHITE, box=BOX)
    elif mode == "puma":
        k = ease_out(prog(tt, 0.3, 0.8))
        ov = img.copy()
        cv2.rectangle(ov, (gx0 - 340, yN0 - 30), (gx0 - 200, yS1 + 30), (20, 20, 24), -1)
        cv2.addWeighted(ov, 0.6 * k, img, 1 - 0.6 * k, 0, dst=img)
        for e in (gx0 - 340, gx0 - 200):
            cv2.line(img, (e, yN0 - 30), (e, yS1 + 30), (200, 200, 200), 3, cv2.LINE_AA) if k > 0.5 else None
        label(img, "TÚNEL BAJO LA CURVA · 2023", gx0 - 270, yS1 + 90, k, 44, YELLOW, box=BOX)
        n = int(12 * ease_io(prog(tt, 0.9, 2.4)))
        for i in range(n):
            yy = yS1 + 10 - i * 38
            xx = gx0 - 270 + (14 if i % 2 else -14)
            cv2.ellipse(img, (xx, yy), (10, 13), 0, 0, 360, (210, 180, 120), -1, cv2.LINE_AA)
            for d in (-12, -4, 4, 12):
                cv2.circle(img, (xx + d, yy - 16), 4, (210, 180, 120), -1, cv2.LINE_AA)
    if mode not in ("crash",):
        for i in range(3 if mode != "gap" else 0):
            ph = (tt * 0.08 + i / 3) % 1.0
            topcar(img, -80 + ph * (W + 160), lanes_s[i % 2], 0, 1.4, CAR_COLS[(i + 4) % 6])
    _tag(img)
    return img


# ------------------------------------------------------------------ "one in N"
def _person(img, x, y, s, col):
    cv2.circle(img, (int(x), int(y - 92 * s)), int(22 * s), col, -1, cv2.LINE_AA)
    fill_poly(img, [[x - 34 * s, y - 62 * s], [x + 34 * s, y - 62 * s], [x + 26 * s, y], [x - 26 * s, y]], col)


def _caricon(img, x, y, s, col):
    fill_poly(img, [[x - 70 * s, y], [x + 70 * s, y], [x + 70 * s, y - 34 * s], [x + 40 * s, y - 36 * s], [x + 24 * s, y - 66 * s],
                    [x - 34 * s, y - 66 * s], [x - 52 * s, y - 36 * s], [x - 70 * s, y - 32 * s]], col)
    for wx in (-40, 40):
        cv2.circle(img, (int(x + wx * s), int(y)), int(15 * s), (18, 18, 20), -1, cv2.LINE_AA)
        cv2.circle(img, (int(x + wx * s), int(y)), int(7 * s), col, -1, cv2.LINE_AA)


def one_in(t, dur, n=5, k=1, kind="person", title="", sub="", t0=0.2, col=YELLOW, rest=(96, 98, 104), cross=False):
    """A row of n icons, k of them lit (or crossed out when cross=True)."""
    tt = t - t0
    img = background("dark_grid", t)
    s = 1.8 if n <= 5 else 1.4
    gap = 300 if n <= 5 else 220
    x0 = W / 2 - (n - 1) * gap / 2
    for i in range(n):
        a = ease_out(prog(tt, i * 0.12, 0.35))
        if a <= 0:
            continue
        lit = i < k and tt > 0.4 + n * 0.12
        c = col if (lit and not cross) else rest
        x, y = x0 + i * gap, 640
        layer = img.copy()
        if kind == "person":
            _person(layer, x, y, s, c)
        elif kind == "car":
            _caricon(layer, x, y - 20, s * 0.9, c)
        else:
            aa_poly(layer, np.array([[x - 70, y + 10], [x - 20, y], [x + 10, y - 60], [x + 40, y - 110], [x + 80, y - 120]]), c, 16)
        cv2.addWeighted(layer, a, img, 1 - a, 0, dst=img)
        if cross and lit:
            cv2.line(img, (int(x - 90), int(y - 150)), (int(x + 90), int(y + 30)), RED_, 12, cv2.LINE_AA)
            cv2.line(img, (int(x + 90), int(y - 150)), (int(x - 90), int(y + 30)), RED_, 12, cv2.LINE_AA)
    if title:
        label(img, title, W / 2, 220, ease_out(prog(tt, 0.0, 0.4)), 92, col if not cross else RED_)
    if sub:
        label(img, sub, W / 2, 860, ease_out(prog(tt, 0.6 + n * 0.12, 0.4)), 54, WHITE, box=BOX)
    return img


# ------------------------------------------------------------------ 2019: the rain calendar
MONTHS = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]


def _cloud(img, x, y, s, a, t, rain=True):
    col = (150, 156, 166)
    for dx, dy, r in ((-30, 6, 26), (0, -10, 34), (32, 4, 26), (10, 14, 26), (-14, 16, 22)):
        cv2.circle(img, (int(x + dx * s), int(y + dy * s)), int(r * s), col, -1, cv2.LINE_AA)
    if rain:
        for j in range(5):
            yy = y + 40 * s + ((t * 140 + j * 23) % (60 * s))
            xx = x - 34 * s + j * 17 * s
            cv2.line(img, (int(xx), int(yy)), (int(xx - 6 * s), int(yy + 14 * s)), (120, 170, 230), 3, cv2.LINE_AA)


def rain_year(t, dur, t0=0.2, worst=True, note="2019 · 839 CHOQUES"):
    tt = t - t0
    img = background("dark_grid", t)
    label(img, note, W / 2, 140, ease_out(prog(tt, 0.0, 0.4)), 70, WHITE, box=BOX)
    cw, gap = 128, 18
    x0 = W / 2 - (12 * cw + 11 * gap) / 2
    rainy = {0, 1, 11}
    for i, m in enumerate(MONTHS):
        a = ease_out(prog(tt, 0.2 + i * 0.06, 0.3))
        if a <= 0:
            continue
        x = x0 + i * (cw + gap)
        r = i in rainy
        col = (50, 70, 100) if r else (44, 46, 52)
        cv2.rectangle(img, (int(x), 420), (int(x + cw), 720), col, -1)
        cv2.rectangle(img, (int(x), 420), (int(x + cw), 720), (90, 92, 100), 2)
        label(img, m, x + cw / 2, 680, a, 44, WHITE if r else GREY)
        if r and tt > 1.2:
            _cloud(img, x + cw / 2, 500, 1.0, 1.0, t)
    if worst and tt > 2.0:
        x = x0 + cw / 2
        k = ease_out(prog(tt, 2.0, 0.4))
        cv2.rectangle(img, (int(x0 - 8), 412), (int(x0 + cw + 8), 728), RED_, 6)
        label(img, "ENERO: EL PEOR MES EN HERIDOS", W / 2, 840, k, 56, RED_, box=BOX)
    label(img, "MESES DE LLUVIA: CASI 4 CHOQUES AL DÍA", W / 2, 950, ease_out(prog(tt, 3.0, 0.4)), 50, WHITE, box=BOX)
    return img


# ------------------------------------------------------------------ the causes
def _icon(img, kind, x, y, s, col):
    if kind == "speed":
        cv2.ellipse(img, (int(x), int(y + 20)), (int(70 * s), int(70 * s)), 0, 180, 360, col, int(10 * s), cv2.LINE_AA)
        cv2.line(img, (int(x), int(y + 20)), (int(x + 50 * s), int(y - 30 * s)), RED_, int(8 * s), cv2.LINE_AA)
    elif kind == "tail":
        _caricon(img, x - 60 * s, y + 40, s * 0.7, col)
        _caricon(img, x + 50 * s, y + 40, s * 0.7, col)
    elif kind == "lane":
        cv2.line(img, (int(x - 60), int(y + 60)), (int(x - 60), int(y - 60)), col, 6)
        cv2.line(img, (int(x + 60), int(y + 60)), (int(x + 60), int(y - 60)), col, 6)
        _arrow(img, x - 30, y + 50, x + 40, y - 40, YELLOW, 8, 26)
    else:  # phone
        cv2.rectangle(img, (int(x - 34 * s), int(y - 64 * s)), (int(x + 34 * s), int(y + 64 * s)), col, int(7 * s))
        cv2.circle(img, (int(x), int(y + 48 * s)), int(6 * s), col, -1)
        cv2.circle(img, (int(x + 28 * s), int(y - 58 * s)), int(14 * s), RED_, -1, cv2.LINE_AA)


def causes(t, dur, t0=0.2, step=0.6, title="LAS CAUSAS QUE SE REPITEN"):
    tt = t - t0
    img = background("dark_grid", t)
    label(img, title, W / 2, 140, ease_out(prog(tt, 0.0, 0.4)), 64, WHITE, box=BOX)
    items = [("speed", "VELOCIDAD"), ("tail", "IR PEGADO AL DE ADELANTE"), ("lane", "CAMBIOS DE CARRIL SIN CUIDADO"),
             ("phone", "DISTRACCIONES")]
    for i, (k, txt) in enumerate(items):
        a = ease_out(prog(tt, 0.3 + i * step, 0.35))
        if a <= 0:
            continue
        x = W * (0.14 + 0.24 * i)
        layer = img.copy()
        _icon(layer, k, x, 470, 1.2, (210, 210, 214))
        cv2.addWeighted(layer, a, img, 1 - a, 0, dst=img)
        for j, part in enumerate(_wrap(txt, 16)):
            label(img, part, x, 690 + j * 56, a, 46, YELLOW if k == "speed" else WHITE)
    return img


def _wrap(txt, n):
    out, cur = [], ""
    for wd in txt.split():
        if len(cur) + len(wd) + 1 > n and cur:
            out.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    out.append(cur)
    return out


# ------------------------------------------------------------------ the simulator study
def autopilot(t, dur, t0=0.2, weeks=4):
    """The same route driven over and over: the lap counter climbs, the attention bar drops, and things that change
    beside the road flash by unnoticed."""
    tt = t - t0
    img = background("dark_grid", t)
    cx, cy, rx, ry = 760, 560, 520, 300
    cv2.ellipse(img, (cx, cy), (rx, ry), 0, 0, 360, (70, 70, 76), 60, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (rx, ry), 0, 0, 360, (130, 130, 120), 2, cv2.LINE_AA)
    speed = 1.6
    ang = tt * speed
    laps = max(0, int(ang / (2 * math.pi)))
    x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
    hd = math.atan2(ry * math.cos(ang), -rx * math.sin(ang))
    att = clamp(1.0 - laps / 6.0, 0.15, 1.0)
    # gaze cone
    cone = [[0, 0], [260 * att + 60, -90 * att - 20], [260 * att + 60, 90 * att + 20]]
    _blend_poly(img, _rot(cone, hd, x, y), (230, 220, 120), 0.25)
    topcar(img, x, y, hd, 1.4, CAR_COLS[1])
    # changes beside the route
    rng = np.random.default_rng(laps + 3)
    if laps >= 1:
        for j in range(2):
            a_ = rng.uniform(0, 2 * math.pi)
            px, py = cx + (rx + 90) * math.cos(a_), cy + (ry + 80) * math.sin(a_)
            fl = 0.5 + 0.5 * math.sin(tt * 6 + j)
            cv2.circle(img, (int(px), int(py)), 18, (120, 120, 126), -1, cv2.LINE_AA)
            cv2.circle(img, (int(px), int(py)), 30, (120, 120, 126), 2, cv2.LINE_AA) if fl > 0.5 else None
    label(img, f"VUELTA {laps + 1}", cx, cy - 30, 1.0, 70, WHITE)
    label(img, "LA MISMA RUTA, SEMANAS", cx, cy + 40, 1.0, 36, GREY)
    # attention bar
    bx, by, bh = 1560, 280, 520
    cv2.rectangle(img, (bx, by), (bx + 80, by + bh), (60, 62, 68), 3)
    hh = int(bh * att)
    col = GREEN_ if att > 0.6 else YELLOW if att > 0.35 else RED_
    cv2.rectangle(img, (bx + 6, by + bh - hh), (bx + 74, by + bh - 6), col, -1)
    label(img, "ATENCIÓN", bx + 40, by - 40, 1.0, 40, WHITE)
    label(img, "SIMULADOR · NUEVA ZELANDA", W / 2, 1000, ease_out(prog(tt, 0.2, 0.4)), 42, GREY)
    _tag(img)
    return img


# ------------------------------------------------------------------ the memorial sign
def memorial_sign(t, dur, t0=0.2):
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (40, 46, 56), (98, 110, 116))
    fill_poly(img, [[0, 760], [W, 720], [W, H], [0, H]], (50, 66, 46))
    a = ease_out(prog(tt, 0.0, 0.6))
    sw, sh = 1180, 440
    x0, y0 = W / 2 - sw / 2, 200
    for px in (x0 + 180, x0 + sw - 180):
        cv2.rectangle(img, (int(px - 10), int(y0 + sh)), (int(px + 10), 860), (150, 150, 156), -1)
    cv2.rectangle(img, (int(x0), int(y0)), (int(x0 + sw), int(y0 + sh)), (40, 110, 40), -1)
    cv2.rectangle(img, (int(x0 + 14), int(y0 + 14)), (int(x0 + sw - 14), int(y0 + sh - 14)), (236, 236, 236), 5)
    label(img, "CHP LT. MICHAEL WALKER", W / 2, y0 + 150, a, 76, (240, 240, 240), fname="sans_bold")
    label(img, "MEMORIAL HIGHWAY", W / 2, y0 + 290, a, 76, (240, 240, 240), fname="sans_bold")
    label(img, "RECREACIÓN", W - 40, H - 46, 0.8, 30, GREY, anchor="r")
    return img


def halfstaff(t, dur, t0=0.2):
    """Night sky, a flagpole; the flag comes down to half-staff."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (30, 26, 22), (70, 62, 56))
    px, top, base = 860, 140, 980
    cv2.rectangle(img, (px - 7, top), (px + 7, base), (190, 190, 196), -1)
    cv2.circle(img, (px, top - 8), 14, (210, 200, 150), -1, cv2.LINE_AA)
    k = ease_io(prog(tt, 0.3, max(dur - 1.0, 1.5)))
    fy = lerp(top + 20, (top + base) / 2 - 90, k)
    fw, fh = 420, 230
    wave = lambda x: 10 * math.sin(x / 50.0 + t * 3)
    for i in range(7):
        y_ = fy + i * fh / 7
        col = (196, 40, 52) if i % 2 == 0 else (236, 236, 236)
        pts = [[px + 7 + x, y_ + wave(x)] for x in range(0, fw + 1, 20)] + \
              [[px + 7 + x, y_ + fh / 7 + wave(x)] for x in range(fw, -1, -20)]
        fill_poly(img, np.array(pts), col)
    pts = [[px + 7 + x, fy + wave(x)] for x in range(0, 181, 20)] + [[px + 7 + x, fy + fh * 0.54 + wave(x)] for x in range(180, -1, -20)]
    fill_poly(img, np.array(pts), (40, 58, 118))
    label(img, "RECREACIÓN", W - 40, H - 46, 0.8, 30, GREY, anchor="r")
    return img


# ------------------------------------------------------------------ New Year's Eve 2005, near Glenwood Drive
def night(t, dur, mode="flares", t0=0.0):
    """A wet mountain road at night in perspective: flares on the asphalt, the patrol car's lights and the Caltrans
    truck's arrow board on the shoulder, headlights coming down from the summit. mode 'skid': one pair of headlights
    swerves; the screen goes white and fades to black (nothing is shown)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, 420, (8, 10, 14), (20, 22, 28))
    _vgrad(img, 420, H, (16, 18, 22), (30, 32, 36))
    vx, vy = 900, 400
    road = [[vx - 30, vy], [vx + 30, vy], [1700, H], [-100, H]]
    fill_poly(img, road, (28, 30, 34))
    # median wall on the left edge
    fill_poly(img, [[vx - 34, vy], [vx - 26, vy], [-60, H], [-160, H]], (70, 70, 72))
    for i in range(10):
        k0, k1 = (i / 10) ** 2, ((i + 0.5) / 10) ** 2
        y0, y1 = lerp(vy, H, k0), lerp(vy, H, k1)
        x0, x1 = lerp(vx, 800, k0), lerp(vx, 800, k1)
        cv2.line(img, (int(x0), int(y0)), (int(x1), int(y1)), (150, 150, 140), max(1, int(8 * k1)), cv2.LINE_AA)
    # flares (red, flickering) and their reflections
    for j, (fx, fy) in enumerate(((1180, 760), (1290, 860), (1420, 980), (1100, 680))):
        fl = 0.75 + 0.25 * math.sin(t * 23 + j * 2.1) * math.sin(t * 7 + j)
        if tt > 0.2 + j * 0.25:
            _glow(img, fx, fy, 90 * fl, (255, 60, 60), 0.9)
            _glow(img, fx, fy + 60, 60 * fl, (200, 40, 40), 0.4)
            cv2.circle(img, (fx, fy), 6, (255, 220, 200), -1, cv2.LINE_AA)
    # patrol car lights on the right shoulder and the truck's arrow board
    ph = int(t * 4) % 2
    _glow(img, 1560, 640, 120, (255, 50, 40) if ph else (40, 80, 255), 0.85)
    _glow(img, 1640, 640, 120, (40, 80, 255) if ph else (255, 50, 40), 0.85)
    cv2.rectangle(img, (1350, 520), (1500, 600), (20, 20, 20), -1)
    if int(t * 2) % 2 == 0:
        for k_ in range(5):
            cv2.circle(img, (1370 + k_ * 26, 560), 7, (255, 170, 40), -1, cv2.LINE_AA)
        _arrow(img, 1370, 560, 1490, 560, (255, 170, 40), 5, 18)
    # headlights coming down from the summit
    n = 5
    for i in range(n):
        ph = ((tt * 0.12) + i / n) % 1.0
        k = ph ** 2
        y = lerp(vy, H + 80, k)
        x = lerp(vx + 4, 560, k)
        sp = lerp(4, 140, k)
        if mode == "skid" and i == 2 and tt > 1.0:
            x += 160 * math.sin((tt - 1.0) * 5) * min(1, tt - 1.0)
        for s in (-1, 1):
            _glow(img, x + s * sp / 2, y, 10 + 60 * k, (255, 244, 226), 0.85)
    # rain
    rng = np.random.default_rng(int(t * 24))
    for _ in range(220):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.line(img, (int(x), int(y)), (int(x - 6), int(y + 22)), (90, 96, 110), 1, cv2.LINE_AA)
    if mode == "skid":
        _flash(img, ease_out(prog(tt, 2.0, 0.15)) * (1 - prog(tt, 2.15, 0.6)))
        d = prog(tt, 2.4, 0.8)
        if d > 0:
            img[:] = (img * (1 - d)).astype(np.uint8)
    label(img, "RECREACIÓN", W - 40, H - 46, 0.8, 30, GREY, anchor="r")
    return img


# ------------------------------------------------------------------ the EFD T-shirt
def tshirt(t, dur, t0=0.2):
    tt = t - t0
    img = background("dark_grid", t)
    a = ease_out(prog(tt, 0.0, 0.5))
    cx, cy, s = 960, 560, 1.0 + 0.03 * ease_out(prog(tt, 0, 2.0))
    shirt = [[-170, -300], [-60, -330], [-30, -300], [30, -300], [60, -330], [170, -300], [330, -180], [250, -80], [180, -130], [180, 310],
             [-180, 310], [-180, -130], [-250, -80], [-330, -180]]
    pts = [[cx + p[0] * s, cy + p[1] * s] for p in shirt]
    _blend_poly(img, np.array(pts), (40, 40, 44), a)
    aa_poly(img, np.array(pts + [pts[0]]), (90, 90, 96), 3)
    label(img, "EFD", cx, cy - 30, ease_out(prog(tt, 0.5, 0.4)), 220, YELLOW)
    label(img, "TODOS LOS DÍAS", W / 2, 990, ease_out(prog(tt, 1.6, 0.4)), 70, WHITE, box=BOX)
    label(img, "RECREACIÓN", W - 40, H - 46, 0.8, 30, GREY, anchor="r")
    return img


# ------------------------------------------------------------------ overlays for photos
def camfeed(img, t, dur, title="CÁMARA · HIGHWAY 17", t0=0.0):
    """Security-camera look over a photo: desaturated, scanlines, REC dot, a ticking clock."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img[:] = (0.35 * img + 0.65 * cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)).astype(np.uint8)
    img[::4] = (img[::4] * 0.8).astype(np.uint8)
    if int(t * 2) % 2 == 0:
        cv2.circle(img, (90, 90), 16, (230, 40, 40), -1, cv2.LINE_AA)
    label(img, "EN VIVO", 120, 90, 1.0, 40, WHITE, anchor="l")
    label(img, title, W - 60, 90, 1.0, 40, WHITE, anchor="r")
    s = int(6 * 3600 + 38 * 60 + 12 + t)
    label(img, f"{s // 3600:02d}:{(s // 60) % 60:02d}:{s % 60:02d}", W - 60, H - 90, 1.0, 44, WHITE, anchor="r", fname="mono")
    label(img, "RECREACIÓN", 60, H - 90, 0.8, 30, GREY, anchor="l")


def plus_dollar(t, dur, t0=0.2):
    """The vehicle registration: one more line, one dollar a year for the extra patrols."""
    tt = t - t0
    img = background("dark_grid", t)
    pw, ph = 900, 620
    x0, y0 = W / 2 - pw / 2, 200
    cv2.rectangle(img, (int(x0), int(y0)), (int(x0 + pw), int(y0 + ph)), (232, 226, 210), -1)
    label(img, "REGISTRO DEL CARRO · CONDADO DE SANTA CRUZ", W / 2, y0 + 60, 1.0, 34, (40, 38, 36))
    rows = [("CUOTA DE REGISTRO", "···"), ("PLACAS", "···"), ("OTROS CARGOS", "···")]
    for i, (a_, b_) in enumerate(rows):
        y = y0 + 170 + i * 90
        label(img, a_, x0 + 70, y, 1.0, 40, (60, 58, 54), anchor="l")
        label(img, b_, x0 + pw - 70, y, 1.0, 40, (60, 58, 54), anchor="r")
        cv2.line(img, (int(x0 + 60), int(y + 36)), (int(x0 + pw - 60), int(y + 36)), (190, 184, 170), 2)
    k = ease_out(prog(tt, 0.6, 0.4))
    y = y0 + 170 + 3 * 90
    label(img, "SAFE ON 17 · PATRULLAS EXTRA", x0 + 70, y, k, 42, (150, 30, 26), anchor="l")
    label(img, "$1", x0 + pw - 70, y, k, 64, (150, 30, 26), anchor="r")
    label(img, "UN DÓLAR AL AÑO POR CARRO", W / 2, 940, ease_out(prog(tt, 1.2, 0.4)), 60, YELLOW, box=BOX)
    label(img, "RECREACIÓN", W - 40, H - 46, 0.8, 30, GREY, anchor="r")
    return img


def curves_cut(t, dur, t0=0.2):
    """The old road with all its bends, and the 1940 road cutting through them: more than 4 of every 5 curves gone."""
    tt = t - t0
    img = background("dark_grid", t)
    xs = np.linspace(160, 1760, 400)
    old = np.stack([xs, 560 + 150 * np.sin(xs / 46.0) * np.sin(xs / 300.0 + 0.4)], 1)
    k = ease_io(prog(tt, 0.1, 1.4))
    n = max(2, int(len(old) * k))
    aa_poly(img, old[:n], (150, 150, 150), 8)
    label(img, "LA VIEJA · 1921", 300, 300, ease_out(prog(tt, 0.2, 0.4)), 48, GREY)
    k2 = ease_io(prog(tt, 1.8, 1.4))
    new = np.stack([xs, 560 + 50 * np.sin(xs / 300.0 + 0.4)], 1)
    n2 = max(2, int(len(new) * k2))
    if k2 > 0:
        aa_poly(img, new[:n2], YELLOW, 12)
        label(img, "LA NUEVA · 1940", 1500, 300, ease_out(prog(tt, 1.9, 0.4)), 48, YELLOW)
    label(img, "MÁS DE 4 DE CADA 5 CURVAS, FUERA", W / 2, 950, ease_out(prog(tt, 3.2, 0.4)), 62, WHITE, box=BOX)
    label(img, "EN UN TRAMO DE UNAS 7 MILLAS", W / 2, 1030, ease_out(prog(tt, 3.6, 0.4)), 40, GREY)
    _tag(img)
    return img


def speed_limit(t, dur, n=20, sub="LA CARRETERA VIEJA · 1921", t0=0.2):
    """A white regulatory sign: SPEED LIMIT n, with a line of context underneath."""
    tt = t - t0
    img = background("dark_grid", t)
    a = ease_back(prog(tt, 0.0, 0.5))
    if a > 0:
        sw, sh = 420 * a, 560 * a
        x0, y0 = W / 2 - sw / 2, 470 - sh / 2
        cv2.rectangle(img, (int(x0 - 8), int(y0 - 8)), (int(x0 + sw + 8), int(y0 + sh + 8)), (20, 20, 20), -1)
        cv2.rectangle(img, (int(x0), int(y0)), (int(x0 + sw), int(y0 + sh)), (240, 240, 236), -1)
        cv2.rectangle(img, (int(x0 + 16 * a), int(y0 + 16 * a)), (int(x0 + sw - 16 * a), int(y0 + sh - 16 * a)), (20, 20, 20), max(1, int(6 * a)))
        if a > 0.9:
            label(img, "SPEED", W / 2, y0 + 110, 1.0, 96, (20, 20, 20), fname="sans_bold")
            label(img, "LIMIT", W / 2, y0 + 210, 1.0, 96, (20, 20, 20), fname="sans_bold")
            label(img, str(n), W / 2, y0 + 400, 1.0, 230, (20, 20, 20), fname="sans_bold")
    label(img, f"{n} MILLAS POR HORA", W / 2, 860, ease_out(prog(tt, 0.6, 0.4)), 70, YELLOW, box=BOX)
    if sub:
        label(img, sub, W / 2, 960, ease_out(prog(tt, 1.0, 0.4)), 44, WHITE)
    label(img, "RECREACIÓN", W - 40, H - 46, 0.8, 30, GREY, anchor="r")
    return img

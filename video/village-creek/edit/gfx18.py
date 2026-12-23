"""La locomotora de Lake Stevens: diagrams drawn in code for this episode.

Everything here is a schematic recreation, labelled ESQUEMA or RECREACIÓN on screen: the log pond with the trestle
and a geared locomotive pushing log cars, the brakes that fail and the fall into the lake, the mud that buries the
engine layer by layer, the children of the 1920s, the 1980s divers who see nothing, the 1995 sonar passes, the probe
rods that hit metal, the depth (35 ft of water and 14 ft of mud), what a recovery would take, the oxygen-poor mud,
a map of the north cove drawn from USGS layers, and a few cards (closed doors, Oregon, money, timeline).
"""
import json
import math
import os

import cv2
import numpy as np

from engine import H, W, WHITE, YELLOW, clamp, ease_back, ease_in, ease_io, ease_out, lerp, prog
from gfx import background
from gfx2 import GREY, aa_poly, fill_poly, label, partial_line

RED_ = (232, 64, 56)
GREEN = (90, 210, 120)
BLUE = (110, 170, 220)
GOLD = (236, 190, 70)
ORANGE = (240, 140, 50)
IRON = (58, 60, 66)
IRON_HI = (104, 108, 118)
IRON_DK = (34, 35, 39)
RUST = (150, 86, 52)
WOOD = (118, 86, 56)
WOOD_HI = (160, 122, 80)
WOOD_DK = (78, 56, 36)
LOG = (138, 100, 64)
LOG_END = (196, 160, 112)
WATER_T = (38, 74, 92)      # water near the surface
WATER_B = (16, 34, 44)      # water at depth
MUD_T = (74, 62, 46)
MUD_B = (40, 33, 25)
SKY_T = (30, 36, 46)
SKY_B = (62, 74, 86)

# side view of the cove
WS = 470            # water surface (y)
PPF = 9.0           # pixels per foot
BOT0 = WS + 49 * PPF  # original lake bottom in 1915 (35 ft of water + the 14 ft of mud that came later)
BOT1 = WS + 35 * PPF  # today's mud surface
TX_END = 980        # end of the trestle (x)
DECK_Y = WS - 70    # trestle deck


def _tag(img, txt="RECREACIÓN · ESQUEMA", a=0.75):
    label(img, txt, W - 40, H - 46, a, 30, GREY, anchor="r")


def _arrow(img, x, y0, y1, col, w=4, head=18):
    cv2.line(img, (int(x), int(y0)), (int(x), int(y1)), col, w, cv2.LINE_AA)
    for yy, s in ((y0, 1), (y1, -1)):
        pts = np.array([[x - head * 0.75, yy + s * head], [x, yy], [x + head * 0.75, yy + s * head]], np.float64)
        aa_poly(img, pts, col, w)


def _vgrad(img, y0, y1, c0, c1, x0=0, x1=W):
    y0, y1 = int(max(0, y0)), int(min(H, y1))
    if y1 <= y0:
        return
    k = np.linspace(0, 1, y1 - y0)[:, None]
    row = (np.array(c0, np.float32) * (1 - k) + np.array(c1, np.float32) * k).astype(np.uint8)
    img[y0:y1, int(x0):int(x1)] = row[:, None, :]


# ------------------------------------------------------------------ the locomotive (geared, Shay-like)

def _xf(pts, cx, cy, ang, s):
    pts = np.asarray(pts, np.float64) * s
    c, sn = math.cos(ang), math.sin(ang)
    return np.column_stack([cx + pts[:, 0] * c - pts[:, 1] * sn, cy + pts[:, 0] * sn + pts[:, 1] * c])


def _rect(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def _circ(x, y, r, n=18):
    return [[x + r * math.cos(a), y + r * math.sin(a)] for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def loco(img, cx, cy, ang=0.0, s=1.0, col=IRON, hi=IRON_HI, bell=None, ghost=False, rust=0.0, wheel=0.0):
    """Side view of a two-truck geared logging locomotive, ~30 ft long. Local units are feet*10 px at s=1,
    origin at the middle of the frame top (rail level is +60). bell = None or a highlight alpha (0..1)."""
    if rust > 0:
        col = tuple(int(lerp(c, r, rust)) for c, r in zip(col, RUST))
        hi = tuple(int(lerp(c, r, rust * 0.8)) for c, r in zip(hi, RUST))
    parts = []
    parts.append((_rect(-150, 0, 150, 22), col))                     # frame
    parts.append((_rect(-138, -86, 60, 0), col))                     # boiler
    parts.append((_rect(-150, -82, -132, 0), hi))                    # smokebox front
    parts.append(([[-128, -86], [-116, -86], [-108, -150], [-136, -150]], col))   # balloon stack
    parts.append((_rect(-140, -160, -104, -150), hi))
    parts.append((_rect(-58, -112, -28, -86), col))                  # dome
    parts.append((_rect(60, -128, 150, 0), col))                     # cab
    parts.append((_rect(54, -136, 156, -126), hi))                   # cab roof
    parts.append((_rect(84, -108, 128, -62), (150, 170, 186) if not ghost else col))  # cab window
    parts.append((_rect(-20, -96, 40, -86), hi))                     # sand box
    parts.append((_rect(104, -4, 160, 30), hi))                      # rear bunker step
    # vertical cylinders on the right side (the Shay signature) and the line shaft
    parts.append((_rect(-34, -70, -6, 0), hi))
    parts.append((_rect(0, -70, 28, 0), hi))
    for poly, c in parts:
        P = _xf(poly, cx, cy, ang, s)
        if ghost:
            aa_poly(img, P, c, 3, closed=True)
        else:
            fill_poly(img, P, c)
    # trucks and wheels
    for tx in (-100, 96):
        P = _xf(_rect(tx - 46, 20, tx + 46, 40), cx, cy, ang, s)
        (aa_poly(img, P, col, 3, closed=True) if ghost else fill_poly(img, P, IRON_DK))
        for wx in (tx - 26, tx + 26):
            C = _xf(_circ(wx, 46, 16), cx, cy, ang, s)
            if ghost:
                aa_poly(img, C, col, 3, closed=True)
            else:
                fill_poly(img, C, IRON_DK)
                aa_poly(img, C, hi, 2, closed=True)
                sp = _xf([[wx, 46], [wx + 14 * math.cos(wheel), 46 + 14 * math.sin(wheel)]], cx, cy, ang, s)
                aa_poly(img, sp, hi, 2)
        # bevel gear
        G = _xf(_circ(tx, 30, 9, 10), cx, cy, ang, s)
        if not ghost:
            fill_poly(img, G, GOLD if bell is None else hi)
    line = _xf([[-100, 30], [96, 30]], cx, cy, ang, s)
    aa_poly(img, line, GOLD if not ghost else col, 3)
    # bell on top of the boiler
    B = _xf([[-82, -86], [-72, -86], [-70, -100], [-77, -108], [-84, -100]], cx, cy, ang, s)
    bc = GOLD if bell is None else tuple(int(lerp(g, 255, bell * 0.5)) for g in GOLD)
    (aa_poly(img, B, col, 3, closed=True) if ghost else fill_poly(img, B, bc))
    if bell and not ghost:
        c = _xf([[-77, -98]], cx, cy, ang, s)[0]
        cv2.circle(img, (int(c[0]), int(c[1])), int(26 * s + 30 * bell), YELLOW, 3, cv2.LINE_AA)


LYS = 0.95         # scale of the engine lying on its side


def loco_lying(img, cx, cy, ang=0.04, s=LYS, col=IRON, hi=IRON_HI, bell=None, ghost=False, rust=0.25):
    """The engine lying on its side as seen across the lake section: boiler, cab, trucks along the bottom, bell on top."""
    if rust > 0:
        col = tuple(int(lerp(c, r, rust)) for c, r in zip(col, RUST))
        hi = tuple(int(lerp(c, r, rust * 0.8)) for c, r in zip(hi, RUST))
    parts = [(_rect(-150, -34, 60, 34), col), (_rect(-158, -30, -146, 30), hi), (_rect(60, -48, 150, 48), col),
             (_rect(84, -30, 124, 6), (150, 170, 186) if not ghost else col), (_rect(-140, 34, 150, 44), IRON_DK),
             ([[-190, -12], [-150, -18], [-150, 18], [-190, 12]], col)]
    for poly, c in parts:
        P = _xf(poly, cx, cy, ang, s)
        aa_poly(img, P, c, 3, closed=True) if ghost else fill_poly(img, P, c)
    for wx in (-126, -74, 70, 122):
        C = _xf(_circ(wx, 52, 12), cx, cy, ang, s)
        aa_poly(img, C, col, 3, closed=True) if ghost else fill_poly(img, C, IRON_DK)
    B = _xf([[-84, -34], [-70, -34], [-68, -48], [-77, -56], [-86, -48]], cx, cy, ang, s)
    bc = GOLD if bell is None else tuple(int(lerp(g, 255, bell * 0.5)) for g in GOLD)
    aa_poly(img, B, col, 3, closed=True) if ghost else fill_poly(img, B, bc)
    if bell and not ghost:
        c = _xf([[-77, -46]], cx, cy, ang, s)[0]
        cv2.circle(img, (int(c[0]), int(c[1])), int(20 + 30 * bell), YELLOW, 3, cv2.LINE_AA)


def _bell_xy(rest_x, ry):
    return _xf([[-77, -50]], rest_x, ry, 0.04, LYS)[0]


def _car(img, cx, cy, ang=0.0, s=1.0, logs=3, a=1.0):
    """Skeleton log car (~28 ft) carrying `logs` logs, local origin at the middle of the deck."""
    P = _xf(_rect(-140, 0, 140, 14), cx, cy, ang, s)
    fill_poly(img, P, IRON_DK)
    for tx in (-100, 100):
        for wx in (tx - 20, tx + 20):
            fill_poly(img, _xf(_circ(wx, 26, 13), cx, cy, ang, s), IRON_DK)
    for i in range(logs):
        y = -18 - (i // 2) * 30
        x0 = -150 + (i % 2) * 6
        L = _xf(_rect(x0, y - 16, x0 + 300, y + 16), cx, cy, ang, s)
        fill_poly(img, L, LOG)
        e = _xf(_circ(x0 + 300, y, 16, 14), cx, cy, ang, s)
        fill_poly(img, e, LOG_END)


# ------------------------------------------------------------------ the cove in section

def _sky_water(img, t, bottom=BOT0, mud_top=None, murk=0.0, summer=False):
    _vgrad(img, 0, WS, SKY_T if not summer else (70, 110, 150), SKY_B if not summer else (150, 186, 210))
    # far shore with trees
    rng = np.random.default_rng(7)
    xs = np.linspace(0, W, 60)
    ys = WS - 40 - 26 * np.abs(np.sin(xs / 90.0)) - rng.uniform(0, 18, len(xs))
    fill_poly(img, np.vstack([[0, WS], np.column_stack([xs, ys]), [W, WS]]), (34, 52, 44) if not summer else (50, 86, 60))
    _vgrad(img, WS, bottom, WATER_T, WATER_B)
    if murk > 0:
        ov = img[WS:int(bottom)].astype(np.float32)
        img[WS:int(bottom)] = (ov * (1 - murk) + np.array((44, 52, 40), np.float32) * murk).astype(np.uint8)
    # surface shimmer
    for i in range(14):
        x = (i * 157 + t * 30) % (W + 200) - 100
        cv2.line(img, (int(x), WS + 6), (int(x + 70), WS + 6), (110, 150, 166), 2, cv2.LINE_AA)
    cv2.line(img, (0, WS), (W, WS), (130, 170, 186), 2, cv2.LINE_AA)
    # original bottom (rock/clay) below
    _vgrad(img, bottom, H, (58, 50, 42), (30, 26, 22))
    if mud_top is not None and mud_top < bottom:
        _mud(img, mud_top, bottom, t)


def _mud(img, y0, y1, t, layers=True):
    _vgrad(img, y0, y1, MUD_T, MUD_B)
    if layers:
        n = max(1, int((y1 - y0) / 14))
        for i in range(1, n):
            y = y0 + (y1 - y0) * i / n
            xs = np.linspace(0, W, 40)
            ys = y + 3 * np.sin(xs / 70.0 + i)
            aa_poly(img, np.column_stack([xs, ys]), (92, 78, 58), 1)
    rng = np.random.default_rng(3)
    for _ in range(int((y1 - y0) * 1.2)):
        x, y = rng.uniform(0, W), rng.uniform(y0, y1)
        cv2.circle(img, (int(x), int(y)), 1, (106, 90, 66), -1)
    cv2.line(img, (0, int(y0)), (W, int(y0)), (120, 102, 76), 2, cv2.LINE_AA)


def _trestle(img, x0=-20, x1=TX_END, bottom=BOT0, deck=DECK_Y):
    for x in range(int(x0) + 30, int(x1) + 1, 70):
        cv2.rectangle(img, (x - 6, deck + 12), (x + 6, int(bottom) + 10), WOOD_DK, -1)
        if x + 70 <= x1:
            aa_poly(img, np.array([[x, deck + 30], [x + 70, WS - 10]], np.float64), WOOD_DK, 4)
            aa_poly(img, np.array([[x + 70, deck + 30], [x, WS - 10]], np.float64), WOOD_DK, 4)
    cv2.rectangle(img, (int(x0), deck), (int(x1), deck + 16), WOOD, -1)
    cv2.line(img, (int(x0), deck - 2), (int(x1), deck - 2), (120, 120, 126), 4, cv2.LINE_AA)
    cv2.rectangle(img, (int(x1) - 14, deck - 26), (int(x1) + 4, deck + 16), WOOD_HI, -1)   # end bumper


def _logs_floating(img, t, x0=TX_END - 40, x1=W + 40, n=26, seed=5, bob=1.0, swirl=0.0, swirl_c=(1200, WS)):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(x0, x1)
        L = rng.uniform(90, 190)
        ph = rng.uniform(0, 6.28)
        if swirl > 0:
            dx, dy = x - swirl_c[0], 0
            ang = swirl * 2.0 * math.exp(-abs(dx) / 260)
            x = swirl_c[0] + dx * math.cos(ang)
        y = WS - 4 + bob * 3 * math.sin(t * 1.3 + ph)
        cv2.ellipse(img, (int(x), int(y)), (int(L / 2), 13), 0, 0, 360, LOG, -1, cv2.LINE_AA)
        cv2.ellipse(img, (int(x + L / 2), int(y)), (7, 12), 0, 0, 360, LOG_END, -1, cv2.LINE_AA)


def _bubbles(img, t, x, y_top, y_bot, n=30, seed=1, a=1.0, spread=60):
    rng = np.random.default_rng(seed)
    for i in range(n):
        ph = rng.uniform(0, 1)
        sp = rng.uniform(0.35, 0.8)
        k = (ph + t * sp) % 1.0
        yy = lerp(y_bot, y_top, k)
        xx = x + rng.uniform(-spread, spread) + 8 * math.sin(t * 3 + i)
        r = int(rng.uniform(3, 9) * (0.6 + 0.4 * k))
        if a > 0.05:
            cv2.circle(img, (int(xx), int(yy)), r, (170, 206, 220), 2, cv2.LINE_AA)


def _splash(img, x, y, k, s=1.0):
    if k <= 0 or k >= 1:
        return
    for i in range(14):
        ang = math.pi * (0.15 + 0.7 * i / 13)
        r = 220 * s * ease_out(k)
        px = x + math.cos(ang) * r * (1 if i % 2 else -0.8)
        py = y - math.sin(ang) * r * (1 - k) * 1.4
        cv2.circle(img, (int(px), int(py)), int(10 * s * (1 - k) + 2), (200, 226, 236), -1, cv2.LINE_AA)


def _diver(img, x, y, ang=0.0, s=1.0, torch=False, kid=False, t=0.0):
    """Swimming diver seen from the side, head to the right (ang rotates)."""
    col = (30, 30, 34) if not kid else (210, 170, 140)
    P = _xf([[-60, -8], [30, -12], [40, 0], [30, 12], [-60, 8]], x, y, ang, s)
    fill_poly(img, P, col)
    fill_poly(img, _xf(_circ(52, -2, 13), x, y, ang, s), col)
    kick = 10 * math.sin(t * 6)
    for dy in (-6, 6):
        fl = _xf([[-60, dy], [-100, dy + kick + (dy * 2)], [-108, dy + kick + dy * 3]], x, y, ang, s)
        aa_poly(img, fl, col, int(8 * s))
    if not kid:
        fill_poly(img, _xf(_rect(-30, -26, 14, -12), x, y, ang, s), (140, 146, 150))      # tank
        fill_poly(img, _xf(_rect(54, -8, 64, 6), x, y, ang, s), (150, 190, 210))          # mask
    if torch:
        o = _xf([[60, 14]], x, y, ang, s)[0]
        a0 = ang + 0.55
        cone = np.array([o, [o[0] + 420 * math.cos(a0 - 0.22), o[1] + 420 * math.sin(a0 - 0.22)],
                         [o[0] + 420 * math.cos(a0 + 0.22), o[1] + 420 * math.sin(a0 + 0.22)]])
        ov = img.copy()
        fill_poly(ov, cone, (150, 150, 110))
        cv2.addWeighted(ov, 0.22, img, 0.78, 0, img)


def _dims_side(img, x, y0, y1, txt, sub=None, a=1.0, col=YELLOW, side="r"):
    if a <= 0.02:
        return
    _arrow(img, x, y0 + 4, y1 - 4, col, 4)
    lx = x + 34 if side == "r" else x - 34
    label(img, txt, lx, (y0 + y1) / 2 - (22 if sub else 0), a, 58, col, anchor="l" if side == "r" else "r", box=(18, 18, 20))
    if sub:
        label(img, sub, lx, (y0 + y1) / 2 + 34, a, 40, WHITE, anchor="l" if side == "r" else "r", box=(18, 18, 20))


LOCO_REST = (1260, None)   # x of the engine at rest on the bottom


def _rest_y(bottom):
    return bottom - 64 * LYS    # centre of the lying engine resting on that bottom


def lake(t, dur, mode="pond", t0=0.3, fall_t=None, year0=1915, year1=1985, title=None, tag="RECREACIÓN · ESQUEMA", kw=None):
    """The north cove in section. Modes: pond, brakes, sink, layers, kid, divers, probe, depth, recover, oxygen, today."""
    kw = kw or {}
    img = np.zeros((H, W, 3), np.uint8)
    rest_x = LOCO_REST[0]
    if mode in ("pond", "brakes", "sink"):
        _sky_water(img, t, BOT0)
        # mill on pilings at the left shore
        fill_poly(img, np.array([[0, WS - 200], [260, WS - 200], [300, WS - 140], [300, WS - 60], [0, WS - 60]], np.float64), (60, 54, 48))
        for x in range(20, 300, 40):
            cv2.rectangle(img, (x - 4, WS - 60), (x + 4, WS + 60), WOOD_DK, -1)
        cv2.rectangle(img, (150, WS - 290), (176, WS - 200), (70, 64, 58), -1)
        if mode == "pond":
            for i in range(4):
                k = ((t - t0) * 0.35 + i * 0.25) % 1.0
                cv2.circle(img, (int(163 + 30 * k), int(WS - 300 - 90 * k)), int(16 + 30 * k), (120, 120, 124), -1, cv2.LINE_AA)
        _trestle(img)
        if mode == "pond":
            k = ease_io(prog(t, t0, 3.2))
            cx = lerp(380, TX_END - 300, k)
            loco(img, cx, DECK_Y - 60, 0.0, 1.0, wheel=t * 4)
            tip = ease_in(prog(t, t0 + 3.4, 0.8))
            car_x = cx + 300
            if tip < 1:
                _car(img, car_x, DECK_Y - 40, -0.0, 1.0, logs=3 if tip <= 0 else 0)
            if tip > 0:
                for i in range(3):
                    lx = car_x + 60 + 260 * tip + i * 20
                    ly = lerp(DECK_Y - 70 - i * 30, WS - 6, ease_in(tip))
                    cv2.ellipse(img, (int(lx), int(ly)), (150, 15), int(30 * tip), 0, 360, LOG, -1, cv2.LINE_AA)
                if tip >= 1:
                    _car(img, car_x, DECK_Y - 40, 0.0, 1.0, logs=0)
            _splash(img, car_x + 330, WS, prog(t, t0 + 4.1, 1.0), 1.2)
            _logs_floating(img, t)
            label(img, "ESTANQUE DE TRONCOS", 1500, WS - 120, ease_out(prog(t, t0 + 0.4, 0.5)), 54, WHITE, box=(18, 18, 20))
            label(img, "CABALLETE", 620, DECK_Y + 120, ease_out(prog(t, t0 + 1.0, 0.5)), 50, YELLOW, box=(18, 18, 20))
            label(img, "ASERRADERO", 150, WS - 340, ease_out(prog(t, t0 + 0.2, 0.5)), 46, WHITE, box=(18, 18, 20))
        else:
            ft = fall_t if fall_t is not None else t0 + 3.0
            # approach: the engine pushes one loaded car toward the end and cannot stop
            k = clamp((t - t0) / max(ft - t0, 0.1))
            cx = lerp(360, TX_END - 160, ease_in(k) * 0.6 + k * 0.4)
            f = max(0.0, t - ft)               # seconds since the front wheels left the deck
            if mode == "sink":
                f = max(f, kw.get("f0", 1.6))
            if f <= 0:
                _car(img, cx + 300, DECK_Y - 40, 0.0, 1.0, logs=3)
                loco(img, cx, DECK_Y - 60, 0.0, 1.0, wheel=t * 5)
                # brake lever / sparks at the wheels
                bk = prog(t, kw.get("brake_t", t0 + 0.8), 0.3)
                if bk > 0:
                    for wx in (cx - 126, cx - 74, cx + 70, cx + 122):
                        for j in range(5):
                            a = (t * 20 + j * 1.3) % 6.28
                            cv2.line(img, (int(wx), DECK_Y - 2), (int(wx - 20 - 14 * math.cos(a)), int(DECK_Y - 10 - 10 * abs(math.sin(a)))),
                                     GOLD, 2, cv2.LINE_AA)
                    label(img, "FRENO", cx, DECK_Y - 260, 1.0, 64, RED_, box=(18, 18, 20))
                    if int(t * 3) % 2 == 0 and t > kw.get("brake_t", t0 + 0.8) + 0.6:
                        label(img, "¡NADA!", cx + 190, DECK_Y - 260, 1.0, 64, YELLOW, box=(18, 18, 20))
            else:
                # car first, then the engine noses over the end and drops, rotating, and sinks
                kf = clamp(f / 1.2)
                car_x = TX_END + 220 + 160 * kf
                car_y = lerp(DECK_Y - 40, WS + 60, ease_in(kf))
                if kf < 1:
                    _car(img, car_x, car_y, 0.6 * kf, 1.0, logs=3)
                ang = lerp(0.0, 0.85, ease_in(clamp(f / 0.9)))
                fx = lerp(TX_END - 160, rest_x, ease_out(clamp(f / 2.4)))
                fy_air = lerp(DECK_Y - 60, WS + 40, ease_in(clamp(f / 0.9)))
                sink = clamp((f - 0.9) / 3.2)
                fy = lerp(fy_air, BOT0 - 66, ease_out(sink)) if f > 0.9 else fy_air
                ang = lerp(ang, 0.12, ease_io(sink)) if f > 0.9 else ang
                if sink < 0.8:
                    loco(img, fx, min(fy, BOT0 - 66), ang, 1.0)
                else:
                    loco_lying(img, rest_x, _rest_y(BOT0))
                    dk = clamp((sink - 0.8) / 0.2)
                    if dk < 1:
                        ov = img.copy()
                        cv2.ellipse(ov, (int(rest_x), int(BOT0 - 30)), (int(260 + 120 * dk), int(70 + 30 * dk)), 0, 0, 360, (96, 82, 62), -1, cv2.LINE_AA)
                        cv2.addWeighted(ov, 0.7 * (1 - dk), img, 1 - 0.7 * (1 - dk), 0, img)
                _splash(img, TX_END + 120, WS, clamp((f - 0.7) / 1.1), 1.6)
                if f > 0.9:
                    _bubbles(img, t, fx, WS + 10, fy - 40, n=int(40 * (1 - 0.7 * sink)), seed=4, spread=120)
            _logs_floating(img, t, swirl=clamp((f - 0.8) / 2.0) * (1 - clamp((f - 4.0) / 3.0)), swirl_c=(TX_END + 300, WS))
            if mode == "brakes" and f <= 0:
                label(img, "MADERA MOJADA", 520, DECK_Y + 120, ease_out(prog(t, t0 + 0.4, 0.5)), 46, WHITE, box=(18, 18, 20))
        _tag(img, tag)
        return img

    # ---- after the fall: the engine at rest on the original bottom, mud rising over the decades
    yrs = None
    if mode == "layers":
        k = ease_io(prog(t, t0, max(dur - t0 - 1.0, 1.0)))
        mud = lerp(BOT0, BOT1, k)
        yrs = int(round(lerp(year0, year1, k)))
    elif mode == "kid":
        mud = lerp(BOT0, BOT1, 0.25)
    else:
        mud = BOT1
    murk = {"divers": 0.45, "probe": 0.45}.get(mode, 0.0)
    _sky_water(img, t, BOT0, mud_top=None, murk=murk, summer=mode in ("today", "kid"))
    ry = _rest_y(BOT0)
    show_loco = mode not in ()
    if show_loco:
        loco_lying(img, rest_x, ry)
    if mud < BOT0:
        # draw mud over the engine
        _mud(img, mud, BOT0, t)
        if mode in ("divers", "probe", "depth", "recover", "oxygen", "today", "layers"):
            if (mode != "layers" or mud < ry - 60) and (mode != "divers" or t >= kw.get("reveal_t", t0 + 2.2)):
                loco_lying(img, rest_x, ry, ghost=True, col=(200, 180, 120), rust=0)
    if mode == "layers":
        label(img, f"{yrs}", 300, 150, 1.0, 140, YELLOW, box=(18, 18, 20))
        label(img, "CORTEZA · ASTILLAS · ASERRÍN · BARRO", 960, mud - 40, ease_out(prog(t, t0 + 0.6, 0.6)), 44, WHITE, box=(18, 18, 20))
        # falling particles
        rng = np.random.default_rng(11)
        for i in range(90):
            x = rng.uniform(0, W)
            ph = rng.uniform(0, 1)
            y = WS + ((ph + t * 0.25) % 1.0) * (mud - WS)
            cv2.circle(img, (int(x), int(y)), 2, (150, 130, 96), -1)
    if mode == "kid":
        # a child from the dock dives down and touches the bell
        cv2.rectangle(img, (60, WS - 40), (520, WS - 20), WOOD, -1)
        for x in range(90, 520, 80):
            cv2.rectangle(img, (x - 5, WS - 20), (x + 5, WS + 60), WOOD_DK, -1)
        k = prog(t, t0, 3.2)
        bx, by = _bell_xy(rest_x, ry)
        px = lerp(480, bx - 40, ease_io(k))
        py = lerp(WS + 20, by - 30, ease_io(k))
        _diver(img, px, py, ang=math.atan2(by - (WS + 20), bx - 480), s=1.1, kid=True, t=t)
        if k >= 1:
            ring = prog(t, t0 + 3.2, 0.9)
            loco_lying(img, rest_x, ry, bell=ring)
            _mud(img, mud, BOT0, t)
            label(img, "¡CLANG!", bx + 80, by - 120, ease_back(clamp(ring * 2)), 90, YELLOW)
        label(img, "AÑOS 20 Y 30", 300, 150, 1.0, 90, YELLOW, box=(18, 18, 20))
        _bubbles(img, t, px, WS + 10, py, n=12, seed=9, spread=20)
    if mode == "divers":
        k = prog(t, t0, max(dur - t0, 1))
        x = lerp(-150, W + 150, k)
        _diver(img, x, mud - 70, ang=0.0, s=1.2, torch=True, t=t)
        label(img, "AÑOS 80", 300, 150, 1.0, 90, YELLOW, box=(18, 18, 20))
        label(img, "SOLO BARRO Y RAMAS", 960, mud - 190, ease_out(prog(t, t0 + 0.8, 0.5)), 56, WHITE, box=(18, 18, 20))
        a = ease_out(prog(t, kw.get("reveal_t", t0 + 2.2), 0.6))
        if a > 0:
            label(img, "LA MÁQUINA, AQUÍ ABAJO", rest_x, ry + 120, a, 52, YELLOW, box=(18, 18, 20))
    if mode == "probe":
        label(img, "1995", 300, 150, 1.0, 90, YELLOW, box=(18, 18, 20))
        hit_t = kw.get("hit_t", t0 + 2.0)
        for i, x in enumerate((rest_x - 220, rest_x - 40, rest_x + 140)):
            _diver(img, x - 70, mud - 110 - i * 14, ang=0.15, s=0.9, t=t + i)
            depth = ease_io(prog(t, t0 + i * 0.25, hit_t - t0))
            y_tip = lerp(mud - 40, ry - 30 + (0 if i == 1 else 40), depth)
            cv2.line(img, (int(x), int(mud - 80)), (int(x), int(y_tip)), (210, 210, 200), 5, cv2.LINE_AA)
        hit = prog(t, hit_t, 0.6)
        if hit > 0:
            label(img, "¡TOC!", rest_x - 40, mud - 260, ease_back(clamp(hit * 1.6)), 120, YELLOW)
            cv2.circle(img, (int(rest_x - 40), int(ry - 30)), int(20 + 60 * hit), YELLOW, 4, cv2.LINE_AA)
        label(img, "SONDAS LARGAS EN EL LODO", 960, 160, ease_out(prog(t, t0 + 0.3, 0.5)), 54, WHITE, box=(18, 18, 20))
    if mode == "depth":
        a1 = ease_out(prog(t, t0, 0.6))
        a2 = ease_out(prog(t, t0 + kw.get("mud_dt", 2.0), 0.6))
        _dims_side(img, 1560, WS, BOT1, "35 PIES", "≈ 10 M", a1)
        _dims_side(img, 1560, BOT1, BOT0, "14 PIES", "≈ 4,3 M DE LODO", a2)
        # three-storey building beside the water column, and a moving truck beside the mud
        if a1 > 0:
            bh = (BOT1 - WS) * a1
            x0 = 300
            cv2.rectangle(img, (x0, int(BOT1 - bh)), (x0 + 220, int(BOT1)), (180, 170, 156), 3, cv2.LINE_AA)
            for fl in range(1, 3):
                y = BOT1 - bh * fl / 3
                cv2.line(img, (x0, int(y)), (x0 + 220, int(y)), (180, 170, 156), 2, cv2.LINE_AA)
            label(img, "3 PISOS", x0 + 110, BOT1 - bh - 40, a1, 44, WHITE, box=(18, 18, 20))
        if a2 > 0:
            x0, th = 600, 13.0 * PPF * a2
            cv2.rectangle(img, (x0, int(BOT0 - th)), (x0 + 260, int(BOT0)), (230, 230, 224), 3, cv2.LINE_AA)
            cv2.rectangle(img, (x0 + 260, int(BOT0 - th * 0.6)), (x0 + 330, int(BOT0)), (230, 230, 224), 3, cv2.LINE_AA)
            label(img, "CAMIÓN DE MUDANZA", x0 + 160, BOT0 + 36, a2, 40, WHITE, box=(18, 18, 20))
    if mode == "recover":
        # barge with crane at the surface, cables down to the buried engine
        fill_poly(img, np.array([[900, WS - 10], [1640, WS - 10], [1600, WS + 40], [940, WS + 40]], np.float64), (70, 70, 76))
        aa_poly(img, np.array([[1100, WS - 10], [1180, WS - 300], [1460, WS - 230]], np.float64), GOLD, 10)
        k = prog(t, t0, 1.6)
        hook_y = lerp(WS - 230, ry - 30, ease_io(k))
        cv2.line(img, (1460, WS - 230), (1460, int(hook_y)), (210, 210, 200), 3, cv2.LINE_AA)
        if k >= 1:
            for x in (rest_x - 120, rest_x + 120):
                cv2.line(img, (1460, int(ry - 30)), (int(x), int(ry + 40)), (210, 210, 200), 3, cv2.LINE_AA)
        p = prog(t, t0 + 1.8, 2.0)
        if p > 0:
            label(img, "60 TONELADAS", 1880, WS - 200, ease_out(p), 70, YELLOW, anchor="r", box=(18, 18, 20))
            label(img, "PEGADAS AL BARRO COMO UNA VENTOSA", 960, BOT0 + 60, ease_out(prog(t, t0 + 2.4, 0.6)), 48, WHITE, box=(18, 18, 20))
        label(img, "BARCAZA CON GRÚA", 1270, WS + 90, ease_out(prog(t, t0 + 0.2, 0.5)), 44, WHITE, box=(18, 18, 20))
    if mode == "oxygen":
        rng = np.random.default_rng(21)
        for i in range(70):
            x = rng.uniform(0, W)
            ph = rng.uniform(0, 1)
            y = WS + 20 + ((ph + t * 0.12) % 1.0) * (BOT1 - WS - 30)
            cv2.circle(img, (int(x), int(y)), 9, (170, 210, 230), 2, cv2.LINE_AA)
            if i % 4 == 0:
                label(img, "O₂", x, y, 0.8, 26, (170, 210, 230))
        label(img, "CASI SIN OXÍGENO", rest_x, BOT1 + 60, ease_out(prog(t, t0 + 0.6, 0.5)), 56, YELLOW, box=(18, 18, 20))
        label(img, "EL HIERRO SE OXIDA MUCHO MÁS DESPACIO", 960, 160, ease_out(prog(t, t0 + 1.4, 0.5)), 56, WHITE, box=(18, 18, 20))
    if mode == "today":
        # boats and a dock with children; the engine below
        cv2.rectangle(img, (60, WS - 40), (520, WS - 20), WOOD, -1)
        for x in range(90, 520, 80):
            cv2.rectangle(img, (x - 5, WS - 20), (x + 5, WS + 60), WOOD_DK, -1)
        bx = (t * 120) % (W + 600) - 300
        fill_poly(img, np.array([[bx, WS - 30], [bx + 220, WS - 30], [bx + 260, WS - 6], [bx + 20, WS + 6]], np.float64), (230, 230, 224))
        aa_poly(img, np.array([[bx - 200, WS + 2], [bx, WS - 4]], np.float64), (200, 226, 236), 3)
        for i in range(3):
            k = ((t * 0.5 + i * 0.33) % 1.0)
            x = 470 + 60 * k
            y = WS - 60 - 120 * math.sin(math.pi * min(k * 1.2, 1.0))
            cv2.circle(img, (int(x + i * 10), int(y)), 12, (210, 170, 140), -1, cv2.LINE_AA)
        label(img, "LA CAMPANA", _bell_xy(rest_x, ry)[0], ry - 150, ease_out(prog(t, t0 + 1.0, 0.6)), 46, YELLOW, box=(18, 18, 20))
    if title:
        label(img, title, W / 2, 80 if mode not in ("layers", "kid", "divers", "probe") else 70, ease_out(prog(t, t0 - 0.2, 0.4)),
              60, WHITE, box=(18, 18, 20))
    _tag(img, tag)
    return img


# ------------------------------------------------------------------ the geared locomotive explained

def shay(t, dur, t0=0.3, tons=True):
    img = background("dark_grid", t)
    k = ease_out(prog(t, t0, 0.7))
    s = lerp(1.6, 2.1, ease_io(prog(t, t0, dur)))
    loco(img, W / 2 + 40, 560, 0.0, s, wheel=t * 2)
    cv2.line(img, (200, int(560 + 66 * s)), (W - 200, int(560 + 66 * s)), (130, 130, 136), 6)
    items = [("ENGRANAJES", (W / 2 + 40 - 2 * s, 560 + 30 * s), 0.6), ("LENTA", (380, 260), 1.2), ("BAJITA", (W / 2, 210), 1.6),
             ("MUY FUERTE", (1540, 260), 2.0)]
    for txt, (x, y), dt in items:
        a = ease_out(prog(t, t0 + dt, 0.4))
        if txt == "ENGRANAJES":
            cv2.circle(img, (int(x), int(y)), int(70 + 10 * math.sin(t * 4)), YELLOW, 4, cv2.LINE_AA)
            label(img, txt, x, y + 150, a, 60, YELLOW, box=(18, 18, 20))
        else:
            label(img, txt, x, y, a, 70, WHITE, box=(18, 18, 20))
    if tons:
        label(img, "≈ 60 TONELADAS", W / 2, 940, ease_out(prog(t, t0 + 2.4, 0.5)), 80, YELLOW, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


# ------------------------------------------------------------------ sonar

def _sonar_tex(h, w, seed=0):
    rng = np.random.default_rng(seed)
    base = rng.normal(0.5, 0.12, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
    base = cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)
    base += rng.normal(0, 0.05, (h, w)).astype(np.float32)
    return np.clip(base, 0, 1)


_TEX = {}


def sonar(t, dur, mode="passes", t0=0.3, find_t=None, bus=True):
    """passes: the boats mow the cove in straight lines and each pass paints a grey strip of the bottom, until a long
    straight shape appears. screen: the sonar picture, an engine lying on its side, 25-30 ft (with a school bus)."""
    img = np.zeros((H, W, 3), np.uint8)
    if "tex" not in _TEX:
        _TEX["tex"] = _sonar_tex(H, W, 4)
    tex = _TEX["tex"]
    amber = np.array((236, 190, 110), np.float32)
    if mode == "passes":
        img[:] = (22, 40, 50)
        # shoreline of the cove (top) and the dock
        fill_poly(img, np.array([[0, 0], [W, 0], [W, 140], [1500, 190], [1100, 150], [700, 210], [300, 170], [0, 200]], np.float64), (52, 70, 52))
        label(img, "ENSENADA NORTE", 960, 90, 1.0, 50, WHITE, box=(18, 18, 20))
        lanes = 7
        y0, y1 = 280, 1000
        lane_h = (y1 - y0) / lanes
        tot = max(dur - t0 - 0.6, 1.0)
        k = clamp((t - t0) / tot) * lanes
        target_lane = 4
        tx0, tx1 = 760, 1180
        for i in range(lanes):
            kk = clamp(k - i)
            if kk <= 0:
                break
            ya, yb = int(y0 + i * lane_h), int(y0 + (i + 1) * lane_h)
            ltr = i % 2 == 0
            xa, xb = (0, int(W * kk)) if ltr else (int(W * (1 - kk)), W)
            strip = tex[ya:yb, xa:xb]
            col = (strip[..., None] * amber * 0.75).astype(np.uint8)
            if i == target_lane:
                # the long straight shape
                sx0, sx1 = max(xa, tx0), min(xb, tx1)
                if sx1 > sx0:
                    cy = (ya + yb) // 2
                    sub = col[:, sx0 - xa:sx1 - xa]
                    cv2.rectangle(sub, (0, cy - ya - 18), (sx1 - sx0, cy - ya + 18), (255, 236, 190), -1)
                    cv2.rectangle(sub, (0, cy - ya + 18), (sx1 - sx0, cy - ya + 40), (20, 16, 10), -1)
            img[ya:yb, xa:xb] = col
            # the boat at the head of the current lane
            if kk < 1:
                bx = xb if ltr else xa
                by = (ya + yb) / 2
                d = 1 if ltr else -1
                fill_poly(img, np.array([[bx, by - 18], [bx + d * 60, by], [bx, by + 18], [bx - d * 60, by + 18], [bx - d * 60, by - 18]],
                                        np.float64), (236, 236, 230))
        ft = find_t if find_t is not None else t0 + tot * (target_lane + 0.62) / lanes
        a = ease_out(prog(t, ft, 0.5))
        if a > 0:
            cy = y0 + (target_lane + 0.5) * lane_h
            cv2.rectangle(img, (tx0 - 30, int(cy - 70)), (tx1 + 30, int(cy + 70)), YELLOW, 5, cv2.LINE_AA)
            label(img, "DEMASIADO RECTA Y LARGA PARA SER UN TRONCO", 960, cy - 130, a, 52, YELLOW, box=(18, 18, 20))
        _tag(img, "ESQUEMA")
        return img
    # screen
    img[:] = (14, 12, 8)
    sh = (tex[..., None] * amber * 0.55).astype(np.uint8)
    off = int(t * 40) % H
    sh = np.roll(sh, off, axis=0)
    x0, x1, y0, y1 = 160, 1760, 120, 960
    img[y0:y1, x0:x1] = sh[y0:y1, x0:x1]
    cv2.rectangle(img, (x0, y0), (x1, y1), (120, 100, 60), 3)
    cx, cy = 960, 520
    a = ease_out(prog(t, t0 + 0.3, 1.0))
    if a > 0:
        ov = img.copy()
        # engine lying on its side: boiler, cab, two trucks as bright returns, with an acoustic shadow
        L = 600
        fill_poly(ov, np.array([[cx - L / 2, cy - 70], [cx + L / 2 - 170, cy - 70], [cx + L / 2 - 170, cy + 40], [cx - L / 2, cy + 40]]), (255, 236, 196))
        fill_poly(ov, np.array([[cx + L / 2 - 180, cy - 110], [cx + L / 2, cy - 110], [cx + L / 2, cy + 60], [cx + L / 2 - 180, cy + 60]]), (255, 230, 186))
        fill_poly(ov, np.array([[cx - L / 2 - 30, cy - 50], [cx - L / 2, cy - 60], [cx - L / 2, cy + 30], [cx - L / 2 - 30, cy + 20]]), (250, 220, 170))
        fill_poly(ov, np.array([[cx - L / 2, cy + 60], [cx + L / 2, cy + 80], [cx + L / 2, cy + 220], [cx - L / 2, cy + 180]]), (10, 8, 6))
        cv2.addWeighted(ov, a, img, 1 - a, 0, img)
    b = ease_out(prog(t, t0 + 1.4, 0.5))
    if b > 0:
        cv2.line(img, (cx - 300, cy - 170), (cx + 300, cy - 170), YELLOW, 4, cv2.LINE_AA)
        for x in (cx - 300, cx + 300):
            cv2.line(img, (x, cy - 186), (x, cy - 154), YELLOW, 4, cv2.LINE_AA)
        label(img, "25 – 30 PIES · ≈ 8 – 9 M", cx, cy - 230, b, 60, YELLOW, box=(18, 18, 20))
    if bus:
        c = ease_out(prog(t, t0 + 2.6, 0.6))
        if c > 0:
            bx, by, bw, bh = 960 - 290, 820, 580, 120
            cv2.rectangle(img, (bx, by), (bx + bw, by + bh), (240, 196, 48), -1)
            for i in range(6):
                cv2.rectangle(img, (bx + 30 + i * 88, by + 18), (bx + 96 + i * 88, by + 60), (40, 50, 60), -1)
            for wx in (bx + 100, bx + bw - 100):
                cv2.circle(img, (wx, by + bh), 30, (30, 30, 30), -1, cv2.LINE_AA)
            label(img, "UN AUTOBÚS ESCOLAR PEQUEÑO", 960, by - 40, c, 48, WHITE, box=(18, 18, 20))
    label(img, "SONAR · RECREACIÓN", x0 + 20, y0 + 40, 0.8, 34, (236, 190, 110), anchor="l")
    return img


# ------------------------------------------------------------------ the north cove on the map (USGS layers)

_MAPD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "map", "ls")
_R = 6378137.0
_D = {}
MILL_LL = (-122.0680, 48.0158)       # north shore, where the lake used to drain (approximate)
COVE_LL = (-122.0700, 48.0130)       # the north cove where the engine lies (approximate)


def _merc(lon, lat):
    return (_R * math.radians(lon), _R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def _ls_data():
    if _D:
        return _D
    lake, roads = [], []
    wb = json.load(open(os.path.join(_MAPD, "wb.geojson")))
    for f in wb["features"]:
        if (f["properties"].get("GNIS_NAME") or "") != "Lake Stevens":
            continue
        g = f["geometry"]
        rings = g["coordinates"] if g["type"] == "Polygon" else [r for poly in g["coordinates"] for r in poly]
        for r in rings[:1]:
            lake.append(np.array([_merc(*c[:2]) for c in r]))
    for lyr, lvl in (("r_31", 1), ("r_32", 0)):
        p = os.path.join(_MAPD, lyr + ".geojson")
        if not os.path.exists(p):
            continue
        for f in json.load(open(p))["features"]:
            g = f["geometry"]
            if not g:
                continue
            nm = f["properties"].get("FULL_STREET_NAME") or f["properties"].get("full_street_name") or ""
            lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
            for ln in lines:
                roads.append((nm, lvl, np.array([_merc(*c[:2]) for c in ln])))
    _D.update(lake=lake, roads=roads)
    return _D


def cove(t, dur, cams=((0, -122.075, 48.003, 9.0),), pins=(), labels=(), mill=None, pond=None, spur=None, ditch=None,
         title=None, t0=0.3, hl=()):
    """Map of Lake Stevens from USGS layers. cams = [(t, lon, lat, metres per pixel)]; pins = [(t, (lon,lat), text, side)];
    mill/pond/spur/ditch = appearance time of the schematic overlays (or None)."""
    d = _ls_data()
    img = np.full((H, W, 3), (24, 26, 30), np.uint8)
    k = 0
    while k < len(cams) - 2 and t > cams[k + 1][0]:
        k += 1
    c0, c1 = cams[k], cams[min(k + 1, len(cams) - 1)]
    u = ease_io(prog(t, c0[0], max(1e-3, c1[0] - c0[0]))) if c1 is not c0 else 0.0
    lon, lat = lerp(c0[1], c1[1], u), lerp(c0[2], c1[2], u)
    mpp = math.exp(lerp(math.log(c0[3]), math.log(c1[3]), u))
    cx, cy = _merc(lon, lat)

    def scr(P):
        P = np.asarray(P, np.float64)
        return np.column_stack([(P[:, 0] - cx) / mpp + W / 2, (cy - P[:, 1]) / mpp + H / 2])

    def ll(lo, la):
        return scr([_merc(lo, la)])[0]

    for P in d["lake"]:
        q = scr(P)
        fill_poly(img, q, (34, 70, 96))
        aa_poly(img, q, (90, 140, 170), 3, closed=True)
    for nm, lvl, P in d["roads"]:
        q = scr(P)
        if q[:, 0].max() < -50 or q[:, 0].min() > W + 50 or q[:, 1].max() < -50 or q[:, 1].min() > H + 50:
            continue
        col = GOLD if nm in hl else (70, 72, 80) if lvl == 0 else (110, 110, 118)
        aa_poly(img, q, col, max(2, int((5 + 4 * lvl) * 6.0 / mpp)) if nm not in hl else max(4, int(10 * 6 / mpp)))
    if pond is not None:
        a = ease_out(prog(t, pond, 0.6))
        if a > 0:
            c = ll(*COVE_LL)
            rng = np.random.default_rng(2)
            polys = [scr(P).astype(np.float32) for P in d["lake"]]
            for i in range(int(140 * a)):
                ang = rng.uniform(0, 6.28)
                r = rng.uniform(0, 1) ** 0.5 * 220 * 6 / mpp
                x, y = c[0] + r * math.cos(ang) * 1.4, c[1] + r * math.sin(ang) * 0.8
                L = rng.uniform(10, 22) * 6 / mpp
                if not any(cv2.pointPolygonTest(pp, (float(x), float(y)), True) > L for pp in polys):
                    continue
                cv2.ellipse(img, (int(x), int(y)), (int(L), int(max(2, 3 * 6 / mpp))), int(rng.uniform(0, 180)), 0, 360, LOG, -1, cv2.LINE_AA)
            label(img, "ESTANQUE DE TRONCOS", c[0], c[1] + 200 * 6 / mpp, a, 46, WHITE, box=(18, 18, 20))
    if mill is not None:
        a = ease_out(prog(t, mill, 0.6))
        if a > 0:
            m = ll(*MILL_LL)
            s = min(6 / mpp, 1.6)
            fill_poly(img, np.array([[m[0] - 90 * s, m[1] - 50 * s], [m[0] + 90 * s, m[1] - 50 * s], [m[0] + 90 * s, m[1] + 40 * s],
                                     [m[0] - 90 * s, m[1] + 40 * s]]), (150, 120, 84))
            label(img, "ASERRADERO DE LOS RUCKER", m[0], m[1] - 90 * s - 20, a, 46, YELLOW, box=(18, 18, 20))
    if ditch is not None:
        a = ease_out(prog(t, ditch, 1.2))
        if a > 0:
            p0 = ll(-122.0660, 48.0150)
            pts = np.array([p0, ll(-122.0625, 48.0150), ll(-122.0600, 48.0135)])
            aa_poly(img, partial_line(pts, a), (120, 190, 230), max(3, int(18 / mpp)))
            label(img, "ZANJA NUEVA", pts[-1][0] + 20, pts[-1][1] + 40, a, 40, (160, 210, 240), anchor="l", box=(18, 18, 20))
    if spur is not None:
        a = ease_out(prog(t, spur, 1.6))
        if a > 0:
            pts = np.array([ll(-122.0690, 48.0160), ll(-122.0640, 48.0190), ll(-122.0560, 48.0230), ll(-122.0450, 48.0270)])
            q = partial_line(pts, a)
            aa_poly(img, q, (200, 200, 206), max(4, int(20 / mpp)))
            for i in range(0, len(q) - 1):
                pass
            label(img, "RAMAL DE TREN", pts[-1][0] - 40, pts[-1][1] - 40, a, 40, WHITE, anchor="r", box=(18, 18, 20))
    for pt in pins:
        pt0, (lo, la), txt = pt[0], pt[1], pt[2]
        side = pt[3] if len(pt) > 3 else "r"
        a = ease_out(prog(t, pt0, 0.4))
        if a <= 0:
            continue
        p = ll(lo, la)
        cv2.circle(img, (int(p[0]), int(p[1])), 14, YELLOW, -1, cv2.LINE_AA)
        cv2.circle(img, (int(p[0]), int(p[1])), 24, YELLOW, 3, cv2.LINE_AA)
        dx = {"r": 40, "l": -40}.get(side, 0)
        dy = {"t": -60, "b": 60}.get(side, 0)
        label(img, txt, p[0] + dx, p[1] + dy, a, 50, YELLOW, anchor="l" if side == "r" else "r" if side == "l" else "c", box=(18, 18, 20))
    for lb in labels:
        lt, (lo, la), txt = lb[0], lb[1], lb[2]
        size = lb[3] if len(lb) > 3 else 46
        col = lb[4] if len(lb) > 4 else WHITE
        a = ease_out(prog(t, lt, 0.4))
        if a > 0:
            p = ll(lo, la)
            label(img, txt, p[0], p[1], a, size, col, box=(18, 18, 20))
    if title:
        label(img, title, W / 2, 80, ease_out(prog(t, t0 - 0.2, 0.4)), 58, WHITE, box=(18, 18, 20))
    label(img, "CALLES Y LAGO: THE NATIONAL MAP (USGS) · ESQUEMA", 40, H - 40, 0.6, 26, GREY, anchor="l")
    return img


# ------------------------------------------------------------------ cards

def doors(t, dur, t0=0.3, items=("LA MARINA: «NO ES UN VEHÍCULO MILITAR»", "¿DE QUIÉN ES?", "EL LAGO: 14 PIES DE LODO",
                                  "LA OBRA: GRÚAS, CABLES, SIN VER NADA", "PERMISOS, ESTUDIOS, SEGUROS"), title="POR QUÉ SIGUE AHÍ",
          upto=None):
    img = background("dark_grid", t)
    label(img, title, W / 2, 120, ease_out(prog(t, t0 - 0.2, 0.4)), 70, WHITE, box=(18, 18, 20))
    n = len(items) if upto is None else upto
    for i, it in enumerate(items[:n]):
        a = ease_out(prog(t, t0 + i * 0.45, 0.3))
        y = 270 + i * 140
        cv2.rectangle(img, (300, y - 44), (388, y + 44), RED_ if a > 0.5 else (80, 80, 80), 5)
        if a > 0.5:
            cv2.line(img, (316, y - 28), (372, y + 28), RED_, 8, cv2.LINE_AA)
            cv2.line(img, (372, y - 28), (316, y + 28), RED_, 8, cv2.LINE_AA)
        label(img, it, 440, y - 4, a, 62, WHITE, anchor="l")
    return img


def whose(t, dur, t0=0.3):
    img = background("dark_grid", t)
    label(img, "¿DE QUIÉN ES?", W / 2, 200, ease_back(clamp(prog(t, t0, 0.5))), 130, YELLOW)
    rows = [("LOS HERMANOS RUCKER", "MUERTOS HACE DÉCADAS"), ("SU COMPAÑÍA", "YA NO EXISTE"),
            ("SIN DUEÑO CONOCIDO", "NO HAY A QUIÉN PEDIR PERMISO")]
    for i, (a_, b_) in enumerate(rows):
        a = ease_out(prog(t, t0 + 0.8 + i * 0.7, 0.4))
        y = 430 + i * 170
        label(img, a_, 860, y, a, 70, WHITE, anchor="r")
        cv2.line(img, (900, int(y)), (1010, int(y)), GREY, 5, cv2.LINE_AA)
        aa_poly(img, np.array([[990, y - 14], [1012, y], [990, y + 14]], np.float64), GREY, 5)
        label(img, b_, 1060, y, a, 60, RED_ if i < 2 else YELLOW, anchor="l")
    return img


def oregon(t, dur, t0=0.3):
    img = background("dark_grid", t)
    base, ppf = 260, 13.0
    cols = [("UN LAGO DE OREGON", 22, 0, "PIEZAS SUELTAS · CASI 2 AÑOS"), ("LAKE STEVENS", 35, 14, "UNA LOCOMOTORA ENTERA")]
    for i, (name, water, mud, note) in enumerate(cols):
        x = 620 + i * 680
        a = ease_out(prog(t, t0 + i * 0.8, 0.6))
        label(img, name, x, 160, a, 64, YELLOW if i else WHITE, box=(18, 18, 20))
        hw = water * ppf * a
        hm = mud * ppf * a
        cv2.rectangle(img, (int(x - 180), base), (int(x + 180), int(base + hw)), (34, 70, 96), -1)
        if hm > 0:
            cv2.rectangle(img, (int(x - 180), int(base + hw)), (int(x + 180), int(base + hw + hm)), (74, 62, 46), -1)
        label(img, f"{water} PIES DE AGUA", x, base + hw / 2, a, 50, WHITE)
        if mud:
            label(img, f"+ {mud} DE LODO", x, base + hw + hm / 2, a, 50, YELLOW)
        label(img, note, x, base + 49 * ppf + 80, a, 44, WHITE, box=(18, 18, 20))
    label(img, "VISIBILIDAD: 3 PULGADAS (≈ 8 CM)", 620, 860, ease_out(prog(t, t0 + 1.8, 0.5)), 44, GREY, box=(18, 18, 20))
    return img


def money(t, dur, t0=0.3, items=(("CALLE DE FESTIVALES", 2.5), ("MUSEO NUEVO", 4.0), ("SACAR LA LOCOMOTORA", 0.0))):
    img = background("dark_grid", t)
    label(img, "MILLONES DE DÓLARES", W / 2, 120, ease_out(prog(t, t0 - 0.2, 0.4)), 64, WHITE, box=(18, 18, 20))
    for i, (txt, v) in enumerate(items):
        a = ease_out(prog(t, t0 + i * 0.6, 0.8))
        y = 330 + i * 220
        w = 280 * v * a
        cv2.rectangle(img, (520, y - 50), (int(520 + max(w, 6)), y + 50), YELLOW if v else RED_, -1)
        label(img, txt, 480, y, ease_out(prog(t, t0 + i * 0.6, 0.3)), 60, WHITE, anchor="r")
        val = f"$ {v:.1f}".replace(".", ",").replace(",0", "") + " M" if v else "$ 0"
        label(img, val, 560 + w, y, ease_out(prog(t, t0 + i * 0.6 + 0.5, 0.3)), 66, YELLOW if v else RED_, anchor="l")
    return img


def two_sides(t, dur, t0=0.3, left=("EL ABUELO", "«YO LE TOQUÉ LA CAMPANA»"), right=("EL HIJO", "«CUENTOS DE PUEBLO»")):
    img = background("dark_grid", t)
    cv2.line(img, (W // 2, 160), (W // 2, H - 160), (120, 120, 126), 4)
    for i, (who, said) in enumerate((left, right)):
        x = W / 4 if i == 0 else 3 * W / 4
        a = ease_out(prog(t, t0 + i * 0.8, 0.5))
        label(img, who, x, 380, a, 90, YELLOW if i == 0 else WHITE)
        label(img, said, x, 520, a, 56, WHITE, fname="playfair_i" if False else "bebas")
    label(img, "NINGUNO PODÍA DEMOSTRAR NADA", W / 2, 840, ease_out(prog(t, t0 + 1.8, 0.5)), 60, RED_, box=(18, 18, 20))
    return img

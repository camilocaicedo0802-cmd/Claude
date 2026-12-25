"""Highway 87: diagrams drawn in code for this episode (all schematic, labelled ESQUEMA or RECREACIÓN).

The barrier strip in cross-section (Gulf, beach, dune, the road on the shell ridge, the marsh behind), the shore
retreating towards the road, the cycle of storms and repairs, the two hurricanes of 1989, the wetland trade (an acre
filled for an acre made), the permit years, the storm surge of Ike against a house on stilts, the three times the
money passed by (Bolivar, the gas plant, the beach), dollars per mile, the dredged sand as dump-truck loads, the dike
proposed in 2023 and who owns each dollar.
"""
import math

import cv2
import numpy as np

from engine import H, W, WHITE, YELLOW, clamp, ease_in, ease_io, ease_out, ease_back, lerp, prog
from gfx import background
from gfx2 import GREY, fill_poly, label
from gfx19 import _arrow, _vgrad
from gfx20 import _blend_poly, _glow, _man, _tag

RED_ = (232, 64, 56)
ORANGE = (236, 128, 40)
GREEN_ = (90, 200, 120)
BLUE_ = (110, 170, 220)
SKY_T, SKY_B = (44, 56, 74), (126, 140, 152)
SEA = (34, 62, 84)
SEA_HI = (84, 120, 140)
FOAM = (220, 230, 236)
SAND = (194, 172, 128)
SAND_DK = (150, 130, 94)
SHELL = (226, 214, 190)
MARSH = (70, 92, 58)
MARSH_DK = (46, 64, 40)
MARSH_W = (40, 70, 82)
ASPH = (52, 52, 56)
ASPH_HI = (120, 118, 110)
BOX = (18, 18, 20)
MONEY = (120, 200, 110)

# cross-section layout (screen px): sea on the left, marsh on the right
SEA_Y = 640
GROUND = 700


def _ground_y(x, shore):
    """Profile of the strip: sea floor, beach slope from the shore line, dune crest, the low shell ridge, the marsh."""
    if x < shore:
        return SEA_Y + 40 + (shore - x) * 0.12
    d = x - shore
    if d < 260:                       # beach
        return SEA_Y + 6 - d * 0.16
    if d < 420:                       # dune
        return SEA_Y - 36 - 60 * math.sin((d - 260) / 160 * math.pi)
    if d < 720:                       # shell ridge (the only firm ground)
        return SEA_Y - 40 - 4 * math.sin((d - 420) / 300 * math.pi)
    return SEA_Y + 4 + 10 * math.sin(x / 41.0)   # marsh, a little lower


def _sea(img, t, shore, y=SEA_Y, x0=0):
    cv2.rectangle(img, (x0, y), (int(shore) + 30, H), SEA, -1)
    for i in range(8):
        yy = y + 14 + i * 34
        xo = (t * 40 + i * 57) % 180
        for x in range(int(xo) - 180, int(shore), 180):
            cv2.line(img, (x, yy), (x + 70, yy), SEA_HI, 2, cv2.LINE_AA)


def _wave(img, t, shore, period=2.2, amp=1.0):
    """A breaker running up the beach."""
    k = (t % period) / period
    x = shore - 220 + 300 * ease_out(min(1.0, k * 1.3)) * amp
    a = 1 - k
    pts = [[x - 140, SEA_Y + 2], [x - 40, SEA_Y - 26 * a - 4], [x + 10, SEA_Y - 8], [x + 40, SEA_Y + 2]]
    _blend_poly(img, np.array(pts, np.float64), FOAM, 0.75 * a + 0.1)


def strip(t, dur, mode="place", t0=0.2):
    """modes: place (what lies on each side), ridge (the shell ridge, only firm ground), dig (they took its sand and
    shells), erode (the shore comes closer every storm, salt water eats the marsh from behind), near (under 100 ft)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, SEA_Y, SKY_T, SKY_B)
    shore = 420.0
    if mode == "erode":
        shore = lerp(380, 640, ease_io(prog(tt, 0.4, max(1.5, dur - 1.6))))
    ridge_drop = 0.0
    if mode == "dig":
        ridge_drop = 26 * ease_io(prog(tt, 0.8, 1.6))
    xs = np.arange(0, W + 8, 8)
    prof = []
    for x in xs:
        y = _ground_y(x, 420.0 if mode != "erode" else 420.0)
        if mode == "erode" and x < shore + 40:
            y = max(y, SEA_Y + 20 + (shore - x) * 0.1)
        if mode == "dig" and 420 + 430 < x < 420 + 700:
            y += ridge_drop
        prof.append([x, y])
    poly = prof + [[W + 8, H], [0, H]]
    fill_poly(img, np.array(poly, np.float64), SAND)
    _vgrad(img, SEA_Y + 150, H, SAND_DK, (92, 80, 62))
    # marsh behind (right): grass and still water
    for x in range(1150, W, 6):
        y = _ground_y(x, 420.0)
        hgt = 26 + 14 * math.sin(x * 0.37) + 6 * math.sin(t * 2 + x * 0.1)
        cv2.line(img, (x, int(y)), (x + 3, int(y - hgt)), MARSH if x % 12 else MARSH_DK, 3, cv2.LINE_AA)
    for cx in (1330, 1580, 1800):
        cv2.ellipse(img, (cx, int(SEA_Y + 26)), (90, 12), 0, 0, 360, MARSH_W, -1, cv2.LINE_AA)
    # shell speckle in the ridge
    rng = np.random.default_rng(4)
    for _ in range(160):
        x = rng.uniform(850, 1140)
        y = _ground_y(x, 420.0) + ridge_drop + rng.uniform(8, 60)
        cv2.ellipse(img, (int(x), int(y)), (5, 3), rng.uniform(0, 180), 0, 360, SHELL, -1, cv2.LINE_AA)
    # the road on the ridge
    ry = _ground_y(980, 420.0) + ridge_drop
    road_ok = not (mode == "erode" and shore > 560)
    cv2.rectangle(img, (900, int(ry - 12)), (1080, int(ry)), ASPH, -1)
    if road_ok:
        for x in range(910, 1080, 40):
            cv2.line(img, (x, int(ry - 6)), (x + 18, int(ry - 6)), YELLOW, 2)
    else:
        for x0_, x1_ in ((900, 950), (975, 1010), (1030, 1080)):
            fill_poly(img, np.array([[x0_, ry - 12], [x1_, ry - 14], [x1_ - 6, ry + 2], [x0_ + 4, ry]], np.float64), ASPH_HI)
    # a little car on the road
    if mode in ("place", "ridge", "near"):
        cx = 900 + (t * 60) % 180
        cv2.rectangle(img, (int(cx), int(ry - 34)), (int(cx + 46), int(ry - 14)), (200, 60, 50), -1)
        cv2.rectangle(img, (int(cx + 10), int(ry - 46)), (int(cx + 36), int(ry - 32)), (200, 60, 50), -1)
    _sea(img, t, shore)
    _wave(img, t, shore + 10)
    _wave(img, t + 1.1, shore + 10)
    a = lambda d: ease_out(prog(tt, d, 0.4))  # noqa: E731
    if mode == "place":
        label(img, "GOLFO DE MÉXICO", 200, 820, a(0.2), 54, WHITE)
        label(img, "PLAYA", 560, 560, a(0.6), 44, WHITE, box=BOX)
        label(img, "DUNA", 770, 470, a(0.9), 44, WHITE, box=BOX)
        label(img, "CARRETERA", 990, 520, a(1.2), 48, YELLOW, box=BOX)
        label(img, "HUMEDALES", 1600, 470, a(1.5), 54, WHITE, box=BOX)
        label(img, "UNA FRANJA DE TIERRA MUY ESTRECHA", W / 2, 120, a(0.1), 64, WHITE, box=BOX)
    elif mode == "ridge":
        k = a(0.3)
        _blend_poly(img, np.array([[850, ry + 4], [1140, ry + 4], [1140, ry + 64], [850, ry + 64]], np.float64), YELLOW, 0.35 * k)
        label(img, "LOMO DE ARENA Y CONCHAS", 1000, 320, k, 60, YELLOW, box=BOX)
        label(img, "UN POCO MÁS ALTO QUE EL PANTANO", 1000, 400, a(0.7), 44, WHITE)
        label(img, "DURANTE MILLAS, EL ÚNICO SUELO FIRME", W / 2, 120, a(1.2), 60, WHITE, box=BOX)
    elif mode == "dig":
        k = a(0.6)
        for i in range(3):
            y = ry + 30 - ((tt * 120 + i * 40) % 120)
            if k > 0.05:
                cv2.circle(img, (1000 + (i - 1) * 60, int(y)), 8, SHELL, -1, cv2.LINE_AA)
        _arrow(img, 1000, ry - 30, 1000, ry - 180, YELLOW, 6, 26)
        label(img, "SACARON ARENA Y CONCHAS DEL PROPIO LOMO", W / 2, 120, a(0.2), 60, WHITE, box=BOX)
        label(img, "LO QUE LO SOSTENÍA", 1000, 300, a(1.4), 64, RED_, box=BOX)
    elif mode == "erode":
        label(img, "LA COSTA RETROCEDE", 320, 140, a(0.2), 60, WHITE, box=BOX)
        _arrow(img, 330, 230, 520, 230, RED_, 6, 24)
        label(img, "TORMENTA A TORMENTA", 330, 300, a(0.5), 44, WHITE)
        k2 = a(1.2)
        label(img, "EL AGUA SALADA SE COME EL PANTANO", 1540, 140, k2, 48, WHITE, box=BOX)
        label(img, "≈ 14–15 PIES AL AÑO", 1540, 220, a(1.6), 60, YELLOW, box=BOX)
        if k2 > 0.05:
            _arrow(img, 1700, 280, 1520, 280, RED_, 6, 24)
    elif mode == "near":
        k = a(0.5)
        if k > 0.05:
            yy = 560
            _arrow(img, shore + 30, yy, 900, yy, YELLOW, 5, 22)
            _arrow(img, 900, yy, shore + 30, yy, YELLOW, 5, 22)
        label(img, "MENOS DE 100 PIES", (shore + 900) / 2, 480, k, 72, YELLOW, box=BOX)
        label(img, "≈ 30 METROS DEL AGUA", (shore + 900) / 2, 410, a(0.9), 40, WHITE)
    _tag(img, "ESQUEMA")
    return img


def cycle(t, dur, t0=0.2):
    """Storm -> broken road -> Texas pays -> reopened, round and round for more than 50 years."""
    tt = t - t0
    img = background("dark_grid", t)
    cx, cy, R = W / 2, H / 2 + 20, 290
    steps = [("TORMENTA", RED_), ("SE ROMPE", ORANGE), ("TEXAS PAGA", MONEY), ("SE REABRE", WHITE)]
    spin = tt * 0.9
    for i, (txt, col) in enumerate(steps):
        ang = -math.pi / 2 + i * math.pi / 2
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        k = ease_back(prog(tt, 0.2 + 0.35 * i, 0.4))
        on = int(spin) % 4 == i and tt > 1.8
        label(img, txt, x, y, k, 70 if on else 58, col, box=BOX)
    if tt > 0.4:
        for j in range(4):
            a0 = -math.pi / 2 + j * math.pi / 2 + 0.38
            a1 = a0 + math.pi / 2 - 0.76
            pts = [(cx + R * math.cos(a0 + (a1 - a0) * s / 20), cy + R * math.sin(a0 + (a1 - a0) * s / 20)) for s in range(21)]
            for p, q in zip(pts, pts[1:]):
                cv2.line(img, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), GREY, 4, cv2.LINE_AA)
            p, q = pts[-2], pts[-1]
            _arrow(img, p[0], p[1], q[0], q[1], GREY, 4, 22)
    label(img, "EL MAR COBRABA · EL ESTADO PAGABA", cx, 1010, ease_out(prog(tt, 1.6, 0.5)), 56, YELLOW, box=BOX)
    label(img, "MÁS DE 50 AÑOS", cx, 90, ease_out(prog(tt, 0.1, 0.4)), 64, WHITE, box=BOX)
    _tag(img, "ESQUEMA")
    return img


def trade(t, dur, t0=0.2):
    """An acre of marsh filled has to be paid with another acre made somewhere else, for the same animals."""
    tt = t - t0
    img = background("dark_grid", t)
    label(img, "POR CADA ACRE DE PANTANO QUE SE RELLENA…", W / 2, 120, ease_out(prog(tt, 0.1, 0.4)), 60, WHITE, box=BOX)
    for i, (x, title, col, fill) in enumerate(((560, "SE RELLENA", RED_, ASPH), (1360, "SE CREA OTRO", GREEN_, MARSH))):
        k = ease_back(prog(tt, 0.4 + i * 1.1, 0.5))
        s = 300 * k
        if s < 4:
            continue
        cv2.rectangle(img, (int(x - s), int(560 - s)), (int(x + s), int(560 + s)), fill, -1)
        cv2.rectangle(img, (int(x - s), int(560 - s)), (int(x + s), int(560 + s)), col, 5)
        if i == 1:
            for gx in range(int(x - s) + 12, int(x + s) - 6, 14):
                gy = 560 + s - 10
                cv2.line(img, (gx, int(gy)), (gx + 4, int(gy - 30 - 12 * math.sin(gx))), MARSH_DK, 3, cv2.LINE_AA)
        else:
            for yy in range(int(560 - s) + 30, int(560 + s), 60):
                cv2.line(img, (int(x - s) + 20, yy), (int(x + s) - 20, yy), (80, 80, 84), 2)
        label(img, "1 ACRE", x, 560, k, 90, WHITE)
        label(img, title, x, 920, k, 52, col, box=BOX)
    k3 = ease_out(prog(tt, 1.2, 0.5))
    if k3 > 0.05:
        _arrow(img, 900, 560, 1020, 560, YELLOW, 7, 28)
    label(img, "PARA LOS MISMOS CAIMANES Y LAS MISMAS AVES", W / 2, 1010, ease_out(prog(tt, 2.2, 0.5)), 46, YELLOW)
    _tag(img, "ESQUEMA")
    return img


def years(t, dur, y0=1990, y1=1997, title="EL PERMISO FEDERAL", sub="EL CONDADO TRABAJA", stamp=None, t0=0.2, step=None):
    """A year counter with paper piling up; optional stamp at the end (e.g. NO BASTA)."""
    tt = t - t0
    img = background("dark_grid", t)
    n = y1 - y0
    span = step * n if step else max(1.0, dur - 1.6)
    k = clamp(tt / span, 0, 1)
    yr = int(y0 + n * k + 1e-6)
    label(img, title, W / 2, 110, ease_out(prog(tt, 0.0, 0.4)), 60, WHITE, box=BOX)
    label(img, str(yr), W / 2 - 300, 560, 1.0, 300, YELLOW)
    pages = int(3 + 30 * k)
    for i in range(pages):
        y = 860 - i * 14
        x = W / 2 + 330 + 8 * math.sin(i * 1.7)
        cv2.rectangle(img, (int(x - 200), int(y - 10)), (int(x + 200), int(y + 4)), (226, 220, 202), -1)
        cv2.rectangle(img, (int(x - 200), int(y - 10)), (int(x + 200), int(y + 4)), (120, 116, 104), 1)
    label(img, sub, W / 2 + 330, 940, ease_out(prog(tt, 0.3, 0.4)), 40, WHITE)
    if stamp:
        ks = ease_back(prog(tt, span + 0.3, 0.35))
        if ks > 0.02:
            label(img, stamp, W / 2 + 330, 560, ks, 110, RED_, box=(40, 10, 10))
    _tag(img, "ESQUEMA")
    return img


def wind(t, dur, t0=0.2):
    """Jerry at Galveston (85 mph) against the wind here on the beach road (36 mph)."""
    tt = t - t0
    img = background("dark_grid", t)
    for i, (x, v, txt, sub, col) in enumerate(((560, 85, "GALVESTON", "JERRY AL TOCAR TIERRA", WHITE), (1360, 36, "AQUÍ", "EN LA PLAYA DE LA 87", YELLOW))):
        k = ease_out(prog(tt, 0.2 + i * 1.0, 1.0))
        cy, R = 600, 250
        cv2.ellipse(img, (x, cy), (R, R), 0, 180, 360, (60, 60, 66), 22, cv2.LINE_AA)
        frac = v / 100 * k
        cv2.ellipse(img, (x, cy), (R, R), 0, 180, 180 + 180 * frac, col, 22, cv2.LINE_AA)
        ang = math.pi + math.pi * frac
        cv2.line(img, (x, cy), (int(x + (R - 40) * math.cos(ang)), int(cy + (R - 40) * math.sin(ang))), col, 8, cv2.LINE_AA)
        cv2.circle(img, (x, cy), 18, col, -1, cv2.LINE_AA)
        label(img, f"{int(round(v * k))} MPH", x, cy + 110, ease_out(prog(tt, 0.2 + i * 1.0, 0.3)), 96, col)
        label(img, txt, x, cy - R - 90, ease_out(prog(tt, 0.1 + i * 1.0, 0.3)), 64, col, box=BOX)
        label(img, sub, x, cy + 210, ease_out(prog(tt, 0.3 + i * 1.0, 0.3)), 40, WHITE)
    _tag(img, "VIENTOS APROXIMADOS")
    return img


def surge(t, dur, ft=12, t0=0.2, title="IKE · SABINE PASS, 2008", pre="MÁS DE"):
    """Water rising against a house on stilts and a person: more than 12 ft of storm surge."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (40, 46, 56), (86, 96, 106))
    base, ppf = 980, 44.0
    cv2.rectangle(img, (0, base), (W, H), SAND_DK, -1)
    # house on stilts
    hx = 1220
    for px in (hx - 230, hx - 80, hx + 80, hx + 230):
        cv2.rectangle(img, (px - 10, int(base - 8 * ppf)), (px + 10, base), (110, 100, 86), -1)
    cv2.rectangle(img, (hx - 260, int(base - 13 * ppf)), (hx + 260, int(base - 8 * ppf)), (150, 140, 124), -1)
    fill_poly(img, np.array([[hx - 290, base - 13 * ppf], [hx, base - 16 * ppf], [hx + 290, base - 13 * ppf]], np.float64), (96, 70, 60))
    for wx in (hx - 160, hx + 60):
        cv2.rectangle(img, (wx, int(base - 12 * ppf)), (wx + 90, int(base - 9.4 * ppf)), (60, 70, 80), -1)
    # a man for scale (about 6 ft)
    _man(img, 560, base, 6 * ppf / 70, (24, 24, 26))
    label(img, "UNA PERSONA ≈ 6 PIES", 560, base + 48, ease_out(prog(tt, 0.2, 0.3)), 36, WHITE, box=BOX)
    # water
    k = ease_io(prog(tt, 0.6, max(1.6, dur - 2.0)))
    lvl = ft * k
    wy = base - lvl * ppf
    if lvl > 0.05:
        ov = img.copy()
        cv2.rectangle(ov, (0, int(wy)), (W, base), (58, 84, 100), -1)
        for i in range(10):
            xo = (t * 70 + i * 90) % 200
            for x in range(int(xo) - 200, W, 200):
                cv2.line(ov, (x, int(wy + 6 + i * 22)), (x + 80, int(wy + 6 + i * 22)), (96, 126, 140), 2, cv2.LINE_AA)
        img[:] = cv2.addWeighted(ov, 0.78, img, 0.22, 0)
        cv2.line(img, (0, int(wy)), (W, int(wy)), FOAM, 3, cv2.LINE_AA)
    # gauge
    gx = 160
    cv2.line(img, (gx, base), (gx, int(base - 14 * ppf)), WHITE, 4)
    for f in range(0, 15, 2):
        y = base - f * ppf
        cv2.line(img, (gx - 14, int(y)), (gx + 14, int(y)), WHITE, 3)
        label(img, f"{f}", gx - 50, y, 0.8, 34, GREY)
    label(img, f"+{lvl:.0f} PIES" if k < 1 else f"{pre} {ft} PIES", gx + 250, max(wy - 50, 120), ease_out(prog(tt, 0.6, 0.3)), 70, YELLOW, box=BOX)
    label(img, title, W / 2 + 300, 90, ease_out(prog(tt, 0.0, 0.4)), 54, WHITE, box=BOX)
    _tag(img, "ESQUEMA · MAREJADA CICLÓNICA")
    return img


def _dollar(img, x, y, a, s=1.0):
    if a <= 0.02:
        return
    ov = img.copy()
    cv2.rectangle(ov, (int(x - 38 * s), int(y - 20 * s)), (int(x + 38 * s), int(y + 20 * s)), (60, 140, 70), -1)
    cv2.rectangle(ov, (int(x - 38 * s), int(y - 20 * s)), (int(x + 38 * s), int(y + 20 * s)), (170, 230, 160), 2)
    cv2.circle(ov, (int(x), int(y)), int(12 * s), (170, 230, 160), 2, cv2.LINE_AA)
    img[:] = cv2.addWeighted(ov, a, img, 1 - a, 0)


def money_pass(t, dur, n=3, t0=0.2, final=False):
    """The broken beach road in the middle; the money flows past it n times (Bolivar, the gas plant, the beach)."""
    tt = t - t0
    img = background("dark_grid", t)
    ry = 560
    # the road: grey, broken in the middle
    cv2.line(img, (120, ry), (720, ry), (90, 90, 94), 26)
    cv2.line(img, (1200, ry), (1800, ry), (90, 90, 94), 26)
    for x in range(740, 1180, 46):
        fill_poly(img, np.array([[x, ry - 10], [x + 26, ry - 14], [x + 22, ry + 12], [x - 4, ry + 10]], np.float64), (70, 70, 72))
    label(img, "LAS 20 MILLAS DE LA PLAYA", W / 2, ry + 70, ease_out(prog(tt, 0.1, 0.4)), 44, WHITE)
    label(img, "0 $", W / 2, ry - 90, ease_out(prog(tt, 0.4, 0.4)), 96, RED_, box=BOX)
    flows = [("BOLIVAR · ≈ 21 M$", 190, BLUE_), ("PLANTA DE GAS · ≈ 140 M$", 800, ORANGE), ("LA PLAYA · DECENAS DE M$", 380, MONEY)]
    for i in range(n):
        nm, yy, col = flows[i]
        st = 0.5 + 0.9 * i if not final else 0.3 + 0.3 * i
        k = ease_io(prog(tt, st, 1.6))
        if k <= 0:
            continue
        path_y = yy
        x_end = lerp(-100, W + 100, k)
        for j in range(9):
            x = x_end - j * 120
            if -60 < x < W + 60:
                _dollar(img, x, path_y + 16 * math.sin(x / 90), 0.9 - j * 0.07)
        label(img, nm, W / 2, path_y - 60 if path_y < ry else path_y + 60, ease_out(prog(tt, st + 0.3, 0.4)), 48, col, box=BOX)
    if final:
        label(img, "TRES VECES A SU LADO · NINGUNA SE PARA", W / 2, 1010, ease_out(prog(tt, 1.4, 0.5)), 56, YELLOW)
    _tag(img, "ESQUEMA · CIFRAS APROXIMADAS")
    return img


def per_mile(t, dur, t0=0.2):
    """About 7 M$ a mile for the beach road (as a dike) against almost 40 M$ a mile for the gas plant's detour."""
    tt = t - t0
    img = background("dark_grid", t)
    label(img, "MILLONES DE DÓLARES POR MILLA", W / 2, 120, ease_out(prog(tt, 0.0, 0.4)), 60, WHITE, box=BOX)
    base, x0, bw = 900, 520, 320
    for i, (nm, v, col) in enumerate((("CARRETERA DE LA PLAYA", 7.3, YELLOW), ("DESVÍO DE LA PLANTA", 39.0, ORANGE))):
        k = ease_out(prog(tt, 0.3 + 1.0 * i, 0.9))
        hh = 640 * v / 40 * k
        x = x0 + i * 560
        cv2.rectangle(img, (x, int(base - hh)), (x + bw, base), col, -1)
        label(img, nm, x + bw / 2, base + 50, 1.0, 40, WHITE)
        label(img, f"≈ {v * k:.0f} M$", x + bw / 2, base - hh - 56, k, 80, col)
    label(img, "5 VECES MÁS BARATA", 680, 600, ease_back(prog(tt, 2.2, 0.4)), 64, WHITE, box=(30, 60, 30))
    _tag(img, "ESQUEMA · CIFRAS APROXIMADAS")
    return img


def trucks(t, dur, t0=0.2):
    """3 million cubic yards of sand: some 300,000 dump-truck loads."""
    tt = t - t0
    img = background("dark_grid", t)
    k = ease_out(prog(tt, 0.3, max(1.5, dur - 1.5)))
    cols, rows = 25, 10
    shown = int(cols * rows * k)
    for i in range(shown):
        cx = 260 + (i % cols) * 58
        cy = 300 + (i // cols) * 56
        cv2.rectangle(img, (cx - 22, cy - 10), (cx + 6, cy + 8), SAND, -1)
        cv2.rectangle(img, (cx + 6, cy - 4), (cx + 20, cy + 8), (200, 190, 60), -1)
        cv2.circle(img, (cx - 14, cy + 12), 5, (30, 30, 30), -1)
        cv2.circle(img, (cx + 12, cy + 12), 5, (30, 30, 30), -1)
    v = int(round(300000 * k / 1000)) * 1000
    label(img, f"≈ {v:,}".replace(",", ".") + " CARGAS DE CAMIÓN", W / 2, 140, 1.0, 72, YELLOW, box=BOX)
    label(img, "≈ 3 MILLONES DE YARDAS CÚBICAS DE ARENA", W / 2, 900, ease_out(prog(tt, 0.2, 0.4)), 52, WHITE)
    label(img, "CADA ICONO ≈ 1.200 CAMIONES", W - 260, H - 70, 0.7 * ease_out(prog(tt, 0.6, 0.4)), 30, GREY)
    _tag(img, "ESQUEMA")
    return img


def dike(t, dur, t0=0.2):
    """The 2023 idea: rebuild it as a dike with the road on top. About 150 M$ for the same 20 miles."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, SEA_Y, SKY_T, SKY_B)
    xs = np.arange(0, W + 8, 8)
    prof = [[x, SEA_Y + 20 if x < 600 else SEA_Y + 4 + 8 * math.sin(x / 41)] for x in xs]
    fill_poly(img, np.array(prof + [[W + 8, H], [0, H]], np.float64), SAND)
    k = ease_io(prog(tt, 0.3, 1.4))
    top = SEA_Y - 230 * k
    fill_poly(img, np.array([[620, SEA_Y + 10], [820, top], [1180, top], [1380, SEA_Y + 10]], np.float64), (128, 118, 100))
    if k > 0.6:
        cv2.rectangle(img, (840, int(top - 14)), (1160, int(top)), ASPH, -1)
        for x in range(850, 1160, 44):
            cv2.line(img, (x, int(top - 7)), (x + 20, int(top - 7)), YELLOW, 2)
    for x in range(1420, W, 6):
        hgt = 26 + 14 * math.sin(x * 0.37)
        cv2.line(img, (x, SEA_Y + 6), (x + 3, int(SEA_Y + 6 - hgt)), MARSH, 3, cv2.LINE_AA)
    _sea(img, t, 600)
    _wave(img, t, 600)
    label(img, "UN DIQUE CON LA CARRETERA ENCIMA", W / 2, 110, ease_out(prog(tt, 0.1, 0.4)), 60, WHITE, box=BOX)
    label(img, "≈ 150 MILLONES DE DÓLARES", W / 2, 230, ease_back(prog(tt, 1.6, 0.4)), 84, YELLOW, box=BOX)
    label(img, "LAS MISMAS 20 MILLAS", W / 2, 320, ease_out(prog(tt, 2.0, 0.4)), 44, WHITE)
    label(img, "GOLFO", 260, 840, 0.8, 50, WHITE)
    label(img, "REFUGIO", 1680, 840, 0.8, 50, WHITE)
    _tag(img, "ESQUEMA · PROPUESTA DE 2023")
    return img


def owners(t, dur, t0=0.2):
    """Every dollar had an owner and a reason; the beach road had none."""
    tt = t - t0
    img = background("dark_grid", t)
    label(img, "CADA DÓLAR TENÍA DUEÑO", W / 2, 110, ease_out(prog(tt, 0.0, 0.4)), 66, WHITE, box=BOX)
    rows = [("LA PLAYA", "FONDOS PARA LA COSTA · MULTAS DEL DERRAME", MONEY),
            ("EL DESVÍO", "LA EMPRESA DE GAS", ORANGE),
            ("BOLIVAR", "LA GENTE QUE LA USA CADA DÍA", BLUE_),
            ("LA PUERTA DE ATRÁS", "NADIE", RED_)]
    for i, (a_, b_, col) in enumerate(rows):
        y = 290 + i * 190
        k = ease_out(prog(tt, 0.4 + 0.7 * i, 0.4))
        label(img, a_, 560, y, k, 64, col, box=BOX)
        if k > 0.05:
            _arrow(img, 820, y, 960, y, GREY, 5, 20)
        label(img, b_, 1000, y, k, 50 if i < 3 else 72, WHITE if i < 3 else RED_, anchor="l")
    _tag(img, "ESQUEMA")
    return img


def evac(t, dur, t0=0.2):
    """Rita, September 2005: between 2.5 and almost 4 million people leaving at once; lines over 100 miles."""
    tt = t - t0
    img = background("dark_grid", t)
    k = ease_out(prog(tt, 0.2, 1.6))
    v = lerp(0, 3.7, k)
    label(img, "SEPTIEMBRE DE 2005 · RITA", W / 2, 120, ease_out(prog(tt, 0.0, 0.4)), 56, WHITE, box=BOX)
    label(img, f"{v:.1f}".replace(".", ",") + " MILLONES", W / 2, 420, 1.0, 170, YELLOW)
    label(img, "DE PERSONAS SALIERON A LA VEZ", W / 2, 560, ease_out(prog(tt, 0.4, 0.4)), 56, WHITE)
    label(img, "(ENTRE 2,5 Y CASI 4 MILLONES, SEGÚN LA FUENTE)", W / 2, 630, ease_out(prog(tt, 0.8, 0.4)), 34, GREY)
    ka = ease_io(prog(tt, 1.4, 1.6))
    if ka > 0:
        y = 820
        x1 = lerp(200, 1720, ka)
        cv2.line(img, (200, y), (int(x1), y), (70, 70, 74), 34)
        for x in range(210, int(x1), 26):
            cv2.rectangle(img, (x, y - 9), (x + 18, y + 9), (220, 70, 60) if (x // 26) % 3 else (230, 230, 230), -1)
        label(img, "FILAS DE MÁS DE 100 MILLAS", W / 2, 920, ease_out(prog(tt, 2.0, 0.4)), 60, YELLOW, box=BOX)
    _tag(img, "ESQUEMA · CIFRAS APROXIMADAS")
    return img


def marker(t, dur, t0=0.2, line2=None):
    """November 2007: the old beach road gets a Texas historical marker (a recreation, not the real plaque text)."""
    tt = t - t0
    img = background("dark_grid", t)
    k = ease_out(prog(tt, 0.0, 0.6))
    cx, cy, pw, ph = W / 2, 520 + (1 - k) * 40, 760, 700
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    cv2.rectangle(img, (x0 + 14, y0 + 14), (x0 + pw + 14, y0 + ph + 14), (8, 8, 10), -1)
    cv2.rectangle(img, (x0, y0), (x0 + pw, y0 + ph), (46, 48, 50), -1)
    cv2.rectangle(img, (x0 + 18, y0 + 18), (x0 + pw - 18, y0 + ph - 18), (176, 170, 150), 3, cv2.LINE_AA)
    # medallion with the lone star
    mx, my = int(cx), y0 + 120
    cv2.circle(img, (mx, my), 70, (176, 170, 150), 4, cv2.LINE_AA)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 52 if i % 2 == 0 else 21
        pts.append((mx + math.cos(a) * r, my + math.sin(a) * r))
    fill_poly(img, np.array(pts, np.float64), (176, 170, 150))
    label(img, "BEACH ROAD", cx, y0 + 260, k, 96, (226, 220, 200))
    lines = ["LA VIEJA CARRETERA DE LA PLAYA", "ENTRE SABINE PASS Y HIGH ISLAND", "· · ·", line2 or "PLACA HISTÓRICA DE TEXAS · 2007"]
    for i, ln in enumerate(lines):
        label(img, ln, cx, y0 + 380 + i * 66, ease_out(prog(tt, 0.5 + 0.25 * i, 0.4)), 40, (196, 190, 170))
    _tag(img, "RECREACIÓN")
    return img


# ------------------------------------------------------------------ half of the families came back (Jan 2009)
def half_houses(t, dur, n=20, title="ENERO DE 2009", big_="LA MITAD", sub="SOLO HABÍA VUELTO LA MITAD DE LAS FAMILIAS", t0=0.3):
    from gfx7 import _house
    img = background("dark_grid", t)
    cols, cell = 10, 130
    gx0, gy0 = W / 2 - cols * cell / 2 + cell / 2, 560
    for i in range(n):
        a = ease_out(prog(t, t0 + i * 0.05, 0.3))
        if a <= 0:
            continue
        x, y = gx0 + (i % cols) * cell, gy0 + (i // cols) * 170
        back = (i % 2 == 0)
        k = ease_out(prog(t, t0 + 1.4 + i * 0.03, 0.4))
        if back:
            col, roof = (236, 200, 120), (190, 120, 70)
        else:
            g = lerp(1.0, 0.32, k)
            col, roof = tuple(int(c * g) for c in (196, 190, 176)), tuple(int(c * g) for c in (130, 120, 110))
        _house(img, x, y, 40, col, roof, a)
    label(img, big_, W / 2, 170, ease_out(prog(t, 1.6, 0.4)), 130, YELLOW)
    label(img, title, W / 2, 290, ease_out(prog(t, 0.1, 0.3)), 56, WHITE)
    label(img, sub, W / 2, H - 120, ease_out(prog(t, 1.9, 0.4)), 48, WHITE)
    label(img, "ESQUEMA", W - 120, H - 40, 0.6, 26, GREY)
    return img

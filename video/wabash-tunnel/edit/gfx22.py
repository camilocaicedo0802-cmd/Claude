"""Wabash Tunnel: diagrams drawn in code for this episode (all schematic, labelled ESQUEMA or RECREACIÓN).

Mount Washington in elevation with the one-lane tunnel, the barriers, the river, the two stone piers and downtown;
Gould's bridge of 1904 (the two cantilever halves, the caissons, the first train, the dismantling of 1948); the crane
that fell on 19 October 1903; the ladder to a demolished house; the cars (4,500 expected, 150 counted, 600, 1,500 and
the big tunnels); the federal money as an apartment lease (20 M$ in 2007 down to 848 K$ in 2026); the three attempts
and the missing pieces; the fans that nobody could pay; the 87 buses stored in the dark; the repair bills.
"""
import math

import cv2
import numpy as np

from engine import H, W, WHITE, YELLOW, clamp, ease_in, ease_io, ease_out, lerp, prog
from gfx import background
from gfx2 import GREY, aa_poly, fill_poly, label, partial_line
from gfx19 import _arrow, _vgrad
from gfx20 import _blend_poly, _glow, _man, _smoke, _tag

RED_ = (232, 64, 56)
ORANGE = (236, 128, 40)
GREEN_ = (90, 200, 120)
BLUE_ = (110, 170, 220)
SKY_T, SKY_B = (40, 52, 70), (118, 132, 146)
HILL = (58, 66, 50)
HILL_DK = (40, 46, 36)
ROCK = (84, 80, 74)
STONE = (96, 90, 82)
STONE_DK = (62, 58, 54)
WATER = (34, 58, 76)
WATER_HI = (70, 104, 126)
BED = (58, 50, 42)
STEEL = (64, 66, 72)
STEEL_HI = (120, 124, 132)
CITY = (70, 76, 88)
CITY_DK = (48, 52, 62)
WIN = (226, 200, 120)
INK = (34, 30, 26)
PAPER = (226, 220, 202)
BOX = (18, 18, 20)

# elevation layout (screen px)
PORTAL = 690          # north portal of the tunnel (face of the hill over the river)
TUN_Y = 700           # tunnel level
BANK_S, BANK_N = 740, 1320
WY = 812              # water surface
RIVERBED = 930
DECK = 560            # deck of Gould's bridge
PIER_S, PIER_N = 800, 1260
TERM_X = 1420         # the terminal downtown


def _hill_y(x):
    """Mount Washington seen from the side: the steep face drops to the river at the north portal."""
    if x > BANK_S + 10:
        return WY + 30
    if x > PORTAL:
        return lerp(TUN_Y + 30, WY + 30, (x - PORTAL) / (BANK_S + 10 - PORTAL))
    k = (PORTAL - x) / PORTAL
    return TUN_Y + 30 - 470 * math.sin(min(1.0, k * 1.7) * math.pi / 2) ** 0.8 + 10 * math.sin(x / 37.0) + 6 * math.sin(x / 13.0)


def _sky(img, night=False):
    if night:
        _vgrad(img, 0, H, (8, 10, 18), (30, 36, 52))
    else:
        _vgrad(img, 0, H, SKY_T, SKY_B)


def _city(img, a=1.0, lit=False):
    if a <= 0.01:
        return
    ov = img.copy() if a < 0.99 else img
    rng = np.random.default_rng(11)
    x = BANK_N + 20
    base = WY + 20
    while x < W + 40:
        w = rng.uniform(60, 130)
        hgt = rng.uniform(160, 520)
        col = CITY if rng.uniform() < 0.5 else CITY_DK
        cv2.rectangle(ov, (int(x), int(base - hgt)), (int(x + w), int(base)), col, -1)
        if lit:
            for yy in range(int(base - hgt + 14), int(base - 10), 22):
                for xx in range(int(x + 8), int(x + w - 8), 18):
                    if rng.uniform() < 0.45:
                        cv2.rectangle(ov, (xx, yy), (xx + 7, yy + 9), WIN, -1)
        x += w + rng.uniform(4, 16)
    cv2.rectangle(ov, (BANK_N - 10, WY + 18), (W, H), (52, 54, 56), -1)
    if a < 0.99:
        cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _river(img, t=0.0):
    cv2.rectangle(img, (BANK_S, WY), (BANK_N, RIVERBED), WATER, -1)
    for i in range(6):
        y = WY + 6 + i * 18
        xo = (t * 30 + i * 70) % 140
        for x in range(BANK_S + int(xo), BANK_N, 140):
            cv2.line(img, (x, y), (min(BANK_N, x + 50), y), WATER_HI, 2, cv2.LINE_AA)
    cv2.rectangle(img, (BANK_S - 60, RIVERBED), (BANK_N + 60, H), BED, -1)


def _hill(img, tunnel=True, barrier=1.0, lane_col=(16, 16, 18)):
    xs = np.linspace(-20, BANK_S + 12, 200)
    prof = np.column_stack([xs, [_hill_y(x) for x in xs]])
    fill_poly(img, np.vstack([prof, [[BANK_S + 12, H], [-20, H]]]), HILL)
    for i in range(1, 7):
        aa_poly(img, prof + np.array([0, i * 46]), HILL_DK, 2)
    rng = np.random.default_rng(5)
    for i in range(46):
        x = rng.uniform(20, PORTAL - 30)
        y = _hill_y(x)
        h = rng.uniform(14, 26)
        fill_poly(img, [[x - h * 0.3, y + 3], [x, y - h], [x + h * 0.3, y + 3]], (44, 62, 40))
    # houses on the crest (the neighbourhoods on the other side of the mountain)
    for x in (120, 210, 300):
        y = _hill_y(x)
        cv2.rectangle(img, (x - 22, int(y - 30)), (x + 22, int(y + 4)), (110, 96, 80), -1)
        fill_poly(img, [[x - 28, y - 30], [x, y - 50], [x + 28, y - 30]], (80, 64, 54))
    if tunnel:
        cv2.rectangle(img, (-10, TUN_Y - 16), (PORTAL, TUN_Y + 16), lane_col, -1)
        cv2.line(img, (-10, TUN_Y - 16), (PORTAL, TUN_Y - 16), YELLOW, 3, cv2.LINE_AA)
        cv2.line(img, (-10, TUN_Y + 16), (PORTAL, TUN_Y + 16), YELLOW, 3, cv2.LINE_AA)
        # concrete portal block
        cv2.rectangle(img, (PORTAL - 8, TUN_Y - 44), (PORTAL + 18, TUN_Y + 30), (150, 148, 140), -1)
        cv2.rectangle(img, (PORTAL - 8, TUN_Y - 16), (PORTAL + 18, TUN_Y + 16), lane_col, -1)
        if barrier > 0.01:
            _barrier(img, PORTAL + 34, TUN_Y + 16, barrier)
    # road along the river (West Carson Street)
    cv2.rectangle(img, (PORTAL + 20, int(_hill_y(PORTAL + 40)) - 4), (BANK_S + 12, int(_hill_y(PORTAL + 40)) + 4), (90, 90, 88), -1)
    return prof


def _barrier(img, x, y, down=1.0, s=1.0):
    """Gate arm on a post: down=1 closed (horizontal), 0 raised (vertical)."""
    ang = lerp(-math.pi / 2, 0.0, down)
    cv2.rectangle(img, (int(x - 5 * s), int(y - 40 * s)), (int(x + 5 * s), int(y)), (200, 200, 196), -1)
    L = 90 * s
    x1, y1 = x + L * math.cos(ang) * -1, y - 34 * s + L * math.sin(ang)
    for k in range(6):
        a0, a1 = k / 6, (k + 1) / 6
        p0 = (lerp(x, x1, a0), lerp(y - 34 * s, y1, a0))
        p1 = (lerp(x, x1, a1), lerp(y - 34 * s, y1, a1))
        cv2.line(img, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), RED_ if k % 2 == 0 else WHITE, max(3, int(8 * s)), cv2.LINE_AA)


def _pier(img, x, top=DECK + 70, a=1.0, w=56, black=True):
    if a <= 0.01:
        return
    ov = img.copy() if a < 0.99 else img
    col = (52, 50, 48) if black else STONE
    fill_poly(ov, [[x - w / 2 - 10, RIVERBED + 4], [x - w / 2, top], [x + w / 2, top], [x + w / 2 + 10, RIVERBED + 4]], col)
    for y in range(int(top) + 22, RIVERBED, 22):
        cv2.line(ov, (int(x - w / 2), y), (int(x + w / 2), y), STONE_DK, 1, cv2.LINE_AA)
    cv2.rectangle(ov, (int(x - w / 2 - 6), int(top - 10)), (int(x + w / 2 + 6), int(top)), (70, 66, 62), -1)
    if a < 0.99:
        cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _truss_pts(x0, x1, deck=DECK, hgt=90, panels=16):
    top, bot = [], []
    for i in range(panels + 1):
        x = lerp(x0, x1, i / panels)
        # cantilever: deeper over the piers, shallow at mid-span
        d = min(abs(x - PIER_S), abs(x - PIER_N))
        hh = hgt * (1.0 + 0.9 * math.exp(-(d / 140) ** 2))
        top.append((x, deck - hh))
        bot.append((x, deck))
    return top, bot


def _bridge(img, k=1.0, a=1.0, x0=PORTAL + 20, x1=TERM_X - 10, col=STEEL, gap=0.0):
    """Gould's bridge, drawn from both banks towards the middle: k = built fraction; gap = px missing at mid-span."""
    if a <= 0.01 or k <= 0.0:
        return
    ov = img.copy() if a < 0.99 else img
    mid = (PIER_S + PIER_N) / 2
    top, bot = _truss_pts(x0, x1)
    reach_s = lerp(PIER_S, mid - gap / 2, k) if k < 1 or gap > 0 else x1
    reach_n = lerp(PIER_N, mid + gap / 2, k) if k < 1 or gap > 0 else x0

    def keep(x):
        return x <= reach_s or x >= reach_n or (gap == 0 and k >= 1)

    for i in range(len(top) - 1):
        (xa, ya), (xb, yb) = top[i], top[i + 1]
        if keep(xa) and keep(xb):
            cv2.line(ov, (int(xa), int(ya)), (int(xb), int(yb)), col, 6, cv2.LINE_AA)
            cv2.line(ov, (int(bot[i][0]), int(bot[i][1])), (int(bot[i + 1][0]), int(bot[i + 1][1])), col, 8, cv2.LINE_AA)
            cv2.line(ov, (int(xa), int(ya)), (int(bot[i + 1][0]), int(bot[i + 1][1])), col, 3, cv2.LINE_AA)
            cv2.line(ov, (int(xb), int(yb)), (int(bot[i][0]), int(bot[i][1])), col, 3, cv2.LINE_AA)
            cv2.line(ov, (int(xa), int(ya)), (int(bot[i][0]), int(bot[i][1])), col, 3, cv2.LINE_AA)
    if a < 0.99:
        cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _terminal(img, a=1.0, fire=0.0, t=0.0):
    if a <= 0.01:
        return
    ov = img.copy() if a < 0.99 else img
    x0, x1, base = TERM_X - 10, TERM_X + 170, WY + 20
    top = base - 11 * 34
    cv2.rectangle(ov, (x0, top), (x1, base), (150, 112, 86), -1)
    for f in range(11):
        y = base - (f + 1) * 34 + 10
        for xx in range(x0 + 14, x1 - 14, 30):
            cv2.rectangle(ov, (xx, y), (xx + 14, y + 16), (70, 56, 46), -1)
    if a < 0.99:
        cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _train_on(img, x, y=DECK, n=6, w=56, col=(40, 40, 44)):
    for i in range(n):
        cx = x - i * (w + 6)
        cv2.rectangle(img, (int(cx - w), int(y - 30)), (int(cx), int(y - 4)), (190, 150, 60) if i == 0 else col, -1)
        cv2.circle(img, (int(cx - w + 10), int(y - 2)), 5, (20, 20, 20), -1)
        cv2.circle(img, (int(cx - 10), int(y - 2)), 5, (20, 20, 20), -1)
    _smoke(img, x - 14, y - 40, x / 300.0, a=0.5, spread=0.6, n=6, up=160)


def profile(t, dur, mode="today", t0=0.2):
    """Mount Washington, the river and downtown in elevation.
    modes: today (tunnel + two piers, no bridge), bridge (Gould's bridge drawn in), halves (the two halves almost
    touching, Oct 1903), caisson (piers down to bedrock), train (first train, July 1904), gone (dismantled in 1948),
    exit (the north portal opens onto nothing)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _sky(img)
    _city(img, 1.0, lit=False)
    _river(img, t)
    _hill(img, tunnel=True, barrier=1.0 if mode in ("today", "exit") else 0.0)
    piers_black = mode in ("today", "exit", "gone")
    for x in (PIER_S, PIER_N):
        _pier(img, x, black=piers_black)
    if mode == "today":
        k = ease_out(prog(tt, 0.2, 0.6))
        label(img, "MOUNT WASHINGTON", 330, 300, k, 54, WHITE, box=BOX)
        label(img, "RÍO MONONGAHELA", (BANK_S + BANK_N) / 2, 990, ease_out(prog(tt, 0.6, 0.6)), 44, BLUE_)
        label(img, "CENTRO", 1690, 260, ease_out(prog(tt, 0.9, 0.6)), 54, WHITE, box=BOX)
        k2 = ease_out(prog(tt, 1.3, 0.6))
        label(img, "DOS PILARES QUE NO SOSTIENEN NADA", (PIER_S + PIER_N) / 2, DECK - 120, k2, 50, YELLOW, box=BOX)
        for x in (PIER_S, PIER_N):
            _arrow(img, (PIER_S + PIER_N) / 2 + (x - (PIER_S + PIER_N) / 2) * 0.55, DECK - 80, x, DECK + 40, YELLOW, 4, 18) if k2 > 0.95 else None
        label(img, "TÚNEL", 360, TUN_Y - 54, ease_out(prog(tt, 0.4, 0.6)), 44, YELLOW, box=BOX)
    elif mode == "exit":
        k = ease_io(prog(tt, 0.2, 1.4))
        # a car drives out of the portal and stops at the street
        x = lerp(PORTAL - 260, PORTAL + 60, k)
        cv2.rectangle(img, (int(x - 40), TUN_Y - 4), (int(x), TUN_Y + 14), (150, 40, 36), -1)
        k2 = ease_out(prog(tt, 1.2, 0.6))
        label(img, "BOCA NORTE", PORTAL, TUN_Y - 120, k2, 48, WHITE, box=BOX)
        label(img, "WEST CARSON STREET", PORTAL + 80, WY + 70, ease_out(prog(tt, 1.6, 0.6)), 34, WHITE)
        label(img, "¿Y EL PUENTE?", (PIER_S + PIER_N) / 2, DECK - 80, ease_out(prog(tt, 2.2, 0.6)), 72, YELLOW, box=BOX)
        if prog(tt, 2.2, 0.6) > 0.5:
            for i in range(14):
                xx = lerp(PORTAL + 30, TERM_X, i / 14)
                cv2.line(img, (int(xx), DECK), (int(xx + 30), DECK), YELLOW, 3, cv2.LINE_AA)
    elif mode == "bridge":
        k = ease_io(prog(tt, 0.2, max(1.2, dur - 1.2)))
        _terminal(img, ease_out(prog(tt, 0.0, 0.6)))
        _bridge(img, k)
        label(img, "1904: EL PUENTE DE GOULD", W / 2, 150, ease_out(prog(tt, 0.3, 0.6)), 64, YELLOW, box=BOX)
        label(img, "TÚNEL", 360, TUN_Y - 54, 1.0, 40, WHITE, box=BOX)
        label(img, "TERMINAL", TERM_X + 80, 360, ease_out(prog(tt, 0.8, 0.6)), 40, WHITE, box=BOX)
    elif mode == "halves":
        k = ease_out(prog(tt, 0.0, max(1.0, dur - 1.5)))
        _terminal(img, 1.0)
        _bridge(img, 1.0, gap=lerp(260, 40, k))
        mid = (PIER_S + PIER_N) / 2
        label(img, "SOLO LES FALTABA TOCARSE", mid, 150, ease_out(prog(tt, 0.4, 0.6)), 62, YELLOW, box=BOX)
        _arrow(img, mid - 140, DECK - 200, mid - 30, DECK - 200, YELLOW, 5, 20)
        _arrow(img, mid + 140, DECK - 200, mid + 30, DECK - 200, YELLOW, 5, 20)
        label(img, "100 PIES SOBRE EL RÍO", PIER_S + 200, DECK + 120, ease_out(prog(tt, 1.0, 0.6)), 36, WHITE, box=BOX)
    elif mode == "caisson":
        _bridge(img, 1.0, gap=120, a=0.35)
        # cut-away below the riverbed: caissons down to rock
        rock_y = RIVERBED + 120
        cv2.rectangle(img, (BANK_S - 60, rock_y), (BANK_N + 60, H), (90, 84, 78), -1)
        for y in range(rock_y + 14, H, 16):
            cv2.line(img, (BANK_S - 60, y), (BANK_N + 60, y), (74, 70, 64), 1)
        k = ease_out(prog(tt, 0.3, 1.6))
        for x in (PIER_S, PIER_N):
            yb = lerp(RIVERBED, rock_y, k)
            cv2.rectangle(img, (int(x - 46), RIVERBED), (int(x + 46), int(yb)), (120, 112, 100), -1)
            cv2.rectangle(img, (int(x - 46), RIVERBED), (int(x + 46), int(yb)), YELLOW, 3)
            if k > 0.2:
                _man(img, x - 12, yb - 6, 0.42, (24, 24, 26), lamp=True)
                _man(img, x + 16, yb - 6, 0.42, (24, 24, 26), lamp=True)
        a2 = ease_out(prog(tt, 1.6, 0.6))
        cv2.line(img, (BANK_N - 150, RIVERBED), (BANK_N - 150, rock_y), YELLOW, 4, cv2.LINE_AA) if a2 > 0.5 else None
        label(img, "80 PIES BAJO EL FONDO", 1000, (RIVERBED + rock_y) / 2 - 4, a2, 46, YELLOW, box=BOX)
        label(img, "ROCA FIRME", 1000, rock_y + 60, a2, 40, WHITE)
        label(img, "CAJONES", PIER_S, RIVERBED - 40, ease_out(prog(tt, 0.6, 0.6)), 36, WHITE, box=BOX)
    elif mode == "train":
        _terminal(img, 1.0)
        _bridge(img, 1.0)
        k = ease_io(prog(tt, 0.4, max(2.0, dur - 0.8)))
        x = lerp(PORTAL - 80, TERM_X + 260, k)
        _train_on(img, x)
        label(img, "2 DE JULIO DE 1904", W / 2, 150, ease_out(prog(tt, 0.2, 0.6)), 64, YELLOW, box=BOX)
        label(img, "PRIMER TREN HACIA ST. LOUIS", W / 2, 230, ease_out(prog(tt, 0.6, 0.6)), 44, WHITE)
    elif mode == "new":
        k = ease_io(prog(tt, 0.4, max(1.4, dur - 1.4)))
        _bridge(img, k, col=(60, 190, 235))
        label(img, "AÑOS 90: UN PUENTE NUEVO", W / 2, 150, ease_out(prog(tt, 0.2, 0.6)), 64, YELLOW, box=BOX)
        label(img, "SOBRE LOS MISMOS PILARES", W / 2, 230, ease_out(prog(tt, 1.0, 0.6)), 46, WHITE)
        label(img, "PROYECTO", (PIER_S + PIER_N) / 2, DECK + 120, ease_out(prog(tt, 1.4, 0.6)), 36, WHITE, box=BOX)
    elif mode == "gone":
        k = ease_io(prog(tt, 0.3, max(1.5, dur - 1.0)))
        _terminal(img, 1.0 - k)
        _bridge(img, 1.0, a=1.0 - k)
        label(img, "1948: DESMONTADO", W / 2, 150, ease_out(prog(tt, 0.2, 0.6)), 64, YELLOW, box=BOX)
        label(img, "SE QUEDAN LOS PILARES… Y EL TÚNEL", W / 2, 230, ease_out(prog(tt, 1.4, 0.6)), 46, WHITE)
    _tag(img, "RECREACIÓN" if mode in ("halves", "caisson", "train", "gone", "bridge") else "ESQUEMA")  # new = ESQUEMA
    return img


# ------------------------------------------------------------------ the tunnel itself: one lane, barriers, carpool

def _car_side(img, x, y, s=1.0, col=(150, 40, 36), lights=True, facing=1, people=1):
    w, h = 110 * s, 34 * s
    x0 = x - w / 2
    fill_poly(img, [[x0, y], [x0, y - h * 0.6], [x0 + w * 0.22, y - h * 0.62], [x0 + w * 0.34, y - h], [x0 + w * 0.72, y - h],
                    [x0 + w * 0.86, y - h * 0.6], [x0 + w, y - h * 0.55], [x0 + w, y]], col)
    for cx in (x0 + w * 0.22, x0 + w * 0.8):
        cv2.circle(img, (int(cx), int(y)), int(11 * s), (20, 20, 22), -1, cv2.LINE_AA)
    for i in range(people):
        px = x0 + w * (0.62 if facing > 0 else 0.42) - i * w * 0.18 * facing
        cv2.circle(img, (int(px), int(y - h * 0.8)), int(6 * s), (230, 200, 160), -1, cv2.LINE_AA)
    if lights:
        fx = x0 + w if facing > 0 else x0
        _glow(img, fx, y - h * 0.45, 60 * s, (255, 240, 190), 0.6)


def lane(t, dur, mode="one", t0=0.2):
    """The tunnel seen from the side, stretched across the screen: one lane, a barrier at each end.
    modes: one (a single lane), am (towards town in the morning), pm (back in the afternoon), carpool (two or more
    people), empty (crossing end to end without another car), length (3,300 ft)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (30, 30, 28), (60, 58, 54))
    y0, y1 = 470, 690
    # rock above and below
    rng = np.random.default_rng(8)
    for i in range(120):
        x, y = rng.uniform(0, W), rng.uniform(0, y0 - 40)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(3, 9)), (70, 66, 60), -1, cv2.LINE_AA)
    cv2.rectangle(img, (150, y0), (W - 150, y1), (22, 22, 24), -1)
    cv2.rectangle(img, (150, y0), (W - 150, y1), YELLOW, 4)
    for x in range(220, W - 150, 140):
        _glow(img, x, y0 + 16, 70, (255, 214, 140), 0.35)
        cv2.rectangle(img, (x - 18, y0 + 6), (x + 18, y0 + 12), (255, 230, 170), -1)
    cv2.line(img, (150, y1 - 24), (W - 150, y1 - 24), (90, 90, 86), 3)
    for x in range(170, W - 160, 70):
        cv2.line(img, (x, y1 - 10), (x + 34, y1 - 10), YELLOW, 3)
    # the two barriers
    open_k = 1.0
    if mode == "carpool":
        open_k = ease_io(prog(tt, 1.2, 0.8))
    for bx in (110, W - 110):
        _barrier(img, bx, y1, 1.0 - open_k, 1.1)
    if mode in ("one", "length"):
        label(img, "UN SOLO CARRIL", W / 2, 300, ease_out(prog(tt, 0.2, 0.6)), 84, YELLOW, box=BOX)
        if mode == "length":
            k = ease_out(prog(tt, 0.5, 1.2))
            xe = lerp(150, W - 150, k)
            cv2.line(img, (150, 820), (int(xe), 820), YELLOW, 5, cv2.LINE_AA)
            cv2.line(img, (150, 800), (150, 840), YELLOW, 5)
            if k > 0.98:
                cv2.line(img, (W - 150, 800), (W - 150, 840), YELLOW, 5)
            label(img, "MÁS DE 3.300 PIES · 1 KM", W / 2, 890, ease_out(prog(tt, 1.2, 0.6)), 60, WHITE, box=BOX)
        else:
            label(img, "BARRERA", 110, 790, ease_out(prog(tt, 0.8, 0.6)), 40, WHITE, box=BOX)
            label(img, "BARRERA", W - 110, 790, ease_out(prog(tt, 0.8, 0.6)), 40, WHITE, box=BOX)
        k = (tt * 0.12) % 1.0
        _car_side(img, lerp(140, W - 140, k), y1 - 30, 1.0)
    elif mode in ("am", "pm"):
        fac = 1 if mode == "am" else -1
        lab = "POR LA MAÑANA: HACIA EL CENTRO" if mode == "am" else "POR LA TARDE: DE VUELTA"
        label(img, lab, W / 2, 300, ease_out(prog(tt, 0.2, 0.6)), 66, YELLOW, box=BOX)
        for i in range(3):
            k = ((tt * 0.16 + i / 3) % 1.0)
            x = lerp(100, W - 100, k) if fac > 0 else lerp(W - 100, 100, k)
            _car_side(img, x, y1 - 30, 0.9, [(150, 40, 36), (40, 80, 150), (200, 200, 200)][i], facing=fac)
        _arrow(img, W / 2 - 220 * fac, 400, W / 2 + 220 * fac, 400, YELLOW, 6, 26)
        label(img, "CENTRO" if fac > 0 else "BARRIOS DEL SUR", W - 260 if fac > 0 else 260, 860, 1.0, 46, WHITE, box=BOX)
    elif mode == "carpool":
        label(img, "SOLO CARROS CON 2 PERSONAS O MÁS", W / 2, 300, ease_out(prog(tt, 0.2, 0.6)), 62, YELLOW, box=BOX)
        k = ease_io(prog(tt, 0.2, 1.2))
        x = lerp(-60, 260, k) + max(0.0, tt - 2.0) * 260
        _car_side(img, x, y1 - 30, 1.0, people=2)
        label(img, "2+", 110, 380, ease_out(prog(tt, 0.6, 0.4)), 90, GREEN_, box=BOX)
    elif mode == "any":
        label(img, "CUALQUIER CARRO, AUNQUE VAYA UNA SOLA PERSONA", W / 2, 300, ease_out(prog(tt, 0.2, 0.6)), 56, YELLOW, box=BOX)
        for i in range(3):
            k = ((tt * 0.16 + i / 3) % 1.0)
            _car_side(img, lerp(100, W - 100, k), y1 - 30, 0.9, [(150, 40, 36), (40, 80, 150), (200, 200, 200)][i], people=1)
        label(img, "1", 110, 380, ease_out(prog(tt, 0.6, 0.4)), 90, GREEN_, box=BOX)
    elif mode == "empty":
        label(img, "DE PUNTA A PUNTA, SIN VER OTRO CARRO", W / 2, 300, ease_out(prog(tt, 0.2, 0.6)), 60, YELLOW, box=BOX)
        k = ease_io(prog(tt, 0.2, max(2.0, dur - 0.4)))
        _car_side(img, lerp(120, W - 120, k), y1 - 30, 1.0)
    _tag(img)
    return img


# ------------------------------------------------------------------ the crane of 19 October 1903

def crane(t, dur, mode="lift", t0=0.2, fall_t=2.0):
    """One cantilever arm over the river with the traveller crane on top lifting steel from a barge.
    modes: lift (the load rises), fall (the top of the crane gives way and the structure comes down), siren."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, 760, (150, 156, 160), (196, 196, 190))
    cv2.rectangle(img, (0, 760), (W, H), WATER, -1)
    for i in range(10):
        y = 770 + i * 26
        xo = (t * 26 + i * 90) % 180
        for x in range(int(xo) - 180, W, 180):
            cv2.line(img, (x, y), (x + 70, y), WATER_HI, 2, cv2.LINE_AA)
    # pier and the arm reaching out to the right
    _deck = 430
    fill_poly(img, [[300, 1080], [320, _deck + 60], [400, _deck + 60], [420, 1080]], (70, 66, 62))
    for i in range(10):
        x0 = 140 + i * 110
        cv2.line(img, (x0, _deck), (x0 + 110, _deck), STEEL, 10, cv2.LINE_AA)
        hh = 150 - i * 9
        cv2.line(img, (x0, _deck - hh), (x0 + 110, _deck - (hh - 9)), STEEL, 6, cv2.LINE_AA)
        cv2.line(img, (x0, _deck - hh), (x0 + 110, _deck), STEEL, 3, cv2.LINE_AA)
        cv2.line(img, (x0, _deck - hh), (x0, _deck), STEEL, 3, cv2.LINE_AA)
    end_x = 1240
    # barge below with steel
    bx = 1400
    fill_poly(img, [[bx - 220, 770], [bx + 220, 770], [bx + 190, 820], [bx - 190, 820]], (60, 44, 34))
    cv2.rectangle(img, (bx - 160, 740), (bx + 160, 770), (90, 90, 96), -1)
    k_fall = ease_in(prog(tt, fall_t, 1.4)) if mode == "fall" else 0.0
    # the traveller crane: legs on the deck end, a boom reaching out over the barge
    cx = end_x - 60
    piv = np.array([cx, _deck - 260.0])
    ang = lerp(0.0, 1.15, k_fall)
    drop = 520 * k_fall ** 2

    def rot(p):
        v = np.array(p, float) - piv
        c, s = math.cos(ang), math.sin(ang)
        return piv + np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]]) + np.array([0, drop])

    legs = [(cx - 70, _deck), (cx - 40, _deck - 260), (cx + 40, _deck - 260), (cx + 70, _deck)]
    leg_pts = [rot(p) if k_fall > 0 else np.array(p, float) for p in legs]
    for a_, b_ in ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3)):
        cv2.line(img, tuple(int(v) for v in leg_pts[a_]), tuple(int(v) for v in leg_pts[b_]), (40, 40, 44), 7, cv2.LINE_AA)
    boom0, boom1 = rot((cx + 30, _deck - 250)), rot((cx + 300, _deck - 180))
    cv2.line(img, tuple(int(v) for v in boom0), tuple(int(v) for v in boom1), (40, 40, 44), 9, cv2.LINE_AA)
    lift = ease_io(prog(tt, 0.3, 1.6)) if mode in ("lift", "fall") else 0.0
    load_y = lerp(740, 560, lift) + drop * 1.1
    hook = boom1
    if k_fall < 0.05:
        cv2.line(img, (int(hook[0]), int(hook[1])), (int(hook[0]), int(load_y - 30)), (30, 30, 30), 2, cv2.LINE_AA)
    cv2.rectangle(img, (int(hook[0] - 70), int(load_y - 30)), (int(hook[0] + 70), int(load_y)), (96, 96, 104), -1)
    if mode == "fall" and k_fall > 0.75:
        r = int(80 + 260 * prog(tt, fall_t + 1.1, 0.8))
        cv2.ellipse(img, (int(hook[0]), 770), (r, r // 5), 0, 180, 360, (230, 236, 240), 6, cv2.LINE_AA)
    k = ease_out(prog(tt, 0.2, 0.6))
    if mode == "lift":
        label(img, "80 TONELADAS DE ACERO", 1400, 900, k, 60, YELLOW, box=BOX)
        label(img, "GRÚA SOBRE EL PROPIO PUENTE", 700, 160, k, 50, WHITE, box=BOX)
    elif mode == "fall":
        label(img, "19 DE OCTUBRE DE 1903 · 8:30", 520, 110, k, 56, YELLOW, box=BOX)
        if tt > fall_t - 0.3:
            label(img, "LA PARTE DE ARRIBA SE SOLTÓ", W / 2, 960, ease_out(prog(tt, fall_t - 0.3, 0.4)), 60, RED_, box=BOX)
        # siren rings before the fall
        for i in range(3):
            ph = ((tt * 1.4 + i / 3) % 1.0)
            if tt < fall_t + 0.6:
                cv2.circle(img, (cx - 110, _deck - 300), int(20 + ph * 90), (255, 220, 120), 3, cv2.LINE_AA)
    _tag(img, "RECREACIÓN")
    return img


# ------------------------------------------------------------------ the ladder

def ladder(t, dur, t0=0.2, gone_t=1.8):
    """A ladder up to the window of a house that is no longer there (the tunnel and the bridge)."""
    tt = t - t0
    img = background("dark_grid", t)
    gy = 900
    cv2.rectangle(img, (0, gy), (W, H), (40, 44, 40), -1)
    k = 1.0 - ease_io(prog(tt, gone_t, 1.2))
    # the house
    if k > 0.01:
        ov = img.copy()
        cv2.rectangle(ov, (980, 380), (1520, gy), (150, 112, 86), -1)
        fill_poly(ov, [[940, 380], [1250, 170], [1560, 380]], (96, 70, 58))
        cv2.rectangle(ov, (1050, 450), (1170, 560), (230, 210, 150), -1)
        cv2.rectangle(ov, (1300, 450), (1420, 560), (230, 210, 150), -1)
        cv2.rectangle(ov, (1200, 700), (1290, gy), (80, 56, 44), -1)
        cv2.addWeighted(ov, k, img, 1 - k, 0, dst=img)
    if k < 0.99:
        for i in range(18):
            xx = lerp(980, 1520, i / 17)
            cv2.line(img, (int(xx), gy - 2), (int(xx + 20), gy - 2), (110, 100, 90), 4)
    # the ladder (always there)
    x_foot, x_top, y_top = 700, 1030, 470
    for off in (-34, 34):
        cv2.line(img, (x_foot + off, gy), (x_top + off, y_top), (200, 160, 100), 10, cv2.LINE_AA)
    for i in range(1, 12):
        f = i / 12
        xa, ya = lerp(x_foot - 34, x_top - 34, f), lerp(gy, y_top, f)
        xb = lerp(x_foot + 34, x_top + 34, f)
        cv2.line(img, (int(xa), int(ya)), (int(xb), int(ya)), (200, 160, 100), 7, cv2.LINE_AA)
    label(img, "LA ESCALERA: EL TÚNEL", 560, 300, ease_out(prog(tt, 0.3, 0.6)), 56, YELLOW, box=BOX)
    label(img, "LA CASA: EL PUENTE", 1250, 120 if k > 0.5 else 300, ease_out(prog(tt, 0.9, 0.6)), 56, WHITE, box=BOX)
    if k < 0.5:
        label(img, "LO QUE FALTA ES LA CASA", W / 2, 1000, ease_out(prog(tt, gone_t + 0.8, 0.6)), 60, RED_, box=BOX)
    _tag(img)
    return img


# ------------------------------------------------------------------ counting cars

def _car_icon(img, x, y, s=1.0, col=WHITE):
    w, h = 30 * s, 14 * s
    cv2.rectangle(img, (int(x - w / 2), int(y - h / 2)), (int(x + w / 2), int(y + h / 2)), col, -1)
    cv2.rectangle(img, (int(x - w / 4), int(y - h)), (int(x + w / 4), int(y - h / 2)), col, -1)


def cars(t, dur, mode="expect", t0=0.2):
    """modes: expect (a grid of 4,500 cars a day), real (only 150 of them light up: one in thirty), growth (150 in 2005,
    600 in 2011, 1,500 after 2017), compare (Wabash vs Fort Pitt vs Squirrel Hill), fifty (one car vs fifty),
    ten (ten times more than at the start)."""
    tt = t - t0
    img = background("dark_grid", t)
    if mode in ("expect", "real"):
        cols, rows = 90, 50      # 4,500 cells
        gx0, gy0, cw, ch = 160, 250, 18, 13
        lit = 150
        rng = np.random.default_rng(3)
        chosen = set(rng.choice(cols * rows, lit, replace=False).tolist())
        k = ease_out(prog(tt, 0.2, 1.2))
        n = int(cols * rows * k) if mode == "expect" else cols * rows
        dim = mode == "real" and tt > 0.6
        for i in range(n):
            r_, c_ = divmod(i, cols)
            x, y = gx0 + c_ * cw, gy0 + r_ * ch
            on = i in chosen
            col = (YELLOW if on else (54, 56, 62)) if dim else (170, 174, 180)
            cv2.rectangle(img, (x, y), (x + cw - 5, y + ch - 4), col, -1)
        if mode == "expect":
            label(img, "LO QUE SE ESPERABA", W / 2, 110, ease_out(prog(tt, 0.1, 0.5)), 56, WHITE)
            label(img, f"{int(4500 * k):,} CARROS AL DÍA".replace(",", "."), W / 2, 960, 1.0, 84, YELLOW, box=BOX)
        else:
            label(img, "ABRIL DE 2005", W / 2, 110, ease_out(prog(tt, 0.1, 0.5)), 56, WHITE)
            label(img, "150 AL DÍA · UNO DE CADA 30", W / 2, 960, ease_out(prog(tt, 0.7, 0.5)), 84, YELLOW, box=BOX)
    elif mode in ("growth", "ten"):
        data = [("2005", 150), ("2011", 600), ("2017", 1500)]
        x0, base, bw = 520, 860, 220
        top = 1500.0
        for i, (yr, v) in enumerate(data):
            k = ease_out(prog(tt, 0.3 + 0.7 * i, 0.8))
            hh = 560 * v / top * k
            x = x0 + i * 380
            cv2.rectangle(img, (x, int(base - hh)), (x + bw, base), YELLOW if i == 2 else (170, 174, 180), -1)
            label(img, yr, x + bw / 2, base + 50, 1.0, 50, WHITE)
            if k > 0.1:
                label(img, f"{int(v * k):,}".replace(",", "."), x + bw / 2, base - hh - 50, k, 64, YELLOW if i == 2 else WHITE)
        label(img, "CARROS AL DÍA POR EL WABASH", W / 2, 140, ease_out(prog(tt, 0.1, 0.5)), 60, WHITE, box=BOX)
        if mode == "ten":
            label(img, "×10", 1640, 300, ease_out(prog(tt, 2.2, 0.5)), 140, YELLOW)
    elif mode == "compare":
        data = [("WABASH", 1500, YELLOW), ("FORT PITT", 80000, (170, 174, 180)), ("SQUIRREL HILL", 100000, (170, 174, 180))]
        x0, y0, bh = 520, 380, 110
        for i, (nm, v, col) in enumerate(data):
            k = ease_out(prog(tt, 0.2 + 0.7 * i, 0.9))
            wv = max(6, 1220 * v / 100000 * k)
            y = y0 + i * 200
            label(img, nm, x0 - 30, y + bh / 2, 1.0, 54, WHITE, anchor="r")
            cv2.rectangle(img, (x0, y), (int(x0 + wv), y + bh), col, -1)
            label(img, f"{int(v * k):,}".replace(",", ".") + ("+" if i == 2 and k > 0.99 else ""), int(x0 + wv) + 30, y + bh / 2,
                  k, 54, YELLOW if i == 0 else WHITE, anchor="l")
        label(img, "CARROS AL DÍA", W / 2, 180, ease_out(prog(tt, 0.1, 0.5)), 64, WHITE, box=BOX)
    elif mode == "fifty":
        label(img, "WABASH", 420, 260, 1.0, 64, YELLOW)
        _car_icon(img, 420, 520, 4.0, YELLOW)
        label(img, "FORT PITT", 1300, 180, 1.0, 64, WHITE)
        k = ease_out(prog(tt, 0.3, 1.4))
        n = int(50 * k)
        for i in range(n):
            r_, c_ = divmod(i, 10)
            _car_icon(img, 960 + c_ * 72, 300 + r_ * 110, 1.6, (200, 204, 210))
        label(img, "1 CONTRA MÁS DE 50", W / 2, 940, ease_out(prog(tt, 1.5, 0.5)), 72, YELLOW, box=BOX)
    _tag(img, "ESQUEMA · CIFRAS APROXIMADAS")
    return img


# ------------------------------------------------------------------ the federal money as a lease

def lease(t, dur, mode="contract", t0=0.2, num=True):
    """A long lease drawn as a bar of years. modes: contract (the years the work was expected to serve), early (leave
    in 2007: pay what is left, ~20 M$), shrink (the debt melts year by year down to 848 K$ in 2026), open (600 K$ a year
    vs 20 M$ at once), trip (12 $ a trip)."""
    tt = t - t0
    img = background("dark_grid", t)
    x0, x1, y = 260, 1660, 560
    y_a, y_b = 2004, 2027

    def X(yr):
        return lerp(x0, x1, (yr - y_a) / (y_b - y_a))

    if mode in ("contract", "early", "shrink"):
        k = ease_out(prog(tt, 0.2, 1.0))
        cv2.rectangle(img, (x0, y - 40), (int(lerp(x0, x1, k)), y + 40), (90, 120, 150), -1)
        cv2.rectangle(img, (x0, y - 40), (x1, y + 40), WHITE, 2)
        for yr in (2004, 2007, 2011, 2017, 2026):
            label(img, str(yr), X(yr), y + 90, k, 40, WHITE)
            cv2.line(img, (int(X(yr)), y + 40), (int(X(yr)), y + 58), WHITE, 2)
        label(img, "EL DINERO FEDERAL ES COMO UN CONTRATO DE RENTA", W / 2, 150, ease_out(prog(tt, 0.1, 0.5)), 56, WHITE, box=BOX)
        label(img, "AÑOS QUE LA OBRA TENÍA QUE FUNCIONAR", W / 2, y - 90, k, 44, BLUE_)
    if mode == "contract":
        # a little key handed over
        kk = ease_out(prog(tt, 1.0, 0.6))
        cx, cy = X(2004), y - 170
        cv2.circle(img, (int(cx), int(cy)), 26, YELLOW, 6, cv2.LINE_AA) if kk > 0.5 else None
        cv2.line(img, (int(cx + 26), int(cy)), (int(cx + 100), int(cy)), YELLOW, 8) if kk > 0.5 else None
        label(img, "SI TE VAS ANTES, PAGAS LO QUE FALTA", W / 2, 860, ease_out(prog(tt, 1.6, 0.6)), 60, YELLOW, box=BOX)
    elif mode == "early":
        kk = ease_out(prog(tt, 0.8, 0.8))
        xa = X(2007)
        cv2.rectangle(img, (int(xa), y - 40), (int(lerp(xa, x1, kk)), y + 40), RED_, -1)
        cv2.line(img, (int(xa), y - 70), (int(xa), y + 70), YELLOW, 5)
        label(img, "CERRAR EN 2007", xa, y - 160, 1.0, 46, YELLOW, box=BOX)
        label(img, "DEVOLVER UNOS 20 MILLONES" if num else "DEVOLVER LO QUE FALTA", W / 2, 860, ease_out(prog(tt, 1.4, 0.6)), 72, RED_, box=BOX)
    elif mode == "shrink":
        kk = ease_io(prog(tt, 0.6, max(2.0, dur - 1.2)))
        yr = lerp(2007, 2026, kk)
        xa = X(yr)
        cv2.rectangle(img, (int(xa), y - 40), (x1, y + 40), RED_, -1)
        cv2.line(img, (int(xa), y - 70), (int(xa), y + 70), YELLOW, 5)
        debt = 20.0 * (1 - kk) + 0.848 * kk
        txt = f"{debt:.1f} MILLONES" if debt >= 1.0 else "848 MIL DÓLARES"
        label(img, str(int(yr)), xa, y - 160, 1.0, 46, YELLOW, box=BOX)
        label(img, "LO QUE FALTABA POR DEVOLVER: " + txt.replace(".", ","), W / 2, 860, 1.0, 62, RED_ if debt > 1 else YELLOW, box=BOX)
    elif mode == "open":
        k1 = ease_out(prog(tt, 0.2, 0.8))
        k2 = ease_out(prog(tt, 1.0, 0.8))
        label(img, "TENERLO ABIERTO", 560, 920, 1.0, 54, WHITE)
        label(img, "CERRARLO (2007)", 1360, 920, 1.0, 54, WHITE)
        base = 860
        cv2.rectangle(img, (470, int(base - 30 * k1)), (650, base), GREEN_, -1)
        cv2.rectangle(img, (1270, int(base - 500 * k2)), (1450, base), RED_, -1)
        label(img, "600 MIL AL AÑO", 560, base - 30 * k1 - 70, k1, 56, GREEN_, box=BOX)
        label(img, "20 MILLONES", 1360, base - 500 * k2 - 70, k2, 56, RED_, box=BOX)
        label(img, "ABIERTO SALÍA MÁS BARATO", W / 2, 150, ease_out(prog(tt, 2.0, 0.6)), 60, YELLOW, box=BOX)
    elif mode == "trip":
        k = ease_out(prog(tt, 0.2, 0.8))
        _car_icon(img, 760, 520, 6.0, (200, 204, 210))
        label(img, "= 12 $", 1260, 520, k, 200, YELLOW)
        label(img, "POR CADA VIAJE, AL CONTRIBUYENTE", W / 2, 860, ease_out(prog(tt, 0.8, 0.6)), 56, WHITE, box=BOX)
    _tag(img, "ESQUEMA · CIFRAS APROXIMADAS")
    return img


# ------------------------------------------------------------------ three attempts and the missing pieces

ATTEMPTS = [("1931", "UNA CARRETERA", "LE FALTÓ EL AIRE"), ("AÑOS 70", "EL SKYBUS", "LE FALTÓ EL TREN"),
            ("AÑOS 90", "UN PUENTE NUEVO", "LE FALTÓ EL PUENTE"), ("2026", "UN DUEÑO", "NADIE LEVANTÓ LA MANO")]


def attempts(t, dur, n=1, t0=0.2, show_last=False, miss_t=0.7, hl_on=True, misses=True):
    """Cards for each attempt; the first n are shown, the n-th one is highlighted."""
    tt = t - t0
    img = background("dark_grid", t)
    m = 4 if show_last else 3
    cw, gap = 400, 40
    x0 = (W - (m * cw + (m - 1) * gap)) / 2
    label(img, "TRES INTENTOS DE REABRIRLO" if not show_last else "LA ÚLTIMA PIEZA QUE FALTÓ", W / 2, 150, 1.0, 64, WHITE, box=BOX)
    for i in range(m):
        if i >= n:
            break
        yr, what, miss = ATTEMPTS[i]
        k = ease_out(prog(tt, 0.1 if (i == n - 1 and hl_on) else -1.0, 0.6))
        x = x0 + i * (cw + gap)
        y = 300 + (1 - k) * 60
        hl = hl_on and i == n - 1
        cv2.rectangle(img, (int(x), int(y)), (int(x + cw), int(y + 520)), (30, 32, 38) if not hl else (44, 40, 26), -1)
        cv2.rectangle(img, (int(x), int(y)), (int(x + cw), int(y + 520)), YELLOW if hl else (90, 92, 100), 4)
        label(img, yr, x + cw / 2, y + 90, k, 72, YELLOW if hl else WHITE)
        label(img, what, x + cw / 2, y + 210, k, 46, WHITE)
        km = (0.0 if miss_t is None else ease_out(prog(tt, miss_t, 0.5))) if hl else (1.0 if misses else 0.0)
        cv2.line(img, (int(x + 60), int(y + 300)), (int(x + cw - 60), int(y + 300)), (90, 92, 100), 2)
        label(img, miss, x + cw / 2, y + 400, km, 40, RED_ if hl else (200, 120, 110))
    _tag(img)
    return img


PIECES = ["UN CLIENTE QUE SE FUE A LOS 21 DÍAS", "UN PUENTE QUE DURÓ 44 AÑOS", "VENTILADORES QUE NADIE PUDO PAGAR",
          "UN TREN QUE NUNCA ENTRÓ", "UN PUENTE NUEVO QUE NADIE PAGÓ", "4.500 CARROS QUE FUERON 150", "NI SIQUIERA UN DUEÑO"]


def pieces(t, dur, times=(0.3, 2.8, 5.2, 7.7, 9.2, 11.8, 14.7), t0=0.0):
    """The list of missing pieces, each one appearing at its own time (seconds from the start of the shot)."""
    tt = t - t0
    img = background("dark_grid", t)
    label(img, "PIEZAS QUE FALTARON", W / 2, 110, 1.0, 66, YELLOW, box=BOX)
    for i, txt in enumerate(PIECES):
        k = ease_out(prog(tt, times[i], 0.45))
        if k <= 0.01:
            continue
        y = 230 + i * 112
        x = 420 + (1 - k) * 40
        cv2.rectangle(img, (int(x), y - 34), (int(x + 68), y + 34), (40, 40, 46), -1)
        if k > 0.6:
            cv2.line(img, (int(x + 14), y - 20), (int(x + 54), y + 20), RED_, 8, cv2.LINE_AA)
            cv2.line(img, (int(x + 54), y - 20), (int(x + 14), y + 20), RED_, 8, cv2.LINE_AA)
        label(img, txt, x + 110, y, k, 56, WHITE if i < len(PIECES) - 1 else YELLOW, anchor="l")
    return img


# ------------------------------------------------------------------ fans, buses, bills

def fans(t, dur, t0=0.2):
    """Cross-section of a road tunnel: exhaust smoke, fans and wires, and a bill that never stops."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (40, 38, 34), (70, 66, 60))
    cx, cy, r = W / 2, 640, 380
    cv2.ellipse(img, (int(cx), int(cy)), (r, r), 0, 180, 360, (20, 20, 22), -1, cv2.LINE_AA)
    cv2.rectangle(img, (int(cx - r), int(cy)), (int(cx + r), int(cy + 160)), (20, 20, 22), -1)
    cv2.ellipse(img, (int(cx), int(cy)), (r, r), 0, 180, 360, YELLOW, 4, cv2.LINE_AA)
    cv2.rectangle(img, (int(cx - r), int(cy + 120)), (int(cx + r), int(cy + 160)), (80, 80, 78), -1)
    _car_side(img, cx - 120, cy + 120, 1.4, facing=1)
    _car_side(img, cx + 160, cy + 120, 1.2, (40, 80, 150), facing=1)
    for i in range(3):
        _smoke(img, cx - 200 + i * 200, cy + 60, t + i, a=0.6, spread=0.8, seed=4 + i, n=7, up=360)
    k = ease_out(prog(tt, 0.8, 0.6))
    for fx in (cx - 180, cx + 180):
        fy = cy - 300
        cv2.circle(img, (int(fx), int(fy)), 56, (150, 150, 150), 4, cv2.LINE_AA)
        a = t * 9.0
        for j in range(4):
            aa = a + j * math.pi / 2
            cv2.line(img, (int(fx), int(fy)), (int(fx + 48 * math.cos(aa)), int(fy + 48 * math.sin(aa))), (200, 200, 200), 6, cv2.LINE_AA)
    label(img, "VENTILADORES + ELECTRICIDAD", cx, 130, k, 56, WHITE, box=BOX)
    label(img, "+ ALGUIEN QUE PAGUE, PARA SIEMPRE", W / 2, 960, ease_out(prog(tt, 1.8, 0.6)), 58, YELLOW, box=BOX)
    _tag(img)
    return img


def buses(t, dur, mode="rows", t0=0.2):
    """The tunnel seen from above with two rows of 1950s buses stored in the dark. modes: rows, vandals."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = (14, 14, 16)
    y0, y1 = 300, 780
    cv2.rectangle(img, (0, y0), (W, y1), (30, 30, 32), -1)
    cv2.line(img, (0, y0), (W, y0), (90, 86, 60), 4)
    cv2.line(img, (0, y1), (W, y1), (90, 86, 60), 4)
    k = ease_out(prog(tt, 0.2, 1.8))
    n = int(16 * k + 0.5)
    rng = np.random.default_rng(9)
    for row, yy in enumerate((y0 + 50, y0 + 270)):
        for i in range(16):
            if i >= n:
                break
            x = 60 + i * 116 + (40 if row else 0) - (tt * 12) % 116
            cv2.rectangle(img, (int(x), yy), (int(x + 96), yy + 160), (150, 128, 70), -1)
            cv2.rectangle(img, (int(x + 8), yy + 10), (int(x + 88), yy + 150), (110, 94, 54), -1)
            if mode == "vandals" and rng.uniform() < 0.7:
                px, py = x + rng.uniform(20, 76), yy + rng.uniform(20, 140)
                for j in range(6):
                    aa = j * math.pi / 3 + rng.uniform(0, 0.4)
                    cv2.line(img, (int(px), int(py)), (int(px + 16 * math.cos(aa)), int(py + 16 * math.sin(aa))), (230, 230, 230), 2, cv2.LINE_AA)
    # darkness with a single torch beam moving through
    dark = np.full_like(img, 0)
    mask = np.zeros((H, W), np.float32)
    bx = lerp(200, W - 200, (tt * 0.12) % 1.0)
    yy_, xx_ = np.ogrid[:H, :W]
    mask = np.clip(1.0 - np.sqrt((xx_ - bx) ** 2 + (yy_ - 540) ** 2) / 520, 0, 1) ** 1.5
    img = (img.astype(np.float32) * (0.28 + 0.72 * mask[..., None])).astype(np.uint8)
    del dark
    label(img, "87 AUTOBUSES DE LOS AÑOS 50", W / 2, 150, ease_out(prog(tt, 0.2, 0.6)), 62, YELLOW, box=BOX)
    label(img, "EN DOS FILAS, A OSCURAS" if mode == "rows" else "1980: CIENTOS DE VENTANILLAS Y FAROS ROTOS", W / 2, 900,
          ease_out(prog(tt, 0.8, 0.6)), 52, WHITE, box=BOX)
    _tag(img, "RECREACIÓN")
    return img


def bills(t, dur, mode="all", t0=0.2):
    """Bars in millions of dollars. modes: open (2004: 30), fix (2025: 38), all (30 / 38 / 43), skybus (6), county (3)."""
    tt = t - t0
    img = background("dark_grid", t)
    if mode in ("open", "fix", "all"):
        data = [("2004 · ABRIRLO", 30, (170, 174, 180)), ("2025 · ARREGLARLO", 38, ORANGE), ("2026 · ARREGLARLO", 43, RED_)]
        m = {"open": 1, "fix": 2, "all": 3}[mode]
        base, x0, bw = 880, 420, 260
        for i in range(m):
            nm, v, col = data[i]
            k = ease_out(prog(tt, 0.2 + 0.6 * i if i == m - 1 else -1.0, 0.8))
            hh = 600 * v / 45 * k
            x = x0 + i * 400
            cv2.rectangle(img, (x, int(base - hh)), (x + bw, base), col, -1)
            label(img, nm, x + bw / 2, base + 50, 1.0, 40, WHITE)
            label(img, f"{int(round(v * k))} M$", x + bw / 2, base - hh - 50, k, 72, col)
        label(img, "MILLONES DE DÓLARES", W / 2, 140, 1.0, 56, WHITE, box=BOX)
    _tag(img, "ESQUEMA · CIFRAS APROXIMADAS")
    return img


def caisson(t, dur, t0=0.2):
    """Cut-away of the river: the piers stand on big boxes sunk to firm rock about 80 ft under the riverbed."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    wy, bed, rock = 250, 470, 900
    _vgrad(img, 0, wy, SKY_T, SKY_B)
    cv2.rectangle(img, (0, wy), (W, bed), WATER, -1)
    for i in range(7):
        y = wy + 12 + i * 30
        xo = (t * 30 + i * 70) % 160
        for x in range(int(xo) - 160, W, 160):
            cv2.line(img, (x, y), (x + 60, y), WATER_HI, 2, cv2.LINE_AA)
    cv2.rectangle(img, (0, bed), (W, rock), (96, 80, 62), -1)
    rng = np.random.default_rng(6)
    for i in range(260):
        x, y = rng.uniform(0, W), rng.uniform(bed + 10, rock - 10)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(2, 6)), (118, 100, 80), -1, cv2.LINE_AA)
    cv2.rectangle(img, (0, rock), (W, H), (84, 82, 80), -1)
    for y in range(rock + 16, H, 18):
        cv2.line(img, (0, y), (W, y), (70, 68, 66), 1)
    k = ease_io(prog(tt, 0.3, max(1.6, dur - 2.2)))
    for x in (560, 1360):
        yb = lerp(bed + 40, rock, k)
        cv2.rectangle(img, (x - 130, int(yb) - 150), (x + 130, int(yb)), (126, 118, 104), -1)
        cv2.rectangle(img, (x - 130, int(yb) - 150), (x + 130, int(yb)), YELLOW, 4)
        cv2.rectangle(img, (x - 110, int(yb) - 60), (x + 110, int(yb) - 6), (40, 38, 36), -1)
        for j in range(3):
            _man(img, x - 70 + j * 70, yb - 8, 0.62, (200, 190, 170), lamp=True)
        fill_poly(img, [[x - 80, yb - 150], [x - 60, 60], [x + 60, 60], [x + 80, yb - 150]], (58, 56, 52))
        for y in range(80, int(yb - 150), 24):
            cv2.line(img, (x - 70, y), (x + 70, y), STONE_DK, 1)
    a2 = ease_out(prog(tt, max(1.6, dur - 2.2) + 0.2, 0.6))
    if a2 > 0.01:
        _arrow(img, 960, bed + 8, 960, rock - 8, YELLOW, 5, 22)
        _arrow(img, 960, rock - 8, 960, bed + 8, YELLOW, 5, 22)
        label(img, "80 PIES", 1100, (bed + rock) / 2 - 30, a2, 84, YELLOW, box=BOX)
        label(img, "BAJO EL FONDO DEL RÍO", 1100, (bed + rock) / 2 + 50, a2, 40, WHITE)
    label(img, "GRANDES CAJONES HASTA LA ROCA FIRME", W / 2, 1010, ease_out(prog(tt, 0.2, 0.6)), 56, WHITE, box=BOX)
    label(img, "FONDO DEL RÍO", 240, bed + 36, ease_out(prog(tt, 0.5, 0.6)), 36, WHITE)
    label(img, "ROCA", 240, rock + 50, ease_out(prog(tt, 0.5, 0.6)), 40, WHITE)
    _tag(img, "RECREACIÓN")
    return img

"""Foothills Parkway: diagrams drawn in code for this episode (all schematic, labelled ESQUEMA or RECREACIÓN).

The slope in section with cut-and-fill, the pyrite that turns rain into acid, the retaining walls that give way, the
chain of bridges that floats over the slope, the balanced-cantilever assembly of Bridge 2 (92 pieces, a gantry that
walks on the bridge), Bridge 2 seen from above (an S, about 800 ft), the three pieces that do not touch, the corridor
of forest, the house without a door, a timeline, and the money cards. Map layers of the parkway come from USGS data
(The National Map) and the park boundary from the NPS Land Resources Division.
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
ORANGE = (226, 120, 40)
ROCK = (92, 84, 78)
ROCK_HI = (128, 118, 108)
ROCK_DK = (58, 52, 48)
SOIL = (106, 86, 62)
FILL = (140, 118, 86)
FOREST = (46, 86, 58)
FOREST_HI = (72, 120, 78)
ASPH = (52, 54, 58)
CONC = (170, 166, 156)
CONC_DK = (120, 116, 108)
SKY_T = (40, 52, 68)
SKY_B = (96, 120, 140)
ACID = (214, 128, 36)
WATER = (90, 150, 190)
PYR = (214, 186, 96)


def _tag(img, txt="ESQUEMA", a=0.75):
    label(img, txt, W - 40, H - 46, a, 30, GREY, anchor="r")


def _vgrad(img, y0, y1, c0, c1):
    y0, y1 = int(max(0, y0)), int(min(H, y1))
    if y1 <= y0:
        return
    k = np.linspace(0, 1, y1 - y0)[:, None]
    row = (np.array(c0, np.float32) * (1 - k) + np.array(c1, np.float32) * k).astype(np.uint8)
    img[y0:y1] = row[:, None, :]


def _arrow(img, x0, y0, x1, y1, col, w=4, head=18):
    cv2.line(img, (int(x0), int(y0)), (int(x1), int(y1)), col, w, cv2.LINE_AA)
    a = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        cv2.line(img, (int(x1), int(y1)), (int(x1 - head * math.cos(a + s * 0.45)), int(y1 - head * math.sin(a + s * 0.45))), col, w,
                 cv2.LINE_AA)


def _dim(img, x0, x1, y, txt, a=1.0, col=YELLOW, size=54):
    if a <= 0.02:
        return
    cv2.line(img, (int(x0), int(y)), (int(x1), int(y)), col, 4, cv2.LINE_AA)
    for x in (x0, x1):
        cv2.line(img, (int(x), int(y - 16)), (int(x), int(y + 16)), col, 4, cv2.LINE_AA)
    label(img, txt, (x0 + x1) / 2, y - 46, a, size, col, box=(18, 18, 20))


# ------------------------------------------------------------------ the slope in section

def gy(x):
    """Ground surface of the slope (screen y): high on the right, low on the left."""
    return 250 + 0.40 * (W - x) + 14 * math.sin(x / 90.0)


def _slope_line():
    xs = np.linspace(-20, W + 20, 160)
    return np.column_stack([xs, [gy(x) for x in xs]])


def _trees(img, pts, t, n=40, seed=2, scale=1.0, skip=None):
    rng = np.random.default_rng(seed)
    for i in range(n):
        k = rng.uniform(0, 1)
        j = int(k * (len(pts) - 1))
        x, y = pts[j]
        if skip and skip[0] < x < skip[1]:
            continue
        h = rng.uniform(40, 80) * scale
        sway = 2 * math.sin(t * 1.2 + i)
        fill_poly(img, np.array([[x - h * 0.22, y + 4], [x + sway, y - h], [x + h * 0.22, y + 4]], np.float64), FOREST_HI if i % 3 else FOREST)


ROAD_X = 960
CUT_X = 1230
FILL_X = 640


def slope(t, dur, mode="cut", t0=0.3, title=None):
    """Side section of the steep slope (uphill to the right). modes: cut (cut-and-fill bench), seal (pyrite sealed inside),
    acid (rain makes acid that runs down to the stream), walls (a retaining wall on the fill gives way), bridges (a chain
    of bridges on piers over the untouched slope)."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, SKY_T, SKY_B)
    prof = _slope_line()
    fill_poly(img, np.vstack([prof, [[W + 20, H + 20], [-20, H + 20]]]), ROCK)
    for i in range(1, 9):
        aa_poly(img, prof + np.array([0, i * 75]), ROCK_DK, 2)
    rng = np.random.default_rng(5)
    specks = [(x, gy(x) + rng.uniform(40, 700)) for x in rng.uniform(0, W, 170)]
    road_y = gy(ROAD_X)
    cutting = mode in ("cut", "acid", "walls")
    k_cut = ease_io(prog(t, t0, 1.6)) if cutting else 0.0
    k_fill = ease_io(prog(t, t0 + 0.9, 1.4)) if cutting else 0.0
    if cutting and mode != "cut":
        k_cut = k_fill = 1.0
    if k_cut > 0:
        x_end = lerp(ROAD_X, CUT_X, k_cut)
        top = np.array([[x, gy(x)] for x in np.linspace(ROAD_X, x_end, 30)])
        wedge = np.vstack([top, [[x_end, road_y], [ROAD_X, road_y]]])
        sky = np.zeros_like(img)
        _vgrad(sky, 0, H, SKY_T, SKY_B)
        mask = np.zeros((H, W), np.uint8)
        cv2.fillPoly(mask, [np.round(wedge).astype(np.int32)], 255)
        img[mask > 0] = sky[mask > 0]
        face_col = ACID if mode in ("acid", "walls") else ROCK_HI
        cv2.rectangle(img, (int(x_end - 10), int(gy(x_end))), (int(x_end + 6), int(road_y)), face_col, -1)
    if k_fill > 0:
        x0 = lerp(ROAD_X, FILL_X, k_fill)
        toe = x0 - (gy(x0) - road_y) * 1.2
        bottom = np.array([[x, gy(x)] for x in np.linspace(toe, ROAD_X, 30)])
        fillp = np.vstack([[[ROAD_X, road_y], [x0, road_y]], bottom])
        fill_poly(img, fillp, FILL)
        for i in range(40 if toe < ROAD_X - 30 else 0):
            x = rng.uniform(toe, ROAD_X - 10)
            y = rng.uniform(road_y + 8, gy(x) - 4) if gy(x) - 4 > road_y + 8 else road_y + 8
            cv2.circle(img, (int(x), int(y)), int(rng.uniform(3, 8)), ROCK_HI, -1, cv2.LINE_AA)
    if k_cut > 0 or k_fill > 0:
        xa, xb = lerp(ROAD_X, FILL_X, k_fill), lerp(ROAD_X, CUT_X, k_cut)
        cv2.rectangle(img, (int(xa), int(road_y - 12)), (int(xb), int(road_y)), ASPH, -1)
        cv2.line(img, (int(xa), int(road_y - 12)), (int(xb), int(road_y - 12)), (210, 210, 200), 2)
    if mode == "cut":
        label(img, "CORTE", 1130, road_y - 240, ease_out(prog(t, t0 + 0.6, 0.4)), 64, YELLOW, box=(18, 18, 20))
        label(img, "RELLENO", 640, road_y + 210, ease_out(prog(t, t0 + 1.6, 0.4)), 64, YELLOW, box=(18, 18, 20))
        if prog(t, t0 + 2.2, 0.1) > 0:
            _arrow(img, 1110, road_y - 150, 860, road_y + 90, WHITE, 4)
        label(img, "LA CARRETERA", ROAD_X + 20, road_y - 60, ease_out(prog(t, t0 + 2.4, 0.4)), 44, WHITE, box=(18, 18, 20))
    _trees(img, prof, t, 46, skip=(FILL_X - 260, CUT_X + 40) if (k_cut > 0.2) else None)
    if mode in ("seal", "acid", "walls", "bridges"):
        k = ease_out(prog(t, t0 + (0.0 if mode == "seal" else 0.3), 0.8))
        for x, y in specks[: int(len(specks) * k)]:
            cv2.circle(img, (int(x), int(y)), 4, PYR, -1, cv2.LINE_AA)
        if mode == "seal":
            label(img, "PIRITA: HIERRO + AZUFRE", 1240, 900, ease_out(prog(t, t0 + 0.6, 0.4)), 60, PYR, box=(18, 18, 20))
            label(img, "SELLADA DURANTE MILLONES DE AÑOS", 1240, 990, ease_out(prog(t, t0 + 1.4, 0.4)), 46, WHITE, box=(18, 18, 20))
    if mode == "acid":
        rng2 = np.random.default_rng(3)
        ka = ease_out(prog(t, t0 + 0.4, 0.6))
        for i in range(int(170 * ka)):
            x = rng2.uniform(0, W)
            y = ((rng2.uniform(0, 1) + t * 1.4) % 1.0) * H
            cv2.line(img, (int(x), int(y)), (int(x - 6), int(y + 26)), (170, 200, 220), 2, cv2.LINE_AA)
        kr = ease_io(prog(t, t0 + 1.2, 2.4))
        stream = (150, gy(150) + 6)
        if kr > 0:
            path = np.array([[CUT_X - 20, road_y - 6]] + [[x, max(gy(x), road_y) + 6] for x in np.linspace(ROAD_X, 150, 50)])
            q = partial_line(path, kr)
            aa_poly(img, q, ACID, 10)
            for j in range(10):
                p = partial_line(path, ((t * 0.6 + j / 10) % 1.0) * kr)[-1]
                cv2.circle(img, (int(p[0]), int(p[1])), 7, (240, 160, 60), -1, cv2.LINE_AA)
        cv2.ellipse(img, (int(stream[0]), int(stream[1])), (130, 22), 0, 0, 360, WATER if kr < 0.95 else (150, 140, 80), -1, cv2.LINE_AA)
        label(img, "AIRE + LLUVIA", 1500, 200, ease_out(prog(t, t0 + 0.6, 0.4)), 58, WHITE, box=(18, 18, 20))
        label(img, "ÁCIDO SULFÚRICO", 700, road_y + 150, ease_out(prog(t, t0 + 2.0, 0.4)), 62, ACID, box=(18, 18, 20))
        label(img, "ARROYO DEL PARQUE", stream[0] + 10, stream[1] - 70, ease_out(prog(t, t0 + 3.4, 0.4)), 44, WATER, anchor="l", box=(18, 18, 20))
    if mode == "walls":
        kw = ease_in(prog(t, t0 + 1.0, 1.8))
        x0 = FILL_X
        ang = -0.5 * kw
        pts = np.array([[-26, 0], [0, 0], [0, 200], [-26, 200]], np.float64)
        c, s_ = math.cos(ang), math.sin(ang)
        P = pts @ np.array([[c, s_], [-s_, c]]) + np.array([x0 - 120 * kw, road_y + 120 * kw])
        fill_poly(img, P, CONC_DK)
        for i in range(int(40 * kw)):
            x = x0 - rng.uniform(0, 360) * kw
            y = gy(x) - rng.uniform(0, 40)
            cv2.circle(img, (int(x), int(y)), int(rng.uniform(4, 10)), FILL, -1, cv2.LINE_AA)
        label(img, "MURO DE CONTENCIÓN", x0 - 20, road_y - 70, ease_out(prog(t, t0 + 0.4, 0.4)), 50, WHITE, anchor="r", box=(18, 18, 20))
        if kw > 0.6:
            label(img, "¡CEDE!", x0 - 260, road_y + 300, ease_back(clamp((kw - 0.6) * 3)), 96, RED_)
    if mode == "bridges":
        kb = ease_out(prog(t, t0 + 0.4, 2.0))
        dy = lambda x: gy(x) - 150
        piers = list(range(180, 1860, 240))
        for i, x in enumerate(piers):
            a = clamp(kb * len(piers) - i)
            if a > 0:
                cv2.rectangle(img, (int(x - 16), int(dy(x) + 24)), (int(x + 16), int(dy(x) + 24 + (gy(x) - dy(x) - 4) * a)), CONC, -1)
        if kb > 0:
            xs = np.linspace(40, 40 + 1840 * kb, 50)
            deck = np.vstack([np.column_stack([xs, [dy(x) for x in xs]]), np.column_stack([xs[::-1], [dy(x) + 26 for x in xs[::-1]]])])
            fill_poly(img, deck, CONC)
            aa_poly(img, np.column_stack([xs, [dy(x) - 4 for x in xs]]), (90, 90, 96), 4)
        kw = ease_out(prog(t, t0 + 2.4, 0.6))
        if kw > 0:
            x = 900 + 140 * math.sin(t * 0.6)
            g = gy(x)
            cv2.ellipse(img, (int(x), int(g - 26)), (38, 18), 0, 0, 360, (120, 90, 60), -1, cv2.LINE_AA)
            cv2.line(img, (int(x + 28), int(g - 36)), (int(x + 46), int(g - 64)), (120, 90, 60), 8, cv2.LINE_AA)
            for dxx in (-22, -10, 10, 22):
                cv2.line(img, (int(x + dxx), int(g - 12)), (int(x + dxx), int(g + 8)), (100, 76, 50), 5, cv2.LINE_AA)
            label(img, "POR DEBAJO: EL AGUA Y LOS ANIMALES", 600, 230, kw, 52, WHITE, box=(18, 18, 20))
        label(img, "LA ROCA CON PIRITA SE QUEDA ENTERRADA", 1240, 1000, ease_out(prog(t, t0 + 3.2, 0.5)), 46, PYR, box=(18, 18, 20))
    if title:
        label(img, title, W / 2, 70, ease_out(prog(t, t0 - 0.2, 0.4)), 58, WHITE, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


# ------------------------------------------------------------------ pyrite chemistry

def recipe(t, dur, t0=0.3):
    """FeS2 + aire + agua -> ácido sulfúrico (like a car battery)."""
    img = background("dark_grid", t)
    items = [("PIRITA", "HIERRO + AZUFRE", PYR), ("AIRE", "OXÍGENO", (180, 210, 230)), ("LLUVIA", "AGUA", WATER)]
    for i, (a_, b_, col) in enumerate(items):
        a = ease_out(prog(t, t0 + i * 0.6, 0.4))
        x = 330 + i * 420
        cv2.circle(img, (x, 420), int(120 * a), col, -1, cv2.LINE_AA)
        label(img, a_, x, 420, a, 64, (20, 20, 22))
        label(img, b_, x, 590, a, 44, WHITE)
        if i < 2:
            label(img, "+", x + 210, 420, a, 90, WHITE)
    ka = ease_out(prog(t, t0 + 2.0, 0.5))
    label(img, "=", 1510 - 40, 420, ka, 100, WHITE)
    if ka > 0:
        cv2.rectangle(img, (1540, 330), (1800, 520), (60, 60, 66), -1)
        cv2.rectangle(img, (1580, 300), (1620, 330), (90, 90, 96), -1)
        cv2.rectangle(img, (1720, 300), (1760, 330), (90, 90, 96), -1)
        label(img, "ÁCIDO", 1670, 400, ka, 54, ACID)
        label(img, "SULFÚRICO", 1670, 460, ka, 44, ACID)
        label(img, "(COMO EN LA BATERÍA DE UN AUTO)", 1670, 590, ka, 34, GREY)
    label(img, "«EL ORO DE LOS TONTOS»", W / 2, 820, ease_out(prog(t, t0 + 3.0, 0.5)), 80, PYR, box=(18, 18, 20))
    return img


# ------------------------------------------------------------------ balanced cantilever (Bridge 2)

def cantilever(t, dur, t0=0.3, mode="build", n_total=92):
    """Side view: a pier on the slope, a temporary work bridge, and a gantry that walks on the deck hanging pieces one by one
    on each side of the pier, like balancing a scale."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, SKY_T, SKY_B)
    prof = np.column_stack([np.linspace(-20, W + 20, 80), 820 + 0.18 * np.linspace(-20, W + 20, 80) - 60 * np.sin(np.linspace(0, 3.2, 80))])
    fill_poly(img, np.vstack([prof, [[W + 20, H + 20], [-20, H + 20]]]), ROCK)
    _trees(img, prof, t, 34, seed=4, scale=1.4)
    # work bridge (low, light steel)
    kwb = ease_out(prog(t, t0, 0.8))
    if kwb > 0:
        y = 700
        x1 = 120 + (W - 240) * kwb
        cv2.rectangle(img, (120, y), (int(x1), y + 10), (170, 120, 60), -1)
        for x in range(160, int(x1), 120):
            gy = 820 + 0.18 * x - 60 * math.sin(x / (W + 40) * 3.2)
            cv2.line(img, (x, y + 10), (x, int(gy)), (150, 104, 50), 4)
        label(img, "PUENTE PROVISIONAL DE TRABAJO", 640, y + 60, ease_out(prog(t, t0 + 0.4, 0.4)), 40, (230, 170, 90), anchor="l", box=(18, 18, 20))
    # piers
    piers = [560, 1360]
    deck_y = 420
    for px in piers:
        gy = 820 + 0.18 * px - 60 * math.sin(px / (W + 40) * 3.2)
        cv2.rectangle(img, (px - 34, deck_y + 50), (px + 34, int(gy)), CONC, -1)
    # segments hung alternately on each side of pier 1360
    seg_w = 64
    k = clamp((t - (t0 + 1.0)) / max(dur - t0 - 2.2, 1.0))
    n = int(k * 12)
    for i in range(n):
        side = -1 if i % 2 == 0 else 1
        j = i // 2 + 1
        x = 1360 + side * (j * seg_w - seg_w / 2)
        cv2.rectangle(img, (int(x - seg_w / 2 + 2), deck_y), (int(x + seg_w / 2 - 2), deck_y + 50), CONC, -1)
        cv2.rectangle(img, (int(x - seg_w / 2 + 2), deck_y), (int(x + seg_w / 2 - 2), deck_y + 50), CONC_DK, 2)
    # finished span from the first pier
    cv2.rectangle(img, (0, deck_y), (600, deck_y + 50), CONC, -1)
    # gantry walking on the deck
    gx = lerp(560, 1360, ease_io(prog(t, t0 + 0.2, 1.0)))
    cv2.rectangle(img, (int(gx - 240), deck_y - 170), (int(gx + 240), deck_y - 140), (70, 140, 200), -1)
    for dx in (-200, 200):
        cv2.rectangle(img, (int(gx + dx - 12), deck_y - 140), (int(gx + dx + 12), deck_y), (70, 140, 200), -1)
    # the piece being hung (swinging)
    if n < 12 and t > t0 + 1.0:
        side = -1 if n % 2 == 0 else 1
        j = n // 2 + 1
        tx = 1360 + side * (j * seg_w - seg_w / 2)
        fr = ((t - t0 - 1.0) * 12 / max(dur - t0 - 2.2, 1.0)) % 1.0
        yy = lerp(deck_y - 130, deck_y, ease_io(fr))
        cv2.line(img, (int(tx), deck_y - 140), (int(tx), int(yy)), (220, 220, 220), 2)
        cv2.rectangle(img, (int(tx - seg_w / 2 + 2), int(yy)), (int(tx + seg_w / 2 - 2), int(yy + 50)), (200, 196, 186), -1)
    label(img, "MÁQUINA QUE CAMINA SOBRE EL PUENTE", gx, deck_y - 220, ease_out(prog(t, t0 + 0.6, 0.4)), 44, BLUE, box=(18, 18, 20))
    cnt = min(n_total, int(round(lerp(0, n_total, k))))
    label(img, f"{cnt} / {n_total} PIEZAS", 320, 130, 1.0, 70, YELLOW, box=(18, 18, 20))
    label(img, "UNA A CADA LADO, COMO UNA BALANZA", W / 2, 960, ease_out(prog(t, t0 + 2.0, 0.5)), 52, WHITE, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


def s_curve(t, dur, t0=0.3):
    """Bridge 2 from above: a tight S over the void, ~800 ft (more than two football fields)."""
    img = background("dark_grid", t)
    # forest texture
    rng = np.random.default_rng(9)
    for _ in range(520):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(10, 26)), (34 + int(rng.uniform(0, 20)), 70 + int(rng.uniform(0, 30)), 44), -1, cv2.LINE_AA)
    k = ease_io(prog(t, t0, 1.8))
    ts = np.linspace(0, 1, 120)
    xs = 260 + 1400 * ts
    ys = 540 + 230 * np.sin(ts * 2 * math.pi)
    path = np.column_stack([xs, ys])
    q = partial_line(path, k)
    aa_poly(img, q, (60, 60, 64), 46)
    aa_poly(img, q, CONC, 34)
    aa_poly(img, q, (240, 200, 60), 3)
    a = ease_out(prog(t, t0 + 1.8, 0.5))
    if a > 0:
        _dim(img, 260, 1660, 900, "≈ 800 PIES · ≈ 245 M", a)
        # two football fields for scale
        for i in range(2):
            x0 = 300 + i * 640
            cv2.rectangle(img, (x0, 160), (x0 + 600, 300), (40, 110, 50), -1)
            cv2.rectangle(img, (x0, 160), (x0 + 600, 300), WHITE, 2)
            for j in range(1, 10):
                cv2.line(img, (x0 + j * 60, 160), (x0 + j * 60, 300), (200, 220, 200), 1)
        label(img, "MÁS DE DOS CAMPOS DE FÚTBOL AMERICANO", 960, 360, a, 44, WHITE, box=(18, 18, 20))
    label(img, "PUENTE 2 · VISTO DESDE ARRIBA", W / 2, 70, ease_out(prog(t, t0 - 0.2, 0.4)), 54, YELLOW, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


# ------------------------------------------------------------------ cards and schematics

def pieces(t, dur, t0=0.3, gap_label=True, mode="three"):
    """The parkway as three pieces that do not touch, with a 33-mile gap in the middle (schematic, west to east)."""
    img = background("dark_grid", t)
    y = 540
    segs = [("OESTE", 80, 820, GREEN, "CHILHOWEE · WALLAND · WEARS VALLEY"), ("SPUR", 1080, 1180, GREEN, "GATLINBURG"),
            ("ESTE", 1600, 1840, GREEN, "COSBY · I-40")]
    for i, (n, x0, x1, col, sub) in enumerate(segs):
        a = ease_out(prog(t, t0 + i * 0.5, 0.5))
        if a <= 0:
            continue
        xe = lerp(x0, x1, a)
        cv2.line(img, (x0, y), (int(xe), y), col, 26, cv2.LINE_AA)
        label(img, n, (x0 + x1) / 2, y - 80, a, 56, WHITE)
        label(img, sub, (x0 + x1) / 2, y + 70, a, 30, GREY)
    if gap_label:
        a = ease_out(prog(t, t0 + 1.8, 0.6))
        if a > 0:
            for x in range(840, 1580, 40):
                if 1060 < x < 1200:
                    continue
                cv2.line(img, (x, y), (x + 20, y), (180, 70, 60), 6, cv2.LINE_AA)
            label(img, "≈ 33 MILLAS · ≈ 53 KM", 1200, y - 200, a, 66, YELLOW, box=(18, 18, 20))
            label(img, "SOLO BOSQUE", 1200, y + 170, a, 56, RED_, box=(18, 18, 20))
    if mode == "three":
        label(img, "TRES PEDAZOS QUE NO SE TOCAN", W / 2, 120, ease_out(prog(t, t0 + 2.4, 0.4)), 70, YELLOW, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


def corridor(t, dur, t0=0.3):
    """Top view of the 1,000-ft corridor of public land, bought for asphalt and full of trees."""
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = (52, 66, 44)
    rng = np.random.default_rng(11)
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(10, 24)), (30 + int(rng.uniform(0, 30)), 64 + int(rng.uniform(0, 40)), 40), -1, cv2.LINE_AA)
    a = ease_out(prog(t, t0, 0.8))
    yc = 540 + 40 * math.sin(t * 0.2)
    band = img.copy()
    cv2.rectangle(band, (0, int(yc - 170)), (W, int(yc + 170)), (90, 150, 220), -1)
    cv2.addWeighted(band, 0.22 * a, img, 1 - 0.22 * a, 0, img)
    for dy in (-170, 170):
        for x in range(0, W, 50):
            cv2.line(img, (x, int(yc + dy)), (x + 26, int(yc + dy)), (220, 230, 240), 3, cv2.LINE_AA)
    _dim(img, 1700, 1700, yc, "", 0)
    _arrow(img, 1760, yc + 160, 1760, yc - 160, YELLOW, 4)
    _arrow(img, 1760, yc - 160, 1760, yc + 160, YELLOW, 4)
    label(img, "≈ 1.000 PIES · ≈ 300 M", 1700, yc, a, 50, YELLOW, anchor="r", box=(18, 18, 20))
    label(img, "TIERRA PÚBLICA, PAGADA PARA PONER ASFALTO", W / 2, 120, ease_out(prog(t, t0 + 0.8, 0.4)), 56, WHITE, box=(18, 18, 20))
    label(img, "SIN CERCA · SIN CARTEL DE OBRA · SOLO ÁRBOLES", W / 2, 960, ease_out(prog(t, t0 + 1.6, 0.4)), 50, GREEN, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


def house(t, dur, t0=0.3):
    """The house with roof and windows but no door: the missing link."""
    img = background("dark_grid", t)
    x0, y0, w, h = 610, 360, 700, 420
    cv2.rectangle(img, (x0, y0), (x0 + w, y0 + h), (150, 140, 128), -1)
    fill_poly(img, np.array([[x0 - 60, y0], [x0 + w / 2, y0 - 230], [x0 + w + 60, y0]], np.float64), (120, 70, 56))
    for wx in (x0 + 70, x0 + w - 230):
        cv2.rectangle(img, (wx, y0 + 80), (wx + 160, y0 + 220), (150, 200, 230), -1)
        cv2.line(img, (wx + 80, y0 + 80), (wx + 80, y0 + 220), (90, 90, 90), 4)
    dx = x0 + w // 2 - 70
    a = ease_out(prog(t, t0 + 0.8, 0.5))
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    cv2.rectangle(img, (dx, y0 + 180), (dx + 140, y0 + h), (20, 20, 24), -1)
    if a > 0:
        cv2.rectangle(img, (dx - 6, y0 + 174), (dx + 146, y0 + h + 4), (int(232 * a), int(64 + 40 * pulse), 56), 6)
        label(img, "FALTA LA PUERTA", x0 + w / 2, y0 + h + 90, a, 70, RED_, box=(18, 18, 20))
    label(img, "TECHO PUESTO · VENTANAS COLOCADAS", W / 2, 110, ease_out(prog(t, t0, 0.4)), 54, WHITE, box=(18, 18, 20))
    _tag(img, "COMPARACIÓN")
    return img


def timeline(t, dur, t0=0.3, mark=None, items=None, title=None):
    items = items or [("1934", "TENNESSEE PIERDE LA BLUE RIDGE"), ("1944", "LA LEY DE ROOSEVELT"), ("1965", "EMPIEZA WALLAND–WEARS VALLEY"),
                      ("1989", "SE PARA LA OBRA"), ("2013", "PUENTE 2 SIN AUTOS"), ("2018", "SE ABRE"), ("2022", "SE CIERRA PARA ARREGLARLA"),
                      ("2024", "EL CENTRO, OTRA VEZ A ESTUDIO")]
    img = background("dark_grid", t)
    y = 560
    x0, x1 = 140, 1780
    cv2.line(img, (x0, y), (x1, y), (150, 150, 150), 4)
    n = len(items)
    for i, (yr, txt) in enumerate(items):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        a = ease_out(prog(t, t0 + i * 0.16, 0.35))
        hl = mark is not None and (yr == mark or i == mark)
        col = YELLOW if hl else WHITE
        cv2.circle(img, (int(x), y), 16 if hl else 10, col, -1, cv2.LINE_AA)
        up = i % 2 == 0
        label(img, yr, x, y - 70 if up else y + 70, a, 80 if hl else 62, col)
        ws = txt.split()
        l1 = " ".join(ws[: (len(ws) + 1) // 2])
        l2 = " ".join(ws[(len(ws) + 1) // 2:])
        yy = y - 160 if up else y + 160
        label(img, l1, x, yy - 22, a * (1 if hl else 0.85), 36, col)
        if l2:
            label(img, l2, x, yy + 20, a * (1 if hl else 0.85), 36, col)
    if title:
        label(img, title, W / 2, 110, ease_out(prog(t, t0 - 0.2, 0.4)), 60, WHITE, box=(18, 18, 20))
    return img


def bars(t, dur, t0=0.3, items=(("TRAMO DE 2018 · 16 MILLAS", 178, GREEN), ("EL CENTRO · ≈ 33 MILLAS", 360, YELLOW)), unit="MILLONES DE $",
         title=None, maxv=None, note=None):
    img = background("dark_grid", t)
    maxv = maxv or max(v for _, v, _ in items)
    for i, (txt, v, col) in enumerate(items):
        a = ease_out(prog(t, t0 + i * 0.7, 0.9))
        y = 330 + i * 190
        w = 1100 * v / maxv * a
        cv2.rectangle(img, (640, y - 50), (int(640 + max(w, 6)), y + 50), col, -1)
        label(img, txt, 600, y, ease_out(prog(t, t0 + i * 0.7, 0.3)), 48, WHITE, anchor="r")
        label(img, f"{v:,}".replace(",", ".") if isinstance(v, int) else str(v), 680 + w, y, ease_out(prog(t, t0 + i * 0.7 + 0.6, 0.3)), 66, col, anchor="l")
    label(img, unit, W / 2, 120, ease_out(prog(t, t0 - 0.2, 0.4)), 54, GREY)
    if title:
        label(img, title, W / 2, 60, ease_out(prog(t, t0 - 0.2, 0.4)), 44, WHITE)
    if note:
        label(img, note, W / 2, 980, ease_out(prog(t, t0 + len(items) * 0.7 + 0.4, 0.4)), 52, YELLOW, box=(18, 18, 20))
    return img


def presidents(t, dur, t0=0.3, n=14):
    img = background("dark_grid", t)
    label(img, "DESDE 1944 HASTA 2018", W / 2, 140, ease_out(prog(t, t0, 0.4)), 54, GREY)
    k = clamp((t - t0 - 0.3) / 2.2)
    shown = int(round(n * k))
    for i in range(n):
        x = 220 + (i % 7) * 246
        y = 400 + (i // 7) * 280
        col = YELLOW if i < shown else (60, 60, 64)
        cv2.circle(img, (x, y - 50), 40, col, -1, cv2.LINE_AA)
        fill_poly(img, np.array([[x - 70, y + 80], [x - 50, y], [x + 50, y], [x + 70, y + 80]], np.float64), col)
    label(img, f"{shown} PRESIDENTES", W / 2, 960, 1.0, 90, YELLOW, box=(18, 18, 20))
    return img


def checklist(t, dur, t0=0.3, items=("ASFALTO NUEVO", "BARANDAS", "PUENTES", "DESAGÜES"), title="2022 · 31 MILLONES", foot=None, cross=False):
    img = background("dark_grid", t)
    label(img, title, W / 2, 140, ease_out(prog(t, t0 - 0.2, 0.4)), 66, WHITE, box=(18, 18, 20))
    for i, it in enumerate(items):
        a = ease_out(prog(t, t0 + i * 0.35, 0.3))
        y = 320 + i * 130
        col = RED_ if cross else GREEN
        cv2.rectangle(img, (560, y - 40), (640, y + 40), col if a > 0.5 else (80, 80, 80), 5)
        if a > 0.5:
            if cross:
                cv2.line(img, (576, y - 24), (624, y + 24), col, 8, cv2.LINE_AA)
                cv2.line(img, (624, y - 24), (576, y + 24), col, 8, cv2.LINE_AA)
            else:
                aa_poly(img, np.array([[576, y], [596, y + 24], [628, y - 28]], np.float64), col, 8)
        label(img, it, 690, y - 4, a, 64, WHITE, anchor="l")
    if foot:
        label(img, foot, W / 2, H - 120, ease_out(prog(t, t0 + len(items) * 0.35 + 0.3, 0.4)), 56, YELLOW, box=(18, 18, 20))
    return img


def moon_phone(t, dur, t0=0.3):
    img = background("dark_grid", t)
    cv2.line(img, (W // 2, 180), (W // 2, H - 180), (100, 100, 106), 3)
    a = ease_out(prog(t, t0, 0.5))
    b = ease_out(prog(t, t0 + 1.4, 0.5))
    cv2.circle(img, (W // 4, 470), int(150 * a), (220, 220, 210), -1, cv2.LINE_AA)
    for (dx, dy, r) in ((-40, -30, 26), (50, 20, 18), (-10, 60, 14)):
        cv2.circle(img, (W // 4 + dx, 470 + dy), int(r * a), (180, 180, 170), -1, cv2.LINE_AA)
    label(img, "1965", W / 4, 230, a, 90, YELLOW)
    label(img, "NADIE HABÍA PISADO LA LUNA", W / 4, 740, a, 46, WHITE)
    if b > 0:
        cx = 3 * W // 4
        cv2.rectangle(img, (cx - 90, 320), (cx + 90, 640), (210, 210, 214), 6)
        cv2.rectangle(img, (cx - 74, 350), (cx + 74, 600), (60, 110, 170), -1)
        label(img, "2018", 3 * W / 4, 230, b, 90, YELLOW)
        label(img, "INTERNET EN EL BOLSILLO", 3 * W / 4, 740, b, 46, WHITE)
    label(img, "52 AÑOS PARA 16 MILLAS", W / 2, 920, ease_out(prog(t, t0 + 2.4, 0.4)), 70, YELLOW, box=(18, 18, 20))
    return img


def two_sides(t, dur, t0=0.3, left=("UNOS", "MENOS TRÁFICO EN PIGEON FORGE"), right=("OTROS", "QUE EL BOSQUE SIGA SIENDO BOSQUE")):
    img = background("dark_grid", t)
    cv2.line(img, (W // 2, 160), (W // 2, H - 160), (120, 120, 126), 4)
    for i, (who, said) in enumerate((left, right)):
        x = W / 4 if i == 0 else 3 * W / 4
        a = ease_out(prog(t, t0 + i * 0.8, 0.5))
        label(img, who, x, 400, a, 100, YELLOW if i == 0 else GREEN)
        label(img, said, x, 560, a, 48, WHITE)
    label(img, "WEARS VALLEY, JULIO DE 2024", W / 2, 860, ease_out(prog(t, t0 + 1.8, 0.5)), 52, GREY, box=(18, 18, 20))
    return img


def brakes_card(t, dur, t0=0.3):
    """Who stops the center: the park (no decision) and Congress (no check)."""
    img = background("dark_grid", t)
    label(img, "¿QUIÉN LO FRENA?", W / 2, 150, ease_back(clamp(prog(t, t0, 0.5))), 110, YELLOW)
    rows = [("EL SERVICIO DE PARQUES", "MÁS ESTUDIOS · SIN CALENDARIO"), ("EL CONGRESO", "NUNCA HA PUESTO EL CHEQUE")]
    for i, (a_, b_) in enumerate(rows):
        a = ease_out(prog(t, t0 + 0.8 + i * 0.9, 0.4))
        y = 430 + i * 220
        label(img, a_, 880, y, a, 72, WHITE, anchor="r")
        cv2.line(img, (920, int(y)), (1020, int(y)), GREY, 5, cv2.LINE_AA)
        aa_poly(img, np.array([[1000, y - 14], [1022, y], [1000, y + 14]], np.float64), GREY, 5)
        label(img, b_, 1070, y, a, 56, RED_, anchor="l")
    label(img, "«EL AÑO QUE VIENE»", W / 2, 920, ease_out(prog(t, t0 + 2.8, 0.5)), 90, YELLOW, box=(18, 18, 20))
    return img


# ------------------------------------------------------------------ map layers (USGS + NPS)

_MAPD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "map", "fp")
_CACHE = {}


def _chain(lines):
    """Greedy chaining of line pieces into one polyline (lon/lat)."""
    lines = [list(map(tuple, l)) for l in lines if len(l) > 1]
    if not lines:
        return []
    out = lines.pop(0)
    while lines:
        best, bd, rev, front = None, 1e9, False, False
        for i, l in enumerate(lines):
            for r in (False, True):
                ll = l[::-1] if r else l
                d1 = (ll[0][0] - out[-1][0]) ** 2 + (ll[0][1] - out[-1][1]) ** 2
                d2 = (ll[-1][0] - out[0][0]) ** 2 + (ll[-1][1] - out[0][1]) ** 2
                if d1 < bd:
                    best, bd, rev, front = i, d1, r, False
                if d2 < bd:
                    best, bd, rev, front = i, d2, r, True
        l = lines.pop(best)
        l = l[::-1] if rev else l
        out = (l + out) if front else (out + l)
    return out


def parkway(name):
    """Lon/lat polylines of the built sections: 'west1' (Chilhowee–Walland), 'west2' (Walland–Wears Valley, 2018),
    'spur' (Gatlinburg Spur), 'east' (Cosby–I-40)."""
    if name in _CACHE:
        return _CACHE[name]
    want = {"west1": ("Foothills Parkway Section 8h", "Foothills Parkway Section 8g"), "west2": ("Foothills Pkwy",),
            "east": ("Foothills Parkway Section 8a",), "spur": ("Gatlinburg Spur Road (North)",)}[name]
    lines = []
    for f in ("r_31.geojson", "r_30.geojson"):
        p = os.path.join(_MAPD, f)
        if not os.path.exists(p):
            continue
        for ft in json.load(open(p))["features"]:
            if (ft["properties"].get("name") or "") in want:
                g = ft["geometry"]
                lines += [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
    pts = _chain(lines)
    # simplify a little
    step = max(1, len(pts) // 220)
    pts = pts[::step] + [pts[-1]] if pts else pts
    _CACHE[name] = [tuple(p[:2]) for p in pts]
    return _CACHE[name]


GAP = [(-83.644, 35.728), (-83.60, 35.737), (-83.56, 35.748), (-83.524, 35.758), (-83.47, 35.762), (-83.41, 35.770), (-83.35, 35.780),
       (-83.29, 35.794), (-83.247, 35.806)]
MISSING_LINK = (-83.718, 35.716)       # approximate position of the 1.65-mile Missing Link (drawn as "aprox.")


def park_polys():
    if "park" in _CACHE:
        return _CACHE["park"]
    d = json.load(open(os.path.join(_MAPD, "nps.geojson")))
    polys = []
    for f in d["features"]:
        if f["properties"].get("UNIT_CODE") != "GRSM":
            continue
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            polys.append([tuple(c[:2]) for c in poly[0]])
    _CACHE["park"] = polys
    return polys


def blue_ridge():
    if "blri" in _CACHE:
        return _CACHE["blri"]
    d = json.load(open(os.path.join(_MAPD, "nps.geojson")))
    polys = []
    for f in d["features"]:
        if f["properties"].get("UNIT_CODE") != "BLRI":
            continue
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            polys.append([tuple(c[:2]) for c in poly[0]])
    _CACHE["blri"] = polys
    return polys

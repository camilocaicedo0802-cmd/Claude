"""Hoosac Tunnel: diagrams drawn in code for this episode (all schematic, labelled ESQUEMA or RECREACIÓN).

The mountain in profile with the tunnel, the two portals and the central shaft (today, how it was dug, autumn 1867,
the meeting of the headings in 1872, the length); the central shaft in section with the hoist house, the cable and the
bucket, the pumps and the wooden ladder that stops 75 ft above the bottom (anatomy, depth, the fire and the collapse,
the smoke, Mallory on the rope, the water that rises 16 ft a day, the winter, the pumping out, the missing ladder and
the raft); the naphtha lamp in the engine house; the oval of the shaft seen from above; Mallory hanging from the beam;
the granite stone of 2013; newspaper cards (paraphrased, translated).
"""
import math

import cv2
import numpy as np

from engine import H, W, WHITE, YELLOW, clamp, ease_in, ease_io, ease_out, lerp, prog
from gfx import background
from gfx2 import GREY, aa_poly, fill_poly, label, partial_line
from gfx19 import _arrow, _vgrad

RED_ = (232, 64, 56)
ORANGE = (236, 128, 40)
FLAME = (255, 196, 80)
SKY_T = (22, 28, 40)
SKY_B = (70, 86, 104)
ROCK = (74, 70, 68)
ROCK_DK = (48, 45, 44)
ROCK_HI = (104, 98, 92)
SOIL = (86, 74, 60)
FOREST = (40, 70, 50)
WOOD = (120, 84, 52)
WOOD_DK = (78, 54, 34)
IRON = (40, 40, 44)
WATER = (34, 58, 74)
WATER_HI = (70, 110, 130)
SNOW = (226, 230, 236)
GAS = (120, 200, 110)
STONE = (128, 128, 124)


def _tag(img, txt="ESQUEMA", a=0.8):
    label(img, txt, W - 40, H - 46, a, 30, GREY, anchor="r")


def _blend_poly(img, pts, col, a):
    if a <= 0.01:
        return
    ov = img.copy()
    fill_poly(ov, pts, col)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _glow(img, x, y, r, col, a):
    if a <= 0.01 or r < 2:
        return
    x0, x1 = int(max(0, x - r)), int(min(W, x + r))
    y0, y1 = int(max(0, y - r)), int(min(H, y + r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r
    m = (np.clip(1 - d, 0, 1) ** 2 * a)[..., None]
    sub = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = np.clip(sub + m * (np.array(col, np.float32) - sub * 0.3), 0, 255).astype(np.uint8)


def _man(img, x, y, s=1.0, col=(20, 20, 22), lamp=False, arms="down", lamp_a=1.0):
    """Simple miner silhouette standing on (x, y)."""
    h = 70 * s
    hx, hy = x, y - h
    cv2.circle(img, (int(hx), int(hy)), int(9 * s), col, -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(hx), int(hy - 4 * s)), (int(12 * s), int(5 * s)), 0, 180, 360, col, -1, cv2.LINE_AA)
    aa_poly(img, [[x, y - h + 9 * s], [x, y - 28 * s]], col, max(2, int(7 * s)))
    aa_poly(img, [[x, y - 28 * s], [x - 10 * s, y]], col, max(2, int(6 * s)))
    aa_poly(img, [[x, y - 28 * s], [x + 10 * s, y]], col, max(2, int(6 * s)))
    if arms == "up":
        aa_poly(img, [[x - 14 * s, y - h - 8 * s], [x, y - h + 18 * s], [x + 14 * s, y - h - 8 * s]], col, max(2, int(5 * s)))
    else:
        aa_poly(img, [[x - 12 * s, y - 32 * s], [x, y - h + 18 * s], [x + 12 * s, y - 32 * s]], col, max(2, int(5 * s)))
    if lamp:
        _glow(img, hx, hy - 6 * s, 26 * s, (255, 220, 140), 0.9 * lamp_a)
        cv2.circle(img, (int(hx), int(hy - 6 * s)), max(2, int(3 * s)), (255, 236, 170), -1, cv2.LINE_AA)


def _flames(img, x0, x1, yb, h, t, seed=1, a=1.0, n=14):
    if a <= 0.01:
        return
    rng = np.random.default_rng(seed)
    ov = img.copy()
    for i in range(n):
        cx = lerp(x0, x1, (i + rng.uniform(0.2, 0.8)) / n)
        hh = h * (0.55 + 0.45 * abs(math.sin(t * rng.uniform(5, 9) + i))) * rng.uniform(0.6, 1.1)
        w = (x1 - x0) / n * 1.3
        tip = cx + 10 * math.sin(t * 7 + i * 1.7)
        fill_poly(ov, [[cx - w / 2, yb], [tip, yb - hh], [cx + w / 2, yb]], ORANGE if i % 2 else (230, 90, 30))
        fill_poly(ov, [[cx - w / 4, yb], [tip, yb - hh * 0.6], [cx + w / 4, yb]], FLAME)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)
    _glow(img, (x0 + x1) / 2, yb - h * 0.4, (x1 - x0) * 0.8, (255, 150, 60), 0.35 * a)


def _smoke(img, x, y, t, a=0.6, spread=1.0, seed=3, n=9, up=380):
    rng = np.random.default_rng(seed)
    ov = img.copy()
    for i in range(n):
        ph = (t * 0.35 + i / n) % 1.0
        cx = x + math.sin(i * 2.1 + t * 0.6) * 40 * spread + ph * 60 * spread * rng.uniform(-1, 1)
        cy = y - ph * up
        r = 30 + ph * 90 * spread
        g = int(70 + 40 * (1 - ph))
        cv2.circle(ov, (int(cx), int(cy)), int(r), (g, g, g + 4), -1, cv2.LINE_AA)
    cv2.addWeighted(ov, a * 0.55, img, 1 - a * 0.55, 0, dst=img)


# ------------------------------------------------------------------ the mountain in profile

PX0, PX1, TY = 230, 1690, 800          # west portal, east portal, tunnel level (screen)
SX = 1000                              # central shaft


def _surf(x):
    """Hoosac Mountain seen from the side (screen y), west on the left (North Adams), east on the right (Deerfield)."""
    k = (x - PX0) / (PX1 - PX0)
    if x < PX0:
        return 812 + 0.02 * (PX0 - x)
    if x > PX1:
        return 812
    base = 812 - 560 * math.sin(math.pi * k) ** 0.7
    return base + 26 * math.sin(x / 61.0) + 14 * math.sin(x / 23.0) - 40 * math.exp(-((x - 560) / 120) ** 2)


def _mountain(img, t):
    _vgrad(img, 0, H, SKY_T, SKY_B)
    xs = np.linspace(-20, W + 20, 260)
    prof = np.column_stack([xs, [_surf(x) for x in xs]])
    fill_poly(img, np.vstack([prof, [[W + 20, H + 20], [-20, H + 20]]]), ROCK)
    for i in range(1, 6):
        aa_poly(img, prof + np.array([0, i * 60]), ROCK_DK, 2)
    rng = np.random.default_rng(4)
    for i in range(70):
        x = rng.uniform(40, W - 40)
        y = _surf(x)
        hgt = rng.uniform(16, 30)
        fill_poly(img, [[x - hgt * 0.3, y + 3], [x, y - hgt], [x + hgt * 0.3, y + 3]], FOREST)
    fill_poly(img, [[0, 840], [PX0 - 40, 830], [PX0 - 40, H], [0, H]], (60, 58, 56))
    fill_poly(img, [[PX1 + 40, 830], [W, 840], [W, H], [PX1 + 40, H]], (60, 58, 56))
    cv2.rectangle(img, (PX1 + 70, 846), (W, 870), (60, 96, 120), -1)
    return prof


def _tunnel(img, xa, xb, col=(16, 16, 18), edge=YELLOW):
    if xb <= xa:
        return
    cv2.rectangle(img, (int(xa), TY - 14), (int(xb), TY + 14), col, -1)
    cv2.line(img, (int(xa), TY - 14), (int(xb), TY - 14), edge, 3, cv2.LINE_AA)
    cv2.line(img, (int(xa), TY + 14), (int(xb), TY + 14), edge, 3, cv2.LINE_AA)


def _shaft_col(img, depth_frac, col=(16, 16, 18), edge=YELLOW):
    top = _surf(SX)
    bot = lerp(top, TY, depth_frac)
    cv2.rectangle(img, (SX - 14, int(top)), (SX + 14, int(bot)), col, -1)
    cv2.line(img, (SX - 14, int(top)), (SX - 14, int(bot)), edge, 3, cv2.LINE_AA)
    cv2.line(img, (SX + 14, int(top)), (SX + 14, int(bot)), edge, 3, cv2.LINE_AA)
    return top, bot


def _house(img, x, y, s=1.0, col=WOOD, roof=WOOD_DK):
    cv2.rectangle(img, (int(x - 46 * s), int(y - 50 * s)), (int(x + 46 * s), int(y)), col, -1)
    fill_poly(img, [[x - 56 * s, y - 50 * s], [x, y - 82 * s], [x + 56 * s, y - 50 * s]], roof)


def _train(img, x, w=300):
    for k in range(6):
        cx = x - k * (w / 6)
        if PX0 - 60 < cx < PX1 + 60:
            cv2.rectangle(img, (int(cx - w / 6 + 6), TY - 10), (int(cx), TY + 9), (200, 170, 70) if k == 0 else (150, 150, 156), -1)


def profile(t, dur, mode="today", t0=0.3):
    """Hoosac Mountain in profile. modes: today, dig, 1867, meet, length."""
    img = np.zeros((H, W, 3), np.uint8)
    _mountain(img, t)
    top = _surf(SX)
    if mode == "today":
        _tunnel(img, PX0, PX1)
        x = lerp(PX0 - 200, PX1 + 260, ((t - t0) / max(dur, 6.0)) % 1.0)
        _train(img, x)
        _shaft_col(img, 1.0, edge=(200, 200, 200))
        _house(img, SX, top, 0.8, (150, 150, 150), (110, 110, 110))
        _smoke(img, SX, top - 60, t, 0.7, 0.8)
        a = ease_out(prog(t, t0 + 0.6, 0.5))
        label(img, "CASITA CON VENTILADOR · FLORIDA", SX, top - 150, a, 42, YELLOW, box=(18, 18, 20))
        b = ease_out(prog(t, t0 + 1.2, 0.5))
        label(img, "MÁS DE 1.000 PIES", SX + 40, (top + TY) / 2, b, 46, WHITE, anchor="l", box=(18, 18, 20))
        c = ease_out(prog(t, t0 + 0.2, 0.5))
        label(img, "≈ 5 TRENES DE CARGA AL DÍA · 25 MILLAS POR HORA", W / 2, 960, c, 44, WHITE, box=(18, 18, 20))
    elif mode == "dig0":
        k1 = ease_io(prog(t, t0, max(1.0, dur - 1.0))) * 0.12
        _tunnel(img, PX0, lerp(PX0, PX1, k1))
        _tunnel(img, lerp(PX1, PX0, k1), PX1)
        label(img, "UNOS POCOS PIES AL DÍA", W / 2, 960, ease_out(prog(t, t0 + 0.3, 0.5)), 46, WHITE, box=(18, 18, 20))
    elif mode == "dig":
        k1 = 0.12
        _tunnel(img, PX0, lerp(PX0, PX1, k1))
        _tunnel(img, lerp(PX1, PX0, k1), PX1)
        ks = ease_io(prog(t, t0, 1.2))
        if ks > 0:
            _shaft_col(img, ks)
            _house(img, SX, top, 0.7)
            label(img, "EL ATAJO: UN POZO EN EL CENTRO", SX, top - 130, ease_out(prog(t, t0 + 0.3, 0.4)), 46, YELLOW, box=(18, 18, 20))
        kh = ease_io(prog(t, t0 + 1.6, 1.4)) * 0.12
        if kh > 0:
            _tunnel(img, SX - kh * (PX1 - PX0), SX + kh * (PX1 - PX0))
            a = ease_out(prog(t, t0 + 1.6, 0.3))
            _arrow(img, SX - 30, TY + 50, SX - 150, TY + 50, YELLOW, 4)
            _arrow(img, SX + 30, TY + 50, SX + 150, TY + 50, YELLOW, 4)
            label(img, "HACIA LOS DOS LADOS A LA VEZ", SX, TY + 110, a, 40, YELLOW, box=(18, 18, 20))
    elif mode == "1867":
        _tunnel(img, PX0, PX0 + 420)
        _tunnel(img, PX1 - 520, PX1)
        frac = 580.0 / 1028.0
        _, bot = _shaft_col(img, ease_io(prog(t, t0, 1.2)) * frac)
        for y in np.arange(bot + 10, TY - 10, 22):
            cv2.line(img, (SX, int(y)), (SX, int(y + 10)), (150, 150, 150), 2)
        _house(img, SX, top, 0.7)
        a = ease_out(prog(t, t0 + 1.0, 0.5))
        label(img, "OTOÑO DE 1867: ≈ 580 PIES", SX + 40, (top + bot) / 2, a, 46, YELLOW, anchor="l", box=(18, 18, 20))
        b = ease_out(prog(t, t0 + 1.8, 0.5))
        label(img, "13 HOMBRES EN EL FONDO", SX + 40, bot + 10, b, 40, WHITE, anchor="l", box=(18, 18, 20))
    elif mode == "meet":
        k = ease_io(prog(t, t0, 1.8))
        _shaft_col(img, 1.0)
        _house(img, SX, top, 0.7)
        _tunnel(img, PX0, lerp(PX0 + 420, PX1 - 520, k * 0.5) if k < 1 else SX)
        _tunnel(img, lerp(PX1 - 520, PX0 + 420, k * 0.5) if k < 1 else SX, PX1)
        _tunnel(img, PX0, PX1) if k >= 1 else None
        a = ease_out(prog(t, t0 + 0.2, 0.4))
        label(img, "AGOSTO DE 1870: EL POZO LLEGA AL TÚNEL", SX, top - 130, a, 44, YELLOW, box=(18, 18, 20))
        b = ease_out(prog(t, t0 + 1.9, 0.4))
        label(img, "1872: SE JUNTAN BAJO LA ROCA · DESVÍO: POCO MÁS DE MEDIA PULGADA", W / 2, 960, b, 40, WHITE, box=(18, 18, 20))
    elif mode == "length":
        _tunnel(img, PX0, lerp(PX0, PX1, ease_io(prog(t, t0, 1.4))))
        a = ease_out(prog(t, t0 + 1.2, 0.5))
        if a > 0:
            cv2.line(img, (PX0, 900), (PX1, 900), YELLOW, 4, cv2.LINE_AA)
            for x in (PX0, PX1):
                cv2.line(img, (x, 884), (x, 916), YELLOW, 4, cv2.LINE_AA)
            label(img, "CASI 5 MILLAS · ≈ 8 KM", W / 2, 960, a, 54, YELLOW, box=(18, 18, 20))
        b = ease_out(prog(t, t0 + 2.0, 0.5))
        label(img, "EL MÁS LARGO INTENTADO EN NORTEAMÉRICA", W / 2, 150, b, 54, WHITE, box=(18, 18, 20))
    la = ease_out(prog(t, t0, 0.4))
    label(img, "BOCA OESTE · NORTH ADAMS", PX0 + 10, TY + 70, la, 36, WHITE, anchor="l", box=(18, 18, 20))
    label(img, "BOCA ESTE · RÍO DEERFIELD", PX1 - 10, TY + 70, la, 36, WHITE, anchor="r", box=(18, 18, 20))
    _tag(img, "ESQUEMA · ALTURA EXAGERADA")
    return img


# ------------------------------------------------------------------ the central shaft in section

GY = 260                 # ground level at the shaft mouth
SB = 1010                # bottom of the shaft in 1867 (580 ft)
SL, SR = 790, 1130       # shaft walls
PXFT = (SB - GY) / 580.0  # px per foot
LAD = SB - 75 * PXFT     # where the ladder stops (first platform)


def _yft(ft_above_bottom):
    return SB - ft_above_bottom * PXFT


def _shaft_bg(img, t, snow=0.0, debris=0.0):
    _vgrad(img, 0, GY, SKY_T, SKY_B)
    img[GY:] = ROCK
    rng = np.random.default_rng(7)
    for i in range(16):
        y = GY + 30 + i * 48 + rng.uniform(-8, 8)
        aa_poly(img, [[0, y], [SL, y + rng.uniform(-10, 10)]], ROCK_DK, 2)
        aa_poly(img, [[SR, y + rng.uniform(-10, 10)], [W, y]], ROCK_DK, 2)
    cv2.rectangle(img, (0, GY - 6), (W, GY + 10), SOIL, -1)
    cv2.rectangle(img, (SL, GY), (SR, SB), (10, 10, 12), -1)
    cv2.rectangle(img, (SL, SB), (SR, H), ROCK_DK, -1)
    _vgrad(img[:, SL:SR], GY, H, (28, 26, 26), (6, 6, 8)) if False else None
    for x in (SL, SR):
        cv2.line(img, (x, GY), (x, SB), ROCK_HI, 3, cv2.LINE_AA)
    if snow > 0:
        cv2.rectangle(img, (0, GY - 22), (SL, GY + 2), SNOW, -1)
        cv2.rectangle(img, (SR, GY - 22), (W, GY + 2), SNOW, -1)
        _blend_poly(img, [[0, 0], [W, 0], [W, GY], [0, GY]], (200, 205, 215), 0.12 * snow)


def _ladder(img, a=1.0, col=(150, 112, 70), stop=LAD):
    x0, x1 = SL + 18, SL + 54
    cv2.line(img, (x0, GY), (x0, int(stop)), col, 4, cv2.LINE_AA)
    cv2.line(img, (x1, GY), (x1, int(stop)), col, 4, cv2.LINE_AA)
    for y in np.arange(GY + 14, stop, 26):
        cv2.line(img, (x0, int(y)), (x1, int(y)), col, 3, cv2.LINE_AA)
    cv2.rectangle(img, (SL, int(stop)), (SL + 150, int(stop) + 8), WOOD, -1)


def _pipes(img, flow, t, a=1.0):
    xw, xa = SR - 40, SR - 70
    cv2.line(img, (xw, GY - 40), (xw, SB - 20), (90, 96, 104), 9, cv2.LINE_AA)
    cv2.line(img, (xa, GY - 40), (xa, SB - 60), (120, 124, 130), 7, cv2.LINE_AA)
    if flow > 0:
        for k in range(6):
            yy = SB - 40 - ((t * 120 + k * 120) % (SB - GY - 60))
            cv2.circle(img, (xw, int(yy)), 5, (120, 180, 230), -1, cv2.LINE_AA)
            y2 = GY + 20 + ((t * 120 + k * 120) % (SB - GY - 100))
            cv2.circle(img, (xa, int(y2)), 4, (240, 240, 240), -1, cv2.LINE_AA)


def _hoist_house(img, t, burn=0.0, drop=0.0, a=1.0):
    y = GY + drop
    x0, x1 = SL - 140, SR + 140
    col = tuple(int(lerp(c, 30, burn * 0.8)) for c in WOOD)
    cv2.rectangle(img, (x0, int(y - 170)), (x1, int(y)), col, -1)
    fill_poly(img, [[x0 - 20, y - 170], [(x0 + x1) / 2, y - 250], [x1 + 20, y - 170]], tuple(int(lerp(c, 20, burn)) for c in WOOD_DK))
    for xx in np.arange(x0 + 20, x1, 40):
        cv2.line(img, (int(xx), int(y - 170)), (int(xx), int(y)), WOOD_DK, 2)
    cv2.circle(img, ((SL + SR) // 2, int(y - 110)), 34, IRON, -1, cv2.LINE_AA)


def _water(img, level_ft, t, a=1.0, floating=0):
    if level_ft <= 0:
        return SB
    yw = _yft(level_ft)
    _blend_poly(img, [[SL + 2, yw], [SR - 2, yw], [SR - 2, SB], [SL + 2, SB]], WATER, 0.92 * a)
    aa_poly(img, [[SL + 2, yw + 2 * math.sin(t * 2 + x / 40)] for x in range(SL, SR, 20)] if False else [[SL + 2, yw], [SR - 2, yw]], WATER_HI, 3)
    rng = np.random.default_rng(11)
    for i in range(floating):
        x = rng.uniform(SL + 30, SR - 90)
        ang = rng.uniform(-0.3, 0.3)
        L = rng.uniform(60, 120)
        yy = yw - 3 + 2 * math.sin(t * 1.3 + i)
        aa_poly(img, [[x, yy], [x + L * math.cos(ang), yy + L * math.sin(ang) * 0.2]], (30, 24, 20), 9)
    return yw


def _men(img, n=13, y=SB, lamp=True, lamp_a=1.0, s=0.8, x0=SL + 60, x1=SR - 110):
    for i in range(n):
        x = lerp(x0, x1, (i + 0.5) / n) + (8 if i % 2 else -8)
        _man(img, x, y - (6 if i % 3 == 1 else 0), s, lamp=lamp and i % 2 == 0, lamp_a=lamp_a)


def shaft(t, dur, mode="anatomy", t0=0.3):
    """The central shaft in section (580 ft in autumn 1867). modes: anatomy, depth, fire, smoke, rope, rope2, flood,
    winter, pumpout, ladder, raft."""
    img = np.zeros((H, W, 3), np.uint8)
    winter = mode in ("winter",)
    _shaft_bg(img, t, snow=1.0 if winter else 0.0)
    cx = (SL + SR) / 2
    tag = "ESQUEMA"
    if mode in ("anatomy", "depth"):
        _ladder(img)
        _pipes(img, 1.0, t)
        _hoist_house(img, t)
        yb = lerp(GY + 40, SB - 40, 0.5 + 0.45 * math.sin((t - t0) * 0.7))
        cv2.line(img, (int(cx), GY - 110), (int(cx), int(yb)), (190, 190, 190), 2, cv2.LINE_AA)
        cv2.rectangle(img, (int(cx - 26), int(yb)), (int(cx + 26), int(yb + 40)), IRON, -1)
        _men(img, 13, SB, lamp=True)
        _water(img, 1.0, t)
        if mode == "anatomy":
            items = [("CASA DE MÁQUINAS", SR + 160, GY - 120, 0.0), ("CABLE Y BALDE", cx + 60, GY + 150, 0.6),
                     ("BOMBAS: SACAN EL AGUA, METEN AIRE", SR + 30, GY + 330, 1.2), ("ESCALERA DE MADERA, POR SI ACASO", SL - 30, GY + 230, 1.8),
                     ("13 HOMBRES EN EL FONDO", SR + 30, SB - 40, 2.4)]
            for txt, x, y, dt in items:
                a = ease_out(prog(t, t0 + dt, 0.4))
                anchor = "r" if x < SL else "l"
                label(img, txt, x, y, a, 40, YELLOW if dt == 0.0 else WHITE, anchor=anchor, box=(18, 18, 20))
        else:
            a = ease_out(prog(t, t0, 0.5))
            xd = SL - 80
            cv2.line(img, (xd, GY), (xd, SB), YELLOW, 4, cv2.LINE_AA)
            for y in (GY, SB):
                cv2.line(img, (xd - 16, int(y)), (xd + 16, int(y)), YELLOW, 4, cv2.LINE_AA)
            label(img, "≈ 580 PIES", xd - 30, (GY + SB) / 2, a, 60, YELLOW, anchor="r", box=(18, 18, 20))
            kf = ease_io(prog(t, t0 + 0.6, 1.8))
            nfl = int(42 * kf)
            for i in range(nfl):
                y = GY + 10 + i * (SB - GY - 20) / 42
                cv2.line(img, (SR + 40, int(y)), (SR + 120, int(y)), (170, 170, 170), 2)
            b = ease_out(prog(t, t0 + 2.2, 0.5))
            label(img, "UN EDIFICIO DE +40 PISOS, BOCA ABAJO", SR + 150, (GY + SB) / 2, b, 46, WHITE, anchor="l", box=(18, 18, 20))
    elif mode == "fire":
        # 0: house burns; 1.0: cable snaps, bucket falls; 1.8: irons rain; 2.6: burning beams; 3.4: the house falls in
        T = t - t0
        burn = ease_in(prog(T, 0.0, 1.0))
        drop = ease_in(prog(T, 3.4, 1.0)) * 260
        _ladder(img)
        _pipes(img, 1.0 if T < 3.4 else 0.0, t)
        _men(img, 13, SB, lamp=True)
        _water(img, lerp(1, 8, prog(T, 3.6, 2.0)), t)
        kb = ease_in(prog(T, 1.0, 0.9))
        yb = lerp(GY + 60, SB - 60, kb)
        cv2.rectangle(img, (int(cx - 26), int(yb)), (int(cx + 26), int(yb + 40)), IRON, -1)
        if kb < 0.05:
            cv2.line(img, (int(cx), GY - 110), (int(cx), int(yb)), (190, 190, 190), 2, cv2.LINE_AA)
        rng = np.random.default_rng(21)
        for i in range(26):
            ki = ease_in(prog(T, 1.8 + rng.uniform(0, 0.6), 0.9))
            if 0 < ki:
                x = rng.uniform(SL + 30, SR - 30)
                y = lerp(GY - 20, SB - 30 - rng.uniform(0, 40), ki)
                cv2.rectangle(img, (int(x - 7), int(y - 16)), (int(x + 7), int(y + 16)), (34, 34, 38), -1)
        for i in range(10):
            ki = ease_in(prog(T, 2.6 + rng.uniform(0, 0.6), 1.0))
            if 0 < ki:
                x = rng.uniform(SL + 40, SR - 120)
                y = lerp(GY - 40, SB - 60 - rng.uniform(0, 80), ki)
                ang = rng.uniform(-0.6, 0.6) + ki * 2
                L = rng.uniform(80, 130)
                p0 = (x, y)
                p1 = (x + L * math.cos(ang), y + L * math.sin(ang))
                aa_poly(img, [p0, p1], (60, 34, 20), 10)
                _glow(img, p1[0], p1[1], 30, (255, 140, 40), 0.6)
        if drop < 250:
            _hoist_house(img, t, burn, drop)
            _flames(img, SL - 150, SR + 150, GY - 160 + drop, 180 * burn + 20, t, a=burn)
        else:
            _blend_poly(img, [[SL - 160, GY - 30], [SR + 160, GY - 30], [SR, GY + 60], [SL, GY + 60]], (40, 30, 26), 1.0)
            _flames(img, SL - 60, SR + 60, GY + 20, 120, t, a=1.0)
        _smoke(img, cx, GY - 180 + drop * 0.3, t, 0.8 * burn, 1.6)
        tag = "RECREACIÓN"
    elif mode == "smoke":
        _ladder(img, stop=LAD)
        _blend_poly(img, [[SL - 160, GY - 30], [SR + 160, GY - 30], [SR, GY + 50], [SL, GY + 50]], (34, 28, 24), 1.0)
        for i in range(12):
            x = SL - 140 + i * 36
            aa_poly(img, [[x, GY - 20 - (i % 3) * 8], [x + 60, GY + 10]], (28, 22, 18), 9)
        _smoke(img, cx, GY - 30, t, 0.9, 1.4, n=12)
        _water(img, 12, t, floating=6)
        tag = "RECREACIÓN"
    elif mode in ("rope", "rope2"):
        _ladder(img)
        _blend_poly(img, [[SL - 160, GY - 30], [SR + 160, GY - 30], [SR, GY + 40], [SL, GY + 40]], (34, 28, 24), 1.0)
        _smoke(img, cx, GY - 30, t, 0.5, 1.2)
        yw = _water(img, 14, t, floating=6)
        target = yw - 80 if mode == "rope" else _yft(70 + 14)
        k = ease_io(prog(t, t0, 3.0))
        ym = lerp(GY - 60, target, k)
        cv2.line(img, (int(cx), 0), (int(cx), int(ym - 60)), (200, 190, 160), 3, cv2.LINE_AA)
        out = ease_in(prog(t, t0 + 3.2, 0.6)) if mode == "rope2" else 0.0
        _man(img, cx, ym + 10, 1.1, (14, 14, 16), lamp=True, lamp_a=1 - out, arms="up")
        if mode == "rope":
            label(img, "THOMAS MALLORY, ATADO A UNA CUERDA", cx + 90, ym - 40, ease_out(prog(t, t0 + 0.4, 0.4)), 40, YELLOW, anchor="l",
                  box=(18, 18, 20))
            label(img, "10–15 PIES DE AGUA Y MADEROS QUEMADOS", SR + 30, yw + 30, ease_out(prog(t, t0 + 2.4, 0.4)), 38, WHITE,
                  anchor="l", box=(18, 18, 20))
        else:
            label(img, "A ~70 PIES DEL FONDO: SE LE APAGA EL FAROL", SR + 30, ym, ease_out(prog(t, t0 + 3.3, 0.4)), 40, YELLOW,
                  anchor="l", box=(18, 18, 20))
        tag = "RECREACIÓN"
    elif mode == "flood":
        _ladder(img)
        _blend_poly(img, [[SL - 160, GY - 30], [SR + 160, GY - 30], [SR, GY + 40], [SL, GY + 40]], (34, 28, 24), 1.0)
        k = ease_io(prog(t, t0, max(1.0, dur - t0 - 1.0)))
        lev = lerp(14, 110, k)
        _water(img, lev, t, floating=7)
        ref = _yft(48)
        a = ease_out(prog(t, t0 + 0.4, 0.4))
        cv2.line(img, (SR + 10, int(ref)), (SR + 70, int(ref)), YELLOW, 4)
        label(img, "48 PIES ≈ UN EDIFICIO DE 4 PISOS", SR + 90, ref, a, 42, YELLOW, anchor="l", box=(18, 18, 20))
        label(img, "SIN BOMBAS: +16 PIES AL DÍA", W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE, box=(18, 18, 20))
    elif mode == "winter":
        _ladder(img)
        _blend_poly(img, [[SL - 160, GY - 40], [SR + 160, GY - 40], [SR, GY + 40], [SL, GY + 40]], (200, 204, 212), 1.0)
        _water(img, 520, t, floating=3)
        rng = np.random.default_rng(31)
        for i in range(90):
            ph = (t * 0.15 + i / 90) % 1.0
            x = (rng.uniform(0, W) + 30 * math.sin(t + i)) % W
            y = ph * H
            cv2.circle(img, (int(x), int(y)), 2 + i % 2, (235, 238, 245), -1, cv2.LINE_AA)
    elif mode == "pumpout":
        _ladder(img)
        k = ease_io(prog(t, t0, max(1.0, dur - t0 - 0.8)))
        _pipes(img, 1.0, t)
        _water(img, lerp(300, 27, k), t, floating=6)
        label(img, "SEPTIEMBRE DE 1868: EMPIEZAN A VACIARLO", W / 2, 120, ease_out(prog(t, t0, 0.4)), 50, WHITE, box=(18, 18, 20))
        label(img, "OCTUBRE: QUEDAN 27 PIES", SR + 40, _yft(27) - 40, ease_out(prog(t, dur - 1.2, 0.4)), 42, YELLOW, anchor="l",
              box=(18, 18, 20))
    elif mode in ("ladder", "raft"):
        _ladder(img)
        _pipes(img, 0.0, t)
        a = ease_out(prog(t, t0, 0.5))
        if mode == "ladder":
            _water(img, 4, t)
            _men(img, 13, SB, lamp=True, lamp_a=0.6)
            xb = SL - 40
            cv2.line(img, (xb, int(LAD)), (xb, SB), RED_, 5, cv2.LINE_AA)
            for y in (LAD, SB):
                cv2.line(img, (xb - 16, int(y)), (xb + 16, int(y)), RED_, 5, cv2.LINE_AA)
            label(img, "LE FALTABAN 75 PIES", xb - 30, (LAD + SB) / 2, a, 52, RED_, anchor="r", box=(18, 18, 20))
            label(img, "LA ESCALERA ACABA AQUÍ", SL + 170, LAD - 10, ease_out(prog(t, t0 + 0.8, 0.4)), 40, YELLOW, anchor="l",
                  box=(18, 18, 20))
        else:
            k = ease_io(prog(t, t0, max(1.0, dur - t0 - 1.2)))
            lev = lerp(6, 62, k)
            yw = _water(img, lev, t)
            rx0, rx1 = SL + 150, SL + 330
            _glow(img, rx0 + 80, yw - 60, 200, (255, 200, 120), 0.5 * (1 - 0.6 * k))
            aa_poly(img, [[rx0, yw - 4], [rx1, yw - 4]], (150, 110, 70), 14)
            for i in range(6):
                _man(img, rx0 + 18 + i * 30, yw - 12, 0.62, (150, 140, 120), lamp=(i == 2), lamp_a=1 - 0.7 * k)
            label(img, "UNA BALSA", SR + 30, yw - 30, a, 44, YELLOW, anchor="l", box=(18, 18, 20))
            b = ease_out(prog(t, t0 + 1.4, 0.5))
            label(img, "LA ESCALERA ACABA AQUÍ", SL - 30, LAD, b, 40, WHITE, anchor="r", box=(18, 18, 20))
        tag = "RECREACIÓN"
    _tag(img, tag)
    return img


# ------------------------------------------------------------------ the naphtha lamp in the engine house

def lamp(t, dur, t0=0.3, boom_t=None):
    """Inside the engine house: the naphtha tank, the new gas lamp, the vapour that creeps along the floor and the candle
    about 20 ft away. boom_t: time of the explosion (default near the end)."""
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (34, 28, 24), (18, 14, 12))
    for x in range(0, W, 64):
        cv2.line(img, (x, 0), (x, 860), (44, 34, 26), 3)
    FY = 860
    cv2.rectangle(img, (0, FY), (W, H), (60, 44, 30), -1)
    cv2.rectangle(img, (200, 560), (470, FY), (96, 100, 96), -1)
    cv2.ellipse(img, (335, 560), (135, 30), 0, 0, 360, (120, 124, 120), -1, cv2.LINE_AA)
    label(img, "NAFTA", 335, 700, 1.0, 56, (30, 30, 30))
    aa_poly(img, [[470, 600], [900, 600], [900, 330]], (130, 130, 130), 6)
    cv2.circle(img, (900, 330), 26, (150, 150, 150), -1, cv2.LINE_AA)
    _glow(img, 900, 300, 120, (255, 210, 120), 0.8)
    _flames(img, 884, 916, 312, 46, t, seed=5, a=1.0, n=3)
    CX = 1500
    cv2.rectangle(img, (CX - 14, FY - 140), (CX + 14, FY - 40), (220, 210, 190), -1)
    cv2.rectangle(img, (CX - 60, FY - 40), (CX + 60, FY), WOOD, -1)
    _flames(img, CX - 8, CX + 8, FY - 140, 34, t, seed=6, a=1.0, n=2)
    _glow(img, CX, FY - 160, 90, (255, 200, 110), 0.7)
    bt = boom_t if boom_t is not None else dur - 1.2
    k = ease_io(prog(t, t0 + 0.4, max(0.5, bt - t0 - 0.4)))
    xg = lerp(470, CX + 20, k)
    if k > 0:
        pts = [[470, FY]] + [[x, FY - 70 - 20 * math.sin(x / 70 + t * 2)] for x in np.linspace(470, xg, 30)] + [[xg, FY]]
        _blend_poly(img, pts, GAS, 0.35)
    la = ease_out(prog(t, t0, 0.4))
    label(img, "DEPÓSITO DE NAFTA", 335, 480, la, 44, YELLOW, box=(18, 18, 20))
    label(img, "LÁMPARA DE GAS, ESTRENADA EL VIERNES", 900, 220, ease_out(prog(t, t0 + 0.4, 0.4)), 42, WHITE, box=(18, 18, 20))
    label(img, "EL VAPOR PESA MÁS QUE EL AIRE", 860, FY - 130, ease_out(prog(t, t0 + 1.2, 0.4)), 44, (170, 230, 160), box=(18, 18, 20))
    lb = ease_out(prog(t, t0 + 2.0, 0.4))
    if lb > 0:
        cv2.line(img, (470, FY + 60), (CX, FY + 60), YELLOW, 4, cv2.LINE_AA)
        label(img, "UNA VELA A UNOS 20 PIES", (470 + CX) / 2, FY + 120, lb, 44, YELLOW, box=(18, 18, 20))
    kb = prog(t, bt, 0.9)
    if kb > 0:
        r = 60 + 1500 * ease_out(kb)
        _glow(img, CX, FY - 120, r, (255, 230, 160), 1.6 * (1 - kb * 0.6))
        ov = img.copy()
        cv2.circle(ov, (CX, FY - 120), int(r * 0.6), (255, 240, 200), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.6 * (1 - kb), img, 1 - 0.6 * (1 - kb), 0, dst=img)
    _tag(img, "RECREACIÓN")
    return img


# ------------------------------------------------------------------ the oval seen from above

def oval(t, dur, t0=0.3):
    img = background("dark_grid", t)
    k = ease_out(prog(t, t0, 0.8))
    cx, cy = W / 2, 520
    ax, ay = 27 * 22, 15 * 22
    cv2.rectangle(img, (int(cx - ax / 2), int(cy - ay / 2)), (int(cx + ax / 2), int(cy + ay / 2)), (70, 70, 74), 2)
    kk = ease_io(prog(t, t0 + 1.2, 1.2))
    col = tuple(int(lerp(c, 6, kk)) for c in (90, 90, 94))
    cv2.ellipse(img, (int(cx), int(cy)), (int(ax / 2 * k), int(ay / 2 * k)), 0, 0, 360, col, -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(cy)), (int(ax / 2 * k), int(ay / 2 * k)), 0, 0, 360, YELLOW, 4, cv2.LINE_AA)
    a = ease_out(prog(t, t0 + 0.6, 0.4))
    cv2.line(img, (int(cx - ax / 2), int(cy + ay / 2 + 50)), (int(cx + ax / 2), int(cy + ay / 2 + 50)), YELLOW, 3)
    label(img, "≈ 27 PIES", cx, cy + ay / 2 + 95, a, 46, YELLOW, box=(18, 18, 20))
    cv2.line(img, (int(cx + ax / 2 + 50), int(cy - ay / 2)), (int(cx + ax / 2 + 50), int(cy + ay / 2)), YELLOW, 3)
    label(img, "≈ 15", cx + ax / 2 + 100, cy, a, 46, YELLOW, box=(18, 18, 20))
    label(img, "MÁS O MENOS LA SALA DE UNA CASA", cx, 170, ease_out(prog(t, t0 + 0.9, 0.4)), 52, WHITE, box=(18, 18, 20))
    label(img, "SOLO QUE HACIA ABAJO NO TENÍA FIN", cx, 940, ease_out(prog(t, t0 + 1.8, 0.4)), 50, YELLOW, box=(18, 18, 20))
    _tag(img)
    return img


# ------------------------------------------------------------------ Mallory on the beam

def beam(t, dur, t0=0.3, fall_t=None, two_labels=True):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (16, 16, 20), (6, 6, 8))
    cv2.rectangle(img, (0, 0), (520, H), ROCK_DK, -1)
    cv2.rectangle(img, (1400, 0), (W, H), ROCK_DK, -1)
    cv2.rectangle(img, (480, 200), (1440, 236), WOOD, -1)
    sw = 6 * math.sin(t * 1.4)
    x = 960 + sw
    # Mallory upside down, feet hooked on the beam
    aa_poly(img, [[x - 12, 236], [x, 300], [x + 12, 236]], (170, 160, 140), 7)
    aa_poly(img, [[x, 300], [x, 380]], (170, 160, 140), 9)
    cv2.circle(img, (int(x), 396), 13, (170, 160, 140), -1, cv2.LINE_AA)
    aa_poly(img, [[x - 16, 380], [x - 4, 430], [x + 4, 430], [x + 16, 380]], (170, 160, 140), 6)
    ft = (t0 + 2.0) if fall_t is None else fall_t
    k = 1 - ease_in(prog(t, ft, 0.6))
    y = 440
    for i in range(3):
        if i == 2 or (i == 1 and k < 0.5):
            pass
        alive = i == 0 or k > 0.3
        if not alive:
            continue
        xx = x + 8 * math.sin(t * 1.6 + i)
        cv2.circle(img, (int(xx), int(y + 14)), 13, (170, 160, 140), -1, cv2.LINE_AA)
        aa_poly(img, [[xx - 4, y], [xx, y + 28], [xx + 4, y]], (170, 160, 140), 6)
        aa_poly(img, [[xx, y + 28], [xx, y + 100]], (170, 160, 140), 9)
        aa_poly(img, [[xx, y + 100], [xx - 10, y + 150]], (170, 160, 140), 7)
        aa_poly(img, [[xx, y + 100], [xx + 10, y + 150]], (170, 160, 140), 7)
        y += 160
    _glow(img, 960, 300, 380, (120, 110, 90), 0.25)
    label(img, "A UNOS 100 PIES DEL FONDO", 960, 120, ease_out(prog(t, t0, 0.4)), 50, YELLOW, box=(18, 18, 20))
    label(img, "MALLORY, COLGADO DE LOS PIES", 1424, 330, ease_out(prog(t, t0 + 0.6, 0.4)), 38, WHITE, anchor="l", box=(18, 18, 20))
    if fall_t is not None or two_labels:
        label(img, "DOS CAYERON. ÉL AGUANTÓ", 1424, 760, ease_out(prog(t, ft + 0.4, 0.4)), 40, WHITE, anchor="l", box=(18, 18, 20))
    _tag(img, "RECREACIÓN")
    return img


# ------------------------------------------------------------------ the granite stone (2013)

def stone(t, dur, mode="unknown", t0=0.3, hl_t=None):
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, H, (120, 138, 150), (60, 70, 72))
    cv2.rectangle(img, (0, 820), (W, H), (52, 70, 46), -1)
    rng = np.random.default_rng(3)
    for i in range(26):
        x = rng.uniform(560, 1360)
        y = rng.uniform(800, 900)
        r = rng.uniform(26, 60)
        cv2.ellipse(img, (int(x), int(y)), (int(r), int(r * 0.6)), rng.uniform(0, 180), 0, 360, tuple(int(c) for c in rng.uniform(70, 120, 3)), -1,
                    cv2.LINE_AA)
    x0, x1, y0, y1 = 700, 1220, 260, 840
    fill_poly(img, [[x0, y1], [x0, y0 + 40], [x0 + 40, y0], [x1 - 40, y0], [x1, y0 + 40], [x1, y1]], STONE)
    for i in range(400):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        c = int(rng.uniform(100, 160))
        cv2.circle(img, (int(x), int(y)), 1, (c, c, c), -1)
    ENG = (70, 70, 68)
    label(img, "1867", (x0 + x1) / 2, y0 + 60, 1.0, 54, ENG)
    for i in range(13):
        y = y0 + 130 + i * 40
        w = rng.uniform(170, 280)
        cv2.line(img, (int((x0 + x1) / 2 - w / 2), int(y)), (int((x0 + x1) / 2 + w / 2), int(y)), (96, 96, 94), 8)
    yk = y0 + 130 + 12 * 40
    a = ease_out(prog(t, (t0 + 0.8) if hl_t is None else hl_t, 0.4))
    if mode == "unknown":
        cv2.rectangle(img, (x0 + 60, int(yk - 22)), (x1 - 60, int(yk + 22)), STONE, -1)
        label(img, "ANTES DESCONOCIDO", (x0 + x1) / 2, yk, a, 40, (40, 40, 38))
        label(img, "13 NOMBRES, CASI TODOS IRLANDESES", W / 2, 150, ease_out(prog(t, t0, 0.4)), 52, WHITE, box=(18, 18, 20))
    else:
        cv2.rectangle(img, (x0 + 60, int(yk - 22)), (x1 - 60, int(yk + 22)), STONE, -1)
        k = ease_io(prog(t, t0 + 0.6, 0.8))
        label(img, "JOSEPH MESSIER", (x0 + x1) / 2, yk, k, 44, (30, 30, 28))
        label(img, "EL VISITANTE YA TIENE NOMBRE", W / 2, 150, ease_out(prog(t, t0, 0.4)), 52, YELLOW, box=(18, 18, 20))
    label(img, "OCTUBRE DE 2013", W / 2, 960, ease_out(prog(t, t0 + 0.3, 0.4)), 44, WHITE, box=(18, 18, 20))
    _tag(img, "RECREACIÓN · NOMBRES SIN REPRODUCIR")
    return img


# ------------------------------------------------------------------ newspaper card (translated paraphrase)

def paper(t, dur, head="PERIÓDICO DE SPRINGFIELD", date="1868", lines=(), t0=0.3, src="TRADUCCIÓN"):
    img = background("dark_grid", t)
    pw, ph = 1180, 700
    x0, y0 = (W - pw) // 2, 150
    k = ease_out(prog(t, t0, 0.5))
    yy = int(y0 + (1 - k) * 80)
    cv2.rectangle(img, (x0 + 14, yy + 14), (x0 + pw + 14, yy + ph + 14), (10, 10, 12), -1)
    cv2.rectangle(img, (x0, yy), (x0 + pw, yy + ph), (222, 214, 192), -1)
    INK = (34, 30, 26)
    label(img, head, W / 2, yy + 80, k, 60, INK, fname="serif")
    label(img, date, W / 2, yy + 140, k, 34, INK)
    cv2.line(img, (x0 + 50, yy + 175), (x0 + pw - 50, yy + 175), INK, 3)
    for i, ln in enumerate(lines):
        a = ease_out(prog(t, t0 + 0.5 + 0.5 * i, 0.4))
        label(img, ln, W / 2, yy + 270 + i * 90, a, 62 if i == 0 else 50, INK, fname="serif")
    rng = np.random.default_rng(2)
    for i in range(9):
        y = yy + ph - 220 + i * 22
        if y > yy + 270 + len(lines) * 90:
            cv2.line(img, (x0 + 60, int(y)), (x0 + pw - 60 - int(rng.uniform(0, 300)), int(y)), (150, 144, 128), 6)
    label(img, src, W / 2, yy + ph + 60, k, 30, GREY)
    return img

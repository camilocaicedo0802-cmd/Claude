"""Zilwaukee Bridge: diagrams drawn in code for this episode (all schematic, labelled ESQUEMA or RECREACIÓN).

The high bridge in elevation over the Saginaw River (125 ft, a freighter underneath, a twelve-storey building); the old
bascule bridge of 1960 (the leaves rising, the barriers and the queue, the leaves stuck open and the German freighter,
the limestone ship of 1967); the balanced-cantilever construction with the gantry crane and the 160-ton segments; the
night of 28 August 1982 at pier 11 (the temporary blocks bursting, the 300-ft span tilting, the pier pushed 8 in and
the broken footing); the receipt of the extra weight (25 %, five small mistakes) and the cables (30 -> 24); the money;
the frozen ground and the new footing; the steel inside the concrete (tendons, rust, no salt, the drill of 2008, the
jacks); who checked whom; the twin bridges seen from above.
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
ICE = (170, 214, 240)
CONC = (150, 150, 146)
CONC_DK = (104, 104, 102)
CONC_HI = (190, 190, 184)
LAND = (52, 64, 46)
LAND_DK = (38, 46, 34)
SOIL = (92, 76, 58)
SOIL_DK = (66, 54, 42)
ROCK = (80, 78, 76)
WATER = (30, 54, 72)
WATER_HI = (66, 104, 128)
STEEL = (70, 72, 78)
INK = (34, 30, 26)
PAPER = (226, 220, 202)

GY = 840          # ground level in the elevations
RIV0, RIV1 = 700, 1220   # river banks
WY = 856          # water surface


def _box(img, x0, y0, x1, y1, col, a=1.0):
    if a <= 0.01:
        return
    if a >= 0.99:
        cv2.rectangle(img, (int(x0), int(y0)), (int(x1), int(y1)), col, -1)
        return
    ov = img.copy()
    cv2.rectangle(ov, (int(x0), int(y0)), (int(x1), int(y1)), col, -1)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _scene(img, night=False, t=0.0, river=True):
    if night:
        _vgrad(img, 0, GY, (6, 8, 16), (24, 30, 46))
    else:
        _vgrad(img, 0, GY, (54, 78, 108), (150, 168, 184))
    _vgrad(img, GY, H, LAND if not night else (24, 30, 24), LAND_DK if not night else (14, 18, 14))
    if river:
        _vgrad(img, WY - 6, H, WATER if not night else (12, 20, 30), (16, 30, 42) if not night else (6, 10, 16))
        fill_poly(img, [[RIV0 - 40, GY], [RIV0, WY - 6], [RIV0, H], [RIV0 - 40, H]], LAND if not night else (24, 30, 24))
        fill_poly(img, [[RIV1 + 40, GY], [RIV1, WY - 6], [RIV1, H], [RIV1 + 40, H]], LAND if not night else (24, 30, 24))
        img[WY - 6:, :RIV0 - 40] = img[WY - 6:, :RIV0 - 40]
        _vgrad_cols(img, 0, RIV0 - 40, GY, H, LAND if not night else (24, 30, 24), LAND_DK if not night else (14, 18, 14))
        _vgrad_cols(img, RIV1 + 40, W, GY, H, LAND if not night else (24, 30, 24), LAND_DK if not night else (14, 18, 14))
        for i in range(7):
            yy = WY + 14 + i * 26
            ph = (t * 40 + i * 57) % 120
            for x in range(RIV0 + int(ph) - 120, RIV1, 120):
                if RIV0 + 10 < x < RIV1 - 60:
                    cv2.line(img, (x, yy), (x + 44, yy), WATER_HI if not night else (30, 50, 66), 2, cv2.LINE_AA)


def _vgrad_cols(img, x0, x1, y0, y1, c0, c1):
    x0, x1, y0, y1 = int(max(0, x0)), int(min(W, x1)), int(max(0, y0)), int(min(H, y1))
    if x1 <= x0 or y1 <= y0:
        return
    k = np.linspace(0, 1, y1 - y0)[:, None]
    row = (np.array(c0, np.float32) * (1 - k) + np.array(c1, np.float32) * k).astype(np.uint8)
    img[y0:y1, x0:x1] = row[:, None, :]


def _laker(img, x, y, s=1.0, a=1.0, facing=-1):
    """Great Lakes freighter in profile; x = bow, y = waterline; facing -1 = sailing left."""
    if a <= 0.01:
        return
    ov = img.copy()
    L = 620 * s
    h = 58 * s
    d = facing
    bow, stern = x, x - d * L
    xa, xb = min(bow, stern), max(bow, stern)
    hull = [[xa + 18 * s, y + 18 * s], [xb - 18 * s, y + 18 * s], [xb, y - h], [xa, y - h]]
    fill_poly(ov, hull, (120, 36, 30))
    fill_poly(ov, [[xa + 4 * s, y - h * 0.45], [xb - 4 * s, y - h * 0.45], [xb, y - h], [xa, y - h]], (30, 30, 34))
    ph = bow + d * (-40 * s) if d < 0 else bow - 40 * s
    px0, px1 = (bow + 20 * s, bow + 110 * s) if d < 0 else (bow - 110 * s, bow - 20 * s)
    cv2.rectangle(ov, (int(px0), int(y - h - 60 * s)), (int(px1), int(y - h)), (226, 226, 222), -1)
    cv2.rectangle(ov, (int(px0 + 8 * s), int(y - h - 52 * s)), (int(px1 - 8 * s), int(y - h - 40 * s)), (40, 50, 60), -1)
    sx0, sx1 = (stern - 130 * s, stern - 20 * s) if d < 0 else (stern + 20 * s, stern + 130 * s)
    cv2.rectangle(ov, (int(sx0), int(y - h - 44 * s)), (int(sx1), int(y - h)), (226, 226, 222), -1)
    stx = (sx0 + sx1) / 2
    cv2.rectangle(ov, (int(stx - 12 * s), int(y - h - 84 * s)), (int(stx + 12 * s), int(y - h - 44 * s)), (40, 40, 44), -1)
    for i in range(12):
        hx = lerp(px1 + 20 * s if d < 0 else sx1 + 20 * s, sx0 - 20 * s if d < 0 else px0 - 20 * s, i / 11)
        cv2.line(ov, (int(hx), int(y - h + 4)), (int(hx), int(y - h + 10 * s)), (60, 60, 64), 2)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)
    _ = ph


def _laker_front(img, cx, wy, s=1.0, a=1.0):
    """Great Lakes freighter seen bow-on (sailing along the river, towards the viewer): cx = centre, wy = waterline."""
    if a <= 0.01:
        return
    ov = img.copy()
    hw, hh = 78 * s, 70 * s
    fill_poly(ov, [[cx - hw * 0.8, wy + 6 * s], [cx + hw * 0.8, wy + 6 * s], [cx + hw, wy - hh], [cx - hw, wy - hh]], (120, 36, 30))
    fill_poly(ov, [[cx - hw * 0.9, wy - hh * 0.45], [cx + hw * 0.9, wy - hh * 0.45], [cx + hw, wy - hh], [cx - hw, wy - hh]], (30, 30, 34))
    cv2.line(ov, (int(cx), int(wy - hh)), (int(cx), int(wy)), (20, 20, 22), max(1, int(3 * s)), cv2.LINE_AA)
    cv2.rectangle(ov, (int(cx - hw * 0.85), int(wy - hh - 70 * s)), (int(cx + hw * 0.85), int(wy - hh)), (226, 226, 222), -1)
    cv2.rectangle(ov, (int(cx - hw * 0.75), int(wy - hh - 60 * s)), (int(cx + hw * 0.75), int(wy - hh - 44 * s)), (40, 50, 60), -1)
    cv2.rectangle(ov, (int(cx - 6 * s), int(wy - hh - 120 * s)), (int(cx + 6 * s), int(wy - hh - 70 * s)), (60, 60, 64), -1)
    cv2.rectangle(ov, (int(cx + hw * 0.3), int(wy - hh - 96 * s)), (int(cx + hw * 0.55), int(wy - hh - 70 * s)), (40, 40, 44), -1)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def _car(img, x, y, s=1.0, col=(150, 40, 36), a=1.0, lights=False, facing=1):
    """Small car in profile standing on y (wheels), x = centre."""
    if a <= 0.01:
        return
    w, h = 64 * s, 18 * s
    cv2.rectangle(img, (int(x - w / 2), int(y - h - 8 * s)), (int(x + w / 2), int(y - 8 * s)), col, -1, cv2.LINE_AA)
    fill_poly(img, [[x - w * 0.28, y - h - 8 * s], [x - w * 0.18, y - h - 22 * s], [x + w * 0.2, y - h - 22 * s], [x + w * 0.32, y - h - 8 * s]], col)
    fill_poly(img, [[x - w * 0.2, y - h - 9 * s], [x - w * 0.13, y - h - 19 * s], [x + w * 0.16, y - h - 19 * s], [x + w * 0.24, y - h - 9 * s]],
              (120, 150, 170))
    for dx in (-w * 0.3, w * 0.3):
        cv2.circle(img, (int(x + dx), int(y - 7 * s)), int(8 * s), (20, 20, 22), -1, cv2.LINE_AA)
    if lights:
        _glow(img, x - facing * w / 2, y - h, 30 * s, (255, 60, 50), 0.6)


# ------------------------------------------------------------------ the high bridge in elevation

def _deck_y(x, top=330, low=760, span=960):
    k = min(1.0, abs(x - 960) / span)
    return top + (low - top) * k ** 1.7


def _high_bridge(img, a=1.0, night=False, piers=True, top=330, x0=0, x1=W):
    if a <= 0.01:
        return
    ov = img.copy()
    xs = np.arange(x0, x1 + 1, 8)
    up = [[x, _deck_y(x, top) - 14] for x in xs]
    dn = [[x, _deck_y(x, top) + 24] for x in xs[::-1]]
    if piers:
        for px in range(RIV0 - 20 - 300 * 2, RIV1 + 20 + 300 * 3, 150):
            if abs(px - 960) < 200:
                continue
            yb = WY if RIV0 < px < RIV1 else GY
            ytop = _deck_y(px, top) + 20
            if yb - ytop > 10:
                cv2.rectangle(ov, (int(px - 14), int(ytop)), (int(px + 14), int(yb)), CONC_DK if not night else (60, 60, 62), -1)
        for px in (RIV0 + 60, RIV1 - 60):
            ytop = _deck_y(px, top) + 20
            cv2.rectangle(ov, (int(px - 22), int(ytop)), (int(px + 22), int(WY)), CONC_DK if not night else (60, 60, 62), -1)
    fill_poly(ov, up + dn, CONC if not night else (92, 92, 94))
    aa_poly(ov, up, CONC_HI if not night else (130, 130, 132), 3)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)


def profile(t, dur, mode="height", t0=0.0):
    """modes: height (125 ft, a freighter passes under), twelve (twelve-storey building), north (the bridge as the gate
    to the North: cars rolling over it), compare (old low bridge vs new high one)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    night = False
    _scene(img, night, t)
    if mode == "compare":
        k = ease_io(prog(tt, 0.3, 1.2))
        _bascule_draw(img, 0.0, a=1.0 - 0.35 * k, queue=0, y_deck=790)
        label(img, "1960: PUENTE LEVADIZO", 400, 960, 1.0, 46, WHITE, box=(18, 18, 20))
        _high_bridge(img, k)
        label(img, "1987: PUENTE ALTO", 960, 220, k, 64, YELLOW, box=(18, 18, 20))
        _tag(img)
        return img
    bx = lerp(1900 + 620, -200, ease_io(prog(tt, 0.6, max(dur - 1.0, 3.0)))) if mode in ("height",) else 1500
    if mode == "height":
        kk = ease_in(prog(tt, 0.4, max(dur - 0.6, 3.0)))
        _laker_front(img, 960, WY + 10 + 30 * kk, lerp(0.7, 1.9, kk))
    _high_bridge(img, ease_out(prog(tt, 0.0, 0.6)))
    if mode == "height":
        k = ease_out(prog(tt, 0.8, 0.8))
        top = _deck_y(960) + 24
        yy = lerp(WY, top, k)
        cv2.line(img, (960, WY), (960, int(yy)), YELLOW, 5, cv2.LINE_AA)
        if k > 0.95:
            _arrow(img, 960, WY - 20, 960, top + 2, YELLOW, 5, 22)
            _arrow(img, 960, top + 20, 960, WY - 2, YELLOW, 5, 22)
        label(img, "125 PIES", 1120, (WY + top) / 2 - 40, k, 92, YELLOW, box=(18, 18, 20))
        label(img, "38 METROS", 1120, (WY + top) / 2 + 50, k, 44, WHITE)
        label(img, "RÍO SAGINAW", 960, 1010, ease_out(prog(tt, 0.4, 0.6)), 44, BLUE_)
    elif mode == "twelve":
        k = ease_out(prog(tt, 0.5, 1.0))
        bx0, bx1, top = 330, 520, _deck_y(960) + 24
        floors = 12
        hh = GY - top
        n = int(floors * k + 0.999)
        for i in range(n):
            y1 = GY - i * hh / floors
            y0 = y1 - hh / floors + 4
            cv2.rectangle(img, (bx0, int(y0)), (bx1, int(y1)), (86, 92, 104), -1)
            for j in range(4):
                xw = bx0 + 18 + j * 44
                cv2.rectangle(img, (xw, int(y0 + 8)), (xw + 24, int(y1 - 8)), (200, 190, 120), -1)
        cv2.line(img, (bx1 + 10, int(top)), (1600, int(top)), YELLOW, 2, cv2.LINE_AA)
        label(img, "UN EDIFICIO DE 12 PISOS", (bx0 + bx1) / 2, top - 60, k, 52, YELLOW, box=(18, 18, 20))
        _high_bridge(img, 1.0)
    elif mode == "north":
        for i in range(6):
            ph = ((tt * 0.11 + i / 6) % 1.0)
            x = lerp(-80, 2000, ph)
            _car(img, x, _deck_y(x) - 12, 0.8, [(150, 40, 36), (40, 80, 150), (200, 200, 200), (60, 60, 64), (170, 140, 60), (40, 110, 70)][i])
        _high_bridge(img, 1.0, piers=True)
        label(img, "HACIA EL NORTE", 1500, 160, ease_out(prog(tt, 0.4, 0.6)), 72, YELLOW, box=(18, 18, 20))
        _arrow(img, 1260, 250, 1760, 250, YELLOW, 6, 26)
    _tag(img)
    return img


# ------------------------------------------------------------------ the bascule bridge (1960)

PIV0, PIV1 = RIV0 + 30, RIV1 - 30      # leaf hinges


def _bascule_draw(img, ang, a=1.0, queue=0, y_deck=760, barrier=0.0, cars_t=0.0, lights=False, ship=None):
    """ang: leaf angle 0..1 (1 = fully open, ~78 deg). queue: number of cars waiting on the left approach."""
    if a <= 0.01:
        return
    ov = img.copy()
    yd = y_deck
    fill_poly(ov, [[0, yd], [PIV0, yd], [PIV0, WY], [PIV0 - 120, GY], [0, GY]], CONC_DK)
    fill_poly(ov, [[W, yd], [PIV1, yd], [PIV1, WY], [PIV1 + 120, GY], [W, GY]], CONC_DK)
    cv2.rectangle(ov, (0, yd - 10), (PIV0, yd + 14), CONC, -1)
    cv2.rectangle(ov, (PIV1, yd - 10), (W, yd + 14), CONC, -1)
    for px in (PIV0 - 40, PIV1 + 40):
        cv2.rectangle(ov, (px - 50, yd - 120), (px + 50, yd - 10), (110, 104, 96), -1)
        cv2.rectangle(ov, (px - 38, yd - 104), (px + 38, yd - 70), (60, 80, 96) if not lights else (220, 200, 120), -1)
    th = math.radians(80) * ang
    Lf = (PIV1 - PIV0) / 2 + 4
    for sgn, px in ((1, PIV0), (-1, PIV1)):
        ex = px + sgn * Lf * math.cos(th)
        ey = yd - Lf * math.sin(th)
        nx, ny = -math.sin(th) * sgn, -math.cos(th)
        poly = [[px, yd - 10], [ex, ey - 10 * math.cos(th)], [ex + 22 * math.sin(th) * sgn, ey + 22 * math.cos(th) - 10 * math.cos(th) + 10],
                [px, yd + 14]]
        fill_poly(ov, poly, (120, 120, 118))
        aa_poly(ov, [[px, yd - 10], [ex, ey - 10 * math.cos(th)]], CONC_HI, 3)
        for i in range(1, 8):
            kx = i / 8
            cx, cy = lerp(px, ex, kx), lerp(yd - 10, ey - 10 * math.cos(th), kx)
            cv2.line(ov, (int(cx), int(cy)), (int(cx - nx * 14), int(cy - ny * 14 + 14)), (90, 90, 90), 2, cv2.LINE_AA)
    cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)
    if barrier > 0.01:
        for bxp, d in ((PIV0 - 110, -1), (PIV1 + 110, 1)):
            ang_b = math.radians(90 * (1 - barrier))
            L = 160
            ex, ey = bxp + d * L * math.cos(ang_b), yd - 40 - L * math.sin(ang_b)
            cv2.line(img, (bxp, yd - 40), (int(ex), int(ey)), (240, 240, 240), 8, cv2.LINE_AA)
            for i in range(4):
                k = (i + 0.5) / 4
                cv2.line(img, (int(lerp(bxp, ex, k - 0.06)), int(lerp(yd - 40, ey, k - 0.06))),
                         (int(lerp(bxp, ex, k + 0.06)), int(lerp(yd - 40, ey, k + 0.06))), RED_, 8, cv2.LINE_AA)
            cv2.rectangle(img, (bxp - 8, yd - 50), (bxp + 8, yd - 10), (60, 60, 64), -1)
            on = int(cars_t * 2) % 2 == 0
            _glow(img, bxp, yd - 70, 36, (255, 40, 30), 0.9 if on else 0.2)
            cv2.circle(img, (bxp, yd - 70), 9, (255, 80, 60) if on else (90, 30, 30), -1, cv2.LINE_AA)
    for i in range(int(queue)):
        x = PIV0 - 260 - i * 92
        if x < -60:
            break
        _car(img, x, yd - 10, 1.0, [(150, 40, 36), (40, 80, 150), (200, 200, 200), (60, 60, 64), (170, 140, 60), (40, 110, 70)][i % 6],
             lights=lights)


def bascule(t, dur, mode="open", t0=0.0):
    """modes: open (the leaves rise, a freighter passes, the barriers come down), queue (the line of cars grows),
    stuck (1960: the leaves stuck up and the German freighter hits the bridge), lime (1967: a ship with limestone hits the
    south span), last (1988: the barriers come down for the last time)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    night = mode == "queue_night"
    _scene(img, night, t)
    if mode in ("open", "queue", "queue_night"):
        ang = ease_io(prog(tt, 0.9, 2.0)) if mode == "open" else ease_io(prog(tt, 0.2, 1.4))
        barrier = ease_out(prog(tt, 0.2, 0.6))
        q = min(14, 1 + (tt - 0.4) * (2.2 if mode == "open" else 3.4)) if tt > 0.4 else 0
        if mode == "open":
            kk = ease_in(prog(tt, 2.4, max(dur - 2.6, 2.5)))
            _laker_front(img, 960, WY + 8 + 30 * kk, lerp(0.6, 1.5, kk))
        _bascule_draw(img, ang, queue=q, barrier=barrier, cars_t=tt, lights=night)
        if mode == "open":
            label(img, "LEVADIZO DE ZILWAUKEE · 1960", 960, 120, ease_out(prog(tt, 0.2, 0.6)), 58, WHITE, box=(18, 18, 20))
            label(img, "EL ÚNICO DE TODA LA I-75", 960, 200, ease_out(prog(tt, 1.6, 0.6)), 50, YELLOW)
        else:
            label(img, "LA AUTOPISTA, PARADA", 480, 300, ease_out(prog(tt, 0.6, 0.6)), 64, RED_, box=(18, 18, 20))
        _tag(img, "RECREACIÓN")
        return img
    if mode == "stuck":
        hit = 2.6
        shake = (math.sin(tt * 70) * 14 * (1 - prog(tt, hit, 0.8))) if tt > hit else 0.0
        kk = ease_in(prog(tt, 0.3, hit - 0.3))
        _bascule_draw(img, 0.92, barrier=0.0)
        _laker_front(img, lerp(1060, 1180, kk) + shake, WY + 8 + 40 * kk, lerp(0.5, 1.7, kk))
        label(img, "1960 · SIN ESTRENAR, ATORADO ABIERTO", 960, 120, ease_out(prog(tt, 0.2, 0.6)), 56, WHITE, box=(18, 18, 20))
        label(img, "CARGUERO ALEMÁN · 4300 T DE CHATARRA", 1360, 560, ease_out(prog(tt, 0.9, 0.6)), 46, YELLOW, box=(18, 18, 20))
        if tt > hit:
            k = 1 - prog(tt, hit, 0.5)
            _glow(img, PIV1 + 40, WY - 80, 260, (255, 230, 180), 0.9 * k)
            label(img, "¡CHOQUE!", PIV1 - 120, 330, ease_out(prog(tt, hit, 0.3)), 110, RED_, box=(18, 18, 20))
        _tag(img, "RECREACIÓN")
        return img
    if mode == "lime":
        hit = 2.8
        shake = (math.sin(tt * 70) * 14 * (1 - prog(tt, hit, 0.8))) if tt > hit else 0.0
        kk = ease_in(prog(tt, 0.2, hit - 0.2))
        _bascule_draw(img, 0.92, barrier=1.0, cars_t=tt)
        _laker_front(img, lerp(900, 740, kk) + shake, WY + 8 + 40 * kk, lerp(0.5, 1.7, kk))
        label(img, "1967 · UN BARCO CON PIEDRA CALIZA", 960, 120, ease_out(prog(tt, 0.2, 0.6)), 56, WHITE, box=(18, 18, 20))
        label(img, "NO RESPONDE AL TIMÓN", 520, 560, ease_out(prog(tt, 1.0, 0.5)), 50, YELLOW, box=(18, 18, 20))
        if tt > hit:
            k = 1 - prog(tt, hit, 0.5)
            _glow(img, PIV0 - 20, WY - 60, 240, (255, 230, 180), 0.9 * k)
            label(img, "GOLPEA EL TRAMO SUR", 700, 330, ease_out(prog(tt, hit, 0.3)), 76, RED_, box=(18, 18, 20))
        _tag(img, "RECREACIÓN")
        return img
    if mode == "last":
        barrier = ease_io(prog(tt, 0.5, 1.5))
        _bascule_draw(img, 0.0, barrier=barrier, cars_t=tt * 0.5)
        label(img, "SEPTIEMBRE DE 1988", 960, 130, ease_out(prog(tt, 0.2, 0.6)), 60, WHITE, box=(18, 18, 20))
        label(img, "LAS BARRERAS BAJAN POR ÚLTIMA VEZ", 960, 220, ease_out(prog(tt, 1.6, 0.6)), 56, YELLOW)
        g = prog(tt, dur - 1.6, 1.4)
        if g > 0:
            img[:] = (img.astype(np.float32) * (1 - 0.8 * g)).astype(np.uint8)
        _tag(img, "RECREACIÓN")
        return img
    return img


# ------------------------------------------------------------------ balanced cantilever construction

SEG_W, SEG_D = 76, 64
PIER_X, PIER_TOP = 960, 560


def _segments(img, n, a=1.0, rot=0.0, night=False, piv=(PIER_X, PIER_TOP), hl=None, x_off=0.0, y_off=0.0, show_pier=True,
              pier_dx=0.0, crack=0.0):
    """Hammerhead + n pairs of segments on a pier; rot (rad) tilts the cantilever about the pier top (positive = right side up)."""
    col = CONC if not night else (110, 110, 112)
    dk = CONC_DK if not night else (70, 70, 72)
    px, py = piv[0] + x_off, piv[1] + y_off
    if show_pier:
        cv2.rectangle(img, (int(PIER_X - 40 + pier_dx), int(py + SEG_D)), (int(PIER_X + 40 + pier_dx), GY + 6), dk, -1)
        fill_poly(img, [[PIER_X - 140 + pier_dx, GY + 6], [PIER_X + 140 + pier_dx, GY + 6], [PIER_X + 160, GY + 70], [PIER_X - 160, GY + 70]],
                  (96, 92, 86))
        if crack > 0.01:
            pts = [[PIER_X - 150, GY + 40], [PIER_X - 80, GY + 22], [PIER_X - 30, GY + 58], [PIER_X + 40, GY + 18], [PIER_X + 100, GY + 52],
                   [PIER_X + 150, GY + 30]]
            aa_poly(img, partial_line(pts, crack), (20, 20, 20), 5)

    def rp(x, y):
        dx, dy = x - px, y - py
        c, s = math.cos(-rot), math.sin(-rot)
        return [px + dx * c - dy * s, py + dx * s + dy * c]

    def seg(i, side):
        x0 = px - SEG_W / 2 + (side * (i * SEG_W) if side > 0 else -i * SEG_W)
        if side < 0:
            x0 = px - SEG_W / 2 - i * SEG_W
        else:
            x0 = px - SEG_W / 2 + i * SEG_W
        pts = [rp(x0, py), rp(x0 + SEG_W - 3, py), rp(x0 + SEG_W - 3, py + SEG_D), rp(x0, py + SEG_D)]
        return pts

    fill_poly(img, seg(0, 1), dk)
    for i in range(1, int(n) + 1):
        for side in (-1, 1):
            pts = seg(i, side)
            c = col if hl is None or i != hl else YELLOW
            fill_poly(img, pts, c)
            aa_poly(img, pts + [pts[0]], dk, 2)
    frac = n - int(n)
    return rp


def _gantry(img, x, y, a=1.0, load=0.0, hook_x=None, night=False):
    """Gantry crane (truss) running on the deck: x = centre, y = deck top."""
    if a <= 0.01:
        return
    L = 820
    x0, x1 = x - L / 2, x + L / 2
    top = y - 170
    col = (200, 150, 40) if not night else (170, 130, 50)
    for lx in (x0 + 30, x1 - 30, x - 40):
        cv2.line(img, (int(lx), int(y)), (int(lx), int(top)), col, 8, cv2.LINE_AA)
    cv2.line(img, (int(x0), int(top)), (int(x1), int(top)), col, 10, cv2.LINE_AA)
    cv2.line(img, (int(x0), int(top + 46)), (int(x1), int(top + 46)), col, 6, cv2.LINE_AA)
    for i in range(16):
        xa, xb = lerp(x0, x1, i / 16), lerp(x0, x1, (i + 1) / 16)
        cv2.line(img, (int(xa), int(top + (46 if i % 2 else 0))), (int(xb), int(top + (0 if i % 2 else 46))), col, 3, cv2.LINE_AA)
    if hook_x is not None:
        hy = lerp(top + 46, y + 4, load)
        cv2.rectangle(img, (int(hook_x - 24), int(top + 36)), (int(hook_x + 24), int(top + 58)), (60, 60, 64), -1)
        for dx in (-20, 20):
            cv2.line(img, (int(hook_x + dx), int(top + 58)), (int(hook_x + dx), int(hy)), (30, 30, 30), 2, cv2.LINE_AA)


def span(t, dur, mode="build", t0=0.0):
    """modes: build (segments added in pairs, 'one in each hand'), balance (one side heavier: it tilts), gantry (the 1000-ton
    gantry crane lifts a 157-ton segment from a truck), night (the night of 28 August 1982, floodlights), tilt (the 300-ft span
    tilts over pier 11: one end down more than 5 ft, the other up 3.5 ft, exaggerated scale), blocks (close-up of the joint:
    the temporary concrete blocks burst), pier (the morning after: the pier pushed about 8 in, the footing broken), winter
    (a whole winter tilted under snow), ruler (a giant ruler on a finger)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    night = mode in ("night", "tilt", "blocks")
    _scene(img, night, t, river=False)
    if mode == "build":
        n = 1 + 5 * ease_io(prog(tt, 0.4, max(dur - 1.4, 2.0)))
        _segments(img, int(n))
        k = n - int(n)
        if int(n) < 6:
            i = int(n) + 1
            side = 1 if k < 0.5 else -1
            kk = (k * 2) % 1.0
            for sd in (-1, 1):
                if sd == -1 and k < 0.5:
                    continue
                x0 = PIER_X - SEG_W / 2 + sd * i * SEG_W
                y = lerp(PIER_TOP + 260, PIER_TOP, ease_out(kk if sd == side else 1.0))
                cv2.rectangle(img, (int(x0), int(y)), (int(x0 + SEG_W - 3), int(y + SEG_D)), YELLOW, -1)
        label(img, "UNA PIEZA A CADA LADO", 960, 200, ease_out(prog(tt, 0.3, 0.6)), 72, WHITE, box=(18, 18, 20))
        label(img, "≈160 TONELADAS CADA UNA", 960, 290, ease_out(prog(tt, 1.0, 0.6)), 50, YELLOW)
        _tag(img)
        return img
    if mode == "balance":
        rot = math.radians(4.0) * math.sin(min(tt, dur) * 1.6) * ease_io(prog(tt, 1.2, 0.8))
        _segments(img, 5, rot=rot)
        hx = PIER_X + 5 * SEG_W + 20
        y = PIER_TOP - 40
        _man(img, 960, PIER_TOP, 1.4, (16, 16, 18), arms="down")
        for sd in (-1, 1):
            bx = 960 + sd * 46
            cv2.rectangle(img, (int(bx - 14), int(PIER_TOP - 50 - sd * rot * 300)), (int(bx + 14), int(PIER_TOP - 22 - sd * rot * 300)), BLUE_, -1)
        label(img, "SI UN LADO PESA MÁS QUE EL OTRO…", 960, 200, ease_out(prog(tt, 0.3, 0.6)), 64, WHITE, box=(18, 18, 20))
        label(img, "TODO SE TUERCE", 960, 290, ease_out(prog(tt, 1.4, 0.5)), 76, RED_)
        _ = (hx, y)
        _tag(img)
        return img
    if mode == "gantry":
        _segments(img, 4)
        deck = PIER_TOP
        k = ease_io(prog(tt, 0.6, max(dur - 1.6, 2.0)))
        hook = PIER_X + 5 * SEG_W
        seg_y = lerp(GY - SEG_D - 10, deck, k)
        tx = lerp(1640, hook, ease_io(prog(tt, 0.2, 0.8)))
        cv2.rectangle(img, (int(tx - 120), int(GY - 30)), (int(tx + 120), int(GY - 4)), (60, 60, 66), -1)
        for dx in (-90, -40, 70, 100):
            cv2.circle(img, (int(tx + dx), GY - 4), 14, (20, 20, 22), -1, cv2.LINE_AA)
        if tt > 1.0:
            cv2.rectangle(img, (int(hook - SEG_W / 2), int(seg_y)), (int(hook + SEG_W / 2 - 3), int(seg_y + SEG_D)), YELLOW, -1)
        else:
            cv2.rectangle(img, (int(tx - SEG_W / 2), int(GY - 30 - SEG_D)), (int(tx + SEG_W / 2), int(GY - 30)), YELLOW, -1)
        _gantry(img, PIER_X + 140, deck, hook_x=hook, load=1 - k if tt > 1.0 else 1.0)
        label(img, "GRÚA DE MÁS DE 1000 T", 760, 200, ease_out(prog(tt, 0.3, 0.6)), 60, WHITE, box=(18, 18, 20))
        label(img, "PIEZA DE 157 T", hook + 220, seg_y + 30, ease_out(prog(tt, 1.2, 0.5)), 50, YELLOW, box=(18, 18, 20))
        _tag(img, "RECREACIÓN")
        return img
    if mode in ("night", "tilt"):
        ang = 0.0
        if mode == "tilt":
            ang = math.radians(5.5) * ease_in(prog(tt, 0.6, 1.4))
        sh = (math.sin(tt * 60) * 6 * (1 - prog(tt, 2.0, 1.0))) if mode == "tilt" and tt > 0.6 else 0.0
        _segments(img, 9, rot=-ang, night=True, x_off=sh)
        _gantry(img, PIER_X + 120 + sh, PIER_TOP, night=True, hook_x=PIER_X + 300, load=0.6)
        for lx in (420, 1500):
            _glow(img, lx, PIER_TOP - 230, 380, (255, 236, 180), 0.35)
            cv2.circle(img, (lx, PIER_TOP - 230), 10, (255, 250, 220), -1, cv2.LINE_AA)
        if mode == "night":
            label(img, "SÁBADO 28 DE AGOSTO DE 1982", 960, 130, ease_out(prog(tt, 0.2, 0.6)), 58, WHITE, box=(18, 18, 20))
            label(img, "PASADA LA MEDIANOCHE", 960, 214, ease_out(prog(tt, 0.9, 0.6)), 50, YELLOW)
        else:
            k = ease_out(prog(tt, 1.6, 0.6))
            label(img, "UN TRAMO DE 300 PIES SE INCLINA SOBRE EL PILAR 11", 960, 120, ease_out(prog(tt, 0.3, 0.5)), 52, WHITE, box=(18, 18, 20))
            lx_end = PIER_X - 9.5 * SEG_W
            rx_end = PIER_X + 9.5 * SEG_W
            label(img, "BAJA MÁS DE 5 PIES", lx_end + 120, PIER_TOP + 260, k, 52, RED_, box=(18, 18, 20))
            label(img, "SUBE 3,5 PIES", rx_end - 120, PIER_TOP - 200, k, 52, YELLOW, box=(18, 18, 20))
            label(img, "ESCALA EXAGERADA", 960, 1010, k, 30, GREY)
        _tag(img, "RECREACIÓN")
        return img
    if mode == "blocks":
        img[:] = (14, 16, 22)
        burst = 1.6
        x0, x1 = 640, 1280
        cv2.rectangle(img, (0, 380), (x0 - 30, 640), (100, 100, 102), -1)
        cv2.rectangle(img, (x1 + 30, 380), (W, 640), (100, 100, 102), -1)
        rng = np.random.default_rng(5)
        for i in range(4):
            by0 = 400 + i * 58
            k = prog(tt, burst + i * 0.08, 0.6)
            if k <= 0:
                cv2.rectangle(img, (x0 - 20, by0), (x1 + 20, by0 + 48), (150, 146, 138), -1)
                if tt > burst - 0.9:
                    aa_poly(img, [[x0 + 60 + i * 40, by0], [x0 + 140 + i * 30, by0 + 24], [x0 + 110 + i * 50, by0 + 48]], (40, 40, 40),
                            3)
            else:
                for j in range(14):
                    fx = lerp(x0, x1, rng.uniform()) + (rng.uniform(-1, 1) * 420) * ease_out(k)
                    fy = by0 + 20 + rng.uniform(-1, 1) * 160 * ease_out(k) + 500 * k * k
                    s = rng.uniform(12, 34)
                    cv2.rectangle(img, (int(fx), int(fy)), (int(fx + s), int(fy + s * 0.7)), (150, 146, 138), -1)
        label(img, "BLOQUES PROVISIONALES DE CONCRETO", 960, 200, ease_out(prog(tt, 0.2, 0.5)), 56, WHITE, box=(18, 18, 20))
        label(img, "MANTENÍAN RÍGIDA LA JUNTA", 960, 290, ease_out(prog(tt, 0.7, 0.5)), 46, YELLOW)
        if tt > burst:
            label(img, "¡REVIENTAN!", 960, 860, ease_out(prog(tt, burst, 0.3)), 110, RED_, box=(18, 18, 20))
        _tag(img, "RECREACIÓN")
        return img
    if mode in ("pier", "winter", "ruler"):
        ang = math.radians(5.5)
        if mode == "winter":
            _vgrad(img, 0, GY, (120, 130, 144), (190, 196, 204))
            img[GY:] = (210, 214, 222)
        _segments(img, 9, rot=-ang, pier_dx=12 if mode == "pier" else 0, crack=ease_out(prog(tt, 0.8, 1.0)) if mode == "pier" else 1.0)
        if mode == "winter":
            rng = np.random.default_rng(7)
            for i in range(160):
                x = (rng.uniform(0, W) + tt * rng.uniform(-30, 30)) % W
                y = (rng.uniform(0, H) + tt * rng.uniform(60, 140)) % H
                cv2.circle(img, (int(x), int(y)), int(rng.uniform(2, 5)), (240, 242, 246), -1, cv2.LINE_AA)
            label(img, "UN INVIERNO ENTERO, ASÍ", 960, 160, ease_out(prog(tt, 0.3, 0.6)), 70, (30, 30, 34), box=(230, 230, 236))
        elif mode == "pier":
            k = ease_out(prog(tt, 0.4, 0.6))
            _arrow(img, PIER_X - 120, GY - 120, PIER_X - 40, GY - 120, YELLOW, 6, 22)
            label(img, "EL PILAR SE MOVIÓ ≈8 PULGADAS", 520, GY - 200, k, 52, YELLOW, box=(18, 18, 20))
            label(img, "LA BASE, PARTIDA", 1420, GY + 40, ease_out(prog(tt, 1.3, 0.5)), 56, RED_, box=(18, 18, 20))
            label(img, "APOYOS DE ACERO Y GOMA DESTROZADOS", 960, 150, ease_out(prog(tt, 2.0, 0.5)), 50, WHITE, box=(18, 18, 20))
        else:
            label(img, "UNA REGLA GIGANTE APOYADA EN UN DEDO", 960, 160, ease_out(prog(tt, 0.3, 0.6)), 62, WHITE, box=(18, 18, 20))
        _tag(img, "RECREACIÓN" if mode == "winter" else "ESQUEMA")
        return img
    return img


# ------------------------------------------------------------------ the receipt of the extra weight; the cables

ITEMS = ["MOLDES DE MADERA QUE NADIE DESCONTÓ", "UNA PLATAFORMA QUE NADIE RETIRÓ", "UNA PATA DE LA GRÚA, 4 PIES FUERA DE SITIO",
         "UN ORDEN EQUIVOCADO AL TENSAR LOS CABLES", "UNA SUPOSICIÓN FALSA SOBRE EL PESO DE LA GRÚA"]


def receipt(t, dur, mode="items", t0=0.0):
    """modes: total (approved 100 % -> about 125 % that night), items (the five small mistakes, one by one)."""
    tt = t - t0
    img = background("dark_grid", t)
    pw = 1100
    x0 = (W - pw) // 2
    k = ease_out(prog(tt, 0.0, 0.5))
    y0 = int(70 + (1 - k) * 60)
    ph = 940
    cv2.rectangle(img, (x0 + 14, y0 + 14), (x0 + pw + 14, y0 + ph + 14), (8, 8, 10), -1)
    cv2.rectangle(img, (x0, y0), (x0 + pw, y0 + ph), (236, 232, 220), -1)
    for i in range(0, pw, 28):
        fill_poly(img, [[x0 + i, y0 + ph], [x0 + i + 14, y0 + ph + 14], [x0 + i + 28, y0 + ph]], (236, 232, 220))
    label(img, "PESO SOBRE EL PUENTE · 28-8-1982", W / 2, y0 + 70, k, 40, INK, fname="mono")
    cv2.line(img, (x0 + 50, y0 + 115), (x0 + pw - 50, y0 + 115), INK, 2)
    label(img, "CARGA APROBADA", x0 + 80, y0 + 175, k, 44, INK, anchor="l", fname="mono")
    label(img, "100 %", x0 + pw - 80, y0 + 175, k, 44, INK, anchor="r", fname="mono")
    n = 5 if mode == "items" else 0
    for i in range(n):
        a = ease_out(prog(tt, 0.6 + i * 1.0, 0.4))
        label(img, "+ " + ITEMS[i], x0 + 80, y0 + 260 + i * 92, a, 34, INK, anchor="l", fname="mono")
    yt = y0 + (260 + 5 * 92 + 40 if mode == "items" else 300)
    a = ease_out(prog(tt, 0.6 + n * 1.0 + 0.2, 0.5))
    cv2.line(img, (x0 + 50, yt - 40), (x0 + pw - 50, yt - 40), INK, 2)
    label(img, "ESA NOCHE", x0 + 80, yt + 20, a, 54, INK, anchor="l", fname="mono")
    label(img, "≈125 %", x0 + pw - 80, yt + 20, a, 66, (190, 30, 30), anchor="r", fname="mono")
    if a > 0.5:
        sa = ease_out(prog(tt, 0.6 + n * 1.0 + 0.9, 0.3))
        label(img, "+25 % DE LO APROBADO", W / 2, yt + 140, sa, 70, RED_, box=(250, 240, 236))
    return img


def cables(t, dur, t0=0.0):
    """30 temporary cables at the joint -> 24 after the design change of 1981."""
    tt = t - t0
    img = background("dark_grid", t)
    label(img, "CABLES PROVISIONALES EN ESA JUNTA", 960, 140, ease_out(prog(tt, 0.1, 0.5)), 60, WHITE, box=(18, 18, 20))
    gone = ease_io(prog(tt, 1.4, 1.2))
    for i in range(30):
        r, c = divmod(i, 10)
        x = int(960 - 4.5 * 110 + c * 110)
        y = 360 + r * 170
        out = i >= 24
        a = 1 - gone if out else 1.0
        col = RED_ if out and gone > 0.05 else (210, 210, 214)
        if a > 0.02:
            ov = img.copy()
            cv2.line(ov, (x, y), (x, y + 120), col, 10, cv2.LINE_AA)
            cv2.circle(ov, (x, y), 12, col, -1, cv2.LINE_AA)
            cv2.circle(ov, (x, y + 120), 12, col, -1, cv2.LINE_AA)
            cv2.addWeighted(ov, a, img, 1 - a, 0, dst=img)
    n = int(round(30 - 6 * gone))
    label(img, f"{n}", 960, 930, 1.0, 120, YELLOW if n == 30 else RED_, box=(18, 18, 20))
    label(img, "UN AÑO ANTES: CAMBIO DE DISEÑO", 960, 1030, ease_out(prog(tt, 1.2, 0.5)), 40, GREY)
    return img


# ------------------------------------------------------------------ money

def _bar(img, x, y_base, h, w, col, a=1.0, txt=None, txt2=None, size=60):
    if h > 1:
        _box(img, x - w / 2, y_base - h, x + w / 2, y_base, col, a)
    if txt:
        label(img, txt, x, y_base - h - 50, a, size, WHITE if col != YELLOW else YELLOW, box=(18, 18, 20))
    if txt2:
        label(img, txt2, x, y_base + 50, a, 40, GREY)


def money(t, dur, mode="cost", t0=0.0):
    """modes: cost (81 -> 119 million), final (about 120 million), federal (90 cents of every extra dollar), settle
    (13 million = 5 + 8), trial (by going to court: almost 160 million)."""
    tt = t - t0
    img = background("dark_grid", t)
    base = 900
    sc = 3.6
    if mode in ("cost", "final", "trial"):
        k1 = ease_out(prog(tt, 0.2, 0.8))
        _bar(img, 560, base, 81 * sc * k1, 260, (120, 140, 160), 1.0, "81 M$" if k1 > 0.9 else None, "PREVISTO")
        k2 = ease_out(prog(tt, 1.2, 1.0))
        top = 119 if mode == "cost" else (120 if mode == "final" else 160)
        _bar(img, 1360, base, 81 * sc * k2, 260, (120, 140, 160), 1.0)
        k3 = ease_out(prog(tt, 2.0, 1.0))
        if k3 > 0:
            _box(img, 1360 - 130, base - 81 * sc - (top - 81) * sc * k3, 1360 + 130, base - 81 * sc, RED_ if mode != "trial" else ORANGE)
        if k3 > 0.95:
            label(img, f"{'≈' if mode != 'cost' else ''}{top} M$", 1360, base - top * sc - 50, 1.0, 64, YELLOW, box=(18, 18, 20))
            label(img, f"+{top - 81} M$" if mode != "trial" else "", 1560, base - 81 * sc - (top - 81) * sc / 2, 1.0, 50, RED_)
        sub = {"cost": "DESPUÉS DEL ACCIDENTE", "final": "AL FINAL", "trial": "SI IBAN A JUICIO"}[mode]
        label(img, sub, 1360, base + 50, k2, 40, GREY)
        label(img, "EL COSTE DEL PUENTE (MILLONES DE DÓLARES)", 960, 110, ease_out(prog(tt, 0.0, 0.5)), 50, WHITE)
        return img
    if mode == "federal":
        k = ease_out(prog(tt, 0.3, 0.8))
        cx, cy, r = 760, 560, 300
        cv2.circle(img, (cx, cy), r, (60, 60, 64), -1, cv2.LINE_AA)
        a1 = 360 * 0.9 * ease_io(prog(tt, 0.6, 1.4))
        cv2.ellipse(img, (cx, cy), (r, r), -90, 0, a1, (70, 130, 200), -1, cv2.LINE_AA)
        cv2.ellipse(img, (cx, cy), (r, r), -90, a1, 360 if a1 >= 323 else a1, YELLOW, -1, cv2.LINE_AA)
        if a1 >= 323:
            cv2.ellipse(img, (cx, cy), (r, r), -90, 324, 360, YELLOW, -1, cv2.LINE_AA)
        label(img, "DE CADA DÓLAR DE MÁS", 960, 110, k, 58, WHITE, box=(18, 18, 20))
        label(img, "90 ¢", 1300, 470, ease_out(prog(tt, 1.8, 0.5)), 120, (110, 170, 230))
        label(img, "CONTRIBUYENTES DE TODO EL PAÍS", 1400, 580, ease_out(prog(tt, 1.9, 0.5)), 44, WHITE)
        label(img, "10 ¢  MICHIGAN", 1300, 720, ease_out(prog(tt, 2.4, 0.5)), 56, YELLOW)
        return img
    if mode == "settle":
        k = ease_out(prog(tt, 0.2, 0.6))
        label(img, "JULIO DE 1983 · MICHIGAN ROMPE EL CONTRATO", 960, 110, k, 52, WHITE, box=(18, 18, 20))
        label(img, "13 MILLONES DE DÓLARES", 960, 250, ease_out(prog(tt, 0.6, 0.6)), 96, YELLOW)
        k1 = ease_out(prog(tt, 1.4, 0.8))
        k2 = ease_out(prog(tt, 2.4, 0.8))
        _box(img, 360, 420, 360 + 1200 * 5 / 13 * k1, 560, (110, 140, 170))
        if k2 > 0:
            _box(img, 360 + 1200 * 5 / 13, 420, 360 + 1200 * 5 / 13 + 1200 * 8 / 13 * k2, 560, (200, 150, 60))
        label(img, "≈5 M: RECLAMACIONES", 360 + 1200 * 5 / 26, 640, k1, 46, WHITE)
        label(img, "8 M: MAQUINARIA Y PLANTA DE PIEZAS", 360 + 1200 * 5 / 13 + 1200 * 4 / 13, 640, k2, 46, WHITE)
        label(img, "MICHIGAN, DUEÑO DE UNA FÁBRICA DE BLOQUES", 960, 820, ease_out(prog(tt, 3.6, 0.6)), 58, RED_, box=(18, 18, 20))
        return img
    return img


# ------------------------------------------------------------------ the frozen ground and the new footing

def freeze(t, dur, mode="freeze", t0=0.0):
    """modes: freeze (pipes freeze the wet ground around the pier), footing (a new footing around the broken one, down to rock)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    _vgrad(img, 0, 300, (60, 76, 96), (120, 136, 150))
    _vgrad(img, 300, 880, SOIL, SOIL_DK)
    _vgrad(img, 880, H, ROCK, (56, 54, 52))
    label(img, "ROCA", 1700, 960, 1.0, 44, (170, 170, 168))
    cv2.rectangle(img, (920, 40), (1000, 420), CONC_DK, -1)
    fill_poly(img, [[760, 420], [1160, 420], [1180, 520], [740, 520]], (130, 126, 118))
    aa_poly(img, [[740, 470], [820, 450], [880, 500], [960, 452], [1040, 506], [1120, 458], [1180, 480]], (20, 20, 20), 5)
    label(img, "BASE ROTA", 960, 580, 1.0, 40, WHITE)
    if mode == "freeze":
        k = ease_io(prog(tt, 0.6, max(dur - 1.2, 2.0)))
        ov = img.copy()
        cv2.ellipse(ov, (960, 470), (int(60 + 520 * k), int(30 + 330 * k)), 0, 0, 360, ICE, -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.45, img, 0.55, 0, dst=img)
        for i in range(10):
            x = 600 + i * 80
            if 740 < x < 1180:
                continue
            cv2.line(img, (x, 300), (x, 820), (210, 230, 246), 6, cv2.LINE_AA)
        label(img, "CONGELARON EL SUELO", 960, 140, ease_out(prog(tt, 0.2, 0.6)), 70, WHITE, box=(18, 18, 20))
        label(img, "DURO COMO UNA PIEDRA", 960, 226, ease_out(prog(tt, 1.4, 0.6)), 52, ICE)
        _tag(img)
        return img
    k = ease_out(prog(tt, 0.4, 1.4))
    ov = img.copy()
    fill_poly(ov, [[700, 400], [1220, 400], [1240, 560], [680, 560]], (180, 176, 166))
    for x in range(720, 1220, 70):
        cv2.rectangle(ov, (x - 10, 560), (x + 10, int(lerp(560, 890, k))), (170, 166, 156), -1)
    cv2.addWeighted(ov, 0.85 * k, img, 1 - 0.85 * k, 0, dst=img)
    fill_poly(img, [[760, 420], [1160, 420], [1180, 520], [740, 520]], (130, 126, 118))
    aa_poly(img, [[740, 470], [820, 450], [880, 500], [960, 452], [1040, 506], [1120, 458], [1180, 480]], (20, 20, 20), 5)
    label(img, "UNA BASE NUEVA ALREDEDOR", 960, 140, ease_out(prog(tt, 0.3, 0.6)), 66, WHITE, box=(18, 18, 20))
    label(img, "CLAVADA HASTA LA ROCA", 960, 226, ease_out(prog(tt, 1.4, 0.6)), 52, YELLOW)
    _tag(img)
    return img


# ------------------------------------------------------------------ the steel inside the concrete

def _girder_section(img, cx, cy, s=1.0, a=1.0, ducts_col=None, rust=0.0):
    pts = [[cx - 420 * s, cy - 150 * s], [cx + 420 * s, cy - 150 * s], [cx + 420 * s, cy - 110 * s], [cx + 230 * s, cy - 110 * s],
           [cx + 170 * s, cy + 170 * s], [cx - 170 * s, cy + 170 * s], [cx - 230 * s, cy - 110 * s], [cx - 420 * s, cy - 110 * s]]
    fill_poly(img, pts, CONC)
    fill_poly(img, [[cx - 170 * s, cy - 90 * s], [cx + 170 * s, cy - 90 * s], [cx + 130 * s, cy + 130 * s], [cx - 130 * s, cy + 130 * s]],
              (34, 36, 42))
    ducts = [(-200, -128), (-140, -128), (140, -128), (200, -128), (-180, 150), (-120, 150), (120, 150), (180, 150),
             (-60, -128), (60, -128)]
    for i, (dx, dy) in enumerate(ducts):
        col = ducts_col or (70, 70, 76)
        if rust > 0 and i % 3 == 0:
            col = tuple(int(lerp(c, r, rust)) for c, r in zip(col, (150, 80, 36)))
        cv2.circle(img, (int(cx + dx * s), int(cy + dy * s)), int(11 * s), col, -1, cv2.LINE_AA)


def girder(t, dur, mode="tendons", t0=0.0):
    """modes: tendons (steel cables tensioned inside the concrete), rust (the danger: rust; cables left in the open), salt
    (no salt on this bridge), drill (2008: the drill hits a tendon the plans did not show), plans (hand-drawn paper plans,
    about 1980), jack (giant jacks lift the bridge about an inch at a time)."""
    tt = t - t0
    img = background("dark_grid", t)
    if mode in ("tendons", "rust"):
        _girder_section(img, 960, 600, 1.4, ducts_col=YELLOW if mode == "tendons" else None, rust=ease_io(prog(tt, 0.8, 1.6)) if mode == "rust" else 0)
        if mode == "tendons":
            label(img, "CABLES DE ACERO TENSADOS POR DENTRO", 960, 140, ease_out(prog(tt, 0.2, 0.6)), 60, YELLOW, box=(18, 18, 20))
        else:
            label(img, "EL GRAN PELIGRO: EL ÓXIDO", 960, 140, ease_out(prog(tt, 0.2, 0.6)), 66, ORANGE, box=(18, 18, 20))
            label(img, "CON LA OBRA PARADA, CABLES AL AIRE", 960, 940, ease_out(prog(tt, 1.6, 0.6)), 50, WHITE)
        label(img, "SECCIÓN DE UNA PIEZA", 960, 1010, 1.0, 32, GREY)
        _tag(img)
        return img
    if mode == "salt":
        img[:] = (16, 18, 24)
        _vgrad(img, 560, 700, (120, 120, 118), (90, 90, 90))
        rng = np.random.default_rng(3)
        k = prog(tt, 0.3, 2.0)
        for i in range(120):
            x = rng.uniform(80, 1840)
            y = lerp(-20, 560, min(1.0, k * rng.uniform(0.8, 1.6)))
            cv2.circle(img, (int(x), int(y)), 4, (240, 240, 240), -1, cv2.LINE_AA)
        label(img, "SAL", 960, 330, ease_out(prog(tt, 0.4, 0.4)), 200, WHITE)
        kx = ease_out(prog(tt, 1.4, 0.4))
        if kx > 0:
            aa_poly(img, [[760, 220], [760 + 400 * kx, 220 + 220 * kx]], RED_, 18)
            aa_poly(img, [[1160, 220], [1160 - 400 * kx, 220 + 220 * kx]], RED_, 18)
        label(img, "UN DESCONGELANTE QUE NO SE COME EL ACERO", 960, 820, ease_out(prog(tt, 2.2, 0.6)), 54, GREEN_, box=(18, 18, 20))
        return img
    if mode == "plans":
        img[:] = (24, 26, 30)
        pw, ph = 1300, 760
        x0, y0 = (W - pw) // 2, 150
        cv2.rectangle(img, (x0, y0), (x0 + pw, y0 + ph), (214, 222, 230), -1)
        for i in range(0, pw, 40):
            cv2.line(img, (x0 + i, y0), (x0 + i, y0 + ph), (190, 204, 218), 1)
        for j in range(0, ph, 40):
            cv2.line(img, (x0, y0 + j), (x0 + pw, y0 + j), (190, 204, 218), 1)
        k = prog(tt, 0.2, 2.2)
        pts = [[x0 + 120, y0 + 520], [x0 + 1180, y0 + 520], [x0 + 1180, y0 + 380], [x0 + 120, y0 + 380], [x0 + 120, y0 + 520]]
        aa_poly(img, partial_line(pts, k), (40, 60, 120), 4)
        for i in range(8):
            if k > 0.3 + i * 0.08:
                cv2.circle(img, (x0 + 200 + i * 130, y0 + 450), 8, (40, 60, 120), 2, cv2.LINE_AA)
        label(img, "PLANOS DE PAPEL, A MANO (H. 1980)", W / 2, y0 + 90, ease_out(prog(tt, 0.3, 0.5)), 50, (40, 60, 120))
        label(img, "LOS CAMBIOS DE LA OBRA NUNCA SE ANOTARON", W / 2, y0 + ph + 70, ease_out(prog(tt, 1.6, 0.5)), 50, YELLOW, box=(18, 18, 20))
        return img
    if mode == "drill":
        img[:] = (20, 22, 28)
        cv2.rectangle(img, (420, 160), (1500, 940), CONC, -1)
        for i in range(7):
            y = 260 + i * 110
            if i != 3:
                cv2.line(img, (440, y), (1480, y), (118, 118, 116), 4)
        hit = 2.4
        k = ease_in(prog(tt, 0.4, hit - 0.4))
        tip = lerp(1900, 1010, k)
        reveal = ease_out(prog(tt, hit - 0.2, 0.5))
        if reveal > 0:
            ov = img.copy()
            cv2.line(ov, (440, 590), (1480, 590), YELLOW, 22, cv2.LINE_AA)
            cv2.addWeighted(ov, reveal, img, 1 - reveal, 0, dst=img)
        cv2.rectangle(img, (int(tip), 578), (int(tip + 420), 602), (180, 180, 186), -1)
        cv2.rectangle(img, (int(tip + 420), 540), (int(tip + 700), 640), (200, 120, 40), -1)
        if tt > hit:
            sp = 1 - prog(tt, hit, 0.6)
            rng = np.random.default_rng(int(tt * 30))
            for i in range(14):
                a = rng.uniform(-2.6, 2.6)
                L = rng.uniform(20, 110) * sp
                cv2.line(img, (int(tip), 590), (int(tip + math.cos(a) * L), int(590 + math.sin(a) * L)), (255, 220, 120), 3, cv2.LINE_AA)
        label(img, "SEGÚN LOS PLANOS: SOLO VARILLAS PEQUEÑAS", 960, 90, ease_out(prog(tt, 0.2, 0.5)), 50, WHITE, box=(18, 18, 20))
        if reveal > 0:
            label(img, "UNA BARRA QUE TENSA EL PUENTE", 960, 1010, reveal, 56, YELLOW, box=(18, 18, 20))
        _tag(img, "RECREACIÓN")
        return img
    if mode == "jack":
        img[:] = (18, 20, 26)
        lift = 0
        steps = int(min(tt, dur) / 1.4)
        ph_ = (min(tt, dur) % 1.4) / 1.4
        lift = (steps + ease_io(clamp(ph_ * 2))) * 14
        cv2.rectangle(img, (300, int(420 - lift)), (1620, int(560 - lift)), CONC, -1)
        cv2.rectangle(img, (860, 700), (1060, 1000), CONC_DK, -1)
        for jx in (900, 1020):
            cv2.rectangle(img, (jx - 34, int(560 - lift)), (jx + 34, 700), (200, 60, 40), -1)
            cv2.rectangle(img, (jx - 24, int(600)), (jx + 24, 700), (120, 40, 30), -1)
        label(img, "GATOS GIGANTES", 960, 170, ease_out(prog(tt, 0.2, 0.5)), 70, WHITE, box=(18, 18, 20))
        label(img, "≈1 PULGADA CADA VEZ", 960, 260, ease_out(prog(tt, 0.8, 0.5)), 52, YELLOW)
        _tag(img)
        return img
    return img


# ------------------------------------------------------------------ who checked whom

def who(t, dur, mode="paper", t0=0.0):
    """modes: paper (the state hires an engineering firm to check the builder), loop (the same firm also advised the builder:
    no independent check), nobody (someone who can say no)."""
    tt = t - t0
    img = background("dark_grid", t)
    if mode == "nobody":
        k = ease_out(prog(tt, 0.3, 0.6))
        cv2.rectangle(img, (660, 360), (1260, 620), (60, 60, 66), 4)
        label(img, "?", 960, 490, k, 220, GREY)
        label(img, "ALGUIEN QUE PUEDA DECIR QUE NO", 960, 760, ease_out(prog(tt, 0.9, 0.6)), 70, YELLOW, box=(18, 18, 20))
        label(img, "EN ZILWAUKEE, NO EXISTÍA", 960, 880, ease_out(prog(tt, 2.0, 0.6)), 60, RED_)
        return img
    boxes = {"state": (960, 190, "ESTADO DE MICHIGAN"), "firm": (960, 520, "EMPRESA DE INGENIEROS (VIGILANTE)"),
             "builder": (960, 850, "CONSTRUCTOR")}
    for kname, (x, y, txt) in boxes.items():
        a = ease_out(prog(tt, {"state": 0.1, "firm": 0.6, "builder": 1.1}[kname], 0.5))
        label(img, txt, x, y, a, 60, WHITE if kname != "firm" else YELLOW, box=(30, 34, 44))
    k1 = ease_out(prog(tt, 0.9, 0.5))
    if k1 > 0:
        _arrow(img, 960, 250, 960, 250 + (460 - 250) * k1, WHITE, 5, 22)
        label(img, "LA CONTRATA PARA VIGILAR", 1300, 355, k1, 40, GREY)
    k2 = ease_out(prog(tt, 1.6, 0.5))
    if k2 > 0:
        _arrow(img, 1180, 580, 1180, 580 + (790 - 580) * k2, GREEN_, 6, 24)
        label(img, "REVISA Y APRUEBA CADA CARGA", 1480, 690, k2, 40, GREEN_)
    if mode == "loop":
        k3 = ease_out(prog(tt, 2.6, 0.6))
        if k3 > 0:
            _arrow(img, 740, 580, 740, 580 + (790 - 580) * k3, ORANGE, 6, 24)
            label(img, "LE ACONSEJA CUÁNTO PESO PONER", 430, 690, k3, 40, ORANGE)
        k4 = ease_out(prog(tt, 4.0, 0.6))
        if k4 > 0:
            label(img, "SIN COMPROBACIÓN INDEPENDIENTE", 960, 1000, k4, 64, RED_, box=(18, 18, 20))
    return img


# ------------------------------------------------------------------ the twin bridges seen from above

def plan(t, dur, mode="twins", t0=0.0):
    """modes: twins (two bridges, 8 lanes, more than 1500 segments), open87 (December 1987: northbound on the new bridge,
    southbound still down on the bascule), swap (3 lanes kept for the main flow, switched twice a week)."""
    tt = t - t0
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = LAND
    fill_poly(img, [[820, 0], [1100, 0], [1160, H], [880, H]], WATER)
    for i in range(14):
        y = i * 80 + (tt * 30) % 80
        cv2.line(img, (900, int(y)), (960, int(y)), WATER_HI, 2, cv2.LINE_AA)
    ys = {"N": 420, "S": 640}
    for d, y in ys.items():
        if mode == "open87" and d == "S":
            continue
        cv2.rectangle(img, (0, y - 80), (W, y + 80), (110, 110, 108), -1)
        for j in range(1, 4):
            yy = y - 80 + j * 40
            for x in range(0, W, 80):
                cv2.line(img, (x, yy), (x + 40, yy), (230, 230, 230), 3)
    if mode == "twins":
        label(img, "DOS PUENTES GEMELOS", 960, 120, ease_out(prog(tt, 0.2, 0.6)), 72, WHITE, box=(18, 18, 20))
        label(img, "8 CARRILES · MÁS DE 1500 PIEZAS", 960, 900, ease_out(prog(tt, 1.0, 0.6)), 60, YELLOW, box=(18, 18, 20))
        for i in range(10):
            x = (i * 230 + tt * 260) % (W + 200) - 100
            _car_top(img, x, 380 + (i % 2) * 40, 1)
            _car_top(img, W - x, 600 + (i % 2) * 40, -1)
    elif mode == "open87":
        cv2.rectangle(img, (0, 820), (W, 900), (96, 96, 94), -1)
        for i in range(10):
            x = (i * 230 + tt * 260) % (W + 200) - 100
            _car_top(img, x, 400 + (i % 2) * 40, 1)
        for i in range(14):
            _car_top(img, 1400 + i * 70, 860, -1)
        label(img, "DICIEMBRE DE 1987: HACIA EL NORTE, POR EL PUENTE NUEVO", 960, 120, ease_out(prog(tt, 0.2, 0.6)), 50, WHITE, box=(18, 18, 20))
        label(img, "HACIA EL SUR, TODAVÍA POR EL LEVADIZO", 960, 1010, ease_out(prog(tt, 1.2, 0.6)), 50, RED_, box=(18, 18, 20))
    elif mode == "swap":
        k = int(tt / 2.0) % 2
        for i in range(12):
            x = (i * 170 + tt * 300) % (W + 200) - 100
            lane = i % 3
            if k == 0:
                _car_top(img, x, 360 + lane * 40, 1)
            else:
                _car_top(img, W - x, 580 + lane * 40, -1)
        label(img, "TRES CARRILES HACIA DONDE VA LA MAYORÍA", 960, 120, ease_out(prog(tt, 0.2, 0.6)), 56, WHITE, box=(18, 18, 20))
        label(img, "SE CAMBIABAN DOS VECES POR SEMANA", 960, 1000, ease_out(prog(tt, 1.0, 0.6)), 50, YELLOW, box=(18, 18, 20))
    _tag(img)
    return img


def _car_top(img, x, y, d=1):
    cv2.rectangle(img, (int(x - 26), int(y - 12)), (int(x + 26), int(y + 12)), (180, 60, 50) if d > 0 else (60, 100, 170), -1)
    cv2.rectangle(img, (int(x - 8 * d - 8), int(y - 10)), (int(x - 8 * d + 8), int(y + 10)), (40, 50, 60), -1)

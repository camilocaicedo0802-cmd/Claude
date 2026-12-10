"""Puente abrelatas (Gregson Street, Durham): diagrams drawn in code for this episode.

Everything here is a schematic recreation (labelled ESQUEMA or RECREACIÓN on screen): the bridge seen from the side of
the street with its crash beam, box trucks that do or do not fit, the plan of Gregson Street with the signs, the laser,
the traffic light and the OVERHEIGHT MUST TURN sign, the 2019 jacking, the track grade down to Duke Street, the legal
gap between 14 feet and the sign, and a few cards (ownership, insurance bill, crash tally, timeline, Houston).
"""
import math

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
ASPH = (46, 47, 52)
ASPH_HI = (70, 72, 78)
STEEL = (92, 98, 108)
STEEL_HI = (140, 148, 160)
STEEL_DK = (52, 56, 62)
CONC = (150, 148, 142)
BALLAST = (120, 112, 100)
TRUCK = (226, 226, 220)
TRUCK_DK = (170, 170, 166)
CAB = (60, 92, 140)
GLASS = (150, 176, 200)

GY = 960            # street level (pixels)
PPF = 48.0          # pixels per foot in the side view
XB = 900            # front face of the crash beam
BEAM_W = 56         # crash beam thickness along the street
DECK = (970, 1330)  # railroad deck (cross-section) along the street


def _tag(img, txt="ESQUEMA", a=0.75):
    label(img, txt, W - 40, H - 46, a, 30, GREY, anchor="r")


def _ft(v):
    """12.6667 -> 12' 8\""""
    f = int(v + 1e-6)
    i = int(round((v - f) * 12))
    if i == 12:
        f, i = f + 1, 0
    return f"{f}' {i}\"" if i else f"{f}'"


def _m(v):
    return f"{v * 0.3048:.2f}".replace(".", ",") + " M"


def _arrow(img, x, y0, y1, col, w=4):
    cv2.line(img, (int(x), int(y0)), (int(x), int(y1)), col, w, cv2.LINE_AA)
    for yy, s in ((y0, 1), (y1, -1)):
        pts = np.array([[x - 14, yy + s * 20], [x, yy], [x + 14, yy + s * 20]], np.float64)
        aa_poly(img, pts, col, w)


def _street(img, t):
    fill_poly(img, np.array([[0, GY], [W, GY], [W, H], [0, H]], np.float64), ASPH)
    cv2.line(img, (0, GY), (W, GY), ASPH_HI, 4)
    off = int(t * 0) % 120
    for x in range(-off, W, 120):
        cv2.line(img, (x, GY + 60), (x + 60, GY + 60), (200, 190, 120), 5)


def _bridge(img, clr, raise_px=0.0, train=None, scrapes=0.0, beam_new=False):
    """Side elevation: abutment walls behind the street, the deck in section, ballast, rails and the crash beam in front."""
    yb = GY - clr * PPF - raise_px                     # underside of the crash beam
    yd = yb - 0.35 * PPF                               # underside of the deck (a little higher than the beam)
    top = yd - 2.6 * PPF
    # abutment / retaining wall behind (seen through the underpass)
    fill_poly(img, np.array([[DECK[0] - 60, top + 20], [DECK[1] + 60, top + 20], [DECK[1] + 60, GY], [DECK[0] - 60, GY]], np.float64), (36, 37, 40))
    for yy in range(int(top + 40), GY, 34):
        cv2.line(img, (DECK[0] - 60, yy), (DECK[1] + 60, yy), (44, 45, 48), 1)
    # deck in section
    fill_poly(img, np.array([[DECK[0], top], [DECK[1], top], [DECK[1], yd], [DECK[0], yd]], np.float64), STEEL)
    cv2.rectangle(img, (DECK[0], int(top)), (DECK[1], int(top) + 10), STEEL_HI, -1)
    for x in range(DECK[0] + 30, DECK[1], 60):
        cv2.line(img, (x, int(top) + 14), (x, int(yd) - 6), STEEL_DK, 3)
    # ballast and the rails (cross-section: two rail heads on the sleeper)
    bal = np.array([[DECK[0] - 10, top], [DECK[0] + 40, top - 34], [DECK[1] - 40, top - 34], [DECK[1] + 10, top]], np.float64)
    fill_poly(img, bal, BALLAST)
    cv2.rectangle(img, (DECK[0] + 60, int(top - 44)), (DECK[1] - 60, int(top - 34)), (96, 70, 50), -1)
    for rx in (DECK[0] + 110, DECK[1] - 110):
        cv2.rectangle(img, (rx - 10, int(top - 60)), (rx + 10, int(top - 44)), (190, 190, 196), -1)
    if train is not None:  # end view of a passing car, sliding through the plane of the picture
        k = clamp(train)
        a = math.sin(k * math.pi)
        if a > 0.02:
            cx = (DECK[0] + DECK[1]) / 2
            hw, hh = 130, 170
            body = np.array([[cx - hw, top - 64], [cx + hw, top - 64], [cx + hw, top - 64 - hh + 40], [cx + hw - 40, top - 64 - hh],
                             [cx - hw + 40, top - 64 - hh], [cx - hw, top - 64 - hh + 40]], np.float64)
            ov = img.copy()
            fill_poly(ov, body, (176, 182, 192))
            cv2.rectangle(ov, (int(cx - hw + 40), int(top - 64 - hh + 70)), (int(cx + hw - 40), int(top - 64 - hh + 150)), (70, 90, 120), -1)
            cv2.rectangle(ov, (int(cx - hw), int(top - 120)), (int(cx + hw), int(top - 100)), (200, 60, 50), -1)
            cv2.addWeighted(ov, a, img, 1 - a, 0, img)
            for j in range(6):
                yy = int(top - 90 - j * 40)
                xx = int(cx + hw + 30 + (j * 37 + k * 900) % 160)
                cv2.line(img, (xx, yy), (xx + 90, yy), (180, 180, 190), 3, cv2.LINE_AA)
    # crash beam (thick steel girder hanging in front of the deck)
    bcol = (110, 118, 130) if beam_new else STEEL_HI
    fill_poly(img, np.array([[XB, yd - 1.8 * PPF], [XB + BEAM_W, yd - 1.8 * PPF], [XB + BEAM_W, yb], [XB, yb]], np.float64), bcol)
    cv2.rectangle(img, (XB - 8, int(yb) - 10), (XB + BEAM_W + 8, int(yb)), (170, 176, 186), -1)
    cv2.rectangle(img, (XB - 8, int(yd - 1.8 * PPF)), (XB + BEAM_W + 8, int(yd - 1.8 * PPF) + 10), (170, 176, 186), -1)
    cv2.line(img, (XB + BEAM_W, int(yb - 0.6 * PPF)), (DECK[0], int(yd - 0.4 * PPF)), STEEL_DK, 6)
    if scrapes > 0:  # paint and scratches left by trucks
        rng = np.random.default_rng(3)
        for i in range(int(46 * scrapes)):
            x = rng.uniform(XB - 6, XB + BEAM_W + 6)
            y = rng.uniform(yb - 34, yb - 2)
            col = [(230, 200, 60), (220, 80, 60), (240, 240, 240), (80, 140, 220), (240, 150, 40)][i % 5]
            cv2.line(img, (int(x), int(y)), (int(x + rng.uniform(-30, 30)), int(y + rng.uniform(-3, 3))), col, 2, cv2.LINE_AA)
    return yb, top


def _truck(img, xf, hb, roof_cut=None, peel=0.0, deflate=0.0, col=TRUCK, stripe=ORANGE, sag=0.0):
    """Box truck facing right; xf = front bumper x; hb = box height (ft). roof_cut = y below which the box survives
    (x > XB part only); peel = length in px of the roof sheet curling back from the beam."""
    s = PPF
    low = deflate * 0.25 * s                   # deflated tyres lower the whole truck a few inches
    cab_x0, cab_x1 = xf - 6.2 * s, xf
    box_x1 = cab_x0 - 0.3 * s
    box_x0 = box_x1 - 14.5 * s
    yb_box = GY - 3.0 * s + low
    yt_box = GY - hb * s + low
    # chassis + wheels
    cv2.rectangle(img, (int(box_x0 + 20), int(GY - 2.6 * s + low)), (int(xf - 10), int(GY - 2.0 * s + low)), (30, 30, 32), -1)
    for wx in (box_x0 + 2.6 * s, box_x0 + 5.6 * s, xf - 2.0 * s):
        r = 1.45 * s
        sq = 1 - 0.25 * deflate
        cv2.ellipse(img, (int(wx), int(GY - r * sq)), (int(r * (1 + 0.12 * deflate)), int(r * sq)), 0, 0, 360, (22, 22, 24), -1, cv2.LINE_AA)
        cv2.circle(img, (int(wx), int(GY - r * sq)), int(0.55 * s), (150, 150, 156), -1, cv2.LINE_AA)
    # cab
    cab = np.array([[cab_x0, GY - 1.9 * s + low], [cab_x1, GY - 1.9 * s + low], [cab_x1, GY - 5.2 * s + low], [cab_x1 - 1.0 * s, GY - 8.6 * s + low],
                    [cab_x0, GY - 9.2 * s + low]], np.float64)
    fill_poly(img, cab, CAB)
    win = np.array([[cab_x1 - 3.2 * s, GY - 5.6 * s + low], [cab_x1 - 0.35 * s, GY - 5.6 * s + low], [cab_x1 - 1.1 * s, GY - 8.2 * s + low],
                    [cab_x1 - 3.2 * s, GY - 8.3 * s + low]], np.float64)
    fill_poly(img, win, GLASS)
    cv2.rectangle(img, (int(cab_x1 - 4), int(GY - 4.6 * s + low)), (int(cab_x1 + 6), int(GY - 3.9 * s + low)), (250, 220, 120), -1)
    # box (with the part that already went under the beam cut to the beam line)
    poly = [[box_x0, yt_box + sag], [box_x1, yt_box], [box_x1, yb_box], [box_x0, yb_box]]
    if roof_cut is not None and box_x1 > XB:
        xc = max(box_x0, XB)
        poly = [[box_x0, yt_box + sag], [xc, yt_box], [xc, roof_cut], [box_x1, roof_cut], [box_x1, yb_box], [box_x0, yb_box]]
    fill_poly(img, np.array(poly, np.float64), col)
    cv2.rectangle(img, (int(box_x0), int(yb_box - 1.2 * s)), (int(box_x1), int(yb_box - 0.8 * s)), stripe, -1)
    aa_poly(img, np.array(poly, np.float64), TRUCK_DK, 3, closed=True)
    if roof_cut is not None and box_x1 > XB:  # torn edge and the sofa/boxes now visible
        xc = max(box_x0, XB)
        cv2.rectangle(img, (int(xc + 10), int(roof_cut + 6)), (int(box_x1 - 10), int(roof_cut + 26)), (130, 96, 70), -1)
        for k in range(int(xc + 14), int(box_x1 - 20), 46):
            cv2.rectangle(img, (k, int(roof_cut + 30)), (k + 36, int(roof_cut + 64)), (196, 160, 110), -1)
    if peel > 0:  # roof sheet curling up and back from the beam, like the lid of a can
        y0 = roof_cut if roof_cut is not None else yt_box
        L = min(peel, 520)
        pts, x, y, a = [], XB - 2.0, y0 - 6.0, math.pi
        n = 60
        for i in range(n + 1):
            pts.append([x, y])
            ds = L / n
            a += ds * (0.0025 + 0.010 * i / n)
            x += ds * math.cos(a)
            y += ds * math.sin(a)
        pts = np.array(pts, np.float64)
        aa_poly(img, pts, (120, 120, 118), 16)
        aa_poly(img, pts, (222, 222, 216), 10)
    return box_x0, box_x1, yt_box


def _sparks(img, x, y, t, n=26, col=GOLD):
    rng = np.random.default_rng(int(t * 30))
    for _ in range(n):
        a = rng.uniform(-2.8, -0.3)
        L = rng.uniform(20, 90)
        cv2.line(img, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), col, 2, cv2.LINE_AA)


def _dims(img, clr, yb, a=1.0, sign=None, x=None, col=YELLOW):
    x = XB + BEAM_W + 40 if x is None else x
    if a <= 0:
        return
    _arrow(img, x, yb + 6, GY - 6, col, 4)
    label(img, _ft(clr) if sign is None else sign, x + 30, (yb + GY) / 2 - 22, a, 64, col, anchor="l", box=(18, 18, 20))
    label(img, _m(clr), x + 30, (yb + GY) / 2 + 40, a, 40, WHITE, anchor="l", box=(18, 18, 20))


def gregson(t, dur, mode="crash", t0=0.3, clr=11.92, hb=12.5, v=520.0, hit=None, tag="RECREACIÓN · ESQUEMA", title=None,
            sign="11' 8\"", show_sign=True, dims=None, train_t=None, scrapes=0.0, through=False, raise_in=0.0, raise_t=None,
            new_beam=False):
    """Side view of Gregson Street under the railroad bridge.

    mode: "crash"  a box truck rolls in and the beam opens its roof (stops), or keeps going if through=True
          "fit"    a low truck passes under
          "stuck"  the truck is wedged, the tyres deflate and it backs out
          "static" bridge alone with its clearance
    """
    img = background("dark_grid", t)
    _street(img, t)
    rp = 0.0
    if raise_in:
        rt = raise_t if raise_t is not None else t0 + 0.6
        rp = raise_in / 12.0 * PPF * ease_io(prog(t, rt, 2.6))
    tr = None if train_t is None else prog(t, train_t, 2.4)
    yb, top = _bridge(img, clr, rp, tr, scrapes, new_beam)
    if show_sign:  # the clearance sign on the beam
        sp_w = 200
        cx = XB + BEAM_W / 2
        cy = yb - 1.8 * PPF - 70 - rp * 0
        cv2.rectangle(img, (int(cx - sp_w / 2), int(cy - 44)), (int(cx + sp_w / 2), int(cy + 44)), (240, 200, 40), -1)
        cv2.rectangle(img, (int(cx - sp_w / 2 + 6), int(cy - 38)), (int(cx + sp_w / 2 - 6), int(cy + 38)), (20, 20, 20), 3)
        label(img, sign, cx, cy - 6, 1.0, 60, (20, 20, 20), fname="bebas")
    if mode == "static":
        pass
    elif mode in ("crash", "fit"):
        th = hit if hit is not None else t0 + 1.6
        ycut = yb
        clearance_px = GY - yb
        x_contact = XB + 6.5 * PPF  # bumper x when the front of the box reaches the beam  # bumper x when the box front reaches the beam
        if mode == "fit" or hb * PPF < clearance_px:
            xf = x_contact - v * (th - t)
            _truck(img, xf, hb)
        else:
            if t < th:
                xf = x_contact - v * (th - t)
                _truck(img, xf, hb)
            else:
                u = t - th
                if through:
                    pen = v * 0.85 * u
                else:
                    pen = 260 * (1 - math.exp(-u / 0.35))
                xf = x_contact + pen
                _truck(img, xf, hb, roof_cut=ycut, peel=min(pen, 900))
                if u < (2.0 if through else 0.9):
                    _sparks(img, XB, ycut, t)
                if u < 0.12:
                    ov = np.full_like(img, 255)
                    cv2.addWeighted(ov, 0.35 * (1 - u / 0.12), img, 1 - 0.35 * (1 - u / 0.12), 0, img)
    elif mode == "stuck":
        # truck wedged under the beam: tyres deflate, truck drops a few inches and backs out
        x_contact = XB + 6.5 * PPF  # bumper x when the front of the box reaches the beam
        dfl = ease_io(prog(t, t0 + 1.0, 2.0))
        back = ease_in(prog(t, t0 + 3.4, 2.4)) * 700
        _truck(img, x_contact + 120 - back, hb, roof_cut=yb, deflate=dfl)
        if dfl > 0.05:
            for wx in (x_contact + 120 - back - 6.5 * PPF - 14.5 * PPF + 2.6 * PPF, x_contact + 120 - back - 2.0 * PPF):
                if int(t * 8) % 2:
                    label(img, "PSSST", wx, GY - 3.6 * PPF, 0.9, 34, WHITE)
        label(img, "LLANTAS DESINFLADAS: EL CAMIÓN BAJA UNAS PULGADAS", W / 2, 120, ease_out(prog(t, t0 + 1.0, 0.5)), 52, YELLOW, box=(18, 18, 20))
    if dims is None:
        dims = mode == "static"
    if dims:
        _dims(img, clr + raise_in / 12.0 * ease_io(prog(t, raise_t if raise_t is not None else t0 + 0.6, 2.6)) if raise_in else clr, yb - rp * 0,
              ease_out(prog(t, t0 + 0.2, 0.5)), x=DECK[1] + 60)
    if title:
        label(img, title, W / 2, 110, ease_out(prog(t, t0, 0.5)), 62, WHITE, box=(18, 18, 20))
    _tag(img, tag)
    return img


def truck_heights(t, dur, t0=0.3, bars=(("PUENTE", 11 + 8 / 12, YELLOW), ("MUDANZA", 12.0, WHITE), ("GRANDES", 13.0, WHITE)),
                  line=None, title="¿CUÁNTO LE FALTA PARA PASAR?", step=0.5, gap_from=None):
    """Bars in feet (with metres): the bridge clearance against truck heights; optional reference line (e.g. 14')."""
    img = background("dark_grid", t)
    base, ppf = 950, 52.0
    cv2.line(img, (140, base), (1780, base), (150, 150, 150), 3)
    n = len(bars)
    xs = np.linspace(420, 1500, n)
    for i, (name, ft, col) in enumerate(bars):
        a = ease_out(prog(t, t0 + i * step, 0.6))
        h = ft * ppf * a
        x = xs[i]
        if name == "PUENTE" or name.startswith("CARTEL") or name.startswith("PUENTE"):
            cv2.rectangle(img, (int(x - 110), int(base - h)), (int(x + 110), int(base - h) + 26), STEEL_HI, -1)
            cv2.line(img, (int(x - 110), int(base - h)), (int(x + 110), int(base - h)), col, 4)
            _arrow(img, x, base - h + 30, base - 4, col, 3)
        else:
            cv2.rectangle(img, (int(x - 90), int(base - h)), (int(x + 90), base), (60, 62, 68), -1)
            cv2.rectangle(img, (int(x - 90), int(base - h)), (int(x + 90), base), col, 3)
        if a > 0.6:
            label(img, _ft(ft), x + 130, base - h + 30, 1.0, 64, col, anchor="l", box=(18, 18, 20))
            label(img, _m(ft), x + 130, base - h + 86, 1.0, 34, WHITE, anchor="l", box=(18, 18, 20))
        label(img, name, x, base + 46, a, 46, WHITE)
    if gap_from is not None and prog(t, t0 + n * step + 0.2, 0.3) > 0:
        a = ease_out(prog(t, t0 + n * step + 0.2, 0.5))
        y0 = base - gap_from[0] * ppf
        y1 = base - gap_from[1] * ppf
        ov = img.copy()
        cv2.rectangle(ov, (160, int(y1)), (1760, int(y0)), (150, 40, 40), -1)
        cv2.addWeighted(ov, 0.35 * a, img, 1 - 0.35 * a, 0, img)
        cv2.line(img, (160, int(y0)), (1760, int(y0)), RED_, 2)
        cv2.line(img, (160, int(y1)), (1760, int(y1)), RED_, 2)
        label(img, gap_from[2], W / 2 + 220, (y0 + y1) / 2, a, 54, RED_, box=(18, 18, 20))
    if line is not None:
        ft, txt, col = line
        a = ease_out(prog(t, t0 + n * step + 0.3, 0.5))
        y = base - ft * ppf
        for x in range(140, 1780, 40):
            cv2.line(img, (x, int(y)), (x + 22, int(y)), col, 4)
        label(img, txt, 160, y - 40, a, 50, col, anchor="l", box=(18, 18, 20))
    label(img, title, W / 2, 96, ease_out(prog(t, t0 - 0.2, 0.5)), 64, WHITE, box=(18, 18, 20))
    _tag(img, "ESQUEMA · A ESCALA")
    return img


# ------------------------------------------------------------------ plan of Gregson Street (seen from above)
_GX = 760          # Gregson Street centre line
_RAIL_Y = 900      # the railroad crossing Gregson
_PEA_Y = 770       # Peabody Street
_DUKE_X = 1560     # Duke Street, where the same track crosses at grade


def _plan_base(img, t, duke=True):
    rw = 70
    # cross streets
    for y in (150, 460, _PEA_Y):
        fill_poly(img, np.array([[0, y - 40], [W, y - 40], [W, y + 40], [0, y + 40]], np.float64), ASPH)
    fill_poly(img, np.array([[_GX - rw, 0], [_GX + rw, 0], [_GX + rw, H], [_GX - rw, H]], np.float64), ASPH)
    if duke:
        fill_poly(img, np.array([[_DUKE_X - rw, 0], [_DUKE_X + rw, 0], [_DUKE_X + rw, H], [_DUKE_X - rw, H]], np.float64), ASPH)
    for y in range(0, H, 60):
        cv2.line(img, (_GX, y), (_GX, y + 30), (200, 190, 120), 3)
    # buildings (blocks)
    for (x0, y0, x1, y1) in ((0, 0, _GX - rw - 16, 100), (_GX + rw + 16, 0, _DUKE_X - rw - 16, 100), (0, 200, _GX - rw - 16, 410),
                             (_GX + rw + 16, 200, _DUKE_X - rw - 16, 410), (0, 510, _GX - rw - 16, 720), (_GX + rw + 16, 510, _DUKE_X - rw - 16, 720),
                             (_DUKE_X + rw + 16, 0, W, 100), (_DUKE_X + rw + 16, 200, W, 410), (_DUKE_X + rw + 16, 510, W, 720)):
        cv2.rectangle(img, (x0, y0), (x1, y1), (38, 40, 46), -1)
        cv2.rectangle(img, (x0, y0), (x1, y1), (60, 62, 70), 2)
    # railroad across: ballast band, ties, rails
    cv2.rectangle(img, (0, _RAIL_Y - 50), (W, _RAIL_Y + 50), (86, 80, 72), -1)
    for x in range(0, W, 26):
        cv2.line(img, (x, _RAIL_Y - 30), (x, _RAIL_Y + 30), (96, 70, 50), 8)
    for y in (_RAIL_Y - 14, _RAIL_Y + 14):
        cv2.line(img, (0, y), (W, y), (190, 190, 196), 4)
    # the bridge over Gregson (deck drawn over the street), the crossing at Duke drawn flush
    cv2.rectangle(img, (_GX - rw - 40, _RAIL_Y - 56), (_GX + rw + 40, _RAIL_Y + 56), STEEL, 6)
    cv2.rectangle(img, (_GX - rw - 30, _RAIL_Y - 74), (_GX + rw + 30, _RAIL_Y - 60), STEEL_HI, -1)
    label(img, "GREGSON ST", _GX - rw - 30, 40, 1.0, 40, WHITE, anchor="r")
    label(img, "PEABODY ST", 150, _PEA_Y, 1.0, 36, WHITE, anchor="l")
    if duke:
        label(img, "DUKE ST", _DUKE_X + rw + 40, 40, 1.0, 40, WHITE, anchor="l")
    label(img, "VÍA DEL TREN", W - 30, _RAIL_Y + 86, 1.0, 34, GREY, anchor="r")


def _truck_top(img, x, y, ang=0.0, col=TRUCK, s=1.0):
    w, h = 56 * s, 150 * s
    c, sn = math.cos(ang), math.sin(ang)
    pts = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
    rot = pts @ np.array([[c, sn], [-sn, c]]) + [x, y]
    fill_poly(img, rot, col)
    aa_poly(img, rot, (30, 30, 30), 2, closed=True)
    cab = np.array([[-w / 2 + 4, h / 2 - 4], [w / 2 - 4, h / 2 - 4], [w / 2 - 4, h / 2 + 30 * s], [-w / 2 + 4, h / 2 + 30 * s]]) @ np.array([[c, sn], [-sn, c]]) + [x, y]
    fill_poly(img, cab, CAB)


def _sign_pin(img, x, y, txt, a=1.0, col=(240, 200, 40), w=120):
    if a <= 0:
        return
    cv2.rectangle(img, (int(x - w / 2), int(y - 30)), (int(x + w / 2), int(y + 30)), col, -1)
    cv2.rectangle(img, (int(x - w / 2 + 4), int(y - 26)), (int(x + w / 2 - 4), int(y + 26)), (20, 20, 20), 2)
    label(img, txt, x, y - 4, a, 40, (20, 20, 20))


def _traffic_light(img, x, y, state="green", s=1.0):
    cv2.rectangle(img, (int(x - 26 * s), int(y - 74 * s)), (int(x + 26 * s), int(y + 74 * s)), (24, 24, 26), -1)
    for i, (st, col) in enumerate((("red", (240, 60, 50)), ("amber", (250, 190, 40)), ("green", (70, 220, 110)))):
        on = st == state
        cv2.circle(img, (int(x), int(y - 46 * s + i * 46 * s)), int(17 * s), col if on else (60, 60, 60), -1, cv2.LINE_AA)


def plan(t, dur, mode="signs", t0=0.3, cross_t=None, title=None):
    """Plan of Gregson Street. modes: signs · laser · turn · run · gps · bar · duke"""
    img = background("dark_grid", t)
    _plan_base(img, t, duke=mode in ("duke", "gps", "signs", "laser", "turn", "run", "bar"))
    laser_y = 640
    light = (_GX + 120, _PEA_Y - 60)
    led = (_GX - 220, 640)
    ct = cross_t if cross_t is not None else t0 + 2.0
    tripped = mode in ("laser", "turn", "run") and t >= ct
    if mode in ("signs", "laser", "turn", "run", "bar"):
        for i, y in enumerate((60, 300, 560)):
            _sign_pin(img, _GX + 150, y, "11' 8\"", ease_out(prog(t, t0 + 0.25 * i, 0.4)))
        _sign_pin(img, _GX - 150, 300, "25 MPH", ease_out(prog(t, t0 + 0.8, 0.4)), (236, 236, 236), 150)
    if mode in ("laser", "turn", "run"):
        on = int(t * 10) % 2 == 0 or not tripped
        cv2.line(img, (_GX - 110, laser_y), (_GX + 110, laser_y), RED_ if on else (120, 40, 40), 4 if not tripped else 8, cv2.LINE_AA)
        cv2.circle(img, (_GX - 110, laser_y), 10, RED_, -1)
        label(img, "LÁSER", _GX - 130, laser_y - 34, ease_out(prog(t, t0, 0.4)), 34, RED_, anchor="r")
        _traffic_light(img, *light, "red" if tripped else "green", 0.8)
        # LED sign: black until tripped
        bx, by = led
        cv2.rectangle(img, (bx - 150, by - 46), (bx + 150, by + 46), (10, 10, 10), -1)
        cv2.rectangle(img, (bx - 150, by - 46), (bx + 150, by + 46), (90, 90, 90), 2)
        if tripped and (int(t * 4) % 4 != 3):
            label(img, "OVERHEIGHT", bx, by - 22, 1.0, 34, (255, 170, 40))
            label(img, "MUST TURN", bx, by + 14, 1.0, 34, (255, 170, 40))
        if tripped:
            left = max(0, 50 - (t - ct) * 10)
            label(img, f"ROJO: {int(left)} S", light[0] + 60, light[1], 1.0, 40, RED_, anchor="l", box=(18, 18, 20))
    if mode in ("laser", "turn", "run"):
        if mode == "turn" and t > ct + 0.9:
            u = ease_io(prog(t, ct + 0.9, 1.6))
            y = lerp(laser_y + 40, _PEA_Y, min(1, u * 1.6))
            x = _GX + 30 - 0 if u < 0.6 else lerp(_GX + 30, -100, (u - 0.6) / 0.4)
            ang = 0 if u < 0.5 else lerp(0, -math.pi / 2, min(1, (u - 0.5) / 0.2))
            _truck_top(img, x, y, ang)
        else:
            sp = 260.0
            if mode == "run":
                y = laser_y - sp * (ct - t)
                y = min(y, _RAIL_Y - 150)
            else:
                y = laser_y - sp * (ct - t) if t < ct + 0.9 else laser_y + 40
            _truck_top(img, _GX + 30, y)
            if mode == "run" and y >= _RAIL_Y - 152:
                label(img, "¡GOLPE!", _GX + 160, _RAIL_Y - 150, 1.0, 64, RED_, anchor="l", box=(18, 18, 20))
    if mode == "gps":
        k = ease_io(prog(t, t0 + 0.2, 1.8))
        pts = partial_line(np.array([[_GX + 30, -40], [_GX + 30, H + 40]], np.float64), k)
        aa_poly(img, pts, (60, 140, 255), 16)
        label(img, "RUTA MÁS CORTA", _GX + 120, 380, ease_out(prog(t, t0 + 0.6, 0.4)), 50, (120, 180, 255), anchor="l", box=(18, 18, 20))
        _truck_top(img, _GX + 30, lerp(-100, _RAIL_Y - 160, ease_io(prog(t, t0, 3.0))))
        label(img, "EL GPS NO SABE CUÁNTO MIDE TU CAMIÓN", W / 2, H - 120, ease_out(prog(t, t0 + 1.4, 0.4)), 52, YELLOW, box=(18, 18, 20))
    if mode == "bar":
        a = ease_out(prog(t, t0 + 0.3, 0.4))
        y = 700
        cv2.line(img, (_GX - 100, y), (_GX + 100, y), (240, 200, 40), 10)
        for x in range(_GX - 90, _GX + 100, 30):
            cv2.line(img, (x, y), (x, y + 22), (200, 200, 200), 2)
        label(img, "BARRA CON CADENAS", _GX - 120, y - 40, a, 38, YELLOW, anchor="r")
        for (rx, ry) in ((_GX + 300, 640), (_GX + 470, 640), (_GX - 330, 640)):
            cv2.rectangle(img, (rx - 70, ry - 40), (rx + 70, ry + 40), (90, 60, 50), -1)
            label(img, "RESTAURANTE", rx, ry - 4, a, 24, WHITE)
        u = ease_io(prog(t, t0 + 1.0, 1.4))
        _truck_top(img, _GX + 30, lerp(380, 640, u), 0, (230, 120, 60))
        label(img, "REPARTO", _GX + 80, lerp(380, 640, u) - 20, a, 34, ORANGE, anchor="l")
        if t > t0 + 2.4:
            k = ease_back(prog(t, t0 + 2.4, 0.4))
            cv2.line(img, (int(_GX - 80 * k), int(700 - 80 * k)), (int(_GX + 80 * k), int(700 + 80 * k)), RED_, 14, cv2.LINE_AA)
            cv2.line(img, (int(_GX - 80 * k), int(700 + 80 * k)), (int(_GX + 80 * k), int(700 - 80 * k)), RED_, 14, cv2.LINE_AA)
    if mode == "duke":
        a = ease_out(prog(t, t0 + 0.3, 0.4))
        cv2.circle(img, (_GX, _RAIL_Y), 110, YELLOW, 4, cv2.LINE_AA)
        label(img, "PUENTE", _GX, _RAIL_Y + 150, a, 44, YELLOW)
        a2 = ease_out(prog(t, t0 + 1.2, 0.4))
        cv2.circle(img, (_DUKE_X, _RAIL_Y), 110, RED_, 4, cv2.LINE_AA)
        label(img, "CRUCE A NIVEL", _DUKE_X, _RAIL_Y + 150, a2, 44, RED_)
        k = ease_io(prog(t, t0 + 2.0, 1.5))
        pts = partial_line(np.array([[_GX + 120, _RAIL_Y - 120], [_DUKE_X - 120, _RAIL_Y - 120]], np.float64), k)
        aa_poly(img, pts, WHITE, 4)
        label(img, "A POCOS PASOS", (_GX + _DUKE_X) / 2, _RAIL_Y - 160, ease_out(prog(t, t0 + 3.0, 0.4)), 44, WHITE)
    if title:
        label(img, title, W / 2, H - 70, ease_out(prog(t, t0, 0.4)), 50, WHITE, box=(18, 18, 20))
    _tag(img, "ESQUEMA · SIN ESCALA")
    return img


def led_sign(t, dur, on_t=1.0, count=True, sub="DEMASIADO ALTO, GIRE"):
    """The OVERHEIGHT MUST TURN sign: black, then it lights up; the light turns red and 50 s start counting down."""
    img = background("dark_grid", t)
    x0, y0, x1, y1 = 260, 220, 1340, 700
    cv2.rectangle(img, (x0 - 20, y0 - 20), (x1 + 20, y1 + 20), (70, 72, 78), -1)
    cv2.rectangle(img, (x0, y0), (x1, y1), (8, 8, 8), -1)
    on = t >= on_t
    rng = np.random.default_rng(5)
    for yy in range(y0 + 14, y1, 22):     # dot-matrix texture
        for xx in range(x0 + 14, x1, 22):
            cv2.circle(img, (xx, yy), 3, (26, 22, 18), -1)
    if on:
        fl = 1.0 if (t - on_t) > 0.4 else (int((t - on_t) * 20) % 2)
        if fl:
            label(img, "OVERHEIGHT", (x0 + x1) / 2, (y0 + y1) / 2 - 80, 1.0, 150, (255, 160, 40))
            label(img, "MUST TURN", (x0 + x1) / 2, (y0 + y1) / 2 + 90, 1.0, 150, (255, 160, 40))
    _traffic_light(img, 1580, 450, "red" if on else "green", 2.6)
    if on and count:
        left = max(0.0, 50 - (t - on_t) * 1.0)
        label(img, f"{int(math.ceil(left))} S", 1580, 860, 1.0, 90, RED_, box=(18, 18, 20))
    if on and sub:
        label(img, sub, (x0 + x1) / 2, 820, ease_out(prog(t, on_t + 0.6, 0.4)), 56, WHITE, box=(18, 18, 20))
    _tag(img, "RECREACIÓN")
    return img


def jacks(t, dur, t0=0.3, mode="lift", n=12):
    """2019: the deck rises on 12 hydraulic jacks (8 in); then the step between deck and track, filled with ballast."""
    img = background("dark_grid", t)
    gy = 860
    fill_poly(img, np.array([[0, gy], [W, gy], [W, H], [0, H]], np.float64), (60, 58, 54))
    rise = 8 / 12 * 90 * (ease_io(prog(t, t0 + 0.6, 3.0)) if mode == "lift" else 1.0)   # exaggerated scale: 90 px per ft
    dx0, dx1 = 560, 1360
    dy = 520 - rise
    # abutments
    for x in (dx0 - 80, dx1):
        cv2.rectangle(img, (x, 540), (x + 80, gy), CONC, -1)
    # jacks under the deck ends
    for i in range(n):
        side = i % 2
        x = (dx0 - 70 + (i // 2) * 12) if side == 0 else (dx1 + 10 + (i // 2) * 12)
        cv2.rectangle(img, (x, int(dy + 40)), (x + 8, 540), (220, 170, 40), -1)
    # deck
    cv2.rectangle(img, (dx0 - 70, int(dy)), (dx1 + 70, int(dy + 40)), STEEL, -1)
    cv2.rectangle(img, (dx0 - 70, int(dy) - 22), (dx1 + 70, int(dy)), BALLAST, -1)
    cv2.line(img, (dx0 - 70, int(dy) - 30), (dx1 + 70, int(dy) - 30), (200, 200, 206), 6)
    # approach track on each side (embankment), at the old level
    ty = 520 - 30
    if mode in ("lift", "step"):
        for xa, xb in ((0, dx0 - 70), (dx1 + 70, W)):
            cv2.rectangle(img, (xa, ty + 8), (xb, gy), (82, 74, 62), -1)
            cv2.line(img, (xa, ty), (xb, ty), (200, 200, 206), 6)
        if rise > 6:
            for xs in (dx0 - 70, dx1 + 70):
                cv2.line(img, (xs, ty), (xs, int(dy) - 30), RED_, 4)
            label(img, "ESCALÓN: SACA AL TREN DE LOS RIELES", W / 2, 250, ease_out(prog(t, t0 + 3.4, 0.4)) if mode == "lift" else 1.0, 52, RED_, box=(18, 18, 20))
    if mode == "ballast":
        k = ease_io(prog(t, t0 + 0.3, 2.4))
        for side in (-1, 1):
            xs = dx0 - 70 if side < 0 else dx1 + 70
            L = 520
            xe = xs + side * L
            new_y_start = int(dy) - 30
            pts = np.array([[xs, new_y_start + 8], [xe, ty + 8], [xe, gy], [xs, gy]], np.float64)
            fill_poly(img, pts, (82, 74, 62))
            ramp = np.array([[xs, new_y_start + 8], [xe, ty + 8], [xe, ty + 8 + 30 * (1 - k)], [xs, new_y_start + 8 + (ty - new_y_start) * (1 - k)]], np.float64)
            fill_poly(img, ramp, (150, 136, 112))
            yline = lerp(ty, new_y_start, k)
            cv2.line(img, (xs, int(yline)), (int(xe), ty), (200, 200, 206), 6, cv2.LINE_AA)
            far = (0, xe) if side < 0 else (xe, W)
            cv2.rectangle(img, (int(far[0]), ty + 8), (int(far[1]), gy), (82, 74, 62), -1)
            cv2.line(img, (int(far[0]), ty), (int(far[1]), ty), (200, 200, 206), 6)
        label(img, "BALASTO NUEVO: LA VÍA SUBE HASTA EMPAREJAR", W / 2, 250, ease_out(prog(t, t0 + 0.4, 0.4)), 52, GOLD, box=(18, 18, 20))
    label(img, f"{n} GATOS HIDRÁULICOS · 55 T CADA UNO", W / 2, 140, ease_out(prog(t, t0 + 0.2, 0.4)), 54, GOLD, box=(18, 18, 20))
    # the rise dimension
    if rise > 2:
        _arrow(img, dx1 + 160, 520, 520 - rise if rise > 30 else 520 - 30, YELLOW, 4)
        label(img, "+8 PULGADAS · ≈ 20 CM", dx1 + 190, 470 - rise / 2, 1.0, 46, YELLOW, anchor="l", box=(18, 18, 20))
    _tag(img, "ESQUEMA · ALTURAS EXAGERADAS")
    return img


def grade(t, dur, t0=0.3, mode="ok", title=None):
    """Track profile from the Gregson bridge down to the Duke Street crossing (heights exaggerated).
    mode: ok (8 in) · hump (22 in) · ramp (parking-ramp analogy)"""
    img = background("dark_grid", t)
    gy = 820
    x_br, x_duke = 360, 1560
    cv2.line(img, (0, gy), (W, gy), (110, 110, 110), 4)
    fill_poly(img, np.array([[0, gy], [W, gy], [W, H], [0, H]], np.float64), (52, 50, 48))
    ex = 26.0   # px per inch (exaggerated)
    base_h = 160
    def prof(raise_in):
        h0 = base_h + raise_in * ex
        xs = np.linspace(x_br, x_duke, 60)
        ys = gy - 40 - (h0 - (xs - x_br) / (x_duke - x_br) * (h0 - 0))
        return np.column_stack([np.concatenate([[0], xs, [W]]), np.concatenate([[gy - 40 - h0], ys, [gy - 40]])])
    if mode == "ramp":
        # car park: upper floor raised, the ramp gets steeper
        k = ease_io(prog(t, t0 + 0.8, 2.0))
        h1 = lerp(220, 340, k)
        cv2.rectangle(img, (0, int(gy - h1)), (520, int(gy - h1 + 30)), CONC, -1)
        ramp = np.array([[520, gy - h1], [1400, gy], [1400, gy + 6], [520, gy - h1 + 30]], np.float64)
        fill_poly(img, ramp, CONC)
        ang = math.degrees(math.atan2(h1, 880))
        label(img, f"PENDIENTE {ang:.0f}°", 980, gy - h1 / 2 - 60, 1.0, 50, YELLOW if k < 0.5 else RED_, box=(18, 18, 20))
        label(img, "SUBES EL PISO DE ARRIBA: LA RAMPA SE EMPINA", W / 2, 140, ease_out(prog(t, t0, 0.4)), 54, WHITE, box=(18, 18, 20))
        _tag(img, "ESQUEMA")
        return img
    p0 = prof(0)
    aa_poly(img, p0, (110, 110, 116), 3)
    r = 8 if mode == "ok" else 22
    k = ease_io(prog(t, t0 + 0.6, 2.2))
    p1 = prof(r * k)
    aa_poly(img, p1, (200, 200, 206) if mode == "ok" else RED_, 6)
    cv2.rectangle(img, (x_br - 120, int(p1[1][1])), (x_br + 120, gy), STEEL_DK, 2)
    label(img, "PUENTE DE GREGSON", x_br, gy + 50, 1.0, 40, WHITE)
    label(img, "CRUCE DE DUKE ST", x_duke, gy + 50, 1.0, 40, WHITE)
    cv2.rectangle(img, (x_duke - 70, gy - 46), (x_duke + 70, gy - 30), (90, 90, 96), -1)
    if mode == "ok":
        label(img, "+8 PULGADAS: LA PENDIENTE AGUANTA", W / 2, 140, ease_out(prog(t, t0 + 1.8, 0.4)), 54, GREEN, box=(18, 18, 20))
    else:
        label(img, "+14 PULGADAS MÁS: DEMASIADO EMPINADO", W / 2, 140, ease_out(prog(t, t0 + 1.6, 0.4)), 54, RED_, box=(18, 18, 20))
        # the hump at Duke Street and a low car scraping
        if k > 0.7:
            a = ease_out(prog(t, t0 + 2.4, 0.4))
            cv2.ellipse(img, (x_duke, gy - 40), (150, 40), 0, 180, 360, RED_, 6, cv2.LINE_AA)
            label(img, "JOROBA", x_duke, gy - 130, a, 52, RED_)
            cv2.rectangle(img, (x_duke - 260, gy - 100), (x_duke - 130, gy - 50), (80, 120, 200), -1)
            if int(t * 10) % 2:
                _sparks(img, x_duke - 140, gy - 46, t, 12)
    _tag(img, "ESQUEMA · ALTURAS EXAGERADAS")
    return img


def owner(t, dur, t0=0.3):
    img = background("dark_grid", t)
    items = [("EL PUENTE", 0.0), ("LA VÍA", 0.35), ("LA TIERRA", 0.7)]
    for i, (txt, d) in enumerate(items):
        a = ease_out(prog(t, t0 + d, 0.4))
        x = 420 + i * 540
        cv2.rectangle(img, (int(x - 220), 300), (int(x + 220), 540), (30, 32, 38), -1)
        cv2.rectangle(img, (int(x - 220), 300), (int(x + 220), 540), STEEL_HI, 3)
        label(img, txt, x, 400, a, 66, WHITE)
        label(img, "DEL ESTADO", x, 480, a, 44, YELLOW)
    label(img, "DESDE 1998 EL FERROCARRIL ES 100 % DEL ESTADO", W / 2, 160, ease_out(prog(t, t0 - 0.1, 0.4)), 58, WHITE, box=(18, 18, 20))
    a = ease_out(prog(t, t0 + 1.4, 0.4))
    label(img, "DURHAM: CARTELES SÍ · TOCAR EL PUENTE, NO", W / 2, 720, a, 64, RED_, box=(18, 18, 20))
    _tag(img, "ESQUEMA")
    return img


def invoice(t, dur, t0=0.3, stamp_t=None):
    """Rental truck damage bill (recreation)."""
    img = background("dark_grid", t)
    x0, y0, x1, y1 = 540, 120, 1380, 1000
    k = ease_out(prog(t, t0, 0.5))
    cv2.rectangle(img, (x0, int(y0 + (1 - k) * 200)), (x1, int(y1 + (1 - k) * 200)), (236, 232, 222), -1)
    oy = (1 - k) * 200
    label(img, "ALQUILER DE CAMIÓN · DAÑOS", W / 2, y0 + 80 + oy, k, 54, (30, 30, 30))
    rows = [("GRÚA", "$ 450"), ("TECHO DEL CAJÓN", "$ 6.800"), ("CARGA DAÑADA", "$ 1.900"), ("DÍAS SIN EL CAMIÓN", "$ 1.200")]
    for i, (a_, b_) in enumerate(rows):
        a = ease_out(prog(t, t0 + 0.4 + i * 0.25, 0.3))
        y = y0 + 230 + i * 110 + oy
        label(img, a_, x0 + 60, y, a, 46, (40, 40, 40), anchor="l")
        label(img, b_, x1 - 60, y, a, 46, (40, 40, 40), anchor="r")
        cv2.line(img, (x0 + 50, int(y + 44)), (x1 - 50, int(y + 44)), (190, 186, 176), 2)
    st = stamp_t if stamp_t is not None else t0 + 1.8
    if t >= st:
        s = ease_back(prog(t, st, 0.35))
        label(img, "EL SEGURO NO CUBRE EL TECHO", W / 2, 840 + oy, 1.0, int(60 * max(0.4, s)), RED_)
    label(img, "CIFRAS ILUSTRATIVAS", W / 2, y1 - 40 + oy, k * 0.8, 30, (120, 120, 120))
    _tag(img, "RECREACIÓN")
    return img


def tally(t, dur, t0=0.3, n0=0, n1=157, since="DESDE 2008", note=None):
    img = background("dark_grid", t)
    k = ease_out(prog(t, t0, 2.0))
    n = int(round(lerp(n0, n1, k)))
    label(img, f"{n}", W / 2, 420, 1.0, 300, YELLOW)
    label(img, "CHOQUES GRABADOS", W / 2, 640, 1.0, 70, WHITE)
    label(img, since, W / 2, 730, 1.0, 50, GREY)
    # little trucks filling a strip
    shown = min(n, 200)
    for i in range(shown):
        x = 120 + (i % 50) * 34
        y = 840 + (i // 50) * 30
        cv2.rectangle(img, (x, y), (x + 24, y + 16), (220, 220, 214), -1)
        cv2.line(img, (x, y), (x + 24, y), RED_, 3)
    if note:
        label(img, note, W / 2, 140, ease_out(prog(t, t0 + 1.2, 0.4)), 54, WHITE, box=(18, 18, 20))
    return img


def timeline(t, dur, t0=0.3, mark=None, items=None):
    items = items or [("1940", "SE CONSTRUYE"), ("1956", "1.ª FOTO DE UN CAMIÓN ATORADO"), ("1973", "NORMA: 14 PIES"),
                      ("1998", "EL ESTADO, DUEÑO"), ("2008", "LA CÁMARA DE HENN"), ("2016", "EL LÁSER"), ("2019", "+8 PULGADAS"),
                      ("2026", "≈ 190 CHOQUES")]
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
        label(img, yr, x, y - 70 if up else y + 70, a, 80 if hl else 64, col)
        words_ = txt.split()
        line1 = " ".join(words_[: (len(words_) + 1) // 2])
        line2 = " ".join(words_[(len(words_) + 1) // 2:])
        yy = y - 150 if up else y + 150
        label(img, line1, x, yy - 24, a * (1 if hl else 0.85), 40, col if hl else WHITE)
        if line2:
            label(img, line2, x, yy + 22, a * (1 if hl else 0.85), 40, col if hl else WHITE)
    return img


def houston(t, dur, t0=0.3):
    img = background("dark_grid", t)
    base, ppf = 900, 44.0
    for i, (name, ft, col) in enumerate((("DURHAM", 12 + 4 / 12, YELLOW), ("HOUSTON · I-10", 14.25, WHITE))):
        x = 620 + i * 680
        a = ease_out(prog(t, t0 + i * 0.4, 0.5))
        h = ft * ppf * a
        cv2.rectangle(img, (int(x - 220), int(base - h - 40)), (int(x + 220), int(base - h)), STEEL_HI, -1)
        _arrow(img, x, base - h + 6, base - 6, col, 4)
        label(img, _ft(ft), x + 30, base - h / 2, a, 60, col, anchor="l", box=(18, 18, 20))
        label(img, name, x, base + 50, a, 50, WHITE)
    cv2.line(img, (200, base), (1720, base), (150, 150, 150), 3)
    a = ease_out(prog(t, t0 + 1.3, 0.4))
    label(img, "2025: 72 GOLPES EN HOUSTON", W / 2, 120, a, 66, RED_, box=(18, 18, 20))
    _tag(img, "ESQUEMA · A ESCALA")
    return img


def gps_phone(img, t, dur, t0=0.2, txt="SIGA RECTO", dist="400 M", x=1500, y=560, s=1.0):
    """Overlay: a phone on the dashboard with a navigation arrow straight on (drawn over a driving clip)."""
    a = ease_out(prog(t, t0, 0.4))
    if a <= 0:
        return
    w, h = int(300 * s), int(560 * s)
    ov = img.copy()
    cv2.rectangle(ov, (x - w // 2, y - h // 2), (x + w // 2, y + h // 2), (16, 16, 18), -1)
    cv2.rectangle(ov, (x - w // 2 + 14, y - h // 2 + 40), (x + w // 2 - 14, y + h // 2 - 40), (40, 52, 60), -1)
    for k in range(6):
        yy = y - h // 2 + 80 + k * 70
        cv2.line(ov, (x - w // 2 + 20, yy), (x + w // 2 - 20, yy + 20), (70, 84, 92), 3)
    cv2.line(ov, (x, y + h // 2 - 70), (x, y - h // 2 + 110), (60, 140, 255), 22)
    pts = np.array([[x - 50, y - h // 2 + 150], [x, y - h // 2 + 80], [x + 50, y - h // 2 + 150]], np.int32)
    cv2.fillPoly(ov, [pts], (60, 140, 255))
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)
    label(img, txt, x, y + h // 2 - 120, a, 44, WHITE, box=(30, 90, 200))
    label(img, dist, x, y - h // 2 + 190, a, 40, WHITE)


def gap(t, dur, t0=0.3):
    """North Carolina allows 13'6\"..14' without a permit; the sign says 12'4\": the 1'8\" gap."""
    return truck_heights(t, dur, t0, bars=(("CARTEL 2019", 12 + 4 / 12, YELLOW), ("CAMIÓN LEGAL", 14.0, WHITE)),
                         title="LA LEY Y EL PUENTE NO SE PONEN DE ACUERDO", gap_from=(12 + 4 / 12, 14.0, "1' 8\" · 51 CM"))


# ------------------------------------------------------------------ downtown Durham, drawn from The National Map lines
import json as _json
import os as _os

_MAPD = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets", "map", "pa")
_R = 6378137.0
BRIDGE_LL = (-78.91013, 35.99911)
DUKE_LL = (-78.90880, 35.99834)
_DUR = {}


def _merc(lon, lat):
    return _R * math.radians(lon), _R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def _dur_data():
    if _DUR:
        return _DUR
    streets, rails = [], []
    for fn, lvl in (("r_30.geojson", 2), ("r_31.geojson", 1), ("r_32.geojson", 0)):
        p = _os.path.join(_MAPD, fn)
        if not _os.path.exists(p):
            continue
        for f in _json.load(open(p))["features"]:
            g = f["geometry"]
            if not g:
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                streets.append((f["properties"].get("name") or "", lvl, np.array([_merc(*q[:2]) for q in ln])))
    p = _os.path.join(_MAPD, "r_38.geojson")
    if _os.path.exists(p):
        for f in _json.load(open(p))["features"]:
            g = f["geometry"]
            if g:
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    rails.append(np.array([_merc(*q[:2]) for q in ln]))
    _DUR.update(streets=streets, rails=rails)
    return _DUR


def durham(t, dur, cams=((0, -78.9085, 35.9985, 1.6),), hl=("S Gregson St", "N Gregson St"), pins=(), labels=(), route=None,
           title=None, t0=0.3):
    """Street map of downtown Durham. cams = [(t, lon, lat, metres per pixel)]; hl = street names drawn in yellow;
    pins = [(t, (lon, lat), text, side, color)]; labels = [(t, (lon, lat), text, size, color)]; route = (t, [(lon,lat)...], color)."""
    d = _dur_data()
    img = np.full((H, W, 3), (22, 23, 27), np.uint8)
    # camera
    ts = [c[0] for c in cams]
    k = 0
    while k < len(cams) - 2 and t > cams[k + 1][0]:
        k += 1
    c0, c1 = cams[k], cams[min(k + 1, len(cams) - 1)]
    u = ease_io(prog(t, c0[0], max(1e-3, c1[0] - c0[0]))) if c1 is not c0 else 0.0
    lon = lerp(c0[1], c1[1], u)
    lat = lerp(c0[2], c1[2], u)
    mpp = math.exp(lerp(math.log(c0[3]), math.log(c1[3]), u))
    cx, cy = _merc(lon, lat)

    def scr(P):
        return np.column_stack([(P[:, 0] - cx) / mpp + W / 2, (cy - P[:, 1]) / mpp + H / 2])
    # blocks feel: faint grid of all streets, then highlighted ones
    for name, lvl, P in d["streets"]:
        q = scr(P)
        if (q[:, 0].max() < -50) or (q[:, 0].min() > W + 50) or (q[:, 1].max() < -50) or (q[:, 1].min() > H + 50):
            continue
        wv = max(2, int((7 + 3 * lvl) * 1.6 / mpp))
        aa_poly(img, q, (58, 60, 68), wv)
    for name, lvl, P in d["streets"]:
        if name in hl:
            q = scr(P)
            wv = max(4, int(14 * 1.6 / mpp))
            aa_poly(img, q, (236, 190, 70), wv)
    for P in d["rails"]:
        q = scr(P)
        aa_poly(img, q, (150, 140, 120), max(5, int(16 * 1.6 / mpp)))
        aa_poly(img, q, (230, 230, 236), 2)
    if route is not None:
        rt, pts, col = route
        kk = ease_io(prog(t, rt, 1.6))
        q = scr(np.array([_merc(*p) for p in pts]))
        aa_poly(img, partial_line(q, kk), col, 10)
    for (lt, ll, txt, size, col) in labels:
        a = ease_out(prog(t, lt, 0.4))
        x, y = scr(np.array([_merc(*ll)]))[0]
        label(img, txt, x, y, a, size, col, box=(18, 18, 20))
    for (pt, ll, txt, side, col) in pins:
        a = ease_out(prog(t, pt, 0.4))
        if a <= 0:
            continue
        x, y = scr(np.array([_merc(*ll)]))[0]
        r = int(16 + 8 * math.sin(t * 5) ** 2)
        cv2.circle(img, (int(x), int(y)), r + 8, col, 3, cv2.LINE_AA)
        cv2.circle(img, (int(x), int(y)), 10, col, -1, cv2.LINE_AA)
        dx = {"r": 40, "l": -40, "t": 0, "b": 0}[side]
        dy = {"r": 0, "l": 0, "t": -60, "b": 60}[side]
        label(img, txt, x + dx, y + dy, a, 46, col, anchor={"r": "l", "l": "r", "t": "c", "b": "c"}[side], box=(18, 18, 20))
    if title:
        label(img, title, W / 2, 90, ease_out(prog(t, t0, 0.4)), 56, WHITE, box=(18, 18, 20))
    label(img, "MAPA: THE NATIONAL MAP (USGS)", 40, H - 40, 0.75, 26, GREY, anchor="l")
    return img


def pencil(t, dur, t0=0.3, cost=True):
    """8 inches ≈ 20 cm ≈ a new pencil (and it cost half a million dollars)."""
    img = background("dark_grid", t)
    k = ease_out(prog(t, t0, 0.8))
    x0, y = 560, 520
    L = 800 * k
    cv2.rectangle(img, (x0, y - 34), (int(x0 + L * 0.86), y + 34), (236, 190, 70), -1)
    cv2.rectangle(img, (x0 - 40, y - 34), (x0, y + 34), (230, 140, 150), -1)
    cv2.rectangle(img, (x0, y - 34), (x0 + 26, y + 34), (190, 190, 196), -1)
    if k > 0.9:
        tip = np.array([[x0 + 688, y - 34], [x0 + 800, y], [x0 + 688, y + 34]], np.float64)
        fill_poly(img, tip, (232, 200, 160))
        fill_poly(img, np.array([[x0 + 770, y - 10], [x0 + 800, y], [x0 + 770, y + 10]], np.float64), (40, 40, 40))
    for i in range(9):
        x = x0 + i * 100
        cv2.line(img, (x, y + 70), (x, y + 100 if i % 4 else y + 120), WHITE, 3)
    label(img, "8 PULGADAS ≈ 20 CM", W / 2, 300, ease_out(prog(t, t0 + 0.6, 0.4)), 90, YELLOW)
    label(img, "MÁS O MENOS UN LÁPIZ NUEVO", W / 2, 720, ease_out(prog(t, t0 + 1.0, 0.4)), 56, WHITE)
    if cost:
        a = ease_back(prog(t, t0 + 2.0, 0.4))
        if a > 0:
            label(img, "$ 500.000", W / 2, 860, 1.0, int(110 * max(0.3, a)), RED_, box=(18, 18, 20))
    return img


def fewer(t, dur, t0=0.3):
    """4 of every 10 vehicles no longer pass through Gregson."""
    img = background("dark_grid", t)
    for i in range(10):
        x = 260 + i * 156
        a = ease_out(prog(t, t0 + i * 0.08, 0.3))
        gone = i >= 6 and t > t0 + 1.4
        col = (70, 72, 78) if gone else (226, 226, 220)
        cv2.rectangle(img, (x - 50, 470), (x + 40, 560), col, -1) if a > 0 else None
        cv2.rectangle(img, (x + 40, 500), (x + 66, 560), (60, 92, 140) if not gone else (60, 62, 66), -1) if a > 0 else None
        for wx in (x - 30, x + 40):
            cv2.circle(img, (wx, 566), 14, (22, 22, 24), -1, cv2.LINE_AA) if a > 0 else None
        if gone:
            cv2.line(img, (x - 60, 450), (x + 76, 590), RED_, 6, cv2.LINE_AA)
    label(img, "POR GREGSON PASAN 4 DE CADA 10 VEHÍCULOS MENOS", W / 2, 260, ease_out(prog(t, t0 + 1.4, 0.4)), 60, YELLOW, box=(18, 18, 20))
    label(img, "LA PANDEMIA · UNA AUTOPISTA NUEVA", W / 2, 760, ease_out(prog(t, t0 + 2.0, 0.4)), 50, WHITE)
    return img


def checklist(t, dur, t0=0.3, items=("8 PULGADAS MÁS", "CARTEL NUEVO", "LÁSER", "SEMÁFORO", "VIGA RECIÉN PUESTA"), title="NOVIEMBRE DE 2019",
              foot=None):
    img = background("dark_grid", t)
    label(img, title, W / 2, 140, ease_out(prog(t, t0 - 0.2, 0.4)), 64, WHITE, box=(18, 18, 20))
    for i, it in enumerate(items):
        a = ease_out(prog(t, t0 + i * 0.35, 0.3))
        y = 300 + i * 120
        cv2.rectangle(img, (560, y - 36), (632, y + 36), GREEN if a > 0.5 else (80, 80, 80), 4)
        if a > 0.5:
            aa_poly(img, np.array([[574, y], [592, y + 22], [622, y - 26]], np.float64), GREEN, 8)
        label(img, it, 680, y - 4, a, 64, WHITE, anchor="l")
    if foot:
        label(img, foot, W / 2, H - 110, ease_out(prog(t, t0 + len(items) * 0.35 + 0.3, 0.4)), 58, YELLOW, box=(18, 18, 20))
    return img


def sewer(t, dur, t0=0.3):
    """Under Gregson Street runs a sewer almost a century old: lowering the street would mean moving it."""
    img = gregson(t, dur, mode="static", t0=t0, dims=False, tag="ESQUEMA")
    a = ease_out(prog(t, t0 + 0.5, 0.5))
    cv2.rectangle(img, (0, GY + 4), (W, H), (40, 34, 30), -1)
    cy = GY + 70
    cv2.rectangle(img, (0, cy - 46), (W, cy + 46), (110, 100, 88), -1)
    cv2.rectangle(img, (0, cy - 34), (W, cy + 34), (60, 56, 50), -1)
    label(img, "COLECTOR DE AGUAS NEGRAS · CASI UN SIGLO", W / 2, cy - 2, a, 46, YELLOW)
    label(img, "¿Y BAJAR LA CALLE? TAMPOCO", W / 2, 110, ease_out(prog(t, t0, 0.4)), 62, WHITE, box=(18, 18, 20))
    return img


def bars2(t, dur, t0=0.3, a_lbl="ANTES DE LA OBRA", b_lbl="DESPUÉS", b_frac=0.5, title="SEGÚN EL ESTADO: LOS GOLPES BAJARON A LA MITAD"):
    img = background("dark_grid", t)
    base = 900
    for i, (lb, fr_) in enumerate(((a_lbl, 1.0), (b_lbl, b_frac))):
        a = ease_out(prog(t, t0 + i * 0.5, 0.7))
        x = 700 + i * 520
        h = 520 * fr_ * a
        cv2.rectangle(img, (x - 130, int(base - h)), (x + 130, base), RED_ if i == 0 else GOLD, -1)
        label(img, lb, x, base + 50, a, 48, WHITE)
    label(img, title, W / 2, 140, ease_out(prog(t, t0 + 1.0, 0.4)), 58, WHITE, box=(18, 18, 20))
    return img

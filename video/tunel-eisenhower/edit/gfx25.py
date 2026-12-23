"""Village Creek (Arlington, Texas, 1885): diagrams drawn in code for this episode.

Side section of the crossing (Fort Worth on the left, Dallas on the right), a schematic plan of the crossing,
the train, and a few cards. The 4-4-0 drawing and the small helpers come from gfx9 (Kiowa Creek)."""
import math

import cv2
import numpy as np

from engine import H, RED, W, WHITE, YELLOW, clamp, ease_in, ease_io, ease_out, lerp, prog
from gfx2 import GREY, aa_poly, fill_poly, label, partial_line
from gfx9 import _blend, _grad, _poly, _rain, _wheel, _xf
from gfx9 import loco as loco9

TAG = "RECREACIÓN · ESQUEMA"

# ---------------------------------------------------------------- colours
SKY_RAIN = ((58, 66, 78), (118, 124, 132))
SKY_DAY = ((92, 128, 166), (182, 196, 204))
SKY_DUSK = ((40, 44, 58), (96, 92, 98))
TREE = (40, 56, 38)
TREE_HI = (58, 78, 50)
SOIL = (88, 72, 54)
SOIL_DK = (64, 52, 40)
MUD = (104, 84, 60)
MUD_DK = (74, 60, 44)
CREEK = (150, 116, 72)
CREEK_HI = (204, 176, 128)
FAR = (46, 40, 34)
TIMBER = (150, 112, 70)
TIMBER_DK = (104, 76, 46)
PROP = (200, 172, 118)
ROT = (60, 46, 34)
STEEL = (118, 124, 132)
CONC = (164, 162, 156)
CONC_DK = (120, 118, 112)
ORANGE = (236, 128, 40)
CYAN = (110, 190, 230)

# ---------------------------------------------------------------- section geometry (px)
RY = 430                     # top of rail
GB = RY + 12                 # ground on both banks
CL0, CL1, CR1, CR0 = 560, 700, 1230, 1370   # channel: left bank top/toe, right bank toe/top
BED = 770                    # creek bed
BX0, BX1 = 520, 1410         # the 1885 wooden bridge: 70 ft
VPF = (BED - RY) / 20.0      # ~17 px per foot vertically (rails 20 ft above the bed)
LV16 = BED - 16 * VPF        # 16 ft of water = 4 ft under the rails
LOW = BED - 64               # normal summer level
BENTS = np.linspace(BX0 + 60, BX1 - 60, 7)
PROPS = (BENTS[:-1] + BENTS[1:]) / 2
TS = 0.55                    # train scale in the section


def gy(x, shift=0.0):
    """Ground / creek-bed profile. shift moves the channel sideways (the creek wandering over the years)."""
    xa = np.atleast_1d(np.asarray(x, np.float64))
    a0, a1, b1, b0 = CL0 + shift, CL1 + shift, CR1 + shift, CR0 + shift
    y = np.full_like(xa, GB)
    m = (xa > a0) & (xa < a1)
    k = (xa[m] - a0) / (a1 - a0)
    y[m] = GB + (BED - GB) * (0.5 - 0.5 * np.cos(np.pi * k))
    m = (xa >= a1) & (xa <= b1)
    y[m] = BED + 6 * np.sin(xa[m] / 37.0)
    m = (xa > b1) & (xa < b0)
    k = (b0 - xa[m]) / (b0 - b1)
    y[m] = GB + (BED - GB) * (0.5 - 0.5 * np.cos(np.pi * k))
    return y if np.ndim(x) else float(y[0])


def _tag(img, txt=TAG, a=0.75):
    label(img, txt, W - 210, H - 44, a, 30, GREY)


def _title(img, txt, t, t0=0.2, col=WHITE, y=118, size=58, t1=None, dur=None):
    a = ease_out(prog(t, t0, 0.4))
    if t1 is not None:
        a *= 1 - prog(t, t1, 0.3)
    if a > 0.01:
        label(img, txt, W / 2, y, a, size, col)


def _trees(img, seed=3, shift=0.0, dim=1.0):
    rng = np.random.default_rng(seed)
    for _ in range(46):
        x = rng.uniform(-60, W + 60)
        r = rng.uniform(40, 95)
        y = RY - rng.uniform(40, 90)
        c = tuple(int(v * dim * rng.uniform(0.85, 1.1)) for v in TREE)
        cv2.circle(img, (int(x), int(y)), int(r), c, -1, cv2.LINE_AA)
    for _ in range(30):
        x = rng.uniform(-60, W + 60)
        r = rng.uniform(25, 55)
        y = RY - rng.uniform(60, 120)
        cv2.circle(img, (int(x), int(y)), int(r), tuple(int(v * dim) for v in TREE_HI), -1, cv2.LINE_AA)


def _bg(sky="rain", shift=0.0, mud_rise=0.0, dim=1.0):
    top, bot = {"rain": SKY_RAIN, "day": SKY_DAY, "dusk": SKY_DUSK}[sky]
    img = _grad(top, bot)
    _trees(img, dim=dim * (0.8 if sky == "rain" else 1.0))
    cv2.rectangle(img, (0, GB - 4), (W, H), tuple(int(c * dim) for c in FAR), -1)
    xs = np.linspace(0, W, 400)
    g = gy(xs, shift)
    fill_poly(img, np.vstack([np.stack([xs, g], 1), [[W, H], [0, H]]]), tuple(int(c * dim) for c in SOIL))
    # soft mud under the channel, in layers
    for i in range(6):
        yy = g + 40 + i * 46 + 6 * np.sin(xs / (70 + 11 * i) + i)
        m = g > GB + 30
        if m.sum() > 2:
            aa_poly(img, np.stack([xs[m], yy[m]], 1), tuple(int(c * dim) for c in (MUD if i % 2 else MUD_DK)), 3)
    if mud_rise > 0:
        top_ = np.minimum(g, BED - mud_rise + 5 * np.sin(xs / 29.0))
        m = g > BED - mud_rise - 2
        if m.sum() > 2:
            pts = np.vstack([np.stack([xs[m], top_[m]], 1), np.stack([xs[m][::-1], g[m][::-1] + 2], 1)])
            fill_poly(img, pts, tuple(int(c * dim) for c in MUD))
    # grass line on the banks
    for x0, x1 in ((0, CL0 + shift + 20), (CR0 + shift - 20, W)):
        gx = np.linspace(x0, x1, 80)
        aa_poly(img, np.stack([gx, gy(gx, shift) - 2], 1), tuple(int(c * dim) for c in (78, 96, 56)), 6)
    return img


def _water(img, level, t, col=CREEK, a=0.86, shift=0.0, hi=CREEK_HI, logs=0, seed=0, x0=0, x1=W):
    xs = np.linspace(x0, x1, 360)
    g = gy(xs, shift)
    m = g > level
    if m.sum() < 2:
        return
    sx, sg = xs[m], g[m]
    surf = level + 4 * np.sin(sx / 31.0 + t * 4) + 2 * np.sin(sx / 9.0 - t * 6)
    layer = img.copy()
    fill_poly(layer, np.vstack([np.stack([sx, surf], 1), np.stack([sx[::-1], sg[::-1]], 1)]), col)
    _blend(img, layer, a)
    layer = img.copy()
    rng = np.random.default_rng(seed)
    for _ in range(int(len(sx) * 0.1)):
        x = rng.uniform(sx[0], sx[-1])
        y = rng.uniform(level + 10, float(gy(x, shift)) - 8)
        L = rng.uniform(30, 110)
        if y < float(gy(x, shift)) - 6:
            cv2.line(layer, (int(x), int(y)), (int(x + L), int(y)), hi, 2, cv2.LINE_AA)
    aa_poly(layer, np.stack([sx, surf], 1), hi, 3)
    _blend(img, layer, 0.5 * a)


def _rails(img, x0, x1, y=RY, a=1.0, ang_pts=None):
    tgt = img if a >= 0.999 else img.copy()
    for x in np.arange(x0 + 6, x1 - 4, 22):
        cv2.line(tgt, (int(x), int(y + 3)), (int(x + 12), int(y + 3)), (66, 52, 38), 7)
    cv2.line(tgt, (int(x0), int(y - 3)), (int(x1), int(y - 3)), (156, 156, 162), 4, cv2.LINE_AA)
    if tgt is not img:
        _blend(img, tgt, a)


def _seg_rail(img, p0, p1):
    """Rail and ties along an arbitrary segment (broken deck pieces)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = max(np.hypot(*d), 1)
    u = d / L
    for s in np.arange(6, L - 4, 22):
        q = p0 + u * s
        cv2.line(img, tuple((q + [0, 3]).astype(int)), tuple((q + u * 12 + [0, 3]).astype(int)), (66, 52, 38), 7)
    cv2.line(img, tuple((p0 - [0, 3]).astype(int)), tuple((p1 - [0, 3]).astype(int)), (156, 156, 162), 4, cv2.LINE_AA)


def _bridge(img, props=0.0, props_alive=None, rot=0.0, collapse=0.0, a=1.0, rails=True):
    """The wooden bridge. props: 0..1 how many temporary supports are in; props_alive: per-prop 0..1 (knocked away);
    rot: 0..1 rotten timbers highlighted; collapse: 0..1 the span gives way."""
    tgt = img if a >= 0.999 else img.copy()
    mid = (BENTS[1] + BENTS[2]) / 2
    if collapse <= 0:
        for i, bx in enumerate(BENTS):
            g = gy(bx)
            cv2.rectangle(tgt, (int(bx - 7), RY + 16), (int(bx + 7), int(g + 4)), TIMBER, -1)
            if rot > 0 and i in (1, 2, 4):
                for j in range(4):
                    yy = RY + 60 + j * 60
                    if yy < g - 10:
                        c = tuple(int(lerp(a_, b_, rot)) for a_, b_ in zip(TIMBER, ROT))
                        cv2.rectangle(tgt, (int(bx - 7), int(yy)), (int(bx + 7), int(yy + 30)), c, -1)
        for i in range(len(BENTS) - 1):
            a0, a1 = BENTS[i], BENTS[i + 1]
            g0, g1 = gy(a0), gy(a1)
            cv2.line(tgt, (int(a0), RY + 30), (int(a1), int(g1 - 30)), TIMBER_DK, 4, cv2.LINE_AA)
            cv2.line(tgt, (int(a1), RY + 30), (int(a0), int(g0 - 30)), TIMBER_DK, 4, cv2.LINE_AA)
        cv2.rectangle(tgt, (BX0 - 12, RY + 2), (BX1 + 12, RY + 18), (112, 82, 54), -1)
        # temporary supports
        n_in = props * len(PROPS)
        for i, px in enumerate(PROPS):
            k = clamp(n_in - i)
            if k <= 0:
                continue
            alive = 1.0 if props_alive is None else props_alive[i]
            if alive <= 0.01:
                continue
            g = gy(px)
            base = np.array([px, g + 2])
            top = np.array([px, RY + 18])
            ang = (1 - alive) * 0.9
            d = top - base
            c, s = math.cos(ang), math.sin(ang)
            top2 = base + [d[0] * c - d[1] * s, d[0] * s + d[1] * c]
            top2 = base + (top2 - base) * (0.4 + 0.6 * k)
            lay = tgt.copy()
            cv2.line(lay, tuple(base.astype(int)), tuple(top2.astype(int)), PROP, 12, cv2.LINE_AA)
            cv2.line(lay, tuple((base + [-20, 0]).astype(int)), tuple((base + [20, 0]).astype(int)), PROP, 8, cv2.LINE_AA)
            _blend(tgt, lay, alive)
        if rails:
            _rails(tgt, BX0 - 12, BX1 + 12)
    else:
        c = ease_in(collapse)
        brk = (BENTS[2] + BENTS[3]) / 2          # the span opens between the abutment and the 3rd bent
        L0 = np.array([BX0 - 12, RY + 10.0])
        hinge = np.array([BENTS[3], RY + 10.0])

        def rot_(p, o, ang):
            q = p - o
            cs, sn = math.cos(ang), math.sin(ang)
            return o + [q[0] * cs - q[1] * sn, q[0] * sn + q[1] * cs]
        pl = rot_(np.array([brk - 20, RY + 10.0]), L0, 1.05 * c)
        pr = rot_(np.array([brk + 20, RY + 10.0]), hinge, -0.75 * c)
        R1 = np.array([BX1 + 12, RY + 10.0])
        for p0, p1 in ((L0, pl), (pr, hinge), (hinge, R1)):
            v = p1 - p0
            n = np.array([-v[1], v[0]]) / max(np.hypot(*v), 1)
            quad = np.array([p0 - n * 8, p1 - n * 8, p1 + n * 8, p0 + n * 8])
            fill_poly(tgt, quad, (112, 82, 54))
            if rails:
                _seg_rail(tgt, p0 - n * 8 * np.sign(n[1] or 1), p1 - n * 8 * np.sign(n[1] or 1))
        for i, bx in enumerate(BENTS):
            g = gy(bx)
            base = np.array([bx, g + 4])
            if i >= 3:
                cv2.line(tgt, tuple(base.astype(int)), (int(bx), RY + 16), TIMBER, 12, cv2.LINE_AA)
                if i < len(BENTS) - 1:
                    a1 = BENTS[i + 1]
                    cv2.line(tgt, (int(bx), RY + 30), (int(a1), int(gy(a1) - 30)), TIMBER_DK, 4, cv2.LINE_AA)
                    cv2.line(tgt, (int(a1), RY + 30), (int(bx), int(g - 30)), TIMBER_DK, 4, cv2.LINE_AA)
                continue
            tip = (1.1 if i % 2 == 0 else -0.8) * c
            top = np.array([bx, RY + 16 + 180 * c])
            d = top - base
            cs, sn = math.cos(tip), math.sin(tip)
            top2 = base + [d[0] * cs - d[1] * sn, d[0] * sn + d[1] * cs]
            cv2.line(tgt, tuple(base.astype(int)), tuple(top2.astype(int)), TIMBER, 12, cv2.LINE_AA)
        rng = np.random.default_rng(11)
        for _ in range(int(26 * c)):
            x = rng.uniform(BX0 + 40, BENTS[3])
            y = lerp(RY + 20, gy(x) - 10, rng.uniform(0.3, 1.0) * c)
            a_ = rng.uniform(0, math.pi)
            L = rng.uniform(20, 60)
            cv2.line(tgt, (int(x), int(y)), (int(x + L * math.cos(a_)), int(y + L * math.sin(a_))), TIMBER_DK, 5, cv2.LINE_AA)
    if tgt is not img:
        _blend(img, tgt, a)


def _bank_rails(img, broken=False, x_end=None):
    """Track on both banks (beyond the bridge)."""
    _rails(img, 0, BX0 - 12 if x_end is None else x_end)
    _rails(img, BX1 + 12, W)


def _new_bridge(img, a=1.0, build=1.0, rails=True):
    """The 1929 steel and concrete bridge: concrete piers and abutments, steel girders."""
    tgt = img if a >= 0.999 else img.copy()
    for px in (NP0, NP1):
        g = gy(px)
        h = (g + 140 - (RY + 40)) * build
        cv2.rectangle(tgt, (int(px - 34), int(g + 140 - h)), (int(px + 34), int(g + 140)), CONC, -1)
        cv2.rectangle(tgt, (int(px - 60), int(g + 120)), (int(px + 60), int(g + 150)), CONC_DK, -1)
        cv2.line(tgt, (int(px - 34), int(g + 140 - h)), (int(px - 34), int(g + 140)), CONC_DK, 3)
    for ax in (BX0 - 40, BX1 + 40):
        cv2.rectangle(tgt, (int(ax - 50), RY + 18), (int(ax + 50), int(GB + 80)), CONC, -1)
    if build >= 0.999:
        cv2.rectangle(tgt, (BX0 - 60, RY + 4), (BX1 + 60, RY + 40), STEEL, -1)
        for x in range(BX0 - 60, BX1 + 60, 46):
            cv2.line(tgt, (x, RY + 6), (x, RY + 38), (90, 96, 104), 3)
        if rails:
            _rails(tgt, BX0 - 60, BX1 + 60, RY)
    if tgt is not img:
        _blend(img, tgt, a)


TILT_SINK = 30
TILT_LVL = 650


def _mud_over(img, top=BED - 40):
    xs = np.linspace(CL0, CR0, 200)
    g = gy(xs)
    m = g > top
    tp = top + 5 * np.sin(xs[m] / 23.0)
    pts = np.vstack([np.stack([xs[m], tp], 1), np.stack([xs[m][::-1], np.full(m.sum(), H)], 1)])
    fill_poly(img, pts, MUD_DK)
    xs2 = np.linspace(0, W, 400)
    fill_poly(img, np.vstack([np.stack([xs2, gy(xs2) + 40], 1), [[W, H], [0, H]]]), SOIL)


NP0, NP1 = 1010, 1250        # the 1929 piers: the engine lies just west of the first one


# ---------------------------------------------------------------- the train
CARS = (("CORREO", (118, 50, 40)), ("EQUIPAJE", (120, 84, 50)), ("FUMADORES", (60, 92, 64)), ("DAMAS", (52, 80, 60)),
        ("COCHE CAMA", (98, 46, 40)))
CAR_L = 300                  # car length at s=1


def pcar(img, x, y, s=1.0, ang=0.0, col=(120, 84, 50), windows=True, a=1.0, tilt_wheels=False):
    """1880s wooden car, (x, y) = front coupler at rail level, body to the left (facing right)."""
    tgt = img if a >= 0.999 else img.copy()

    def P(pts):
        return _xf(pts, x, y, s, 1, ang)
    fill_poly(tgt, P([[-8, -24], [-8, -112], [-CAR_L + 8, -112], [-CAR_L + 8, -24]]), col)
    dk = tuple(int(c * 0.65) for c in col)
    fill_poly(tgt, P([[-2, -112], [-CAR_L + 2, -112], [-CAR_L + 14, -124], [-14, -124]]), dk)
    fill_poly(tgt, P([[-40, -124], [-CAR_L + 40, -124], [-CAR_L + 48, -134], [-48, -134]]), dk)
    if windows:
        for k in range(9):
            wx = -30 - k * 30
            fill_poly(tgt, P([[wx, -66], [wx, -96], [wx - 16, -96], [wx - 16, -66]]), (226, 200, 130))
    else:
        fill_poly(tgt, P([[-CAR_L / 2 + 30, -32], [-CAR_L / 2 + 30, -100], [-CAR_L / 2 - 30, -100], [-CAR_L / 2 - 30, -32]]), dk)
    for wx in (-34, -64, -CAR_L + 64, -CAR_L + 34):
        c = P([[wx, -12]])[0]
        _wheel(tgt, c[0], c[1], 12 * s, spokes=False)
    if tgt is not img:
        _blend(img, tgt, a)


def _train_pose(i, front):
    """Rest pose of element i (0 = engine) while rolling: (x, y, ang)."""
    if i == 0:
        return front, RY - 1, 0.0
    return front - TS * 380 - (i - 1) * TS * (CAR_L + 12), RY - 1, 0.0


# fallen poses (front point, angle)
FALLEN = {0: (905, 655, -0.26), 1: (880, 700, 0.12), 2: (700, 728, 1.18), 3: (578, RY - 1, 0.07), 4: (578 - TS * (CAR_L + 12), RY + 5, -0.03),
          5: (578 - 2 * TS * (CAR_L + 12), RY + 6, 0.035)}


def _draw_elem(img, i, x, y, ang, a=1.0, roll=0.0, light=0.0, dim=1.0):
    if i == 0:
        loco9(img, x, y, TS, 1, ang, num="642", roll=roll, light=light, a=a)
        # firewood stacked in the tender
        p = _xf([[-266, -104], [-366, -104], [-360, -122], [-272, -122]], x, y, TS, 1, ang)
        fill_poly(img, p, (128, 90, 54))
        return
    name, col = CARS[i - 1]
    col = tuple(int(c * dim) for c in col)
    pcar(img, x, y, TS, ang, col, windows=i >= 3, a=a)


def train(img, front, t=0.0, n=6, light=0.0, labels=0.0, dim=1.0):
    """The whole train rolling right with its front (pilot) at x=front."""
    for i in range(n - 1, -1, -1):
        x, y, ang = _train_pose(i, front)
        _draw_elem(img, i, x, y, ang, roll=t * 6, light=light, dim=dim)
        if labels > 0 and i > 0:
            label(img, CARS[i - 1][0], x - TS * CAR_L / 2, y - TS * 150 - 26, labels, 34, WHITE)


# ---------------------------------------------------------------- section scenes
def section(t, dur, mode="today", t0=0.3, ft=None, kw=None):
    """Side section of the crossing. Modes:
    bridge | rot | props | rise | morning | approach | fall | escape | pull_cars | pull_loco | tilt | bury | find1929 |
    rust | shift | undermine | today."""
    kw = kw or {}
    if mode in ("bridge", "rot", "props", "rise", "morning", "approach", "fall", "escape", "pull_cars", "pull_loco"):
        sky = "rain"
    elif mode in ("tilt", "rust"):
        sky = "day"
    else:
        sky = "day" if mode not in ("bury",) else "day"
    shift = 0.0
    if mode == "shift":
        shift = 170 * ease_io(prog(t, t0 + 0.6, dur * 0.5))
    mud_rise = 0.0
    if mode == "bury":
        mud_rise = 70 * ease_io(prog(t, t0, dur * 0.75))
    if mode in ("find1929", "rust", "shift", "undermine", "today"):
        mud_rise = 70
    img = _bg(sky, shift, mud_rise)
    rain = sky == "rain"

    if mode == "bridge":
        _bridge(img)
        _bank_rails(img)
        _water(img, LOW, t)
        k = ease_out(prog(t, t0 + 0.4, 0.6))
        if k > 0:
            aa_poly(img, np.array([[BX0, RY - 70], [BX1, RY - 70]]), YELLOW, 4)
            for x in (BX0, BX1):
                cv2.line(img, (x, RY - 86), (x, RY - 54), YELLOW, 4, cv2.LINE_AA)
            label(img, "70 PIES · UNOS 21 METROS", W / 2, RY - 110, k, 56, YELLOW)
        _title(img, kw.get("title", "EL PRIMER PUENTE: DE MADERA"), t, t0)
        _rain(img, t, 160, (150, 160, 176), 0.35)
        _tag(img)
        return img

    if mode == "rot":
        r = ease_io(prog(t, t0 + 0.3, 1.0))
        _bridge(img, rot=r)
        _bank_rails(img)
        _water(img, LOW, t)
        for i in (1, 2, 4):
            bx = BENTS[i]
            k = ease_out(prog(t, t0 + 0.8 + 0.3 * i / 2, 0.4))
            if k > 0:
                cv2.circle(img, (int(bx), int(RY + 150)), int(48 * k + 8), RED, 4, cv2.LINE_AA)
        sk = ease_back_(prog(t, t0 + 1.8, 0.5))
        if sk > 0:
            _stamp(img, "INSEGURO", W / 2, 250, sk)
        _title(img, kw.get("title", "LA MADERA YA NO ESTABA BIEN"), t, t0)
        _tag(img)
        return img

    if mode == "props":
        pk = ease_io(prog(t, t0 + 0.4, dur * 0.55))
        _bridge(img, props=pk)
        _bank_rails(img)
        _water(img, LOW - 40 * prog(t, 0, dur), t)
        # tiny crew working at the foot of the props
        for i, px in enumerate(PROPS[:int(pk * len(PROPS)) + 1]):
            g = gy(px)
            _man(img, px + 26, g, 0.8, t + i, work=True)
        k = ease_out(prog(t, t0 + 0.6, 0.4))
        label(img, "APOYOS PROVISIONALES", W / 2, 120, k, 58, PROP)
        if kw.get("days"):
            label(img, "2 DÍAS BAJO LA LLUVIA", W / 2, 196, ease_out(prog(t, t0 + 1.4, 0.4)), 50, WHITE)
        _rain(img, t, 260, (150, 160, 176), 0.5)
        _tag(img)
        return img

    if mode == "rise":
        lvl = lerp(LOW, LV16, ease_io(prog(t, t0, dur * 0.4)))
        # logs arrive and knock the props away one after another
        hits = kw.get("hits", (0.45, 0.6, 0.72, 0.84))
        alive = np.ones(len(PROPS))
        order = (2, 3, 1, 4, 0, 5)
        for j, h in enumerate(hits):
            th = dur * h
            alive[order[j % len(order)]] = 1 - ease_in(prog(t, th, 0.5))
        _bridge(img, props=1.0, props_alive=alive)
        _bank_rails(img)
        _water(img, lvl, t, a=0.9)
        # logs floating at the surface (seen end-on: the current flows toward us)
        rng = np.random.default_rng(4)
        for j in range(7):
            x0 = rng.uniform(BX0 + 40, BX1 - 40)
            k = (t * 0.25 + j / 7) % 1.0
            r = int(10 + 30 * k)
            cv2.circle(img, (int(x0 + 30 * math.sin(t + j)), int(lvl + 4)), r, (90, 64, 40), -1, cv2.LINE_AA)
            cv2.circle(img, (int(x0 + 30 * math.sin(t + j)), int(lvl + 4)), int(r * 0.6), (140, 104, 64), 2, cv2.LINE_AA)
        for j, h in enumerate(hits):
            th = dur * h
            fk = prog(t, th - 0.05, 0.3)
            if 0 < fk < 1:
                px = PROPS[order[j % len(order)]]
                cv2.circle(img, (int(px), int(lvl + 20)), int(30 + 80 * fk), WHITE, 3, cv2.LINE_AA)
        if lvl < LOW - 40:
            d = (LOW - lvl) / (LOW - LV16)
            label(img, "A MENOS DE 4 PIES DE LOS RIELES", W / 2, 120, ease_out(prog(d, 0.8, 0.2)), 56, WHITE)
        k = ease_out(prog(t, dur * hits[0], 0.4))
        label(img, "CADA TRONCO, UN GOLPE", W / 2, 196, k, 52, YELLOW)
        _rain(img, t, 280, (150, 160, 176), 0.5)
        _tag(img)
        return img

    if mode == "morning":
        # from above the bridge looks the same; a cutaway shows nothing left underneath
        cut = ease_io(prog(t, t0 + 1.0, 0.8))
        _bridge(img, props=1.0, props_alive=np.zeros(len(PROPS)))
        if cut < 1:
            # the 'normal' view: a curtain of fog/trees hides what is under the deck
            lay = img.copy()
            fill_poly(lay, np.array([[0, RY + 18], [W, RY + 18], [W, H], [0, H]], np.float64), (88, 92, 96))
            _blend(img, lay, 0.85 * (1 - cut))
        _bank_rails(img)
        _water(img, LV16 + 12, t, a=0.9)
        label(img, "DESDE ARRIBA, IGUAL QUE SIEMPRE", W / 2, 120, ease_out(prog(t, t0, 0.4)) * (1 - prog(t, t0 + 1.0, 0.3)), 56, WHITE)
        label(img, "POR DEBAJO, CASI NADA LO SOSTENÍA", W / 2, 120, ease_out(prog(t, t0 + 1.2, 0.4)), 56, YELLOW)
        label(img, "DOMINGO 15 DE MARZO DE 1885", W / 2, 196, ease_out(prog(t, t0 + 0.2, 0.4)), 44, WHITE)
        _rain(img, t, 200, (150, 160, 176), 0.4)
        _tag(img)
        return img

    if mode == "approach":
        # the train slows down to 12 mph before the bridge
        k = ease_out(prog(t, 0, dur))
        front = lerp(kw.get("x0", -40), kw.get("x1", BX0 - 30), k)
        _bridge(img, props=1.0, props_alive=np.zeros(len(PROPS)))
        _bank_rails(img)
        _water(img, LV16 + 10, t, a=0.9)
        train(img, front, t * (1 - 0.6 * k), light=1.0, labels=ease_out(prog(t, t0 + 0.6, 0.4)) * kw.get("labels", 0))
        if kw.get("speed", True):
            label(img, "12 MILLAS POR HORA", W / 2, 120, ease_out(prog(t, t0, 0.4)), 58, YELLOW)
        if kw.get("title"):
            label(img, kw["title"], W / 2, 120, ease_out(prog(t, t0, 0.4)), 56, WHITE)
        _rain(img, t, 260, (150, 160, 176), 0.5)
        _tag(img)
        return img

    if mode in ("fall", "escape"):
        ft_ = ft if ft is not None else (dur * 0.35 if mode == "fall" else -10.0)
        c = clamp(prog(t, ft_ - 0.15, 0.7)) if mode == "fall" else 1.0
        _bridge(img, collapse=max(c, 0.0001) if (mode == "escape" or t > ft_ - 0.15) else 0.0,
                props=1.0, props_alive=np.zeros(len(PROPS)))
        _bank_rails(img, x_end=BX0 - 12)
        lvl = LV16 + 10
        # rolling before the break
        if mode == "fall" and t < ft_:
            front = lerp(BX0 - 120, BX0 + 120, ease_out(prog(t, 0, ft_)))
            _water(img, lvl, t, a=0.9)
            train(img, front, t * 0.4, light=1.0)
            if kw.get("creak", True):
                label(img, "CRAC", BX0 + 220, RY + 120, ease_out(prog(t, ft_ - 0.9, 0.3)), 70, YELLOW)
        else:
            front = BX0 + 120
            starts = (0.0, 0.25, 0.45, 0.6, 0.7, 0.75)
            durs = (1.0, 0.9, 0.9, 0.5, 0.4, 0.4)
            poses = []
            for i in range(6):
                k = clamp(prog(t, ft_ + starts[i], durs[i])) if mode == "fall" else 1.0
                x0, y0, a0 = _train_pose(i, front)
                x1, y1, a1 = FALLEN[i]
                kx, ky = ease_out(k), ease_in(k)
                ang = lerp(a0, a1, ease_io(k))
                if i == 0 and k < 0.6:
                    ang = lerp(0.0, 0.35, ease_out(k / 0.6))
                elif i == 0:
                    ang = lerp(0.35, a1, ease_io((k - 0.6) / 0.4))
                poses.append((lerp(x0, x1, kx), lerp(y0, y1, ky), ang))
            # mail car first (it is behind the engine, farther from us), then the engine, then the others
            for i in (1, 0, 2, 3, 4, 5):
                x, y, ang = poses[i]
                _draw_elem(img, i, x, y, ang, light=0.0 if i else 0.3, dim=0.7 if i == 1 else 1.0)
            _water(img, lvl, t, a=0.68)
            if mode == "fall":
                from gfx18 import _splash
                _splash(img, 860, lvl, prog(t, ft_ + 0.55, 0.9), 1.6)
                _splash(img, 700, lvl, prog(t, ft_ + 0.9, 0.8), 1.2)
            lk = ease_out(prog(t, (ft_ + 1.4) if mode == "fall" else t0, 0.4))
            if kw.get("labels", True) and lk > 0:
                label(img, "16 PIES DE AGUA · CASI 5 M", 1180, 560, lk, 46, WHITE)
                cv2.arrowedLine(img, (1180, int(lvl + 8)), (1180, int(BED - 6)), WHITE, 3, cv2.LINE_AA, tipLength=0.08)
                cv2.arrowedLine(img, (1180, int(BED - 6)), (1180, int(lvl + 8)), WHITE, 3, cv2.LINE_AA, tipLength=0.08)
            if kw.get("cars", False):
                a1, a2, a3 = kw.get("cars_at", (0.4, 1.0, 1.6))
                label(img, "CORREO Y EQUIPAJE, AL AGUA", 700, 300, ease_out(prog(t, t0 + a1, 0.4)), 42, YELLOW)
                label(img, "FUMADORES: COLGANDO", 430, 240, ease_out(prog(t, t0 + a2, 0.4)), 42, WHITE)
                label(img, "LOS DOS ÚLTIMOS, EN TIERRA FIRME", 330, 180, ease_out(prog(t, t0 + a3, 0.4)), 42, WHITE)
            if mode == "escape":
                # Roach's way out: cab -> a hole -> the broken front of the baggage car -> along it -> side door -> up
                pts = np.array([[722, 676], [706, 700], [690, 712], [676, 690], [662, 650], [650, 610], [640, 580],
                                [610, 560], [600, 520], [598, LV16 - 10], [560, LV16 - 30], [520, GB - 10]], np.float64)
                pk = clamp(prog(t, t0 + 0.4, kw.get("path_d", dur * 0.7)))
                seg = partial_line(pts, pk)
                if len(seg) > 1:
                    aa_poly(img, seg, YELLOW, 6)
                    cv2.circle(img, tuple(seg[-1].astype(int)), 12, YELLOW, -1, cv2.LINE_AA)
                notes = kw.get("notes", (("LA CABINA, BAJO EL AGUA", 0.0, 0), ("UN HUECO", 0.186, 2),
                                         ("EL FRENTE ROTO DEL EQUIPAJE", 0.55, 4), ("POR DENTRO, A OSCURAS", 0.72, 6),
                                         ("UNA PUERTA DE UN COSTADO", 0.92, 9)))
                for j, (txt, at, pi) in enumerate(notes):
                    a_ = ease_out(prog(pk, at, 0.1))
                    if a_ <= 0:
                        continue
                    px_, py_ = pts[pi]
                    cv2.circle(img, (int(px_), int(py_)), 20, (20, 20, 20), -1, cv2.LINE_AA)
                    label(img, str(j + 1), px_, py_, a_, 34, YELLOW)
                    label(img, f"{j + 1} · {txt}", 1420, 200 + 62 * j, a_, 42, YELLOW if j == len(notes) - 1 else WHITE, anchor="l")
        if kw.get("title"):
            label(img, kw["title"], W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        if rain:
            _rain(img, t, 260, (150, 160, 176), 0.5)
        _tag(img)
        return img

    if mode in ("pull_cars", "pull_loco"):
        _bank_rails(img, x_end=BX0 - 12)
        lvl = LV16 + 60
        # pulls: step - rest - step
        cyc = (t - t0) / 1.6
        step = math.floor(max(cyc, 0)) + ease_io(clamp((cyc - math.floor(max(cyc, 0))) / 0.55)) if cyc > 0 else 0.0
        if mode == "pull_cars":
            # the mail car climbs the right bank, a little each pull
            k = clamp(step / 4.0)
            x = lerp(880, 1500, ease_io(k))
            y = lerp(700, GB - 2, ease_io(k))
            ang = lerp(0.12, -0.05, k)
            _draw_elem(img, 0, *FALLEN[0])
            pcar(img, x, y, TS, ang, CARS[0][1], windows=False)
            anchor = _xf([[-8, -60]], x, y, TS, 1, ang)[0]
        else:
            sink = 26 * step
            fx, fy, fa = FALLEN[0]
            _draw_elem(img, 0, fx, fy + sink, fa)
            anchor = _xf([[-20, -60]], fx, fy + sink, TS, 1, fa)[0]
            # mud swirl around the engine
            for j in range(10):
                a_ = t * 2 + j
                cv2.ellipse(img, (int(fx - 100 + 30 * math.cos(a_)), int(BED - 6)), (40, 10), 0, 0, 360, MUD_DK, 3, cv2.LINE_AA)
        _water(img, lvl, t, a=0.6)
        # men in a long line on the right bank pulling ropes
        men_x = np.arange(1440, 1900, 34)
        lean = 0.25 + 0.15 * math.sin(max(cyc, 0) * 2 * math.pi)
        for j, mx in enumerate(men_x):
            _man(img, mx, GB, 0.9, t + j * 0.1, pull=lean)
        rope = np.array([anchor, [1300, GB - 30], [men_x[0], GB - 40], [men_x[-1] + 10, GB - 40]], np.float64)
        aa_poly(img, rope, (210, 196, 160), 4)
        if mode == "pull_cars":
            label(img, kw.get("line1", "HOMBRES CON CUERDAS Y CABLES"), W / 2, 120, ease_out(prog(t, t0, 0.4)), 56, WHITE)
            label(img, kw.get("line2", "UN PASO · DESCANSO · OTRO PASO"), W / 2, 196, ease_out(prog(t, t0 + 0.8, 0.4)), 46, YELLOW)
        else:
            label(img, kw.get("line1", "36 TONELADAS"), W / 2, 120, ease_out(prog(t, t0, 0.4)), 62, YELLOW)
            label(img, kw.get("line2", "CADA JALÓN LA HUNDÍA MÁS"), W / 2, 196, ease_out(prog(t, t0 + 1.0, 0.4)), 50, WHITE)
        if rain:
            _rain(img, t, 220, (150, 160, 176), 0.4)
        _tag(img)
        return img

    if mode in ("tilt", "rust"):
        lvl = TILT_LVL
        fx, fy, fa = FALLEN[0]
        fy += TILT_SINK
        if kw.get("interurban"):
            _interurban(img, t, t0)
        _bridge(img)  # repaired in April 1885
        _bank_rails(img)
        stack_off = 0.0
        if mode == "rust":
            stack_off = ease_in(prog(t, t0 + 0.8, 1.2))
        _draw_elem(img, 0, fx, fy, fa)
        _mud_over(img)
        if stack_off > 0:
            # hide the stack where it was (rusted through) and let it drift away
            p = _xf([[-58, -88], [-62, -126], [-46, -150], [-94, -150], [-80, -126], [-84, -88]], fx, fy, TS, 1, fa)
            fill_poly(img, p, FAR)
            d = 120 * stack_off
            q = p + [d * 0.8, 40 * stack_off + d * 0.15]
            _poly(img, q, (110, 70, 50), 1 - prog(stack_off, 0.7, 0.3))
        _water(img, lvl, t, a=0.72)
        if kw.get("swimmer"):
            ang = t * 1.3
            sx = fx - 70 + 80 * math.cos(ang)
            cv2.circle(img, (int(sx), int(lvl - 4)), 12, (210, 170, 140), -1, cv2.LINE_AA)
            cv2.ellipse(img, (int(sx), int(lvl + 2)), (26, 6), 0, 0, 360, (190, 210, 220), 2, cv2.LINE_AA)
        if kw.get("zoom"):
            # close-up around the sunken engine (rendered scene only, labels drawn after)
            zx, zy, zz = kw["zoom"] if isinstance(kw["zoom"], tuple) else (fx - 60, fy - 60, 2.2)
            ww, hh = W / zz, H / zz
            x0 = int(clamp(zx - ww / 2, 0, W - ww)); y0 = int(clamp(zy - hh / 2, 0, H - hh))
            img = np.ascontiguousarray(cv2.resize(img[y0:y0 + int(hh), x0:x0 + int(ww)], (W, H), interpolation=cv2.INTER_CUBIC))
            if mode == "tilt":
                label(img, "LA CHIMENEA, FUERA DEL AGUA", W * 0.5, H * 0.3, ease_out(prog(t, t0 + 0.9, 0.4)), 44, YELLOW)
        if kw.get("swimmer"):
            label(img, kw.get("swim_label", "WALTER DARR · 1912"), 520, 300, ease_out(prog(t, t0 + 0.6, 0.4)), 40, WHITE)
        k = ease_out(prog(t, t0, 0.4))
        if mode == "tilt":
            label(img, kw.get("title", "INCLINADA, CON LA TROMPA HACIA ARRIBA"), W / 2, 120, k, 56, WHITE)
            if kw.get("sub"):
                label(img, kw["sub"], W / 2, 196, ease_out(prog(t, t0 + 0.8, 0.4)), 46, YELLOW)
        else:
            label(img, "EL ÓXIDO SOLTÓ LA CHIMENEA", W / 2, 120, k, 56, WHITE)
            label(img, "Y LA CORRIENTE SE LA LLEVÓ", W / 2, 196, ease_out(prog(t, t0 + 1.2, 0.4)), 50, YELLOW)
        _tag(img)
        return img

    if mode == "bury":
        y0, y1 = kw.get("years", (1890, 1925))
        k = ease_io(prog(t, t0, dur * 0.75))
        fx, fy, fa = FALLEN[0]
        _bridge(img)
        _bank_rails(img)
        _draw_elem(img, 0, fx, fy + 150 * k, fa)
        # the mud closes over it
        xs = np.linspace(CL0, CR0, 200)
        g = gy(xs)
        top_ = np.minimum(g, BED - 70 * k + 5 * np.sin(xs / 29.0))
        pts = np.vstack([np.stack([xs, top_], 1), np.stack([xs[::-1], np.full(len(xs), H)], 1)])
        lay = img.copy()
        fill_poly(lay, pts, SOIL)
        _blend(img, lay, 1.0)
        for i in range(5):
            yy = top_ + 30 + i * 50
            aa_poly(img, np.stack([xs, yy], 1), MUD_DK, 3)
        _water(img, LOW - 10, t, a=0.8)
        yr = int(round(lerp(y0, y1, k)))
        label(img, str(yr), 210, 200, 1.0, 110, YELLOW)
        label(img, kw.get("title", "CON CADA CRECIDA, MÁS LODO ENCIMA"), W / 2 + 120, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        if kw.get("end"):
            label(img, kw["end"], W / 2 + 120, 196, ease_out(prog(k, 0.92, 0.08)), 50, YELLOW)
        _tag(img)
        return img

    if mode == "find1929":
        fx, fy, fa = FALLEN[0]
        b = ease_io(prog(t, t0, kw.get("build_d", 1.6)))
        _new_bridge(img, build=b)
        _bank_rails(img)
        _ghost(img, fx, fy + 150, fa, ease_out(prog(t, t0 + kw.get("find_t", 1.8), 0.5)))
        # workers and their pit next to the pier
        px = NP0 - 120
        pit = np.array([[px - 90, BED - 70], [px + 90, BED - 70], [px + 50, BED + 60], [px - 50, BED + 60]], np.float64)
        fill_poly(img, pit, (52, 42, 32))
        for j, mx in enumerate((px - 40, px + 10, px + 50)):
            _man(img, mx, BED + 58, 0.7, t + j, work=True)
        _water(img, LOW + 20, t, a=0.55, x0=CR1 - 20)
        label(img, kw.get("title", "1929 · UN PUENTE DE ACERO Y CONCRETO"), W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        fk = ease_out(prog(t, t0 + kw.get("find_t", 1.8) + 0.3, 0.4))
        label(img, kw.get("find", "AHÍ ABAJO, LA MÁQUINA"), W / 2, 196, fk, 54, YELLOW)
        if kw.get("left"):
            label(img, kw["left"], W / 2, 270, ease_out(prog(t, t0 + kw.get("left_t", 3.0), 0.4)), 50, RED)
        _tag(img)
        return img

    if mode == "shift":
        fx, fy, fa = FALLEN[0]
        _new_bridge(img)
        _bank_rails(img)
        _ghost(img, fx, fy + 150, fa, 1.0)
        _water(img, LOW, t, a=0.8, shift=shift)
        label(img, "EL ARROYO PUDO CAMBIAR DE CAUCE", W / 2, 120, ease_out(prog(t, t0, 0.4)), 56, WHITE)
        label(img, "Y LA MÁQUINA QUEDAR BAJO LA ORILLA", W / 2, 196, ease_out(prog(t, t0 + dur * 0.6, 0.4)), 50, YELLOW)
        _tag(img)
        return img

    if mode == "undermine":
        fx, fy, fa = FALLEN[0]
        dig = ease_io(prog(t, t0 + 0.4, dur * 0.45))
        _new_bridge(img)
        _bank_rails(img)
        _ghost(img, fx, fy + 150, fa, 1.0)
        # the hole you would need: as big as a house, reaching under the pier footing
        x0, x1 = 640, 1060
        dy = 260 * dig
        hole = np.array([[x0, BED - 70], [x1, BED - 70], [x1 - 40, BED - 70 + dy], [x0 + 40, BED - 70 + dy]], np.float64)
        lay = img.copy()
        fill_poly(lay, hole, (40, 32, 26))
        _blend(img, lay, 0.85)
        wk = ease_out(prog(t, t0 + dur * 0.55, 0.4))
        if wk > 0:
            pts = np.array([[NP0 - 60, BED + 150], [NP0 - 60, BED + 120], [NP0 - 100, BED + 30]], np.float64)
            for j in range(4):
                ang = j * 0.4
                cv2.line(img, (NP0 - 40, int(BED + 140 - j * 30)), (NP0 - 70 - 20 * j, int(BED + 110 - j * 30)), RED, 4, cv2.LINE_AA)
            label(img, "EL SUELO QUE SOSTIENE EL PUENTE", W / 2, 196, wk, 50, RED)
        _water(img, LOW + 20, t, a=0.5, x0=CR1 - 20)
        label(img, kw.get("title", "EXCAVAR AL LADO DEL PUENTE NUEVO"), W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        if kw.get("train"):
            _freight(img, t, RY - 1)
        _tag(img)
        return img

    if mode == "today":
        fx, fy, fa = FALLEN[0]
        _new_bridge(img)
        _bank_rails(img)
        _ghost(img, fx, fy + 150, fa, ease_out(prog(t, t0 + kw.get("ghost_t", 0.8), 0.6)))
        _water(img, LOW, t, a=0.8)
        if kw.get("train", True):
            _freight(img, t, RY - 1, speed=kw.get("speed", 260))
        if kw.get("title"):
            label(img, kw["title"], W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        if kw.get("sub"):
            label(img, kw["sub"], W / 2, 196, ease_out(prog(t, t0 + kw.get("sub_t", 1.2), 0.4)), 50, YELLOW)
        if kw.get("labels"):
            lk = ease_out(prog(t, t0 + 0.6, 0.4))
            label(img, "EL PUENTE DE 1929", NP1 + 170, RY + 100, lk, 40, WHITE)
            label(img, "LA 642", fx - 120, fy + 220, ease_out(prog(t, t0 + 1.2, 0.4)), 40, YELLOW)
        _tag(img)
        return img
    raise KeyError(mode)


def ease_back_(k):
    k = clamp(k)
    s = 1.70158
    k -= 1
    return k * k * ((s + 1) * k + s) + 1


def _stamp(img, txt, x, y, k):
    sc = lerp(1.6, 1.0, clamp(k))
    a = clamp(k * 1.5)
    label(img, txt, x, y, a, int(96 * sc), RED, box=None)
    w = int(380 * sc)
    h = int(110 * sc)
    lay = img.copy()
    cv2.rectangle(lay, (int(x - w / 2), int(y - h / 2)), (int(x + w / 2), int(y + h / 2)), RED, 6, cv2.LINE_AA)
    _blend(img, lay, a)


def _ghost(img, x, y, ang, a):
    """The buried engine as a dashed outline (where it should be, unseen)."""
    if a <= 0.01:
        return
    lay = np.zeros_like(img)
    loco9(lay, x, y, TS, 1, ang, num="", col=(255, 255, 255))
    m = (lay.max(axis=2) > 10).astype(np.uint8) * 255
    edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
    ys, xs = np.nonzero(edge)
    keep = ((xs // 14 + ys // 14) % 2) == 0
    out = img.copy()
    out[ys[keep], xs[keep]] = YELLOW
    fill = img.copy()
    fill[m > 0] = (np.array(fill[m > 0], np.float32) * 0.6 + np.array(YELLOW, np.float32) * 0.15).astype(np.uint8)
    _blend(img, fill, a * 0.8)
    _blend(img, out, a)


def _man(img, x, y, s=1.0, t=0.0, work=False, pull=0.0):
    """Tiny worker figure standing on (x, y)."""
    col = (36, 34, 32)
    lean = pull * 1.0
    hip = np.array([x, y - 38 * s])
    head = hip + [-lean * 30 * s, -34 * s]
    cv2.line(img, (int(x - 8 * s), int(y)), tuple(hip.astype(int)), col, max(2, int(5 * s)), cv2.LINE_AA)
    cv2.line(img, (int(x + 8 * s), int(y)), tuple(hip.astype(int)), col, max(2, int(5 * s)), cv2.LINE_AA)
    cv2.line(img, tuple(hip.astype(int)), tuple(head.astype(int)), col, max(2, int(6 * s)), cv2.LINE_AA)
    cv2.circle(img, tuple((head + [0, -8 * s]).astype(int)), int(8 * s), col, -1, cv2.LINE_AA)
    if work:
        sw = math.sin(t * 4) * 0.6
        hand = head + [16 * s * math.cos(sw), 26 * s]
        cv2.line(img, tuple((head + [0, 6 * s]).astype(int)), tuple(hand.astype(int)), col, max(2, int(4 * s)), cv2.LINE_AA)
        cv2.line(img, tuple(hand.astype(int)), tuple((hand + [10 * s, 26 * s]).astype(int)), (120, 110, 96), max(2, int(3 * s)),
                 cv2.LINE_AA)
    elif pull:
        hand = head + [24 * s, 10 * s]
        cv2.line(img, tuple((head + [0, 6 * s]).astype(int)), tuple(hand.astype(int)), col, max(2, int(4 * s)), cv2.LINE_AA)


def _interurban(img, t, t0=0.0):
    """The 1902 electric interurban on its own trestle just behind the railroad bridge."""
    yb = RY - 14
    for x in np.linspace(BX0 - 40, BX1 + 40, 12):
        cv2.line(img, (int(x), yb + 10), (int(x), int(gy(x) - 40)), (78, 70, 58), 5)
    cv2.rectangle(img, (0, yb), (W, yb + 8), (78, 70, 58), -1)
    for x in range(0, W, 160):
        cv2.line(img, (x, yb - 110), (x, yb), (64, 60, 56), 4)
    cv2.line(img, (0, yb - 100), (W, yb - 100), (40, 40, 40), 2, cv2.LINE_AA)
    k = ((t - t0) * 0.18) % 1.0
    cx = lerp(-300, W + 300, k)
    car = np.array([[cx - 130, yb - 4], [cx + 130, yb - 4], [cx + 130, yb - 74], [cx - 130, yb - 74]], np.float64)
    fill_poly(img, car, (176, 136, 58))
    for j in range(7):
        wx = cx - 112 + j * 34
        cv2.rectangle(img, (int(wx), yb - 64), (int(wx + 22), yb - 44), (230, 216, 160), -1)
    cv2.line(img, (int(cx + 50), yb - 74), (int(cx + 6), yb - 100), (40, 40, 40), 3, cv2.LINE_AA)
    label(img, "TRANVÍA FORT WORTH–DALLAS · DESDE 1902", W / 2, 196, ease_out(prog(t, t0 + 0.4, 0.4)), 44, YELLOW)


def _freight(img, t, y, speed=260):
    """A long modern freight train crossing (only boxes, no markings)."""
    x = (t * speed) % (W + 3000) - 1500
    for i in range(30):
        cx = x - i * 190
        if cx < -200 or cx > W + 200:
            continue
        col = (70, 74, 82) if i == 0 else ((122, 66, 48) if i % 3 else (88, 92, 98))
        hgt = 120 if i == 0 else 100
        fill_poly(img, np.array([[cx - 180, y - 14], [cx, y - 14], [cx, y - hgt], [cx - 180, y - hgt]], np.float64), col)
        for wx in (cx - 30, cx - 150):
            cv2.circle(img, (int(wx), int(y - 10)), 11, (40, 40, 44), -1, cv2.LINE_AA)


# ---------------------------------------------------------------- the train, labelled
def consist(t, dur, t0=0.3, step=0.5, roll=True):
    """Engine 642 and its five cars, each named."""
    img = _grad((40, 46, 56), (86, 92, 100))
    y = 640
    s = 0.74
    cv2.rectangle(img, (0, y + 4), (W, H), (52, 46, 40), -1)
    x_front = (W + s * 380 + 5 * s * (CAR_L + 12)) / 2
    off = 40 * math.sin(t * 0.6) if roll else 0
    for i in range(5, -1, -1):
        if i == 0:
            x = x_front
            loco9(img, x, y - 1, s, 1, 0.0, num="642", roll=t * 2)
            p = _xf([[-266, -104], [-366, -104], [-360, -122], [-272, -122]], x, y - 1, s, 1, 0.0)
            fill_poly(img, p, (128, 90, 54))
        else:
            x = x_front - s * 380 - (i - 1) * s * (CAR_L + 12)
            pcar(img, x, y - 1, s, 0.0, CARS[i - 1][1], windows=i >= 3)
    _rails(img, 0, W, y)
    for i in range(6):
        k = ease_out(prog(t, t0 + step * i, 0.35))
        if i == 0:
            label(img, "MÁQUINA 642", x_front - s * 190, y - s * 170 - 40, k, 46, YELLOW)
            label(img, "40 PIES · DE LEÑA", x_front - s * 190, y + 70, k, 40, WHITE)
        else:
            x = x_front - s * 380 - (i - 1) * s * (CAR_L + 12)
            label(img, CARS[i - 1][0], x - s * CAR_L / 2, y - s * 150 - 40, k, 40, WHITE)
    label(img, "DE FORT WORTH A DALLAS · 15 DE MARZO DE 1885", W / 2, 150, ease_out(prog(t, t0 - 0.2, 0.4)), 54, WHITE)
    label(img, "5 VAGONES", W / 2, 230, ease_out(prog(t, t0 + 0.4, 0.4)), 50, YELLOW)
    _tag(img)
    return img


# ---------------------------------------------------------------- plan of the crossing (seen from above)
PL_RY = 560                      # rail line, plan view (horizontal)
PL_CX = 960                      # creek axis at the crossing
PX_PER_FT = 6.0


def _plan_bg(creek_dx=0.0):
    img = np.full((H, W, 3), (70, 84, 56), np.uint8)
    rng = np.random.default_rng(2)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(20, 60)), (58, 74, 46), -1, cv2.LINE_AA)
    ys = np.linspace(-20, H + 20, 80)
    xs = PL_CX + creek_dx + 60 * np.sin(ys / 260.0)
    aa_poly(img, np.stack([xs, ys], 1), (104, 84, 58), 150)
    aa_poly(img, np.stack([xs, ys], 1), (128, 100, 66), 110)
    # West Division Street to the north
    cv2.rectangle(img, (0, 300), (W, 360), (96, 96, 96), -1)
    for x in range(0, W, 80):
        cv2.line(img, (x, 330), (x + 40, 330), (210, 200, 120), 3)
    label(img, "WEST DIVISION STREET", 300, 270, 1.0, 36, WHITE)
    return img, xs, ys


def _plan_tracks(img, bridge=True):
    for dy in (-22, 22):
        y = PL_RY + dy
        cv2.line(img, (0, y - 6), (W, y - 6), (170, 170, 176), 3, cv2.LINE_AA)
        cv2.line(img, (0, y + 6), (W, y + 6), (170, 170, 176), 3, cv2.LINE_AA)
        for x in range(0, W, 18):
            cv2.line(img, (x, y - 12), (x, y + 12), (90, 74, 56), 4)
    if bridge:
        cv2.rectangle(img, (PL_CX - 120, PL_RY - 46), (PL_CX + 120, PL_RY + 46), (126, 130, 138), 4)
        for px in (PL_CX - 70, PL_CX + 60):
            cv2.rectangle(img, (px - 14, PL_RY - 60), (px + 14, PL_RY + 60), CONC, -1)


def plan(t, dur, mode="zones", t0=0.3, kw=None):
    """Schematic plan: zones (railroad digging rules), magnet (a magnetometer by the creek), stack (where Stockman dug)."""
    kw = kw or {}
    img, cxs, cys = _plan_bg()
    _plan_tracks(img)
    eng = np.array([PL_CX - 110.0, PL_RY + 150.0])      # buried engine just south (upstream) of the bridge, next to the pier
    if mode == "zones":
        za, zb = kw.get("z_at", (0.4, 1.6))
        for ft, col, txt, at in ((25, (236, 190, 70), "25 PIES · SOLO CON VIGILANTE", za), (15, (232, 64, 56), "15 PIES · SIN EXCAVADORAS", zb)):
            k = ease_out(prog(t, t0 + at, 0.6))
            if k <= 0:
                continue
            d = (ft * PX_PER_FT + 28) * k
            lay = img.copy()
            cv2.rectangle(lay, (0, int(PL_RY - d)), (W, int(PL_RY + d)), col, -1)
            _blend(img, lay, 0.28)
            cv2.line(img, (0, int(PL_RY + d)), (W, int(PL_RY + d)), col, 3, cv2.LINE_AA)
            cv2.line(img, (0, int(PL_RY - d)), (W, int(PL_RY - d)), col, 3, cv2.LINE_AA)
            label(img, txt, 1560, PL_RY + d + 30 if ft == 25 else PL_RY + d - 26, k, 38, col)
        _plan_tracks(img)
        ek = ease_out(prog(t, t0 + kw.get("eng_t", 2.8), 0.5))
        if ek > 0:
            L = 40 * PX_PER_FT
            r = np.array([[eng[0] - L / 2, eng[1] - 22], [eng[0] + L / 2, eng[1] - 22], [eng[0] + L / 2, eng[1] + 22],
                          [eng[0] - L / 2, eng[1] + 22]], np.float64)
            lay = img.copy()
            fill_poly(lay, r, YELLOW)
            _blend(img, lay, 0.55 * ek)
            aa_poly(img, r, YELLOW, 3, closed=True)
            label(img, "40 PIES DE MÁQUINA", eng[0], eng[1] + 60, ek, 40, YELLOW)
        _title(img, kw.get("title", "LAS REGLAS DEL FERROCARRIL"), t, t0, y=90)
        _tag(img, "ESQUEMA")
        return img
    if mode == "magnet":
        phase = kw.get("phase", "walk")
        k = ease_io(prog(t, t0, dur * 0.85))
        if phase == "noise":
            path = np.array([[1380, PL_RY + 120], [1300, PL_RY + 100], [1220, PL_RY + 118]], np.float64)
        elif phase == "walk":
            path = np.array([[PL_CX - 260, 1000], [PL_CX - 300, 860], [PL_CX - 330, 760]], np.float64)
        else:
            path = np.array([[PL_CX - 330, 760], [PL_CX - 270, PL_RY + 200], [eng[0] - 40, eng[1] + 40]], np.float64)
        seg = partial_line(path, max(k, 0.02))
        p = seg[-1]
        if len(seg) > 1:
            aa_poly(img, seg, (240, 240, 240), 3)
        cv2.circle(img, tuple(p.astype(int)), 16, YELLOW, -1, cv2.LINE_AA)
        if phase == "noise" and kw.get("train", True):
            x = (t * 420) % (W + 2400) - 300
            for i in range(16):
                cx = x - i * 150
                cv2.rectangle(img, (int(cx - 140), PL_RY - 38), (int(cx), PL_RY - 6), (110, 64, 48) if i else (60, 64, 70), -1)
        if phase == "noise":
            noise = 1.0
            for r in (60, 120, 180):
                a_ = 0.5 * (0.5 + 0.5 * math.sin(t * 9 + r))
                lay = img.copy()
                cv2.line(lay, (0, PL_RY - r // 3), (W, PL_RY - r // 3), (120, 200, 240), 2, cv2.LINE_AA)
                cv2.line(lay, (0, PL_RY + r // 3), (W, PL_RY + r // 3), (120, 200, 240), 2, cv2.LINE_AA)
                _blend(img, lay, a_)
            v = 0.55 + 0.45 * math.sin(t * 23) * math.sin(t * 7.3)
            lab, col = "SE VUELVE LOCO: RIELES, PUENTE, TREN", WHITE
        elif phase == "walk":
            v = 0.12 + 0.04 * math.sin(t * 5)
            lab, col = "TE ALEJAS, AJUSTAS Y RECORRES LA ORILLA", WHITE
        else:
            hit = clamp((k - 0.55) / 0.45)
            v = 0.12 + 0.88 * ease_out(hit) + 0.02 * math.sin(t * 9)
            if hit > 0.3:
                _ghost_box(img, eng, ease_out(prog(hit, 0.3, 0.4)))
            lab, col = ("ALGO GRANDE Y HONDO" if hit > 0.5 else "CERCA DEL PUENTE…"), (YELLOW if hit > 0.5 else WHITE)
        _gauge(img, 1640, 860, v)
        label(img, lab, W / 2, 90, 1.0, 54, col)
        _tag(img, "ESQUEMA")
        return img
    if mode == "stack":
        # the stack drifted downstream (north = up); Stockman dug where the stack was; the engine stayed at the bridge
        st0 = np.array([eng[0] + 60, eng[1] - 40.0])
        st1 = np.array([PL_CX + 30, 160.0])
        k = ease_io(prog(t, t0 + 0.4, kw.get("drift_d", 1.8)))
        stp = st0 + (st1 - st0) * k
        _ghost_box(img, eng, 1.0)
        cv2.circle(img, tuple(stp.astype(int)), 22, (150, 80, 50), -1, cv2.LINE_AA)
        cv2.circle(img, tuple(stp.astype(int)), 22, WHITE, 3, cv2.LINE_AA)
        label(img, "LA CHIMENEA", stp[0] + 140, stp[1], ease_out(prog(t, t0, 0.4)), 40, WHITE)
        if kw.get("title"):
            label(img, kw["title"], W / 2, 1000, ease_out(prog(t, t0, 0.4)), 50, WHITE)
        dk = ease_out(prog(t, t0 + kw.get("dig_t", 2.4), 0.5))
        if dk > 0:
            cv2.circle(img, tuple(st1.astype(int)), int(70 * dk), RED, 5, cv2.LINE_AA)
            label(img, "STOCKMAN CAVA AQUÍ", st1[0] - 300, st1[1] + 60, dk, 42, RED)
        ak = ease_io(prog(t, t0 + kw.get("back_t", 3.6), 0.9))
        if ak > 0:
            pts = partial_line(np.array([st1 + [0, 60], eng - [0, 60]], np.float64), ak)
            if len(pts) > 1:
                aa_poly(img, pts, YELLOW, 6)
            label(img, "LA MÁQUINA: CORRIENTE ARRIBA", eng[0] + 30, eng[1] + 110, ease_out(prog(ak, 0.8, 0.2)), 42, YELLOW)
        cv2.arrowedLine(img, (PL_CX + 260, 900), (PL_CX + 260, 700), CYAN, 5, cv2.LINE_AA, tipLength=0.2)
        label(img, "CORRIENTE", PL_CX + 260, 940, 1.0, 34, CYAN)
        _tag(img, "ESQUEMA")
        return img
    raise KeyError(mode)


def _ghost_box(img, c, a):
    L = 40 * PX_PER_FT
    r = np.array([[c[0] - L / 2, c[1] - 20], [c[0] + L / 2, c[1] - 20], [c[0] + L / 2, c[1] + 20], [c[0] - L / 2, c[1] + 20]], np.float64)
    lay = img.copy()
    fill_poly(lay, r, YELLOW)
    _blend(img, lay, 0.3 * a)
    for k in range(4):
        p0, p1 = r[k], r[(k + 1) % 4]
        n = int(np.hypot(*(p1 - p0)) / 16)
        for j in range(0, n, 2):
            q0 = p0 + (p1 - p0) * j / n
            q1 = p0 + (p1 - p0) * (j + 1) / n
            cv2.line(img, tuple(q0.astype(int)), tuple(q1.astype(int)), YELLOW, 3, cv2.LINE_AA)


def _gauge(img, cx, cy, v):
    v = clamp(v)
    cv2.circle(img, (cx, cy), 130, (24, 26, 30), -1, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (110, 110), 0, 200, 340, (90, 96, 104), 10, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (110, 110), 0, 300, 340, RED, 10, cv2.LINE_AA)
    a = math.radians(200 + 140 * v)
    cv2.line(img, (cx, cy), (int(cx + 100 * math.cos(a)), int(cy + 100 * math.sin(a))), YELLOW, 6, cv2.LINE_AA)
    label(img, "MAGNETÓMETRO", cx, cy + 60, 1.0, 30, WHITE)


# ---------------------------------------------------------------- cards
def same_day(t, dur, t0=0.3):
    """Two places, the same Sunday."""
    img = _grad((18, 20, 26), (30, 34, 42))
    k0 = ease_out(prog(t, t0, 0.5))
    k1 = ease_out(prog(t, t0 + 1.2, 0.5))
    label(img, "DOMINGO 15 DE MARZO DE 1885", W / 2, 150, ease_out(prog(t, t0 - 0.2, 0.4)), 60, YELLOW)
    for i, (k, place, line) in enumerate(((k0, "ST. LOUIS", "SE ARREGLA LA HUELGA"), (k1, "VILLAGE CREEK", "SE CAE EL PUENTE"))):
        x = W * (0.28 + 0.44 * i)
        lay = img.copy()
        cv2.rectangle(lay, (int(x - 360), 300), (int(x + 360), 800), (44, 48, 58), -1)
        _blend(img, lay, k)
        label(img, place, x, 440, k, 90, WHITE)
        label(img, line, x, 600, k, 60, GREEN if i == 0 else RED)
    _tag(img, "ESQUEMA")
    return img


GREEN = (90, 200, 120)


def owners(t, dur, t0=0.3, step=0.9):
    img = _grad((16, 18, 24), (32, 36, 44))
    items = (("TEXAS & PACIFIC", "1871"), ("MISSOURI PACIFIC", "1976"), ("UNION PACIFIC", "1982"))
    for i, (name, yr) in enumerate(items):
        k = ease_out(prog(t, t0 + step * i, 0.4))
        x = W * (0.2 + 0.3 * i)
        label(img, yr, x, 420, k, 60, YELLOW)
        label(img, name, x, 520, k, 70, WHITE)
        if i < 2:
            ak = ease_out(prog(t, t0 + step * i + 0.4, 0.4))
            if ak > 0:
                cv2.arrowedLine(img, (int(x + 190), 520), (int(x + 190 + 150 * ak), 520), YELLOW, 6, cv2.LINE_AA, tipLength=0.3)
    label(img, kw_default(t, t0 + step * 3, "CON LAS VÍAS: EL PUENTE, EL ARROYO Y LA LOCOMOTORA"), W / 2, 760,
          ease_out(prog(t, t0 + step * 3, 0.4)), 50, YELLOW)
    return img


def kw_default(t, at, s):
    return s


def hotel(t, dur, t0=0.3, step=1.6):
    """The hotel plan: divert the creek, dig a hole a house would fit in, lift 36 tons with a crane."""
    img = _bg("day", 0.0, 70)
    fx, fy, fa = FALLEN[0]
    _new_bridge(img)
    _bank_rails(img)
    s1 = ease_io(prog(t, t0, 0.8))
    s2 = ease_io(prog(t, t0 + step, 1.0))
    s3 = ease_io(prog(t, t0 + 2 * step, 1.4))
    if s1 < 1:
        _water(img, LOW, t, a=0.8 * (1 - s1))
    # the hole
    d = 280 * s2
    if d > 2:
        hole = np.array([[620, BED - 70], [1000, BED - 70], [960, BED - 70 + d], [660, BED - 70 + d]], np.float64)
        fill_poly(img, hole, (44, 36, 28))
        if s2 > 0.6:
            hx, hy = 810, BED - 70 + d - 20
            house = np.array([[hx - 110, hy], [hx + 110, hy], [hx + 110, hy - 130], [hx, hy - 200], [hx - 110, hy - 130]], np.float64)
            aa_poly(img, house, WHITE, 3, closed=True)
    lift = 210 * ease_io(prog(s3, 0.3, 0.7))
    if s3 > 0:
        # crane on the left bank
        base = np.array([300, GB])
        tip = np.array([300 + 520, 140])
        cv2.rectangle(img, (220, GB - 60), (400, GB), (220, 170, 40), -1)
        cv2.line(img, tuple(base.astype(int) + [0, -60]), tuple(tip.astype(int)), (220, 170, 40), 14, cv2.LINE_AA)
        hook_y = fy + 150 - lift - 40
        cv2.line(img, tuple(tip.astype(int)), (int(tip[0]), int(hook_y)), (40, 40, 40), 3, cv2.LINE_AA)
    _draw_elem(img, 0, fx, fy + 150 - lift, lerp(fa, 0.0, clamp(lift / 210)))
    labs = (("1 · DESVIAR EL ARROYO", s1), ("2 · UN HOYO DONDE CABRÍA UNA CASA", s2), ("3 · LA GRÚA: 36 TONELADAS", s3))
    for i, (txt, k) in enumerate(labs):
        label(img, txt, 1460, 200 + 70 * i, ease_out(prog(k, 0.0, 0.3)), 44, YELLOW if k >= 1 else WHITE, anchor="c")
    label(img, "UN HOTEL EN FORT WORTH", 520, 110, ease_out(prog(t, t0 - 0.2, 0.4)), 54, WHITE)
    _tag(img)
    return img


def dam(t, dur, t0=0.3):
    """Upstream dam (1957) holding back the floods that used to reach the crossing (long profile of the creek)."""
    img = _grad((92, 128, 166), (182, 196, 204))
    xs = np.linspace(0, W, 300)
    bed = 760 + 120 * (1 - xs / W) - 30 * np.sin(xs / 300.0)
    fill_poly(img, np.vstack([np.stack([xs, bed], 1), [[W, H], [0, H]]]), SOIL)
    dx = 620
    dam_top = 420
    k = ease_out(prog(t, t0, 0.6))
    if k > 0:
        dpts = np.array([[dx - 40, dam_top + (1 - k) * 400], [dx + 40, dam_top + (1 - k) * 400], [dx + 140, 900], [dx - 120, 900]], np.float64)
        fill_poly(img, dpts, CONC)
    lk = ease_io(prog(t, t0 + 0.8, 1.6))
    lvl = lerp(860, dam_top + 30, lk)
    m = xs < dx - 40
    surf = np.full(m.sum(), lvl)
    if lk > 0:
        pts = np.vstack([np.stack([xs[m], surf], 1), np.stack([xs[m][::-1], np.maximum(bed[m][::-1], lvl)], 1)])
        fill_poly(img, pts, (50, 100, 140))
    # little creek downstream
    m2 = xs > dx + 140
    aa_poly(img, np.stack([xs[m2], bed[m2] - 6], 1), (120, 92, 58), 8)
    cx = 1500
    cv2.rectangle(img, (cx - 120, int(bed[int(cx / W * 299)]) - 160), (cx + 120, int(bed[int(cx / W * 299)]) - 140), STEEL, -1)
    label(img, "EL CRUCE", cx, bed[int(cx / W * 299)] - 220, 1.0, 44, WHITE)
    label(img, "LAGO ARLINGTON", 300, lvl - 50 if lk > 0.2 else 820, ease_out(prog(t, t0 + 1.2, 0.4)), 50, WHITE)
    label(img, "REPRESA · 1957", dx, dam_top - 50, k, 54, YELLOW)
    label(img, "CORRIENTE ABAJO", 1100, 560, ease_out(prog(t, t0 + 2.0, 0.4)), 40, CYAN)
    label(img, "LAS CRECIDAS SE QUEDAN DETRÁS DEL MURO", W / 2, 130, ease_out(prog(t, t0 + 2.4, 0.4)), 54, WHITE)
    _tag(img, "ESQUEMA")
    return img


def magazine(t, dur, t0=0.3, q_t=0.8):
    """1955: the railroad's own magazine (recreated, text summarized)."""
    img = _grad((20, 20, 24), (34, 34, 40))
    k = ease_out(prog(t, t0, 0.5))
    pw, ph = 820, 900
    x0, y0 = int(W / 2 - pw / 2), int(90 + 40 * (1 - k))
    lay = img.copy()
    cv2.rectangle(lay, (x0, y0), (x0 + pw, y0 + ph), (232, 226, 210), -1)
    _blend(img, lay, k)
    label(img, "1955", W / 2, y0 + 90, k, 90, (40, 36, 34))
    label(img, "LA REVISTA DEL FERROCARRIL", W / 2, y0 + 190, k, 46, (40, 36, 34))
    cv2.line(img, (x0 + 60, y0 + 240), (x0 + pw - 60, y0 + 240), (60, 56, 52), 3)
    rng = np.random.default_rng(1)
    for j in range(8):
        yy = y0 + 300 + j * 34
        cv2.line(img, (x0 + 60, yy), (int(x0 + 60 + rng.uniform(500, 700)), yy), (190, 184, 170), 12)
    q = ease_out(prog(t, t0 + q_t, 0.5))
    label(img, "«LA 642 SIGUE", W / 2, y0 + 640, q, 74, (150, 40, 32))
    label(img, "BAJO VILLAGE CREEK»", W / 2, y0 + 730, q, 74, (150, 40, 32))
    label(img, "RECREACIÓN · TEXTO RESUMIDO", W - 260, H - 44, 0.8, 30, GREY)
    return img


def crew7(t, dur, ok_at=(0.4, 1.0, 1.6, 2.2, 2.8), six_at=99.0, miss_at=99.0, t0=0.2, title="LE FALTABAN 7 EMPLEADOS"):
    """Seven crew figures: grey = missing, green = out of the water, red = Habeck."""
    img = _grad((22, 24, 30), (40, 44, 52))
    label(img, title, W / 2, 170, ease_out(prog(t, t0, 0.4)), 62, WHITE)
    xs = np.linspace(W * 0.2, W * 0.8, 7)
    n_ok = sum(1 for a in ok_at if t >= a) + (1 if t >= six_at else 0)
    for i, x in enumerate(xs):
        col = (90, 94, 104)
        if i < n_ok:
            col = GREEN
        if i == 6 and t >= miss_at:
            col = RED
        y = 560
        cv2.circle(img, (int(x), y - 120), 38, col, -1, cv2.LINE_AA)
        fill_poly(img, np.array([[x - 60, y + 110], [x - 48, y - 60], [x + 48, y - 60], [x + 60, y + 110]], np.float64), col)
        if i == 5 and t >= six_at:
            label(img, "ROACH", x, y + 170, ease_out(prog(t, six_at, 0.3)), 40, GREEN)
        if i == 6 and t >= miss_at:
            label(img, "HABECK", x, y + 170, ease_out(prog(t, miss_at, 0.3)), 44, RED)
    cnt = n_ok
    label(img, f"FUERA DEL AGUA: {cnt}", W / 2, 900, 1.0 if cnt else 0.0, 56, GREEN)
    _tag(img, "ESQUEMA")
    return img


def baggage(t, dur, t0=0.3):
    """Cutaway of the baggage and express car with the safe and the express messenger."""
    img = _grad((30, 34, 40), (70, 74, 80))
    s = 2.4
    x, y = 1500, 760
    cv2.rectangle(img, (0, y + 4), (W, H), (52, 46, 40), -1)
    _rails(img, 0, W, y)
    pcar(img, x, y - 1, s, 0.0, CARS[1][1], windows=False)
    # cutaway window
    k = ease_out(prog(t, t0 + 0.4, 0.6))
    if k > 0:
        x0, x1 = x - s * CAR_L * 0.72, x - s * CAR_L * 0.28
        y0, y1 = y - s * 104, y - s * 30
        lay = img.copy()
        cv2.rectangle(lay, (int(x0), int(y0)), (int(x1), int(y1)), (34, 28, 22), -1)
        # crates
        for j in range(3):
            cv2.rectangle(lay, (int(x0 + 20 + j * 70), int(y1 - 70 - 10 * j)), (int(x0 + 80 + j * 70), int(y1)), (128, 96, 60), -1)
        # the safe
        sx0, sy0 = int(x0 + 260), int(y1 - 120)
        cv2.rectangle(lay, (sx0, sy0), (sx0 + 120, int(y1)), (70, 74, 80), -1)
        cv2.rectangle(lay, (sx0 + 10, sy0 + 10), (sx0 + 110, int(y1) - 10), (96, 100, 108), 3)
        cv2.circle(lay, (sx0 + 60, sy0 + 60), 18, (200, 180, 90), 3, cv2.LINE_AA)
        # messenger silhouette
        _man(lay, int(x0 + 420), int(y1), 1.6, 0.0)
        _blend(img, lay, k)
        label(img, "LA CAJA FUERTE", sx0 + 60, sy0 - 50, ease_out(prog(t, t0 + 1.0, 0.4)), 44, YELLOW)
    label(img, "VAGÓN DEL EQUIPAJE Y LOS ENVÍOS", W / 2, 150, ease_out(prog(t, t0, 0.4)), 58, WHITE)
    label(img, "LA CUIDABA UN EMPLEADO DE MENSAJERÍA", W / 2, 230, ease_out(prog(t, t0 + 1.6, 0.4)), 46, YELLOW)
    _tag(img)
    return img


def pit(t, dur, phase="found", t0=0.3):
    """Stockman's hole: the rusted stack near the top, nothing below it, nothing to the sides."""
    img = _grad((110, 140, 170), (190, 200, 206))
    gl = 380
    cv2.rectangle(img, (0, gl), (W, H), SOIL, -1)
    for i in range(7):
        yy = gl + 70 + i * 95
        xs = np.linspace(0, W, 200)
        aa_poly(img, np.stack([xs, yy + 8 * np.sin(xs / (90 + 13 * i) + i)], 1), MUD_DK if i % 2 else MUD, 4)
    cx = W / 2
    if phase == "found":
        d = lerp(120, 330, ease_io(prog(t, t0, 1.6)))
        w0, w1 = 520, 360
    else:
        d = lerp(330, 820, ease_io(prog(t, t0, 1.8)))
        w0 = lerp(520, 1100, ease_io(prog(t, t0 + 1.8, 1.2)))
        w1 = lerp(360, 900, ease_io(prog(t, t0 + 1.8, 1.2)))
    hole = np.array([[cx - w0 / 2, gl], [cx + w0 / 2, gl], [cx + w1 / 2, gl + d], [cx - w1 / 2, gl + d]], np.float64)
    fill_poly(img, hole, (46, 38, 30))
    # the stack piece, lying across near the top
    sy = gl + 250
    k = ease_out(prog(t, t0 + 0.9, 0.5)) if phase == "found" else 1.0
    if k > 0:
        pts = np.array([[cx - 150, sy - 34], [cx + 150, sy - 50], [cx + 156, sy + 26], [cx - 144, sy + 40]], np.float64)
        lay = img.copy()
        fill_poly(lay, pts, (122, 70, 44))
        for j in range(9):
            q = pts[0] + (pts[1] - pts[0]) * (j / 9)
            cv2.circle(lay, tuple((q + [10, 30]).astype(int)), 7, (90, 50, 34), -1, cv2.LINE_AA)
        _blend(img, lay, k)
        label(img, "LA CHIMENEA", cx + 360, sy - 10, k, 46, YELLOW)
    _man(img, cx - w0 / 2 - 60, gl, 1.4, t, work=True)
    if phase == "found":
        label(img, "UN TUBO DE HIERRO, PODRIDO DE ÓXIDO", W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        label(img, "¿Y DEBAJO, LA LOCOMOTORA?", W / 2, 200, ease_out(prog(t, t0 + 1.6, 0.4)), 50, YELLOW)
    else:
        label(img, "SIGUIÓ CAVANDO", W / 2, 120, ease_out(prog(t, t0, 0.4)), 54, WHITE)
        nk = ease_out(prog(t, t0 + 1.3, 0.4))
        label(img, "DEBAJO: NADA", cx, min(gl + d - 80, H - 190), nk, 60, RED)
        label(img, "A LOS LADOS, TAMPOCO", W / 2, 200, ease_out(prog(t, t0 + 2.9, 0.4)), 50, RED)
    _tag(img)
    return img

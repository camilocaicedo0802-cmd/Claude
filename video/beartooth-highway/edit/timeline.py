"""The edit: every shot of the Beartooth Highway video, synced to the voice-over (times in seconds)."""
import os
import re
import sys

import cv2

import gfx2 as G2
import gfx4 as G4
import gfx5 as G5
import gfx8 as G8
import gfx7 as G7
import gfx16 as G16
import gfx17 as G17
import gfx18 as G18
import gfx19 as G19
import gfx20 as G20
import gfx21 as G21
import gfx22 as G22
import gfx23 as G23
import gfx24 as G24
import gfx25 as G25
import gfx26 as G26
import gfx27 as G27
import gfx3 as G3
import gfx9 as G9
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1188.780408
ARCH = dict(grain=11, dust=0.5, flicker=0.035, vignette=1.0)
CLEAN = dict(grain=4, vignette=0.75)
GFX = dict(grain=3, vignette=0.45)
DARK = dict(grain=6, vignette=1.0)
BLUE = (110, 170, 220)
GREY_ = (160, 160, 160)
IMG = os.path.join(ROOT, "assets", "img")
VIDDIR = os.path.join(ROOT, "assets", "vid")

WM = "Wikimedia Commons"
LOC_ = "Library of Congress"


def w(word, near, window=8.0):
    try:
        return words.at(word, near, window)
    except KeyError:
        print(f"[anchor] {word!r} not found near {near}; using {near}", file=sys.stderr)
        return near


# ------------------------------------------------------------------ helpers
def _key(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("l", "i").replace("1", "i").replace("o", "0"))


_FILES = {}


def res(path):
    """Unsplash ids read off contact sheets can confuse I/l/1 and O/0: map to the file on disk."""
    if os.path.exists(os.path.join(IMG, path)) or not path.startswith("u_"):
        return path
    if not _FILES:
        for f in os.listdir(IMG):
            if f.startswith("u_"):
                _FILES[_key(f)] = f
    return _FILES.get(_key(path), path)


def pick(primary, fallback):
    return primary if os.path.exists(os.path.join(IMG, res(primary))) else fallback


def kb(path, m="in", g="doc", z=1.0, **kw):
    cams = {
        "in": ((0.5, 0.5, z), (0.5, 0.5, z * 1.16)),
        "out": ((0.5, 0.5, z * 1.16), (0.5, 0.5, z)),
        "l": ((0.38, 0.5, z * 1.15), (0.62, 0.5, z * 1.15)),
        "r": ((0.62, 0.5, z * 1.15), (0.38, 0.5, z * 1.15)),
        "up": ((0.5, 0.62, z * 1.15), (0.5, 0.38, z * 1.15)),
        "down": ((0.5, 0.38, z * 1.15), (0.5, 0.62, z * 1.15)),
        "punch": ((0.5, 0.5, z * 1.05), (0.5, 0.5, z * 1.35)),
    }
    c0, c1 = kw.pop("cam0", None), kw.pop("cam1", None)
    if c0 is None:
        c0, c1 = cams[m]
    return Still(res(path), c0, c1, grade=g, **kw)


def fr(path, cap=None, g="archival", **kw):
    return Framed(res(path), cap, grade=g, **kw)


def L(lid, fallback, cap=None, g="archival"):
    """Library of Congress picture (framed) if downloaded, else the fallback base."""
    f = f"l_{lid}.jpg"
    if os.path.exists(os.path.join(IMG, f)):
        return fr(f, cap, g)
    return fallback


def has(f):
    return os.path.exists(os.path.join(IMG, f))


USED_VID = set()
_DUR = {}


def _clipdur(f):
    if f not in _DUR:
        import subprocess
        try:
            _DUR[f] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                            os.path.join(VIDDIR, f)], capture_output=True, text=True).stdout.strip())
        except ValueError:
            _DUR[f] = 0.0
    return _DUR[f]


class Clip(Video):
    """Stock clip that never runs past its end: the start is pulled back (and the clip slowed a little) to fit the shot."""

    def setup(self, dur):
        self.dur = dur
        cd = _clipdur(self.path)
        if cd > 0:
            if dur * self.speed > cd - 0.15:
                self.speed = max(0.5, (cd - 0.15) / max(dur, 1e-3))
            self.start = max(0.0, min(self.start, cd - 0.1 - dur * self.speed))


MISSING = []


def V(vid, fallback=None, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0, m="in", cx=0.5, cy=0.5):
    """vid = 'mk_1606' (Mixkit), 'dv_1013236_39' (DVIDS cut), 'wv_…' (Wikimedia) or a bare Mixkit id.
    Falls back to a still or a dark card."""
    name = vid if isinstance(vid, str) and vid[:3] in ("mk_", "fp_", "dv_", "wv_", "np_") else f"mk_{vid}"
    f = name + ".mp4"
    if os.path.exists(os.path.join(VIDDIR, f)):
        USED_VID.add(name)
        c = Clip(f, start, speed, g, z0, z1)
        c.cx, c.cy = cx, cy
        return c
    MISSING.append(name)
    if fallback:
        return kb(fallback, m, g)
    return Solid("dark_grid")


def cus(fn, **kw):
    return Custom(fn, **kw)


def warp(fn, a, b, **kw):
    return Custom(lambda t, d: fn(a + b * t, d, **kw))


def portada(title, base, years=None, sub=None):
    """Section opener (no chapter number): the title over a clip that keeps running, 2-3 s, no fade to black."""
    ovs = [Darken(0.42, 0.0, 0.25)]
    if years:
        ovs.append(BigText(years, "bebas", 50, YELLOW, (0.5, 0.38), 0.05, None, "up", tracking=6))
    ovs.append(BigText(title, "serif", 104, WHITE, (0.5, 0.5), 0.15, None, "up"))
    ovs.append(FnOverlay(_underline, y=0.6, t0=0.35))
    if sub:
        ovs.append(BigText(sub, "bebas", 44, WHITE, (0.5, 0.68), 0.5, None, "up", tracking=3))
    return base, ovs


def _underline(img, t, dur, y=0.62, t0=0.5, wmax=560):
    k = ease_out(prog(t, t0, 0.6)) * (1 - prog(t, dur - 0.3, 0.3))
    if k > 0:
        x0 = int(960 - wmax * k)
        cv2.rectangle(img, (x0, int(1080 * y)), (int(960 + wmax * k), int(1080 * y) + 8), YELLOW, -1)


def question(lines, hl, y=0.5, size=72):
    out, t = [], 0.15
    for wd in lines.split():
        st_ = "h" if wd.strip("¿?,.").lower() in hl else "n"
        out.append((wd, t, st_))
        t += 0.11
    return [Rich(out, 0.5, y, 0.72, size)]


def rich(text, hl=(), t0=0.15, step=0.12, y=0.5, size=62, maxw=0.7, red=()):
    out, t = [], t0
    for wd in text.split():
        k = wd.strip("¿?,.:«»…").lower()
        out.append((wd, t, "h" if k in hl else ("r" if k in red else "n")))
        t += step
    return Rich(out, 0.5, y, maxw, size)


def big(text, t0=0.2, y=0.82, size=66, col=WHITE, anim="up", t1=None):
    return BigText(text, "bebas", size, col, (0.5, y), t0, t1, anim, tracking=4)


def torch(path=((0.3, 0.55), (0.7, 0.45)), r=440, t0=0.0, amb=0.13):
    return FnOverlay(G5.flashlight, path=path, r=r, t0=t0, amb=amb)


def postshake(amt):
    def f(img, t, dur):
        return G2.shake_frame(img, t, amt)
    return f


def mp(name, cams, layers, title=None):
    return M.MapScene(name, cams, layers, title)


def card(lines, base="dark_grid"):
    """Typographic card on a dark background: lines = [(text, size, color, y, t0)]."""
    return Solid(base), [BigText(tx, "bebas", sz, col, (0.5, y), t0, None, "up", tracking=4) for tx, sz, col, y, t0 in lines]
# ------------------------------------------------------------------ Beartooth Highway (US 212, Montana - Wyoming) specifics
import json

F = lambda i: f"f_{i}.jpg"
U = lambda i: f"u_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
GREEN_ = (90, 200, 120)
CYAN_ = (120, 200, 240)
ORANGE_ = (240, 150, 60)
GREYC = (170, 170, 170)
CAP_LOC = "Library of Congress"
ILU = "Imagen ilustrativa"
REC = "RECREACIÓN"

with open(os.path.join(ROOT, "work", "flickr.json")) as _f:
    _FL = json.load(_f)
_LIC = {"Public Domain Mark": "dominio público", "No known copyright restrictions": "sin restricciones conocidas", "CC0 1.0": "CC0",
        "United States Government Work": "obra del gobierno de EE. UU."}


def FC(i):
    """On-screen credit for a Flickr photo: author · licence."""
    r = _FL.get(str(i)) if isinstance(_FL, dict) else None
    if not r:
        return "Flickr"
    a = r.get("author") or r.get("alias") or "Flickr"
    return f"{a} · {_LIC.get(r.get('license', ''), r.get('license', ''))}"


# ------------------------------------------------------------------ geography (lon, lat)
with open(os.path.join(ROOT, "work", "bt_lines.json")) as _f:
    _LN = json.load(_f)
US212 = [tuple(p) for p in _LN["us212"]]            # Red Lodge -> north-east entrance of Yellowstone
NORTH = [tuple(p) for p in _LN["north"]]             # Red Lodge -> Laurel (I-90)
I90 = [tuple(p) for p in _LN["i90"]]                 # Laurel -> Sturgis
_C = M.COORDS


def _near(line, at):
    return min(range(len(line)), key=lambda i: (line[i][0] - at[0]) ** 2 + (line[i][1] - at[1]) ** 2)


_ip, _is = _near(US212, _C["bt_pass"]), _near(US212, _C["bt_store"])
UP = US212[:_ip + 1]                                 # Red Lodge -> the summit
TO_STORE = US212[:_is + 1]                           # Red Lodge -> the Top of the World store
STATE = [(-110.6 + 0.05 * i, 45.0) for i in range(40)]


def R(ll, t0=0.3, draw=1.4, color=YELLOW, width=7, dash=None, t1=None, traffic=None, speed=None):
    d = dict(type="route", ll=ll, t0=t0, draw=draw, color=color, width=width)
    if dash:
        d["dash"] = dash
    if t1 is not None:
        d["t1"] = t1
    if traffic:
        d["traffic"] = traffic
        d["speed"] = speed or 140
    return d


def _dense(pts, n=40):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return out + [tuple(pts[-1])]


def PIN(at, label, t0=0.5, side="r", size=36, color=YELLOW, t1=None):
    d = dict(type="pin", at=at, t0=t0, label=label, side=side, box=True, size=size, color=color)
    if t1 is not None:
        d["t1"] = t1
    return d


def LAB(at, text, t0=0.5, size=36, color=WHITE, dx=0, dy=0):
    return dict(type="label", at=at, text=text, t0=t0, size=size, box=True, color=color, dx=dx, dy=dy)


_KEYS = {}


def _ukey(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("l", "i").replace("1", "i").replace("o", "0"))


OBJ_K = set()
# Flickr photos that are not the Beartooth Highway or its towns
ILU_F = {"14590078943", "14711498635", "14731361813", "15913773564", "17217780198", "18096384978", "21860257355", "24178424432",
         "25192696968", "26436053338", "26553713323", "26834912717", "2883041676", "29441030142", "29624126335", "31976041554",
         "3153050377", "32005893", "32006264", "3316373539", "36419879443", "38761826980", "40092163102", "4198416142", "44101848741",
         "466124799", "4843352870", "51264326654", "52103294408", "52396992644", "52407184530", "52639738314", "53069042146",
         "53242929666", "53684151808", "54197437312", "55087338946", "6941859165", "7850827378", "8384529622", "8936230762",
         "9685746013", "13257482163", "1347968781", "13784599493", "23634116766", "12649290573"}
NOTE = [("np_", ILU), ("mk_", ILU), ("dv_", ILU)]


def _notes(S):
    """Stock clips and stock stills of places get a small 'imagen ilustrativa' line unless the shot already has a caption."""
    from gfx import Caption
    for sh in S:
        b = sh.base
        p = os.path.basename(getattr(b, "path", "") or "")
        if any(isinstance(o, Caption) for o in sh.ov):
            continue
        if any(type(o).__name__ in ("FnOverlay", "LowerThird") for o in sh.ov):
            continue
        if isinstance(b, Clip):
            for pre, txt in NOTE:
                if p.startswith(pre):
                    sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                    break
        elif p.startswith("u_") and _ukey(p[2:-4]) not in OBJ_K:
            sh.ov = list(sh.ov) + [Caption(ILU, None, 0.3)]
        elif p.startswith("f_") and p[2:-4] in ILU_F:
            sh.ov = list(sh.ov) + [Caption(ILU, FC(p[2:-4]), 0.3)]
    return S


def _declutter(S):
    from gfx import Badge, BigText, Caption, Rich
    for sh in S:
        caps = [o for o in sh.ov if isinstance(o, Caption)]
        if not caps:
            continue
        low = [o for o in sh.ov if (isinstance(o, BigText) and o.pos[1] > 0.75) or (isinstance(o, Rich) and o.y > 0.75)]
        if not low:
            continue
        top = [o for o in sh.ov if (isinstance(o, BigText) and o.pos[1] < 0.3) or (isinstance(o, Rich) and o.y < 0.3) or isinstance(o, Badge)]
        if not top:
            for o in low:
                if isinstance(o, BigText):
                    o.pos = (o.pos[0], 0.11)
                else:
                    o.y = 0.13
        else:
            for c in caps:
                c.y = 0.68
    return S


def _topshade(img, t, dur):
    """Soft dark band behind a title at the top of a bright photo (snow, white skies)."""
    import numpy as np
    h = int(img.shape[0] * 0.27)
    strip = img[:h]
    lum = float(strip[::8, ::8].mean())
    k = min(0.62, max(0.0, (lum - 60) / 130.0) * 0.62)
    if k > 0.02:
        g = (1.0 - k * np.clip(1.25 - np.linspace(0, 1.25, h), 0, 1) ** 0.8).astype(np.float32)[:, None, None]
        img[:h] = (strip * g).astype(img.dtype)


def _shade(S):
    from gfx import BigText
    for sh in S:
        if type(sh.base).__name__ in ("Still", "Clip") and any(isinstance(o, BigText) and o.pos[1] < 0.2 for o in sh.ov) \
                and not any(type(o).__name__ == "Darken" for o in sh.ov):
            sh.ov = [FnOverlay(_topshade)] + list(sh.ov)
    return S


def _room(S):
    """Framed pictures with a title on top get a smaller frame, so the title sits above it."""
    from gfx import BigText, Framed
    for sh in S:
        if isinstance(sh.base, Framed) and any(isinstance(o, BigText) and o.pos[1] < 0.12 for o in sh.ov):
            sh.base.box = (0.76, 0.68)
            sh.base.cyf = 0.51
    return S


def LC(lid, cap, g="archival"):
    return L(lid, Solid("dark_grid"), cap if CAP_LOC in cap else cap + " · " + CAP_LOC, g)


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def P(t, img, txt, cap=None, sub=None, m="in", g="doc", col=WHITE, size=62, y=0.86, extra=(), tr=None, tex=None):
        ov = [big(txt, 0.1, y, size, col)] if txt else []
        if cap:
            ov.append(Caption(cap, sub, 0.3))
        add(t, kb(img, m, g), ov + list(extra), tr=tr, td=0.15 if tr else 0.0,
            tex=tex or (ARCH if g in ("archival", "faded") else CLEAN))

    def Pu(t, i, txt, m="in", **kw):
        P(t, U(i), txt, m=m, **kw)

    def PF(t, i, txt, cap, m="in", **kw):
        """Flickr photo with its caption and licence credit."""
        P(t, F(i), txt, cap, FC(i), m=m, **kw)

    def PL(t, lid, txt, cap, col=WHITE, size=56, extra=(), g="archival"):
        add(t, LC(lid, cap, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra),
            tex=ARCH if g == "archival" else CLEAN)

    def PLK(t, lid, txt, cap, m="in", col=WHITE, size=62, g="archival", extra=()):
        """Library of Congress picture full screen (Ken Burns) with its caption."""
        P(t, f"l_{lid}.jpg", txt, cap if CAP_LOC in cap else cap + " · " + CAP_LOC, None, m=m, g=g, col=col, size=size,
          extra=extra)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        lights = [o for o in extra if isinstance(o, FnOverlay)]
        rest = [o for o in extra if not isinstance(o, FnOverlay)]
        add(t, base, lights + ([big(txt, 0.0, y, size, col)] if txt else []) + rest, tr=tr, td=0.15 if tr else 0.0, tex=tex,
            post=post)

    def NP(t, name, txt, start=0.0, col=WHITE, size=64, extra=(), speed=1.0):
        Vt(t, V("np_" + name, None, start, "doc", speed=speed), txt, col, size, extra=extra)

    def B(t, i, txt, m="in", cap="Beartooth Highway", **kw):
        """Photo of the real highway or its mountains."""
        PF(t, i, txt, cap, m, **kw)

    def I(t, i, txt, m="in", **kw):
        """Stand-in photo: 'imagen ilustrativa' and credit."""
        PF(t, i, txt, ILU, m, **kw)

    def H4(t, lid, txt, m="in", cap="Beartooth Highway, 2004", **kw):
        """HAER photo of the highway (2004, black and white), full screen."""
        PLK(t, f"{lid}p", txt, cap, m, **kw)

    def FRM(t, i, txt, cap, g="faded", col=WHITE, size=62):
        """Portrait photo or postcard, framed."""
        add(t, fr(F(i), None, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + [Caption(cap, FC(i), 0.3)],
            tex=ARCH if g in ("faded", "archival") else CLEAN)

    def D(t, name, txt, start=0.0, col=WHITE, size=64, extra=(), speed=1.0, **kw):
        """Clip by its full name (dv_, mk_ or np_)."""
        Vt(t, V(name, None, start, "doc", speed=speed), txt, col, size, extra=extra, **kw)

    def NAME(t, img, name, role, txt=None, m="in"):
        """Name card over a picture without that person's face (no portrait of them is used)."""
        add(t, kb(img, m, "doc"), ([big(txt, 0.1, 0.1, 60)] if txt else []) + [LowerThird(name, role, 0.3)], tex=CLEAN)

    def G(t, fn, tr=None, **kw):
        add(t, cus(fn, **kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CARD(t, lines, tr=None):
        add(t, *card(lines), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def QUOTE(t, base, text, hl=(), who=None, size=62):
        ov = [Darken(0.62), rich(text, hl, 0.15, step=0.1, y=0.46, size=size, maxw=0.78)]
        if who:
            ov.append(big(who, 1.0, 0.78, 44, YELLOW))
        add(t, base, ov, tex=DARK)

    def Q(t0, text, hl, base, badge):
        add(t0, base, [Darken(0.6), Badge(badge, 0.2, None)] + question(text, hl, size=74), tr="glitch", td=0.3, tex=DARK)

    def MAP(t, name, cams, layers, ov=(), tr="zoom"):
        add(t, mp(name, cams, layers), list(ov), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CNT(t, base, a, b, fmt, sub, size=170, y=0.44, extra=(), tex=CLEAN):
        add(t, base, [Darken(0.45), Counter(a, b, fmt, sub, 0.0, 0.8, (0.5, y), size)] + list(extra), tex=tex)

    def SUBS(t, base, line="VÍAS OLVIDADAS"):
        add(t, base, [Darken(0.45), FnOverlay(G2.subscribe), big(line, 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    def STAMP(t, base, word, txt=None, tex=CLEAN, size=130):
        add(t, base, [Darken(0.35), Stamp(word, 0.25, RED, (0.5, 0.46), -10, size)] + ([big(txt, 0.1, 0.86, 58)] if txt else []),
            tex=tex)

    def PORT(t, title, base, years=None, sub=None):
        add(t, *portada(title, base, years, sub), tr="flash", td=0.2, tex=CLEAN)

    CUR, FRIO, PUE = ("A MEDIAS", GREYC), ("SE ACERCÓ MÁS", GREYC), ("AHÍ TIENES POR QUÉ|SON TANTOS", YELLOW)

    # ============================== INTRO (0 - 59): a cut every 1.5-2.5 s for the first 30 s
    NP(0.0, "brrider", "UNA MOTO ENTRA EN UNA CURVA SUAVE…", 0.0, size=70)
    G(1.72, G27.gaze, mode="soft", txt="…Y NO SALE", t0=-0.3)
    B(2.78, 4886497591, "EL QUE LA MANEJABA NO BAJÓ CON VIDA", "punch", size=68)
    B(5.68, 53922869721, "30 DE JULIO DE 2026", "in", cap="Beartooth Pass", size=104, col=YELLOW)
    B(8.3, 50387928941, "UN DÍA PRECIOSO", "l", size=88)
    add(10.1, kb(F(4886496689), "l", "doc"), [Darken(0.35, 0.0, 0.2), BigText("BEARTOOTH", "serif", 130, WHITE, (0.5, 0.42), 0.05, None, "up"),
                                              BigText("HIGHWAY", "serif", 130, YELLOW, (0.5, 0.56), 0.2, None, "up"),
                                              FnOverlay(_underline, y=0.665, t0=0.3), big("LA CARRETERA MÁS ALTA DE MONTANA", 0.7, 0.745, 52)],
        tr="flash", td=0.2, tex=CLEAN)
    B(12.76, 51200813614, "UNO PENSARÍA QUE LO PELIGROSO…", "punch", cap="Limpieza de nieve en la Beartooth Highway, 2021", size=66)
    B(14.94, 4886496239, "…ES LA NIEVE", "in", size=100, col=CYAN_)
    G(17.17, G27.calendar, mode="maju", t0=-0.3)
    B(20.3, 52532904091, "CON NIEVE EN LA ORILLA, NI UNA MOTO", "l", cap="Meseta Beartooth", size=64)
    G(22.92, G27.calendar, mode="full", t0=-0.75)
    B(25.3, 53921975547, "CON SOL Y FLORES, SIETE CHOQUES", "punch", cap="Beartooth Pass", size=68, col=YELLOW)
    D(27.06, "dv_703571_14", "LOS QUE LA CONOCEN DAN…", 0.0, size=66)
    G(28.86, G27.board, mode="bet3", t0=0.0, step=0.3)
    B(30.56, 54533983621, "LAS CURVAS", "punch", cap="Beartooth Highway, 2025", size=110, col=YELLOW)
    B(32.46, 7993616544, "MUCHAS VECES, SIN BARANDAL", "l", size=70)
    G(34.7, G27.edge, mode="line", t0=0.0)
    B(37.38, 52589083565, "EL FRÍO DE LA CIMA", "in", cap="Meseta Beartooth, Montana", size=90, col=CYAN_)
    D(39.66, "dv_153532_13", "TE APAGA LAS MANOS…", 2.2, size=72)
    B(42.82, 209600143, "UN PUEBLO QUE VIVE DE LOS TURISTAS", "in", cap="Red Lodge, Montana", size=66, col=YELLOW)
    FRM(46.7, 39384383382, "CASI 100 AÑOS INVITÁNDOLOS A SUBIR", "Postal antigua: Beartooth Switchbacks", size=56)
    B(48.52, 52466061061, "ES VERDAD, PERO LAS CURVAS ESTÁN TODO EL AÑO", "l", cap="Rock Creek Canyon, Montana", size=60)
    B(52.48, 27436134877, "Y EN JUNIO HACE TODAVÍA MÁS FRÍO", "in", cap="Beartooth Highway, primavera de 2018", size=64)
    Q(55.66, "¿Por qué esta carretera mata justo en julio?", ("mata", "justo", "julio"), kb(F(4887101538), "in"), "LA PREGUNTA")

    # ============================== EL PUEBLO Y LA CIMA (59 - 121)
    PORT(59.4, "EL PUEBLO Y LA CIMA", kb(F(209600143), "l"), None)
    D(62.2, "mk_18316", "EN LO ÚLTIMO QUE PIENSA UNO ES EN EL FRÍO", 1.0, size=60)
    MAP(64.44, "bt_reg", [(0, -109.7, 45.15, 0.8), (3.0, -109.30, 45.17, 1.25)],
        [R(US212, 0.0, 0.01, (150, 150, 150), 5), PIN("bt_redlodge", "RED LODGE", 0.7, "r", 44), PIN("bt_billings", "BILLINGS", 0.2, "l", 32, WHITE)],
        [Badge("DONDE EMPIEZA LA SUBIDA", 0.3, None)])
    B(67.56, 4915787441, "100 °F EN EL PUEBLO", "in", cap="Pueblo en la ruta de Beartooth Pass", size=88, col=ORANGE_)
    FRM(69.62, 50388105182, "MENOS DE UNA HORA DESPUÉS: CASI 11.000 PIES", "La cima de Beartooth Pass", g="doc", col=YELLOW, size=60)
    G(73.96, G27.climb, mode="temp", t0=-2.2)
    B(76.58, 47995508461, "LO CUENTA UN SARGENTO DE LA PATRULLA DE MONTANA", "l", cap="Sunlight Basin, Wyoming", size=54)
    B(79.14, 4886494071, "Y HABLA DEL MISMO DÍA", "in", size=76)
    B(81.6, 52505127207, "DESDE EL PUEBLO ESO NO SE NOTA", "l", cap="Rock Creek Canyon, Montana", size=66)
    B(83.36, 4887102478, "UNA MONTAÑA PRECIOSA Y UN CIELO LIMPIO", "in", size=60)
    MAP(86.84, "bt_loc", [(0, -109.40, 45.10, 0.85), (5.4, -109.46, 45.0, 1.35)],
        [PIN("bt_redlodge", "RED LODGE", 0.1, "r", 36, WHITE), R(UP, 0.3, 3.6, YELLOW, 8), R(STATE, 1.6, 0.8, CYAN_, 6, dash=18),
         LAB((-109.62, 45.0), "MONTANA", 2.2, 40, WHITE, dx=0, dy=-46), LAB((-109.62, 45.0), "WYOMING", 2.6, 40, CYAN_, dx=0, dy=46),
         PIN("bt_pass", "LA CIMA", 4.0, "r", 36)], [Badge("A MEDIA SUBIDA CRUZA UNA LÍNEA", 0.3, None)])
    I(92.6, 12649290573, "POR ESO LOS CONTÓ LA PATRULLA DE WYOMING", "in", size=58)
    MAP(95.96, "bt_reg", [(0, -109.62, 44.92, 1.15), (3.2, -109.62, 44.88, 1.25)],
        [R(US212, 0.0, 1.0, YELLOW, 8), LAB((-109.50, 44.965), "US 212 · BEARTOOTH", 0.5, 34, YELLOW, dx=120, dy=-48),
         LAB("bt_chief", "WY 296 · LA VECINA", 1.2, 34, WHITE)], [Badge("LAS CUENTAN JUNTAS", 0.2, None)])
    G(99.42, G27.seven, t0=0.0)
    NP(103.7, "brmotos", "MUCHOS EMPEZABAN IGUAL", 0.0, size=74)
    D(106.7, "dv_880977_83", "UNA MOTO ENTRANDO EN UNA CURVA", 1.6, size=66)
    G(109.02, G27.board, mode="bet3", t0=0.0, title="HAZ TU APUESTA", times=(2.4, 3.4, 4.2))
    B(114.1, 52533375850, "LAS TRES TIENEN PARTE DE LA CULPA", "l", cap="Meseta Beartooth", size=66)
    G(116.24, G27.board, mode="bet", t0=-1.4, step=0.5, title="PERO HAY UNA CUARTA")
    D(119.1, "mk_1", "Y ESA LA TRAES TÚ DE CASA", 9.5, col=YELLOW, size=74)

    # ============================== LAS CURVAS (121 - 300)
    PORT(121.54, "LAS CURVAS", kb(F(54534326730), "l"), None)
    B(124.1, 52532903601, "EN LA BEARTOOTH, SOBRAN", "in", cap="Meseta Beartooth", size=78)
    G(126.44, G27.climb, mode="ft", t0=0.0)
    MAP(129.24, "bt_top", [(0, -109.455, 45.02, 1.0), (2.9, -109.425, 45.03, 1.55)],
        [R(US212, 0.0, 1.8, YELLOW, 8)], [Badge("NO HAY ESPACIO PARA SUBIR EN LÍNEA RECTA", 0.2, None)])
    G(132.32, G27.stack, t0=0.0)
    B(135.88, 54533983621, "COMO UNA MANGUERA TIRADA EN UNA ESCALERA", "down", cap="Beartooth Highway, 2025", size=58)
    B(138.44, 52466062141, "EL PORTAVOZ DE LA PATRULLA DE WYOMING DIJO QUE…", "in", cap="Las herraduras, desde el otro lado del cañón", size=54)
    G(141.84, G27.ekg, t0=0.0, morph_t=2.0)
    B(146.44, 52463548957, "DESDE EL MIRADOR SE VE…", "in", cap="Rock Creek Canyon, Montana", size=72)
    H4(149.42, 364280, "…EL ASFALTO POR EL QUE PASASTE HACE MINUTOS", "in", size=58)
    H4(152.54, 364286, "LO QUE FALTA ES ESPACIO PARA ARREPENTIRSE", "punch", size=60)
    G(155.3, G27.edge, mode="compare", t0=0.0)
    G(158.12, G27.edge, mode="line", t0=0.0)
    B(161.62, 4887096980, "EL CHOQUE DE SIEMPRE", "in", size=84)
    D(164.3, "dv_418731_62", "EL MOTOCICLISTA ENTRA EN LA CURVA…", 4.05, size=62, speed=0.7)
    G(166.9, G27.gaze, mode="line", txt="SE LE VAN LOS OJOS A LA RAYA", sub="CORRIGE DE MÁS… Y SE SALE", t0=0.0)
    D(170.52, "mk_39917", "LA MOTO VA ADONDE ÉL ESTÁ MIRANDO", 0.5, size=68)
    G(175.52, G27.gaze, mode="exit", txt="LOS OJOS A LA SALIDA", sub="Y NUNCA A LA ORILLA", t0=0.0)
    D(180.66, "dv_967435_359", "FÁCIL DE DECIR EN UN ESTACIONAMIENTO", 0.0, size=60)
    B(182.84, 47995551541, "ALLÁ ARRIBA, CON EL VACÍO A UN LADO…", "l", cap="Gardner Lake, junto a Beartooth Pass", size=62)
    B(185.62, 46267951784, "…TODO EL CUERPO PIDE MIRAR LA RAYA", "r", cap="Beartooth Highway, Wyoming", size=64)
    G(188.42, G27.gaze, mode="line", txt="EL QUE LA MIRA…", sub="…VA DIRECTO HACIA ELLA", t0=-0.8)
    D(191.5, "dv_1026486_125", "LE PUEDE PASAR A CUALQUIERA", 0.2, size=70)
    I(193.9, 9685746013, "TAMBIÉN AL QUE LLEVA MUCHOS AÑOS EN MOTO", "l", size=58)
    B(196.76, 50388108852, "JULIO DE 2019 · UN SÁBADO", "in", size=84, col=YELLOW)
    H4(200.36, 364278, "UN HOMBRE DE 70 AÑOS BAJABA DESDE LA PARTE ALTA", "l", size=54)
    D(203.2, "dv_703571_14", "IBAN DOS, Y LOS DOS CON CASCO", 4.4, size=68)
    G(206.3, G27.gaze, mode="tight", txt="CURVA CERRADA A LA IZQUIERDA", sub="LA MOTO SIGUIÓ DE FRENTE", t0=0.0)
    PF(211.26, 52464124981, "CAYÓ EN EL CAUCE SECO DE UN ARROYO", "Hellroaring Creek, Montana · Imagen ilustrativa", "down", size=62)
    H4(213.82, 364259, "ELLA QUEDÓ HERIDA. ÉL MURIÓ AHÍ MISMO", "in", size=62)
    H4(217.0, 364276, "AQUELLA CURVA ERA CERRADA", "l", size=74)
    H4(219.78, 364258, "ESAS, AL MENOS, ASUSTAN Y UNO BAJA LA VELOCIDAD", "in", size=56)
    H4(223.5, 364268, "LAS QUE ENGAÑAN MÁS: LAS QUE NO PIDEN NADA", "r", size=62, col=YELLOW)
    NP(227.42, "brrider", "SE LLEGA MÁS RÁPIDO Y CON LOS OJOS EN OTRA PARTE", 2.4, size=56)
    I(231.26, 29624126335, "BASTA UN HALCÓN QUE PASA…", "punch", size=72)
    B(232.84, 52532940426, "…O UN LAGO QUE APARECE DE GOLPE", "l", cap="Twin Lakes, Wyoming", size=68)
    H4(235.62, 364257, "AL VOLVER LOS OJOS, LA CURVA YA ESTÁ ENCIMA", "punch", size=62, col=YELLOW)
    D(239.12, "mk_39921", "LO EXPLICÓ UNA MOTOCICLISTA QUE CONOCE LA ZONA", 0.0, size=56)
    B(242.9, 52544703365, "MUCHOS NO SABEN LEER ESTAS CURVAS…", "l", cap="Montañas Beartooth", size=62)
    I(245.44, 1347968781, "…NI CUÁNDO HAY QUE EMPEZAR A FRENAR", "in", size=62)
    B(248.6, 780096411, "EL QUE MANEJA Y EL QUE VA ATRÁS MIRAN EL PAISAJE", "l", cap="Beartooth Pass", size=58)
    D(253.42, "mk_41576", "EN UN CARRO CASI SIEMPRE TIENE ARREGLO", 1.0, size=62)
    G(257.9, G27.brake, mode="car", t0=0.0)
    G(261.4, G27.brake, mode="moto", t0=-0.5)
    D(268.3, "dv_880977_76", "O LA RUEDA PATINA, Y SE ACABÓ", 0.0, size=70, col=RED_)
    G(270.62, G27.brake, mode="before", t0=0.0)
    D(273.5, "dv_880977_20", "MIDIENDO CON LOS DEDOS CUÁNTO SE APRIETA", 1.5, size=58)
    G(275.86, G27.board, mode="result", focus=0, notes={0: ("ACERTASTE|A MEDIAS", YELLOW)}, t0=0.0, title="¿APOSTASTE POR LA CURVA?")
    B(279.1, 55360742919, "EXPLICA CÓMO SE CHOCA, PERO NO EXPLICA JULIO", "l", cap="Montañas Beartooth", size=56)
    H4(282.32, 364287, "EN MAYO ERAN LAS MISMAS", "in", size=80)
    D(284.6, "dv_153532_13", "EL FRENO DE VERDAD SE APRIETA CON LOS DEDOS", 0.0, size=60, col=YELLOW)
    B(288.36, 52588391029, "Y LOS DEDOS SON LO PRIMERO QUE QUITA ESTA MONTAÑA", "in", cap="Montañas Beartooth, entre Montana y Wyoming", size=56)
    CARD(293.2, [("HAY UNA PRUEBA DE", 66, WHITE, 0.36, 0.0), ("2 SEGUNDOS", 170, YELLOW, 0.51, 0.3), ("PARA SABER SI TUS DEDOS RESPONDEN", 60, WHITE, 0.67, 1.7)])
    B(297.1, 4887099304, "LA VAS A HACER ANTES DE LLEGAR ARRIBA", "in", size=62)

    # ============================== EL FRÍO (300 - 655)
    PORT(300.0, "EL FRÍO", kb(F(52588561910), "l"), None)
    D(304.4, "mk_39912", "UN MOTOCICLISTA LA CRUZÓ EN DOS VIAJES", 0.5, size=62)
    B(307.6, 50388106192, "LOS DOS, A FINALES DE JULIO", "l", size=74)
    G(311.32, G27.climb, mode="trip", t0=0.0)
    I(316.82, 466124799, "POCO MÁS QUE UN REFRIGERADOR", "in", size=70)
    B(318.9, 2611682427, "Y UN VIENTO MUY FUERTE", "punch", cap="Cima de Beartooth Pass", size=80)
    B(320.52, 52587647902, "EN EL SEGUNDO VIAJE, AGUANIEVE", "l", cap="Montañas Beartooth, entre Montana y Wyoming", size=68)
    B(323.04, 52533842248, "AHÍ, EL FRÍO EN VERANO NO ES NOVEDAD", "in", cap="Rock Creek Canyon, Montana", size=62)
    B(325.44, 47995536901, "EN ESAS MISMAS MONTAÑAS HAY UNA CUMBRE…", "in", cap="Montañas Beartooth", size=58)
    MAP(327.84, "bt_reg", [(0, -109.55, 45.12, 1.1), (3.4, -109.70, 45.17, 1.45)],
        [R(US212, 0.0, 0.01, (150, 150, 150), 5), PIN("bt_redlodge", "RED LODGE", 0.1, "r", 32, WHITE),
         PIN("bt_froze", "FROZE TO DEATH", 1.5, "l", 46, CYAN_)], [Badge("NOMBRE OFICIAL EN LOS MAPAS", 0.2, None)])
    B(331.42, 51200033516, "«LA MONTAÑA DEL QUE MURIÓ CONGELADO»", "in", cap="Vista desde la Beartooth Highway", size=62, col=CYAN_)
    MAP(333.94, "bt_loc", [(0, -109.50, 44.99, 1.1), (4.0, -109.55, 44.955, 1.7)],
        [R(US212, 0.0, 0.01, YELLOW, 7), PIN("bt_pass", "LA CIMA", 0.3, "r", 34, WHITE), PIN("bt_store", "LA TIENDA · 9.400 PIES", 1.9, "l", 42)],
        [Badge("CASI EN LO MÁS ALTO", 0.2, None)])
    H4(338.3, 364263, "TOP OF THE WORLD: LA CIMA DEL MUNDO", "l", cap="US 212 junto a la tienda, 2004", size=62, col=YELLOW)
    B(342.52, 36014148155, "FINALES DE JUNIO DE 2026", "in", cap="Cerca de Beartooth Lake", size=88, col=YELLOW)
    I(347.32, 24178424432, "LA CARRETERA SE CERRÓ: VENÍA OTRA NEVADA", "in", size=60)
    B(351.92, 54533100737, "LA TIENDA AMANECIÓ CON 3 PULGADAS DE NIEVE", "l", cap="Beartooth Highway, 2025", size=58)
    I(354.74, 29441030142, "SACARON LAS BOTAS Y SIGUIERON TRABAJANDO", "in", size=60)
    G(358.3, G27.climb, mode="snow", t0=-0.6)
    D(363.58, "mk_39913", "EN UNA MOTO, EL TERMÓMETRO NO ES LO PEOR", 0.0, size=60)
    D(367.66, "mk_39930", "LO PEOR ES EL VIENTO", 0.0, size=96, col=CYAN_)
    D(369.44, "mk_3", "LO HACE UNO MISMO AL AVANZAR", 2.0, size=72)
    B(371.84, 43133100602, "PARADO EN UN MIRADOR, 45 °F SON UNA TARDE DE OTOÑO", "l", size=54)
    D(376.24, "mk_1", "CON UNA CHAMARRA SE AGUANTAN", 9.0, size=70)
    G(378.12, G27.windchill, t0=0.0, go=1.6)
    B(384.62, 52533185664, "A UN PASO DE LA CONGELACIÓN", "in", cap="Meseta Beartooth", size=74, col=CYAN_)
    B(387.0, 52533181839, "EL AIRE ES EL MISMO, PERO ROBA EL CALOR SIN PARAR", "l", cap="Meseta Beartooth", size=58)
    D(391.94, "mk_39920", "LO QUE UNO HACE PARA ESCAPAR SUELE EMPEORARLO", 0.0, size=56)
    D(396.04, "dv_1026486_125", "VERMONT, MUY LEJOS DE AQUÍ", 1.4, size=74, col=YELLOW)
    I(399.56, 14731361813, "ÉL MISMO LO CONTÓ", "punch", size=78)
    I(401.5, 2883041676, "SALIÓ DEL TRABAJO CON CASI 80 °F", "l", size=68)
    D(405.0, "dv_153532_13", "UNA SUDADERA Y UNOS GUANTES DE MECÁNICO", 0.0, size=58)
    CNT(407.5, V("mk_41576", None, 12.0, "doc"), 80, 50, "{:.0f} °F", "A MEDIO CAMINO", size=180, extra=[Caption(ILU, None, 0.3)])
    CNT(409.7, V("mk_52435", None, 1.0, "doc"), 0, 80, "{:.0f} MILLAS", "LE FALTABAN", size=150, extra=[Caption(ILU, None, 0.3)])
    I(411.94, 14711498635, "IBA CON LOS DEDOS TIESOS", "in", size=74)
    D(416.3, "mk_39917", "ACELERÓ", 4.0, size=150, col=YELLOW)
    D(420.4, "mk_41576", "LO PARÓ UN POLICÍA Y LO AMENAZÓ CON LA CÁRCEL", 24.5, size=58, extra=[FnOverlay(G27.cops)])
    D(424.0, "mk_39925", "ÉL, TEMBLANDO EN LA ORILLA, LO PENSÓ EN SERIO", 0.0, size=56)
    CARD(427.06, [("UNA CELDA, POR LO MENOS,", 80, WHITE, 0.42, 0.0), ("ESTARÍA CALIENTE", 140, ORANGE_, 0.57, 1.5)])
    D(430.5, "mk_39912", "ÉL, AL MENOS, SABÍA QUE TENÍA FRÍO", 5.0, size=66)
    B(433.9, 48290720801, "EN LA CIMA DE LA BEARTOOTH NO SIEMPRE ES ASÍ", "in", cap="Beartooth Pass", size=58)
    G(436.6, G27.oxygen, t0=0.0)
    NP(441.8, "cirque1", "HAY GENTE QUE SIENTE QUE VA MEDIO SEGUNDO ATRASADA", 0.0, size=54)
    B(446.0, 52588267679, "EL FRÍO AVANZA SIN QUE NADIE LO NOTE", "in", cap="Montañas Beartooth", size=64)
    D(449.12, "dv_967435_47", "MIENTRAS CALIENTA EL MOTOR…", 0.0, size=72)
    SUBS(451.6, kb(F(4886497591), "in"), "UN ENCARGO")
    add(453.7, kb(F(52532904091), "in", "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿QUÉ CARRETERA TE HA DADO", line2="MÁS MIEDO?",
                                                                           cta="A LO MEJOR LA CONTAMOS AQUÍ")], tex=DARK)
    B(457.52, 4887101538, "AHORA VAS A SUBIR TÚ", "punch", size=100, col=YELLOW)
    I(460.94, 17217780198, "EL PUEBLO ESTÁ COMIENDO HELADO", "in", size=68)
    B(465.6, 53921975962, "ESA ES LA TRAMPA DE JULIO", "in", cap="Beartooth Pass", size=80, col=YELLOW)
    B(467.52, 52589083565, "CASI NADIE SABE EN QUÉ MOMENTO SE CIERRA", "l", cap="Meseta Beartooth, Montana", size=60)
    I(470.66, 8936230762, "20 AÑOS EN MOTO, Y GUANTES DE VERANO", "in", size=64)
    B(474.5, 4886494071, "LOS BUENOS VAN EN LA MALETA", "l", size=74, col=YELLOW)
    B(476.24, 41372473530, "ABAJO HACE CASI 90 °F: PARA UN RATO NO HACEN FALTA", "in", size=54)
    B(480.26, 54115855429, "EL AIRE SE PONE FRESCO, Y SE AGRADECE", "in", size=64)
    B(484.66, 50387229998, "MÁS ARRIBA YA NO ES FRESCO: ES FRÍO", "l", size=66, col=CYAN_)
    B(487.26, 41372474880, "PERO CON ESA VISTA, NADIE PIENSA EN ESO", "in", size=60)
    B(489.82, 43133099432, "TE QUITAS LOS GUANTES Y SACAS LA FOTO", "l", size=62)
    I(494.1, 14590078943, "CAE UNA LLOVIZNA DE NADA", "in", size=72)
    G(495.88, G27.zipper, t0=0.0)
    B(501.7, 28313673167, "HASTA DA RISA", "punch", size=92)
    G(503.34, G27.breath, t0=0.0, sub_t=1.2)
    B(506.74, 51199334187, "FALTA POCO PARA LA CIMA", "up", cap="Vista desde la Beartooth Highway", size=74)
    D(509.72, "mk_39925", "TE VUELVES A SUBIR A LA MOTO", 1.4, size=70)
    H4(511.84, 364266, "LA CARRETERA SE ENDEREZA…", "in", size=74)
    G(513.92, G27.gaze, mode="soft", txt="DELANTE, UNA CURVA SUAVE", sub="DE LAS QUE NO PIDEN NADA", t0=0.0)
    H4(518.2, 364277, "ANTES DE ESA CURVA HAY QUE SABER…", "l", size=64)
    I(521.0, 14711498635, "…QUÉ PASABA DENTRO DE LOS GUANTES", "punch", size=64)
    I(523.72, 53684151808, "COMO EN LAS CASAS DE ANTES, EN PLENO INVIERNO", "l", size=58, g="faded")
    I(528.46, 51264326654, "CUANDO LA LEÑA NO ALCANZABA", "in", size=72)
    G(531.2, G27.house, t0=-0.2, step=0.36)
    I(535.0, 53069042146, "LA SALA ES EL PECHO Y LA CABEZA", "in", size=68)
    G(538.0, G27.body, t0=0.0)
    I(543.98, 52103294408, "PARA QUE LO IMPORTANTE NO SE ENFRÍE", "in", size=62)
    I(546.32, 52639738314, "BUEN TRATO PARA QUIEN ESPERA SENTADO", "l", size=60)
    D(549.14, "mk_39913", "TERRIBLE PARA EL QUE VA EN MOTO", 5.0, size=68, col=RED_)
    D(551.52, "mk_39921", "AHÍ, LAS MANOS SON LAS QUE FRENAN", 2.3, size=66)
    B(554.48, 50388105337, "PARECE IMPOSIBLE NO ENTERARSE Y PARAR A TIEMPO", "l", size=56)
    B(558.1, 48653131621, "PERO LOS DEDOS SON LOS PRIMEROS QUE SE CALLAN", "in", cap="Beartooth Pass", size=58)
    G(562.44, G27.fingers, t0=0.0, times=(0.0, 1.4, 3.0))
    B(567.4, 55360965040, "NO TE ACOSTUMBRASTE: DEJASTE DE SENTIRLOS", "in", cap="Montañas Beartooth", size=58)
    I(570.42, 1347968781, "LA NOTICIA LLEGA AL APRETAR EL FRENO A 50 MPH", "punch", size=58)
    D(575.1, "mk_39917", "LOS FRENOS ESTÁN BIEN. LOS DEDOS, NO", 6.4, size=64)
    G(579.08, G27.halfsec, t0=0.0)
    I(583.64, 26553713323, "CASI EL LARGO DE UN AUTOBÚS ESCOLAR", "l", size=62)
    H4(586.14, 364288, "DONDE EL BORDE ES UNA RAYA, ES MUCHÍSIMO", "in", size=60)
    CARD(589.72, [("LA PRUEBA DE LOS", 70, WHITE, 0.40, 0.0), ("2 SEGUNDOS", 180, YELLOW, 0.56, 0.4)])
    I(592.24, 23634116766, "LA ENSEÑAN EN LOS CURSOS DE MONTAÑA", "in", size=62)
    G(596.18, G27.pinky, mode="ok", t0=0.0)
    G(599.64, G27.pinky, mode="ok", t0=-0.3, title="SI NO VAS MANEJANDO, HAZLA AHORA")
    G(603.24, G27.pinky, mode="cold", t0=0.0, sub="ALLÁ ARRIBA, A 10.947 PIES")
    D(607.34, "mk_42763", "PARAR, ABRIGARSE Y ESPERAR A LOS DEDOS", 6.0, size=60)
    B(611.34, 51200022616, "EN MAYO, CON LA NIEVE A LOS LADOS, UNO SÍ LA HACE", "l", cap="Beartooth Highway, 2021", size=54)
    B(615.7, 50135275137, "EN JULIO NADIE SE ACUERDA DE QUE TIENE MANOS", "in", size=60)
    B(620.42, 43133099432, "TÚ, EN AQUEL MIRADOR, TAMPOCO LA HICISTE", "in", size=60, col=YELLOW)
    G(623.94, G27.board, mode="result", focus=1, notes={0: CUR, 1: ("TE ACERCASTE|MÁS", YELLOW)}, t0=0.0, title="¿APOSTASTE POR EL FRÍO?")
    B(628.9, 54534169214, "EN JUNIO, LA NIEVE TE LO RECUERDA", "in", cap="Beartooth Highway, 2025", size=66)
    B(633.42, 50388106672, "EN JULIO SE DESCUBRE A MEDIA SUBIDA… SI SE DESCUBRE", "l", size=54)
    B(638.0, 47995504176, "NINGÚN REPORTE MIDE LAS MANOS DE NADIE", "in", cap="Sunlight Basin, Wyoming", size=60)
    G(640.9, G27.seven, t0=-0.4, txt="NO SE SABE SI A ALGUNO LE FALLARON", sub="LOS DEDOS")
    I(644.4, 9623602535, "¿Y DE DÓNDE SALE TANTA GENTE?", "l", size=72)
    D(646.7, "dv_708727_139", "UN FIN DE SEMANA DE JULIO, MILES DE PERSONAS", 0.0, size=58)
    MAP(650.94, "bt_loc", [(0, -109.40, 45.08, 0.95), (3.6, -109.28, 45.15, 1.6)],
        [R(US212, 0.0, 0.01, YELLOW, 7), PIN("bt_redlodge", "RED LODGE", 0.4, "l", 46)], [Badge("EL PUEBLO QUE LAS INVITA", 0.2, None)])

    # ============================== EL PUEBLO (655 - 834)
    PORT(654.84, "EL PUEBLO", kb(F(7993611347), "in"), None, "EL TERCER FIN DE SEMANA DE JULIO")
    D(657.96, "dv_708727_132", "RED LODGE SE LLENA DE MOTOS", 0.0, size=74)
    D(660.0, "dv_880977_2", "EL RALLY: LA REUNIÓN DE MOTOS MÁS GRANDE DE MONTANA", 0.0, size=54)
    B(664.14, 209600143, "HAY PUESTOS EN LA CALLE…", "r", cap="Red Lodge, Montana", size=74)
    D(665.8, "dv_153532_48", "…UN RODEO EN MOTOS…", 0.5, size=80)
    D(667.54, "dv_708727_27", "…Y DINERO PARA LOS VETERANOS HERIDOS", 1.4, size=64)
    CNT(672.14, kb(F(4915787441), "l"), 0, 2000, "{:,.0f}", "HABITANTES, MÁS O MENOS", size=180, extra=[Caption("Pueblo en la ruta de Beartooth Pass", FC(4915787441), 0.3)])
    CNT(674.34, V("dv_708727_132", None, 2.0, "doc"), 2000, 10000, "{:,.0f}", "PERSONAS HAN LLEGADO A CALCULAR", size=180,
        extra=[Caption(ILU, None, 0.3)])
    B(677.24, 4886496689, "LA JOYA DEL FIN DE SEMANA: SUBIR LA BEARTOOTH", "l", size=58, col=YELLOW)
    I(681.3, 3316373539, "A LOS QUE YA LA CONOCEN SE LES RECONOCE", "l", size=60)
    D(684.9, "mk_1", "CON 90 °F Y EL SOL PEGANDO…", 0.0, size=74, col=ORANGE_)
    I(687.7, 32006264, "…VESTIDOS COMO SI FUERA NOVIEMBRE", "in", size=66)
    I(690.2, 8936230762, "CON LOS GUANTES GRUESOS DESDE EL PUEBLO", "l", size=60)
    B(693.44, 19429408951, "LA FIESTA NO SIEMPRE ACABA BIEN", "in", cap="Red Lodge, Montana", size=68)
    MAP(695.2, "bt_loc", [(0, -109.30, 45.16, 1.3), (5.0, -109.30, 45.13, 1.6)],
        [R(US212, 0.0, 0.01, YELLOW, 7), PIN("bt_redlodge", "RED LODGE", 0.1, "r", 36, WHITE),
         LAB((-109.31, 45.12), "TRES MOTOS CHOCAN AL SUR DEL PUEBLO", 2.6, 38, RED_)], [Badge("2023 · EL SÁBADO DEL RALLY", 0.2, None)])
    H4(700.52, 364261, "MURIÓ UN HOMBRE DE 56 AÑOS", "in", size=72)
    CNT(704.7, kb(F(41372473530), "l"), 0, 4, "{:.0f}", "PERSONAS ACABARON EN EL HOSPITAL", size=200, extra=[Caption("Beartooth Highway", FC(41372473530), 0.3)])
    H4(707.2, 364270, "NO SE SABE SI VENÍAN POR EL RALLY", "l", size=66)
    CARD(710.5, [("OTRA VEZ, SÁBADO", 130, YELLOW, 0.44, 0.0), ("Y OTRA VEZ, A MEDIADOS DE JULIO", 66, WHITE, 0.60, 1.4)])
    B(715.42, 27436134877, "LO LÓGICO SERÍA QUE EL PUEBLO AVISARA DEL PELIGRO", "in", cap="Beartooth Highway, primavera de 2018", size=54)
    B(718.94, 7993611347, "RED LODGE HIZO LO CONTRARIO", "punch", cap="Red Lodge, Montana", size=74, col=YELLOW)
    FRM(722.06, 39384383382, "AÑOS 30: SE ESTRENA LA CARRETERA", "Postal antigua: Beartooth Switchbacks", size=60)
    G(725.34, G27.brochure, t0=0.0, txt_t=2.4)
    FRM(731.5, 4524895912, "NO LA ESCRIBIÓ UN INGENIERO", "Postal: Cooke City, en la carretera de Red Lodge", size=64)
    FRM(733.64, 38350659025, "LA ESCRIBIÓ UN PUEBLO QUE NECESITABA COMER", "Postal antigua: la cima de la carretera", size=56)
    PLK(736.1, "101286p", "LAS MINAS CERRABAN Y LA GENTE PERDÍA EL TRABAJO", "Mina cerca de Red Lodge, Montana", "in", size=58)
    PLK(740.52, "3c36276", "LO QUE TENÍAN ERA UNA MONTAÑA", "Glaciar Grasshopper, montañas Beartooth, 1916", "in", size=68)
    PF(742.8, 2766412558, "Y DEL OTRO LADO, YELLOWSTONE", "Parque Nacional Yellowstone", "in", size=72)
    MAP(747.32, "bt_reg", [(0, -109.75, 45.05, 0.95), (4.0, -109.80, 45.0, 1.05)],
        [PIN("bt_redlodge", "RED LODGE", 0.1, "r", 38), R(US212, 0.3, 2.6, YELLOW, 9), PIN("bt_nee", "YELLOWSTONE", 2.6, "l", 38, GREEN_)],
        [Badge("LOS TURISTAS TENDRÍAN QUE PASAR POR EL PUEBLO", 0.2, None)])
    H4(751.62, 364282, "Y NO ERA QUE NO CONOCIERAN LA MONTAÑA", "l", size=62)
    add(754.5, V("np_old5", None, 0.0, "doc", speed=0.8), [Darken(0.55), big("DE NOCHE, PARA QUE NO SE HELARAN LAS MÁQUINAS", 0.1, 0.86, 58), Caption(ILU, None, 0.3)], tex=CLEAN)
    I(759.1, 31976041554, "UNA CUADRILLA CALENTÓ SU CARPA CON ACEITE DE MOTOR", "in", size=56, g="faded")
    I(763.08, 52103294408, "Y ACABÓ QUEMANDO LA CARPA", "punch", size=74)
    H4(765.18, 364274, "DOS TRABAJADORES MURIERON EN LA OBRA", "in", size=64)
    NP(770.0, "old3", "AL AÑO SIGUIENTE, «LA MÁS SEGURA» SIGUIÓ CERRADA…", 0.5, size=54)
    NP(773.0, "old8", "…HASTA EL 19 DE JUNIO", 0.3, size=90, col=YELLOW)
    G(776.98, G27.brochure, t0=-3.4, txt_t=1.0)
    CNT(779.46, kb("l_8a11195.jpg", "l", "archival"), 0, 1000, "MÁS DE {:,.0f}", "VEHÍCULOS AL DÍA, LOS FINES DE SEMANA", size=130, extra=[Caption("Un pueblo minero de Montana, 1939", CAP_LOC, 0.3)])
    I(783.32, 40092163102, "FRENABAN EN MEDIO PARA MIRAR EL PAISAJE", "l", size=62, g="archival")
    B(787.62, 50387229473, "CASI UN SIGLO DESPUÉS, LA INVITACIÓN SIGUE EN PIE", "in", size=54)
    D(791.26, "dv_708727_139", "LA ACEPTAN LOS DEL RALLY…", 2.4, size=74)
    MAP(793.2, "bt_us", [(0, -107.5, 45.0, 1.15), (2.6, -105.3, 44.9, 1.35)],
        [R(I90[::-1], 0.3, 1.6, YELLOW, 7), PIN("bt_sturgis", "STURGIS", 0.2, "r", 42), PIN("bt_redlodge", "RED LODGE", 1.4, "l", 34, WHITE)],
        [Badge("…Y LOS QUE VAN A STURGIS", 0.2, None)])
    D(796.1, "dv_418731_131", "", 1.0, extra=[big("UNA DE LAS CONCENTRACIONES MÁS FAMOSAS DEL PLANETA", 0.0, 0.86, 54), Caption("Sturgis, Dakota del Sur", "DVIDS · dominio público", 0.3)])
    MAP(799.22, "bt_reg", [(0, -109.35, 45.3, 0.85), (3.6, -109.42, 45.05, 1.25)],
        [R(NORTH[::-1], 0.1, 1.4, YELLOW, 8), R(US212, 1.4, 1.9, YELLOW, 8), PIN("bt_redlodge", "RED LODGE", 1.2, "r", 36, WHITE)],
        [Badge("MUCHOS SE DESVÍAN SOLO POR SUBIRLA", 0.2, None)])
    G(803.08, G27.board, mode="result", focus=2, notes={0: CUR, 1: FRIO, 2: PUE}, t0=0.0, title="¿APOSTASTE POR EL PUEBLO?")
    B(806.7, 51199332707, "EN MAYO LLEVA APENAS UNOS DÍAS ABIERTA", "l", cap="Beartooth Highway, 2021", size=60)
    G(809.8, G27.crowd, t0=0.0)
    D(816.24, "dv_1026486_125", "LO QUE EL PUEBLO NO EXPLICA…", 0.8, size=72)
    D(819.98, "dv_1026486_76", "ENTRAN COMO SI FUERA LA CALLE DE SU CASA", 0.0, size=60)
    G(823.32, G27.board, mode="bet", t0=-4.0, title="FALTA LA QUE NO ESTABA EN LA LISTA")
    B(825.58, 43183047001, "LA MÁS INCÓMODA: NO ESTÁ EN LA MONTAÑA", "in", size=64)
    D(830.7, "mk_1", "LA TRAE CADA QUIEN DE CASA", 9.5, size=74)
    G(832.18, G27.board, mode="all", focus=3, t0=-0.5, title="LA CONFIANZA")

    # ============================== LA CONFIANZA (834 - 1070)
    PORT(834.08, "LA CONFIANZA", kb(F(54533985086), "in"), None)
    G(836.5, G27.barrier, mode="closed", t0=0.0)
    G(841.3, G27.barrier, mode="open", t0=0.0)
    G(844.54, G27.gaze, mode="soft", txt="FALTA CONTAR QUÉ PASÓ EN TU CURVA", t0=0.0)
    D(848.8, "mk_39921", "LOS DEDOS VAN DORMIDOS", 2.4, size=78)
    G(850.36, G27.gaze, mode="wide", v0=0.0, v1=0.56, txt="EL FRENO RESPONDE TARDE", sub="Y LA MOTO SE VA ABRIENDO HACIA LA RAYA", t0=0.0)
    G(857.2, G27.edge, mode="line", t0=-2.0)
    G(859.6, G27.gaze, mode="wide", v0=0.56, v1=1.0, txt="LA CURVA SE ACABA…", sub="…Y NO PASA NADA", t0=0.0)
    B(864.2, 52532903601, "LA TOMASTE", "punch", cap="Meseta Beartooth", size=130, col=GREEN_)
    B(865.78, 47995551541, "EN LA CIMA, OTRA FOTO", "in", cap="Gardner Lake, junto a Beartooth Pass", size=84, tr="flash")
    I(867.6, 13257482163, "ESA NOCHE HABLAS DE LA VISTA Y DEL FRÍO TREMENDO", "in", size=56)
    CARD(872.5, [("DE LA CURVA,", 90, WHITE, 0.42, 0.0), ("NI UNA PALABRA", 160, YELLOW, 0.58, 0.6)])
    B(874.4, 43183047001, "NO HAY NADA QUE CONTAR. Y ESO ES LO INCÓMODO", "in", size=56)
    H4(878.1, 364268, "UNA CURVA ASÍ NO ENSEÑA A TENER CUIDADO", "in", size=60)
    NP(880.94, "brmotos", "ENSEÑA QUE SE PUEDE SUBIR CON LOS DE VERANO", 1.5, size=58)
    B(884.04, 4887096980, "Y LOS BUENOS SIGUEN EN LA MALETA", "l", size=68, col=YELLOW)
    D(887.24, "mk_39920", "LA EXPERIENCIA NO SIEMPRE AYUDA", 0.0, size=68)
    D(889.96, "mk_52435", "20 AÑOS DE PRUEBAS DE QUE NUNCA PASA NADA", 4.0, size=58)
    I(895.0, 32006264, "LOS VESTIDOS PARA NOVIEMBRE NO SON MÁS LISTOS", "l", size=58)
    H4(900.32, 364283, "QUIZÁ A ELLOS UNA CURVA SÍ LOS ASUSTÓ", "in", size=62)
    B(903.24, 48480496117, "Y TUVIERON LA SUERTE DE VOLVER", "l", cap="Beartooth Butte", size=68)
    I(905.7, 52407184530, "LA CONFIANZA PUEDE MÁS QUE UN LETRERO", "in", size=62)
    B(908.7, 42258099172, "UN MARTES DE MAYO DE 2018", "in", cap="Beartooth Highway, primavera de 2018", size=78, col=YELLOW)
    CARD(910.88, [("UN PADRE DE 85 AÑOS", 100, WHITE, 0.43, 0.0), ("Y SU HIJO DE 60", 100, YELLOW, 0.58, 1.7)])
    PF(914.5, 43829754261, "QUERÍAN LLEGAR A YELLOWSTONE. ESTABA CERRADO", "Entrada noreste de Yellowstone", "in", size=58)
    G(918.94, G27.signs, t0=0.0, gps_t=3.3)
    I(924.9, 25192696968, "RODEARON LOS LETREROS Y SIGUIERON", "in", size=64)
    I(927.5, 54197437312, "SE QUEDARON HUNDIDOS EN LA NIEVE", "punch", size=66)
    I(929.6, 7850827378, "LA LLAMADA DE AUXILIO SE CORTÓ", "in", size=68)
    NP(931.8, "snowmob", "FUERON A BUSCARLOS EN MOTOS DE NIEVE", 0.3, size=62)
    B(934.72, 52533181839, "SALIERON ILESOS", "in", cap="Meseta Beartooth", size=110, col=GREEN_)
    I(936.24, 55087338946, "EL SHERIFF EXPLICÓ DÓNDE ESTÁ LA TRAMPA", "in", size=60)
    I(939.1, 51643996925, "JUNTO A LOS LETREROS PUEDE VERSE LIMPIA Y SECA", "l", size=56)
    I(942.86, 8384529622, "EN MAYO, DOS AVISOS DELANTE", "in", size=72)
    B(945.68, 4887096348, "EN JULIO YA NO HAY NI BARRERA NI LETRERO", "in", cap="Pilot Peak desde la ruta", size=60, col=YELLOW)
    SUBS(949.44, kb(F(51201084240), "in"), "¿QUÉ PASA CUANDO SE VA LA NIEVE?")
    B(953.2, 51201092520, "LA BARRERA SUBE A FINALES DE MAYO", "l", cap="Beartooth Highway, 2021", size=66)
    B(956.2, 51200038986, "Y QUEDA UN AVISO, EL MEJOR DE TODOS", "in", cap="Beartooth Highway, 2021", size=64)
    B(958.8, 51200035821, "LA NIEVE", "punch", cap="Beartooth Highway, 2021", size=160, col=CYAN_)
    B(960.04, 51200023671, "HAN ENCONTRADO MONTONES MÁS ALTOS…", "in", cap="Beartooth Highway, 2021", size=68)
    G(963.9, G27.snowwall, t0=-0.5)
    I(966.3, 26834912717, "MANEJAN ENTRE DOS PAREDES BLANCAS", "in", size=66)
    B(970.5, 4886496239, "EN CADA CURVA SE ACUERDAN DE DÓNDE ESTÁN", "in", size=60)
    B(972.7, 51200822584, "HASTA EL MÁS CONFIADO BAJA LA VELOCIDAD Y SE ABROCHA", "l", cap="Beartooth Highway, 2021", size=54)
    B(977.2, 43183049191, "HASTA QUE EL SOL DERRITE ESA NIEVE", "in", size=66)
    B(979.8, 47995544751, "DONDE HABÍA NIEVE, HAY FLORES", "l", cap="Beartooth Pass, julio", size=74, col=YELLOW)
    B(982.8, 7993616544, "LA CURVA ES LA MISMA. EL BORDE, TAMBIÉN", "in", size=62)
    B(985.42, 43183050971, "Y EL FRÍO SIGUE ALLÁ ARRIBA, ESPERANDO", "l", size=62, col=CYAN_)
    B(988.2, 53921975547, "YA NO ESTÁ LA NIEVE QUE OBLIGABA A PENSARLO", "in", cap="Beartooth Pass", size=58)
    I(991.6, 12649290573, "LA PATRULLA HABLÓ CON LOS QUE CHOCARON…", "l", size=60)
    B(994.94, 50388104767, "…Y VIVIERON PARA CONTARLO", "l", size=76)
    G(998.4, G27.three, t0=0.0, title="LAS HISTORIAS SE PARECÍAN", times=(1.7, 4.0, 5.1),
      rows=("CURVAS MÁS CERRADAS DE LO QUE ESPERABAN", "VELOCIDAD DE MÁS", "LOS OJOS EN EL PAISAJE"))
    NP(1005.48, "brrider", "LO QUE HACE CUALQUIERA CUANDO CREE QUE NO PASA NADA", 0.0, size=54)
    B(1008.14, 48290823597, "NADIE HA MEDIDO CUÁNTO PESA CADA RAZÓN", "in", cap="Cerca de Beartooth Pass", size=60)
    G(1012.3, G27.board, mode="all", t0=0.0)
    B(1014.2, 53922869721, "EL MES EN QUE LA MONTAÑA TE DEJA CONFIARTE", "l", cap="Beartooth Pass", size=58)
    I(1017.2, 38761826980, "Y CUANDO AVISA, AVISA TARDE", "in", size=74)
    B(1019.4, 50387928941, "LAS MAÑANAS SALÍAN AZULES…", "r", size=74)
    NP(1022.1, "rain1", "…Y CASI TODAS LAS TARDES, TORMENTA", 1.0, size=66)
    I(1025.4, 18096384978, "LAS 4 DE LA TARDE", "punch", size=110, col=YELLOW)
    I(1027.56, 36419879443, "SOBRE GENTE QUE HABÍA SALIDO CON SOL", "l", size=62)
    NP(1030.1, "tundra3", "NO CRECE NI UN ÁRBOL: NO HAY DÓNDE METERSE", 0.0, size=60)
    B(1034.9, 43183050671, "EN BUENA PARTE DE LA RUTA, SIN SEÑAL", "l", size=64, extra=[FnOverlay(G27.nosignal, t0=0.4)])
    D(1039.9, "mk_2846", "EL ASFALTO BRILLABA, LA RAYA CASI NO SE VEÍA", 2.0, size=60)
    B(1043.2, 52466062141, "…Y QUEDABA TODA LA BAJADA", "down", cap="Las herraduras, desde el otro lado del cañón", size=74)
    B(1045.6, 4886494071, "LOS GUANTES BUENOS SEGUÍAN EN LA MALETA", "in", size=60, col=YELLOW)
    I(1049.98, 3316373539, "LOS QUE YA LA CONOCEN NO ESPERAN", "r", size=66)
    D(1052.8, "dv_153532_13", "GUANTES GRUESOS DESDE EL PUEBLO, AUNQUE DÉ RISA", 0.0, size=56)
    G(1056.7, G27.brake, mode="before", t0=-0.4)
    G(1059.32, G27.gaze, mode="exit", txt="LOS OJOS A LA SALIDA", sub="NO A LA RAYA", t0=0.0)
    G(1062.12, G27.three, t0=-10.0, title="EN JULIO PARECEN UNA EXAGERACIÓN")
    H4(1065.36, 364285, "TAMPOCO LO CUBREN TODO", "l", size=80)

    # ============================== EL DÍA CLAVE (1070 - 1165)
    PORT(1069.94, "30 DE JULIO", kb(F(47995544751), "in"), None, "EL DÍA DEL CHOQUE")
    B(1074.82, 51560060195, "JUEVES POR LA MAÑANA", "l", cap="Montañas Beartooth", size=88)
    B(1076.64, 209600143, "EL RALLY HABÍA TERMINADO 11 DÍAS ANTES", "in", cap="Red Lodge, Montana", size=60)
    MAP(1079.52, "bt_top", [(0, -109.49, 44.98, 1.1), (3.2, -109.545, 44.945, 1.6)],
        [R(US212, 0.0, 0.01, YELLOW, 8), PIN("bt_pass", "LA CIMA", 0.2, "r", 34, WHITE), PIN("bt_store", "LA TIENDA", 1.2, "r", 42)],
        [Badge("LA PARTE ALTA DE LA CARRETERA", 0.2, None)])
    B(1083.0, 54533100737, "LA QUE UN MES ANTES AMANECIÓ NEVADA", "r", cap="Beartooth Highway, 2025", size=62)
    B(1085.68, 50135276282, "AHORA, LOS PRADOS EN FLOR", "l", size=78, col=YELLOW)
    B(1087.5, 54534326730, "DELANTE, NINGUNA HERRADURA DE LAS QUE DAN MIEDO", "in", cap="Beartooth Highway, 2025", size=56)
    G(1091.1, G27.gaze, mode="soft", txt="«UNA CURVA MUY SUAVE»", sub="PORTAVOZ DE LA PATRULLA DE WYOMING", t0=0.0)
    H4(1095.4, 364266, "DE LAS QUE UNO TOMA SIN PENSAR", "l", cap="US 212, zona de la tienda, 2004", size=68)
    H4(1097.1, 364273, "LA MOTO SE SALIÓ", "in", size=100)
    G(1098.74, G27.calendar, mode="full", t0=-1.0)
    I(1101.0, 3153050377, "LOS RESCATISTAS HABLAN POR RADIO…", "in", size=64)
    I(1103.3, 7850827378, "…O POR TELÉFONO SATELITAL", "l", size=72)
    MAP(1108.0, "bt_loc", [(0, -109.36, 45.09, 0.95), (3.6, -109.42, 45.04, 1.05)],
        [PIN("bt_redlodge", "RED LODGE", 0.0, "r", 38), R(TO_STORE, 0.2, 3.0, RED_, 9), PIN("bt_store", "LA ZONA DEL CHOQUE", 3.0, "l", 36, WHITE)],
        [Badge("BOMBEROS Y AMBULANCIA DESDE RED LODGE", 0.2, None)])
    B(1111.9, 52466061061, "POR LAS MISMAS CURVAS QUE TODO EL MUNDO", "in", cap="Rock Creek Canyon, Montana", size=60)
    H4(1114.4, 364264, "AL PIE DEL TERRAPLÉN", "in", cap="US 212, zona de la tienda, 2004", size=84)
    G(1116.9, G27.morning, upto=2, hold=1, t0=-0.2)
    D(1120.64, "mk_4193", "11:15 · ATERRIZA EL HELICÓPTERO", 0.0, size=74)
    G(1123.38, G27.morning, upto=4, hold=3, t0=0.0)
    B(1126.9, 36014148155, "¿QUÉ LE PASÓ? NO SE SABE", "in", cap="Cerca de Beartooth Lake", size=84)
    CARD(1128.8, [("PUDO SER UNA EMERGENCIA MÉDICA", 84, WHITE, 0.43, 0.0), ("O PUDO SER UNA DISTRACCIÓN", 84, WHITE, 0.58, 1.9)])
    H4(1132.5, 364271, "NI LA PATRULLA LO TENÍA CLARO", "l", size=70)
    B(1134.8, 4859829705, "Y NOSOTROS NO VAMOS A INVENTARLO", "in", cap="Lagos altos de la Beartooth, Wyoming", size=66, col=YELLOW)
    B(1137.0, 47995504176, "NADIE PUEDE DECIR SI LLEVABA LAS MANOS FRÍAS", "l", cap="Sunlight Basin, Wyoming", size=58)
    G(1140.86, G27.gaze, mode="soft", txt="LO DEMÁS SÍ ESTABA AHÍ", sub="UNA CURVA QUE NO PEDÍA NADA", t0=0.0)
    FRM(1144.72, 39384383382, "UN PUEBLO QUE LLEVABA CASI UN SIGLO INVITANDO", "Postal antigua: Beartooth Switchbacks", size=54)
    B(1147.84, 28313670267, "UNA MONTAÑA EN CALMA Y UNA MAÑANA BONITA", "in", size=62)
    B(1151.3, 53921975962, "…QUE A CUALQUIERA LE HABRÍA DADO CONFIANZA", "in", cap="Beartooth Pass", size=58)
    I(1154.2, 9685746013, "DÍAS DESPUÉS, LAS MOTOS CAMINO DE STURGIS…", "l", size=58)
    D(1157.8, "dv_703571_14", "…YA PASABAN POR AHÍ", 4.6, size=84)
    H4(1160.2, 364263, "NADA CONTABA LO QUE HABÍA PASADO", "r", cap="US 212, zona de la tienda, 2004", size=66)

    # ============================== CIERRE (1165 - 1189)
    G(1164.82, G27.barrier, mode="closed", t0=-1.2, txt="HOY LA BARRERA ESTÁ ABAJO")
    B(1167.98, 51200239083, "EN PRIMAVERA LA DEJARÁN LIMPIA OTRA VEZ", "in", cap="Beartooth Highway, 2021", size=60)
    B(1171.68, 7993611347, "Y EN JULIO, OTRA INVITACIÓN", "l", cap="Red Lodge, Montana", size=76)
    G(1174.4, G27.gaze, mode="soft", txt="LA CURVA SEGUIRÁ AHÍ", sub="IGUAL DE SUAVE", t0=0.0)
    NP(1177.1, "brrider", "UNA MOTO ENTRARÁ… Y SALDRÁ", 0.0, size=74)
    B(1182.1, 4886497591, "POR ESO CUESTA TANTO DESCONFIAR", "l", size=68)
    B(1183.88, 4886496239, "LA NIEVE AVISA", "punch", size=140, col=CYAN_)
    B(1185.1, 53922869721, "EL SOL, NO", "punch", cap="Beartooth Pass", size=150, col=YELLOW)
    add(1186.38, kb(F(4887101538), "in", "doc"), [Darken(0.5), Caption("Beartooth Highway", FC(4887101538), 0.3),
                                                   rich("¿LA SUBIRÍAS EN MOTO EN JULIO?", ("moto", "julio?", "julio", "JULIO?"), 0.05, step=0.08, y=0.42, size=96, maxw=0.8),
                                                   big("TE LEO EN LOS COMENTARIOS", 0.7, 0.66, 60)], tex=CLEAN)

    S.sort(key=lambda s: s.start)
    return _shade(_room(_declutter(_notes(S))))

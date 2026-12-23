"""The edit: every shot of the Eisenhower Tunnel video, synced to the voice-over (times in seconds)."""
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
import gfx3 as G3
import gfx9 as G9
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1070.602449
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
# ------------------------------------------------------------------ Eisenhower Tunnel (I-70, Colorado) specifics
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
with open(os.path.join(ROOT, "work", "eh_lines.json")) as _f:
    _LN = json.load(_f)
I70_E = [tuple(p) for p in _LN["i70_east"]]         # Kansas City -> Denver
I70_M = [tuple(p) for p in _LN["i70_mtn"]]           # Denver -> east portal
I70_W = [tuple(p) for p in _LN["i70_west"]]          # west portal -> Cove Fort, Utah
US6 = [tuple(p) for p in _LN["us6"]]                 # exit 216 -> Loveland Pass -> Keystone
_C = M.COORDS
_pi = min(range(len(US6)), key=lambda i: (US6[i][0] - _C["eh_pass"][0]) ** 2 + (US6[i][1] - _C["eh_pass"][1]) ** 2)
US6_UP = US6[:_pi + 1]
# the I-70 that ended at the foot of the pass (Denver side, before the tunnel)
_ft = min(range(len(I70_M)), key=lambda i: abs(I70_M[i][0] - (-105.87)))
I70_FOOT = I70_M[:_ft + 1]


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


# Unsplash photos of objects (no 'imagen ilustrativa' line); every other Unsplash photo is a stand-in for a place
OBJ_U = {"oeDH20DVb2A", "hETJ5PBJDKw", "xmddEHyCisc", "qdUDnCjo7e0", "AURzUUZQnWA", "gCIlPKFrRjE", "qFH7-yKoxik", "jpkvklXwt98",
         "SKcTKYNRvHY", "-m88z7ily-w", "kj1A3wta7qY", "A0WWQKBRrQk", "DVqdk8MTp2I", "o6asPZdUjUs", "KsLbHArxEuU", "41X6FwTwPh4",
         "scUBcasSvbE", "VvxIHwxdXos", "G-iljuup8AU", "NcpIPQaI0Vk", "OAG8g8ByID4", "jfwnVZThn6k", "o2ZkyBD63Zs", "dJpIQw4C818",
         "2D9hswRQfG8", "4nbfx2KxQIQ", "vALLu4Gq7Qk", "yg8Cz-i5U30", "p7pEokZap1o", "AFB6S2kibuk", "jhjixIHT5cg", "9bnJPZdU_pU",
         "0NZybxVDI24", "j2VRF8uHW-c", "cAq3crYmgno", "ZP41QwVXf5Y", "TfBJbT9MrFc", "qs-NB6sf2fo", "9Ig6ZOO1ioM", "PJF04VoMBaE",
         "5EoWFa_Htdo", "8TIx-U2kCQA", "z2iR1E2pC_k", "TH6IjM_b_vg", "_0uUmrG3nvg", "7o7m1xCEiY8", "k0EAfDGvIf4", "7X4Udm-RXwU",
         "8eEkLj8HU_I"}
_KEYS = {}


def _ukey(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("l", "i").replace("1", "i").replace("o", "0"))


OBJ_K = {_ukey(i) for i in OBJ_U}
# Flickr photos that are not the Eisenhower Tunnel or Loveland Pass
ILU_F = {"17791786128", "17792027230", "17980371121", "17953203746", "17979662095", "17793405609", "17359135483", "17357066714",
         "47381653001", "4859443444", "2719124946", "5841715321", "6818925702", "2099955729", "307585284", "307583255"}
NOTE = [("np_", ILU), ("mk_", ILU)]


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

    Q1 = "¿Por qué hubo que abrir la montaña, si ya había una carretera que la cruzaba?"
    Q1H = ("abrir", "montaña,", "carretera")
    Q2 = "¿Y por qué el camión que más necesita ese túnel es justo el que no puede usarlo?"
    Q2H = ("camión", "necesita", "no", "puede", "usarlo?")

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

    EP, WP, PASS = "eh_eportal", "eh_wportal", "eh_pass"
    TUN = ((_C[EP][0] + _C[WP][0]) / 2, (_C[EP][1] + _C[WP][1]) / 2)

    # ============================== INTRO (0 - 41): a cut every 1.5-2.5 s
    Vt(0.0, kb(U("6tBAsOjjdlg"), "punch", "doc"), "", tex=CLEAN,
       extra=[Darken(0.72), rich("IMAGINA SUBIR UNA MONTAÑA HELADA…", ("helada…",), 0.1, step=0.1, y=0.84, size=74, maxw=0.86)])
    Pu(1.8, "D_nWwfbSNH8", "…CON UN CAMIÓN LLENO DE GASOLINA", m="punch", size=70, col=YELLOW)
    NP(3.4, "camion", "NO TE EQUIVOCASTE DE CAMINO", size=66)
    PF(6.1, 5349919916, "CASI 12.000 PIES", "US 6 en Loveland Pass, Colorado", m="punch", size=96, col=YELLOW)
    PF(8.3, 27918999877, "CURVAS CERRADAS Y LADERAS…", "Loveland Pass", m="l", size=70)
    NP(10.74, "alud", "…QUE SUELTAN AVALANCHAS", size=72, col=RED_)
    G(12.14, G26.profile, mode="tunnel", t0=0.1)
    PF(14.6, 53074133836, "UN TÚNEL ILUMINADO Y SIN NIEVE", "Túnel Eisenhower–Johnson, I-70", m="in", size=68)
    PF(17.04, 5934478237, "POR EL QUE PASAN TODOS LOS DEMÁS", "Túnel Eisenhower", m="punch", size=64)
    PF(19.06, 10578529505, "COLORADO LO ABRIÓ…", "Túnel Eisenhower–Johnson, boca este", m="in", size=74)
    Pu(21.2, "6T1umWphY4I", "…PARA QUE NADIE SE JUGARA LA VIDA ALLÁ ARRIBA", m="punch", size=58)
    Pu(23.38, "TP18SjXooqI", "PERO LA MONTAÑA NO SE DEJÓ", m="punch", size=76, col=YELLOW)
    CNT(25.5, kb(U("xmddEHyCisc"), "in"), 54, 108, "US$ {:.0f} MILLONES", "LA OBRA COSTÓ EL DOBLE", size=130)
    G(27.04, G26.shield, mode="stuck", t0=-0.6)
    G(28.9, G26.helmets, mode="seven", t0=-1.0)
    CNT(30.74, kb(F(3462745984), "l"), 0, 35000, "{:,.0f}", "VEHÍCULOS AL DÍA", size=170,
        extra=[Caption("I-70 hacia el oeste, Colorado", FC(3462745984), 0.3)])
    PF(33.0, 16249095470, "Y NINGUNO TIENE QUE SUBIR HASTA LA NIEVE", "Túnel Eisenhower", m="punch", size=60)
    Pu(36.32, "z-xDITGdRMA", "TÚ SÍ", m="punch", size=120, col=YELLOW)
    G(38.2, G26.exit_, mode="rule", t0=-0.2)
    # title + the two questions
    add(41.02, kb(F(3386497638), "l", "doc"), [Darken(0.35, 0.0, 0.2), BigText("TÚNEL", "serif", 120, WHITE, (0.5, 0.42), 0.1, None, "up"),
                                               BigText("EISENHOWER", "serif", 120, YELLOW, (0.5, 0.56), 0.3, None, "up"),
                                               FnOverlay(_underline, y=0.66, t0=0.4), big("I-70 · COLORADO", 0.6, 0.74, 52),
                                               Caption("Túnel Eisenhower–Johnson", FC(3386497638), 0.4)], tr="flash", td=0.2, tex=CLEAN)
    Q(44.4, Q1, Q1H, kb(F(8762752704), "in"), "PREGUNTA 1")
    Q(48.64, Q2, Q2H, kb(U("h-K2_KbtyLY"), "in"), "PREGUNTA 2")

    # ============================== LA CARRETERA DE ARRIBA (54 - 171)
    PORT(54.06, "LA CARRETERA DE ARRIBA", kb(F(7866752144), "l", "archival"), "LOVELAND PASS", None)
    G(57.3, G26.profile, mode="road", t0=0.0)
    MAP(59.86, "eh_col", [(0, -105.3, 39.72, 0.9), (3.2, -105.55, 39.70, 1.05)],
        [PIN("eh_denver", "DENVER", 0.2, "r", 40, WHITE), R(I70_M, 0.6, 2.0, YELLOW, 7), PIN(TUN, "TÚNEL", 2.4, "l", 40)],
        [Badge("≈ 60 MILLAS AL OESTE DE DENVER", 0.3, None)])
    PF(63.4, 5976327881, "LA I-70 SE METE AL TÚNEL", "I-70 y el túnel Eisenhower–Johnson", m="in", size=64)
    MAP(66.06, "eh_loc", [(0, -105.905, 39.674, 0.9), (3.9, -105.895, 39.670, 1.0)],
        [R(I70_M[-60:], 0.0, 0.01, YELLOW, 7), PIN(EP, "TÚNEL", 0.2, "l", 36), R(US6_UP, 0.8, 2.6, ORANGE_, 7),
         PIN(US6_UP[0], "LA SALIDA", 0.4, "r", 36, WHITE)], [Badge("OTRA CARRETERA QUE EMPIEZA A TREPAR", 0.3, None)])
    Pu(70.04, "ybcrropxSs0", "UN SOLO CARRIL POR SENTIDO", m="up", size=66)
    PF(73.32, 5349920440, "ES LA US 6", "US 6, Loveland Pass", m="punch", size=96, col=YELLOW)
    PF(74.86, 28914629518, "", "Loveland Pass, Colorado", m="in", size=96)
    NP(77.72, "tundra", "ALLÁ ARRIBA YA NO CRECEN NI LOS ÁRBOLES", size=58)
    Pu(80.08, "P0bVatS8Jdw", "EL AIRE ES TAN DELGADO QUE EL MOTOR PIERDE FUERZA", m="l", size=54)
    Pu(82.68, "09mUBr7p1i4", "CURVAS DE HERRADURA", m="up", size=80, col=YELLOW)
    G(85.4, G26.hairpin, mode="truck", t0=0.0)
    Pu(89.08, "cFpIR9ZGnAk", "ENCIMA DEL ASFALTO CUELGAN LADERAS…", m="down", size=62)
    PF(91.14, 47381653001, "…QUE EN INVIERNO SE DESCARGAN SOLAS", None, m="punch", size=60, y=0.62)
    Pu(93.1, "IcdVdhrjDaU", "FEBRERO DE 2025", m="punch", size=90, col=YELLOW)
    Pu(95.4, "lRTQuyyV_1k", "UNA AVALANCHA SACÓ UN CARRO DE LA CARRETERA", m="in", size=56)
    Pu(97.24, "yVN_pjkCc3I", "Y LOS DEMÁS, ATORADOS DURANTE HORAS", m="l", size=60)
    PF(100.14, 51305860423, "CUALQUIERA PENSARÍA: «ES PARA LOS TURISTAS»", "Loveland Pass", m="in", size=58)
    Pu(103.0, "7guN1slyUyU", "QUE SUBEN A TOMARSE LA FOTO", m="r", size=62)
    G(106.22, G26.trucks5, t0=1.4)
    Pu(112.78, "n6FQT4gIY8Q", "UNAS 3 VECES AL AÑO SE ACCIDENTA UNA CISTERNA", m="in", size=56,
       extra=[big("SEGÚN LA PRENSA DE LA ZONA", 0.0, 0.1, 40, GREYC)])
    Pu(117.64, "CuCnnDyvFSM", "EL PRESIDENTE DE LOS TRANSPORTISTAS DE COLORADO…", m="l", size=54)
    QUOTE(121.48, kb(U("o2ZkyBD63Zs"), "in"), "«NOS CUESTA ENCONTRAR CHOFERES QUE QUIERAN HACER ESA RUTA»", ("choferes", "ruta»"),
          "PRESIDENTE DE LOS TRANSPORTISTAS DE COLORADO", 64)
    Pu(124.92, "NcpIPQaI0Vk", "LO PEOR NO ES SUBIR", m="punch", size=80)
    Pu(129.2, "b_OLcHuPlbQ", "LO QUE QUITA EL SUEÑO ES LA BAJADA", m="down", size=66, col=YELLOW)
    Pu(131.78, "dcdIVHpFDus", "MILES DE GALONES EMPUJÁNDOTE POR LA ESPALDA", m="punch", size=58)
    Pu(134.44, "C0gX9PFh07Q", "Y OTRA HERRADURA ESPERÁNDOTE ABAJO", m="down", size=62)
    Pu(136.32, "csQE6KLx_as", "NO HACE FALTA IRSE MUY ATRÁS", m="in", size=66)
    NP(139.18, "nevada1", "6 DE DICIEMBRE DE 2026", size=86, col=YELLOW,
       extra=[big("DOMINGO · 7 DE LA MAÑANA", 0.5, 0.74, 48)])
    Pu(143.64, "j5_k2Wco5bo", "UN TRÁILER SE VOLCÓ Y TAPÓ PARTE DE LA CARRETERA", m="punch", size=54)
    Pu(146.94, "ffH_GkINfyY", "EL CHOFER SALIÓ ILESO", m="in", size=72)
    STAMP(148.6, kb(U("TXPmFWxXz4g"), "in"), "CERRADO", "EL PASO, CASI TODO EL DÍA")
    G(151.4, G26.profile, mode="both", t0=0.0)
    PF(156.24, 4716080024, "CON LA CALEFACCIÓN PUESTA, CAMINO A ESQUIAR", "Túnel Eisenhower", m="punch", size=56)
    PF(159.1, 3568124906, "CRUZAR ASÍ COSTÓ MUCHO MÁS DE LO QUE PARECE", "La I-70 y la Front Range", m="in", size=56)
    PLK(162.98, "8c15958", "DESDE LOS AÑOS 40", "Carretera de Loveland Pass, 1941", m="l", size=80, col=YELLOW)
    PLK(166.6, "8c16026", "PERO NADIE QUISO HACERLE EL TÚNEL", "Loveland Pass, 1941", m="in", size=62)

    # ============================== ANTECEDENTES (171 - 291)
    PORT(170.9, "EL PRIMER INTENTO", kb("l_8d35738.jpg", "up", "archival"), "1941", "EN PLENA GUERRA")
    PLK(174.58, "8b26354", "UN HOYO DEBAJO DE LOVELAND PASS", "Túnel de mina, Colorado, 1940 · Imagen ilustrativa", m="in")
    G(178.06, G26.pilot, t0=0.0)
    G(182.62, G26.profile, mode="pilot", t0=-0.6)
    Pu(186.92, "qs-NB6sf2fo", "SOLO PARA SABER QUÉ HABÍA ADENTRO", m="punch", size=66)
    PLK(190.7, "3b15833", "TARDARON DOS AÑOS", "Obra de un túnel, 1904 · Imagen ilustrativa", m="in", size=72)
    PLK(193.0, "8c15969", "Y PARECÍA QUE LO DIFÍCIL YA ESTABA HECHO", "Carretera de Loveland Pass, 1941", m="r", size=58)
    Pu(197.86, "qFH7-yKoxik", "1947 · EL ESTADO BUSCA EMPRESA PARA EL TÚNEL", m="in", size=58)
    G(201.02, G26.bids, mode="one", t0=0.0)
    STAMP(204.06, kb(U("oeDH20DVb2A"), "in"), "DESCARTADA", "TAN LEJOS DE LO CALCULADO QUE NI LA TOMARON EN CUENTA", size=110)
    G(207.06, G26.bids, mode="none", t0=0.0)
    PLK(212.28, "8c16038", "NADIE QUISO METERSE EN ESA MONTAÑA", "Loveland Pass, 1941", m="up", size=62)
    Pu(215.3, "6xafY_AE1LM", "MIENTRAS TANTO, EN WASHINGTON…", m="in", size=66)
    Pu(218.6, "yg8Cz-i5U30", "…DIBUJABAN EL MAPA DE LAS INTERESTATALES", m="l", size=58)
    MAP(222.7, "eh_us", [(0, -100.0, 39.2, 0.85), (4.6, -103.5, 39.4, 1.0), (6.5, -104.6, 39.5, 1.12)],
        [PIN("eh_kc", "KANSAS CITY", 0.2, "l", 34, WHITE), R(_dense(I70_E[::6], 2), 0.6, 3.6, YELLOW, 7),
         PIN("eh_denver", "DENVER", 4.0, "t", 40), LAB("eh_denver", "Y AHÍ SE MORÍA", 5.0, 40, RED_, dx=0, dy=90)],
        [Badge("EL PLAN DE LAS INTERESTATALES", 0.3, None)])
    Pu(229.24, "CxghIGE-RMk", "SEGUIR POR LAS MONTAÑAS: «DEMASIADO CARO»", m="r", size=60)
    MAP(233.72, "eh_us", [(0, -105.6, 39.0, 1.15), (3.2, -105.9, 39.0, 1.25)],
        [dict(type="state", name="Colorado", t0=0.0, color=YELLOW, width=3),
         dict(type="poly", pts=[(-109.05, 41.0), (-105.6, 41.0), (-105.6, 37.0), (-109.05, 37.0)], t0=0.4, fill=RED_, color=RED_, alpha=0.3),
         R(_dense(I70_E[::6], 2)[-40:], 0.0, 0.01, YELLOW, 7), PIN("eh_denver", "DENVER", 0.1, "r", 36, WHITE),
         LAB((-107.2, 39.3), "SIN AUTOPISTA", 0.8, 44, WHITE)], [Badge("MEDIO ESTADO, DEL OTRO LADO", 0.3, None)])
    PL(236.92, "23795", "EL GOBERNADOR ED JOHNSON", "Edwin C. Johnson (a la derecha), 1937", YELLOW, 56)
    Pu(240.28, "XWW746i6WoM", "MARZO DE 1955 · EN EL SENADO", m="in", size=70)
    CNT(243.32, kb(U("a6h5e59r15o"), "l"), 0, 500, "{:.0f}", "MILLAS MÁS DE AUTOPISTA", size=190)
    Pu(246.3, "dJpIQw4C818", "UNA VIEJA BROMA DE CAZADORES", m="in", size=70)
    Pu(250.64, "2D9hswRQfG8", "UN HOMBRE SE TOPA CON UN OSO… Y SE PONE A REZAR", m="punch", size=54)
    QUOTE(254.22, kb(U("4nbfx2KxQIQ"), "in", "dark"), "«SEÑOR, SI NO ME VAS A AYUDAR A MÍ, POR LO MENOS NO AYUDES AL OSO»",
          ("oso»",), None, 68)
    Pu(258.42, "p7pEokZap1o", "SIN SU AUTOPISTA… QUE NO APROBARAN ESE MAPA", m="in", size=58)
    Pu(263.2, "jpkvklXwt98", "TARDÓ MÁS DE DOS AÑOS… PERO APARECIÓ", m="l", size=60)
    MAP(267.72, "eh_us", [(0, -106.5, 39.2, 0.95), (6.0, -108.4, 39.0, 1.05)],
        [R(_dense(I70_E[::6], 2)[-60:], 0.0, 0.01, YELLOW, 7), PIN("eh_denver", "DENVER", 0.1, "r", 34, WHITE),
         R(I70_M[::4] + I70_W[::4], 1.0, 3.2, YELLOW, 7, dash=16), PIN("eh_cove", "UTAH", 4.0, "l", 40)],
        [Badge("OCTUBRE DE 1957", 0.3, None)])
    Pu(274.38, "d91KFAekDtQ", "EN UTAH SE ENTERARON POR EL ANUNCIO", m="r", size=62)
    PF(277.86, 7866733288, "PERMISO, SÍ. ¿PERO POR DÓNDE?", "Subiendo a Loveland Pass, agosto de 1972", m="up", size=66,
       g="archival")
    PLK(282.34, "36179", "LA FUERON CONSTRUYENDO POR TRAMOS", "La I-70 cerca de Avon, Colorado · Carol M. Highsmith", m="l")
    MAP(285.84, "eh_reg", [(0, -105.78, 39.70, 0.95), (4.0, -105.86, 39.68, 1.12)],
        [R(I70_FOOT[::2], 0.2, 2.0, YELLOW, 8), PIN(PASS, "LOVELAND PASS", 0.6, "t", 36, WHITE),
         LAB(I70_FOOT[-1], "Y AHÍ SE ACABÓ", 2.4, 42, RED_, dy=70)], [Badge("LA I-70 LLEGA AL PIE DEL PASO", 0.3, None)])

    # ============================== LA PRIMERA RESPUESTA (291 - 471)
    SUBS(290.68, V("np_fresa3", None, 0.0), "ANTES DE SEGUIR, UNA COSA")
    SUBS(294.44, V("np_plow", None, 0.0), "ESTE VIAJE NO COBRA PEAJE")
    PORT(298.34, "UNA TARDE DE ENERO", V("np_nevada2", None, 0.0), "FINALES DE LOS 60", None)
    Pu(300.92, "dtz_OqjBHYs", "VIENES DE DENVER CON LA FAMILIA", m="l", size=64)
    Pu(304.02, "1EMevncWC9Y", "LA AUTOPISTA ES NUEVA, ANCHA, CASI VACÍA…", m="in", size=58)
    STAMP(307.26, kb(F(52706790652), "punch"), "SE TERMINA", None, size=120)
    Pu(309.42, "fA3nNCxuYKU", "ENFRENTE, LA MONTAÑA BLANCA", m="up", size=66)
    PF(311.9, 7866689344, "HAY QUE SUBIRLA POR LA CARRETERA VIEJA", "Subiendo a Loveland Pass, 1972", m="up", size=58, g="archival")
    Pu(314.0, "en0OKKO2dkQ", "EN FILA, DETRÁS DE UN CAMIÓN QUE APENAS AVANZA", m="in", size=54)
    NP(317.14, "nevada2", "EMPIEZA A NEVAR", size=78, start=2.0)
    Pu(319.82, "0hnMa9K7pW8", "SOLO LAS LUCES ROJAS DEL DE ADELANTE", m="punch", size=60)
    Pu(322.5, "fml6u3SVtQU", "DE UN LADO, ROCA. DEL OTRO, NADA", m="in", size=64)
    Pu(325.1, "FC6aSu6V1bE", "EN EL CARRO NADIE HABLA", m="in", size=64)
    Pu(326.9, "OAG8g8ByID4", "LAS MANOS PEGADAS AL VOLANTE", m="punch", size=64)
    Pu(329.56, "_-fitCXT_uQ", "Y TODAVÍA FALTA LA BAJADA", m="down", size=66, col=YELLOW)
    MAP(332.08, "eh_loc", [(0, -105.90, 39.665, 0.9), (2.9, -105.895, 39.662, 0.95)],
        [R(US6, 0.2, 2.0, ORANGE_, 7), PIN(PASS, "LOVELAND PASS", 0.6, "t", 34, WHITE)],
        [Badge("9,5 MILLAS", 0.3, None)])
    CNT(335.0, V("np_ventisca", None, 0.0), 0, 60, "{:.0f} MIN", "CASI UNA HORA CON MAL TIEMPO", size=170)
    Pu(337.7, "WM-e6BAIcVg", "LA SOLUCIÓN PARECÍA CLARÍSIMA", m="in", size=66)
    Pu(341.18, "n5Vz2ry2sD0", "ENSANCHAR ESA CARRETERA Y LISTO", m="up", size=66, col=YELLOW)
    Pu(343.9, "IxCnhxrW7qo", "YA EXISTÍA, YA CRUZABA, YA SE SABÍA POR DÓNDE", m="l", size=56)
    Pu(346.42, "1HgkwxaPkE8", "PERO NADIE LA HABÍA PENSADO PARA UN TRÁILER", m="in", size=58)
    PLK(349.58, "3a39659", "NI SIQUIERA PARA UN CARRO", "Auto Ford en un camino de montaña, Colorado, 1910", m="punch", size=66)
    PLK(351.6, "17866", "VENÍA DE UN CAMINO DE CARRETAS DE 1879", "Recua en un camino de montaña, Colorado, 1898 · Imagen ilustrativa",
        m="l", size=56)
    P(354.8, "l_48433.jpg", "LO ABRIÓ UN EMPRESARIO DEL FERROCARRIL", "Tren de vapor en Georgetown, Colorado · Imagen ilustrativa",
      "Carol M. Highsmith · " + CAP_LOC, m="in", size=60)
    NAME(356.94, U("80N41Pt698Q"), "WILLIAM LOVELAND", "EMPRESARIO DEL FERROCARRIL", "NO CONSIGUIÓ SUBIR SUS TRENES HASTA ALLÁ ARRIBA", m="l")
    Pu(361.08, "EBJ6kdKHqrs", "DONDE NO PUDO EL TREN, PASARON LOS CABALLOS", m="in", size=58)
    PLK(363.82, "1a01592", "DANDO VUELTAS Y VUELTAS", "Camino de diligencias Ouray–Silverton, Colorado · Imagen ilustrativa", m="up",
        size=66)
    PLK(367.08, "8b26130", "MUCHOS AÑOS DESPUÉS ENSANCHARON EL CAMINO", "Obras en un camino de montaña, Colorado, 1940 · Imagen ilustrativa",
        m="in", size=56)
    PF(369.26, 7866752144, "ASFALTO EN 1950… Y LAS VUELTAS SE QUEDARON", "Loveland Pass, agosto de 1972", m="l", size=58, g="archival")
    Pu(373.44, "dmHnXJ-5iIQ", "UNA INTERESTATAL NO ADMITE ESAS VUELTAS", m="in", size=60)
    Pu(376.4, "lYBDJP9oSEk", "LAS MISMAS REGLAS EN LAS MONTAÑAS ROCOSAS…", m="r", size=58)
    Pu(378.9, "UBvWnRtWXPo", "…QUE EN LOS CAMPOS DE KANSAS", m="l", size=62)
    Pu(381.1, "bqGdhrAftLc", "DOS CARRILES POR SENTIDO, AMPLIOS Y SEPARADOS", m="in", size=56)
    Pu(385.4, "OVKRxZub9f4", "CURVAS QUE UN TRÁILER TOME SIN FRENAR", m="l", size=60)
    Pu(389.76, "EPaP-japcaw", "Y SOBRE TODO: PASAR EN ENERO…", m="in", size=62)
    NP(392.4, "cresta", "…IGUAL QUE EN JULIO", size=72, col=YELLOW)
    Pu(394.68, "TFq2Yz8qirQ", "AHORA PIENSA EN UNA CURVA DE HERRADURA", m="punch", size=60)
    G(398.52, G26.hairpin, mode="widen", t0=0.0)
    Pu(403.08, "S5dhgKIcaS0", "MÁS ROCA Y MÁS NIEVE SOBRE LA CURVA DE ABAJO", m="down", size=56)
    G(406.2, G26.hairpin, mode="chain", t0=-2.0)
    NAME(411.04, U("AFB6S2kibuk"), "LYON L. PAVLO", "INGENIERO DE NUEVA YORK", "EL ESTADO LE ENCARGÓ EL PROBLEMA")
    G(415.3, G26.routes, t0=0.0)
    PLK(419.46, "8d35749", "NO ERA UN CERRO CUALQUIERA", "Letrero de la divisoria continental, Loveland Pass, 1942", m="in", size=62)
    G(422.1, G26.divide, t0=0.6)
    Pu(427.4, "R1E7t7MH1qU", "…Y LA DEL OTRO LADO, AL PACÍFICO", m="r", size=62)
    G(431.86, G26.routes, t0=-2.6, x_t=2.9)
    STAMP(436.4, kb("l_8c16038.jpg", "in", "archival"), "IMPOSIBLE", "POR ARRIBA, CON LAS REGLAS DE UNA INTERESTATAL", tex=ARCH, size=120)
    Q(438.6, Q1, Q1H, kb("l_8c15968.jpg", "in", "archival"), "LA PRIMERA PREGUNTA")
    NP(443.62, "ventisca", "SERVÍA PARA CRUZAR CUANDO LA MONTAÑA QUERÍA", size=56)
    Pu(447.26, "753ysY2PGy8", "EN SUS CURVAS NO CABÍA UNA AUTOPISTA", m="up", size=60)
    STAMP(450.16, kb(U("BnQkWPq1_2s"), "in"), "CERRADA", "CUALQUIER TORMENTA LA PODÍA CERRAR", size=120)
    G(452.7, G26.profile, mode="road", t0=-2.2)
    Pu(457.52, "m2d_5t65afo", "HABÍA QUE ESQUIVAR LAS HERRADURAS Y LAS AVALANCHAS", m="punch", size=54)
    G(459.7, G26.profile, mode="tunnel", t0=-0.2)
    MAP(462.6, "eh_reg", [(0, -105.935, 39.672, 1.45), (2.6, -105.94, 39.672, 1.6)],
        [PIN("eh_straight", "STRAIGHT CREEK", 0.3, "b", 36, CYAN_), PIN(TUN, "EL TÚNEL", 1.0, "t", 36)],
        [Badge("UN SITIO CERCANO", 0.3, None)])
    CARD(465.26, [("CALCULARON", 60, WHITE, 0.4, 0.0), ("3 AÑOS DE OBRA", 130, YELLOW, 0.53, 0.2)])
    STAMP(467.82, kb(U("5EoWFa_Htdo"), "punch"), "SE DERRUMBÓ", "ESE PLAZO FUE LO PRIMERO QUE SE DERRUMBÓ", size=110)

    # ============================== LA OBRA (471 - 611)
    PORT(470.72, "LA OBRA", kb(U("F2iCP_knaj8"), "in"), "1967 – 1973", None)
    Pu(473.02, "TgtKBX2-_do", "ANTES, UN TÚNEL DE PRUEBA EN EL SITIO NUEVO", m="in", size=58)
    Pu(477.0, "cAq3crYmgno", "LO ESTUDIARON PIE POR PIE", m="punch", size=66)
    CNT(479.7, kb(U("8TIx-U2kCQA"), "in"), 0, 75, "{:.0f} %", "DE ESA ROCA NO SE SOSTENÍA SOLA", size=190)
    Pu(483.9, "ZP41QwVXf5Y", "NO ERA BUENA NOTICIA, PERO YA LO SABÍAN", m="l", size=60)
    Pu(486.86, "hETJ5PBJDKw", "Y CON ESE DATO PUSIERON PRECIO", m="in", size=64)
    Pu(488.86, "SKcTKYNRvHY", "OCTUBRE DE 1967 · CUATRO CONSTRUCTORAS", m="in", size=60)
    CNT(493.32, kb(U("xmddEHyCisc"), "l"), 0, 54, "US$ {:.0f} MILLONES", "EL CONTRATO", size=140)
    Pu(496.42, "5qzRina6Ivo", "MARZO DE 1968 · EMPIEZA LA OBRA", m="in", size=64)
    CARD(498.94, [("LA TRAMPA", 150, RED_, 0.5, 0.0)])
    G(500.74, G26.offset, t0=0.0)
    Pu(506.92, "TfBJbT9MrFc", "Y EN ESA DISTANCIA, LA MONTAÑA CAMBIABA", m="up", size=60)
    Pu(509.44, "bt-ZiOqI8Hc", "ADEMÁS ERA ENORME: CASI 50 PIES DE ALTO", m="up", size=60)
    PLK(512.54, "1s15317", "UN HOYO CHICO NO TE AVISA CUÁNTO VA A PESAR LA ROCA", "Inicio de un túnel, Pensilvania, 1903 · Imagen ilustrativa",
        m="in", size=52)
    NAME(516.66, U("4l8F6jn0CBU"), "CHARLES SHUMATE", "INGENIERO EN JEFE DEL ESTADO", "LO RECONOCIÓ DESPUÉS")
    QUOTE(521.4, kb(U("-m88z7ily-w"), "in", "dark"), "«CONTRATAMOS A LOS MEJORES CEREBROS QUE PUDIMOS… Y ESE CÁLCULO NO LO SABÍA HACER NADIE»",
          ("mejores", "cerebros", "nadie»"), "CHARLES SHUMATE", 60)
    G(526.36, G26.profile, mode="fault", t0=0.0)
    Pu(530.6, "4admqbSrJIQ", "MILLONES DE AÑOS MOLIÉNDOSE A SÍ MISMA", m="punch", size=60)
    G(533.14, G26.squeeze, mode="mud", t0=0.0)
    Pu(537.68, "jhjixIHT5cg", "CON MIL PIES DE MONTAÑA ENCIMA, EL LODO BUSCABA POR DÓNDE ESCAPAR", m="in", size=50)
    Pu(542.32, "kj1A3wta7qY", "PIENSA EN UN TUBO DE PASTA DE DIENTES", m="punch", size=62)
    G(544.6, G26.squeeze, mode="tube", t0=-0.6)
    PF(548.84, 5841715321, "LAS CONSTRUCTORAS COMPRARON UN ESCUDO", "Escudo de una tuneladora, Nueva York, 2011 · Imagen ilustrativa",
       m="in", size=60)
    PF(551.08, 6818925702, "UNA CORAZA DE ACERO CASI TAN GRANDE COMO EL TÚNEL", "Escudo de tuneladora · Imagen ilustrativa", m="l",
       size=54)
    Pu(555.84, "I7iOI26HaaA", "SOSTIENE EL TECHO MIENTRAS LOS HOMBRES CAVAN ADENTRO", m="in", size=52)
    G(559.76, G26.shield, mode="advance", t0=1.0)
    G(566.52, G26.shield, mode="stuck", t0=0.2)
    PLK(572.3, "3b36023", "ATORADO, CON LA OBRA ENTERA DETRÁS", "Túnel de la presa Hoover, 1934 · Imagen ilustrativa", m="in", size=58)
    STAMP(575.94, kb(U("8TIx-U2kCQA"), "punch"), "FRACASO", "FUE TAL EL FRACASO QUE UN PERIÓDICO…", size=130)
    PF(578.7, 52434444951, "…LO COMPARÓ CON EL EDSEL", "Ford Edsel, 1958", m="in", size=70, col=YELLOW)
    PF(582.06, 52435001538, "EL CARRO DE FORD FAMOSO POR LO MAL QUE SE VENDIÓ", "Ford Edsel, 1958", m="l", size=52)
    NAME(584.12, U("CD4WHrWio6Q"), "RUBE HOPPER", "INGENIERO DEL DISTRITO", "NO PERDIÓ EL HUMOR")
    QUOTE(587.78, kb(U("sYK-jN0sKBY"), "in", "dark"), "«ÍBAMOS SIGUIENDO EL LIBRO… PERO LA MALDITA MONTAÑA NO SABÍA LEER»",
          ("libro…", "leer»"), "RUBE HOPPER", 66)
    Pu(593.5, "6uVjAEWpm28", "COMO NO SABÍA LEER, HABÍA QUE VIGILARLA", m="in", size=60)
    PLK(596.14, "48438", "TÉCNICOS QUE REVISABAN CUÁNTO SE MOVÍA LA ROCA", "Mina en Georgetown, Colorado · Imagen ilustrativa",
        m="punch", size=52)
    Pu(600.22, "7aWC1PAsd7Y", "PERO UNA PERSONA DE ESE GRUPO TRABAJABA DESDE AFUERA", m="in", size=52)
    STAMP(603.26, kb(U("gDvVSAvRbd4"), "in"), "PROHIBIDO ENTRAR", None, size=100)
    CARD(605.6, [("NO OLVIDES ESE DETALLE", 96, YELLOW, 0.44, 0.0), ("LA PROHIBICIÓN NO TENÍA NADA QUE VER CON LA FALLA", 50, WHITE, 0.58, 2.2)])

    # ============================== EL MÉTODO (611 - 738)
    PORT(610.72, "DESPACIO Y A MANO", kb(U("MEIQvZYiMQI"), "in"), "1970", None)
    Pu(613.58, "P6lqUKhatuM", "SOLO QUEDABA AVANZAR DESPACIO", m="punch", size=64)
    STAMP(616.04, kb(U("qdUDnCjo7e0"), "in"), "CARO", "Y DESPACIO SALE CARO", size=150)
    Pu(618.4, "SoqUtQ5MJlY", "FINALES DE 1970: SE ACABA EL PRECIO FIJO", m="in", size=58)
    Pu(622.76, "rLtWTW1PQI0", "AHORA SE PAGABA LO QUE SE FUERA GASTANDO", m="l", size=58)
    STAMP(625.14, kb(U("AURzUUZQnWA"), "in"), "HISTORIA", "LOS 54 MILLONES DEL CONTRATO", size=130)
    Pu(629.0, "GZ3TyfCdJWc", "HACÍA FALTA OTRO MÉTODO… Y SONABA A BROMA", m="in", size=58)
    G(632.88, G26.drifts, mode="build", t0=0.6)
    Pu(640.74, "_VY5JgkB3z0", "CAVABAN EL PRIMERO…", m="punch", size=70)
    Pu(643.2, "4xLxkDeiJC0", "…LO RELLENABAN DE CONCRETO…", m="in", size=66)
    Pu(644.9, "jYNvXKTUYvs", "…Y ESE CONCRETO ERA EL PISO DEL SIGUIENTE", m="l", size=60)
    G(648.4, G26.drifts, mode="core", t0=0.0, step=0.0)
    G(654.5, G26.drifts, mode="door", t0=0.0)
    QUOTE(658.58, kb(U("3A-6wICgLc8"), "in", "dark"), "«UN POCO LENTO… PERO NO FALLA»", ("lento…", "falla»"), "RUBE HOPPER", 80)
    Pu(661.9, "qvBYnMuNJ9A", "AUN YENDO DESPACIO, HACÍA FALTA UN EJÉRCITO", m="in", size=58)
    CNT(664.64, kb("l_3b32338.jpg", "l", "archival"), 0, 1140, "{:,.0f}", "PERSONAS", size=190, tex=ARCH,
        extra=[Caption("Cuadrilla de un túnel, Washington, 1904 · Imagen ilustrativa", CAP_LOC, 0.3)])
    G(667.32, G26.shifts, t0=0.0)
    NP(673.3, "picos", "A 11.000 PIES, SUBIR UNA ESCALERA YA CANSA", size=56)
    Pu(675.48, "WYxszmANp9g", "LODO, POCA LUZ Y UN RUIDO QUE NO DEJABA OÍR A NADIE", m="in", size=52)
    Pu(679.5, "aYwDV1Q_Fu8", "CAMIONES, GRÚAS Y HOMBRES A PIE EN EL MISMO ESPACIO", m="l", size=52)
    Pu(684.34, "D46mXLsQRJw", "EL PELIGRO NO SIEMPRE VENÍA DEL TECHO", m="in", size=62)
    G(688.02, G26.ramp, mode="reverse", t0=0.0)
    CARD(694.66, [("UN TRABAJADOR DE UNA EMPRESA ELÉCTRICA", 60, WHITE, 0.38, 0.1), ("ESTABA EN SU CAMINO", 60, WHITE, 0.48, 1.4),
                  ("Y EL CAMIÓN LO MATÓ", 100, RED_, 0.62, 3.3)])
    G(700.24, G26.ramp, mode="aisle", t0=0.0)
    Pu(706.66, "fbtHV94f-bA", "UNA COMISIÓN FEDERAL · MÁS DE DOS AÑOS PARA DECIDIR", m="in", size=54)
    CARD(711.42, [("EL ACCIDENTE, POR SÍ SOLO,", 60, WHITE, 0.36, 0.1), ("NO PROBABA QUE LA RAMPA FUERA INSEGURA", 60, WHITE, 0.46, 0.6),
                  ("PERO EL PASILLO SÍ HACÍA FALTA", 78, YELLOW, 0.62, 4.2)])
    G(717.66, G26.ramp, mode="fine", t0=0.0)
    G(721.22, G26.helmets, mode="three", t0=-0.4)
    Pu(723.76, "z2iR1E2pC_k", "LA FALLA · LOS CAMIONES · LA OSCURIDAD", m="punch", size=62,
       extra=[big("RAZONES PARA TENER MIEDO SOBRABAN", 0.0, 0.1, 48, GREYC)])
    Pu(729.14, "hQYGBi01P74", "MÁS DE 60 MINEROS SOLTARON LA HERRAMIENTA", m="in", size=58)
    CARD(733.56, [("NO FUE POR NADA DE ESO", 70, WHITE, 0.4, 0.0), ("FUE PORQUE VIERON ENTRAR A UNA MUJER", 74, YELLOW, 0.55, 1.6)])

    # ============================== LA PROTESTA (738 - 826)
    PORT(738.22, "LA PERSONA DE AFUERA", kb(U("BzyBjkyVsko"), "in"), "1970 – 1972", None)
    NAME(740.46, U("cgMDbarQHpA"), "JANET BONNEMA", "TÉCNICA DE INGENIERÍA", "LA CONTRATARON POR ERROR")
    Pu(743.52, "qFH7-yKoxik", "1970 · PASÓ EL EXAMEN DEL ESTADO", m="punch", size=64)
    G(747.96, G26.letter, t0=0.0, fix_t=1.7)
    Pu(754.4, "G-iljuup8AU", "AL VER QUE ERA MUJER, LE ACONSEJARON QUE NO ACEPTARA", m="in", size=52)
    CARD(758.4, [("ELLA ACEPTÓ", 140, YELLOW, 0.5, 0.0)])
    G(760.98, G26.portal, mode="out", t0=0.0)
    PLK(763.9, "48439", "UNA SUPERSTICIÓN DE MINEROS", "Mina en Georgetown, Colorado · Imagen ilustrativa", m="in", size=62,
        extra=[big("«UNA MUJER BAJO TIERRA TRAE MALA SUERTE»", 1.8, 0.75, 50, YELLOW)])
    Pu(768.12, "CD4WHrWio6Q", "LOS JEFES HABLABAN DE «LAS GROSERÍAS» Y «LOS BAÑOS»", m="l", size=52)
    Pu(772.94, "XU93D-JThyE", "JULIO DE 1972 · EL GOBIERNO FEDERAL", m="in", size=62)
    STAMP(777.26, kb(U("6kA9FjqUxhM"), "in"), "DISCRIMINACIÓN", "AQUELLO TENÍA OTRO NOMBRE", size=96)
    Pu(779.72, "gCIlPKFrRjE", "EL ESTADO NO HIZO CASO… Y ELLA DEMANDÓ", m="in", size=60)
    Pu(782.84, "SKcTKYNRvHY", "MESES DESPUÉS, UN ARREGLO", m="punch", size=70)
    Pu(785.38, "VvxIHwxdXos", "9 DE NOVIEMBRE · OVEROL Y CASCO", m="in", size=66, col=YELLOW)
    PLK(789.68, "48437", "ENTRÓ CAMINANDO POR EL LODO, CON PERIODISTAS DETRÁS", "Mina en Georgetown, Colorado · Imagen ilustrativa",
        m="in", size=52)
    G(794.68, G26.portal, mode="enter", t0=0.4)
    CARD(799.86, [("LA REVISTA LIFE CONTÓ DESPUÉS", 62, WHITE, 0.38, 0.0), ("QUÉ HIZO LA MONTAÑA AL ENTERARSE", 62, WHITE, 0.48, 0.5)])
    CARD(803.52, [("NADA", 170, YELLOW, 0.46, 0.0), ("EL TECHO SIGUIÓ EN SU SITIO", 56, WHITE, 0.62, 0.6)])
    G(806.02, G26.portal, mode="back", t0=0.0)
    G(809.58, G26.gauge, t0=0.7)
    Pu(815.18, "7pqS06wgvEw", "EN AQUELLA MONTAÑA NO HABÍA TRABAJO MÁS IMPORTANTE", m="in", size=52)
    STAMP(817.96, kb(U("YjOLYP9Rf0U"), "in"), "PROHIBIDO", "Y SE LO HABÍAN PROHIBIDO DESDE QUE LA CONTRATARON", size=120)
    PF(820.58, 3255758758, "4 MESES MÁS TARDE SE ABRIÓ EL TÚNEL", "Túnel Eisenhower", m="punch", size=60)
    Pu(822.76, "tv53M6u2bAQ", "POR FIN PODÍA ENTRAR CUALQUIERA… O CASI", m="in", size=58)

    # ============================== LA APERTURA (826 - 898)
    PORT(825.8, "LA APERTURA", V("np_nevada1", None, 1.5), "8 DE MARZO DE 1973", "CON COPOS DE NIEVE EN EL AIRE")
    PF(829.2, 3289031839, "PASARON LOS PRIMEROS CARROS", "I-70 con nieve, Colorado", m="in", size=64)
    G(832.12, G26.bars, title="CRUZAR LA MONTAÑA", rows=[("POR ARRIBA", 60, ORANGE_, "HASTA 1 HORA"), ("POR ADENTRO", 5, CYAN_, "5 MINUTOS")],
      t0=0.0)
    G(836.22, G26.bars, title="LA OBRA", rows=[("LO PREVISTO", 3, GREYC, "3 AÑOS"), ("LO QUE DURÓ", 5, ORANGE_, "5 AÑOS")], t0=0.0)
    G(839.2, G26.bars, title="LO QUE COSTÓ", rows=[("EL CONTRATO", 54, GREYC, "US$ 54 MILLONES"), ("AL FINAL", 108, RED_, "≈ US$ 108 MILLONES")],
      t0=0.0, big_="EL DOBLE", big_t=2.4)
    PL(843.42, "3a55065", "LE PUSIERON EISENHOWER", "Dwight D. Eisenhower, 1950", YELLOW, 52,
       extra=[big("POR EL PRESIDENTE DE LA LEY DE LAS INTERESTATALES", 2.4, 0.118, 36)])
    G(848.68, G26.tubes, mode="one", t0=0.0)
    PLK(853.24, "3b11375", "FALTABA EL OTRO: VOLVIERON A LA MISMA MONTAÑA", "Acueducto de Catskill, Nueva York · Imagen ilustrativa", m="in", size=56)
    G(856.48, G26.tubes, mode="two", t0=0.0)
    Pu(860.6, "vALLu4Gq7Qk", "ED JOHNSON, «EL GOBERNADOR DEL OSO»", m="punch", size=62)
    G(863.34, G26.profile, mode="fault", t0=-2.0)
    G(867.58, G26.helmets, mode="seven", t0=0.0)
    PF(871.88, 8761619827, "TODO, PARA QUE NADIE TUVIERA QUE SUBIR", "Loveland Pass, 1983", m="up", size=60, g="archival")
    G(874.92, G26.profile, mode="hazmat", t0=0.0)
    Pu(878.72, "uvNFX_MXVJk", "LA GASOLINA SIGUE YENDO POR ARRIBA", m="in", size=64)
    Pu(880.9, "7VvV06VmNAg", "POR LAS MISMAS HERRADURAS DE SIEMPRE", m="down", size=62)
    Q(882.86, "Si el túnel se hizo para quitar ese peligro, ¿por qué dejaron allá justo a los que más peligro llevan?",
      ("peligro,", "más", "peligro", "llevan?"), kb(U("D_nWwfbSNH8"), "in"), "LA PREGUNTA")
    Pu(889.32, "xony2-bHzRs", "LA RESPUESTA, A UNAS CURVAS MÁS ADELANTE", m="up", size=58)
    SUBS(891.46, V("np_fresa1", None, 0.0), "¿YA SUBISTE CON NOSOTROS HASTA ACÁ?")
    SUBS(894.36, V("np_fresa2", None, 0.0), "ESE APOYO MANTIENE ESTE CANAL EN LA CARRETERA")

    # ============================== EL INTENTO DE 2016 (898 - 987)
    PORT(898.28, "UN RIESGO PARA TODOS", kb(U("KmXG95AeU00"), "in"), None, "INCLUSO PARA QUIEN NUNCA PISA ESA CARRETERA")
    Pu(902.42, "dkWY6Jgryiw", "AGOSTO DE 2013 · UNA CISTERNA, CERCA DE LA CIMA", m="punch", size=56)
    G(905.0, G26.spill, t0=0.2)
    Pu(909.54, "_9FgIn3IGWE", "EL LÍQUIDO CORRIÓ CUESTA ABAJO POR LA ORILLA", m="down", size=56)
    PF(912.58, 36503244935, "DE ESE LADO BAJA PARTE DEL AGUA QUE BEBE LA CIUDAD", "Embalse de Dillon, Colorado", m="l", size=50)
    Pu(916.58, "Vu0y1qsPqHY", "AL AGUA NO LE PASÓ NADA…", m="in", size=62)
    NP(918.1, "dozer", "…PERO LIMPIAR AQUELLO TOMÓ SEMANAS", size=60, start=9.5)
    CARD(919.84, [("CADA SUSTO REVIVÍA LA MISMA IDEA", 58, WHITE, 0.4, 0.0), ("«MÉTANLOS AL TÚNEL»", 110, YELLOW, 0.55, 2.4)])
    PF(923.58, 3289033883, "2016: PARECÍA QUE POR FIN IBA A PASAR", "Túnel Eisenhower", m="punch", size=60)
    G(926.84, G26.firesys, mode="system", t0=0.0)
    Pu(932.9, "41X6FwTwPh4", "CASI DOS MILLAS DE TUBERÍA", m="l", size=66)
    Pu(935.18, "DVqdk8MTp2I", "30.000 GALONES DE AGUA · SENSORES DE CALOR", m="punch", size=58)
    QUOTE(938.66, kb(U("jpkvklXwt98"), "in", "dark"), "UN INFORME DEL ESTADO: «CON ALGO ASÍ SE PODRÍA CAMBIAR LA REGLA»", ("cambiar", "regla»"), None, 62)
    STAMP(944.26, kb(F(5934478237), "in"), "SIN CAMBIOS", "EL SISTEMA SE INSTALÓ… Y LA REGLA SE QUEDÓ IGUAL", size=110)
    Pu(947.08, "a6h5e59r15o", "2019 · HASTA UNA LEY PARA VOLVER A ESTUDIARLO", m="in", size=56)
    Pu(950.58, "ucdqeuv3nQM", "Y LOS CAMIONES SIGUEN SUBIENDO", m="l", size=64)
    Pu(952.94, "Kvata5juryE", "BUENO… CASI SIEMPRE", m="in", size=72, col=YELLOW)
    Pu(955.2, "QBcKp_kG8h4", "HAY DÍAS EN QUE PASA ALGO MUY RARO", m="punch", size=60)
    PF(958.42, 19617977268, "VAS POR LA I-70 Y TIENES DELANTE LA BOCA DEL TÚNEL", "Túnel Eisenhower–Johnson, I-70", m="punch", size=52)
    G(961.16, G26.convoy, mode="red", t0=0.0)
    Pu(963.66, "JgEtmgOjoew", "ATRÁS PREGUNTAN QUÉ PASÓ… Y NO SABES QUÉ DECIR", m="in", size=54)
    Pu(967.22, "dcdIVHpFDus", "POR EL ESPEJO: UNA CISTERNA… Y OTRA… Y OTRA", m="punch", size=56)
    G(970.4, G26.convoy, mode="pass", t0=0.0)
    Pu(975.1, "A2ilUcrYxFg", "UNA TRAS OTRA, AL TÚNEL QUE TIENEN PROHIBIDO", m="in", size=56)
    STAMP(978.74, kb(U("TefQ6PQr5pg"), "in"), "PASO CERRADO", "ARRIBA CERRARON EL PASO: SE CAMBIAN LOS PAPELES", size=100)
    G(982.06, G26.convoy, mode="swap", t0=0.0)

    # ============================== LA GRAN RESPUESTA Y CIERRE (987 - end)
    PORT(987.06, "SÍ CABEN", kb(U("Xo2dqifUn_8"), "in"), None, "Y SÍ PUEDEN CRUZARLO")
    Q(990.38, Q2, Q2H, kb(U("uvNFX_MXVJk"), "out"), "LA SEGUNDA PREGUNTA")
    Pu(995.72, "vpAAYceqdWQ", "LA REGLA NO CUIDA AL CAMIÓN: CUIDA A LOS DE ADENTRO", m="in", size=54)
    Pu(1000.52, "c3EU6AQGRvg", "ALLÁ ARRIBA ARDE AL AIRE LIBRE, Y LA GENTE PUEDE ALEJARSE", m="in", size=50)
    Vt(1005.68, kb(U("5hDqIeWJsOc"), "punch", "dark"), "EN EL TÚNEL, ENCERRADO CON CIENTOS DE PERSONAS", size=54, tex=DARK)
    G(1010.28, G26.bars, title="EL CÁLCULO DEL ESTADO", rows=[("LO QUE EL TÚNEL AGUANTA", 1, CYAN_, "1"),
                                                             ("UNA CISTERNA EN LLAMAS", 5, RED_, "HASTA 5 VECES")], t0=0.0,
      sub="CALOR QUE PUEDE SOLTAR UN INCENDIO")
    Pu(1015.6, "soMAAccwYqk", "DEL QUE ESE TÚNEL ESTÁ HECHO PARA AGUANTAR", m="in", size=56)
    G(1019.34, G26.firesys, mode="car", t0=0.0)
    G(1022.96, G26.firesys, mode="tanker", t0=0.0)
    G(1026.62, G26.profile, mode="closed", t0=0.0)
    PF(1031.74, 52706790652, "HACERLO A DIARIO: PARAR LA AUTOPISTA UNA Y OTRA VEZ", "I-70 cerca de Loveland", m="l", size=52)
    CARD(1036.62, [("ABRIR ESE TÚNEL COSTÓ", 66, WHITE, 0.42, 0.0), ("SIETE VIDAS", 130, YELLOW, 0.56, 0.4)])
    PF(1038.68, 3254930219, "Y LE QUITÓ EL PELIGRO A CASI TODO EL MUNDO", "Túnel Eisenhower", m="in", size=56)
    G(1041.22, G26.profile, mode="both", t0=-0.6)
    Pu(1046.7, "jfwnVZThn6k", "LO LLEVA ALGUIEN CON LAS DOS MANOS EN EL VOLANTE", m="punch", size=54)
    PF(1049.62, 19182949544, "LA PRÓXIMA VEZ QUE VAYAS A ENTRAR A ESE TÚNEL…", "Loveland Pass", m="in", size=54)
    G(1052.5, G26.exit_, mode="end", t0=2.4)
    G(1058.4, G26.convoy, mode="pass", t0=0.0)
    add(1061.36, kb(F(53074133836), "in", "dark"), [Darken(0.55), Caption("Túnel Eisenhower–Johnson, I-70", FC(53074133836), 0.3), rich("¿TÚ QUÉ HARÍAS?", ("harías?",), 0.1, step=0.12, y=0.4, size=110),
                                                      big("¿LAS DEJARÍAS CRUZAR CADA MADRUGADA, CON EL TÚNEL CERRADO PARA LOS DEMÁS?", 1.2, 0.66, 46)],
        tex=DARK)
    add(1066.46, kb(U("Qw63qYaSoSQ"), "in", "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿CRUZAR DE MADRUGADA CON EL TÚNEL CERRADO…",
                                                                            line2="…O SEGUIR MANDÁNDOLAS POR ARRIBA?",
                                                                            cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _room(_declutter(_notes(S)))

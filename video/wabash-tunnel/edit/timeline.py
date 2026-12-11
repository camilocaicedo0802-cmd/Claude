"""The edit: every shot of the Wabash Tunnel video, synced to the voice-over (times in seconds)."""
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
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1052.551837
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
# ------------------------------------------------------------------ Wabash Tunnel specifics
import json

F = lambda i: f"f_{i}.jpg"
U = lambda i: f"u_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
GREEN_ = (90, 200, 120)
CAP_LOC = "Library of Congress"
ILU = "Imagen ilustrativa"
CA = "Chronicling America · Library of Congress"
HS = "Carol M. Highsmith · " + CAP_LOC
FSA = "Farm Security Administration · " + CAP_LOC
SDASM = "San Diego Air & Space Museum · sin restricciones conocidas"

with open(os.path.join(ROOT, "work", "flickr.json")) as _f:
    _FL = json.load(_f)
_LIC = {"Public Domain Mark": "dominio público", "No known copyright restrictions": "sin restricciones conocidas", "CC0 1.0": "CC0"}


def FC(i):
    """On-screen credit for a Flickr photo: author · licence."""
    r = _FL.get(str(i)) if isinstance(_FL, dict) else None
    if not r:
        return "Flickr"
    if str(i).startswith("549485"):
        return SDASM
    a = r.get("author") or r.get("alias") or "Flickr"
    return f"{a} · {_LIC.get(r.get('license', ''), r.get('license', ''))}"


T_S, T_N = (-80.01733, 40.42655), (-80.00936, 40.43455)
P_S, P_N, TERM = (-80.00810, 40.43648), (-80.00694, 40.43824), (-80.0050, 40.4412)

POOL = {
    "tunnel": ["mk_2026", "mk_4067", "mk_1604", "u_iNlNrMjdI_Q", "u_8QsDJ5dPa28", "u_x9YN41slnAA", "u_vpAAYceqdWQ"],
    "traffic": ["mk_3304", "mk_611", "mk_49853", "mk_49820", "mk_44688"],
    "night": ["mk_43293", "mk_42045", "mk_44688"],
    "river": ["mk_43604", "mk_3416", "mk_49859"],
    "money": ["mk_18249", "mk_18304", "u_8lnbXtxFGZw", "u_XG88BYDSDZA", "u_WFvvQj48KeA", "u_fUsDpX0TC64"],
    "docs": ["mk_1439", "u_OQMZwNd3ThU", "u_doplSDELX7E", "u_GJao3ZTX9gU", "u_4mEyvORkbN0"],
    "steel": ["mk_4125", "mk_2248", "u_dSRhwPe6v9c", "u_uQR1eEZBMYY", "u_wFFw_xUTXOY"],
    "fan": ["u_n2QtwJ_CDNc", "u_laVPLiAi-oU", "u_E-bQQNMbI6k", "u_cI-2N2bV6Lo"],
    "elec": ["u_uKtiicv5R38", "u_hHDGv1W5IBc", "u_a8p2n9KZRxI", "u_kXC6XhVL1e4"],
    "commute": ["u_PB4qGlCJ0aA", "u_0snRWz6IfQU", "mk_44650"],
    "inspect": ["u_sYK-jN0sKBY", "u_WzXvVof2PvI", "u_g7kDjtik3TE"],
    "pghnight": ["u_ruCdULg9Kx0", "u_27WhVnNQoxo", "u_YfoxivJxNT4", "u_WCneKcsTj6U"],
}
# clips and stills that are not the Wabash Tunnel itself: small 'imagen ilustrativa' line
NOTE = [("mk_", ILU)]
ILU_U = {"iNlNrMjdI_Q", "8QsDJ5dPa28", "x9YN41slnAA", "vpAAYceqdWQ", "yQ7rpXgdrjc", "D3sMOUcFCSM", "3WwpGlGnfjA", "PN-m8hQi4fI",
         "RjPG-_LVmiQ", "5hDqIeWJsOc", "gmy25xvSkq8", "W-wCP4zdscI", "WKAC7w5Iv7M", "qaZZy62lGrk", "c4LbkdofQ3M", "UP-OPmjzeP0",
         "3Nxy3XozglM", "lVQUrFOfT_Y", "YZoJgfQnt-I", "FtjVUXQmRIE", "PJJQfVpxTMM", "i73a614YiD8", "sYK-jN0sKBY", "WzXvVof2PvI",
         "g7kDjtik3TE", "n2QtwJ_CDNc", "laVPLiAi-oU", "E-bQQNMbI6k", "uKtiicv5R38", "kXC6XhVL1e4", "dSRhwPe6v9c", "uQR1eEZBMYY",
         "mKqFj9O9JDY", "RSR3kwDCpu4", "Fev7s7NQM3o", "luxjmgIl5aQ", "aFi81Qwyahc", "CgXwuXIdQic", "YfTxKql9vDU", "GrVcHRXLlUc",
         "rTAhtervHsw", "KyaXHgw6nxc", "qBFXbwtCLqY", "J4m7cGWB8O4", "PB4qGlCJ0aA", "0snRWz6IfQU", "5_6rfHnT_Z8"}
ILU_U |= {"pKjgpjqw5Qc", "jOU1Ns2I8Zs", "cI-2N2bV6Lo"}
WB_CAM = ((0.45, 0.27, 1.0), (0.42, 0.26, 1.1))   # f_2060141943: portal and vent building sit in the upper part


def _band(img, t, dur, y1=0.2, k=0.72):
    """Dark band at the top so a line of text stays readable over a newspaper page."""
    h, e = int(1080 * y1), 60
    img[:h] = (img[:h].astype("float32") * (1 - k)).astype(img.dtype)
    for i in range(e):
        a = k * (1 - i / e)
        img[h + i] = (img[h + i].astype("float32") * (1 - a)).astype(img.dtype)


def _band_low(img, t, dur, y0=0.8, k=0.55):
    """Soft dark gradient at the bottom so the caption reads over a white page."""
    h0 = int(1080 * y0)
    n = 1080 - h0
    for i in range(n):
        a = k * (i / n) ** 0.8
        img[h0 + i] = (img[h0 + i].astype("float32") * (1 - a)).astype(img.dtype)


def _lights_off(img, t, dur, t0=1.6):
    """The lights go out: a quick flicker, then near black (the text is drawn on top)."""
    if t < t0:
        return
    k = 0.9 if (t - t0) > 0.35 else (0.75 if int((t - t0) * 20) % 2 == 0 else 0.15)
    img[:] = (img.astype("float32") * (1 - k)).astype(img.dtype)


_KBM = ("in", "l", "out", "r", "up", "punch", "down")


def _avail(n):
    if n.startswith("u_"):
        return os.path.exists(os.path.join(IMG, res(n + ".jpg")))
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0):
    L_ = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L_:
        MISSING.append(theme)
        return Solid("dark_grid")
    n = L_[k % len(L_)]
    if n.startswith("u_"):
        return kb(n + ".jpg", _KBM[k % len(_KBM)], g)
    return V(n, None, start, g, z0, z1, speed)


def LC(lid, fallback, cap, g="archival"):
    return L(lid, fallback, cap if CAP_LOC in cap else cap + " · " + CAP_LOC, g)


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


def _notes(S):
    """Generic clips and stock stills get a small 'imagen ilustrativa' line unless the shot already has a caption."""
    from gfx import Caption
    for sh in S:
        b = sh.base
        p = os.path.basename(getattr(b, "path", "") or "")
        if any(isinstance(o, Caption) for o in sh.ov):
            continue
        if any(type(o).__name__ in ("Rich", "FnOverlay") for o in sh.ov):
            continue
        if isinstance(b, Clip):
            for pre, txt in NOTE:
                if p.startswith(pre) and not p.startswith(("mk_18", "mk_3676", "mk_1439")):
                    sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                    break
        elif p.startswith("u_") and p[2:-4] in ILU_U:
            sh.ov = list(sh.ov) + [Caption(ILU, None, 0.3)]
    return S


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def P(t, img, txt, cap=None, sub=None, m="in", g="doc", col=WHITE, size=62, y=0.86, extra=(), cam=None):
        ov = [big(txt, 0.1, y, size, col)] if txt else []
        if cap:
            ov.append(Caption(cap, sub, 0.3))
        base = kb(img, m, g, cam0=cam[0], cam1=cam[1]) if cam else kb(img, m, g)
        add(t, base, ov + list(extra), tex=ARCH if g in ("archival", "faded") else CLEAN)

    def PL(t, lid, txt, cap, col=WHITE, size=54, fb=None, extra=()):
        add(t, LC(lid, fb or C("river", 0), cap), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra), tex=ARCH)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        lights = [o for o in extra if isinstance(o, FnOverlay)]
        rest = [o for o in extra if not isinstance(o, FnOverlay)]
        add(t, base, lights + ([big(txt, 0.0, y, size, col)] if txt else []) + rest, tr=tr, td=0.15 if tr else 0.0, tex=tex, post=post)

    def G(t, fn, tr=None, **kw):
        add(t, cus(fn, **kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def GT(t, fn, txt, col=WHITE, size=54, y=0.93, tr=None, **kw):
        add(t, cus(fn, **kw), [big(txt, 0.2, y, size, col)], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def NP(t, img, txt, cap, cy0=0.17, cy1=0.27, size=50, col=WHITE):
        """A real newspaper page (Chronicling America), the camera reading down from the headline."""
        add(t, Still(img, (0.5, cy0, 1.0), (0.5, cy1, 1.05), grade="doc"),
            [FnOverlay(_band), FnOverlay(_band_low), big(txt, 0.3, 0.1, size, col), Caption(cap, CA, 0.4)], tex=ARCH)

    def CARD(t, lines, tr=None):
        add(t, *card(lines), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def Q(t0, text, hl, base, badge):
        add(t0, base, [Darken(0.6), Badge(badge, 0.2, None)] + question(text, hl, size=74), tr="glitch", td=0.3, tex=DARK)

    def q1(t0, base, badge="PREGUNTA 1"):
        Q(t0, "¿Por qué sale de la montaña frente a un río sin puente?", ("montaña", "puente?"), base, badge)

    def q2(t0, base, badge="PREGUNTA 2"):
        Q(t0, "¿Por qué no se podía cerrar aunque casi nadie lo usara?", ("cerrar", "nadie"), base, badge)

    def q3(t0, base, badge="PREGUNTA 3"):
        Q(t0, "¿Y por qué lo cerraron cuando pasaban 10 veces más carros que al principio?", ("cerraron", "10"), base, badge)

    def paper(t, head, date, lines, src="RECREACIÓN"):
        G(t, G20.paper, head=head, date=date, lines=lines, src=src)

    def MAP(t, name, cams, layers, ov=(), tr="zoom"):
        add(t, mp(name, cams, layers), list(ov), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    # ============================== INTRO (0 - 51.4): a cut every 1.5-2.5 s for the first 30 s
    Vt(0.0, C("tunnel", 0, 2.0, "dark"), "", extra=[rich("IMAGINA UN TÚNEL…", ("túnel…",), 0.1, step=0.1, y=0.84, size=80, maxw=0.86)], tex=DARK)
    P(1.2, F(23610656683), "…HACIA UN PUENTE QUE YA NO EXISTE", "Pilar del antiguo puente Wabash", FC(23610656683), m="punch", size=62)
    MAP(w("Pittsburgh", 3.4) - 0.3, "wb_us", [(0, -84.0, 40.0, 0.8), (2.0, -80.4, 40.5, 1.3)],
        [dict(type="state", name="Pennsylvania", t0=0.2, color=YELLOW, width=3),
         dict(type="pin", at="wb_pgh", t0=0.8, label="PITTSBURGH", side="r", box=True, size=44)], [Badge("PENNSYLVANIA", 0.4, None)])
    P(w("montaña", 5.3) - 0.3, U("9HGqJq3vglc"), "BAJO LA MONTAÑA…", "Mount Washington, Pittsburgh", None, m="up", size=72)
    P(w("rascacielos", 7.0) - 0.4, F(1111785443), "…FRENTE A LOS RASCACIELOS", "Pittsburgh desde Mount Washington", FC(1111785443), m="l", size=64)
    P(8.3 - 0.05, F(52313488831), "AL SALIR, EL RÍO DELANTE", "Mount Washington y el Monongahela", FC(52313488831), m="r", size=64)
    P(w("pilares", 10.8) - 0.5, F(52641415848), "DOS PILARES DE PIEDRA…", "Pilar del antiguo puente Wabash", FC(52641415848), m="in", size=70)
    P(w("sostienen", 12.4) - 0.2, F(23610651333), "…QUE NO SOSTIENEN NADA", "Base de un pilar", FC(23610651333), m="up", size=66)
    G(w("carril", 15.0) - 0.4, G22.lane, mode="one")
    P(w("barrera", 16.4) - 0.3, U("WKAC7w5Iv7M"), "UNA BARRERA EN CADA BOCA", m="punch", size=66)
    Vt(18.32 - 0.05, C("traffic", 1, 2.0), "ESPERABAN MILES DE CARROS AL DÍA", size=66, tr="whip_l")
    Vt(w("150", 21.0) - 0.3, kb(U("x9YN41slnAA"), "in", "dark"), "", extra=[Darken(0.35), Counter(0, 150, "{:.0f}", "CARROS AL DÍA", 0.0, 0.7, (0.5, 0.44), 170)], tex=DARK)
    P(w("cerrar", 23.7) - 0.6, U("vpAAYceqdWQ"), "Y AUN ASÍ NO LO PODÍAN CERRAR", m="punch", size=62)
    P(25.16 - 0.05, F(2060141943), "", "Wabash Tunnel", FC(2060141943), cam=WB_CAM,
      extra=[Darken(0.3), Counter(0, 22, "{:.0f} AÑOS", "", 0.0, 0.8, (0.5, 0.44), 170)])
    P(w("mañana", 27.4) - 0.4, U("PB4qGlCJ0aA"), "SUS BARRERAS SUBÍAN CADA MAÑANA", m="r", size=62)
    P(w("noche", 28.9) - 0.3, F(28299664842), "HASTA LA NOCHE DEL 30 DE NOVIEMBRE DE 2026", "Pittsburgh de noche", FC(28299664842), m="in", col=YELLOW, size=56)
    P(32.28 - 0.05, U("iNlNrMjdI_Q"), "NO ES LA HISTORIA DE UN TÚNEL VACÍO", m="in", g="dark", size=62)
    P(w("faltó", 35.6) - 0.7, F(24129402772), "", "Pilar del antiguo puente Wabash", FC(24129402772), m="in",
      extra=[rich("ES LA DE UN TÚNEL AL QUE SIEMPRE LE FALTÓ UNA PIEZA", ("pieza",), 0.05, step=0.07, y=0.84, size=56)])
    q1(37.98 - 0.1, kb(F(52641415848), "in", "dark"))
    q2(41.06 - 0.1, C("tunnel", 2, 0.0, "dark"))
    q3(44.02 - 0.1, C("traffic", 4, 0.0, "dark"))
    add(49.02 - 0.1, kb(F(1111793451), "l", "doc"),
        [Darken(0.35, 0.0, 0.2), BigText("EL WABASH TUNNEL", "serif", 118, WHITE, (0.5, 0.5), 0.1, None, "up"),
         FnOverlay(_underline, y=0.6, t0=0.3), Caption("Pittsburgh desde Mount Washington", FC(1111793451), 0.4)], tr="flash", td=0.2, tex=CLEAN)

    # ============================== EL TÚNEL EN 2004 (51.4 - 143.2)
    add(51.38 - 0.05, *portada("EL TÚNEL EN 2004", C("tunnel", 0, 6.0), None, "EL DÍA QUE LO ABRIERON"), tr="flash", td=0.2, tex=CLEAN)
    G(w("cómo", 54.6) - 0.2, G22.profile, mode="today")
    Vt(57.9 - 0.05, C("commute", 1, 0.0), "LUNES 27 DE DICIEMBRE DE 2004 · 6:00", col=YELLOW, size=60)
    CARD(w("corte", 61.9) - 0.5, [("SIN CORTE DE CINTA", 120, WHITE, 0.44, 0.1), ("NI DISCURSOS", 76, YELLOW, 0.6, 0.5)])
    P(64.96 - 0.05, F(14227564672), "LA PORT AUTHORITY", "Autobús de la Port Authority", FC(14227564672), m="in", size=70)
    Vt(w("dinero", 68.0) - 0.4, C("money", 0, 0.0), "TAN POCO DINERO QUE SE AHORRÓ HASTA LA INAUGURACIÓN", size=50)
    CARD(71.38 - 0.05, [("«SIN DINERO, NO HAY", 96, WHITE, 0.42, 0.1), ("CORTE DE CINTA»", 96, YELLOW, 0.56, 0.4),
                        ("EL PORTAVOZ DE LA PORT AUTHORITY, 2004", 40, GREY_, 0.72, 0.9)])
    G(75.04 - 0.05, G22.lane, mode="length")
    MAP(w("Mount", 79.6) - 1.0, "wb_pgh", [(0, -80.004, 40.436, 0.95), (5.2, -80.011, 40.4325, 1.35)],
        [dict(type="route", ll=[T_S, T_N], t0=0.4, draw=1.6, color=YELLOW, width=8),
         dict(type="label", at=(-80.0215, 40.4290), text="MOUNT WASHINGTON", t0=1.2, size=40, box=True),
         dict(type="label", at=(-79.9965, 40.4352), text="RÍO MONONGAHELA", t0=2.0, size=34, box=True),
         dict(type="pin", at="wb_tunnel_n", t0=2.0, label="WABASH TUNNEL", side="l", box=True, size=36),
         dict(type="label", at=(-80.0005, 40.4428), text="CENTRO", t0=2.6, size=40, box=True)],
        [Badge("MÁS DE MEDIA MILLA", 0.4, None)])
    G(83.96 - 0.05, G22.lane, mode="one")
    G(w("mañana", 85.4) - 0.3, G22.lane, mode="am")
    G(w("tarde", 87.6) - 0.3, G22.lane, mode="pm")
    P(89.2 - 0.05, U("qaZZy62lGrk"), "UNAS BARRERAS DECIDÍAN QUIÉN ENTRABA", m="in", size=58)
    G(w("dos", 92.4) - 0.6, G22.lane, mode="carpool")
    Vt(94.76 - 0.05, C("traffic", 0, 1.0), "UN CARRIL DE CARPOOL PARA QUITAR TRÁFICO…", size=58)
    P(98.1, F(2777575448), "…AL TÚNEL FORT PITT…", "Túnel Fort Pitt", FC(2777575448), m="in", size=64)
    P(99.85, F(24431431383), "…Y A LOS LIBERTY", "Túneles Liberty", FC(24431431383), m="l", size=64)
    G(101.3 - 0.05, G22.cars, mode="expect")
    Vt(106.88 - 0.05, kb(U("yQ7rpXgdrjc"), "in", "dark"), "ABRIL DE 2005, A LOS 4 MESES DE ABRIR", col=YELLOW, size=60, tex=DARK)
    G(w("150", 110.6) - 0.6, G22.cars, mode="real")
    G(114.76 - 0.05, G22.lane, mode="empty")
    CARD(118.78 - 0.05, [("4.500", 170, WHITE, 0.36, 0.1), ("150", 170, RED_, 0.58, 0.9), ("ACUÉRDATE DE ESTOS DOS NÚMEROS", 48, YELLOW, 0.82, 0.3)])
    P(w("volver", 123.6) - 1.2, U("iNlNrMjdI_Q"), "PORQUE VAN A VOLVER", m="in", g="dark", size=70)
    G(124.76 - 0.05, G22.profile, mode="exit")
    P(w("centro", 129.6) - 0.9, F(1111766675), "EL RÍO DELANTE Y EL CENTRO AL OTRO LADO", "Desde Mount Washington", FC(1111766675), m="r", size=54)
    P(130.88 - 0.05, F(52641415848), "DOS PILARES DE PIEDRA ENNEGRECIDOS", "Pilar del antiguo puente Wabash", FC(52641415848), m="up", size=58)
    P(w("50", 134.6) - 0.5, F(23610656683), "DE UNOS 50 PIES DE ALTO", "Los pilares, desde la orilla", FC(23610656683), m="up", size=66)
    G(137.44 - 0.05, G22.profile, mode="today")
    PL(w("exactamente", 141.4) - 0.6, "1a13019", "Y ES EXACTAMENTE ESO", "El puente Wabash, hacia 1905", col=YELLOW, size=62)

    # ============================== EL FERROCARRIL DE GOULD (143.2 - 259.2)
    add(143.16 - 0.05, *portada("EL FERROCARRIL DE GOULD", kb("l_1a13028.jpg", "in", "archival"), "1901"), tr="flash", td=0.2, tex=ARCH)
    P(w("sostenían", 146.0) - 0.4, "l_1a13019.jpg", "SOSTENÍAN EL PUENTE POR EL QUE ESTE TÚNEL EXISTE", "El puente Wabash, hacia 1905", CAP_LOC, m="r", g="archival", size=48)
    PL(148.66 - 0.05, "1a13032", "A PRINCIPIOS DEL SIGLO XX", "The Point, Pittsburgh", size=58)
    PL(153.32 - 0.05, "1a13030", "LA CAPITAL DE LA CARGA DE ESTADOS UNIDOS", "Barcazas de carbón, Pittsburgh", size=50)
    PL(156.78 - 0.05, "4a10414", "FÁBRICAS DE ACERO Y MINAS…", "Acerías Jones & Laughlin, Pittsburgh", size=56)
    MAP(w("Nueva", 160.2) - 0.6, "wb_us", [(0, -81.0, 40.6, 0.95), (3.6, -81.0, 40.6, 1.02)],
        [dict(type="pin", at="wb_pgh", t0=0.1, label="PITTSBURGH", side="b", box=True, size=44),
         dict(type="pin", at="wb_newyork", t0=0.7, label="NUEVA YORK", side="r", box=True, size=36),
         dict(type="pin", at="wb_chicago", t0=1.1, label="CHICAGO", side="l", box=True, size=36),
         dict(type="pin", at="wb_philadelphia", t0=1.5, label="FILADELFIA", side="b", box=True, size=36)],
        [Badge("MÁS CARGA QUE LAS TRES JUNTAS", 0.3, None)])
    PL(163.56 - 0.05, "1a13036", "EL PENNSYLVANIA RAILROAD", "Union Station, Pittsburgh", size=58)
    PL(w("patios", 169.6) - 1.2, "8c19413", "LAS ORILLAS, LAS VÍAS Y LOS PATIOS", "Patios de carga junto al río, años 40", size=52)
    P(171.14 - 0.05, U("aFi81Qwyahc"), "QUIEN QUERÍA ENTRAR, TENÍA QUE PELEARSE CON ÉL", m="l", size=52)
    PL(174.82 - 0.05, "3b12039", "GEORGE GOULD", "George J. Gould", col=YELLOW, size=66)
    PL(w("Jay", 178.3) - 0.6, "3c04428", "SU PADRE, JAY GOULD", "Jay Gould", size=60)
    MAP(w("fija", 181.7) - 0.6, "wb_us", [(0, -83.0, 40.0, 0.85), (5.2, -85.5, 39.6, 0.8)],
        [dict(type="route", path=["wb_baltimore", "wb_pgh", "wb_toledo", "wb_stlouis"], t0=0.4, draw=2.4, color=YELLOW, width=6),
         dict(type="route", ll=[(-90.20, 38.63), (-94.6, 39.1), (-99.6, 39.3)], t0=2.6, draw=0.9, color=YELLOW, width=6, dash=16),
         dict(type="pin", at="wb_baltimore", t0=0.3, label="BALTIMORE", side="r", box=True, size=34),
         dict(type="pin", at="wb_stlouis", t0=2.2, label="ST. LOUIS", side="b", box=True, size=34),
         dict(type="label", at=(-95.6, 40.6), text="← HASTA EL PACÍFICO", t0=3.2, size=38, box=True)],
        [Badge("DE COSTA A COSTA", 0.3, None)])
    P(186.4 - 0.05, F(14818683705), "LE FALTABA PITTSBURGH…", "Pittsburgh desde Mount Washington", FC(14818683705), m="in", size=66)
    P(w("montaña", 189.6) - 0.7, F(52314607689), "…Y LE SOBRABA UNA MONTAÑA", "Mount Washington sobre el Monongahela", FC(52314607689), m="l", size=64)
    NP(191.36 - 0.05, "ca_1901_gould_stl.jpg", "FEBRERO DE 1901: GOULD LLEGA EN SU TREN ESPECIAL", "The St. Louis Republic, 19 feb. 1901", cy0=0.16, cy1=0.26, size=46)
    P(w("llave", 194.5) - 0.8, U("PxiAc1aElFQ"), "LO QUE PARECÍA LA LLAVE", m="punch", size=66)
    PL(195.34 - 0.05, "3a17810", "ANDREW CARNEGIE", "Andrew Carnegie", col=YELLOW, size=66)
    PL(w("harto", 198.6) - 0.5, "571721c", "HARTO DE LO QUE LE COBRABA EL PENNSYLVANIA", "Acería en el valle del Monongahela", size=48)
    NP(201.0 - 0.05, "ca_1901_carnegie_wabash.jpg", "«EL WABASH CONSTRUIRÁ HASTA LA CIUDAD DEL HUMO»", "The Indianapolis Journal, 26 feb. 1901", cy0=0.14, cy1=0.24, size=46)
    CARD(w("cuarta", 204.6) - 0.6, [("AL MENOS 1/4", 150, YELLOW, 0.44, 0.1), ("DE SU CARGA HACIA EL OESTE, POR LA LÍNEA DE GOULD", 46, WHITE, 0.62, 0.5)])
    Vt(207.14 - 0.05, kb(U("doplSDELX7E"), "in"), "", extra=[Darken(0.4), Counter(0, 21, "{:.0f} DÍAS DESPUÉS", "", 0.0, 0.8, (0.5, 0.46), 130)])
    PL(w("Morgan", 210.4) - 0.6, "3b40359", "CARNEGIE VENDIÓ SU ACERO A J. P. MORGAN", "J. P. Morgan", col=YELLOW, size=54)
    NP(w("US", 212.9) - 0.4, "ca_1901_morgan_billings.jpg", "NACE US STEEL", "The Billings Gazette, 26 feb. 1901", cy0=0.12, cy1=0.22, size=62)
    Vt(w("primera", 214.7) - 0.4, C("money", 1, 0.0), "LA PRIMERA COMPAÑÍA DE 1.000 MILLONES DEL MUNDO", size=54)
    P(217.54 - 0.05, U("4mEyvORkbN0"), "EL NUEVO DUEÑO ANULÓ EL CONTRATO", m="in", size=56,
      extra=[Stamp("ANULADO", 0.5, RED_, (0.5, 0.45), -12, 140)])
    NP(w("Gould", 220.9) - 0.5, "ca_1901_wabash_canton.jpg", "GOULD SIGUIÓ ADELANTE DE TODOS MODOS", "The Stark County Democrat, 1 mar. 1901", cy0=0.2, cy1=0.32, size=50)
    PL(222.92 - 0.05, "4a18556", "LOS LLANOS JUNTO A LOS RÍOS YA ERAN DEL PENNSYLVANIA", "La orilla del Monongahela", size=44)
    MAP(226.7 - 0.05, "wb_pgh", [(0, -80.030, 40.430, 0.85), (5.0, -80.016, 40.433, 1.1)],
        [dict(type="route", ll=[(-80.052, 40.4185), (-80.041, 40.4205), (-80.030, 40.4225), T_S], t0=0.3, draw=1.4, color=YELLOW, width=6, dash=14),
         dict(type="route", ll=[T_S, T_N], t0=1.7, draw=1.0, color=YELLOW, width=8),
         dict(type="route", ll=[T_N, P_S, P_N, TERM], t0=2.7, draw=1.2, color=(255, 150, 60), width=8),
         dict(type="label", at=(-80.043, 40.4255), text="COLINAS DEL OESTE", t0=0.6, size=34, box=True),
         dict(type="label", at=(-80.0235, 40.4268), text="TÚNEL", t0=1.9, size=36, box=True),
         dict(type="label", at=(-80.0125, 40.4395), text="PUENTE", t0=3.0, size=36, box=True),
         dict(type="pin", at="wb_terminal", t0=3.6, label="TERMINAL", side="r", box=True, size=36)],
        [Badge("LA LÍNEA DE GOULD", 0.3, None)])
    PL(w("terminal", 233.6) - 0.5, "4a12732", "UNA TERMINAL NUEVA EN PLENO CENTRO", "Estación Wabash, Pittsburgh", size=54)
    Vt(235.72 - 0.05, C("money", 2, 0.0), "CERCA DE 1 MILLÓN DE DÓLARES POR MILLA", size=62)
    P(240.08 - 0.05, F(25704889190), "SOLO SERVÍA SI LOS TRENES CRUZABAN EL RÍO", "Puentes sobre el Monongahela", FC(25704889190), m="r", size=56)
    P(244.68 - 0.05, U("YfTxKql9vDU"), "ANTES DE SEGUIR, UNA COSA", m="in", size=64)
    Vt(247.64 - 0.05, C("tunnel", 2, 3.0, "dark"), "¿POR QUÉ CERRAR ESTE TÚNEL CASI VACÍO…", size=60, tex=DARK)
    Vt(w("veinte", 251.3) - 0.6, C("money", 3, 0.0), "", extra=[Darken(0.4), Counter(0, 20, "{:.0f} MILLONES", "…HABRÍA COSTADO", 0.0, 0.8, (0.5, 0.44), 140)])
    add(253.92 - 0.05, kb(F(1111801845), "l"), [Darken(0.45), FnOverlay(G2.subscribe), big("VÍAS OLVIDADAS", 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    # ============================== EL DÍA CLAVE: EL PUENTE (259.2 - 362.5)
    add(259.24 - 0.05, *portada("EL DÍA CLAVE", kb(U("luxjmgIl5aQ"), "in"), "1903", "EL PUENTE"), tr="flash", td=0.2, tex=CLEAN)
    PL(261.68 - 0.05, "1s14988_L", "19 DE OCTUBRE DE 1903 · 8:30", "Pittsburgh, hacia 1900", col=YELLOW, size=64)
    G(266.02 - 0.05, G22.profile, mode="halves")
    P(271.2 - 0.05, U("dSRhwPe6v9c"), "CADA MITAD CRECIÓ VIGA A VIGA", m="up", size=62)
    CARD(w("viruela", 275.0) - 0.4, [("VIRUELA", 110, RED_, 0.34, 0.0), ("HUELGAS", 110, WHITE, 0.5, 0.5), ("CRECIDAS", 110, BLUE, 0.66, 1.0)])
    P(278.62 - 0.05, U("WzXvVof2PvI"), "LOS OBREROS BAJABAN DENTRO DE GRANDES CAJONES", m="in", g="dark", size=54)
    G(w("roca", 282.0) - 0.4, G22.caisson)
    PL(287.16 - 0.05, "1a13019", "ESE DÍA IBAN A JUNTARLAS", "El puente Wabash, hacia 1905", size=62)
    G(289.06 - 0.05, G22.crane, mode="lift")
    P(w("tablero", 295.0) - 1.6, U("mKqFj9O9JDY"), "UNA GRÚA A 100 PIES SOBRE EL TABLERO", m="r", size=58)
    P(296.04 - 0.05, U("pKjgpjqw5Qc"), "ESA MAÑANA SUBÍA ACERO DESDE UNA BARCAZA", m="l", size=54)
    Vt(w("80", 298.8) - 0.4, kb(U("uQR1eEZBMYY"), "in"), "", extra=[Darken(0.4), Counter(0, 80, "{:.0f} TONELADAS", "DE ACERO", 0.0, 0.7, (0.5, 0.44), 130)])
    G(300.68 - 0.05, G22.crane, mode="fall", fall_t=0.9)
    NP(306.14 - 0.05, "ca_1903_maysville.jpg", "LA SIRENA PUDO SALVAR A ALGUNOS", "The Evening Bulletin (Maysville), 20 oct. 1903", cy0=0.12, cy1=0.22, size=52)
    NP(310.74 - 0.05, "ca_1903_richmond.jpg", "THOMAS SHELLEY CAYÓ MÁS DE 100 PIES", "The Times Dispatch (Richmond), 20 oct. 1903", cy0=0.13, cy1=0.26, size=52)
    Vt(316.06 - 0.05, kb(F(7173748782), "in"), "", extra=[Darken(0.4), Counter(0, 5, "{:.0f}", "SE SALVARON TIRÁNDOSE AL RÍO", 0.0, 0.6, (0.5, 0.44), 170),
                                                        Caption("El Monongahela en Pittsburgh", FC(7173748782), 0.3)])
    NP(319.38 - 0.05, "ca_1903_indianapolis.jpg", "«DIEZ HOMBRES MUERTOS EN EL ACTO»", "The Indianapolis Journal, 20 oct. 1903", cy0=0.13, cy1=0.2, size=52, col=RED_)
    CARD(w("siete", 322.4) - 0.4, [("10 MUERTOS", 130, RED_, 0.42, 0.1), ("7 ARRIBA · 3 EN LAS BARCAZAS", 58, WHITE, 0.6, 0.6)])
    PL(324.62 - 0.05, "4a09244", "LA ORILLA SE LLENÓ DE CURIOSOS", "Puente de Smithfield Street, Pittsburgh", size=58)
    NP(w("heridos", 328.6) - 1.0, "ca_1903_montgomery.jpg", "ESTORBABAN A LOS QUE SACABAN A LOS HERIDOS", "The Montgomery Advertiser, 20 oct. 1903", cy0=0.12, cy1=0.22, size=46)
    CARD(330.08 - 0.05, [("EL SINDICATO PAGÓ LOS ENTIERROS", 80, WHITE, 0.44, 0.1), ("Y PARÓ LA OBRA", 96, YELLOW, 0.58, 0.6)])
    paper(335.18 - 0.05, "VEREDICTO DEL JURADO", "NOVIEMBRE DE 1903", ["ACCIDENTE.", "SIN CULPABLES."])
    CARD(339.56 - 0.05, [("NOVIEMBRE DE 1903", 64, YELLOW, 0.36, 0.1), ("MUERE OTRO OBRERO", 104, WHITE, 0.5, 0.4),
                          ("HENRY GUESSETT, AL CAER DEL MISMO PUENTE", 50, WHITE, 0.65, 0.9)])
    G(344.76 - 0.05, G22.profile, mode="bridge")
    NP(350.46 - 0.05, "ca_1904_firsttrain_ad.jpg", "«EL PRIMER TREN SALE DE PITTSBURGH EL 2 DE JULIO»", "The Star (Reynoldsville), 29 jun. 1904", cy0=0.14, cy1=0.24, size=44)
    G(w("Louis", 353.6) - 0.2, G22.profile, mode="train")
    PL(w("entrada", 358.3) - 0.9, "1a13028", "GOULD YA TENÍA SU ENTRADA A PITTSBURGH", "Estación Wabash, Pittsburgh", size=52)
    PL(359.62 - 0.05, "1s15277_L", "LE FALTABA LO QUE HABÍA VENIDO A BUSCAR", "Hornos de coque en el valle del Monongahela", size=50)

    # ============================== LA CAÍDA (362.5 - 481.2)
    add(362.5 - 0.05, *portada("LA CAÍDA", kb("l_8c19370.jpg", "in", "archival"), None, "LA CARGA NUNCA LLEGÓ"), tr="flash", td=0.2, tex=ARCH)
    P(366.74 - 0.05, F(50380481371), "US STEEL SIGUIÓ CON LOS FERROCARRILES DE SIEMPRE", "Acerías Irvin, US Steel (postal)", FC(50380481371), m="r", size=48)
    PL(370.32 - 0.05, "1a13019", "«EL TRAMO DE TREN MÁS LARGO DEL PAÍS»", "El puente Wabash, hacia 1905", col=YELLOW, size=56)
    PL(374.82 - 0.05, "4a12732", "Y UNA TERMINAL DE 11 PISOS", "Estación Wabash, Pittsburgh", size=58)
    P(377.72 - 0.05, U("jOU1Ns2I8Zs"), "LO QUE NO TENÍA ERA CASI NADA QUE TRANSPORTAR", m="in", size=50)
    NP(380.48 - 0.05, "ca_1907_wallstreet.jpg", "EL PÁNICO DE 1907", "Daily Kennebec Journal, 25 oct. 1907", cy0=0.2, cy1=0.3, size=66)
    Vt(w("endeudado", 384.4) - 0.6, C("money", 4, 0.0), "GOULD, ENDEUDADO HASTA EL CUELLO", size=62)
    NP(386.12 - 0.05, "ca_1908_receivers_saltlake.jpg", "29 DE MAYO DE 1908: EN QUIEBRA", "The Salt Lake Herald, 30 may. 1908", cy0=0.2, cy1=0.3, size=58, col=YELLOW)
    NP(391.16 - 0.05, "ca_1908_receiver_topeka.jpg", "NI CUATRO AÑOS DESPUÉS DEL PRIMER TREN", "The Topeka State Journal, 1 jun. 1908", cy0=0.18, cy1=0.28, size=50)
    P(394.48 - 0.05, U("CgXwuXIdQic"), "DE MANO EN MANO, CADA VEZ CON MENOS TRENES", m="r", size=52)
    P(398.22 - 0.05, F(52313488831), "HASTA LA MONTAÑA SE PUSO EN CONTRA", "Mount Washington", FC(52313488831), m="up", size=60)
    Vt(400.54 - 0.05, kb("l_359500p.jpg", "in", "archival"), "1925: UN DESLIZAMIENTO DAÑÓ LA BOCA DEL TÚNEL", size=50,
       extra=[Caption("Otro túnel ferroviario de la región", "HAER · " + CAP_LOC, 0.3)], tex=ARCH)
    PL(405.26 - 0.05, "1a13010", "1931: SE ACABAN LOS TRENES DE PASAJEROS", "Estación Wabash, Pittsburgh", size=52)
    PL(409.48 - 0.05, "4a23351", "1946: DOS INCENDIOS EN DOS SEMANAS", "Diamond Bank y terminal Wabash (derecha)", col=RED_, size=56)
    PL(414.8 - 0.05, "1a13035", "…Y SE LLEVARON LAS VÍAS ELEVADAS", "Pittsburgh y el puente de Smithfield Street", size=54)
    P(418.06 - 0.05, "l_58442.jpg", "HOY, DONDE PARABAN LOS TRENES, HAY OFICINAS", "El centro de Pittsburgh desde el aire", HS, m="in", size=50)
    P(423.18 - 0.05, "l_1a13019.jpg", "SOLO QUEDÓ EL PUENTE, SIN NADA QUE LO CRUZARA", "El puente Wabash, hacia 1905", CAP_LOC, m="l", g="archival", size=50)
    G(425.74 - 0.05, G22.profile, mode="gone")
    P(430.82 - 0.05, U("Fev7s7NQM3o"), "TAMPOCO ESO SALIÓ GRATIS", m="in", size=66)
    CARD(432.68 - 0.05, [("AGOSTO DE 1948", 70, YELLOW, 0.36, 0.1), ("FRANK KOSAR, 58 AÑOS", 92, WHITE, 0.51, 0.5),
                         ("MURIÓ AL CAER DURANTE LOS TRABAJOS", 48, WHITE, 0.66, 1.0)])
    P(438.68 - 0.05, U("qBFXbwtCLqY"), "SE COBRÓ VIDAS AL LEVANTARLO… Y AL QUITARLO", m="up", g="dark", size=54)
    P(442.64 - 0.05, F(52481735257), "PARTE DE SU ACERO SE FUNDIÓ PARA OTRO PUENTE", "Altos hornos junto al Monongahela (postal)", FC(52481735257), m="r", g="archival", size=50)
    MAP(446.34 - 0.05, "wb_pa", [(0, -79.97, 40.40, 2.2), (2.8, -79.95, 40.39, 2.5)],
        [dict(type="pin", at="wb_pgh", t0=0.1, label="CENTRO DE PITTSBURGH", side="l", box=True, size=34),
         dict(type="pin", at="wb_dravosburg", t0=0.7, label="DRAVOSBURG", side="r", box=True, size=38)],
        [Badge("UNAS MILLAS RÍO ARRIBA", 0.3, None)])
    P(449.18 - 0.05, F(429204793), "ESE SIGUE EN PIE", "Puente W. D. Mansfield, Dravosburg", FC(429204793), m="in", size=70)
    P(w("todavía", 452.6) - 1.2, F(429204771), "EL PUENTE DE GOULD TODAVÍA CRUZA EL MONONGAHELA", "Puente W. D. Mansfield, Dravosburg", FC(429204771), m="l", size=48)
    P(455.0 - 0.05, F(23610651333), "LOS PILARES SE QUEDARON EN EL AGUA", "Pilar del antiguo puente Wabash", FC(23610651333), m="up", size=60)
    P(458.86 - 0.05, F(24129402772), "SACARLOS COSTABA DINERO Y NO ESTORBABAN A NADIE", "Pilar del antiguo puente Wabash", FC(24129402772), m="in", size=48)
    q1(462.7 - 0.05, kb(F(52641415848), "out", "dark"))
    G(467.12 - 0.05, G22.profile, mode="gone", t0=-0.6)
    P(470.94 - 0.05, F(2060141943), "UN AGUJERO EN UNA MONTAÑA NO SE PUEDE DESMONTAR", "Wabash Tunnel", FC(2060141943), cam=WB_CAM, size=48)
    G(473.78 - 0.05, G22.ladder, gone_t=1.2)

    # ============================== TRES INTENTOS (481.2 - 638.4)
    add(481.16 - 0.05, *portada("TRES INTENTOS", kb(U("iNlNrMjdI_Q"), "in", "dark"), None, "MEDIA MILLA DE TÚNEL SIN USAR"), tr="flash", td=0.2, tex=DARK)
    G(485.7 - 0.05, G22.attempts, n=3, hl_on=False, misses=False)
    P(489.38 - 0.05, U("GJao3ZTX9gU"), "EL ÚLTIMO LO ATÓ AL GOBIERNO FEDERAL 22 AÑOS", m="in", size=52)
    PL(493.54 - 0.05, "8c19399", "LA PRIMERA VEZ, AÚN PASABAN TRENES DE CARGA", "Trenes de carga en Pittsburgh, años 40", size=50)
    GT(499.54 - 0.05, G22.attempts, "EN PLENA GRAN DEPRESIÓN", n=1, miss_t=None)
    Vt(503.04 - 0.05, C("money", 0, 2.0), "", extra=[Darken(0.4), Counter(0, 3, "{:.0f} MILLONES", "EL CONDADO COMPRÓ EL TÚNEL", 0.0, 0.6, (0.5, 0.44), 140)])
    P(506.44 - 0.05, F(51659330228), "CONVERTIRLO EN CARRETERA PARA ALIVIAR LOS LIBERTY", "Túneles Liberty (postal)", FC(51659330228), m="in", size=48)
    P(511.1 - 0.05, F(51677074189), "QUE YA SE CONGESTIONABAN", "Desde los túneles Liberty (postal)", FC(51677074189), m="r", size=60)
    Vt(512.86 - 0.05, C("traffic", 0, 4.0), "RECUERDA ESE MOTIVO", col=YELLOW, size=76)
    Vt(514.66 - 0.05, V("mk_1439", None, 0.0), "UN ESTUDIO DE 5.000 DÓLARES DIO CON EL PROBLEMA", size=52)
    G(518.6 - 0.05, G22.fans)
    P(w("ventiladores", 523.0) - 0.5, U("cI-2N2bV6Lo"), "VENTILADORES Y ELECTRICIDAD, TODO EL DÍA…", m="punch", size=54)
    P(w("pague", 525.4) - 0.5, U("uKtiicv5R38"), "…Y ALGUIEN QUE PAGUE, PARA SIEMPRE", m="in", size=58)
    P(527.02 - 0.05, U("5d8S0VTGvDo"), "EL CONDADO NO TENÍA ESE DINERO", m="in", size=58,
      extra=[Stamp("ARCHIVADO", 0.9, RED_, (0.5, 0.45), -10, 130)])
    G(530.42 - 0.05, G22.attempts, n=1, miss_t=0.1)
    G(531.7 - 0.05, G22.attempts, n=2, miss_t=None)
    P(533.44 - 0.05, F(24657648319), "LA PORT AUTHORITY…", "Autobús de la Port Authority", FC(24657648319), m="r", size=62)
    P(536.78 - 0.05, F(54948567560), "…GASTÓ 6 MILLONES EN PREPARARLO PARA EL SKYBUS", "El Skybus, años 60", SDASM, m="in", size=48)
    P(540.3 - 0.05, F(54948523409), "UN TREN SIN CONDUCTOR, SOBRE LLANTAS DE CAUCHO", "El Skybus, años 60", SDASM, m="l", size=50)
    P(543.12 - 0.05, F(54155198102), "EL TÚNEL IBA A SER SU PUERTA AL CENTRO", "Vagón del Skybus conservado", FC(54155198102), m="r", size=54)
    P(547.38 - 0.05, U("Dz_WKOrSnwE"), "AÑOS DE PELEA: POLÍTICOS, VECINOS Y TRIBUNALES", m="in", size=52)
    P(552.2 - 0.05, F(4490940199), "LA REGIÓN ELIGIÓ UN TREN LIGERO", "Tren ligero de la Port Authority, 1988", FC(4490940199), m="in", size=60)
    P(555.54 - 0.05, F(54948567570), "EL GOBIERNO FEDERAL DEJÓ DE APOYARLO", "El Skybus, años 60", SDASM, m="in", col=YELLOW, size=56)
    CARD(558.36 - 0.05, [("«SKYBUS»", 150, YELLOW, 0.4, 0.1), ("APODO DE TODO PROYECTO QUE MUERE A FUERZA DE DISCUTIRLO", 46, WHITE, 0.6, 0.7)])
    G(563.26 - 0.05, G22.attempts, n=2, miss_t=0.1)
    P(565.5 - 0.05, U("x9YN41slnAA"), "DESDE 1978, UN DEPÓSITO", m="r", g="dark", size=66)
    G(569.18 - 0.05, G22.buses, mode="rows")
    P(573.6 - 0.05, U("FtjVUXQmRIE"), "A OSCURAS, BAJO LA MONTAÑA", m="l", g="dark", size=62)
    G(576.72 - 0.05, G22.buses, mode="vandals")
    P(582.54 - 0.05, U("PJJQfVpxTMM"), "ERA LO ÚNICO QUE ENTRABA ALLÍ", m="in", size=62)
    P(584.72 - 0.05, U("5hDqIeWJsOc"), "87 AUTOBUSES QUE NO IBAN A NINGÚN LADO…", m="in", g="dark", size=58)
    P(587.58 - 0.05, U("x9YN41slnAA"), "…DENTRO DE UN TÚNEL QUE TAMPOCO", m="out", g="dark", size=60)
    G(589.04 - 0.05, G22.attempts, n=3, miss_t=None)
    P(592.74 - 0.05, F(48737574786), "SE AVECINABA UN CIERRE LARGO DEL FORT PITT", "Túnel Fort Pitt", FC(48737574786), m="in", size=54)
    Vt(596.48 - 0.05, V("mk_1439", None, 6.0), "EL ESTADO VOLVIÓ A ESTUDIAR EL WABASH", size=58)
    P(599.72 - 0.05, F(23610656683), "LA PIEZA QUE LO HABRÍA ARREGLADO TODO", "Los pilares del antiguo puente", FC(23610656683), m="punch", size=56)
    G(602.96 - 0.05, G22.profile, mode="new")
    Vt(608.38 - 0.05, C("money", 1, 2.0), "", extra=[Darken(0.4), Counter(0, 25, "{:.0f} MILLONES", "Y NADIE LOS PUSO", 0.0, 0.8, (0.5, 0.44), 140)])
    G(611.92 - 0.05, G22.attempts, n=3, miss_t=0.1)
    P(613.5 - 0.05, U("gmy25xvSkq8"), "SIN PUENTE, UN CAMINO A NINGUNA PARTE", m="in", size=60)
    P(616.52 - 0.05, U("g7kDjtik3TE"), "LO ARREGLARON POR DENTRO", m="in", size=66)
    MAP(618.9 - 0.05, "wb_pgh", [(0, -80.013, 40.4305, 1.3), (3.0, -80.013, 40.4305, 1.4)],
        [dict(type="route", ll=[T_S, T_N], t0=0.0, draw=0.4, color=YELLOW, width=8),
         dict(type="pin", at="wb_tunnel_s", t0=0.5, label="RAMPA SUR", side="l", box=True, size=36),
         dict(type="pin", at="wb_tunnel_n", t0=1.0, label="RAMPA NORTE · WEST CARSON ST.", side="r", box=True, size=34)], [], tr=None)
    G(621.9 - 0.05, G22.bills, mode="open")
    Vt(625.0 - 0.05, V("mk_44650", None, 3.0), "DICIEMBRE DE 2004, SIN INAUGURACIÓN", size=60)
    P(628.4 - 0.05, F(2214293781), "PARA QUITARLES TRÁFICO A LOS LIBERTY…", "Entrada a los túneles Liberty", FC(2214293781), m="in", size=56)
    P(w("Fort", 632.2) - 0.5, F(34981262785), "…Y AL FORT PITT", "Túnel Fort Pitt", FC(34981262785), m="r", size=64)
    CARD(633.3 - 0.05, [("1931 = 2004", 150, YELLOW, 0.44, 0.1), ("CASI EL MISMO MOTIVO", 58, WHITE, 0.62, 0.5)])
    Vt(635.86 - 0.05, C("traffic", 2, 0.0), "", extra=[Darken(0.4), Counter(0, 73, "{:.0f} AÑOS", "DESPUÉS", 0.0, 0.8, (0.5, 0.44), 150)])

    # ============================== LA DEUDA (638.4 - 776.1)
    add(638.42 - 0.05, *portada("LA DEUDA", C("tunnel", 0, 8.0, "dark"), None, "UN CARRIL QUE NO SE IBA A LLENAR"), tr="flash", td=0.2, tex=DARK)
    Vt(642.32 - 0.05, V("mk_3676", None, 0.0), "LO NORMAL: APAGAR LAS LUCES Y OLVIDARSE", size=58)
    P(644.84 - 0.05, U("MJSFNZ8BAXw"), "CADA CUENTA DABA UN NÚMERO ABSURDO", m="r", size=60)
    CARD(648.9 - 0.05, [("CERRARLO", 110, RED_, 0.36, 0.1), ("COSTABA MÁS QUE", 60, WHITE, 0.51, 0.5), ("TENERLO ABIERTO", 110, GREEN_, 0.66, 0.9)])
    Vt(651.64 - 0.05, C("money", 3, 0.0), "EL DINERO PARA ABRIRLO VINO DEL GOBIERNO FEDERAL", size=54)
    P(655.3 - 0.05, U("wR11KBaB86U"), "COMO LA RENTA DE UN APARTAMENTO", m="up", size=62)
    G(w("contrato", 658.3) - 0.6, G22.lease, mode="contract")
    Vt(662.8 - 0.05, C("tunnel", 6, 0.0), "CON UNA OBRA PASA IGUAL", size=66)
    G(664.34 - 0.05, G22.lease, mode="early", num=False)
    P(669.14 - 0.05, U("OQMZwNd3ThU"), "SI EL GOBIERNO PAGA UNA OBRA, QUIERE VERLA FUNCIONAR", m="in", size=50)
    G(673.96 - 0.05, G22.lease, mode="early")
    Vt(677.48 - 0.05, C("money", 4, 0.0), "", extra=[Darken(0.4), Counter(0, 20, "{:.0f} MILLONES", "POR CERRARLO EN 2007", 0.0, 0.8, (0.5, 0.44), 140)])
    G(681.44 - 0.05, G22.lease, mode="open")
    Vt(684.96 - 0.05, kb(U("8QsDJ5dPa28"), "in"), "CON TAN POCOS CARROS…", size=64)
    G(w("viaje", 688.6) - 0.6, G22.lease, mode="trip")
    G(692.08 - 0.05, G22.lease, mode="open", t0=-1.8)
    q2(696.7 - 0.05, C("money", 5, 0.0, "dark"))
    P(702.14 - 0.05, U("Ebj87ehFNNU"), "IRSE DEL APARTAMENTO A MITAD DE CONTRATO", m="in", size=56)
    Vt(705.64 - 0.05, V("mk_18303", None, 0.0), "LA MULTA: 20 MILLONES", col=RED_, size=80)
    G(707.76 - 0.05, G22.lease, mode="shrink")
    Vt(714.6 - 0.05, C("commute", 0, 0.0), "ESOS CLIENTES TARDARON AÑOS EN LLEGAR", size=60)
    G(717.18 - 0.05, G22.cars, mode="growth")
    P(722.24 - 0.05, U("D3sMOUcFCSM"), "«MUCHAS VECES LO TENÍAS PARA TI SOLO»", m="in", size=58)
    P(726.06 - 0.05, U("lVQUrFOfT_Y"), "2013: OBRAS EN WEST CARSON STREET", m="in", size=60)
    G(728.88 - 0.05, G22.lane, mode="any")
    add(733.16 - 0.05, cus(G22.lane, mode="carpool"), [Stamp("2017: FIN DEL CARPOOL", 0.9, RED_, (0.5, 0.82), -6, 80)], tex=GFX)
    G(737.36 - 0.05, G22.cars, mode="growth", t0=-1.5)
    P(740.68 - 0.05, U("PN-m8hQi4fI"), "ALGO PARECIDO A UNA CLIENTELA", m="in", size=64)
    MAP(744.1 - 0.05, "wb_pgh", [(0, -80.010, 40.428, 1.0), (5.0, -80.012, 40.432, 1.15)],
        [dict(type="route", ll=[(-80.032, 40.413), (-80.022, 40.4205), T_S, T_N, (-80.003, 40.4395)], t0=0.6, draw=2.4, color=YELLOW, width=7),
         dict(type="label", at=(-80.030, 40.4155), text="BARRIOS DEL SUR", t0=0.2, size=40, box=True),
         dict(type="label", at=(-80.0005, 40.4428), text="CENTRO", t0=2.6, size=40, box=True)],
        [Badge("UN ATAJO POR DEBAJO DE LA MONTAÑA", 0.3, None)])
    G(749.24 - 0.05, G22.cars, mode="ten")
    P(752.94 - 0.05, F(48737052443), "", "Puente y túnel Fort Pitt", FC(48737052443), m="in",
      extra=[Darken(0.35), Counter(0, 80, "{:.0f} MIL", "CARROS AL DÍA POR EL FORT PITT", 0.0, 0.8, (0.5, 0.44), 150)])
    G(756.34 - 0.05, G22.cars, mode="fifty")
    P(761.36 - 0.05, F(8164239630), "SQUIRREL HILL: MÁS DE 100 MIL AL DÍA", "Túnel Squirrel Hill", FC(8164239630), m="in", size=58)
    G(765.4 - 0.05, G22.cars, mode="compare")
    Vt(769.86 - 0.05, V("mk_44650", None, 8.0), "PARA LOS DE CADA MAÑANA, ERA OTRA COSA", size=58)
    P(772.82 - 0.05, U("3WwpGlGnfjA"), "UN ATAJO GANADO A FUERZA DE ESPERAR", m="in", size=58)

    # ============================== EL CIERRE (776.1 - 976.9)
    add(776.14 - 0.05, *portada("EL CIERRE", C("tunnel", 0, 7.0, "dark"), None, "EL ATAJO SE HACÍA VIEJO"), tr="flash", td=0.2, tex=DARK)
    P(778.3 - 0.05, U("sYK-jN0sKBY"), "LA ROCA Y EL CONCRETO SALÍAN BIEN", m="in", size=60,
      extra=[Stamp("APROBADO", 0.8, GREEN_, (0.5, 0.42), -8, 110)])
    P(781.5 - 0.05, U("kXC6XhVL1e4"), "LO QUE REPROBABA: TODO LO QUE SE CONECTA", m="in", size=54)
    P(783.78 - 0.05, U("RjPG-_LVmiQ"), "LA ILUMINACIÓN", m="punch", size=80)
    P(784.8, U("laVPLiAi-oU"), "LA VENTILACIÓN", m="punch", size=80)
    P(785.75, U("a8p2n9KZRxI"), "LA ELECTRICIDAD", m="punch", size=80)
    Vt(786.92 - 0.05, V("mk_3676", None, 4.0), "AL FINAL DE SU VIDA ÚTIL", col=RED_, size=72)
    Vt(788.76 - 0.05, C("docs", 0, 3.0), "UNA COMPARACIÓN, CON CALMA", size=64)
    G(791.72 - 0.05, G22.bills, mode="open")
    G(796.4 - 0.05, G22.bills, mode="fix")
    P(799.4 - 0.05, F(14043209879), "2025: SU AÑO MÁS ÚTIL EN MUCHO TIEMPO", "Autobús articulado en Pittsburgh", FC(14043209879), m="l", size=56)
    MAP(804.34 - 0.05, "wb_pgh", [(0, -80.008, 40.4295, 1.25), (4.6, -80.007, 40.4290, 1.4)],
        [dict(type="route", ll=[T_S, T_N], t0=0.0, draw=0.5, color=YELLOW, width=7),
         dict(type="route", path=["wb_mtwash_s", "wb_mtwash_n"], t0=0.6, draw=1.2, color=(90, 190, 255), width=8),
         dict(type="pin", at="wb_tunnel_s", t0=0.3, label="WABASH", side="l", box=True, size=34),
         dict(type="pin", at="wb_mtwash_n", t0=1.6, label="TÚNEL DEL TREN LIGERO", side="r", box=True, size=34)],
        [Badge("LA MISMA MONTAÑA, OTRO TÚNEL", 0.3, None)])
    P(809.04 - 0.05, F(4490940199), "CERRÓ EN FEBRERO PARA CAMBIAR LAS VÍAS", "Tren ligero de la Port Authority, 1988", FC(4490940199), m="r", size=54)
    CARD(811.38 - 0.05, [("DE FEBRERO A OCTUBRE…", 90, WHITE, 0.42, 0.1), ("…HASTA NAVIDAD", 110, RED_, 0.58, 1.6)])
    MAP(815.48 - 0.05, "wb_pgh", [(0, -80.010, 40.429, 1.05), (3.8, -80.010, 40.430, 1.15)],
        [dict(type="route", ll=[(-80.003, 40.4395), T_N, T_S, (-80.022, 40.4205), (-80.032, 40.413)], t0=0.3, draw=2.2, color=(90, 190, 255), width=7),
         dict(type="label", at=(-80.0005, 40.4428), text="CENTRO", t0=0.1, size=40, box=True),
         dict(type="label", at=(-80.030, 40.4155), text="HACIA EL SUR", t0=2.2, size=40, box=True)],
        [Badge("AUTOBUSES POR EL WABASH", 0.3, None)])
    P(819.3 - 0.05, F(24932367281), "POR FIN, TRANSPORTE PÚBLICO DENTRO", "Autobús de Pittsburgh", FC(24932367281), m="in", size=58)
    P(821.88 - 0.05, U("x9YN41slnAA"), "EL CARRIL QUE EN 2005 CASI NADIE USABA…", m="in", g="dark", size=56)
    P(824.7 - 0.05, F(14206724956), "…AHORA LLEVABA AUTOBUSES LLENOS", "Autobús de Pittsburgh", FC(14206724956), m="r", size=58)
    P(828.02 - 0.05, F(24559543760), "JUSTO LO QUE LA AGENCIA SIEMPRE QUISO", "Autobús de Pittsburgh", FC(24559543760), m="in", size=58)
    CARD(833.56 - 0.05, [("PORT AUTHORITY", 80, GREY_, 0.4, 0.1), ("AHORA: PITTSBURGH REGIONAL TRANSIT", 76, YELLOW, 0.56, 0.7)])
    paper(837.2 - 0.05, "PITTSBURGH REGIONAL TRANSIT", "OCTUBRE DE 2025", ["CERRARÁ EL WABASH", "EN MAYO DE 2026", "SI NADIE SE HACE CARGO"])
    P(843.76 - 0.05, U("UP-OPmjzeP0"), "SI NINGUNA ENTIDAD PÚBLICA SE HACÍA CARGO", m="out", size=54)
    G(846.98 - 0.05, G22.bills, mode="fix", t0=-1.0)
    Vt(850.28 - 0.05, C("traffic", 3, 0.0), "NO PENSABA GASTARLOS EN UN CARRIL PARA CARROS", size=54)
    Vt(854.52 - 0.05, kb(U("doplSDELX7E"), "r"), "", extra=[Darken(0.4), Counter(0, 10, "{:.0f} MESES", "OFRECIÉNDOLO", 0.0, 0.7, (0.5, 0.44), 140)])
    CARD(858.06 - 0.05, [("A LA CIUDAD", 80, WHITE, 0.36, 0.1), ("AL CONDADO", 80, WHITE, 0.5, 0.4), ("A CUALQUIERA", 80, YELLOW, 0.64, 0.8)])
    P(860.7 - 0.05, U("rvVhr2LngP4"), "NADIE LEVANTÓ LA MANO", m="in", size=74)
    P(862.24 - 0.05, U("jJnZg7vBfMs"), "38 MILLONES DE REPARACIONES: UN REGALO IMPOSIBLE", m="in", size=50)
    P(867.82 - 0.05, U("WKAC7w5Iv7M"), "EL PLAZO DE MAYO SE FUE ESTIRANDO", m="r", size=60)
    G(872.18 - 0.05, G22.attempts, n=4, show_last=True, miss_t=1.6)
    G(876.44 - 0.05, G22.bills, mode="all")
    P(882.02 - 0.05, U("4mEyvORkbN0"), "EL GOBIERNO FEDERAL APROBÓ EL CIERRE", m="in", size=56,
      extra=[Stamp("APROBADO", 0.8, GREEN_, (0.5, 0.45), -10, 130)])
    G(885.22 - 0.05, G22.lease, mode="shrink")
    Vt(891.54 - 0.05, C("money", 0, 4.0), "Y DEJÓ QUE LA AGENCIA SE LOS QUEDARA PARA OTRA OBRA", size=52)
    CARD(895.42 - 0.05, [("KATHARINE KELLEMAN", 92, WHITE, 0.44, 0.1), ("DIRECTORA DE PITTSBURGH REGIONAL TRANSIT", 44, YELLOW, 0.6, 0.5)])
    CARD(900.06 - 0.05, [("«SERVÍA SOBRE TODO A CARROS PARTICULARES,", 60, WHITE, 0.42, 0.1), ("NO AL TRANSPORTE PÚBLICO»", 72, YELLOW, 0.55, 0.7),
                         ("EN PALABRAS DE LA DIRECTORA, RESUMIDAS", 34, GREY_, 0.7, 1.0)])
    P(904.24 - 0.05, F(14227564672), "LOS AUTOBUSES ACABABAN DE PASAR POR ÉL", "Autobús de Pittsburgh", FC(14227564672), m="r", size=56)
    P(908.3 - 0.05, U("YZoJgfQnt-I"), "UN DESVÍO, NO UN SERVICIO FIJO", m="in", size=62)
    GT(911.38 - 0.05, G22.lane, "PARA LA AGENCIA, NO ERA SU TRABAJO", mode="one", y=0.86, size=58)
    paper(916.4 - 0.05, "PITTSBURGH REGIONAL TRANSIT", "23 DE OCTUBRE DE 2026", ["LA JUNTA DIRECTIVA", "VOTA EL CIERRE", "DEL WABASH TUNNEL"])
    G(920.58 - 0.05, G22.cars, mode="compare", t0=-1.2)
    Vt(924.74 - 0.05, C("night", 2, 0.0), "EL CIERRE APENAS SE IBA A NOTAR EN EL TRÁFICO", size=54)
    Vt(927.84 - 0.05, C("commute", 1, 0.0), "LOS DE CADA MAÑANA SÍ LO IBAN A NOTAR", size=58)
    P(930.94 - 0.05, U("5_6rfHnT_Z8"), "UNOS MINUTOS MÁS, TODOS LOS DÍAS", m="r", size=60)
    Vt(934.06 - 0.05, C("night", 0, 2.0), "LUNES 30 DE NOVIEMBRE DE 2026 · 23:00", col=YELLOW, size=60, tex=DARK)
    P(937.32 - 0.05, U("PN-m8hQi4fI"), "PASÓ EL ÚLTIMO CARRO", m="out", g="dark", size=72)
    P(938.88 - 0.05, U("WKAC7w5Iv7M"), "A LA MAÑANA SIGUIENTE: BARRERAS EN LAS DOS BOCAS", m="l", size=52)
    P(942.02 - 0.05, U("3Nxy3XozglM"), "NADIE ORGANIZÓ UNA DESPEDIDA", m="in", size=64)
    CARD(945.32 - 0.05, [("2004: SIN INAUGURACIÓN", 84, WHITE, 0.42, 0.1), ("2026: SIN DESPEDIDA", 84, YELLOW, 0.58, 0.7)])
    Vt(948.02 - 0.05, V("mk_49817", None, 0.0), "EL ESTACIONAMIENTO DE AL LADO SIGUE ABIERTO", size=56)
    P(952.06 - 0.05, F(2060141943), "LO QUE YA NO PUEDES ES CRUZARLO", "Wabash Tunnel", FC(2060141943), cam=WB_CAM, size=58)
    q3(954.88 - 0.05, C("night", 1, 0.0, "dark"))
    CARD(959.86 - 0.05, [("EL NÚMERO DE CARROS", 90, WHITE, 0.44, 0.1), ("NUNCA DECIDIÓ NADA", 90, YELLOW, 0.58, 0.5)])
    CARD(962.46 - 0.05, [("CON 150, NO LO CERRARON", 84, WHITE, 0.42, 0.1), ("CON 1.500, NO LO SALVARON", 84, RED_, 0.58, 1.6)])
    GT(966.38 - 0.05, G22.lease, "LO QUE MANDABA ERA LA DEUDA", mode="shrink", y=0.93, size=52, col=YELLOW)
    G(w("mesa", 971.9) - 0.5, G22.bills, mode="all", t0=-0.6)

    # ============================== CONCLUSIÓN (976.9 - 1052.6)
    CARD(976.88 - 0.05, [("SI LO PONES TODO EN FILA…", 70, GREY_, 0.42, 0.1), ("UNA LISTA DE PIEZAS QUE FALTARON", 92, YELLOW, 0.57, 0.9)])
    PL(980.92 - 0.05, "3a17810", "UN CLIENTE QUE SE FUE A LOS 21 DÍAS", "Andrew Carnegie", size=56)
    PL(983.46 - 0.05, "1a13019", "UN PUENTE QUE DURÓ 44 AÑOS", "El puente Wabash, hacia 1905", size=58)
    P(985.82 - 0.05, U("E-bQQNMbI6k"), "UNOS VENTILADORES QUE NADIE PUDO PAGAR", m="punch", size=56)
    P(988.34 - 0.05, F(54948523404), "UN TREN QUE NUNCA ENTRÓ", "El Skybus, años 60", SDASM, m="in", size=64)
    G(989.88 - 0.05, G22.profile, mode="new", t0=-2.0)
    G(992.5 - 0.05, G22.cars, mode="real", t0=-0.4)
    G(995.44 - 0.05, G22.pieces, times=(-1, -1, -1, -1, -1, -1, 0.2), t0=0.0)
    PL(998.32 - 0.05, "58468", "HOY, EL TÚNEL SIGUE BAJO MOUNT WASHINGTON", "Pittsburgh desde el aire · Carol M. Highsmith", size=50)
    G(1001.2 - 0.05, G22.profile, mode="today", t0=-1.2)
    Vt(1004.8 - 0.05, C("traffic", 0, 6.0), "SUS 1.500 CARROS BUSCAN OTRO CAMINO", size=60)
    P(1007.9 - 0.05, F(2501621615), "POR LOS LIBERTY…", "Saliendo de los túneles Liberty", FC(2501621615), m="in", size=68)
    P(w("Fort", 1009.9) - 0.4, F(757136069), "…O EL FORT PITT", "Túnel Fort Pitt", FC(757136069), m="in", size=68)
    P(1011.04 - 0.05, F(53436751374), "JUSTO LOS QUE EL WABASH TENÍA QUE ALIVIAR", "Túnel y puente Fort Pitt (postal)", FC(53436751374), m="r", size=50)
    P(1013.76 - 0.05, F(52641415848), "Y EN EL RÍO, SIGUEN LOS DOS PILARES", "Pilar del antiguo puente Wabash", FC(52641415848), m="out", size=56)
    P(1016.34 - 0.05, F(23610656683), "2023: ALGUIEN LOS COMPRÓ DE CONTADO", "Los pilares del antiguo puente", FC(23610656683), m="in", col=YELLOW, size=60)
    P(1019.06 - 0.05, U("GJao3ZTX9gU"), "A TRAVÉS DE UN INTERMEDIARIO", m="in", size=64)
    P(1020.84 - 0.05, F(23610651333), "¿QUIÉN? ¿Y PARA QUÉ?", "Pilar del antiguo puente Wabash", FC(23610651333), m="up", size=80)
    P(1024.52 - 0.05, F(1111801845), "UN CAMINO NO MUERE CUANDO LO CIERRAN…", "Pittsburgh desde Mount Washington", FC(1111801845), m="l", size=60)
    P(1028.12 - 0.05, F(21676296760), "…SINO CUANDO NADIE RECUERDA POR QUÉ SE HIZO", "Pittsburgh de noche", FC(21676296760), m="r", size=54)
    PL(1030.78 - 0.05, "4a23351", "CON EL WABASH, LA REGLA FALLA", "Diamond Bank y terminal Wabash (derecha)", col=YELLOW, size=60)
    Vt(1035.18 - 0.05, C("money", 1, 5.0), "NO LO MANTUVO VIVO LA GENTE…", size=64)
    CARD(1036.58 - 0.05, [("…LO MANTUVO VIVO", 90, WHITE, 0.44, 0.1), ("UNA DEUDA", 130, YELLOW, 0.6, 0.4)])
    Vt(1038.84 - 0.05, V("mk_2026", None, 0.5), "Y CUANDO SE PAGÓ, SE APAGARON LAS LUCES", size=58, tex=DARK,
       extra=[FnOverlay(_lights_off, t0=1040.46 - 1038.79), Caption(ILU, None, 0.3)])
    add(1042.1 - 0.05, C("pghnight", 0, 0.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿EN TU CIUDAD HAY UN TÚNEL O UN PUENTE",
                                                                                   line2="QUE YA NADIE USA… NI RECUERDA POR QUÉ SE HIZO?",
                                                                                   cta="CUÉNTAMELO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _declutter(_notes(S))

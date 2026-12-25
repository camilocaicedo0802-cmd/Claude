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

"""The edit: every shot of the Highway 87 video, synced to the voice-over (times in seconds)."""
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
import gfx3 as G3
import gfx9 as G9
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1038.706939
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
# ------------------------------------------------------------------ Highway 87 specifics
import json

F = lambda i: f"f_{i}.jpg"
U = lambda i: f"u_{i}.jpg"
N = lambda i: f"n_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
GREEN_ = (90, 200, 120)
ORANGE = (236, 128, 40)
CAP_LOC = "Library of Congress"
ILU = "Imagen ilustrativa"
HS = "Carol M. Highsmith · " + CAP_LOC
NASA = "NASA · dominio público"
FEMA = "FEMA · dominio público"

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
with open(os.path.join(ROOT, "assets", "map", "h8", "lines.json")) as _f:
    _LN = json.load(_f)
with open(os.path.join(ROOT, "assets", "map", "h8", "closed.json")) as _f:
    CLOSED = [tuple(p) for p in json.load(_f)]          # east -> west, the 20 closed miles
with open(os.path.join(ROOT, "assets", "map", "h8", "tracks.json")) as _f:
    _TR = json.load(_f)
_E = [tuple(p) for p in _LN["sh87_east"]]               # Port Arthur -> Sabine Pass -> end of the open road at Sea Rim
_SPI = min(range(len(_E)), key=lambda i: (_E[i][0] + 93.895) ** 2 + (_E[i][1] - 29.734) ** 2)
E_NORTH = _E[:_SPI + 1]                                  # Port Arthur -> Sabine Pass
E_BEACH = _E[_SPI:]                                      # Sabine Pass -> Sea Rim (still open)
WEST = [tuple(p) for p in _LN["sh87_west"]]              # High Island -> Bolivar (open)
_124 = [tuple(p) for p in _LN["State Hwy 124"] if p[1] < 29.83]
DETOUR = [p for p in E_NORTH[::-1] if p[1] < 29.886] + [(-93.97, 29.880), (-94.05, 29.872), (-94.16, 29.855), (-94.27, 29.836),
                                                         (-94.384, 29.823)] + _124
OLD_LNG = [(-93.955, 29.800), (-93.938, 29.772), (-93.925, 29.750)]   # schematic: the old line by the channel


def trk(name, lon0=-101.0, lon1=-86.0, lat0=21.0, lat1=34.0, upto=None):
    pts = [(p["lon"], p["lat"]) for p in _TR[name] if lon0 <= p["lon"] <= lon1 and lat0 <= p["lat"] <= lat1]
    return pts[:upto] if upto else pts


def R(ll, t0=0.3, draw=1.4, color=YELLOW, width=7, dash=None, t1=None):
    d = dict(type="route", ll=ll, t0=t0, draw=draw, color=color, width=width)
    if dash:
        d["dash"] = dash
    if t1 is not None:
        d["t1"] = t1
    return d


def PIN(at, label, t0=0.5, side="r", size=36, color=YELLOW, t1=None):
    d = dict(type="pin", at=at, t0=t0, label=label, side=side, box=True, size=size, color=color)
    if t1 is not None:
        d["t1"] = t1
    return d


def LAB(at, text, t0=0.5, size=36, color=WHITE, dx=0, dy=0):
    return dict(type="label", at=at, text=text, t0=t0, size=size, box=True, color=color, dx=dx, dy=dy)


def HUR(name, label, t0=0.3, draw=3.0, size=54, **kw):
    return dict(type="hurricane", path=trk(name, **kw), t0=t0, draw=draw, label=label, size=size)


REFUGE = [(-94.075, 29.668), (-94.16, 29.640), (-94.26, 29.600), (-94.35, 29.565), (-94.385, 29.556), (-94.39, 29.615),
          (-94.33, 29.660), (-94.22, 29.705), (-94.12, 29.735), (-94.07, 29.730)]
OPEN_C = (200, 200, 200)

POOL = {
    "waves": ["mk_1930", "mk_1931", "mk_51481", "mk_5016", "mk_4379", "u_Ai2bjxxR-PI", "u_q5WQjCCGWMQ"],
    "storm": ["mk_2066", "mk_4059", "mk_21585", "mk_4060", "mk_21576", "u_HerV7M7sshc", "u_J2JR0gvZIc0"],
    "surge": ["u_KrQJzrZiCak", "u_eBjvWTTF0bE", "u_qKlD2QlK-CY", "u_UyfuXn4vu_4", "u_mqZ9UC6w2kA"],
    "marsh": ["u_a7rIbd3wF1E", "u_0Ju5uOZ4XpM", "u_fy0dYHxjFME", "u_L0ilacut0b8", "u_bikTsfsDDR8", "u_1jSzSeyDMEk", "u_Y5tkaUIJUy8"],
    "marshair": ["u_TieB9BG7ud0", "u_kAo2szlWXk8", "u_oGq6cWIKljk", "u_3XqmItLi1xQ"],
    "gator": ["u_tHs4BYud2D0", "u_SqhcY5Oczro", "u_jtAMVFJXm7k", "u_fQOqP7dhXPU", "u_VVMGnqgssJc"],
    "egret": ["u_QVZwcdN_hNg", "u_1Skq7Fpec_8", "u_Jf9knHCLlSY", "u_wtp7eNhtQ28", "u_VlceFqIlOqA", "u_CkLZmDlUmus"],
    "heron": ["u_HS-JiZoZST8", "u_mwZ3XkO5WJo", "u_BeZh9awcUDQ", "u_GOKg8_qN0wg"],
    "ducks": ["u_CtIsOgWrKYo", "u_J54DjpXYJuE", "u_gOIVJIGVa6o", "u_yxbjmHnAFDI", "u_6Fnds7e-ARw", "u_Nk7VAXZIjq0"],
    "cracked": ["u_fClNK-MIz_E", "u_Pn-bw4D9-14", "u_qaLANa0UEYM", "u_MZgmNH6174Q", "u_nv6W9GCdHQQ", "u_Or9TceF49Vc", "u_RR7KxUAuYPY",
                "u_5T7J8M0hcus", "u_TGDATKr4CLg"],
    "sandroad": ["u_tHCKlwQ_S_M", "u_RslyGk9nBkQ", "u_hyJbDfTa-X8", "u_tCQItXWycDE"],
    "beachcar": ["u_uSukM_bUj-c", "u_R64hWMwWU8g", "u_myGjxJ1qJY8", "u_9y3FRYbL7RA"],
    "shrimp": ["u_tYBDiwvdTWU", "u_PE_f1Z3-9a8", "u_IfLGVPsaeZ4", "u_uinTyg63N8Q", "u_LQbxsEcIaFo"],
    "boats": ["mk_1914", "mk_2051", "mk_3100"],
    "refinery": ["mk_4360", "mk_4359", "mk_4320"],
    "traffic": ["mk_611", "mk_3304", "mk_4242", "mk_43293", "u_k31z3VDAOFQ", "u_5d2QJl88QbI"],
    "flood": ["u_MkRmRURW0nc", "u_eK3lDSxxrYs", "u_eFzH4HGwcv4", "u_Mx5m1K7Sthg", "u_wRfCMOcbMTw"],
    "boarded": ["u_9bDgp8hVwZg", "u_Tq0i4cjVru8", "u_GEj64kyoKYw", "u_UduPplARX0U"],
    "damage": ["u_TzyuinFFoJU", "u_qeG7kbjYNJs", "u_Jyfn_kAL4p8", "u_jvPQqn_dsC4", "u_ha3hueRV3xM", "u_97NjFpxA5DA"],
    "slab": ["u_rsGd-rXFGkM", "u_dtdaW64bIVU"],
    "stilts": ["u_dJss0gIaBoM", "u_FAQJPQVjNZ4", "u_qN2OYN6oBDw", "u_UvGwZf5jd9M"],
    "docs": ["u_snNHKZ-mGfE", "u_3CLPBgNuX40", "u_spScdgWY-_c", "u_tQQ4BwN_UFs", "u_81ikZZG7_AA", "u_8DEDp6S93Po"],
    "oldmap": ["u_1-29wyvvLJA", "u_HA0Rgl-ISko", "u_a6mfMjCFkII"],
    "money": ["mk_18249", "mk_18304", "mk_18305", "mk_18261", "mk_18296", "mk_18302", "mk_18263", "mk_18299"],
    "closed": ["u_UP-OPmjzeP0", "u_3Nxy3XozglM", "u_YZoJgfQnt-I", "u_f5Dh5eniYvI", "u_lVQUrFOfT_Y"],
    "detour": ["u_hvKcREdE1BI", "u_L9IHDMIZkKM", "u_rYzjlG45K1A"],
    "dunes": ["u_A1uDTTBcFxw", "u_bcUVAisaQBk", "u_VPd1pfNQjSE", "u_0hrMRn10ajI", "u_ENqpllBHbiw", "u_M52sNPI_Zxo", "u_aSFZKeZiHPc",
              "u_UQ92zWW2kFE", "u_Wnef8SkFuag", "u_yYh5IFUK7O0"],
    "shells": ["u_t1Lr0BPQfKg", "u_DUgf336dgi4", "u_qbeQBg2slDk", "u_HlMHiQCbi2A"],
    "cattle": ["u_CvSPwxBMyWk", "u_-DRu6148uO8", "u_efI9Yih-RHc", "u_UsIH5HIHvbE"],
    "vintage": ["u_gc9Uou0GQC0", "u_w7lqX_BYtyY", "u_wdsqSEom9fg"],
    "fireworks": ["mk_4064", "u_yTL2v_xc35A", "u_vSPGp0RpvjA", "u_6pZbKqUjqWw"],
    "horse": ["u_Na3J99_8XJE", "u_C4Go9Dn6XVw", "u_SeXdAv4OTuo"],
    "skygrey": ["u_GX9cRw8eHGM", "u_NfZ2lSaBZrI", "u_QPRXBi9vxYU", "u_i7EyCNR5SjY", "u_xar0J4dcT30", "u_LUvBjUFIx2g"],
    "lowtide": ["u_LCxwl0YK0g0", "u_fs6Hy78doM4", "u_0hMHt6N70hM"],
    "houston": ["u_DdsXgbHVg7M", "u_VGK4F9Euro0", "u_EIiakCJYngk", "u_9NUG56VAt4A", "u_FMASa12ahFo"],
    "palms": ["u_Xf8t5CEn91Y", "u_Oop9PD4c8jA", "u_adEn2kS3Qi0", "u_SJPoo0GtKbs"],
    "fire": ["u_j7wXfhojXtk", "u_NjvkwbzYrew", "u_44Kg_VToFzU", "u_YxyYrYXmnbs"],
    "lngship": ["u_ASmaVyS4AZM", "u_RM4EkUNmjG4", "u_U9_pRASawlc"],
    "lngtank": ["u_N2O5VXD_gv4", "u_JJkwsqNv4d0"],
    "nightref": ["u_iTZ_guCHHt0", "u_u13zBF4r56A", "u_M2PPBz3p5a8", "u_H1hgLWyEX6g"],
    "ferry": ["u__eF51Oo24_0", "u_XFVexp9K5nc", "u_9uU0TZnOGDw"],
    "dredge": ["u_TElzI4AJA6c", "u_xWgfjk0aecY"],
    "sunset": ["u_piCyafT6Uf8", "u_bBbtgyMkHb8", "u_7H7Zs3GAQxc", "u_u_--QxjmNd4", "u__yI_XP7o7XM", "mk_4677"],
    "rig": ["u_rqWWhKzVCaU", "u_3J2FB7BItdA"],
    "cafeteria": ["u_TAy7nXHoH1E", "u_bzbWIxsN3iQ"],
    "erosion": ["u_vm-h2f_wIjk", "u_3DQB8qj3BtA", "u_qhHL_Y_6BSI"],
    "drive": ["mk_4200", "mk_44650", "mk_52021"],
    "overgrown": ["u_i-UtIBB9CLw", "u_0EpxP7w0VT0", "u_l2RPhWg31ro"],
    "gas": ["u_OnmOFmwTlP0", "u_SRPLnwta5vE", "u_YCjJMdR5zI8"],
    "endroad": ["u_ZEQ-gNGvZ3g", "u_U9fMHIcroxw", "u_wUT1k9VaemM", "u_MHEIFUgDmSY"],
}
NOTE = [("mk_", ILU)]
# every Unsplash photo of a place is somewhere else: small 'imagen ilustrativa' line (textures and objects excluded)
_NOT_PLACE = {"cracked", "docs", "money", "shells", "oldmap"}
ILU_U = {n[2:] for k, v in POOL.items() if k not in _NOT_PLACE for n in v if n.startswith("u_")}
ILU_U |= {"QVs7N56tTfo", "tpe8OBr_jNk", "pRSlyswkK0g", "uEGyGCW0CVI", "Wx6aqIqbdys",
          "NNuyT0YVuBA", "8Yh9o0R53C8", "ZT1IBhyRrJ0", "dGyYDAMz7Uo", "Hq-7rLcHAoM", "OyrD_TibUQg"}


def _band(img, t, dur, y1=0.2, k=0.72):
    h, e = int(1080 * y1), 60
    img[:h] = (img[:h].astype("float32") * (1 - k)).astype(img.dtype)
    for i in range(e):
        a = k * (1 - i / e)
        img[h + i] = (img[h + i].astype("float32") * (1 - a)).astype(img.dtype)


_KBM = ("in", "l", "out", "r", "up", "punch", "down")


def _avail(n):
    if n.startswith(("u_", "f_", "n_", "l_")):
        return os.path.exists(os.path.join(IMG, res(n + ".jpg")))
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0, m=None):
    L_ = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L_:
        MISSING.append(theme)
        return Solid("dark_grid")
    n = L_[k % len(L_)]
    if n.startswith(("u_", "f_", "n_", "l_")):
        return kb(n + ".jpg", m or _KBM[k % len(_KBM)], g)
    return V(n, None, start, g, z0, z1, speed)


def LC(lid, fallback, cap, g="archival"):
    return L(lid, fallback, cap if CAP_LOC in cap or "Highsmith" in cap else cap + " · " + CAP_LOC, g)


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
                if p.startswith(pre) and not p.startswith(("mk_18", "mk_1439", "mk_241")):
                    sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                    break
        elif p.startswith("u_") and p[2:-4] in ILU_U:
            sh.ov = list(sh.ov) + [Caption(ILU, None, 0.3)]
    return S


def GAUGE(value, sub, vmax=100):
    def f(t, d):
        im = G3.background("dark_grid", t)
        G3.gauge(im, t, d, value=value, unit="MPH", sub=sub, vmax=vmax, plus=False)
        return im
    return f


def DOC(lines, sign_t=9.0):
    """Recreated document: first line small (letterhead), blank lines as spacers."""
    L_ = [(tx, 38 if i == 0 else 50) for i, tx in enumerate(lines) if tx]
    return cus(G3.document, lines=L_, sign_t=sign_t)


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def P(t, img, txt, cap=None, sub=None, m="in", g="doc", col=WHITE, size=62, y=0.86, extra=(), cam=None, tr=None):
        ov = [big(txt, 0.1, y, size, col)] if txt else []
        if cap:
            ov.append(Caption(cap, sub, 0.3))
        base = kb(img, m, g, cam0=cam[0], cam1=cam[1]) if cam else kb(img, m, g)
        add(t, base, ov + list(extra), tr=tr, td=0.15 if tr else 0.0, tex=ARCH if g in ("archival", "faded") else CLEAN)

    def PF(t, i, txt, cap, m="in", **kw):
        """Flickr photo with its place caption and licence credit."""
        P(t, F(i), txt, cap, FC(i), m=m, **kw)

    def PN(t, i, txt, cap, m="in", **kw):
        P(t, N(i), txt, cap, NASA, m=m, **kw)

    def PL(t, lid, txt, cap, col=WHITE, size=56, fb=None, extra=(), g="archival"):
        add(t, LC(lid, fb or C("marsh", 0), cap, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra),
            tex=ARCH if g == "archival" else CLEAN)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        lights = [o for o in extra if isinstance(o, FnOverlay)]
        rest = [o for o in extra if not isinstance(o, FnOverlay)]
        add(t, base, lights + ([big(txt, 0.0, y, size, col)] if txt else []) + rest, tr=tr, td=0.15 if tr else 0.0, tex=tex, post=post)

    def T(t, theme, k, txt, col=WHITE, size=62, start=0.0, g="doc", extra=(), tr=None, tex=CLEAN, m=None):
        """A shot from a theme pool (stock clip or photo) with a line of text."""
        Vt(t, C(theme, k, start, g, m=m), txt, col, size, extra=extra, tr=tr, tex=tex)

    def G(t, fn, tr=None, **kw):
        add(t, cus(fn, **kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def GT(t, fn, txt, col=WHITE, size=54, y=0.93, tr=None, **kw):
        add(t, cus(fn, **kw), [big(txt, 0.2, y, size, col)], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CARD(t, lines, tr=None):
        add(t, *card(lines), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def Q(t0, text, hl, base, badge):
        add(t0, base, [Darken(0.6), Badge(badge, 0.2, None)] + question(text, hl, size=74), tr="glitch", td=0.3, tex=DARK)

    def q1(t0, base, badge="PREGUNTA 1"):
        Q(t0, "¿Para qué querían una carretera donde rompen las olas?", ("carretera", "olas?"), base, badge)

    def q2(t0, base, badge="PREGUNTA 2"):
        Q(t0, "Si aguantó más de 50 años de tormentas, ¿qué fue lo que por fin la tumbó?", ("50", "tumbó?"), base, badge)

    def q3(t0, base, badge="PREGUNTA 3"):
        Q(t0, "¿Y por qué Texas arregló la playa y no la carretera?", ("playa", "carretera?"), base, badge)

    def MAP(t, name, cams, layers, ov=(), tr="zoom"):
        add(t, mp(name, cams, layers), list(ov), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CNT(t, base, a, b, fmt, sub, size=170, y=0.44, extra=(), tex=CLEAN):
        add(t, base, [Darken(0.4), Counter(a, b, fmt, sub, 0.0, 0.8, (0.5, y), size)] + list(extra), tex=tex)

    # ============================== INTRO (0 - 61.7): a cut every 1.5-2.5 s for the first 30 s
    Vt(0.0, C("endroad", 0), "", extra=[rich("IMAGINA UNA CARRETERA ESTATAL…", ("carretera",), 0.1, step=0.09, y=0.84, size=76, maxw=0.86)])
    T(1.95, "waves", 0, "…QUE SE METE EN EL MAR", size=72, start=1.0)
    P(3.1, U("QVs7N56tTfo"), "NO UN MUELLE NI UNA RAMPA PARA LANCHAS", m="punch", size=60)
    T(w("verdad", 5.6) - 0.6, "drive", 0, "UNA CARRETERA DE VERDAD", size=72, start=2.0)
    P(w("tierra", 7.9) - 0.5, U("fClNK-MIz_E"), "QUE UN DÍA SE QUEDÓ SIN TIERRA DEBAJO", m="punch", size=62)
    MAP(9.41, "h8_us", [(0, -96.5, 30.6, 0.9), (3.8, -94.6, 29.9, 1.6)],
        [dict(type="state", name="Texas", t0=0.1, color=YELLOW, width=3),
         PIN("h8_houston", "HOUSTON", 0.5, "l", 40),
         dict(type="state", name="Louisiana", t0=1.8, color=(170, 170, 170), width=3),
         LAB((-92.6, 30.6), "LUISIANA", 2.0, 40)], [Badge("TEXAS", 0.3, None)])
    MAP(13.33, "h8_loc", [(0, -93.95, 29.70, 1.25), (3.4, -94.05, 29.67, 1.0)],
        [PIN("h8_sabine", "SABINE PASS", 0.1, "r", 40), R(E_BEACH, 0.6, 2.2, YELLOW, 8), LAB((-93.98, 29.735), "LA 87", 1.2, 44, YELLOW)],
        [Badge("HACIA EL OESTE", 0.4, None)])
    T(16.85, "sandroad", 0, "UNAS MILLAS DESPUÉS, EL ASFALTO SE ACABA EN LA ARENA", size=56)
    T(19.15, "sandroad", 1, "SIN AVISO", size=96, col=YELLOW)
    T(21.17, "beachcar", 1, "SOLO TE QUEDA BAJAR A LA PLAYA…", size=62)
    T(23.0, "waves", 1, "…Y ESPERAR A QUE LA MAREA TE DEJE PASAR", size=58, start=2.0)
    MAP(25.87, "h8_reg", [(0, -94.30, 29.62, 1.25), (5.0, -94.25, 29.60, 1.4)],
        [R(E_BEACH, 0.1, 0.8, OPEN_C, 7), R(WEST, 0.4, 1.0, OPEN_C, 7), R(CLOSED, 2.4, 1.6, RED_, 8),
         PIN("h8_sabine", "SABINE PASS", 0.2, "r", 32), PIN("h8_high", "HIGH ISLAND", 0.6, "l", 32),
         LAB((-94.22, 29.50), "≈ 20 MILLAS CERRADAS", 3.0, 44, RED_)],
        [Badge("ABIERTA A LOS DOS LADOS", 0.3, None)])
    Vt(31.0, kb(F(9476308678), "in"), "DESDE OCTUBRE DE 1989", col=YELLOW, size=80, extra=[Caption("McFaddin Beach, Texas", FC(9476308678), 0.3)])
    CNT(33.55, C("skygrey", 0), 0, 37, "{:.0f} AÑOS", "SIN VERLA ABIERTA", extra=[Caption(ILU, None, 0.3)])
    T(36.2, "lowtide", 0, "QUIEN NACIÓ ESA SEMANA NUNCA LA HA VISTO ABIERTA", size=54)
    T(38.6, "surge", 0, "Y NO ES SOLO PORQUE EL MAR SE LA SIGA COMIENDO", size=56)
    T(40.95, "dredge", 0, "HACE POCO, TEXAS RECONSTRUYÓ ESA MISMA PLAYA…", size=56)
    T(43.1, "waves", 2, "…CON ARENA DEL FONDO DEL MAR", size=64, start=1.0)
    PF(45.19, 41688264760, "LA PLAYA VOLVIÓ", "Sea Rim State Park, Texas", m="in", col=GREEN_, size=96)
    Vt(46.39, C("cracked", 1), "LA CARRETERA, NO.", col=RED_, size=110)
    add(48.05, kb(N("AFRC2018-0287-237"), "l"), [Darken(0.35, 0.0, 0.2), BigText("LA HIGHWAY 87", "serif", 124, WHITE, (0.5, 0.5), 0.1, None, "up"),
        FnOverlay(_underline, y=0.6, t0=0.3), Caption("La costa de Texas, desde un avión de la NASA", NASA, 0.4)], tr="flash", td=0.2, tex=CLEAN)
    q1(50.6, C("waves", 0, 4.0, "dark"))
    q2(53.37, C("storm", 1, 2.0, "dark"))
    q3(57.41, kb(F(9476308678), "in", "dark"))

    # ============================== EL LUGAR (61.7 - 190.0)
    add(61.62, *portada("EL LUGAR", C("waves", 1, 6.0), None, "Y SU TRATO CON EL MAR"), tr="flash", td=0.2, tex=CLEAN)
    PN(64.3, "AFRC2018-0287-234", "PRIMERO HAY QUE VER EL LUGAR", "La costa de Texas desde el aire", m="r", size=62)
    G(67.35, G23.strip, mode="place")
    T(73.0, "marsh", 0, "MILLAS Y MILLAS DE HUMEDALES", size=66)
    T(75.6, "marsh", 1, "PASTO ALTO Y AGUA QUIETA", size=66)
    T(78.17, "dunes", 0, "ENTRE LOS DOS, APENAS UNA PLAYA Y UNA DUNA", size=58)
    G(81.13, G23.strip, mode="near")
    T(84.41, "marsh", 2, "Y NO ESTABA AHÍ POR CAPRICHO", size=64)
    G(86.09, G23.strip, mode="ridge")
    PN(91.43, "AFRC2018-0287-236", "DURANTE MILLAS, ERA EL ÚNICO SUELO FIRME", "La costa de Texas desde el aire", m="l", size=56)
    PF(93.97, 14029760153, "EL CAMINO ES MÁS VIEJO QUE EL ASFALTO", "Mapa de Texas del siglo XIX", m="in", g="archival", size=58)
    Vt(96.43, C("shells", 1), "POR ESE LOMO YA PASABAN LOS PUEBLOS INDÍGENAS", size=54)
    T(99.01, "oldmap", 0, "LOS HOMBRES DEL PIRATA JEAN LAFITTE", col=YELLOW, size=58, g="archival", tex=ARCH)
    PL(100.59, "29018", "…Y LOS VAQUEROS QUE ARREABAN GANADO", HS + " · imagen ilustrativa", g="doc", fb=C("cattle", 0))
    MAP(102.6, "h8_us", [(0, -92.5, 30.0, 1.4), (1.8, -92.3, 30.0, 1.5)],
        [PIN("h8_sabine", "SABINE PASS", 0.1, "b", 32), R([(-93.874, 29.734), (-93.2, 29.9), (-92.0, 30.0), (-90.9, 30.0), (-90.07, 29.95)],
                                                        0.3, 1.2, YELLOW, 6, 16),
         PIN("h8_neworleans", "NUEVA ORLEANS", 1.2, "b", 34)], [Badge("HACIA EL MERCADO", 0.2, None)])
    P(104.37, U("NNuyT0YVuBA"), "DESPUÉS LLEGARON LOS CORREOS DE TEXAS", m="in", g="archival", size=56)
    PF(106.47, 26177503005, "1923: LA CUBRIERON CON CONCHAS", "Conchas en una playa · imagen ilustrativa", m="punch", col=YELLOW, size=70)
    T(109.53, "vintage", 0, "PARA QUE LOS CARROS NO SE HUNDIERAN", size=60, g="archival", tex=ARCH)
    G(111.61, G4.timeline, events=[(1923, "CONCHAS", 0.3), (1931, "CARRETERA DEL ESTADO", 0.6), (1934, "ASFALTO", 3.2)], hi=1931,
      title="LA CARRETERA DE LA PLAYA", y0=1920, y1=1940)
    G(117.57, G23.strip, mode="dig")
    T(120.73, "erosion", 1, "LE QUITARON AL SUELO JUSTO LO QUE LO SOSTENÍA", size=56)
    P(123.19, U("tpe8OBr_jNk"), "CON EL AGUA SALPICANDO EL PARABRISAS", m="r", size=60)
    T(126.37, "beachcar", 2, "EN TEXAS, ESO NO ES TAN RARO", size=64)
    PF(128.33, 12582015733, "LA LEY TRATA MUCHAS PLAYAS CASI COMO UN CAMINO PÚBLICO", "Carros en la playa, South Padre Island, Texas", m="in", size=50)
    T(131.53, "beachcar", 0, "Y SE PUEDE MANEJAR POR LA ARENA", size=62)
    MAP(133.41, "h8_reg", [(0, -94.20, 29.60, 1.1), (5.0, -94.40, 29.55, 1.05)],
        [R(E_BEACH, 0.2, 0.8, YELLOW, 7), R(CLOSED, 0.9, 1.4, YELLOW, 7), R(WEST, 2.2, 1.4, YELLOW, 7),
         PIN("h8_sabine", "SABINE PASS", 0.1, "r", 32), PIN("h8_high", "HIGH ISLAND", 1.9, "b", 32), PIN("h8_galveston", "GALVESTON", 3.3, "l", 32)],
        [Badge("LA CARRETERA DEL ESTADO", 0.3, None)])
    PL(138.45, "4a24976", "CON LOS CARROS LLEGARON LOS NEGOCIOS", "Malecón y playa de Galveston, hacia 1905 · imagen ilustrativa", size=56, fb=C("vintage", 0))
    P(141.27, U("pRSlyswkK0g"), "PARA LOS QUE VENÍAN A PASAR EL DÍA EN LA PLAYA", m="l", size=54)
    G(145.01, G23.strip, mode="near", t0=-1.0)
    T(148.83, "erosion", 0, "EL PROBLEMA ES QUE ESE SUELO SE VA", size=62)
    PN(150.99, "AFRC2018-0287-238", "LA COSTA DE TEXAS LLEVA DÉCADAS RETROCEDIENDO", "La costa de Texas desde el aire", m="in", size=54)
    G(154.03, G23.strip, mode="erode")
    T(157.45, "waves", 3, "LAS OLAS MUERDEN LA ORILLA, TORMENTA A TORMENTA", size=54, start=1.0)
    CNT(160.57, C("marshair", 0), 0, 15, "≈ {:.0f} PIES", "DE PANTANO SE COME EL AGUA SALADA CADA AÑO", size=160,
        extra=[Caption(ILU, None, 0.3)])
    T(165.33, "cracked", 2, "SIEMPRE A UNA TORMENTA DE PERDER UN PEDAZO", size=56)
    MAP(169.11, "h8_us", [(0, -93.0, 26.5, 0.85), (5.0, -95.5, 28.0, 1.0)],
        [HUR("CARLA", "CARLA · 1961", 0.1, 3.4, lat0=17.0, lon0=-99.0, lat1=28.5), PIN((-96.4, 28.3), "TOCA TIERRA", 3.7, "l", 30, RED_)],
        [Badge("UNO DE LOS PEORES HURACANES DE TEXAS", 0.3, None)])
    MAP(174.41, "h8_us", [(0, -91.0, 24.5, 0.8), (2.2, -95.0, 25.8, 0.85)],
        [HUR("ALLEN", "ALLEN · 1980", 0.0, 2.0, lat0=19.0, lon0=-99.0)], [Badge("Y OTRA VEZ EN LOS 80", 0.2, None)], tr=None)
    G(176.71, G23.cycle)
    CNT(183.67, C("surge", 1), 0, 50, "+{:.0f} AÑOS", "ASÍ FUE", size=170, extra=[Caption(ILU, None, 0.3)])
    T(186.11, "cracked", 3, "HASTA QUE UN OTOÑO, EL ESTADO NO LA REPUSO", size=56)

    # ============================== UNA CARRETERA DE DOMINGO (190.0 - 267.4)
    add(189.95, *portada("UNA CARRETERA DE DOMINGO", C("drive", 0, 4.0)), tr="flash", td=0.2, tex=CLEAN)
    T(194.13, "boats", 0, "POR ELLA SALÍAN A PESCAR LOS DE SABINE PASS", size=56)
    T(196.43, "shrimp", 0, "UN PUEBLO DE PESCADORES Y CAMARONEROS", size=60)
    MAP(198.7, "h8_reg", [(0, -93.90, 29.80, 1.35), (2.3, -93.88, 29.78, 1.5)],
        [PIN("h8_sabine", "SABINE PASS", 0.1, "l", 36), dict(type="state", name="Louisiana", t0=0.4, color=YELLOW, width=3),
         LAB((-93.55, 29.95), "LUISIANA", 0.7, 40), LAB((-94.05, 30.0), "TEXAS", 0.9, 40)], tr=None)
    MAP(200.95, "h8_reg", [(0, -94.10, 29.68, 1.3), (3.4, -94.25, 29.62, 1.2)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), R(E_BEACH + CLOSED, 0.2, 2.0, YELLOW, 7), PIN("h8_high", "HIGH ISLAND", 2.1, "b", 36)],
        [Badge("HACIA EL OESTE", 0.2, None)])
    PL(204.37, "366420p", "UN PUEBLITO SOBRE UNA LOMA JUNTO A LA PLAYA", "High Island, Texas · estación del puente levadizo", size=52, fb=kb(F(3691399329), "in"))
    PN(206.69, "iss022e043894", "Y DE AHÍ, A GALVESTON", "Galveston y la península de Bolívar desde el espacio", m="in", size=66)
    PF(208.61, 41688264760, "UN PARQUE ESTATAL CON LA PLAYA CASI PARA ELLAS SOLAS", "Sea Rim State Park, Texas", m="l", size=52)
    T(213.17, "skygrey", 1, "AUNQUE A VECES, DE TRANQUILA NO TENÍA NADA", size=56)
    PL(215.91, "02662", "ALGÚN DOMINGO DE LOS AÑOS 20…", "Playa de Galveston, hacia 1930 · imagen ilustrativa", size=60, fb=C("vintage", 1))
    CNT(217.83, LC("26614", C("refinery", 0), HS), 0, 25000, "{:,.0f}", "CARROS EN UN PICNIC DE LAS REFINERÍAS", size=170)
    PL(222.17, "3a47480", "CON BAILE, CARRERAS…", "Carrera de avión contra auto en la playa de Galveston, 1913", size=60, fb=C("vintage", 2))
    T(224.0, "fireworks", 0, "…Y FUEGOS ARTIFICIALES", size=72)
    T(225.47, "skygrey", 2, "EN LA 2.ª GUERRA MUNDIAL LA PATRULLABA DE NOCHE LA GUARDIA COSTERA", size=50, g="dark", tex=DARK)
    T(228.91, "horse", 0, "A CABALLO Y CON LAS LUCES APAGADAS", size=62, g="dark", tex=DARK)
    MAP(231.51, "h8_loc", [(0, -94.20, 29.66, 0.95), (3.0, -94.22, 29.65, 1.0)],
        [dict(type="poly", pts=REFUGE, t0=0.2), R(E_BEACH + CLOSED, 0.0, 0.6, YELLOW, 6),
         LAB((-94.22, 29.70), "REFUGIO FEDERAL DE VIDA SALVAJE", 0.6, 40, GREEN_)], [Badge("ÁREA APROXIMADA", 0.3, None)])
    CNT(234.53, C("marshair", 1), 0, 58000, "+{:,.0f}", "ACRES DE HUMEDALES", size=170, extra=[Caption(ILU, None, 0.3)])
    T(237.03, "gator", 0, "AHÍ VIVEN CAIMANES Y GARZAS", size=64)
    T(238.89, "ducks", 0, "CADA INVIERNO BAJAN DEL NORTE MILES DE PATOS", size=56)
    PF(241.87, 2141865523, "EL REFUGIO NACIÓ EN 1980", "Refugio McFaddin, Texas", m="in", col=YELLOW, size=70)
    T(244.75, "egret", 0, "NADIE LO VIO ENTONCES COMO UN PROBLEMA", size=58)
    T(247.01, "heron", 0, "ERA UN VECINO MÁS", size=72)
    T(248.37, "gator", 1, "LOS CAIMANES EN EL PANTANO…", size=64)
    T(250.0, "beachcar", 3, "…Y LOS CARROS EN LA ORILLA", size=64)
    T(251.47, "gator", 2, "ESE VECINO IBA A PESAR MUCHO EN EL FUTURO DE LA CARRETERA", size=52, g="dark", tex=DARK)
    G(256.05, G23.years, y0=1934, y1=1989, title="LA CARRETERA DE DOMINGO", sub="ASÍ SIGUIÓ HASTA…", step=0.04)
    T(258.71, "cracked", 4, "ESE AÑO, LA CARRETERA DE DOMINGO SE ROMPIÓ", size=56)
    T(261.81, "cracked", 5, "Y ESTA VEZ NO VOLVIÓ", size=80, col=RED_)
    PF(263.57, 37771969454, "EN SABINE PASS SE DIERON CUENTA UNA MAÑANA DE OCTUBRE", "Sabine Pass, Texas", m="in", size=50)
    add(267.39, kb(F(41688264760), "l"), [Darken(0.45), FnOverlay(G2.subscribe), big("VÍAS OLVIDADAS", 0.2, 0.14, 62, YELLOW)], tex=CLEAN)
    add(272.49, C("drive", 1), [Darken(0.45), FnOverlay(G2.subscribe), big("…Y NUNCA SE CIERRA", 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    # ============================== LA MAÑANA DESPUÉS (276.1 - 384.7)
    add(276.07, *portada("LA MAÑANA DESPUÉS", C("skygrey", 0), "LUNES 16 DE OCTUBRE DE 1989"), tr="flash", td=0.2, tex=CLEAN)
    MAP(279.79, "h8_loc", [(0, -93.92, 29.71, 1.3), (3.3, -94.03, 29.68, 1.15)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 36), R(E_BEACH, 0.3, 2.4, YELLOW, 8)], [Badge("POR LA 87, HACIA EL OESTE", 0.3, None)])
    T(283.09, "closed", 1, "EL TRAMO DE LA PLAYA LLEVA CERRADO DESDE AGOSTO", size=54)
    T(285.63, "storm", 2, "¿CÓMO QUEDÓ DESPUÉS DE LA NOCHE ANTERIOR?", size=56)
    T(287.91, "palms", 0, "HUBO LLUVIA Y VIENTO", size=72)
    PF(289.85, 38487282981, "PERO NADA QUE ASUSTARA A NADIE AQUÍ", "Sabine Pass, Texas", m="in", size=56)
    T(291.95, "stilts", 0, "LAS VENTANAS AGUANTARON Y LOS TECHOS TAMBIÉN", size=54)
    T(294.63, "marsh", 3, "EL AIRE HUELE A SAL Y A PASTO MOJADO", size=58)
    T(296.97, "skygrey", 3, "EL CIELO TODAVÍA ESTÁ GRIS", size=66)
    T(298.93, "endroad", 1, "LLEGAS HASTA DONDE SE PUEDE PASAR…", size=60)
    T(302.07, "flood", 0, "DONDE HABÍA CARRETERA, HAY AGUA", size=66)
    T(304.09, "cracked", 7, "ASFALTO PARTIDO COMO GALLETAS", size=70)
    T(307.29, "detour", 0, "TE TOCA DAR LA VUELTA", size=72)
    CARD(308.81, [("AQUÍ ESTÁ LA RESPUESTA", 100, WHITE, 0.44, 0.1), ("A UNA DE LAS PREGUNTAS DEL PRINCIPIO", 52, YELLOW, 0.6, 0.5)])
    q2(311.91, C("storm", 0, 2.0, "dark"))
    CARD(315.65, [("2 HURACANES", 140, YELLOW, 0.42, 0.1), ("EN 10 SEMANAS", 90, WHITE, 0.6, 0.6)])
    T(318.23, "storm", 3, "Y NINGUNO DE LOS GRANDES", size=70)
    MAP(319.85, "h8_reg", [(0, -94.6, 29.2, 0.85), (6.0, -94.4, 29.5, 1.05)],
        [HUR("CHANTAL", "CHANTAL · 1 DE AGOSTO DE 1989", 0.2, 2.2, lat0=27.0, lon0=-96.0, lat1=29.7),
         R(CLOSED, 2.6, 1.0, RED_, 8), LAB((-94.2, 29.45), "EN LA PUNTA DE ESTE MISMO TRAMO", 3.0, 36)], [Badge("TOCA TIERRA", 0.3, None)])
    add(326.47, cus(GAUGE(80, "CHANTAL · VIENTOS DE UNAS 80 MILLAS POR HORA")),
        [], tex=GFX)
    G(328.93, G23.surge, ft=7, title="CHANTAL · 1989", pre="HASTA")
    T(332.71, "closed", 2, "LA CARRETERA SE CERRÓ", size=72)
    add(334.07, DOC(["DEPARTAMENTO DE CARRETERAS DE TEXAS", "", "HIGHWAY 87 · TRAMO DE LA PLAYA", "", "ESTADO: CERRADA",
                                        "REPARACIÓN: EN UNAS SEMANAS"], 9.0), [], tex=GFX)
    T(336.97, "waves", 4, "UN GOLPE MÁS DE LOS DE SIEMPRE", size=62)
    MAP(339.25, "h8_reg", [(0, -94.9, 28.9, 0.85), (5.2, -94.85, 29.2, 1.0)],
        [HUR("JERRY", "JERRY · GALVESTON · 15 DE OCTUBRE", 0.2, 2.4, lat0=27.0, lon0=-97.0, lat1=29.35),
         PIN("h8_sabine", "SABINE PASS", 2.4, "r", 30, OPEN_C), LAB((-94.2, 29.45), "LEJOS DE ESTA PLAYA", 3.0, 36)], [Badge("DE NOCHE, POR GALVESTON", 0.3, None)])
    add(344.59, cus(GAUGE(85, "JERRY · VIENTOS DE UNAS 85 MILLAS POR HORA")),
        [], tex=GFX)
    T(347.47, "storm", 4, "DE LOS HURACANES MÁS TARDÍOS QUE HA VISTO TEXAS", size=54)
    G(350.41, G23.wind)
    T(353.37, "surge", 2, "PERO EL MAR SUBIÓ UN POCO MÁS DE LO NORMAL", size=56)
    G(355.73, G23.strip, mode="erode", t0=-0.8)
    T(360.19, "cracked", 8, "NO HIZO FALTA MÁS", size=80)
    T(361.77, "closed", 0, "EL ESTADO LA CERRÓ", size=72)
    add(363.01, DOC(["DEPARTAMENTO DE CARRETERAS DE TEXAS", "", "HIGHWAY 87 · TRAMO DE LA PLAYA", "", "OCTUBRE DE 1989",
                                        "CIERRE: INDEFINIDO"], 9.0), [Stamp("INDEFINIDO", 1.0, RED_, (0.5, 0.62), -10, 120)], tex=GFX)
    PF(366.07, 37771969454, "EN SABINE PASS NADIE SE ALARMÓ DEMASIADO", "Sabine Pass, Texas", m="r", size=54)
    G(368.57, G4.timeline, events=[(1961, "CARLA", 0.2), (1980, "ALLEN", 0.6), (1989, "CHANTAL Y JERRY", 1.0)], hi=1989,
      title="LA HABÍAN VISTO ROMPERSE MUCHAS VECES… Y SIEMPRE VOLVÍA", y0=1950, y1=1990, red=(1989,))
    MAP(372.03, "h8_reg", [(0, -94.05, 29.75, 1.2), (5.5, -94.10, 29.78, 1.15)],
        [R(CLOSED, 0.0, 0.4, RED_, 7), R(DETOUR, 0.4, 3.6, YELLOW, 7), PIN("h8_sabine", "SABINE PASS", 0.1, "r", 30),
         PIN("h8_portarthur", "PORT ARTHUR", 1.2, "r", 32), PIN("h8_high", "HIGH ISLAND", 4.0, "l", 30)],
        [Badge("LA VUELTA POR TIERRA ADENTRO", 0.3, None)])
    PL(377.59, "26639", "ENTRE REFINERÍAS", "Carretera de Port Arthur a Sabine Pass", g="doc", size=72, fb=C("refinery", 0))
    CNT(378.85, LC("26635", C("refinery", 1), HS, "doc"), 0, 90, "+{:.0f} MIN", "MÁS O MENOS HORA Y MEDIA DE VIAJE", size=190)
    T(381.49, "oldmap", 0, "ESTA VEZ, EL ARREGLO IBA A SER DISTINTO", size=58)

    # ============================== EL PERMISO QUE NO LLEGABA (384.7 - 493.2)
    add(384.67, *portada("EL PERMISO QUE NO LLEGABA", C("docs", 0), None, "EL ESTADO SE HABÍA CANSADO DE LOS PARCHES"), tr="flash", td=0.2, tex=CLEAN)
    Vt(388.25, V("mk_18303", None, 0.0), "REHACERLA EN EL MISMO LUGAR ERA TIRAR EL DINERO", size=54)
    MAP(391.73, "h8_loc", [(0, -94.20, 29.64, 0.95), (6.4, -94.22, 29.65, 1.05)],
        [R(CLOSED, 0.1, 0.8, RED_, 7), R([(p[0], p[1] + 0.022) for p in CLOSED], 1.3, 2.0, YELLOW, 6, 16),
         LAB((-94.12, 29.72), "MÁS LEJOS DEL AGUA", 2.0, 40, YELLOW), dict(type="poly", pts=REFUGE, t0=3.4),
         LAB((-94.30, 29.64), "…DENTRO DEL HUMEDAL", 3.8, 40, GREEN_)], [Badge("ESQUEMA · LA IDEA NUEVA", 0.3, None)])
    T(398.27, "marsh", 4, "UN HUMEDAL PROTEGIDO TIENE UN PRECIO MUY CONCRETO", size=54)
    G(401.65, G23.trade)
    T(406.41, "gator", 3, "UNO QUE SIRVA A LOS MISMOS CAIMANES Y A LAS MISMAS AVES", size=50)
    Vt(410.77, V("mk_1439", None, 0.0), "ANTES DE ECHAR UNA SOLA PALADA DE ASFALTO…", size=56)
    G(413.01, G19.checklist, items=("NO HAY OTRO CAMINO", "CÓMO SE COMPENSA EL DAÑO"), title="HAY QUE DEMOSTRAR", foot=None)
    T(417.19, "docs", 0, "ESE PAPELEO LE TOCABA AL CONDADO", size=62)
    G(419.39, G23.years, y0=1990, y1=1990, title="EL PERMISO FEDERAL", sub="EL ESTADO SE LO PIDE AL CONDADO")
    T(423.71, "oldmap", 2, "REUNIONES CON LOS VECINOS, MAPAS, CONSULTAS", size=54)
    G(428.79, G23.years, y0=1990, y1=1997, title="SIETE AÑOS DESPUÉS", sub="ENTREGA SU ESTUDIO Y LA SOLICITUD")
    T(432.37, "docs", 1, "EL CUERPO DE INGENIEROS DEL EJÉRCITO, QUE DA ESOS PERMISOS…", size=50)
    add(436.37, DOC(["CUERPO DE INGENIEROS DEL EJÉRCITO", "", "PERMISO · HIGHWAY 87", "", "RESPUESTA:", "HACE FALTA UN ESTUDIO", "MUCHO MÁS GRANDE"], 9.0),
        [Stamp("NO BASTA", 0.9, RED_, (0.5, 0.6), -10, 130)], tex=GFX)
    T(441.75, "docs", 2, "SIETE AÑOS DE TRABAJO. Y VUELTA A EMPEZAR", size=58)
    Vt(444.45, C("money", 0), "ESTA VEZ HASTA EL CONGRESO PUSO DINERO PARA EL ESTUDIO", size=52)
    G(447.17, G23.years, y0=1997, y1=1999, title="UNA SALA LLENA", sub="EL PUEBLO VUELVE A OPINAR")
    MAP(451.45, "h8_loc", [(0, -94.20, 29.64, 0.95), (4.4, -94.23, 29.64, 1.0)],
        [R(CLOSED, 0.0, 0.6, RED_, 7), R([(p[0], p[1] + 0.010) for p in CLOSED], 0.6, 1.4, YELLOW, 5, 14),
         R([(p[0], p[1] + 0.024) for p in CLOSED], 1.2, 1.4, (120, 200, 255), 5, 14), R([(p[0], p[1] + 0.040) for p in CLOSED], 1.8, 1.4, GREEN_, 5, 14),
         LAB((-94.10, 29.73), "TRAZADOS PARA COMPARAR", 2.4, 40)], [Badge("ESQUEMA", 0.3, None)])
    T(456.09, "oldmap", 1, "PARECÍA EL PRINCIPIO DE ALGO", size=64)
    T(457.75, "docs", 3, "Y AHÍ SE QUEDÓ", size=90, col=YELLOW)
    G(459.07, G23.years, y0=2000, y1=2004, title="LLEGÓ EL AÑO 2000", sub="Y LUEGO OTRO Y OTRO", step=0.5)
    P(461.69, U("Hq-7rLcHAoM"), "LA ARENA FUE TAPANDO EL ASFALTO VIEJO", m="in", size=60)
    T(464.23, "sandroad", 1, "Y LA MALEZA SE COMIÓ LAS ORILLAS", size=62)
    T(466.17, "endroad", 0, "UNA CARRETERA QUE SE METÍA EN LA PLAYA", size=60)
    T(470.45, "detour", 1, "LOS DE SABINE PASS SE ACOSTUMBRARON A DAR LA VUELTA", size=54)
    T(473.39, "beachcar", 2, "ALGUNOS NO SE RESIGNARON", size=70)
    T(475.03, "lowtide", 1, "CON MAREA BAJA, HABÍA QUIEN INTENTABA EL VIAJE IGUAL", size=54)
    T(478.15, "beachcar", 4, "POR LA ARENA, ENTRE PEDAZOS DE ASFALTO ROTO", size=56)
    P(481.37, U("8Yh9o0R53C8"), "UNOS LLEGABAN. OTROS SE QUEDABAN ATASCADOS", m="in", size=56)
    P(484.77, U("ZT1IBhyRrJ0"), "ESPERANDO A QUE ALGUIEN LOS SACARA", m="r", size=60)
    MAP(486.67, "h8_sp", [(0, -93.90, 29.76, 1.0), (2.9, -93.90, 29.77, 1.05)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 36), R(E_NORTH[::-1], 0.3, 1.6, YELLOW, 8), R(E_BEACH, 0.0, 0.5, RED_, 7)],
        [Badge("UNA SOLA SALIDA", 0.3, None)])
    CARD(489.59, [("2005", 190, YELLOW, 0.42, 0.1), ("ESO DEJÓ DE SER UN DETALLE", 66, WHITE, 0.62, 0.7)])

    # ============================== LA PUERTA DE ATRÁS (493.2 - 693.1)
    add(493.17, *portada("LA PUERTA DE ATRÁS", C("houston", 0), "RITA · 2005 · IKE · 2008"), tr="flash", td=0.2, tex=CLEAN)
    T(497.51, "storm", 5, "MENOS DE UN MES DESPUÉS DE KATRINA…", size=60, g="dark", tex=DARK)
    PN(499.45, "iss011e13528", "…OTRO HURACÁN ENORME: RITA", "El huracán Rita desde la Estación Espacial, 21 sep. 2005", m="in", col=YELLOW, size=66)
    MAP(501.55, "h8_us", [(0, -88.0, 25.5, 0.85), (2.2, -92.0, 27.0, 0.95)],
        [HUR("RITA", "RITA", 0.0, 2.1, lat0=22.0, lon0=-95.0, upto=None, lat1=28.6), PIN("h8_houston", "HOUSTON", 0.6, "l", 32)], tr=None)
    G(503.73, G23.evac)
    PF(508.39, 45842386, "FILAS DE CARROS DE MÁS DE 100 MILLAS", "Autopista de Texas · imagen ilustrativa", m="in", size=58)
    PF(510.89, 45842387, "GENTE PARADA EN LA AUTOPISTA TODO EL DÍA", "Autopista de Texas · imagen ilustrativa", m="r", size=56)
    T(513.33, "gas", 0, "SIN GASOLINA, CON EL CALOR ENCIMA", size=62)
    T(515.69, "traffic", 0, "LA EVACUACIÓN COSTÓ MUCHAS MÁS VIDAS QUE LA PROPIA TORMENTA", size=52, start=3.0)
    PF(519.79, 38487105851, "EN SABINE PASS, LA SALIDA ERA AÚN MÁS ESTRECHA", "Faro de Sabine Pass, Texas", m="l", size=52)
    MAP(523.83, "h8_loc", [(0, -93.90, 29.75, 1.5), (5.5, -93.90, 29.75, 1.65)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 36), LAB((-93.90, 29.678), "EL MAR AL SUR", 1.6, 40, (120, 190, 255)),
         LAB((-93.80, 29.785), "LUISIANA AL ESTE", 2.7, 40), LAB((-94.00, 29.765), "EL HUMEDAL AL OESTE", 3.9, 40, GREEN_)],
        [Badge("EL PUEBLO ESTÁ EN UNA ESQUINA", 0.3, None)])
    MAP(529.39, "h8_loc", [(0, -93.90, 29.76, 1.55), (4.0, -93.92, 29.79, 1.4)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 34), R(E_NORTH[::-1], 0.4, 2.8, YELLOW, 9), PIN("h8_portarthur", "PORT ARTHUR", 2.4, "r", 34),
         LAB((-94.00, 29.82), "HACIA EL NORTE", 2.0, 40, YELLOW)],
        [Badge("UN SOLO CAMINO: AL NORTE", 0.3, None)], tr=None)
    T(533.41, "traffic", 1, "POR AHÍ SALIÓ TODO EL MUNDO. EN UNA SOLA FILA", size=56)
    T(536.39, "boarded", 0, "DETRÁS SE QUEDÓ UN PUEBLO VACÍO", size=62)
    T(538.23, "boarded", 1, "CON TABLAS EN LAS VENTANAS", size=66)
    MAP(540.01, "h8_reg", [(0, -93.6, 29.0, 0.95), (5.8, -93.8, 29.6, 1.25)],
        [HUR("RITA", "RITA · 24 DE SEPTIEMBRE DE 2005", 0.2, 2.4, lat0=27.0, lon0=-95.5, lat1=29.85), PIN("h8_sabine", "SABINE PASS", 1.6, "b", 34)],
        [Badge("CATEGORÍA 3", 3.2, None)])
    PF(546.05, 36646407234, "CUANDO LA GENTE PUDO VOLVER…", "Casa inundada en Port Arthur, 2017 · imagen ilustrativa", m="in", size=62)
    CNT(547.63, C("damage", 1), 0, 90, "+{:.0f} %", "DE SABINE PASS ESTABA DESTRUIDO", size=190, extra=[Caption(ILU, None, 0.3)])
    PF(551.15, 37355337081, "VOLVER FUE LO MÁS DURO", "Port Arthur después de una inundación, 2017 · imagen ilustrativa", m="r", size=70)
    T(552.69, "slab", 0, "MUCHOS ENCONTRARON SOLO LOS CIMIENTOS DE SU CASA", size=54)
    T(555.49, "damage", 3, "HUBO FAMILIAS QUE PASARON MESES EN CASAS RODANTES", size=52)
    T(558.53, "stilts", 2, "POCO A POCO, EL PUEBLO SE LEVANTÓ OTRA VEZ", size=56)
    PF(561.41, 38487282981, "CON CASAS MÁS ALTAS, SOBRE PILOTES", "Sabine Pass, Texas", m="up", size=60)
    T(564.13, "shrimp", 1, "Y LOS BARCOS DE VUELTA EN EL AGUA", size=62)
    PF(566.17, 41688264760, "EL PARQUE ESTATAL TARDÓ MUCHO MÁS", "Sea Rim State Park, Texas", m="r", size=60)
    G(568.91, G23.years, y0=2005, y1=2014, title="SEA RIM STATE PARK", sub="NO SE DA POR RECUPERADO HASTA…", step=0.25)
    CARD(572.11, [("Y AQUÍ ESTÁ LA RESPUESTA", 96, WHITE, 0.44, 0.1), ("A OTRA DE LAS PREGUNTAS", 56, YELLOW, 0.6, 0.5)])
    q1(575.39, C("waves", 0, 6.0, "dark"))
    T(578.15, "endroad", 2, "ESE PASEO DE DOMINGO ERA TAMBIÉN LA OTRA SALIDA DEL PUEBLO", size=50)
    MAP(582.77, "h8_reg", [(0, -94.05, 29.68, 1.25), (3.8, -94.15, 29.65, 1.2)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), R(E_BEACH + CLOSED, 0.2, 2.4, YELLOW, 8), PIN("h8_high", "HIGH ISLAND", 2.5, "l", 32)],
        [Badge("LA PUERTA DE ATRÁS", 0.3, None)])
    MAP(586.61, "h8_loc", [(0, -93.95, 29.76, 1.3), (3.3, -93.95, 29.76, 1.36)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), R(E_NORTH[::-1], 0.2, 1.2, YELLOW, 8), R(E_BEACH, 0.6, 1.2, YELLOW, 8)],
        [Badge("CON ELLA ABIERTA: 2 CAMINOS", 0.2, None)])
    MAP(589.91, "h8_loc", [(0, -93.95, 29.76, 1.36), (2.3, -93.95, 29.76, 1.4)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), R(E_NORTH[::-1], 0.0, 0.3, YELLOW, 8), R(E_BEACH, 0.0, 0.3, RED_, 8),
         dict(type="xmark", at=E_BEACH[len(E_BEACH) // 2], t0=0.4, size=40)], [Badge("CON ELLA CERRADA: 1", 0.2, None)], tr=None)
    MAP(592.23, "h8_loc", [(0, -93.91, 29.745, 1.7), (6.8, -93.94, 29.75, 1.4)],
        [PIN("h8_split", "", 0.1), R(E_NORTH[::-1], 1.2, 1.6, YELLOW, 8), LAB((-93.985, 29.805), "SUBE HACIA PORT ARTHUR", 2.6, 36, YELLOW),
         R(E_BEACH, 3.6, 1.6, (200, 200, 200), 8, 16), LAB((E_BEACH[len(E_BEACH) * 2 // 3][0], E_BEACH[len(E_BEACH) * 2 // 3][1] + 0.022), "SE IBA POR LA PLAYA", 4.6, 36)],
        [Badge("LA 87 SE PARTE EN DOS", 0.3, None)])
    T(599.05, "traffic", 2, "CON UNA SOLA PUERTA, BASTA UN EMBOTELLAMIENTO…", size=56)
    T(601.41, "flood", 1, "…O UNA CARRETERA INUNDADA PARA QUEDARSE DENTRO", size=54)
    PF(604.39, 26711361559, "NOVIEMBRE DE 2007, CON EL PUEBLO A MEDIO LEVANTAR", "Sitio histórico de Sabine Pass", m="in", size=50)
    G(607.81, G23.marker)
    G(611.79, G23.marker, t0=-2.0, line2="SABINE PASS · JUNTO A LA 87")
    T(614.99, "cracked", 0, "UNA PLACA EN VEZ DE UNA OBRA", size=78, col=YELLOW)
    PF(620.33, 3965921126, "DIEZ MESES DESPUÉS LLEGÓ LO PEOR", "«Ike», pintado en una roca de Port Arthur, 2008", m="in", size=64)
    PN(622.29, "iss017e015162", "13 DE SEPTIEMBRE DE 2008: IKE", "El huracán Ike desde la Estación Espacial, 4 sep. 2008", m="in", col=YELLOW, size=66)
    G(625.31, G23.surge, ft=12, title="IKE · SABINE PASS, 2008")
    PF(628.43, 4096461073, "LA MAREJADA MÁS ALTA QUE SE HA MEDIDO ALLÍ", "Marca del agua de Ike en una pared, High Island", m="up", size=54)
    PF(631.37, 9630442296, "LO QUE QUEDABA DEL TRAMO SE LO LLEVARON LA ARENA Y EL AGUA", "La costa de Texas después de Ike, 2008 · península de Bolívar", m="in", size=50)
    T(635.37, "lowtide", 2, "HOY HAY PEDAZOS QUE SOLO SE VEN CON MAREA BAJA", size=56)
    G(640.81, G4.timeline, events=[(2005, "RITA", 0.2), (2008, "IKE", 0.6)], hi=2008, title="EL SEGUNDO GOLPE EN TRES AÑOS", y0=2004, y1=2010,
      red=(2005, 2008))
    PF(642.81, 39575645444, "MUCHOS ACABABAN DE RECONSTRUIR SUS CASAS", "Península de Bolívar después de Ike, 2008", m="in", size=56)
    PF(645.39, 3496965999, "Y OTRA VEZ LO PERDIERON TODO", "Península de Bolívar, ocho meses después de Ike", m="in", g="archival", size=62)
    G(647.73, G23.half_houses)
    MAP(650.77, "h8_sp", [(0, -93.90, 29.76, 1.0), (4.6, -93.91, 29.78, 0.95)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 34), R(E_NORTH[::-1], 0.3, 2.2, YELLOW, 9), R(E_BEACH, 0.0, 0.4, RED_, 7)],
        [Badge("EL MISMO CAMINO DE SIEMPRE… Y NINGUNO MÁS", 0.3, None)])
    T(655.73, "cracked", 1, "YA NO ERA CUESTIÓN DE UN PARCHE", size=66)
    Vt(659.33, C("money", 1), "HACÍA FALTA MUCHO DINERO", size=70)
    CARD(661.03, [("2011", 190, YELLOW, 0.42, 0.1), ("PARECIÓ QUE LLEGABA", 70, WHITE, 0.62, 0.6)])
    Vt(663.23, V("mk_241", None, 0.0), "UNA CONSTRUCTORA DE PORT ARTHUR DIJO TENER EL CONTRATO", size=50)
    CARD(666.11, [("ELLA PONDRÍA EL DINERO", 72, WHITE, 0.36, 0.1), ("HARÍA LA CARRETERA", 72, WHITE, 0.5, 1.9),
                  ("Y EL ESTADO SE LO IRÍA DEVOLVIENDO", 64, YELLOW, 0.64, 2.7)])
    Vt(671.13, V("mk_1439", None, 6.0), "LAS OBRAS PODÍAN EMPEZAR EL VERANO SIGUIENTE", size=54)
    T(674.69, "sandroad", 3, "ESE VERANO LLEGÓ Y SE FUE", size=72)
    add(676.79, DOC(["CONDADO DE JEFFERSON · 2015", "", "AL GOBIERNO FEDERAL:", "", "HIGHWAY 87 · LA PLAYA", "PROYECTO PRIORITARIO"], 2.6), [], tex=GFX)
    CARD(682.39, [("SHANE SINEGAL", 110, YELLOW, 0.44, 0.1), ("COMISIONADO DEL CONDADO", 56, WHITE, 0.6, 0.5)])
    CARD(685.07, [("«SU META EN LA VIDA ERA", 80, WHITE, 0.36, 0.1), ("VERLA ABIERTA OTRA VEZ»", 80, YELLOW, 0.5, 0.5),
                  ("OJALÁ ANTES DE IRSE DE ESTE MUNDO", 52, WHITE, 0.66, 2.6)])
    Vt(690.25, V("mk_18299", None, 2.0), "Y AÚN ASÍ, EL DINERO NO LLEGABA", size=62)

    # ============================== EL DINERO QUE SÍ LLEGÓ (693.1 - 811.8)
    add(693.01, *portada("EL DINERO QUE SÍ LLEGÓ", C("money", 0, 2.0)), tr="flash", td=0.2, tex=CLEAN)
    Vt(696.37, V("mk_18263", None, 1.0), "QUE TEXAS NO TENÍA CON QUÉ", size=66)
    Vt(698.07, V("mk_18305", None, 0.0), "LO RARO NO ES QUE FALTARA DINERO…", size=62)
    G(701.07, G23.money_pass, n=0)
    MAP(702.47, "h8_reg", [(0, -94.30, 29.55, 1.0), (4.6, -94.55, 29.45, 1.2)],
        [R(CLOSED, 0.0, 0.5, RED_, 7), R(WEST, 0.8, 2.2, YELLOW, 8), PIN("h8_high", "HIGH ISLAND", 0.4, "b", 32),
         LAB((-94.66, 29.37), "PENÍNSULA DE BOLÍVAR", 2.4, 40, YELLOW)], [Badge("EN EL OTRO EXTREMO", 0.3, None)])
    PF(707.11, 4357188252, "LA 87 SIGUE ABIERTA JUNTO AL MAR", "Golfo de México, península de Bolívar", m="in", size=60)
    T(711.37, "traffic", 4, "ALLÍ LA USAN MILES DE PERSONAS CADA DÍA", size=56)
    PF(713.67, 50727890822, "LA OTRA SALIDA ES UN FERRY…", "Ferry de Bolívar a Galveston", m="in", size=62)
    T(715.6, "storm", 1, "…QUE CON MAL TIEMPO DEJA DE FUNCIONAR", size=60)
    CARD(717.65, [("2018–2020", 150, YELLOW, 0.4, 0.1), ("TEXAS LA LEVANTÓ UNOS DOS PIES", 72, WHITE, 0.58, 1.6)])
    MAP(720.7, "h8_reg", [(0, -94.62, 29.46, 1.3), (2.9, -94.62, 29.46, 1.35)],
        [R(WEST, 0.0, 0.5, YELLOW, 7), dict(type="band", path=[p for p in WEST if -94.72 < p[0] < -94.50], t0=0.3, draw=1.6, color=YELLOW, width=26, alpha=0.5),
         LAB((-94.60, 29.53), "VARIAS MILLAS, MÁS ALTAS", 0.9, 40, YELLOW)], [Badge("PENÍNSULA DE BOLÍVAR", 0.2, None)], tr=None)
    G(723.55, G23.money_pass, n=1)
    T(728.13, "cracked", 2, "SOLO QUE NO ERA ESTA", size=80, col=RED_)
    G(729.89, G23.money_pass, n=1, t0=-3.0)
    MAP(732.79, "h8_sp", [(0, -93.90, 29.75, 0.95), (7.0, -93.91, 29.77, 1.05)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), R(E_NORTH[::-1], 0.2, 1.4, YELLOW, 8),
         PIN("h8_lng", "PLANTAS DE GAS NATURAL LICUADO", 1.6, "l", 34, ORANGE)], [Badge("A LA SALIDA DE SABINE PASS", 0.3, None)])
    PF(739.79, 3628835656, "INSTALACIONES ENORMES QUE ENFRÍAN EL GAS HASTA VOLVERLO LÍQUIDO", "Planta de gas natural licuado, Sabine Pass", m="in", size=46)
    T(743.75, "lngship", 0, "Y LO CARGAN EN BARCOS GIGANTES RUMBO A MEDIO MUNDO", size=52)
    MAP(747.27, "h8_sp", [(0, -93.93, 29.77, 1.15), (3.7, -93.93, 29.775, 1.2)],
        [R(OLD_LNG, 0.1, 1.0, (200, 200, 200), 8), LAB((-93.972, 29.778), "TRAZADO VIEJO", 0.8, 34), PIN((-93.925, 29.778), "", 1.2, color=ORANGE)],
        [Badge("NOVIEMBRE DE 2019", 0.3, None)])
    MAP(751.03, "h8_sp", [(0, -93.93, 29.775, 1.2), (5.3, -93.935, 29.78, 1.25)],
        [R(OLD_LNG, 0.0, 0.05, (190, 190, 190), 6, 14), R([p for p in E_NORTH if 29.745 < p[1] < 29.81], 0.3, 1.6, YELLOW, 9),
         LAB((-93.985, 29.785), "≈ 3,5 MILLAS NUEVAS", 1.6, 40, YELLOW), PIN((-93.925, 29.778), "PORT ARTHUR LNG", 2.4, "r", 34, ORANGE)],
        [Badge("ESQUEMA · EL DESVÍO", 0.3, None)], tr=None)
    CNT(756.33, kb(F(55350982859), "in"), 0, 140, "≈ {:.0f} M$", "COSTÓ EL DESVÍO", size=190,
        extra=[Caption("Construcción de una planta de GNL junto a Sabine Pass", FC(55350982859), 0.3)])
    PF(758.69, 55351184760, "ESE DINERO LO PUSO LA PROPIA EMPRESA", "Construcción de una planta de GNL junto a Sabine Pass", m="up", size=56)
    PF(760.73, 55350923483, "EN AÑO Y MEDIO HIZO LA CARRETERA NUEVA… Y SE LA REGALÓ A TEXAS", "Construcción de una planta de GNL junto a Sabine Pass",
       m="in", size=48)
    T(765.51, "sandroad", 0, "A UNAS MILLAS DE AHÍ, EL TRAMO ROTO SEGUÍA EN LA ARENA", size=52)
    PL(769.07, "26646", "ESAS PLANTAS CAMBIARON ALGO MÁS", HS + " · entre Port Arthur y Sabine Pass", g="doc", size=60, fb=C("lngtank", 0))
    T(771.23, "shrimp", 2, "SABINE PASS YA NO ERA SOLO UN PUEBLO DE CAMARONEROS", size=52)
    PF(774.39, 55350982669, "AHORA TENÍA AL LADO ALGUNAS DE LAS PLANTAS DE GAS MÁS GRANDES DEL PAÍS",
       "Construcción de una planta de GNL junto a Sabine Pass", m="up", size=46)
    MAP(778.43, "h8_sp", [(0, -93.90, 29.76, 1.0), (2.9, -93.91, 29.77, 0.97)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), PIN("h8_lng", "", 0.0, color=ORANGE), R(E_NORTH[::-1], 0.2, 1.6, YELLOW, 9),
         R(E_BEACH, 0.0, 0.3, RED_, 7)], [Badge("Y UNA SOLA CARRETERA PARA ENTRAR Y SALIR", 0.3, None)])
    T(781.27, "fire", 0, "VERANO DE 2023: GRANDES INCENDIOS EN EL HUMEDAL", size=54)
    MAP(786.65, "h8_loc", [(0, -93.95, 29.78, 1.4), (1.9, -93.95, 29.78, 1.45)],
        [dict(type="poly", pts=[(-94.05, 29.74), (-93.975, 29.745), (-93.962, 29.81), (-94.05, 29.82)], t0=0.1, fill=ORANGE, color=ORANGE, alpha=0.35),
         R(E_NORTH[::-1], 0.0, 0.5, YELLOW, 9), LAB((-94.01, 29.78), "HUMEDAL EN LLAMAS", 0.3, 40, ORANGE)],
        [Badge("COMPLICARON LA ÚNICA SALIDA", 0.2, None)])
    T(788.51, "lngtank", 0, "EL DIRECTOR DEL PUERTO DE SABINE PASS LO DIJO CLARO", size=52)
    CARD(791.59, [("«NECESITAMOS OTRA SALIDA»", 90, YELLOW, 0.4, 0.1), ("NO UNA SOLA ENTRADA", 66, WHITE, 0.56, 1.4),
                  ("Y UNA SOLA SALIDA", 66, WHITE, 0.67, 2.4)])
    T(796.33, "skygrey", 4, "AHÍ ESTÁ EL MISTERIO DE VERDAD", size=66)
    G(798.57, G23.money_pass, n=2)
    MAP(803.47, "h8_loc", [(0, -94.22, 29.62, 0.95), (2.3, -94.22, 29.62, 1.0)],
        [R(CLOSED, 0.1, 1.2, RED_, 9), LAB((-94.22, 29.70), "¿POR QUÉ NADIE LO PUSO EN ESTAS 20 MILLAS?", 0.6, 40, YELLOW)], tr=None)
    Vt(805.77, C("cracked", 3), "NI UN DÓLAR LLEGÓ AL ASFALTO DE ESE TRAMO", size=56)
    T(807.83, "waves", 5, "Y NO FUE LA ÚLTIMA VEZ QUE SE HABLÓ DE DINERO EN ESA PLAYA", size=50)

    # ============================== LA REUNIÓN Y LA PLAYA NUEVA (811.8 - 963.0)
    add(811.75, *portada("LA REUNIÓN", C("cafeteria", 1), "JULIO DE 2023", "PRIMERO, EN FORMA DE CIFRA"), tr="flash", td=0.2, tex=CLEAN)
    G(813.81, G4.calendar, cards=[("27", "JULIO DE 2023", "JUEVES", 0.2, RED_)])
    T(816.55, "cafeteria", 0, "LA CAFETERÍA DE LA ESCUELA DE SABINE PASS SE LLENÓ", size=52)
    T(819.35, "lngship", 1, "LA REUNIÓN LA HABÍA CONVOCADO LA AUTORIDAD DEL PUERTO", size=52)
    T(822.47, "endroad", 3, "UN SOLO TEMA: VOLVER A ABRIR LA CARRETERA DE LA PLAYA", size=52)
    T(826.23, "shrimp", 3, "VECINOS, PESCADORES, GENTE DEL CONDADO Y DEL PUERTO", size=52)
    G(830.35, G23.dike)
    G(834.51, G9.count_up, value=150, title="UN DIQUE CON LA CARRETERA ENCIMA · 20 MILLAS", unit="MILLONES DE DÓLARES", prefix="CASI ")
    Vt(840.01, C("money", 3), "POR FIN, HABÍA UN PRECIO", size=72)
    G(842.13, G23.per_mile)
    T(849.35, "dunes", 1, "LA CARRETERA DE LA PLAYA SALÍA CINCO VECES MÁS BARATA", size=52)
    T(852.25, "cracked", 4, "AÚN ASÍ, NADIE LA PAGABA", size=72, col=RED_)
    T(854.41, "lngtank", 1, "EL DIRECTOR DEL PUERTO EXPLICÓ CUÁL ERA EL PRIMER PASO", size=52)
    MAP(858.37, "h8_loc", [(0, -94.20, 29.64, 0.95), (3.5, -94.22, 29.64, 1.0)],
        [dict(type="poly", pts=REFUGE, t0=0.1), R(CLOSED, 0.4, 1.2, RED_, 7),
         LAB((-94.22, 29.71), "PERMISO FEDERAL PARA PASAR POR EL REFUGIO", 1.0, 38, GREEN_)], [Badge("EL PRIMER PASO", 0.3, None)])
    G(861.91, G23.years, y0=1989, y1=2023, title="34 AÑOS DESPUÉS DEL CIERRE", sub="EL PRIMER OBSTÁCULO SEGUÍA SIENDO EL MISMO", step=0.06)
    T(866.41, "gator", 4, "EL VECINO DE LOS CAIMANES", size=70)
    P(868.21, U("dGyYDAMz7Uo"), "NO BUSCABAN SOLO UNA SALIDA", m="r", size=62)
    T(869.97, "marshair", 2, "PROTEGER EL REFUGIO, QUE SE ESTABA LLENANDO DE AGUA SALADA", size=50)
    PF(874.23, 41688264760, "IR A SU PROPIA PLAYA SIN DAR LA VUELTA HASTA OTRA", "Sea Rim State Park, Texas", m="in", size=52)
    add(879.77, DOC(["DEPARTAMENTO DE CARRETERAS DE TEXAS", "", "HIGHWAY 87 · TRAMO DE LA PLAYA", "",
                                        "DE MOMENTO, ESA CONEXIÓN", "NO ESTÁ EN NUESTROS PLANES"], 9.0), [], tex=GFX)
    CARD(885.09, [("«NO ESTÁ", 120, WHITE, 0.42, 0.1), ("EN SUS PLANES»", 120, RED_, 0.58, 0.5)])
    add(888.47, cus(G4.calendar, cards=[("AGO", "2023", "EL PUERTO PIDE FONDOS PARA ESTUDIARLA", 0.2, RED_)]), [Stamp("SIN RESPUESTA", 4.8, RED_, (0.76, 0.3), -10, 100)], tex=GFX)
    MAP(895.05, "h8_loc", [(0, -94.20, 29.64, 0.95), (6.0, -94.25, 29.62, 1.0)],
        [PIN("h8_searim", "PARQUE ESTATAL", 0.2, "r", 34), R(CLOSED, 0.6, 2.4, YELLOW, 8, 16), PIN("h8_high", "HIGH ISLAND", 3.0, "l", 34)],
        [Badge("NOVIEMBRE: EL PUERTO INSISTE", 0.3, None)])
    T(901.19, "sunset", 0, "DESDE ENTONCES, SILENCIO", size=80)
    P(903.51, U("OyrD_TibUQg"), "MIENTRAS TANTO, A POCAS MILLAS DE ESA ESCUELA…", m="l", size=54)
    T(906.49, "dunes", 2, "…PASABA ALGO QUE PARECÍA HECHO A PROPÓSITO", size=54)
    PF(909.59, 6978524960, "DESDE FINALES DE 2021, UNAS DRAGAS SACARON ARENA DEL FONDO DEL MAR", "Draga en la bahía de Galveston · imagen ilustrativa", m="in", size=48)
    T(913.81, "waves", 6, "Y LA BOMBEARON HASTA LA ORILLA", size=66)
    G(917.17, G23.trucks)
    MAP(921.89, "h8_loc", [(0, -94.22, 29.62, 0.95), (8.5, -94.20, 29.63, 1.02)],
        [R(CLOSED, 0.0, 0.6, RED_, 6), dict(type="band", path=CLOSED[:44], t0=0.8, draw=3.2, color=(240, 214, 150), width=34, alpha=0.55),
         LAB((-94.20, 29.71), "MÁS DE 14 DE ESAS 20 MILLAS", 2.6, 40, YELLOW), LAB((-94.22, 29.56), "SOBRE LA MISMA ORILLA", 4.6, 36)],
        [Badge("PLAYA Y DUNAS NUEVAS", 0.3, None)])
    PN(930.47, "AFRC2018-0287-235", "LA MAYOR RESTAURACIÓN DE PLAYA QUE SE HA HECHO EN TEXAS", "La costa de Texas desde el aire", m="in", size=48)
    CARD(933.35, [("2025", 180, YELLOW, 0.4, 0.1), ("UNO DE LOS PREMIOS NACIONALES", 62, WHITE, 0.58, 0.6),
                  ("A LAS MEJORES PLAYAS RESTAURADAS", 56, WHITE, 0.68, 1.2)])
    G(938.79, G23.money_pass, n=3)
    Vt(942.57, V("mk_18261", None, 0.0), "DE DÓNDE SALIÓ ESE DINERO ES LA CLAVE", size=60)
    T(945.57, "drive", 1, "HOY SALES DE SABINE PASS HACIA EL OESTE", size=58)
    PF(947.65, 9476308678, "Y LA PLAYA ESTÁ MEJOR QUE EN DÉCADAS", "McFaddin Beach, Texas", m="in", size=58)
    T(950.29, "dunes", 3, "ANCHA, ALTA, CON DUNAS NUEVAS", size=66)
    T(952.77, "waves", 1, "DE LA CARRETERA CASI NO QUEDA RASTRO", size=62, start=8.0)
    T(955.97, "dunes", 4, "SOLO ARENA NUEVA…", size=72)
    P(959.11, U("fClNK-MIz_E"), "…Y UN PEDAZO DE ASFALTO VIEJO QUE SE RESISTE A DESAPARECER", m="in", size=50)

    # ============================== FINAL (963.0 - 1038.7)
    T(962.91, "sunset", 1, "LLEGASTE MÁS LEJOS QUE CUALQUIER CARRO EN ESA PLAYA DESDE 1989", size=50)
    add(967.51, C("sunset", 2), [Darken(0.45), FnOverlay(G2.subscribe), big("VÍAS OLVIDADAS", 0.2, 0.14, 62, YELLOW)], tex=CLEAN)
    CARD(971.45, [("Y AHORA SÍ", 110, WHITE, 0.42, 0.1), ("LA GRAN PREGUNTA", 90, YELLOW, 0.58, 0.6)])
    q3(973.59, kb(F(9476308678), "in", "dark"), badge="LA GRAN PREGUNTA")
    G(976.55, G23.owners)
    T(979.99, "dunes", 5, "LA PLAYA SE REHÍZO PARA FRENAR EL MAR…", size=58)
    T(982.4, "marshair", 3, "…Y EL AGUA SALADA QUE SE COMÍA EL REFUGIO", size=56)
    T(985.69, "dunes", 6, "SE PAGÓ CON FONDOS PARA LA COSTA Y LA NATURALEZA", size=54)
    T(988.79, "rig", 0, "MULTAS POR EL DERRAME DEL DEEPWATER HORIZON", size=54)
    PN(992.0, "PIA13099", "2010", "La mancha de petróleo del Golfo vista por un satélite de la NASA, mayo de 2010", m="in", col=YELLOW, size=110)
    T(994.79, "dunes", 7, "PARA REPARAR LO QUE EL PETRÓLEO DAÑÓ", size=58)
    CARD(998.41, [("ARENA", 110, WHITE, 0.34, 0.1), ("DUNAS", 110, WHITE, 0.5, 0.6), ("HUMEDALES", 110, GREEN_, 0.66, 1.2)])
    T(1000.99, "cracked", 5, "NO PARA ASFALTO", size=96, col=RED_)
    PF(1002.43, 55350982859, "EL DESVÍO LO PAGÓ LA EMPRESA, PORQUE LA VIEJA LE ESTORBABA", "Construcción de una planta de GNL junto a Sabine Pass",
       m="out", size=46)
    PF(1007.29, 4201607107, "BOLÍVAR SE LEVANTÓ PORQUE POR AHÍ PASA GENTE TODOS LOS DÍAS", "Faro de Bolívar, península de Bolívar", m="r", size=46)
    MAP(1011.21, "h8_loc", [(0, -93.94, 29.74, 1.4), (5.0, -93.97, 29.72, 1.3)],
        [PIN("h8_sabine", "SABINE PASS", 0.0, "r", 32), R(E_NORTH[::-1], 0.0, 0.4, YELLOW, 8), R(E_BEACH, 0.4, 1.8, (200, 200, 200), 8, 16),
         LAB((-93.99, 29.775), "PARA EL DÍA QUE HICIERA FALTA ESCAPAR", 2.2, 36)], [Badge("SOLO SERVÍA DE PUERTA DE ATRÁS", 0.3, None)])
    G(1016.37, G23.owners, t0=-3.0)
    add(1019.13, DOC(["AÑOS 90", "", "HIGHWAY 87 · TRAMO DE LA PLAYA", "", "LE FALTÓ:", "UN PERMISO"], 9.0), [], tex=GFX)
    T(1021.51, "cracked", 6, "HOY LE FALTA UN DUEÑO", size=86, col=YELLOW)
    PF(1023.15, 41688264760, "LA PLAYA VOLVIÓ", "Sea Rim State Park, Texas", m="in", col=GREEN_, size=100)
    T(1024.49, "cracked", 1, "LA CARRETERA, NO", size=110, col=RED_)
    T(1026.05, "endroad", 0, "UN CAMINO NO MUERE CUANDO LO CIERRAN…", size=60)
    G(1028.27, G23.money_pass, n=3, final=True)
    add(1032.31, C("waves", 0, 4.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿PAGARÍAS CASI 150 MILLONES POR REABRIRLA…",
                                                                          line2="…O DEJARÍAS QUE SE LA QUEDE EL MAR?",
                                                                          cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _declutter(_notes(S))

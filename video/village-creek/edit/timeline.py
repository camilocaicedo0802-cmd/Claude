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
import gfx24 as G24
import gfx25 as G25
import gfx3 as G3
import gfx9 as G9
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1141.159184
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
# ------------------------------------------------------------------ Village Creek (Arlington, Texas) specifics
import json

F = lambda i: f"f_{i}.jpg"
U = lambda i: f"u_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
GREEN_ = (90, 200, 120)
CYAN_ = (120, 200, 240)
GREYC = (170, 170, 170)
CAP_LOC = "Library of Congress"
ILU = "Imagen ilustrativa"
CHRON = "Chronicling America · Library of Congress"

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
with open(os.path.join(ROOT, "assets", "map", "vc", "lines.json")) as _f:
    _LN = json.load(_f)
TP = [tuple(p) for p in _LN["tp"]]                  # Fort Worth -> Arlington -> Dallas (the old Texas & Pacific line)
TPN = [(x, y + 0.006) for x, y in TP]               # the interurban, drawn just north of the rails
LAKE = [tuple(p) for p in _LN["lake"]]
CREEK_HALF = [tuple(p) for p in _LN["creek_half"]]  # from the bridge, half a mile downstream (north)
CREEK_UP = [tuple(p) for p in _LN["creek_up"]]
_C = M.COORDS
_cut = min(range(len(TP)), key=lambda i: abs(TP[i][0] - _C["vc_cross"][0]))
TP_FW_CROSS = TP[:_cut + 1]
TP_CROSS_DAL = TP[_cut:]
_h = min(range(len(TP)), key=lambda i: abs(TP[i][0] - _C["vc_handley"][0]))
_a = min(range(len(TP)), key=lambda i: abs(TP[i][0] - _C["vc_arlington"][0]))
HANDLEY = tuple(TP[_h])
ARL_HANDLEY = [(x, y + 0.006) for x, y in TP[_h:_a + 1]]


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


def _dense(pts, n=80):
    """Many points along a polyline, so a dashed route keeps its dashes on every leg."""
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


POOL = {
    "creek": ["u_6TTwtcDX39U", "u_WcfXwwDFhAg", "u_XjtTctYGZMo", "u_p8snzzd96Wk", "u_sHGSy7rA05A", "u_vgW4vz6PWAI", "u_TUu32knAUpU",
              "u_JnjVjmA9fJ8", "u_CaYECIh2TpE", "u_KtnX4CuvXXk"],
    "flood": ["u_AEeZ1PtVshE", "u_FNZwttoLRSU", "u_TByVnyEo-ao", "u__vF8s1bzML8", "u_bPMvIn8MvXE", "u_jyn_JGU4HtQ"],
    "logs": ["u_0Z463Xg64d4", "u_Lfa4tnRFOE8", "u_dmHA1-1Yv94", "u_hruDXkYKNQE", "u_p1Q3FCgVo8U", "u_FdMcfjrQlkY", "u_WiKMQs0vReU"],
    "rain": ["u_8yt8kBuEqok", "u_GBkssTODNT0", "u_bI423DxLEYk", "u_tl8GM4dWXnM", "u_3xDmeFoaufk", "u_Nw_D8v79PM4", "u_SYTNO8auIQI",
             "u_txFEvS4mQQE", "u_uuc30gjaozE"],
    "storm": ["u_0bpget_fY8U", "u_qzaeFi_MQRU", "u_pSmG9_yxKbA", "u_FX5fT6mqjBg", "u_eukmV7hwmTo"],
    "track": ["u_Gko-PLWsEYA", "u_HVK8Hugo7CE", "u_WJ2FgcPxlSM", "u_ZKljY0B9Dyg", "u_f07Yb33ys2A", "u__-I1j5BPwmQ"],
    "spikes": ["u__VwkL9LVa-M", "u_8QZz0b3wsvE", "u_f4Jyy20IZ54"],
    "trestle": ["u_-XLoAB32uOI", "u_1Y5W0TOl3l0", "u_CPDpKvoqocQ", "u_QQ5EkvJYqUE", "u_xYsP8ZRDq8E"],
    "ftrestle": ["f_8610912355", "f_6112404831", "f_16324036658", "f_7006615635", "f_3386284658"],
    "walker": ["u_ala6HNJDuzM", "u_z3-TZfTSnv0"],
    "loco": ["u_CgXwuXIdQic", "u_BHs95lcSsbk", "u_8TnY_qIbf28"],
    "cab": ["u_tektbjMy82s"],
    "wheels": ["u_26IdqVyJ9Kw", "u_CfSE-yO-0bQ"],
    "steam": ["u_Rd-Nxg7Zd4I", "u_fE-UheAsalU", "u_xXlgOWLA2c4"],
    "stack": ["u_w149Fz1wIlM", "u_8ugL4UBc8qM"],
    "firewood": ["u_CqgbxNGsf6Y", "u_J2T8R_OXeYA", "u_VfJ600bfjdc", "u_lltlAtDZwAo", "u_r3PneqUsrls", "u_sOn6a2I--Hw"],
    "lantern": ["u_B5PGhF55FgU", "u_NP1S8vDnXfs", "u__wMNkHdjEts", "u_aPdUKy65qWE", "u_wtPwGXUvgXU"],
    "rope": ["u_DCLnygG4F6Y", "u_DK60tc0wdZo", "u_CUPrjOIWBJ8", "u_ViPtoNt4kz0", "u_ZtAjaJN-94U"],
    "mud": ["u_0NZybxVDI24", "u_jhjixIHT5cg", "u_n6LhF_9Rg6s", "u_Y40cu2rc_n4"],
    "boots": ["u_J34M8K1uqs4", "u_diAupqmZXPQ"],
    "safe": ["u_1AucbckEJWk", "u_lwoqEPMUOzo"],
    "watch": ["u_OshG1lLSNa4", "u_kFuIdETXrdc", "u_r-UaSYUqF9o"],
    "telegraph": ["u_k9rwcGU_NcY", "u_sJsFEnp_bfk"],
    "sleeper": ["u_JoWBGkGOtt8", "u_L4CTMwdR4jk", "u_ZY77hRuABac", "u_6dCJutednlI"],
    "rust": ["u_DHbw4hYyiu8", "u_FmeJ2pV6YsU", "u__oae519SCFE", "u_dCPiowNi0_I", "u_v3i1bZ-C13E"],
    "pipe": ["u_wfa32SYEwW0", "u_GBT1tlooLf4", "u_6uJTDNz6n0k", "u_LgYzxpFJQGw", "u_u8k7wJFAy90", "u_DZipOEa9axg"],
    "scrap": ["u_Ga_aQ9OaarI", "u_HGCqL-tRcac", "u_T8vNEq4IRqM", "u_e1RKLvWJk4I", "u_0tBBEPYqGco"],
    "shovel": ["u_2jPwtG5cZOA", "u_8iNmC7ZJFnY", "u_B-JJxUzeX3M", "u_DvQ3xYWObr8", "u_MNxynPJOFiM", "u_MPpXGi56Urs"],
    "dig": ["u_dBezr2Cy8j8", "u_MqrMV9id_oo", "u_ruXHIpgwfjE", "u_vdMPZzH2h3I"],
    "railwork": ["u_n3cZgObdlfM"],
    "crane": ["u_Mkwffn85uTE", "u_Tx8K4szXq5I", "u_XvNPUh6fWVk"],
    "dam": ["u_6uwOij502Mc", "u_7kcbcpQKESg", "u_BHqEYKV_z-o", "u_T6XNOLDPApg", "u_YRmHULJRJ10"],
    "drought": ["u_F7xMu-rXUNE", "u_TmETG2KY59M", "u_pCTu_3uxn1c"],
    "dallas": ["u_JliXJH8FJCM", "u_V6CQgi7Pgdc", "u_VI5zZE102T0", "u_XrvijafWAH8"],
    "fw": ["u_gDch16P1Omo"],
    "stadium": ["u_S-loLgsCLww", "u_DOicNPBVSHs", "u_LltQTIsNbT8"],
    "freight": ["u_6ZFP7QPU58w", "u_8sdYdrs_JNI", "u_DL6SP5cLRJ4", "u_63jZ-G8FgNg", "u_Erf9ow5IgwY", "u_GEdQ_JvjJzE", "u_Z3Orp08WNMk"],
    "metal": ["u_SNajAZYGkyY", "u_brsP25BuajE", "u_iQSpfpK4K_U", "u_z9-01IfO2g8"],
    "hotel": ["u_BAD-i0z5-9A"],
    "maps": ["u_AFB6S2kibuk", "u_RoDSZoVzBVs", "u_mU_xG4wNkKw", "u_q5NugQind8M", "u_rkFIIE9PxH0"],
    "news": ["u_5d8S0VTGvDo", "u_Dz_WKOrSnwE", "u_rvVhr2LngP4"],
    "avenue": ["u_umL9wZGcoGs", "u_V7m1odtCvOs", "u_vGNQYfsowW8"],
    "aerialmud": ["u_4wRaAhA_40w", "u_E7bBkE8uA60", "u_rixWRqnHUCs", "u_rudSildlac4", "u_upsIwdsJd5M", "u_vkQgb1lZZPQ"],
    "colorado": ["u_PDHUXqP2Mas", "u_BRlLn6Q6X-w", "u_DE9sCduRANc", "u_Fyh7Uq3c9-w"],
    "wreck": ["u_e0eHtnr7eeU", "u_4cpxpOCleHE"],
    "jupiter": ["np_cilindro", "np_vapor", "np_pasa", "np_lado119", "np_ruedas", "np_fogon", "np_bosque"],
}
NOTE = [("np_", ILU), ("mk_", ILU)]
# every Unsplash photo of a place is somewhere else: small 'imagen ilustrativa' line (objects excluded)
_NOT_PLACE = {"rope", "boots", "safe", "watch", "telegraph", "rust", "pipe", "shovel", "firewood", "lantern", "maps", "news",
              "spikes", "wheels", "steam"}
ILU_U = {n[2:] for k, v in POOL.items() if k not in _NOT_PLACE for n in v if n.startswith("u_")}
ILU_F = {n for k in ("ftrestle",) for n in POOL[k]}

_KBM = ("in", "l", "out", "r", "up", "punch", "down")


def _avail(n):
    if n.startswith(("u_", "f_", "n_", "l_", "g_", "w_", "ca_")):
        return os.path.exists(os.path.join(IMG, res(n + ".jpg")))
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0, m=None):
    L_ = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L_:
        MISSING.append(theme)
        return Solid("dark_grid")
    n = L_[k % len(L_)]
    if n.startswith(("u_", "f_", "n_", "l_", "g_", "w_")):
        return kb(n + ".jpg", m or _KBM[k % len(_KBM)], g)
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


def _room(S):
    """Framed pictures with a title on top get a smaller frame, so the title sits above it."""
    from gfx import BigText, Framed
    for sh in S:
        if isinstance(sh.base, Framed) and any(isinstance(o, BigText) and o.pos[1] < 0.12 for o in sh.ov):
            sh.base.box = (0.76, 0.68)
            sh.base.cyf = 0.51
    return S


def _notes(S):
    """Generic clips and stock stills get a small 'imagen ilustrativa' line unless the shot already has a caption."""
    from gfx import Caption
    for sh in S:
        b = sh.base
        p = os.path.basename(getattr(b, "path", "") or "")
        if any(isinstance(o, Caption) for o in sh.ov):
            continue
        if any(type(o).__name__ in ("Rich", "FnOverlay", "LowerThird") for o in sh.ov):
            continue
        if isinstance(b, Clip):
            for pre, txt in NOTE:
                if p.startswith(pre):
                    sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                    break
        elif p.startswith("u_") and p[2:-4] in ILU_U:
            sh.ov = list(sh.ov) + [Caption(ILU, None, 0.3)]
        elif p[:-4] in ILU_F:
            sh.ov = list(sh.ov) + [Caption(ILU, FC(p[2:-4]), 0.3)]
    return S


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
        """Flickr photo with its caption and licence credit."""
        P(t, F(i), txt, cap, FC(i), m=m, **kw)

    def PL(t, lid, txt, cap, col=WHITE, size=56, fb=None, extra=(), g="archival"):
        add(t, LC(lid, fb or C("trestle", 0), cap, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra),
            tex=ARCH if g == "archival" else CLEAN)

    def NEWS(t, f, txt, cap, sub=CHRON, col=WHITE, size=54):
        add(t, fr(f, None, "archival"), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + [Caption(cap, sub, 0.3)], tex=ARCH)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        lights = [o for o in extra if isinstance(o, FnOverlay)]
        rest = [o for o in extra if not isinstance(o, FnOverlay)]
        add(t, base, lights + ([big(txt, 0.0, y, size, col)] if txt else []) + rest, tr=tr, td=0.15 if tr else 0.0, tex=tex, post=post)

    def T(t, theme, k, txt, col=WHITE, size=62, start=0.0, g="doc", extra=(), tr=None, tex=CLEAN, m=None):
        """A shot from a theme pool (stock clip or photo) with a line of text."""
        Vt(t, C(theme, k, start, g, m=m), txt, col, size, extra=extra, tr=tr, tex=tex)

    def NAME(t, theme, k, name, role, txt=None, col=WHITE, size=60, start=0.0):
        """Name card over a picture without that person's face (we have no portraits)."""
        Vt(t, C(theme, k, start), txt or "", col, size, y=0.1, extra=[LowerThird(name, role, 0.3)])

    def G(t, fn, tr=None, **kw):
        add(t, cus(fn, **kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def S5(t, mode, tr=None, t0=0.3, ft=None, **kw):
        """A Village Creek cross-section scene (gfx25.section)."""
        add(t, cus(G25.section, mode=mode, t0=t0, ft=ft, kw=kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def PLAN(t, mode, t0=0.3, tr=None, **kw):
        add(t, cus(G25.plan, mode=mode, t0=t0, kw=kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CARD(t, lines, tr=None):
        add(t, *card(lines), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def Q(t0, text, hl, base, badge):
        add(t0, base, [Darken(0.6), Badge(badge, 0.2, None)] + question(text, hl, size=74), tr="glitch", td=0.3, tex=DARK)

    def q1(t0, base, badge="PREGUNTA 1"):
        Q(t0, "¿Dónde quedó la locomotora, si no estaba debajo de su propia chimenea?", ("locomotora,", "chimenea?"), base, badge)

    def q2(t0, base, badge="PREGUNTA 2"):
        Q(t0, "¿Y por qué el ferrocarril, que la tuvo delante dos veces, nunca la sacó?", ("dos", "veces,", "sacó?"), base, badge)

    def MAP(t, name, cams, layers, ov=(), tr="zoom"):
        add(t, mp(name, cams, layers), list(ov), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CNT(t, base, a, b, fmt, sub, size=170, y=0.44, extra=(), tex=CLEAN):
        add(t, base, [Darken(0.45), Counter(a, b, fmt, sub, 0.0, 0.8, (0.5, y), size)] + list(extra), tex=tex)

    def SUBS(t, base, line="VÍAS OLVIDADAS"):
        add(t, base, [Darken(0.45), FnOverlay(G2.subscribe), big(line, 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    def STAMP(t, base, word, txt=None, tex=CLEAN):
        add(t, base, [Darken(0.35), Stamp(word, 0.25, RED, (0.5, 0.46), -10, 130)] + ([big(txt, 0.1, 0.86, 58)] if txt else []), tex=tex)

    LOC_CROSS = (-97.152, 32.739)

    # ============================== INTRO (0 - 30): a cut every 1.5-2.5 s
    Vt(0.0, kb("l_98822.jpg", "punch", "archival"), "", tex=ARCH,
       extra=[Darken(0.25), rich("IMAGINA ENCONTRAR LA LOCOMOTORA QUE TODO UN PUEBLO BUSCA…", ("locomotora",), 0.1, step=0.09,
                                 y=0.84, size=70, maxw=0.86)])
    T(3.0, "dig", 0, "…Y DEJARLA AHÍ", size=82, col=YELLOW, m="punch")
    T(4.4, "shovel", 0, "NO LA SACAS", size=80, m="in")
    T(5.4, "telegraph", 0, "NO AVISAS A NADIE", size=78, m="l")
    T(6.7, "maps", 0, "NI MARCAS EL LUGAR", size=78, m="punch")
    MAP(8.3, "vc_us", [(0, -98.5, 33.8, 0.9), (2.3, -97.4, 32.9, 1.6)],
        [dict(type="state", name="Texas", t0=0.1, color=YELLOW, width=3), PIN("vc_cross", "VILLAGE CREEK", 1.2, "r", 40)],
        [Badge("TEXAS", 0.3, None)])
    MAP(10.6, "vc_close", [(0, -97.1774, 32.7311, 0.95), (2.3, -97.1774, 32.7311, 1.25)],
        [PIN("vc_cross", "VILLAGE CREEK", 0.4, "r", 44)], [Caption("Village Creek hoy · foto aérea NAIP", "USDA · dominio público", 0.3)])
    P(12.9, "l_04738.jpg", "MARZO DE 1885", "Locomotora de la época (1870) · Imagen ilustrativa", CAP_LOC, m="punch", g="archival",
      col=YELLOW, size=80)
    S5(15.0, "fall", ft=0.6, labels=False)
    T(17.4, "flood", 0, "Y AHÍ ABAJO SE QUEDÓ", size=72, m="in")
    MAP(19.78, "vc_air", [(0, -97.1768, 32.7330, 1.25), (2.6, -97.1765, 32.7345, 1.45)],
        [PIN("vc_cross", "EL PUENTE", 0.2, "l", 36), R(CREEK_HALF, 0.6, 1.6, CYAN_, 8),
         PIN(CREEK_HALF[-1], "MEDIA MILLA ARROYO ABAJO", 2.0, "r", 38, RED_)],
        [big("UN HOMBRE APARECIÓ MUERTO", 0.1, 0.09, 62)])
    G(22.6, G25.baggage, t0=-2.2)
    STAMP(24.6, kb("u_1AucbckEJWk.jpg", "in"), "NUNCA APARECIÓ")
    T(26.6, "metal", 0, "Y LA GENTE SE PUSO A BUSCAR", size=66)
    add(28.92, cus(G25.pit, phase="found", t0=0.2), [], tex=GFX)
    P(31.2, "u_wfa32SYEwW0.jpg", "TOCÓ LA CHIMENEA CON LAS MANOS", m="punch", size=66)
    add(33.4, cus(G25.pit, phase="deeper", t0=0.0), [], tex=GFX)
    # ---- from here on, one shot every 2.5-5 s
    CARD(36.88, [("LO MÁS RARO:", 120, YELLOW, 0.5, 0.0)])
    S5(39.4, "find1929", t0=0.1, title="LA MÁQUINA YA HABÍA APARECIDO", find="UNOS AÑOS ANTES", find_t=1.2)
    T(43.0, "railwork", 0, "OBREROS DEL PROPIO FERROCARRIL", size=62)
    CNT(47.06, C("rust", 0), 0, 36, "{:.0f}", "TONELADAS DE HIERRO", size=200)
    T(50.6, "mud", 0, "Y LAS DEJARON EN EL LODO", size=70, col=YELLOW)
    T(53.4, "shovel", 1, "LOS QUE LA BUSCARON, VOLVIERON SIN ELLA", size=58)
    S5(55.9, "find1929", t0=-3.0, title="LOS QUE LA ENCONTRARON…", find="…LA DEJARON AHÍ", left=None)
    q1(58.18, C("creek", 0, m="in"))
    q2(62.2, C("freight", 0, m="in"))
    add(67.22, kb("u_p8snzzd96Wk.jpg", "l", "doc"), [Darken(0.35, 0.0, 0.2), BigText("LA LOCOMOTORA", "serif", 112, WHITE, (0.5, 0.42), 0.1, None, "up"),
                                                   BigText("DE VILLAGE CREEK", "serif", 112, YELLOW, (0.5, 0.56), 0.3, None, "up"),
                                                   FnOverlay(_underline, y=0.66, t0=0.4), Caption(ILU, None, 0.4)], tr="flash", td=0.2, tex=CLEAN)
    MAP(71.6, "vc_reg", [(0, -97.06, 32.76, 0.85), (5.4, -97.06, 32.76, 0.95)],
        [R(TP, 0.3, 1.8, YELLOW, 6), PIN("vc_fw", "FORT WORTH", 0.4, "l", 40, WHITE), PIN("vc_dallas", "DALLAS", 0.9, "r", 40, WHITE),
         PIN("vc_arlington", "ARLINGTON", 1.6, "r", 44), PIN("vc_cross", "", 2.4, "r", 30, RED_)], [Badge("ARLINGTON, TEXAS", 0.3, None)])
    T(77.36, "stadium", 0, "VERANO DE 2026", size=78, col=YELLOW)
    T(80.6, "stadium", 1, "9 PARTIDOS DEL MUNDIAL", size=74)
    MAP(84.36, "vc_loc", [(0, -97.135, 32.741, 0.85), (4.0, -97.14, 32.741, 0.92)],
        [PIN("vc_stadium", "EL ESTADIO", 0.2, "r", 40, WHITE), R(_dense([_C["vc_stadium"], _C["vc_cross"]]), 0.8, 1.4, YELLOW, 5, dash=18),
         PIN("vc_cross", "WEST DIVISION STREET", 1.9, "l", 38), LAB((-97.135, 32.752), "UNAS 5 MILLAS", 1.4, 40, YELLOW)])
    T(88.4, "avenue", 0, "SEMÁFOROS, TALLERES Y GENTE CON PRISA", size=58)
    MAP(92.18, "vc_close", [(0, -97.1774, 32.7311, 0.9), (3.2, -97.1774, 32.7310, 1.35)],
        [PIN("vc_cross", "UN PUENTE DE TREN", 0.4, "r", 40)],
        [Caption("Village Creek y su puente · foto aérea NAIP", "USDA · dominio público", 0.3)])
    T(95.4, "flood", 1, "UN ARROYO CAFÉ QUE NO IMPRESIONA A NADIE", size=56)
    T(98.7, "freight", 1, "LOS TRENES DE CARGA LO SIGUEN CRUZANDO", size=58)
    S5(101.9, "today", ghost_t=0.6, title="EN ESE LODO, UNA LOCOMOTORA DE VAPOR", sub="MÁS DE 140 AÑOS", sub_t=2.6, labels=False)
    # ============================== EL PRIMER PUENTE
    add(105.98, *portada("EL PRIMER PUENTE", C("ftrestle", 1, m="in"), "1885", "DE MADERA, HECHO A LA CARRERA"),
        tr="flash", td=0.2, tex=CLEAN)
    S5(109.0, "bridge", t0=0.0)
    T(114.12, "watch", 0, "LO HICIERON A LA CARRERA", size=70)
    MAP(116.6, "vc_us", [(0, -96.6, 32.3, 1.25), (2.7, -96.4, 32.4, 1.35)],
        [dict(type="state", name="Texas", t0=0.0, color=YELLOW, width=3, alpha=0.6),
         R([_C["vc_marshall"], _C["vc_dallas"], _C["vc_fw"]], 0.3, 1.8, YELLOW, 7), PIN("vc_marshall", "MARSHALL", 0.2, "r", 34, WHITE),
         PIN("vc_fw", "FORT WORTH", 1.8, "l", 40)], [big("TEXAS LE PUSO UNA FECHA LÍMITE", 0.1, 0.09, 60)])
    T(119.38, "maps", 1, "SI NO LLEGABA A TIEMPO, PERDÍA LAS TIERRAS", size=56)
    CARD(122.2, [("SIN VÍA A TIEMPO:", 90, WHITE, 0.42, 0.0), ("SIN TIERRAS", 130, RED_, 0.58, 0.3)])
    PL(124.74, "99394", "LA VÍA LLEGÓ", "Tren sobre un puente de madera, 1889 · Imagen ilustrativa")
    T(127.7, "trestle", 0, "LO HECHO CON PRISA SE PAGA DESPUÉS", size=58)
    T(129.9, "trestle", 1, "A LOS 9 AÑOS YA PEDÍA ARREGLO", size=60, col=YELLOW)
    T(131.64, "ftrestle", 0, "EL PUENTE AVISÓ CON TIEMPO", size=62)
    T(135.3, "walker", 0, "LA TEXAS & PACIFIC TENÍA HOMBRES QUE CAMINABAN LA VÍA", size=50)
    T(139.0, "spikes", 0, "MILLA POR MILLA: RIELES, CLAVOS Y PUENTES", size=56)
    T(143.16, "lantern", 0, "UN TRABAJO QUE NADIE VE… HASTA QUE FALTA", size=56)
    S5(146.94, "rot")
    CARD(150.2, [("EL REPORTE:", 90, WHITE, 0.4, 0.0), ("INSEGURO", 150, RED_, 0.58, 0.2)])
    T(152.74, "track", 1, "HASTA AHÍ, TODO FUNCIONÓ COMO DEBÍA", size=58)
    T(155.6, "storm", 0, "PERO ERA LA PEOR SEMANA POSIBLE", size=62, col=YELLOW)
    # ============================== LA HUELGA
    NEWS(158.24, "ca_sun_18850313.jpg", "LES HABÍAN BAJADO EL SUELDO", "Periódico de marzo de 1885 sobre la huelga del ferrocarril")
    CARD(161.6, [("MARZO DE 1885", 80, YELLOW, 0.4, 0.0), ("HUELGA", 160, WHITE, 0.58, 0.2)])
    MAP(165.02, "vc_us", [(0, -95.8, 35.4, 0.95), (4.0, -96.0, 35.0, 1.05)],
        [dict(type="state", name="Kansas", t0=0.0, color=YELLOW, width=3, alpha=0.7), PIN("vc_parsons", "KANSAS", 0.3, "r", 38),
         R([_C["vc_parsons"], _C["vc_fw"]], 0.9, 1.6, RED_, 7), PIN("vc_fw", "FORT WORTH", 2.2, "l", 40, RED_)],
        [big("LA HUELGA LLEGÓ EN DÍAS", 0.1, 0.09, 60)])
    S5(169.52, "props")
    T(173.6, "ftrestle", 3, "PARA QUE AGUANTARA HASTA EL ARREGLO", size=56)
    S5(177.98, "props", t0=-1.6, days=True)
    T(180.6, "shovel", 2, "SOLTARON LAS HERRAMIENTAS Y SE FUERON CON LOS HUELGUISTAS", size=50)
    CARD(183.38, [("EL ARREGLO DE VERDAD", 90, WHITE, 0.42, 0.0), ("NUNCA LLEGÓ", 130, RED_, 0.58, 0.2)])
    T(186.6, "walker", 1, "SOLO QUEDABAN LOS QUE CAMINABAN LA VÍA", size=58)
    T(191.0, "track", 2, "LA COMPAÑÍA ANDABA CORTA DE DINERO", size=58)
    STAMP(193.6, kb("u_ala6HNJDuzM.jpg", "out"), "DESPEDIDOS")
    CARD(196.24, [("EL ÚNICO TRABAJO QUE HACÍA FALTA", 76, WHITE, 0.42, 0.0), ("LO ACABABAN DE QUITAR", 110, YELLOW, 0.58, 0.8)])
    # ============================== EL AGUA
    S5(201.26, "bridge", t0=0.0, title="A SOLAS CON EL AGUA")
    T(204.92, "creek", 2, "CASI SIEMPRE, UN ARROYO TRANQUILO", size=60)
    S5(207.8, "rise", hits=(0.82, 0.9, 0.95, 0.99))
    T(212.84, "logs", 0, "CADA TRONCO, UN GOLPE", size=74, col=YELLOW)
    S5(215.4, "rise", t0=-3.0, hits=(0.05, 0.25, 0.45, 0.65))
    S5(218.28, "morning", t0=0.2)
    S5(221.6, "morning", t0=-1.6)
    MAP(226.2, "vc_reg", [(0, -97.06, 32.76, 0.85), (3.8, -97.06, 32.76, 0.9)],
        [PIN("vc_fw", "FORT WORTH", 0.2, "l", 40), R(TP, 0.6, 2.6, YELLOW, 7, traffic=1, speed=260), PIN("vc_dallas", "DALLAS", 2.6, "r", 40, WHITE)],
        [big("UN TREN DE PASAJEROS, ESA MISMA MAÑANA", 0.1, 0.09, 56)])
    PL(230.0, "3b34302_L", "TEXAS & PACIFIC", "Tren de pasajeros del Texas & Pacific, Dallas, 1909", col=YELLOW)
    T(232.74, "freight", 2, "LA HUELGA TENÍA PARADA LA CARGA", size=60)
    T(235.3, "sleeper", 3, "PERO LA GENTE Y EL CORREO SEGUÍAN VIAJANDO", size=54)
    G(237.8, G25.consist, t0=0.2, step=1.1)
    T(242.6, "sleeper", 0, "OTRO PARA DAMAS Y UN COCHE CAMA", size=60)
    PL(245.96, "98822", "LA MÁQUINA 642", "Locomotora de la época, 1885-1889 · Imagen ilustrativa", col=YELLOW, size=66)
    T(248.6, "firewood", 0, "40 PIES DE HIERRO… A LEÑA", size=66)
    Vt(251.8, C("jupiter", 5, 2.0), "", extra=[LowerThird("HABECK", "EL FOGONERO", 0.3)])
    P(255.0, F(10572123974), "", None, extra=[LowerThird("LYMAN ROACH", "EL MAQUINISTA", 0.3),
      Caption("Cabina de una locomotora de la época (réplica) · Imagen ilustrativa", FC(10572123974), 0.3, None, 0.07)])
    CARD(258.26, [("LYMAN ROACH", 110, WHITE, 0.42, 0.0), ("UNOS 40 AÑOS", 80, YELLOW, 0.58, 0.3)])
    PL(260.6, "33769", "90 DÍAS PRISIONERO EN LA GUERRA CIVIL", "Prisión de la Guerra Civil (Andersonville, 1864) · Imagen ilustrativa")
    T(263.74, "rain", 0, "UN DOMINGO DE LLUVIA NO LO IBA A ASUSTAR", size=58)
    SUBS(266.76, C("jupiter", 0, 0.0), "ANTES DE SUBIRNOS A ESE TREN…")
    SUBS(269.76, C("jupiter", 2, 1.0), "EL BOLETO ES GRATIS")
    # ============================== EL DOMINGO 15 DE MARZO
    add(275.0, *portada("EN LA CABINA", C("cab", 0), "15 DE MARZO DE 1885", "EN EL LUGAR DE ROACH"), tr="flash", td=0.2, tex=CLEAN)
    T(278.74, "rain", 1, "LA LLUVIA TE PEGA EN LA CARA", size=64)
    T(281.4, "track", 0, "APENAS DISTINGUES LA VÍA", size=66)
    MAP(283.9, "vc_loc", [(0, -97.198, 32.737, 1.0), (4.2, -97.186, 32.733, 1.15)],
        [PIN(HANDLEY, "HANDLEY", 0.2, "t", 40, WHITE), R(TP[_h - 2:_cut + 1], 0.6, 2.4, YELLOW, 7, traffic=1, speed=120),
         PIN("vc_cross", "VILLAGE CREEK", 2.6, "r", 38)], [big("EL ÚLTIMO PUEBLITO… Y EMPIEZA LA BAJADA", 0.1, 0.09, 54)])
    S5(288.3, "approach", x0=-300, x1=200)
    CARD(292.22, [("A 12 MILLAS POR HORA", 80, YELLOW, 0.42, 0.0), ("UN CABALLO TE DEJARÍA ATRÁS", 90, WHITE, 0.58, 0.4)])
    T(294.6, "flood", 1, "TE ASOMAS POR LA VENTANILLA Y VES EL AGUA", size=56)
    PF(298.32, 5827531214, "CASI A LA ALTURA DE LOS RIELES", "Vía inundada en Kirbyville, Texas, 1913 · Imagen ilustrativa", g="archival")
    Vt(302.28, C("jupiter", 4, 1.0), "JALAS EL FRENO, LAS RUEDAS CHILLAN", size=58)
    T(305.4, "track", 3, "EL RIEL ESTÁ MOJADO… Y DETRÁS EMPUJAN 5 VAGONES", size=52)
    S5(308.92, "approach", x0=200, x1=430, speed=False, title="EL TREN SIGUE RESBALANDO")
    T(311.6, "trestle", 2, "VES ACERCARSE CADA VIGA", size=64)
    S5(314.34, "approach", x0=430, x1=640, speed=False, title="LAS RUEDAS PISAN EL PUENTE")
    T(316.9, "trestle", 3, "LA MADERA EMPIEZA A CRUJIR", size=66, col=YELLOW)
    S5(320.14, "fall", ft=0.9, labels=False)
    PL(323.6, "3a26340", "SE FUE AL ARROYO CON TODO Y LEÑA", "Otro puente que cedió: Big Walnut, Ohio, 1881 · Imagen ilustrativa")
    S5(326.06, "fall", ft=-3.0)
    S5(329.04, "fall", ft=-6.0, t0=0.0, cars=True, cars_at=(0.4, 99, 99), labels=False)
    S5(333.82, "fall", ft=-6.0, t0=0.0, cars=True, cars_at=(-1, 0.2, 99), labels=False)
    S5(338.56, "fall", ft=-6.0, t0=0.0, cars=True, cars_at=(-1, -1, 0.2), labels=False)
    T(342.6, "sleeper", 1, "LOS PASAJEROS: TEMBLANDO, PERO ILESOS", size=58)
    CARD(346.22, [("LOS DE ADELANTE", 100, WHITE, 0.42, 0.0), ("NO TUVIERON ESA SUERTE", 90, RED_, 0.58, 0.3)])
    # Roach's way out (one long path, cut on every step the voice names)
    S5(348.56, "escape", t0=0.0, path_d=17.5)
    S5(353.06, "escape", t0=-4.5, path_d=17.5)
    S5(358.64, "escape", t0=-10.08, path_d=17.5)
    S5(363.92, "escape", t0=-15.36, path_d=17.5)
    T(367.26, "flood", 2, "LOS PASAJEROS SE TIRARON AL AGUA Y LO JALARON", size=54)
    CARD(371.06, [("PIERNA ROTA · PULMÓN APLASTADO", 80, WHITE, 0.42, 0.0), ("NO ESPERABAN QUE VIVIERA", 90, RED_, 0.58, 2.5)])
    T(375.56, "lantern", 2, "EL JEFE DEL TREN CONTÓ A SU GENTE", size=60)
    G(379.48, G25.crew7, ok_at=(2.12, 2.6, 3.1, 3.6, 4.1))
    G(384.08, G25.crew7, ok_at=(-1, -1, -1, -1, -1), six_at=1.4, t0=-1, title="CON ROACH, YA ERAN SEIS")
    G(387.46, G25.crew7, ok_at=(-1, -1, -1, -1, -1), six_at=-1, miss_at=0.1, t0=-1, title="FALTABA HABECK, EL FOGONERO")
    T(390.62, "flood", 4, "REVISARON LA ORILLA Y VOLVIERON AL AGUA", size=58)
    MAP(393.5, "vc_air", [(0, -97.1768, 32.7330, 1.3), (5.0, -97.1765, 32.7345, 1.5)],
        [PIN("vc_cross", "EL PUENTE", 0.2, "l", 36), R(CREEK_HALF, 0.4, 2.2, CYAN_, 8),
         PIN(CREEK_HALF[-1], "MEDIA MILLA ARROYO ABAJO", 2.6, "r", 38, RED_)],
        [big("HABECK APARECIÓ AL DÍA SIGUIENTE", 0.1, 0.09, 60), Caption("Foto aérea NAIP", "USDA · dominio público", 0.3)])
    MAP(398.7, "vc_loc", [(0, -97.195, 32.736, 1.15), (3.3, -97.195, 32.737, 1.2)],
        [PIN("vc_cross", "EL ACCIDENTE", 0.2, "r", 38, RED_), R(TP[_h:_cut + 1][::-1], 0.4, 1.4, WHITE, 5, dash=14),
         PIN(HANDLEY, "HANDLEY", 1.4, "l", 40)], [big("HASTA HANDLEY, A PEDIR AYUDA", 0.1, 0.09, 60)])
    T(402.0, "telegraph", 1, "POR TELÉGRAFO: NO HABÍA OTRA FORMA", size=58)
    T(404.66, "sleeper", 2, "EL COCHE CAMA…", size=72)
    T(407.4, "sleeper", 0, "…SE CONVIRTIÓ EN ENFERMERÍA", size=66, col=YELLOW)
    MAP(410.08, "vc_reg", [(0, -97.2, 32.75, 1.2), (4.6, -97.22, 32.75, 1.25)],
        [PIN("vc_fw", "FORT WORTH", 0.2, "l", 40), R(TP_FW_CROSS, 0.4, 1.6, YELLOW, 7), PIN("vc_cross", "", 0.4, "r", 30, RED_),
         R(TP_FW_CROSS[::-1], 2.2, 1.6, RED_, 6, dash=16)], [big("EL TREN DE RESCATE: LOS HERIDOS, A FORT WORTH", 0.1, 0.09, 52)])
    MAP(415.22, "vc_reg", [(0, -97.07, 32.98, 0.55), (4.2, -97.07, 32.98, 0.56)],
        [PIN("vc_fw", "FORT WORTH", 0.1, "l", 36, WHITE), PIN("vc_denton", "DENTON", 0.8, "r", 40), PIN("vc_dallas", "DALLAS", 2.4, "r", 40, WHITE),
         R(_dense([_C["vc_fw"], _C["vc_denton"], _C["vc_dallas"]]), 0.4, 2.6, YELLOW, 6, dash=16)],
        [big("A DALLAS… DANDO TODA LA VUELTA POR DENTON", 0.1, 0.955, 46)])
    T(419.48, "watch", 1, "UN VIAJE DE UNA MAÑANA… DE UN DÍA ENTERO", size=56)
    PF(422.6, 32647791726, "Y AÚN ASÍ, LOS QUE MEJOR HABÍAN SALIDO", "Estación del Texas & Pacific en Gordon, Texas · Imagen ilustrativa", size=54)
    # ============================== EL MISMO DOMINGO
    CARD(425.24, [("ESA MISMA MAÑANA", 100, WHITE, 0.42, 0.0), ("EN OTRA CIUDAD", 110, YELLOW, 0.58, 0.4)])
    MAP(428.88, "vc_us", [(0, -93.6, 35.8, 0.95), (3.2, -92.2, 36.8, 1.15)],
        [PIN("vc_cross", "VILLAGE CREEK", 0.2, "l", 34, WHITE), PIN("vc_stl", "ST. LOUIS, MISSOURI", 0.8, "r", 42)],
        [big("LOS JEFES DE LA LÍNEA", 0.1, 0.09, 60)])
    CARD(432.12, [("REUNIDOS CON", 80, WHITE, 0.4, 0.0), ("DOS GOBERNADORES", 110, YELLOW, 0.56, 0.3)])
    CARD(435.74, [("EL SUELDO DE ANTES", 90, WHITE, 0.42, 0.0), ("Y QUE NO DESPIDIERAN A NADIE", 80, WHITE, 0.58, 2.2)])
    NEWS(440.34, "ca_sun_18850317.jpg", "ACEPTARON TODO", "Periódico del 17 de marzo de 1885: se arregla la huelga", col=YELLOW)
    G(442.06, G25.same_day)
    NEWS(447.18, "ca_nyt_18850316.jpg", "Y LLEGÓ LA NOTICIA DEL ACCIDENTE", "New-York Tribune, 16 de marzo de 1885")
    CNT(451.3, C("shovel", 3), 0, 60, "{:.0f}", "HUELGUISTAS DEJARON LA PROTESTA", size=200)
    T(454.6, "shovel", 4, "Y SE FUERON AL ARROYO A TRABAJAR", size=62)
    CNT(458.88, C("creek", 3), 0, 500, "{:.0f}", "PERSONAS EN LA ORILLA", size=200, extra=[big("MÁS DE", 0.0, 0.24, 64, YELLOW)])
    T(462.84, "rain", 2, "DE PIE BAJO LA LLUVIA", size=70)
    # ============================== SACAR UN TREN DEL AGUA
    T(467.32, "mud", 1, "NO IBA A SER FÁCIL", size=74)
    T(470.16, "mud", 2, "PARA JALAR ESO SE USABAN CABALLOS… PERO ERA PURO LODO", size=50)
    T(474.06, "mud", 3, "NO HABÍA MANERA DE ACERCARLOS", size=62)
    S5(477.72, "pull_cars")
    T(481.72, "rope", 0, "UN PASO, DESCANSO, OTRO PASO", size=64)
    S5(483.66, "pull_cars", t0=-1.0, line1="VARIOS DÍAS: UN VAGÓN…", line2="…Y LUEGO EL OTRO")
    S5(487.04, "pull_loco", line1="FALTABA LA MÁQUINA", line2="36 TONELADAS")
    T(491.92, "mud", 3, "EL FONDO, COMO ARENA MOVEDIZA", size=64)
    S5(495.06, "pull_loco", t0=-1.0)
    T(497.52, "boots", 1, "SACAS UNA BOTA DEL LODO… Y SE TE HUNDE LA OTRA", size=52)
    PL(500.7, "02225", "UNA LOCOMOTORA: LO MÁS CARO DE UN FERROCARRIL", "Locomotora de 1874 · Imagen ilustrativa", size=50)
    PL(503.96, "99404", "SE SACABA A COMO DIERA LUGAR", "Locomotora de 1873 · Imagen ilustrativa")
    S5(506.46, "pull_loco", t0=-1.0, line1="SE HUNDÍA MÁS CADA DÍA", line2="LA DIERON POR PERDIDA")
    # ============================== LA CAJA FUERTE
    CARD(510.72, [("Y HABÍA ALGO MÁS", 110, WHITE, 0.42, 0.0), ("QUE NO APARECÍA", 110, YELLOW, 0.58, 0.4)])
    T(512.86, "news", 0, "SEGÚN UNA CRÓNICA DE ARLINGTON", size=60)
    P(515.18, "u_1AucbckEJWk.jpg", "EN ESE TREN VIAJABA UNA CAJA FUERTE", m="in", size=58)
    G(518.02, G25.baggage)
    G(521.92, G25.baggage, t0=-1.0)
    T(524.82, "flood", 5, "EL EMPLEADO CAYÓ AL AGUA CON LOS DEMÁS", size=56)
    CARD(527.04, [("Y FUE EL ÚNICO", 100, WHITE, 0.42, 0.0), ("SIN UN RASGUÑO", 110, GREEN_, 0.58, 0.3)])
    S5(529.36, "pull_cars", t0=-1.0, line1="SACARON TAMBIÉN SU VAGÓN", line2=" ")
    STAMP(531.92, cus(G25.baggage, t0=-4.0), "NO APARECIÓ", tex=GFX)
    CARD(533.94, [("¿QUÉ LLEVABA ADENTRO?", 100, WHITE, 0.42, 0.0), ("LA CRÓNICA NO LO DICE", 90, YELLOW, 0.58, 1.0)])
    T(539.28, "metal", 1, "LA GENTE DEL PUEBLO SE METIÓ A BUSCARLA", size=56)
    T(541.44, "metal", 2, "Y LLEGARON CURIOSOS DE TODA LA REGIÓN", size=56)
    T(543.62, "creek", 4, "ASÍ EMPEZÓ LA BÚSQUEDA EN VILLAGE CREEK", size=56)
    S5(546.42, "tilt", zoom=True, title="CON LA MÁQUINA A LA VISTA DE TODOS")
    CARD(548.9, [("LOS DUEÑOS NUNCA LA RECUPERARON", 80, WHITE, 0.42, 0.0), ("SI ALGUIEN DIO CON ELLA, SE LO CALLÓ", 76, YELLOW, 0.58, 2.2)])
    # ============================== EL ASUNTO TERMINABA AHÍ
    S5(553.78, "bridge", t0=0.0, title="ABRIL DE 1885: PUENTE REPARADO")
    PL(556.52, "99394", "LOS TRENES VOLVÍAN A CRUZAR", "Tren sobre un puente de madera, 1889 · Imagen ilustrativa")
    CARD(558.7, [("PARA LA COMPAÑÍA", 90, WHITE, 0.42, 0.0), ("EL ASUNTO TERMINABA AHÍ", 100, YELLOW, 0.58, 0.4)])
    T(561.76, "news", 1, "ESE AÑO YA NO PUDO PAGAR SUS DEUDAS", size=58)
    S5(564.88, "tilt", zoom=True, title="¿GASTAR EN UNA LOCOMOTORA HUNDIDA?")
    CARD(568.52, [("ROACH SOBREVIVIÓ", 100, WHITE, 0.42, 0.0), ("Y VIVIÓ 30 AÑOS MÁS", 100, GREEN_, 0.58, 0.4)])
    T(572.46, "track", 4, "COJEANDO, Y SIN VOLVER A MANEJAR UN TREN", size=56)
    # ============================== LA MÁQUINA A LA VISTA
    add(575.5, *portada("LA MÁQUINA A LA VISTA", cus(G25.section, mode="tilt", t0=9.0, kw={"title": " "}), "1885 - 1912", "NO SE HABÍA IDO A NINGUNA PARTE"),
        tr="flash", td=0.2, tex=GFX)
    T(579.2, "drought", 0, "CUANDO EL ARROYO BAJABA, SE ASOMABA", size=58)
    S5(582.32, "tilt", zoom=True)
    T(585.28, "wreck", 0, "COMO UN BARCO QUE NO TERMINA DE HUNDIRSE", size=56)
    PL(587.5, "04738", "DEL AGUA SALÍA SU CHIMENEA", "Frente de una locomotora de la época (1870) · Imagen ilustrativa")
    T(590.62, "creek", 5, "LOS NIÑOS DE HANDLEY CRECIERON CON ELLA", size=56)
    PF(592.78, 27742566261, "DESDE 1902, UN TRANVÍA ELÉCTRICO", "Tranvía interurbano en Texas, principios del siglo XX · Imagen ilustrativa", g="archival")
    MAP(597.32, "vc_reg", [(0, -97.06, 32.76, 0.85), (3.6, -97.06, 32.76, 0.9)],
        [R(TP, 0.0, 0.1, YELLOW, 6), R(TPN, 0.3, 2.0, CYAN_, 6, traffic=2, speed=200), PIN("vc_fw", "FORT WORTH", 0.2, "l", 36, WHITE),
         PIN("vc_dallas", "DALLAS", 0.2, "r", 36, WHITE), LAB((-97.06, 32.80), "EL TRANVÍA", 1.0, 40, CYAN_), LAB((-97.06, 32.72), "EL TREN", 1.0, 40, YELLOW)],
        [big("CASI PEGADO A LAS VÍAS DEL TREN", 0.1, 0.09, 58)])
    MAP(601.06, "vc_loc", [(0, -97.16, 32.74, 0.9), (4.0, -97.16, 32.74, 0.95)],
        [PIN("vc_arlington", "ARLINGTON", 0.2, "r", 38, WHITE), R(ARL_HANDLEY[::-1], 0.5, 2.0, CYAN_, 7), PIN(HANDLEY, "HANDLEY", 2.2, "l", 38, WHITE),
         PIN("vc_cross", "", 0.2, "r", 28, YELLOW), LAB((-97.16, 32.76), "9 CENTAVOS", 1.4, 60, YELLOW)])
    S5(605.08, "tilt", interurban=True, title="LA LOCOMOTORA VENÍA INCLUIDA EN LA VISTA")
    NAME(608.28, "creek", 6, "WALTER DARR", "CRECIÓ EN HANDLEY")
    S5(612.0, "tilt", zoom=True, swimmer=True, title="1912: NADABA ALREDEDOR DE LA CHIMENEA", swim_label=" ")
    PF(615.7, 30101847343, "PARA ÉL, NO HABÍA NINGÚN MISTERIO", "Paseo al lago Erie, en Handley, por el tranvía Fort Worth-Dallas", g="archival", size=56)
    # ============================== EL LODO
    S5(620.28, "bury", years=(1912, 1925), title="HASTA QUE DEJÓ DE VERSE")
    T(624.46, "flood", 2, "CON CADA CRECIDA, MÁS LODO ENCIMA", size=60)
    S5(627.56, "bury", t0=-1.5, years=(1912, 1925), title="Y ELLA SEGUÍA BAJANDO POR SU PESO")
    T(629.62, "drought", 1, "UN VERANO, UN POCO MENOS… EL SIGUIENTE, OTRO POCO", size=52)
    S5(634.1, "bury", t0=-9.0, years=(1912, 1925), title="Y AL FINAL, YA NO SALÍA NADA")
    # ============================== 1929
    add(637.3, *portada("1929", C("railwork", 0), None, "EL FERROCARRIL VOLVIÓ AL CRUCE"), tr="flash", td=0.2, tex=CLEAN)
    S5(640.0, "find1929", t0=0.2, build_d=2.4, find_t=99, find=" ")
    T(645.62, "dig", 1, "HABÍA QUE TRABAJAR EN EL FONDO DEL ARROYO", size=56)
    S5(648.48, "find1929", t0=-2.0, find_t=2.4, title="SEGÚN LOS OBREROS…", find="…SE TOPARON CON LA MÁQUINA")
    CNT(652.78, C("rust", 1), 0, 44, "{:.0f}", "AÑOS SIN ELLA", size=200)
    CARD(655.52, [("Y AHORA LA TENÍA DELANTE", 90, WHITE, 0.42, 0.0), ("POR SEGUNDA VEZ", 120, YELLOW, 0.58, 0.3)])
    T(657.5, "railwork", 0, "HOMBRES, HERRAMIENTA Y UNA OBRA ABIERTA", size=56, m="out")
    CARD(661.32, [("LA MEJOR OPORTUNIDAD", 110, WHITE, 0.42, 0.0), ("QUE IBA A HABER NUNCA", 90, YELLOW, 0.58, 0.3)])
    S5(666.54, "find1929", t0=-3.0, find_t=0, title="AUN ASÍ, NO LA TOCARON", find="TERMINARON EL PUENTE Y SE FUERON")
    T(670.74, "news", 2, "NADIE DEJÓ ESCRITO POR QUÉ", size=64)
    T(673.42, "maps", 2, "NI MARCÓ EL LUGAR EN UN MAPA", size=64)
    CARD(675.7, [("EL QUE QUISO SACARLA", 100, WHITE, 0.42, 0.0), ("EMPEZÓ DE CERO", 120, YELLOW, 0.58, 0.3)])
    # ============================== STOCKMAN
    NAME(679.4, "shovel", 5, "CHARLES STOCKMAN", "JUBILADO DEL MISMO FERROCARRIL")
    CARD(683.5, [("SIETE AÑOS DESPUÉS", 110, YELLOW, 0.5, 0.0)])
    T(686.0, "shovel", 0, "SE PUSO A CAVAR HASTA QUE PEGÓ CONTRA ALGO DURO", size=52)
    add(690.0, cus(G25.pit, phase="found", t0=0.0), [], tex=GFX)
    P(695.34, "u_wfa32SYEwW0.jpg", "ERA LA CHIMENEA", m="punch", size=80, col=YELLOW)
    CARD(699.64, [("UNA CHIMENEA VA ENCIMA", 100, WHITE, 0.42, 0.0), ("DE UNA LOCOMOTORA", 100, YELLOW, 0.58, 2.0)])
    add(704.52, cus(G25.pit, phase="deeper", t0=2.28), [], tex=GFX)
    add(708.1, cus(G25.pit, phase="deeper", t0=-1.3), [], tex=GFX)
    q1(711.52, kb("u_wfa32SYEwW0.jpg", "out"), "LA PRIMERA PREGUNTA")
    # ============================== CORRIENTE ARRIBA
    PLAN(716.24, "stack", t0=-3.0, title="ESTABA CORRIENTE ARRIBA, DONDE CAYÓ")
    T(719.92, "creek", 7, "LOS VECINOS DE HANDLEY SE ACORDABAN", size=58)
    S5(724.06, "rust", zoom=True)
    T(727.46, "flood", 4, "LA CORRIENTE SE LA FUE LLEVANDO", size=62)
    S5(730.56, "tilt", zoom=True, title="LA MÁQUINA PESABA DEMASIADO", sub="Y SE QUEDÓ EN SU SITIO")
    S5(733.86, "bury", t0=-9.0, years=(1925, 1936), title="CADA VEZ MÁS HONDA")
    PLAN(736.84, "stack", t0=0.0, dig_t=1.2, back_t=99, title="STOCKMAN TUVO EL ÚNICO PEDAZO QUE SE MOVIÓ")
    PLAN(740.8, "stack", t0=-1.6, dig_t=0, back_t=1.6, title="LA PISTA SEÑALABA EL LUGAR EQUIVOCADO")
    T(744.22, "shovel", 3, "Y EL QUE BAJE HOY CON UNA PALA, PEOR", size=58)
    S5(748.18, "shift")
    S5(751.42, "shift", t0=-2.5)
    # ============================== ¿SE LA LLEVARON?
    CARD(756.2, [("UNA EXPLICACIÓN", 100, WHITE, 0.42, 0.0), ("MÁS SENCILLA", 120, YELLOW, 0.58, 0.3)])
    STAMP(760.52, kb("u_jhjixIHT5cg.jpg", "in"), "YA NO ESTABA")
    PL(763.16, "3f05676", "2ª GUERRA MUNDIAL: EL PAÍS JUNTABA HIERRO VIEJO", "Cartel de la campaña de chatarra, años 40", size=48)
    PL(766.8, "8c34149", "PARA FABRICAR BARCOS Y TANQUES", "Campaña de chatarra, Maine, 1942 · Imagen ilustrativa")
    CNT(769.64, C("rust", 2), 0, 36, "{:.0f}", "TONELADAS QUE NADIE RECLAMABA", size=200)
    NAME(773.12, "creek", 8, "PRUITT MEREDITH", "TENÍA UN NEGOCIO JUNTO AL PUENTE")
    T(777.38, "boots", 1, "VIO LLEGAR A UNOS HOMBRES QUE VENÍAN POR ELLA", size=54)
    T(780.14, "scrap", 1, "PARA VENDERLA COMO CHATARRA", size=64)
    CARD(782.86, [("SE RINDIERON", 120, WHITE, 0.42, 0.0), ("MUY PRONTO", 120, YELLOW, 0.58, 0.3)])
    T(784.7, "creek", 9, "MEREDITH SE QUEDÓ CON LA COSTUMBRE DE MIRAR EL AGUA", size=50)
    T(788.64, "news", 0, "LE CONTÓ A UN PERIÓDICO DE DALLAS…", size=60, m="out")
    CNT(791.6, C("creek", 0, m="out"), 0, 18, "{:.0f}", "AÑOS MIRANDO · NI UNA VEZ LA VIO", size=200)
    CARD(794.74, [("EN 18 AÑOS, NADA", 100, WHITE, 0.42, 0.0), ("ERA PARA SOSPECHAR", 110, YELLOW, 0.58, 1.0)])
    MAP(798.18, "vc_us", [(0, -100.5, 36.4, 0.95), (4.2, -101.0, 36.6, 1.0)],
        [PIN("vc_cross", "VILLAGE CREEK", 0.2, "r", 36, WHITE), PIN("vc_kiowa", "KIOWA CREEK · COLORADO", 1.0, "r", 40)],
        [big("YA HABÍA PASADO EN OTRO ARROYO", 0.1, 0.09, 58)])
    T(802.66, "colorado", 0, "OTRA LOCOMOTORA SE PERDIÓ EN UNA CRECIDA", size=56)
    T(805.76, "colorado", 1, "LA BUSCARON MÁS DE UN SIGLO", size=62)
    PL(807.94, "98818", "EL FERROCARRIL LA HABÍA SACADO SIN DECIR NADA", "Locomotora de la época · Imagen ilustrativa", size=48)
    Vt(812.1, C("jupiter", 2, 4.0), "Y LA PUSO A TRABAJAR OTRA VEZ", size=60)
    Q(814.32, "¿Y si aquí, después de aquella obra, hicieron lo mismo?", ("mismo?",), C("creek", 1, m="in"), "¿Y SI…?")
    # ============================== BARDIN
    NAME(817.66, "creek", 2, "BILL BARDIN", "95 AÑOS")
    S5(822.18, "pull_loco", t0=-1.0, line1="SU ABUELO JALÓ LAS CUERDAS", line2="EN 1885")
    PF(826.84, 27207028853, "BARDIN SE ACORDABA DEL TRANVÍA", "Interior de un tranvía interurbano de Texas · Imagen ilustrativa", g="archival")
    S5(830.0, "tilt", interurban=True, title="MÁS DE 30 AÑOS, CON LAS VENTANAS LLENAS")
    P(834.04, "u_1AucbckEJWk.jpg", "UNA CAJA FUERTE SE SACA DE NOCHE, SIN RUIDO", m="out", size=54)
    T(837.38, "crane", 0, "40 PIES DE LOCOMOTORA: GRÚAS Y CABLES", size=58)
    T(840.4, "aerialmud", 0, "POR UNA ORILLA DE LODO… Y MUCHOS DÍAS", size=58)
    S5(843.76, "tilt", interurban=True, title="«LOS DEL TRANVÍA LO HABRÍAN VISTO»")
    PF(848.22, 27742566261, "ESO VALÍA… MIENTRAS HUBO TRANVÍA", "Tranvía interurbano en Texas, principios del siglo XX · Imagen ilustrativa", g="archival", m="out", size=58)
    CARD(850.32, [("UN TESTIGO TODAVÍA MEJOR:", 80, WHITE, 0.42, 0.0), ("EL DUEÑO DE LA MÁQUINA", 100, YELLOW, 0.58, 1.6)])
    # ============================== 1955
    CNT(855.72, C("news", 2, m="in"), 1885, 1955, "{:.0f}", "70 AÑOS DESPUÉS DEL ACCIDENTE", size=190)
    G(859.6, G25.magazine, q_t=99)
    CARD(864.5, [("NI VENDIDA", 110, WHITE, 0.42, 0.0), ("NI DESAPARECIDA", 110, WHITE, 0.58, 0.4)])
    G(867.02, G25.magazine, t0=-0.6, q_t=0.2)
    CARD(871.66, [("COMO QUIEN HABLA DE UN MUEBLE VIEJO", 76, WHITE, 0.42, 0.0), ("QUE DEJÓ EN LA COCHERA", 100, YELLOW, 0.58, 1.6)])
    # ============================== LA REPRESA
    T(876.42, "creek", 3, "MIENTRAS TANTO, EL ARROYO TAMBIÉN CAMBIABA", size=54)
    T(879.12, "avenue", 1, "LA CIUDAD CRECÍA", size=72)
    T(881.52, "drought", 2, "Y NO LE ALCANZABA EL AGUA", size=66)
    MAP(884.4, "vc_loc", [(0, -97.19, 32.715, 1.0), (2.7, -97.19, 32.718, 1.05)],
        [dict(type="polys", polys=[LAKE], t0=0.2, fill=(70, 130, 200), color=(150, 200, 240), width=3, alpha=0.6),
         PIN("vc_dam", "LA REPRESA", 0.8, "r", 40), PIN("vc_cross", "EL CRUCE", 1.4, "r", 36, WHITE)],
        [big("MÁS ARRIBA DEL CRUCE", 0.1, 0.09, 60)])
    CARD(887.12, [("SE BURLARON DEL ALCALDE", 100, WHITE, 0.42, 0.0), ("¿UN LAGO DONDE NO LLUEVE?", 90, YELLOW, 0.58, 1.0)])
    G(890.66, G25.dam)
    T(896.0, "dam", 0, "LAS CRECIDAS SE QUEDAN DETRÁS DEL MURO", size=58)
    T(900.54, "creek", 4, "EL AGUA YA NO BAJA CON LA MISMA FUERZA", size=58)
    S5(905.7, "today", ghost_t=0.4, train=False, title="ALGUIEN TENÍA QUE IR POR ELLA")
    PF(908.92, 15649191064, "EL QUE MEJOR PODÍA: EL FERROCARRIL", "Locomotora del Texas & Pacific", size=58)
    CARD(911.78, [("LA MÁQUINA ERA SUYA", 100, WHITE, 0.42, 0.0), ("Y LA TUVO DELANTE DOS VECES", 86, YELLOW, 0.58, 1.3)])
    G(915.06, G25.magazine, t0=-2.0, q_t=0.0)
    Q(917.42, "¿Por qué nunca la sacó?", ("nunca",), C("creek", 0), "PREGUNTA 2")
    SUBS(918.8, C("shovel", 0), "ANTES DE AVERIGUARLO, UN FAVOR")
    SUBS(921.5, C("dig", 3), "¿LLEVAS TODO ESTE RATO CAVANDO CON NOSOTROS?")
    SUBS(924.92, C("pipe", 2), "MÁS HISTORIAS PARA DESENTERRAR")
    T(928.44, "crane", 1, "GRÚA… TODAVÍA NO TENEMOS", size=64)
    # ============================== EL HOTEL
    T(930.34, "crane", 2, "EL QUE SÍ PENSÓ EN LA GRÚA: UN EMPRESARIO", size=54)
    T(933.92, "hotel", 0, "UN HOTEL EN FORT WORTH…", size=66)
    T(936.6, "loco", 0, "…CON LA LOCOMOTORA EN LA ENTRADA", size=60)
    CNT(939.42, C("fw", 0), 0, 1000000, "${:,.0f}", "SE HABLABA DE UN MILLÓN DE DÓLARES", size=170)
    G(943.32, G25.hotel, t0=0.2, step=99)
    G(947.3, G25.hotel, t0=-1.0, step=1.2)
    S5(950.48, "undermine", title="UN SUELO QUE YA SE TRAGÓ UNA LOCOMOTORA")
    G(953.06, G25.hotel, t0=-2.0, step=1.0)
    T(956.6, "rust", 3, "36 TONELADAS DE HIERRO PODRIDO, SIN DESHACERSE EN EL AIRE", size=48)
    # ============================== LOS DUEÑOS
    G(960.0, G25.owners, step=1.6)
    G(963.04, G25.owners, t0=-1.6, step=1.6)
    G(965.46, G25.owners, t0=-3.3, step=1.6)
    G(968.22, G25.owners, t0=-4.4, step=1.6)
    NAME(973.94, "freight", 3, "UNION PACIFIC", "SU VOCERO")
    CARD(976.9, [("CADA CINCO AÑOS", 100, YELLOW, 0.42, 0.0), ("ALGUIEN QUIERE BAJAR A BUSCARLA", 80, WHITE, 0.58, 0.8)])
    S5(981.48, "today", ghost_t=0.3, train=False, title="«SE VA A QUEDAR PERDIDA»")
    T(984.58, "hotel", 0, "TUVO RAZÓN: EL HOTEL SE QUEDÓ EN NADA", size=60, m="out")
    CARD(989.54, [("EL DINERO NUNCA FUE", 100, WHITE, 0.42, 0.0), ("EL VERDADERO PROBLEMA", 100, YELLOW, 0.58, 0.4)])
    # ============================== TE TOCA A TI
    T(991.58, "metal", 3, "IMAGINA QUE HOY TE TOCA A TI", size=66)
    T(993.92, "shovel", 1, "TIENES EL MILLÓN… Y ALGO MEJOR QUE UNA PALA", size=54)
    NAME(997.26, "metal", 0, "UNIVERSIDAD DE TEXAS EN ARLINGTON", "UN INVESTIGADOR", txt="HARÍA FALTA UN MAGNETÓMETRO", size=58)
    PLAN(1001.9, "magnet", phase="walk", train=False)
    CARD(1004.86, [("NINGUNA NOTICIA DE QUE", 86, WHITE, 0.42, 0.0), ("ALGUIEN LO HAYA USADO AHÍ", 96, YELLOW, 0.58, 0.6)])
    T(1008.66, "metal", 1, "SERÍAS EL PRIMERO", size=72, col=YELLOW)
    PLAN(1010.46, "magnet", phase="noise")
    T(1015.52, "freight", 4, "RIELES, PUENTE… Y UN TREN DE CARGA DE UNA MILLA", size=54)
    PLAN(1019.86, "magnet", phase="walk")
    PLAN(1024.4, "magnet", phase="hit")
    CARD(1029.92, [("LA ENCONTRASTE", 120, YELLOW, 0.42, 0.0), ("SOLO TE FALTA EL PERMISO", 90, WHITE, 0.58, 0.8)])
    T(1033.02, "track", 5, "EL TERRENO ES DEL FERROCARRIL", size=64)
    PLAN(1037.28, "zones", z_at=(0.4, 99), eng_t=99)
    PLAN(1042.12, "zones", t0=0.0, z_at=(-2, 0.1), eng_t=99)
    T(1044.68, "dig", 3, "TÚ NO VIENES A ABRIR UN HOYITO", size=62)
    PLAN(1046.42, "zones", t0=0.0, z_at=(-2, -2), eng_t=0.2, title="VIENES A SACAR UNA MÁQUINA DE 40 PIES")
    T(1049.36, "maps", 3, "LLEVAS TU MAPA Y PONES EL DEDO EN EL PUNTO", size=54)
    CARD(1052.66, [("ALGUIEN MIRA TU DEDO…", 100, WHITE, 0.42, 0.0), ("…Y LO QUE HAY AL LADO", 100, YELLOW, 0.58, 1.6)])
    MAP(1057.48, "vc_close", [(0, -97.1774, 32.7311, 1.3), (5.0, -97.1774, 32.7311, 1.7)],
        [PIN("vc_cross", "EL PUENTE DE 1929", 0.2, "r", 44)], [Caption("Foto aérea NAIP", "USDA · dominio público", 0.3)])
    S5(1062.58, "today", ghost_t=99, title="CASI 100 AÑOS METIDO EN ESE LODO", train=False)
    T(1064.98, "freight", 5, "AGUANTANDO TRENES MUCHO MÁS PESADOS", size=58)
    CARD(1067.9, [("Y AHÍ SIGUE", 130, YELLOW, 0.5, 0.0)])
    # ============================== LA RESPUESTA
    q2(1069.46, C("freight", 6, m="in"))
    S5(1073.88, "pull_loco", t0=-1.0, line1="LA PRIMERA VEZ NO PUDO", line2="EL LODO NO LA SOLTÓ")
    S5(1077.6, "find1929", t0=-4.0, find_t=0, title="LA SEGUNDA, EN 1929, NO LE CONVENÍA", find=" ")
    S5(1081.66, "undermine", t0=-6.0, title="LO QUE TENÍA QUE CUIDAR ERA EL PUENTE")
    T(1085.32, "railwork", 0, "NO LO DEJARON ESCRITO… PERO ESTABAN AHÍ PARA ESO", size=50)
    S5(1089.2, "today", ghost_t=99, title="QUE EL SUELO NO SE VOLVIERA A ABRIR")
    PF(1092.68, 16114913650, "Y LA TEXAS & PACIFIC LO DIJO", "Locomotora del Texas & Pacific", size=60)
    CARD(1096.2, [("CUANDO LE HABLARON", 90, WHITE, 0.42, 0.0), ("DE DESENTERRAR LA MÁQUINA…", 90, YELLOW, 0.58, 0.8)])
    S5(1099.74, "undermine", t0=-0.2, title="«EXCAVAR PODÍA DEBILITAR EL PUENTE»")
    S5(1104.18, "today", ghost_t=1.2, title="ARRIBA, LOS TRENES QUE DAN DINERO", sub="ABAJO, UNA MÁQUINA QUE YA ERA VIEJA", sub_t=1.8)
    CARD(1109.76, [("LOS BUSCADORES VEN UN TESORO", 86, YELLOW, 0.42, 0.0), ("EL FERROCARRIL VE EL SUELO DE SU PUENTE", 76, WHITE, 0.58, 1.6)])
    S5(1114.34, "fall", ft=-3.0, title="UN PUENTE QUE NO AGUANTÓ LA TIRÓ AL ARROYO", labels=False)
    S5(1118.06, "today", ghost_t=0.2, train=False, title="EL PUENTE NUEVO NO LA DEJA SALIR", labels=True)
    T(1120.72, "avenue", 0, "SI PASAS POR WEST DIVISION STREET…", size=60, m="r")
    T(1123.3, "freight", 0, "…Y VES CRUZAR UN TREN", size=66)
    S5(1125.58, "today", ghost_t=0.1, title="ACUÉRDATE DE LA MÁQUINA QUE SIGUE ABAJO")
    S5(1127.96, "approach", x0=-400, x1=200, speed=False, title="SALIÓ DE FORT WORTH UN DOMINGO DE LLUVIA")
    CARD(1130.1, [("Y TODAVÍA", 110, WHITE, 0.42, 0.0), ("NO LLEGA A DALLAS", 120, YELLOW, 0.58, 0.3)])
    add(1131.92, kb("u_1AucbckEJWk.jpg", "in", "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="LA CAJA FUERTE: ¿SIGUE AHÍ ABAJO…",
                                                                                  line2="…O ALGUIEN SE LA LLEVÓ AQUEL DOMINGO?",
                                                                                  cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _room(_declutter(_notes(S)))

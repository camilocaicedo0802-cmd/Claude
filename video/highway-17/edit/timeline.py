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
import gfx3 as G3
import gfx9 as G9
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1095.314286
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
# ------------------------------------------------------------------ Highway 17 (Santa Cruz) specifics
import json

F = lambda i: f"f_{i}.jpg"
U = lambda i: f"u_{i}.jpg"
N = lambda i: f"n_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
GREEN_ = (90, 200, 120)
ORANGE = (236, 128, 40)
GREYC = (170, 170, 170)
CAP_LOC = "Library of Congress"
ILU = "Imagen ilustrativa"
HS = "Carol M. Highsmith · " + CAP_LOC
NASA = "NASA · dominio público"
USGS = "USGS · dominio público"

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
with open(os.path.join(ROOT, "assets", "map", "h7", "lines.json")) as _f:
    _LN = json.load(_f)
SR17 = [tuple(p) for p in _LN["sr17"]]          # Santa Cruz -> Los Gatos
SR9 = [tuple(p) for p in _LN["sr9"]]            # Santa Cruz -> Felton -> Boulder Creek -> Saratoga
OLD = [tuple(p) for p in _LN["old"]]            # Old Santa Cruz Highway
_SUM = min(range(len(SR17)), key=lambda i: (SR17[i][0] + 121.9851) ** 2 + (SR17[i][1] - 37.1455) ** 2)
SC_SIDE = SR17[:_SUM + 1]                        # Santa Cruz -> summit
SCL_SIDE = SR17[_SUM:]                           # summit -> Los Gatos (Santa Clara County)
_VS = min(range(len(SR17)), key=lambda i: (SR17[i][0] + 121.9876) ** 2 + (SR17[i][1] - 37.1475) ** 2)
VS_STRETCH = SR17[_SUM:_VS + 14]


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


def PIN(at, label, t0=0.5, side="r", size=36, color=YELLOW, t1=None):
    d = dict(type="pin", at=at, t0=t0, label=label, side=side, box=True, size=size, color=color)
    if t1 is not None:
        d["t1"] = t1
    return d


def LAB(at, text, t0=0.5, size=36, color=WHITE, dx=0, dy=0):
    return dict(type="label", at=at, text=text, t0=t0, size=size, box=True, color=color, dx=dx, dy=dy)


POOL = {
    "mtn": ["mk_41576", "mk_100233", "u_bBUqgCxaS5I", "u_jyhwh2QdSu4", "u_nywv7OwxcI0", "u_aF2lYHZoaH0", "u_hpIqBCxDbSg", "u_U9gAGyzcTcQ",
            "u_L0mccHawr6M", "u_NSpZxER5o6A", "u_kWLQs0Optl4", "u_JMGkA06zHZ4", "u_WHw8nXkvgME", "u_yFSATNC7aJg", "u_ViMgMcfRPHQ"],
    "aerial": ["mk_52438", "mk_52428", "mk_52436", "mk_44289", "mk_41537", "u_7m-Dt6NwCnI", "u_j3InYyRMPOA", "u_iYw4K_akX_U"],
    "barrier": ["u_G94_Z-y0Sxs", "u_v7DXSNSXfU4", "u_DvHQXCvBkNo", "u_ufVNjSYGS-o", "u_PpSUYbMma3c", "u_yKorXIa9iZ0", "u_7_gyPpGKOUI",
                "u_WmTf0D3Vmf8", "u_1kK9vOsQKP0", "u_A2OunXbbsIE"],
    "marks": ["u_fFSum8_ZOLY", "u_EnXPuWXXMpg", "u_4BL4XItibWM", "u_vE_VYtb7arI", "u_FCwDjs1bQlw"],
    "crash": ["u_CSkriQWeTVs", "u_469n0Bm3rbU", "u_kE__1vnDxg4", "u_RzVENp1UbRc", "u_8NC2d8Y9VlU", "u_Tn9mxVvKL8g", "u_UUGaMVsD63A",
              "u_ClmRtzGBFtU", "u_V8Dr937YnFo", "u_WM5WRBI-EZ8", "u_YH1KID3mTpY", "u_Q-DTN8TZtc4", "u_ic8V3A59gpg", "u_JGfg86P-fAg"],
    "traffic": ["mk_99", "u_OKkb2btfl1E", "u_7xfqSh_KdKU", "u_1jtExSGqIOE", "u_coFDSpl9DA8", "u_Lq5dPcAa4Do", "u_FghiLbLyM68", "u_aNzWFLYyC70"],
    "brake": ["u_R7nSPG8edVI", "u_toaX1dyZjcA", "u_Jk3-Uhdwjcs", "u_mmar_Xs8_mk", "u_qa1S3phlObs", "u_jViepQKl01Q", "u_yuNWHajF8Po"],
    "tailrain": ["u_QwI4wUnxRDI", "u_ZeLAbIv3Zxk", "u_wjC2TQ4KFRo", "u_-EIltZtxLw"],
    "wind": ["u_qCv08TYqrA4", "u_-WMnuhSK7w4", "u_ejG09ilWXFQ", "u_2_vDHAj1M2c", "u__1JMCwNjDbY", "u_WQNarEobokU", "u_cvXH7usrhLA",
             "u_DIJONaY5dLQ", "u_2m6GjKScw20", "u_gIjmCMd9AKk", "u_2Dm1YZA8bL8", "u_K0khFvzA2Iw", "u_Rn-nSsr0mh0"],
    "drain": ["u_rxm_S9XmK-Y", "u_iWyoHez-tng", "u_ymClijdfDH0", "u_GNmI08TffNA", "u_4FfvkEcSA-4", "u_6I8RKhtyH-I", "u_VC29UOTYecs",
              "u_bzqyrjcMPNE", "u_Y6NgIdG-vqU", "u_fAY23tIiA40", "u_NYFUVvKYAdI"],
    "nlights": ["mk_34559", "mk_44683", "mk_42046", "mk_4240", "mk_44673", "u_7eU_C5M5G8w", "u_jbh1-Yr0uVM", "u_mIf2RrliCcs", "u_0hnMa9K7pW8",
                "u_I38V31V2DpE", "u_-zz-N9wWETQ", "u_6M3OHiaaDMk", "u_r5wobcVOra0"],
    "fog": ["mk_1919", "u_Wa7n0RT3I_8", "u_m3vPvRTNrMs", "u_BSMx7Tudo5I", "u__v6mhdOK2g0", "u_qI5XixBb6TU", "u_XqIVNBrpJzl", "u_G7d3ncz8SSs",
            "u_HxSZuaISIk4", "u_Xalc6t_aW6A", "u_oIw0cp3VJV4"],
    "jam": ["u_5d2QJl88QbI", "u_k31z3VDAOFQ", "u_BqQDTFTveOQ", "u_QornYslIEDo", "u_pjp85NnovA0", "u_1OHipPWSZbs", "u_Xbh_OGLRfUM",
            "u_XC_L00hjUww", "u_PB4qGlCJ0aA", "u_iqtYRbimYjQ"],
    "coffee": ["u_OY0t_l44Fa8", "u_PAoOdw3Wjy0", "u_2OxNrQmyQao", "u_8BzFJDl0rR0", "u_pWc80s3YaIM", "mk_43252"],
    "termo": ["u__zw8e4pVLKI"],
    "sv": ["mk_49798", "mk_49849", "u_87-z5bW4ihk", "u_8hm33SsYFPU", "u_-Ey_0PMz900", "u_ExuB2Lo9cuw", "u_syjMwInDTHI", "u_mn89fXEo310",
           "u_NCo8mVJ8eUQ"],
    "sj": ["u_F3V8LOjJMYc", "u_H5IKRVgJrGE", "u_aU6nifRPbIU", "u_qpJtGd4um48", "u_dUcvEpIgm5c"],
    "losgatos": ["u_XTJAamLXg1U", "u_bvhS8IQOgl8", "u_EkTB93xSN3E", "u_kFR-mCvL9e8", "u_19EovF6yGWk"],
    "boardwalk": ["u_FaY2MPlc5W0", "u_q5QHJ5LQFNk", "u_9qqJ3bkwln0", "u_BElFxyXL1ns", "u_d8aTCRJpdbw", "u_-WkMdYftaA8", "u_w5nLuPprDvw",
                  "u_sqMZWvBPL-Y"],
    "scbeach": ["mk_1002", "mk_1951", "u_2qhzCOKH3sI", "u_P5tiHzhZSJU", "u_-tXoCer94Nc", "u_phA0_qnlOh0", "u_JvP0kgg3r5Y", "u_xOHItGlI_54",
                "u_mfHYQ9XkxNo", "u_dzJJU2e8pn0", "u_teOYqhug-kY", "u_zI0zJpGtsbM", "u_IziqDrssCRo"],
    "beachgear": ["u_3UScV8qAZ2Y", "u_K82z6_8y_TU", "u_BqlmQRMR0LY", "u_9yeasrQOgUw", "u_xPs6JXCs5xs", "u_r1ehszkxdmY", "u_KzvUfXIfCKA",
                  "u_WQT6IQbXCB4", "u_yaIGpCauYls", "u_GO5ZvPjl2m0", "u_dc8Yoc2lDTA", "u_pRSIyswkK0g", "u_wDf002VsNJw", "u_hPLuCTtqTNc"],
    "redroad": ["mk_2728", "u_XSDLMbKYS_o", "u_AUUY31LR2o0", "u_ZcvTTqb8nuc", "u_HYl8o3m5zrg", "u_0js19Wxj4rQ", "u_7jGfOL6pC5E",
                "u_Ofw85NQz4BM", "u_lAH6KK6-lqI", "u_RGstvoscS84", "u_FtXCKGIWiqM"],
    "redwoods": ["mk_22728", "mk_22729", "u_ylJtKpTYjn4", "u_Vs5ciaxGlCs", "u_vLX1N30FOEY", "u_4M1wucdlANA", "u_FiqrJVEsr08", "u_EKipJsYZ3xI",
                 "u_UDTQ0737wu0", "u_iFTqbA-TGhs", "u_5lGMYhy9b78"],
    "mtnfog": ["mk_100190", "mk_2221", "mk_28342", "mk_100409", "u_DhnPg2mCM58", "u_cDAfugtK9lA", "u_czCn4aCWHtw", "u_EpYJMYOIOS8",
               "u_ZX51k1OCSBI", "u_-mHxHQv_PSo"],
    "summit": ["u_zud_0uAo9jc", "u_4E_m9qOsPtM", "u_7oIEag_Opfw", "u_v_xoPM1owPQ", "u_2G_Z2ikTmeo"],
    "phone": ["mk_21605", "mk_49921", "u_mw6Onwg4frY", "u_o2MBk6J-Iqc", "u_33oxtOMk6Ac", "u_QQ2d5naZee0", "u_IRWj0hdSbM4", "u_vMuA-OoDReo",
              "u_Uw_8vSroCSc", "u_n_i03KKT9Mc", "u_IIGG9njzxyo"],
    "tshirt": ["u_JskqEILt-ds", "u_eIbKS4DY2Ig", "u_TvL5vIgwiwo", "u_adDExqFJC0M", "u_mwzpm3uNOll", "u_-OI61ziuAh0"],
    "vintage": ["u_x8gq2a4uZvg", "u_w7lqX_BYtyY", "u_PYhkuv03zz4", "u_wdsqSEom9fg", "u_gc9Uou0GQC0", "u_XruDpzdnDfw", "u_ea3nn1V8Whg",
                "u_k8q5Sex3EQo", "u_afJl2mkovnc", "u_Mf42XCFRpil", "u_F-DEVKazIIA"],
    "oldroad": ["u_RR7KxUAuYPY", "u_PRqPkTqdcrs", "u_T2hPng5j4Is", "u_xnGPx6cJLMY", "u_f1lpIfloWTg", "u_nvkLOtFC0Wc", "u_7lIoC8pmctI",
                "u_BWd18RXBZIY", "u_fT-y9mceAVU", "u_yNDHPHXuJLY", "u_vzQ0EpOrlik", "u_0R9kCkqlLQE", "u_b1hroy_9Tsw", "u_hXyZO8OMhIA",
                "u_yCkZef-zhFQ", "u_AisBH617yFs"],
    "reservoir": ["mk_100630", "u_rpAXNpie85Q", "u_fY-4mc8-4t8", "u_I2LjwF81Kwo", "u_Gq911iEXXRs", "u_cQ3sset2AF8", "u_HOqRQ9Q3Ffc"],
    "speedo": ["mk_2675", "u_HUJDz6CJEaM", "u_dSIGtqR7evY", "u_IaS1pcPmyxw", "u_CZYX4Ma7r0M", "u_gts_Eh4gI1k", "u_wpXvEWiMYIw", "u_uwFW_Qyn3ow",
               "u_mJjDjHOfxhg"],
    "police": ["u_ffH_GkINfyY", "u_wrdtA9lew9E", "u_XA-Sr07Qqno", "u_MPXV2EBfIx0", "u_b8RvR4kAKG1c", "u_PiEBY75vv5Q", "u_p_uI5A50pnY",
               "u_eOoTRZTxsXx", "u_dY7rpshgY7Y", "u_kNTbtK8p0Fw"],
    "chp": ["u_vxQSzCOxm6A", "u_AlpkmAfwM2c", "u_yHHxLCljppg", "u_XrxSNrEI85M", "u_ouMn3wjS1TY", "u_gWrkkPo_HEQ", "u_q_N_2AudjJY",
            "u_SVUK8Y74xGc", "u_gZbUqVZXOus"],
    "flares": ["u_xqwI1b-eIIo", "u_lvH5Fe9UBqg", "u_z-m_4CgJZDw", "u_dl7mKpSb78I", "u_EKKVYXkYuoY", "u_pt7kCR5A_Y4"],
    "trails": ["u_gD2dXLEXvhA", "u_rVDvDCWHz20"],
    "tow": ["u_UaniIB8ZktA", "u_HZ_6ktzQWZ0", "u_Q7shv9IN7cc", "u_UXoVuDFkHUY", "u_h1n2fApPQzo", "u_jEPQKAijobQ"],
    "slide": ["u_ccQ3Y9v574w", "u_c2h4QHu-boo", "u__F2Egi5CLTo", "u_13dudPW47eQ"],
    "snow": ["mk_3317", "mk_3316", "mk_3318", "u_TUj4CsJOlD4", "u_pjszS6Q2g_Y", "u_j957Hl_4elw", "u_CMTDO4u5Tl4", "u_AH0bxOHgKHs",
             "u_u7hKg-Lgzm0", "u_Q2EAH3fBOzY", "u_WkW9jEvrv58"],
    "quake": ["u_q5DNjRaAJo4", "u_FYBQe6hFtRA", "u_VJNx9kqhUC4", "u_Z92nWjYFNoQ", "u_ZoxV-DmWA4E", "u_dGiApr5-cWY"],
    "crack": ["u_jPpHpgWNCKs", "u_fClNK-MIz_E", "u_OpvM6zsgSPI", "u_MZgmNH6174Q", "u_Or9TceF49Vc", "u_TGDATKr4CLg"],
    "carpool": ["u_BntDJXvsacQ", "u_sAX-mgdfxTI", "u_7anmWNqGiaA", "u_mb0q_gO70xY", "u_2zlciPh-p88", "u_pmZnZwwn9dM", "u_XqQOv6PQ_W4",
                "u_P85dQzIsPlc"],
    "bus": ["u_C-zgN_LEKb8", "u_6fF-Ojxov6o", "u_lr9vo8mNvrc", "u_tG822fIXzT4", "u_CrwmXVbxxZs", "u_75yQg9Bi5pQ", "u_DYSgjJQmbvY"],
    "plum": ["u_-iB7qi5HIaw", "u_pHxn57rc39Q", "u_97KXBpXTjg0", "u_qQkNH5d27qc", "u_JtxkkTYE8OA", "u_D4o69yhYVuE", "u_U7LT_KjnBtY",
             "u_fd4KegLUgOA", "u_N6CQ6cb8Ewg", "u_Sb6FF3vIlxo", "u_TpUBrmTMiIU"],
    "chips": ["mk_41637", "u_jXd2FSvcRr8", "u_FO7JIlwjOtU", "u_cCFIQsAzyHU", "u_pfR18JNEMv8", "u_zs4gtT8thO0", "u_zccImCjNd2s",
              "u_7hR3FrFs4Q0", "u_WAXaQk7bQ-8", "u_tTurhPw9bwQ", "u_KOIrnaDrU50", "u_S4jSvcHYcOs", "u_qOx9KsvpqcM", "u_HxMFCiK2hOA"],
    "office": ["u_2nA8F3YLGTI", "u_3YWIUU7QwzY", "u_9Y5PgDgjfls", "u_abppGp2PRg8"],
    "webcam": ["u_Gq8qdtRwwJs", "u_9vP2tWTwsF4", "u_VIdQW-1-fl4", "u_Ldbf6igNiRg"],
    "puma": ["u_6bZQonml5do", "u_Ay3veMAK9FY", "u_wbUe6DvxxOw", "u_VNtvD40fJwM", "u_7-_uXcX8PHM", "u_3Pn2V3bUgmU", "u_LwW0XhPbUZ4",
             "u_86crE-nCLK4", "u_NKlqiihGjyw", "u_-umWPglAdts", "u_e3QkWuBTfpU"],
    "wildx": ["u_1lj4k5DrsXQ", "u_JLWSaLmHDFk", "u_MBZCnLjqk84", "u_ztZzvNUuAHk"],
    "hwysign": ["u_5QvsD0AaXPk", "u_2U4NUJjG58g", "u_UdlN4J_sQJk", "u_2YZzE0Ucxg8", "u_j_VL_CWM8uA"],
    "empty": ["u_CzW0SOWAq60", "u_ldQh3wZNW5M", "u_1wJmz5goczY", "u_e0TU6cdh_xE", "u__QH1zZPuNYk", "u_ln84v0-r4HQ", "u_rRJ0aA6AlpQ",
              "u_SzNpyQMb8W4", "u_lZPXhX_-Mig"],
    "wfh": ["mk_4957", "mk_4955", "u_kw0z6RyvC0s", "u_ghVMdPN33vM", "u_oO6Gm16Cqcg", "u_r3zfwg1ByUI", "u_qVnyj4NYLZs", "u_XWpq8gEvDpM",
            "u_kA50vHmCxbk", "u_yvEkwjSBZlY", "u_ZWfOEaNfelY"],
    "sim": ["u_ychTaerVTPA", "u_hrpQFiVLT0M", "u_1RARtUwaXQs", "u_tfrcvr_YkJk", "u_JyXiOYFEi94", "u_HxSvjPr-wo0"],
    "dashn": ["mk_42039", "u_BKM4T2BLlFE", "u_cPVj7QlcKyM", "u_-UAmLjpbFis", "u_qAc3UNF8Hm4", "u_fBfF4PNSCuY", "u_bidxPYPVdP0", "u_T5PvaqELSww",
              "u_gWXyJ9k5ak8", "u_NQP33G2gEAI"],
    "hands": ["u_KA57F1K2WLk", "u_fx6LU8ikXbs", "u_jGhEOzjQ7kY", "u_DnNvvfgoY40", "u_tPxnF8LVNEI", "u_z2Fa_e89XW8"],
    "freeway": ["u_Vu652ykZ0Xw", "u_V7XJ_4P1WU4", "u_dF9p67J3LjY", "u_azQNRkzhaE0"],
    "longexp": ["u_nmtE9CbI5Jk", "u_M3RVFbqKGu4", "u_F7RI02ir0Gg", "u_YTk8tO3PGdA", "u_iZp4h1gXiEQ", "u_mbrF_62mp-Y", "u_6NIlJatWUvI",
                "u_jwAkA8JUpZY", "u_B2BFpX1lJm8", "u_AMH52JVEXU8", "u_BkRyxeXNYM0", "u_LGVK0Bc9Ap0", "u_JQT6xXS16dg"],
    "wet": ["u_cpzK089OrZw", "u_pPY6y7M2zwo", "u_tHgnDUyUkXc", "u_ztYhqhlgi-8", "u_8EsJyovlnHY", "u_aYNkEk2UbYQ", "u_RSGb2x2hd-k",
            "u_uywhcKtg5SQ", "u_hCb2DYn32OU", "u__9sEW7Jfd00", "u_XgYntPlbP6Y", "u_pAEFinobdOE", "u_H41X68T4F7A", "u_pg7DddzSzcM",
            "u_l3BcuZwpDK4", "u_djMOGupsZpc", "u_enILJ1orPlQ"],
    "storm": ["u_pbxwxwfl0B4", "u_AtxeOe04PQ8", "u_tl8GM4dWXnM", "u_IRHNxX5y_hg", "u_Xh-gW0k2WAw", "u_lIEjCH7IE9o", "u_GBkssTODNT0",
              "u_zO_bdw9pN5E", "u_cswvKS59E90"],
    "sunhwy": ["mk_52453", "mk_100632", "u_ceaeqOqLPX0", "u_X7Op7TXo-bk", "u_qSGPl6zTo_o", "u_iQv40vgZJH0", "u_5DMEhjTkkFE"],
    "coast": ["u_-fW7YPjhifk", "u_GCLKIp9NbLc", "u_m6xKAFSuogQ", "u_eGIQhDIS4RE", "u_kmB6dlQ4i1Y", "u_iftBhUFfecE", "u_ItOIZFcQegI",
              "u_ud8xndMBVmU", "u_zqWxoo-OgcY", "u_Y5Du8AltseI", "u_0U7HDll3T88"],
    "radio": ["u_2WpvdL48nso", "u_qHbg3DKB1Y0", "u_OW3hCHGGx5M", "u_KpSdMeuaHRg", "u_UXq28psBVb0"],
    "fireworks": ["mk_4157"],
    "drive": ["mk_44651", "mk_52453", "mk_42367", "mk_42368"],
    "wall": ["f_22186303004", "f_22416869579", "f_22793897686", "f_22390685998", "f_22817787555", "f_27272138400", "f_27450136522",
             "f_29517540746", "f_29517539606", "f_27272143580", "f_6887434169", "f_7356295094", "f_32022448396"],
}
NOTE = [("mk_", ILU)]
# every Unsplash photo of a place is somewhere else: small 'imagen ilustrativa' line (objects excluded)
_NOT_PLACE = {"coffee", "termo", "phone", "tshirt", "speedo", "hands", "radio", "marks", "crack", "chips", "webcam", "puma"}
ILU_U = {n[2:] for k, v in POOL.items() if k not in _NOT_PLACE for n in v if n.startswith("u_")}
ILU_F = {n for k in ("wall",) for n in POOL[k]}


_KBM = ("in", "l", "out", "r", "up", "punch", "down")


def _avail(n):
    if n.startswith(("u_", "f_", "n_", "l_", "g_")):
        return os.path.exists(os.path.join(IMG, res(n + ".jpg")))
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0, m=None):
    L_ = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L_:
        MISSING.append(theme)
        return Solid("dark_grid")
    n = L_[k % len(L_)]
    if n.startswith(("u_", "f_", "n_", "l_", "g_")):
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
                if p.startswith(pre):
                    sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                    break
        elif p.startswith("u_") and p[2:-4] in ILU_U:
            sh.ov = list(sh.ov) + [Caption(ILU, None, 0.3)]
        elif p[:-4] in ILU_F:
            sh.ov = list(sh.ov) + [Caption(ILU, FC(p[2:-4]), 0.3)]
    return S


def CHAT(msgs, title="GRUPO · HIGHWAY 17", every=0.9, t0=0.3, x=0.66):
    return FnOverlay(G3.chat_overlay, msgs=msgs, title=title, x=x, t0=t0, every=every)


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

    def PG(t, i, txt, cap, who, m="in", **kw):
        """USGS photo of the 1989 earthquake (public domain)."""
        P(t, f"g_usgs{i:04d}.jpg", txt, cap, f"{who} · {USGS}", m=m, **kw)

    def PN(t, i, txt, cap, m="in", **kw):
        P(t, N(i), txt, cap, NASA, m=m, **kw)

    def PH(t, lid, txt, cap, m="in", **kw):
        """Carol M. Highsmith colour photo (Library of Congress, public domain)."""
        P(t, f"l_{lid}.jpg", txt, cap, HS, m=m, **kw)

    def PL(t, lid, txt, cap, col=WHITE, size=56, fb=None, extra=(), g="archival"):
        add(t, LC(lid, fb or C("oldroad", 0), cap, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra),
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
        Q(t0, "¿Cómo se juntan tantos choques en tan pocas millas?", ("choques", "millas?"), base, badge)

    def q2(t0, base, badge="PREGUNTA 2"):
        Q(t0, "¿Y por qué esta curva castiga justo a los que podrían bajarla con los ojos cerrados?", ("castiga", "cerrados?"), base, badge)

    def MAP(t, name, cams, layers, ov=(), tr="zoom"):
        add(t, mp(name, cams, layers), list(ov), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CNT(t, base, a, b, fmt, sub, size=170, y=0.44, extra=(), tex=CLEAN):
        add(t, base, [Darken(0.45), Counter(a, b, fmt, sub, 0.0, 0.8, (0.5, y), size)] + list(extra), tex=tex)

    def SUBS(t, base, line="VÍAS OLVIDADAS"):
        add(t, base, [Darken(0.45), FnOverlay(G2.subscribe), big(line, 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    VS17 = "Highway 17 cerca de Summit Road, octubre de 1989"

    # ============================== INTRO (0 - 58.6): a cut every 1.5-2.5 s
    Vt(0.0, C("marks", 0, m="punch"), "", extra=[rich("IMAGINA UN MURO PINTADO DE NEGRO…", ("negro…",), 0.1, step=0.09, y=0.84, size=76, maxw=0.86)])
    T(2.0, "marks", 1, "…A GOLPE DE CHOQUES", size=78, m="in")
    T(3.4, "crash", 0, "NO DE UN CHOQUE NI DE DOS", size=70)
    T(5.1, "marks", 2, "TANTOS QUE YA NADIE LLEVA LA CUENTA", size=62, m="l")
    PG(7.4, 68, "UNA CURVA DE LA HIGHWAY 17", VS17, "C.E. Meyer", m="in", size=70)
    MAP(9.8, "h7_us", [(0, -120.5, 37.4, 0.95), (2.6, -121.95, 37.15, 1.9)],
        [dict(type="state", name="California", t0=0.1, color=YELLOW, width=3),
         PIN("h7_sf", "SAN FRANCISCO", 0.8, "l", 34, WHITE), PIN("h7_santacruz", "SANTA CRUZ", 1.6, "l", 36),
         PIN("h7_sanjose", "SILICON VALLEY", 2.0, "r", 36), R(SR17, 2.4, 1.2, YELLOW, 6)], [Badge("CALIFORNIA", 0.3, None)])
    T(13.7, "marks", 3, "LO MÁS RARO:", size=86, col=YELLOW, m="punch")
    PH(15.4, 21620, "NO LAS DEJARON TURISTAS PERDIDOS", "Playa y paseo marítimo de Santa Cruz", m="in", size=62)
    T(17.8, "mtn", 0, "SINO GENTE QUE BAJA ESA CURVA CADA MAÑANA…", size=58, start=4.0)
    T(19.9, "jam", 0, "…PARA IR A TRABAJAR", size=74)
    G(21.4, G24.curve, mode="map", t0=-1.0)
    CARD(23.4, [("VALLEY SURPRISE", 150, YELLOW, 0.44, 0.0), ("«LA SORPRESA DEL VALLE»", 70, WHITE, 0.62, 1.3)])
    PH(26.4, 21619, "SEGÚN ELLOS, AHÍ CHOCAN LOS TURISTAS DEL VALLE QUE VAN A LA PLAYA", "Playa de Santa Cruz", m="l", size=50)
    T(29.8, "hwysign", 0, "Y NO CONOCEN LA CURVA", size=76, m="punch")
    T(31.5, "scbeach", 2, "PERO ESOS TURISTAS VIENEN EN VERANO", size=62)
    T(33.8, "drain", 0, "Y LOS CHOQUES SE AMONTONAN EN INVIERNO, CON LLUVIA", size=56, col=WHITE)
    T(36.7, "scbeach", 1, "CUANDO LA PLAYA ESTÁ VACÍA", size=70, start=6.0)
    CNT(38.7, C("crash", 9), 0, 800, "MÁS DE {:.0f}", "CHOQUES EN 2019 · EN SOLO 26 MILLAS")
    CARD(44.0, [("MÁS DE", 80, WHITE, 0.36, 0.0), ("2 AL DÍA", 200, YELLOW, 0.54, 0.15)])
    T(45.4, "traffic", 1, "TODOS LE ECHAN LA CULPA AL DE AFUERA", size=62)
    T(47.3, "wet", 0, "PERO EN INVIERNO, EL DE AFUERA CASI NO VIENE", size=58)
    q1(50.6, C("drain", 3, g="dark"))
    q2(53.9, C("marks", 4, g="dark"))
    add(57.9, kb("g_usgs0067.jpg", "l", "doc"), [Darken(0.35, 0.0, 0.2), BigText("LA HIGHWAY 17", "serif", 124, WHITE, (0.5, 0.5), 0.1, None, "up"),
        FnOverlay(_underline, y=0.6, t0=0.3), Caption(VS17, "C.E. Meyer · " + USGS, 0.4)], tr="flash", td=0.2, tex=CLEAN)

    # ============================== LA CARRETERA HOY (58.6 - 167.9)
    T(62.5, "mtn", 0, "PRIMERO HAY QUE SUBIRSE A ELLA", size=66, start=12.0)
    MAP(64.2, "h7_reg", [(0, -122.00, 37.04, 1.7), (3.8, -121.99, 37.10, 1.8)],
        [PIN("h7_santacruz", "SANTA CRUZ", 0.1, "l", 38), R(SC_SIDE, 0.6, 2.6, YELLOW, 7), PIN("h7_summit", "LA CIMA", 3.0, "r", 38)],
        [Badge("DESDE LA PLAYA, CUESTA ARRIBA", 0.3, None)])
    MAP(68.2, "h7_reg", [(0, -121.97, 37.18, 1.8), (2.4, -121.96, 37.24, 1.8)],
        [R(SC_SIDE, 0.0, 0.1, YELLOW, 7), PIN("h7_summit", "LA CIMA", 0.0, "l", 34), R(SCL_SIDE, 0.2, 1.8, YELLOW, 7)],
        [Badge("Y LUEGO SE DEJA CAER HACIA EL VALLE", 0.3, None)], tr=None)
    PF(70.6, 4914837713, "EN EL OTRO EXTREMO: LOS GATOS", "Centro de Los Gatos, California", m="l", size=64)
    PF(73.0, 2834946903, "UN PUEBLO DE CASAS CARAS DONDE EMPIEZA EL VALLE", "Lago Vasona, Los Gatos", m="in", size=56)
    MAP(76.1, "h7_reg", [(0, -121.99, 37.15, 1.35), (4.0, -121.99, 37.15, 1.45)],
        [PIN("h7_santacruz", "SANTA CRUZ", 0.0, "l", 34), PIN("h7_losgatos", "LOS GATOS", 0.0, "r", 34), R(SR17, 0.2, 2.4, YELLOW, 7),
         LAB((-121.90, 37.15), "26 MILLAS", 1.6, 52, YELLOW), LAB((-121.90, 37.11), "NINGUNA EN LÍNEA RECTA", 2.6, 34)])
    PG(80.2, 67, "POR EL MEDIO CORRE UN MURO DE CONCRETO", VS17, "C.E. Meyer", m="r", size=60)
    G(83.5, G24.curve, mode="map", t0=-0.2)
    T(86.8, "jam", 1, "EL TRÁFICO DE UNA AUTOPISTA GRANDE…", size=62)
    T(w("vieja", 89.5) - 0.5, "oldroad", 1, "…Y EL ANCHO DE UNA CARRETERA VIEJA", size=62)
    T(91.0, "mtn", 2, "EN LAS CURVAS, ESE ANCHO SE QUEDA CORTO", size=60)
    MAP(94.0, "h7_sum", [(0, -121.986, 37.140, 1.0), (4.0, -121.988, 37.147, 1.35)],
        [R(SR17[_SUM - 60:_SUM + 1], 0.0, 0.1, (200, 200, 200), 7), PIN("h7_summit", "LA CIMA", 0.2, "l", 36),
         R(VS_STRETCH, 0.6, 1.8, YELLOW, 9), PIN("h7_vs", "VALLEY SURPRISE", 1.8, "r", 40)],
        [Badge("JUSTO DESPUÉS DE LA CIMA, BAJANDO AL VALLE", 0.3, None)])
    T(98.1, "aerial", 1, "LARGA, CUESTA ABAJO, Y SE CIERRA POCO A POCO", size=58)
    G(101.5, G24.camber)
    G(105.2, G24.curve, mode="camber", t0=-0.3)
    T(108.6, "speedo", 0, "EL QUE ENTRA RÁPIDO LO DESCUBRE TARDE", size=60)
    G(111.2, G24.curve, mode="scrape", t0=0.0)
    T(114.9, "marks", 0, "COMO UNA BANQUETA DONDE TODOS SE ESTACIONAN MAL", size=56, m="l")
    MAP(118.4, "h7_reg", [(0, -121.95, 37.20, 1.2), (3.6, -121.95, 37.22, 1.3)],
        [PIN("h7_santacruz", "SANTA CRUZ", 0.1, "l", 34), R(SR17, 0.0, 0.1, YELLOW, 6), PIN("h7_sanjose", "SAN JOSÉ", 0.4, "r", 34),
         LAB((-121.92, 37.30), "«VALLEYS»", 1.0, 60, YELLOW)], [Badge("ASÍ LES DICEN EN SANTA CRUZ A LOS DEL VALLE", 0.3, None)])
    CARD(122.0, [("«VALLEYS»", 140, YELLOW, 0.44, 0.0), ("Y NO CON CARIÑO", 70, WHITE, 0.62, 0.3)])
    T(123.3, "beachgear", 7, "POR ESO LA CURVA SERÍA SU SORPRESA", size=60)
    T(125.3, "sunhwy", 2, "LA DE LOS QUE SUBEN A LA PLAYA Y SE CONFÍAN DE REGRESO", size=54)
    CARD(128.9, [("UNA EXPLICACIÓN", 96, WHITE, 0.42, 0.0), ("CÓMODA", 150, YELLOW, 0.58, 0.3)])
    T(130.8, "mtnfog", 4, "DEJA LA CULPA AL OTRO LADO DE LA MONTAÑA", size=58)
    T(133.2, "hands", 0, "LOS QUE LA CRUZAN A DIARIO SE LA SABEN DE MEMORIA", size=56)
    T(135.8, "phone", 2, "TIENEN HASTA SU PROPIA COMUNIDAD", size=62)
    Vt(138.1, C("jam", 2, g="dark"), "", extra=[Darken(0.35), CHAT([("ANDREA", "Choque en la Valley Surprise, carril izquierdo"),
        ("MIKE", "Fila hasta Scotts Valley"), ("DANI", "Otra vez… llevo 20 min parado"), ("JOE", "EFD")], every=0.8),
        Caption("RECREACIÓN", None, 0.3)])
    CARD(142.0, [("TRES LETRAS EN INGLÉS", 60, WHITE, 0.32, 0.0), ("E · F · D", 220, YELLOW, 0.54, 0.6)])
    CARD(145.8, [("SIN LA PALABROTA:", 60, GREYC, 0.36, 0.0), ("«TODOS LOS DÍAS»", 130, WHITE, 0.54, 0.4)])
    T(149.1, "crash", 2, "TODOS LOS DÍAS HAY UN CHOQUE…", size=66)
    T(w("fila", 151.5) - 0.6, "jam", 6, "…Y TODOS LOS DÍAS HAY UNA FILA", size=66)
    G(152.6, G24.tshirt)
    T(155.0, "hands", 1, "CASI TODOS ESTÁN CONVENCIDOS…", size=62)
    T(157.2, "mtn", 3, "…DE QUE EL PRÓXIMO NO VAN A SER ELLOS", size=62)
    T(159.5, "hwysign", 4, "PARA ELLOS, LA CURVA PELIGROSA ES LA QUE UNO NO CONOCE", size=52)
    T(163.3, "aerial", 0, "LO CURIOSO: ESTA CARRETERA NI SIQUIERA SE HIZO PARA ELLOS", size=50, start=3.0)

    # ============================== ANTECEDENTES (167.9 - 298.2)
    add(167.9, *portada("SE HIZO PARA IR A LA PLAYA", kb("l_1s10810_L.jpg", "in", "archival"), "SANTA CRUZ · 1906"), tr="flash", td=0.2, tex=ARCH)
    PL(171.2, "00122_L", "ANTES, CRUZAR AL OTRO LADO ERA COSA DE PACIENCIA", "Los huertos del valle de Santa Clara, 1906", size=48)
    T(173.1, "oldroad", 2, "LA CARRETERA VIEJA, TERMINADA EN 1921", size=62)
    T(176.3, "oldroad", 3, "UNA CINTA DE CONCRETO LLENA DE CURVAS", size=62)
    G(178.5, G24.speed_limit, n=20, sub="LA CARRETERA VIEJA · 1921")
    T(180.9, "vintage", 7, "HABÍA HASTA POLICÍAS DE VELOCIDAD PARA HACERLO CUMPLIR", size=54)
    CARD(183.8, [("NI CON ESO", 140, YELLOW, 0.5, 0.0)])
    T(184.9, "redroad", 2, "MUCHOS SE SALÍAN EN LAS CURVAS CIEGAS Y ACABABAN LADERA ABAJO", size=50)
    T(188.5, "fog", 3, "«LA CARRETERA EMBRUJADA»", size=84, col=YELLOW)
    T(192.3, "mtnfog", 1, "HABÍA QUIEN JURABA VER FANTASMAS", size=66)
    CARD(195.2, [("1931", 200, YELLOW, 0.42, 0.0), ("EMPIEZAN LAS OBRAS DE UNA CARRETERA NUEVA", 58, WHITE, 0.62, 0.4)])
    T(197.6, "slide", 0, "UNA SIERRA QUE NO SE DEJABA", size=62)
    CARD(199.7, [("9 AÑOS", 200, YELLOW, 0.46, 0.0), ("DE OBRA", 70, WHITE, 0.64, 0.3)])
    T(201.3, "slide", 1, "CORTARON LADERAS Y ENDEREZARON LO QUE PUDIERON", size=56)
    G(204.0, G24.curves_cut)
    PF(209.0, 8205718954, "1940: POR FIN QUEDÓ LISTA", "Postal de Santa Cruz County, California", m="in", col=YELLOW, size=72)
    MAP(211.6, "h7_reg", [(0, -121.96, 37.17, 1.3), (4.6, -121.97, 37.13, 1.4)],
        [PIN("h7_sanjose", "EL VALLE", 0.1, "r", 36), R(SR17[::-1], 0.3, 2.4, YELLOW, 8), PIN("h7_santacruz", "LA ARENA", 2.4, "l", 40)],
        [Badge("EL CAMINO RÁPIDO DEL VALLE A LA ARENA", 0.3, None)])
    T(216.3, "beachgear", 5, "UNA CARRETERA DE HIELERA Y TOALLA", size=66, m="punch")
    PL(218.0, "1s10809_L", "FAMILIAS QUE SALÍAN EL DOMINGO TEMPRANO", "Playa de Santa Cruz, 1907", size=54)
    PF(220.4, 999640941, "Y VOLVÍAN QUEMADAS POR EL SOL", "Playa de Santa Cruz", m="l", size=62)
    T(222.6, "storm", 0, "ESE MISMO AÑO, LAS TORMENTAS ACABARON CON EL TREN", size=56)
    PL(224.8, "1a01322", "EL TREN QUE CRUZABA LA SIERRA NO VOLVIÓ", "Vista en las montañas de Santa Cruz, 1913", size=52)
    T(228.3, "aerial", 2, "DESDE ENTONCES, PARA CRUZAR SOLO QUEDA LA CARRETERA", size=54)
    MAP(232.5, "h7_loc", [(0, -121.985, 37.185, 1.1), (3.6, -121.988, 37.195, 1.35)],
        [R(SR17, 0.0, 0.1, YELLOW, 6), R(OLD, 0.4, 1.6, ORANGE, 6, dash=14), LAB((-121.955, 37.200), "PRESA DE LEXINGTON", 1.2, 34),
         LAB((-122.020, 37.175), "LA CARRETERA VIEJA", 1.8, 34, ORANGE)], [Badge("UN TRAMO SIGUE BAJO EL AGUA", 0.3, None)])
    PF(236.2, 10646250573, "AL PIE DE LA SIERRA", "Presa de Lexington, junto a Los Gatos", m="in", size=66)
    PF(237.5, 2876997580, "EN LOS AÑOS SECOS, TODAVÍA ASOMA", "La presa de Lexington casi vacía", m="l", size=62)
    T(240.3, "vintage", 6, "LA 17 DE 1940 TAMBIÉN TENÍA SU TRAMPA", size=60)
    G(244.8, G24.three_lanes, mode="intro")
    G(251.2, G24.three_lanes, mode="crash", t0=0.0, title=False)
    T(256.8, "nlights", 6, "BASTABA CON DOS CONDUCTORES IMPACIENTES…", size=60)
    T(259.0, "crash", 3, "…Y EL MISMO HUECO, EN EL MISMO SEGUNDO", size=60)
    CARD(261.5, [("«EL CARRIL SUICIDA»", 130, RED_, 0.5, 0.0)])
    T(263.8, "fog", 4, "LE QUEDÓ UN APODO QUE TODAVÍA SE OYE", size=62)
    CARD(266.9, [("BLOOD ALLEY", 160, RED_, 0.44, 0.0), ("«EL CALLEJÓN DE LA SANGRE»", 64, WHITE, 0.62, 0.5)])
    G(269.6, G24.three_lanes, mode="wall", t0=0.0)
    T(272.5, "wall", 0, "EN SU LUGAR LEVANTARON UN MURO DE CONCRETO", size=58)
    PG(274.8, 70, "EL MURO QUE HOY CORRE POR LA SIERRA", "El muro central de la Highway 17, 1989", "C.E. Meyer", m="l", size=60)
    G(276.9, G24.three_lanes, mode="wall", t0=-1.5)
    T(279.8, "barrier", 0, "EL MURO ARREGLÓ UNA COSA…", size=72)
    G(282.2, G24.shoulder, t0=-0.3)
    T(286.5, "wind", 0, "HAY QUE MANEJARLA UNA MAÑANA DE INVIERNO", size=60)
    SUBS(290.9, C("drain", 1))
    SUBS(295.3, C("wind", 1), "…Y TE AHORRAS LA SORPRESA DEL VALLE")

    # ============================== ESCENA CLAVE (298.2 - 442.3): a winter Tuesday
    add(298.2, *portada("UNA MAÑANA DE INVIERNO", C("dashn", 8), "UN MARTES DE ENERO"), tr="flash", td=0.2, tex=CLEAN)
    T(300.6, "wind", 2, "6:40 DE LA MAÑANA · LLUEVE DESDE ANOCHE", size=60, col=YELLOW)
    T(302.8, "dashn", 0, "VAS MANEJANDO HACIA SAN JOSÉ, COMO CADA MAÑANA", size=56, start=3.0)
    T(305.6, "coffee", 0, "EL CAFÉ EN EL PORTAVASOS…", size=64)
    T(w("trabajo", 307.6) - 0.6, "hands", 2, "…Y LA CABEZA YA EN EL TRABAJO", size=62)
    T(308.5, "wind", 3, "EL LIMPIAPARABRISAS VA A TOPE", size=66)
    T(w("rayas", 310.8) - 0.5, "wet", 1, "Y APENAS VES LAS RAYAS DEL CARRIL", size=62)
    T(312.9, "wet", 10, "PASAS LA CIMA, Y EN LA CURVA LARGA…", size=60)
    G(w("freno", 315.0) - 0.4, G24.curve, mode="brake", t0=0.4)
    T(317.7, "barrier", 2, "A TU IZQUIERDA, EL MURO VA TAN PEGADO QUE LO OYES", size=54)
    G(320.8, G24.curve, mode="pinball", t0=-0.2)
    T(323.6, "tailrain", 0, "…ROZA EL MURO Y REBOTA HACIA TU CARRIL", size=60)
    T(325.95, "brake", 1, "FRENAS", size=120, col=RED_)
    T(326.85, "wet", 2, "LAS LLANTAS RESBALAN UN SEGUNDO QUE SE HACE ETERNO", size=54)
    T(330.1, "tailrain", 1, "ESTA VEZ NO PASA NADA…", size=66)
    T(w("cierra", 331.8) - 0.6, "jam", 4, "…PERO EL CARRIL SE CIERRA", size=66)
    T(333.0, "nlights", 1, "LA FILA CRECE DETRÁS DE TI Y VAS A LLEGAR TARDE", size=56, start=2.0)
    Vt(336.1, C("jam", 5, g="dark"), "", extra=[Darken(0.3), CHAT([("KAREN", "¿Qué pasó en la Valley Surprise?"),
        ("TOM", "Carro contra el muro, carril izquierdo cerrado"), ("SAM", "EFD")], every=1.1), Caption("RECREACIÓN", None, 0.3)])
    T(341.4, "freeway", 0, "EN UNA AUTOPISTA NORMAL, LA ORILLA ES UN COLCHÓN PARA LOS ERRORES", size=50)
    PG(345.7, 71, "EN LA 17, EL COLCHÓN ES DE CONCRETO", "Muro central roto cerca de Summit Road, 1989", "R.A. Haugerud", m="in", size=62)
    T(348.6, "barrier", 3, "SALVA DE LOS CHOQUES DE FRENTE, PERO COBRA CADA DESCUIDO", size=52)
    G(352.7, G24.curve, mode="pinball", t0=-0.6)
    T(355.6, "flares", 4, "EL QUE REBOTA CRUZA POR DONDE VIENE TODO EL TRÁFICO DE ATRÁS", size=50)
    CARD(359.6, [("PINBALL", 170, YELLOW, 0.42, 0.0), ("CON UNA TONELADA Y MEDIA DE METAL", 60, WHITE, 0.6, 0.4)])
    T(362.9, "crash", 4, "DETRÁS DEL PRIMER CHOQUE SUELE VENIR OTRO", size=58)
    T(365.1, "police", 0, "LOS BOMBEROS DEL CONDADO LO TIENEN IDENTIFICADO", size=56)
    T(368.1, "tailrain", 2, "LOS QUE PASAN MIRAN EL ACCIDENTE, NO LA CARRETERA", size=54)
    T(372.3, "crash", 5, "Y ACABAN CHOCANDO ELLOS", size=74)
    T(374.0, "chp", 3, "HASTA EL TRABAJO DE LA PATRULLA DE CAMINOS, LA CHP…", size=54)
    T(w("arriesgado", 378.2) - 0.8, "chp", 5, "…ES ARRIESGADO", size=88, col=YELLOW)
    T(379.3, "mtn", 4, "CURVAS CIEGAS Y CASI SIN ORILLA", size=64)
    T(381.7, "police", 1, "PARAR A ALGUIEN PARA MULTARLO ES METERSE EN MEDIO DEL PELIGRO", size=50)
    T(385.3, "barrier", 4, "DONDE LA MONTAÑA LO PERMITE, CALTRANS…", size=60)
    T(387.8, "wall", 1, "…HA IDO GANANDO UNOS PIES DE ORILLA", size=60)
    T(391.7, "slide", 2, "DONDE NO LO PERMITE, NO HAY NADA QUE GANAR", size=58)
    T(395.3, "dashn", 1, "ESA MAÑANA DE ENERO NO TIENE NADA DE ESPECIAL", size=56)
    T(398.1, "longexp", 0, "EN LA 17 PASA UN DÍA ASÍ Y OTRO TAMBIÉN", size=60)
    G(401.8, G24.rain_year, worst=True)
    T(407.6, "wet", 8, "EN MESES DE LLUVIA: CASI 4 CHOQUES AL DÍA", size=62, col=YELLOW)
    G(410.0, G24.rain_year, worst=False, note="2019 · LLOVIÓ MUCHÍSIMO", t0=-1.0)
    T(417.0, "wet", 3, "LA PRIMERA LLUVIA DEJA EL PAVIMENTO COMO ENJABONADO", size=54)
    T(420.5, "wet", 4, "SACA A LA SUPERFICIE EL ACEITE DE TODO EL VERANO", size=56)
    T(424.0, "storm", 1, "CUANDO LLUEVE FUERTE DE VERDAD…", size=64)
    PG(w("mueve", 426.4) - 0.8, 69, "…LA MONTAÑA TAMBIÉN SE MUEVE", "Un talud se derrumba sobre la Highway 17, 1989", "C.E. Meyer", m="in", size=62)
    T(427.6, "slide", 3, "EL LODO Y LAS PIEDRAS SE COMEN CARRILES ENTEROS", size=58)
    T(432.6, "scbeach", 3, "NINGUNO DE ESOS MESES ES DE PLAYA", size=64)
    T(434.6, "storm", 2, "NADIE SUBE A TOMAR EL SOL EN FEBRERO CON UN AGUACERO ENCIMA", size=50)
    T(437.7, "drain", 2, "LA CUENTA LA SUBE EL MARTES DE LLUVIA CAMINO AL TRABAJO…", size=52)
    T(w("domingo", 440.6) - 0.5, "scbeach", 8, "…NO EL DOMINGO DE PLAYA", size=70)

    # ============================== LA PRIMERA RESPUESTA (442.3 - 623.8): who is in those cars
    add(442.3, *portada("EL OTRO LADO DE LA SIERRA", C("sv", 0, 2.0), None, "QUIÉN VA EN ESOS CARROS"), tr="flash", td=0.2, tex=CLEAN)
    PF(446.2, 3655751146, "DESDE LOS AÑOS 60, EL VALLE CAMBIÓ LOS HUERTOS DE CIRUELOS…", "Huerto de ciruelos cerca de Santa Clara", m="in",
       size=50, g="archival")
    T(450.4, "chips", 1, "…POR FÁBRICAS DE CHIPS Y OFICINAS", size=64)
    T(452.7, "sv", 1, "LOS TRABAJOS ESTABAN EN EL VALLE…", size=62, start=2.0)
    PH(w("casas", 454.4) - 0.4, 25292, "…Y LAS CASAS CON VISTA AL MAR, EN SANTA CRUZ", "Costa de Santa Cruz, California", m="l", size=56)
    MAP(457.5, "h7_reg", [(0, -121.97, 37.15, 1.3), (2.8, -121.97, 37.15, 1.38)],
        [PIN("h7_santacruz", "LAS CASAS", 0.0, "l", 38), PIN("h7_sanjose", "LOS TRABAJOS", 0.3, "r", 38), R(SR17, 0.5, 1.6, YELLOW, 9)],
        [Badge("ENTRE LAS DOS, UNA SOLA CARRETERA", 0.3, None)])
    G(460.3, G24.one_in, n=5, k=1, kind="person", title="1 DE CADA 5",
      sub="TRABAJADORES DEL CONDADO DE SANTA CRUZ CRUZABA LA SIERRA · 1989")
    G(467.2, G19.bars, items=(("TRÁFICO DIARIO · HACE 10 AÑOS", 100, GREYC), ("1989", 150, YELLOW)), unit="",
      title="EN DIEZ AÑOS, MÁS DE LA MITAD DE TRÁFICO", maxv=160, note="ESQUEMA · PROPORCIONES APROXIMADAS")
    T(471.0, "dashn", 2, "CRUZAR LA SIERRA SE VOLVIÓ PARTE DEL DÍA", size=60)
    T(474.0, "dashn", 8, "COMO LAVARSE LOS DIENTES Y SALIR CON EL CIELO OSCURO", size=54)
    T(477.7, "aerial", 3, "SUBIR, BAJAR Y ESTACIONARSE EN EL VALLE", size=60, start=2.0)
    T(480.5, "sunhwy", 0, "POR LA TARDE, LO MISMO AL REVÉS, CON EL SOL DE FRENTE", size=54, start=2.0)
    CARD(484.8, [("5 DÍAS POR SEMANA", 110, WHITE, 0.4, 0.0), ("50 SEMANAS AL AÑO", 110, YELLOW, 0.58, 0.8)])
    T(488.2, "webcam", 3, "UN VECINO MONTÓ UNA CÁMARA EN EL COBERTIZO DE SU PATIO", size=52)
    Vt(492.0, C("mtn", 5), "", extra=[FnOverlay(G24.camfeed, title="CÁMARA · HIGHWAY 17"),
                                       big("PARA VER EL TRÁFICO ANTES DE SALIR DE CASA", 0.3, 0.84, 52)])
    T(496.2, "phone", 5, "DE ESA CÁMARA NACIÓ UNA PÁGINA DE INTERNET DEDICADA A LA 17", size=50)
    CNT(500.3, C("mtn", 6), 0, 500, "{:.0f} VECES", "AL AÑO, IDA Y VUELTA, POR LA MISMA CURVA")
    CNT(504.2, C("mtn", 7), 500, 5000, "{:,.0f}", "EN DIEZ AÑOS")
    T(505.9, "hands", 3, "LA PRIMERA VEZ, AGARRADO AL VOLANTE", size=62)
    T(508.4, "radio", 0, "LA NÚMERO 5.000, CAMBIANDO LA ESTACIÓN DE RADIO", size=56)
    PG(511.3, 72, "UN MARTES DE OCTUBRE DE 1989", "Torre del reloj de Santa Cruz después del terremoto", "J.C. Tinsley", m="up", size=62, col=YELLOW)
    CARD(514.0, [("17 DE OCTUBRE DE 1989", 70, GREYC, 0.36, 0.0), ("5:04 P. M.", 190, YELLOW, 0.54, 0.3)])
    PG(516.5, 75, "EL TERREMOTO DE LOMA PRIETA", "Rescate en el Pacific Garden Mall, Santa Cruz, 1989", "C.E. Meyer", m="in", size=70)
    MAP(521.1, "h7_loc", [(0, -121.96, 37.10, 1.0), (3.0, -121.94, 37.08, 1.05)],
        [R(SR17, 0.0, 0.1, YELLOW, 6), dict(type="pin", at="h7_epic", t0=0.2, label="EPICENTRO", side="r", box=True, size=40, color=RED_)],
        [Badge("AQUÍ MISMO, EN ESTAS MONTAÑAS", 0.3, None)])
    PG(524.2, 67, "CUATRO DERRUMBES ENORMES TAPARON LA CARRETERA", VS17, "C.E. Meyer", m="l", size=56)
    PG(526.7, 68, "LA HIGHWAY 17 SE CERRÓ POR COMPLETO", VS17, "C.E. Meyer", m="in", size=62, col=RED_)
    MAP(528.9, "h7_reg", [(0, -122.05, 37.13, 1.45), (5.0, -122.06, 37.15, 1.55)],
        [R(SR17, 0.0, 0.1, RED_, 6, dash=12), R(SR9, 0.4, 2.4, YELLOW, 7, traffic=10, speed=90), PIN("h7_boulder", "BOULDER CREEK", 1.6, "l", 32),
         PIN("h7_felton", "FELTON", 1.0, "l", 30), LAB((-122.09, 37.22), "LA CARRETERA 9", 2.2, 38, YELLOW)],
        [Badge("CARAVANAS DE CARROS COMPARTIDOS", 0.3, None)])
    T(534.1, "redroad", 3, "OTRA CARRETERA DE MONTAÑA, TODAVÍA MÁS ESTRECHA", size=56)
    CARD(537.2, [("6 DÍAS DESPUÉS", 90, WHITE, 0.38, 0.0), ("REABRE", 150, GREEN_, 0.55, 0.3), ("CON REGLAS DE TIEMPOS DE GUERRA", 56, YELLOW, 0.7, 1.0)])
    G(541.6, G19.checklist, items=("3 PERSONAS O MÁS POR CARRO", "CONVOYES ESCOLTADOS POR LA PATRULLA", "CAMIONES: SOLO DE NOCHE"),
      title="LA 17 DESPUÉS DEL TERREMOTO", t0=0.0)
    T(547.6, "nlights", 3, "LOS CAMIONES, SOLO DE NOCHE", size=66)
    T(549.5, "dashn", 9, "HUBO QUIEN SALÍA DE MADRUGADA PARA NO PERDER SU CONVOY", size=52)
    G(552.9, G19.bars, items=(("ANTES", 40, GREYC), ("CON LOS CONVOYES", 240, RED_)), unit="MINUTOS",
      title="EL VIAJE: DE 40 MINUTOS A HASTA 4 HORAS", maxv=240)
    T(556.3, "bus", 0, "DE ESOS DÍAS NACIÓ UN AUTOBÚS", size=66)
    CARD(558.0, [("HIGHWAY 17 EXPRESS", 120, YELLOW, 0.44, 0.0), ("TODAVÍA HOY SUBE Y BAJA LA SIERRA", 60, WHITE, 0.6, 0.5)])
    T(562.7, "traffic", 2, "AL MES, LA CARRETERA VOLVIÓ A LA NORMALIDAD", size=60)
    T(565.4, "carpool", 0, "MUCHOS HABÍAN EMPEZADO A COMPARTIR CARRO POR OBLIGACIÓN…", size=52)
    T(568.5, "hands", 4, "…Y VOLVIERON ENSEGUIDA A CRUZAR SOLOS", size=62)
    T(570.9, "aerial", 4, "EN CUANTO LA MONTAÑA LES DEVOLVIÓ LA CARRETERA…", size=56)
    T(573.0, "jam", 6, "…VOLVIERON A LO DE SIEMPRE", size=66)
    CNT(574.9, C("traffic", 0, 4.0), 0, 65000, "{:,.0f}", "VEHÍCULOS AL DÍA · HOY", size=180)
    T(578.4, "beachgear", 2, "LA CARRETERA DE LA HIELERA Y LA TOALLA…", size=60)
    T(w("termo", 580.6) - 0.5, "termo", 0, "…ES LA DEL TERMO Y EL GAFETE", size=66)
    q1(582.8, C("drain", 4, g="dark"), badge="LA RESPUESTA A LA PREGUNTA 1")
    T(589.5, "aerial", 6, "HACE EL TRABAJO DE UNA GRAN AUTOPISTA…", size=60, start=3.0)
    T(592.3, "oldroad", 4, "…CON EL CUERPO DE UNA CARRETERA DE LOS AÑOS 30", size=58)
    T(595.3, "freeway", 1, "EL TRÁFICO DE UNA INTERESTATAL…", size=62)
    T(w("playa", 598.4) - 0.6, "mtn", 8, "…Y CURVAS PENSADAS PARA IR A LA PLAYA", size=60)
    G(599.6, G24.shoulder, t0=-1.2)
    T(601.4, "storm", 3, "Y LA LLUVIA MÁS FUERTE CAE EN PLENA TEMPORADA DE TRABAJO", size=52)
    CNT(605.4, C("jam", 7), 0, 65000, "{:,.0f} CARROS", "LOS CHOQUES CABEN DE SOBRA", size=150)
    T(609.5, "wet", 5, "SI LA CARRETERA ES IGUAL DE TRAICIONERA PARA TODOS…", size=56)
    T(612.6, "beachgear", 3, "…EL DE AFUERA DEBERÍA LLEVARSE LA PEOR PARTE", size=58)
    T(615.6, "hands", 5, "PERO LAS PISTAS APUNTAN A LOS DE CASA", size=66, col=YELLOW)
    T(618.1, "empty", 0, "HUBO UN AÑO EN QUE LA CARRETERA SE QUEDÓ SIN MUCHOS DE ELLOS", size=50)
    CARD(621.9, [("YA LLEGAREMOS AHÍ", 110, WHITE, 0.5, 0.0)])

    # ============================== LA PRIMERA PISTA (623.8 - 788.3): Laurel Curve
    add(623.8, *portada("LA PRIMERA PISTA", C("redroad", 0, 3.0), None, "UNA CURVA CON PUERTA PROPIA"), tr="flash", td=0.2, tex=CLEAN)
    MAP(628.3, "h7_sum", [(0, -121.983, 37.130, 0.9), (4.2, -121.976, 37.106, 1.25)],
        [R(SR17[_SUM - 90:_SUM + 20], 0.0, 0.1, YELLOW, 7), PIN("h7_summit", "LA CIMA", 0.1, "l", 34),
         PIN("h7_laurel", "LAUREL CURVE", 1.6, "r", 40)], [Badge("DEL LADO DE SANTA CRUZ, AL SUR DE LA CIMA", 0.3, None)])
    G(632.9, G24.laurel, mode="gap", t0=-0.4)
    T(636.3, "redwoods", 4, "LO DEJARON ABIERTO PARA LOS QUE VIVEN EN LA SIERRA", size=54)
    G(639.8, G24.laurel, mode="gap", t0=0.0)
    T(645.0, "redroad", 4, "UNA COMODIDAD PARA UNOS POCOS…", size=62)
    T(647.2, "traffic", 3, "…EN UNA CARRETERA DE DECENAS DE MILES DE CARROS", size=56)
    CARD(650.5, [("AQUEL HUECO", 110, WHITE, 0.42, 0.0), ("SALIÓ CARO", 140, RED_, 0.58, 0.3)])
    G(652.2, G24.one_in, n=4, k=1, kind="car", title="1 DE CADA 4",
      sub="CHOQUES DEL LADO DE SANTA CRUZ · 2004-2010 · EN ESA CURVA")
    T(658.2, "chp", 0, "LOS CHOQUES CON HERIDOS ERAN HORRIBLES…", size=60)
    T(662.1, "crash", 8, "…PORQUE MUCHOS ERAN DE FRENTE", size=66)
    G(663.9, G24.laurel, mode="crash", t0=-0.2)
    T(668.3, "wet", 6, "UNA MAÑANA DE MARZO DE 2012, CON LLUVIA", size=60, col=YELLOW)
    T(671.4, "drain", 5, "UN CARRO BAJABA HACIA SANTA CRUZ MÁS RÁPIDO DE LA CUENTA", size=52)
    T(675.3, "wet", 11, "Y PERDIÓ EL CONTROL", size=80)
    G(676.9, G24.laurel, mode="crash", t0=-1.0)
    CARD(681.0, [("EN LA CAMIONETA:", 70, GREYC, 0.34, 0.0), ("2 ADULTOS Y UN NIÑO DE 5 AÑOS", 84, WHITE, 0.5, 0.3),
                 ("LOS TRES, AL HOSPITAL", 70, YELLOW, 0.66, 1.4)])
    CARD(687.0, [("EL CONDUCTOR DEL PRIMER CARRO", 70, WHITE, 0.42, 0.0), ("MURIÓ ALLÍ MISMO", 110, RED_, 0.58, 0.4)])
    T(689.5, "jam", 8, "LA 17 SE QUEDÓ CERRADA HACIA EL NORTE DURANTE HORAS", size=54)
    CARD(693.3, [("ESTA VEZ, EL QUE MURIÓ", 80, WHITE, 0.42, 0.0), ("SÍ ERA DE AFUERA", 120, YELLOW, 0.58, 0.4)])
    MAP(695.7, "h7_reg", [(0, -121.82, 37.74, 1.05), (0.5, -121.82, 37.74, 1.05), (2.7, -121.95, 37.24, 1.15)],
        [PIN("h7_brentwood", "BRENTWOOD", 0.1, "r", 36), PIN("h7_sanjose", "SAN JOSÉ", 1.2, "r", 30),
         PIN("h7_laurel", "LAUREL CURVE", 2.2, "l", 34),
         R([M.COORDS["h7_brentwood"], (-121.80, 37.70), M.COORDS["h7_sanjose"], M.COORDS["h7_losgatos"], M.COORDS["h7_laurel"]], 0.4, 2.2, WHITE, 5, dash=14)],
        [Badge("AL OTRO LADO DE LA BAHÍA", 0.3, None)])
    T(698.8, "redroad", 5, "PERO EL HUECO ERA PARA LA COMODIDAD DE LOS DE ADENTRO", size=52)
    CARD(702.2, [("ESTA VEZ NADIE ESPERÓ", 100, WHITE, 0.46, 0.0), ("OTRO ESTUDIO", 100, YELLOW, 0.6, 0.3)])
    G(704.4, G24.laurel, mode="closed", t0=-0.1)
    T(711.8, "traffic", 4, "Y LOS CHOQUES BAJARON", size=80, col=GREEN_)
    CARD(713.5, [("LO LLAMATIVO:", 80, GREYC, 0.42, 0.0), ("QUIÉNES PROTESTARON", 110, WHITE, 0.58, 0.3)])
    CNT(715.7, C("redroad", 6), 0, 100, "MÁS DE {:.0f}", "FAMILIAS DE LAUREL ROAD")
    G(718.2, G24.laurel, mode="uturn", t0=-0.2)
    T(724.0, "summit", 0, "HUBO HASTA UNA REUNIÓN EN LA CIMA CON EL SUPERVISOR DEL CONDADO", size=48)
    T(727.6, "summit", 1, "PARA VER SI SE PODÍA VOLVER ATRÁS", size=62)
    CARD(729.7, [("EL HUECO", 110, WHITE, 0.42, 0.0), ("NO VOLVIÓ", 140, YELLOW, 0.58, 0.3)])
    T(731.5, "redroad", 7, "PERO LA PROTESTA DEJÓ ALGO CLARO", size=62)
    CARD(733.7, [("MEDIA HORA MÁS DE CAMINO", 90, YELLOW, 0.42, 0.0), ("PESABA MÁS QUE EL RIESGO", 90, WHITE, 0.58, 0.6)])
    G(737.2, G24.laurel, mode="puma", t0=0.0)
    T(740.9, "puma", 0, "PARA QUE LOS PUMAS CRUZARAN SIN PISAR EL ASFALTO", size=54)
    T(743.6, "puma", 1, "LOS PUMAS TUVIERON SU PASO", size=70)
    T(745.3, "jam", 9, "LOS CONDUCTORES SE QUEDARON CON LA MISMA MONTAÑA Y LA MISMA PRISA", size=48)
    T(749.7, "chp", 4, "DURANTE UN TIEMPO, PARECIÓ QUE LA PRISA TENÍA ARREGLO", size=54)
    CARD(752.8, [("FINALES DE LOS 90", 70, GREYC, 0.36, 0.0), ("LA 17: ZONA DE ALTO RIESGO", 100, RED_, 0.52, 0.3),
                 ("DE CHOQUES", 70, WHITE, 0.66, 0.7)])
    CARD(757.9, [("1999", 200, YELLOW, 0.42, 0.0), ("NACE UN PROGRAMA PARA DOMARLA", 64, WHITE, 0.62, 0.4)])
    CARD(761.5, [("SAFE ON SEVENTEEN", 120, GREEN_, 0.5, 0.0)])
    G(762.8, G19.checklist, items=("MÁS PATRULLAS", "MÁS MUROS", "PAVIMENTO ESPECIAL", "MULTAS"), title="SAFE ON 17 · 1999", t0=0.0)
    T(767.3, "chp", 6, "PARTE DE LAS PATRULLAS EXTRA LA PAGA CADA DUEÑO DE CARRO DEL CONDADO", size=48)
    G(771.7, G24.plus_dollar, t0=-0.4)
    CARD(774.4, [("FUNCIONÓ", 150, GREEN_, 0.5, 0.0)])
    G(775.0, G19.bars, items=(("ANTES DEL PROGRAMA", 250, GREYC), ("DESPUÉS", 165, GREEN_)), unit="AL AÑO",
      title="CHOQUES CON HERIDOS O MUERTOS", maxv=260, note="CIFRAS APROXIMADAS")
    T(780.9, "crash", 7, "PERO LOS CHOQUES NO SE QUEDARON AHÍ", size=62)
    T(783.4, "longexp", 1, "CON LOS AÑOS VOLVIERON A SUBIR", size=66, col=RED_)
    T(785.3, "chp", 7, "COMO SI LOS CONDUCTORES SE ACOSTUMBRARAN A LAS PATRULLAS", size=52)

    # ============================== EL GIRO (788.3 - 902.3): New Year's Eve 2005
    add(788.3, *portada("LA ÚLTIMA NOCHE DE 2005", C("nlights", 4, 2.0), "31 DE DICIEMBRE"), tr="flash", td=0.2, tex=CLEAN)
    CARD(792.2, [("TENIENTE MICHAEL WALKER", 100, WHITE, 0.44, 0.0), ("PATRULLA DE CAMINOS DE CALIFORNIA (CHP)", 54, YELLOW, 0.6, 0.4)])
    T(795.1, "flares", 3, "NO TENÍA POR QUÉ ESTAR EN LA CARRETERA ESA NOCHE", size=56)
    CARD(798.8, [("LLEVABA SOLO", 70, GREYC, 0.36, 0.0), ("7 MESES", 170, YELLOW, 0.53, 0.2), ("EN SANTA CRUZ", 70, WHITE, 0.7, 0.5)])
    CARD(801.4, [("ERA SUPERVISOR", 90, WHITE, 0.38, 0.0), ("«NUNCA MANDABA A NADIE A HACER", 64, GREYC, 0.54, 0.6),
                 ("ALGO QUE NO HICIERA ÉL»", 64, GREYC, 0.64, 0.9)])
    T(806.6, "nlights", 7, "MANDÓ A SUS AGENTES A PASAR EL AÑO NUEVO CON SU FAMILIA", size=52)
    T(w("patrullar", 810.0) - 0.8, "chp", 8, "Y SALIÓ ÉL A PATRULLAR", size=74, col=YELLOW)
    T(812.9, "redwoods", 5, "ENTRE SEMANA VIVÍA EN UNA CASA RODANTE CERCA DE SU PUESTO", size=50)
    CARD(815.6, [("LOS FINES DE SEMANA", 70, GREYC, 0.4, 0.0), ("VOLVÍA CON SU ESPOSA Y SUS DOS HIJAS", 76, WHITE, 0.56, 0.3)])
    T(819.9, "storm", 4, "POCO ANTES DE LAS 10 DE LA NOCHE · LLUEVE CON FUERZA", size=52, col=YELLOW)
    T(822.6, "slide", 0, "UN CARRO ATASCADO EN EL LODO JUNTO A LA 17", size=60)
    MAP(825.9, "h7_sum", [(0, -121.980, 37.125, 1.0), (1.8, -121.977, 37.118, 1.3)],
        [R(SR17[_SUM - 90:_SUM + 1], 0.0, 0.1, YELLOW, 7), PIN("h7_glenwood", "GLENWOOD DRIVE", 0.2, "r", 38)],
        [Badge("CERCA DE GLENWOOD DRIVE", 0.3, None)])
    GT(829.2, G24.night, "UN CAMIÓN DE CALTRANS SE COLOCÓ DETRÁS PARA PROTEGER LA ZONA", size=48, mode="flares", t0=-2.5)
    T(832.6, "wet", 9, "EL TENIENTE ESTABA EN EL PAVIMENTO…", size=62)
    T(835.0, "flares", 1, "…PONIENDO BENGALAS PARA AVISAR A LOS QUE BAJABAN", size=56)
    G(837.6, G24.night, mode="flares", t0=-2.0)
    T(839.8, "nlights", 8, "DESDE LA CIMA SEGUÍAN LLEGANDO FAROS, UNO DETRÁS DE OTRO", size=52)
    T(843.7, "nlights", 9, "LA ÚLTIMA NOCHE DEL AÑO", size=72)
    T(845.0, "dashn", 3, "MUCHOS IBAN A UNA CENA O VOLVÍAN DE UNA", size=60)
    G(849.0, G24.night, mode="skid", t0=-0.6)
    CARD(852.5, [("GOLPEÓ EL MURO DEL MEDIO", 84, WHITE, 0.42, 0.0), ("Y DESPUÉS EL CAMIÓN", 84, WHITE, 0.56, 0.6),
                 ("QUE SALIÓ EMPUJADO CONTRA WALKER", 70, RED_, 0.7, 1.8)])
    CARD(857.5, [("TTE. MICHAEL WALKER", 90, WHITE, 0.4, 0.0), ("MURIÓ ESA NOCHE EN EL HOSPITAL", 64, GREYC, 0.55, 0.4),
                 ("47 AÑOS · 24 DE SERVICIO", 76, YELLOW, 0.69, 1.0)])
    T(862.0, "chp", 0, "UNO DE SUS HERMANOS TAMBIÉN ERA DE LA PATRULLA", size=58, g="dark")
    T(866.1, "flares", 5, "EL TRABAJADOR DE CALTRANS QUEDÓ CON LAS PIERNAS ROTAS", size=54)
    CARD(869.3, [("EL CONDUCTOR DEL AUDI", 84, WHITE, 0.42, 0.0), ("TAMBIÉN MURIÓ", 110, RED_, 0.58, 0.3)])
    MAP(871.6, "h7_reg", [(0, -122.08, 37.12, 1.5), (3.4, -122.09, 37.13, 1.6)],
        [R(SR17, 0.0, 0.1, YELLOW, 6), PIN("h7_boulder", "BOULDER CREEK", 0.2, "l", 38), PIN("h7_glenwood", "GLENWOOD", 0.6, "r", 30)],
        [Badge("31 AÑOS · VECINO DE ESTAS MISMAS MONTAÑAS", 0.3, None)])
    T(877.0, "redroad", 8, "ESA CARRETERA ERA LA DE SU CASA", size=70)
    G(879.2, G24.memorial_sign)
    G(883.3, G24.halfstaff)
    G(888.6, G24.memorial_sign, t0=-2.0)
    T(891.3, "traffic", 5, "MILES PASAN JUNTO A ÉL CADA MAÑANA, Y NADIE LO LEE", size=56)
    CARD(895.6, [("AHÍ ESTÁ", 90, WHITE, 0.36, 0.0), ("EL MISTERIO DE VERDAD", 110, YELLOW, 0.52, 0.3)])
    T(897.4, "hands", 0, "SI LOS DE CASA CONOCEN CADA CURVA…", size=62, g="dark")
    T(899.4, "marks", 1, "¿POR QUÉ LOS NÚMEROS SIGUEN APUNTANDO A ELLOS?", size=58, col=YELLOW)

    # ============================== HOY (902.3 - 1014.8)
    add(902.3, *portada("LA MONTAÑA", C("mtnfog", 0, 2.0), None, "LO PRIMERO QUE UNO SOSPECHARÍA"), tr="flash", td=0.2, tex=CLEAN)
    T(905.2, "storm", 5, "Y SIGUE IGUAL DE BRAVA", size=80)
    PF(907.3, 4166941498, "FEBRERO DE 2023", "«Snow Over 17», la nieve sobre la Highway 17", m="in", col=YELLOW, size=80)
    CNT(909.1, C("snow", 0, 2.0), 0, 9, "{:.0f} PULGADAS", "DE NIEVE CERCA DE LOS GATOS", size=170)
    T(912.2, "snow", 1, "Y LA 17 SE CERRÓ", size=90, col=RED_, start=2.0)
    T(913.9, "tow", 3, "ESE MISMO AÑO, LAS GRÚAS DE SERVICIO…", size=62)
    T(w("diario", 919.2) - 1.0, "tow", 1, "…SACARON CARROS DE LAS ORILLAS CASI A DIARIO", size=56)
    T(920.0, "snow", 2, "PERO LOS INFORMES DE CADA AÑO NO HABLAN DE NIEVE", size=54)
    CARD(923.4, [("HABLAN DE OTRA COSA", 110, YELLOW, 0.5, 0.0)])
    CARD(925.0, [("2025", 150, WHITE, 0.36, 0.0), ("EL MES CON MÁS HERIDOS: MARZO", 76, YELLOW, 0.55, 0.4),
                 ("NO JULIO NI AGOSTO", 76, GREYC, 0.69, 3.4)])
    MAP(929.9, "h7_reg", [(0, -121.98, 37.16, 1.45), (5.8, -121.97, 37.20, 1.55)],
        [R(SC_SIDE, 0.0, 0.6, (150, 150, 150), 7), R(SCL_SIDE, 0.4, 1.6, RED_, 9), PIN("h7_summit", "LA CIMA", 0.2, "l", 32),
         PIN("h7_losgatos", "LOS GATOS", 1.2, "r", 32), LAB((-121.80, 37.24), "2 DE CADA 3 CHOQUES", 1.8, 46, RED_),
         LAB((-121.80, 37.20), "LADO DE SANTA CLARA", 2.4, 34)], [Badge("EL TRAMO DE LOS QUE VAN A TRABAJAR AL VALLE", 0.3, None)])
    G(936.3, G24.causes, t0=0.0, step=0.9)
    T(944.0, "scbeach", 4, "NINGUNA SUENA A TURISTA PERDIDO", size=66)
    T(946.7, "hands", 1, "SUENAN A ALGUIEN CON PRISA POR UN CAMINO QUE CREE CONOCER", size=50)
    T(949.2, "traffic", 6, "CLARO: HAY MUCHOS MÁS CARROS DE CASA QUE DE AFUERA", size=54)
    T(953.3, "jam", 0, "ASÍ QUE ES LÓGICO QUE CHOQUEN MÁS", size=64)
    T(955.4, "empty", 1, "PARA SABER SI EL PROBLEMA ES CONOCERLA…", size=60)
    T(957.6, "empty", 2, "…HABRÍA QUE SACAR DE GOLPE A LOS DE CASA", size=62)
    CARD(961.0, [("NADIE EN SU SANO JUICIO", 90, WHITE, 0.42, 0.0), ("HARÍA ESE EXPERIMENTO", 90, YELLOW, 0.57, 0.5)])
    T(964.2, "dashn", 4, "PONTE EN EL LUGAR DE ALGUIEN QUE LLEVA 10 AÑOS CRUZÁNDOLA", size=50)
    T(967.6, "hwysign", 0, "YA NO MIRAS LOS LETREROS, PORQUE TE LOS SABES", size=56)
    T(970.6, "crack", 0, "SABES DÓNDE ESTÁ CADA BACHE", size=66)
    T(972.5, "phone", 0, "EN QUÉ CURVA SE VA LA SEÑAL DEL CELULAR", size=60)
    T(974.3, "brake", 2, "Y EN CUÁL HAY QUE FRENAR UN POQUITO", size=62)
    T(976.6, "traffic", 7, "CONOCES HASTA A LOS DE LOS OTROS CARROS", size=60)
    T(978.4, "tailrain", 0, "EL DE LA CAMIONETA ROJA QUE SIEMPRE VA PEGADO", size=56)
    T(981.2, "aerial", 1, "EL QUE REBASA EN LA CURVA LARGA", size=62, start=5.0)
    T(983.1, "hands", 2, "BAJAS LA VALLEY SURPRISE CON UNA MANO…", size=60)
    T(985.2, "radio", 3, "…MIENTRAS BUSCAS UNA CANCIÓN", size=64)
    CARD(986.8, [("Y NUNCA TE HA PASADO NADA", 96, WHITE, 0.44, 0.0), ("TODAVÍA", 150, RED_, 0.6, 1.8)])
    CNT(989.7, C("crash", 10), 0, 279, "{:.0f}", "CHOQUES CON HERIDOS O MUERTOS · 2019", size=220)
    CARD(994.4, [("EL RÉCORD DEL PROGRAMA", 96, RED_, 0.42, 0.0), ("Y ESO QUE LA PATRULLA PUSO CIENTOS DE HORAS EXTRA", 56, WHITE, 0.58, 1.2)])
    T(1000.5, "longexp", 2, "AL AÑO SIGUIENTE, SIN QUE NADIE LO PLANEARA…", size=58)
    T(1003.2, "empty", 3, "…LA PRUEBA QUE NINGÚN INGENIERO SE HABRÍA ATREVIDO A HACER SE HIZO SOLA", size=46)
    SUBS(1007.4, C("mtn", 1, 3.0), "SI LLEGASTE HASTA AQUÍ SIN ROZAR EL MURO")
    SUBS(1012.0, C("aerial", 0, 8.0))

    # ============================== CONCLUSIÓN (1014.8 - 1095.3)
    CARD(1014.8, [("QUEDA", 90, WHITE, 0.42, 0.0), ("LA GRAN PREGUNTA", 120, YELLOW, 0.58, 0.3)])
    q2(1016.9, C("marks", 3, g="dark"), badge="LA GRAN PREGUNTA")
    CARD(1021.0, [("2020", 220, YELLOW, 0.46, 0.0), ("LLEGA LA PANDEMIA", 76, WHITE, 0.66, 0.4)])
    T(1022.6, "wfh", 7, "MUCHOS DE LOS QUE CRUZABAN CADA MAÑANA SE PUSIERON A TRABAJAR DESDE CASA", size=46)
    T(1027.0, "empty", 4, "LA CARRETERA NO CAMBIÓ EN NADA", size=70)
    T(1028.9, "scbeach", 0, "CUANDO REABRIERON LAS PLAYAS, LOS DE AFUERA VOLVIERON", size=54, start=3.0)
    T(1032.3, "empty", 5, "LOS QUE FALTABAN ERAN LOS DE CASA", size=66, col=YELLOW)
    G(1034.3, G19.bars, items=(("2019", 279, RED_), ("2020", 143, GREEN_)), unit="CHOQUES CON HERIDOS O MUERTOS",
      title="SIN LOS DE CASA: CASI LA MITAD", maxv=290)
    T(1041.0, "empty", 6, "ESE AÑO HUBO MENOS CARROS EN GENERAL…", size=60)
    T(1043.7, "mtn", 9, "…PERO ES LA PISTA MÁS CLARA QUE HA DADO ESTA CARRETERA", size=52)
    T(1046.6, "jam", 1, "CUANDO LOS DE CASA VOLVIERON…", size=64)
    T(1048.3, "longexp", 3, "…LOS CHOQUES VOLVIERON A SUBIR", size=66, col=RED_)
    G(1050.2, G24.autopilot, t0=0.0)
    T(1056.4, "dashn", 5, "ACABARON MANEJANDO EN PILOTO AUTOMÁTICO", size=62)
    T(1058.3, "dashn", 6, "SIN VER LO QUE CAMBIABA A SU ALREDEDOR", size=62)
    CARD(1060.9, [("CONOCER EL CAMINO", 100, WHITE, 0.42, 0.0), ("TE HACE MIRAR MENOS", 110, YELLOW, 0.58, 0.8)])
    T(1064.3, "hands", 3, "EL DE AFUERA BAJA LA VALLEY SURPRISE CON MIEDO", size=56)
    T(1067.9, "radio", 4, "EL DE CASA, CON LA CABEZA EN OTRA PARTE", size=60)
    T(1071.2, "freeway", 2, "CAMBIA EL NOMBRE, Y ES TU CARRETERA", size=64)
    CARD(1073.5, [("LA 5 · LA 10 · LA 35 · LA 95", 100, YELLOW, 0.5, 0.0)])
    T(1077.6, "freeway", 3, "LA SALIDA QUE TOMAS SIN MIRAR", size=64)
    T(1079.5, "nlights", 10, "EL SEMÁFORO QUE YA SABES CUÁNTO DURA", size=62)
    G(1081.7, G24.curve, mode="map", t0=-2.0)
    CARD(1085.3, [("ES LA QUE YA", 100, WHITE, 0.42, 0.0), ("DEJASTE DE MIRAR", 130, YELLOW, 0.58, 0.2)])
    add(1087.2, C("mtn", 0, 20.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿EL QUE NO LA CONOCE…",
                                                                    line2="…O EL QUE SE LA SABE DE MEMORIA?",
                                                                    cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _declutter(_notes(S))

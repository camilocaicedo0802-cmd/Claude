"""The edit: every shot of the Lake Stevens locomotive video, synced to the voice-over (times in seconds)."""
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
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1065.87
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
    name = vid if isinstance(vid, str) and vid[:3] in ("mk_", "fp_", "dv_", "wv_") else f"mk_{vid}"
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


# ------------------------------------------------------------------ Lake Stevens specifics
U = lambda i: f"u_{i}.jpg"
F = lambda i: f"f_{i}.jpg"
RED_ = (232, 64, 56)
BLUE_ = (110, 170, 220)
GREEN_ = (90, 210, 120)
GOLD = (236, 190, 70)
CAP_LOC = "Library of Congress"
COVE = G18.COVE_LL
NAVY_CAP = ("Buzos de la Marina de EE. UU. · imagen ilustrativa", "DVIDS · dominio público")
HS = "Carol M. Highsmith · " + CAP_LOC

# clip pools (Mixkit only with the free licence; DVIDS = US Department of Defense, public domain)
POOL = {
    "lake": ["mk_4996", "mk_4699", "mk_3423", "mk_4995", "mk_5375", "mk_4997", "mk_4998", "mk_5003", "mk_41562", "mk_5002", "mk_43605", "mk_568"],
    "calm": ["mk_568", "mk_1704", "mk_18312", "mk_1202", "mk_41562", "mk_5002", "mk_4998"],
    "boat": ["mk_4699", "mk_4996", "mk_4995", "mk_5375", "mk_2049", "mk_3423"],
    "pier": ["mk_1197", "mk_48264"],
    "bubbles": ["mk_178", "mk_1273", "mk_180", "mk_177", "mk_186"],
    "diver": ["dv_1013236_39", "mk_4116", "dv_953292_51", "dv_1011713_0", "dv_952637_50"],
    "navyboat": ["dv_891025_3", "dv_614359_28", "dv_614359_0", "dv_1009850_0", "dv_953292_39"],
    "gear": ["dv_1020762_0", "dv_952637_6", "dv_1013236_9", "dv_1013236_48"],
    "screen": ["dv_614359_47", "dv_953292_45", "mk_4345"],
    "mud": ["dv_1001706_226", "dv_1001706_190", "dv_1001706_96", "dv_1001706_118"],
    "forest": ["mk_5022", "mk_5021", "mk_50847", "mk_40657", "mk_41574", "mk_43605", "mk_1875"],
    "fire": ["mk_52304", "mk_3463", "mk_1243", "mk_2709", "mk_5280"],
    "train": ["mk_3024", "mk_1594", "mk_4461", "mk_4462", "mk_40659"],
    "works": ["mk_3970", "mk_4153", "mk_1459", "mk_1457", "mk_1436", "mk_4125", "mk_2088"],
    "office": ["mk_39856", "mk_4835", "mk_1439", "mk_39838"],
    "camera": ["mk_1512", "mk_3654", "mk_3675", "mk_2374", "mk_2378"],
}


def _avail(n):
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0):
    L_ = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L_:
        MISSING.append(theme)
        return Solid("dark_grid")
    return V(L_[k % len(L_)], None, start, g, z0, z1, speed)


def D(name, start=0.0, g="doc", z0=1.04, z1=1.12, speed=1.0):
    """DVIDS cut (slight zoom: no channel bugs in the corners; the Okinawa clips carry a bug bottom-right: crop harder)."""
    if name.startswith("dv_953292"):
        return V(name, None, start, g, 1.24, 1.3, speed, cx=0.44, cy=0.44)
    return V(name, None, start, g, z0, z1, speed)


def W_(stem, fallback, m="in", g="doc"):
    """Wikimedia Commons picture by file-name stem, else the fallback base."""
    for f in sorted(os.listdir(IMG)):
        if f.startswith("w_" + stem):
            return kb(f, m, g)
    return fallback


def LC(lid, fallback, cap, g="archival"):
    return L(lid, fallback, cap + " · " + CAP_LOC, g)


def _card(t, dur, lines=()):
    from gfx import background
    img = background("dark_grid", t)
    for tx, sz, col, y, t0 in lines:
        G2.label(img, tx, 960, 1080 * y, ease_out(prog(t, t0, 0.4)), sz, col)
    return img


def _stopwatch(img, t, dur, n0=5, rate=1.0, y=0.5):
    left = max(0, n0 - int(t * rate))
    G2.label(img, f"{left} S", 960, 1080 * y, 1.0, 220, RED_ if left < 3 else YELLOW)


def _declutter(S):
    """Photo captions (bottom-left) and bottom text overlap: move the text to the top, or the caption above the text."""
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


def lake(mode, **kw):
    return cus(G18.lake, mode=mode, **kw)


def lakew(mode, a, b=1.0, **kw):
    """A phase of the lake animation: local time a + b*t."""
    return Custom(lambda t, d: G18.lake(a + b * t, d + a, mode=mode, **kw))


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def q1(t0, badge="PREGUNTA 1", base=None):
        add(t0, base or D("dv_1013236_39", 1.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Cómo podía esconderse una locomotora entera en un rincón que todo el pueblo conocía?", ("esconderse", "entera"), size=66),
            tr="glitch", td=0.3, tex=DARK)

    def q2(t0, badge="PREGUNTA 2", base=None):
        add(t0, base or C("calm", 1, 2.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Y por qué, más de un siglo después, nadie la ha sacado de ahí?", ("siglo", "nadie", "sacado"), size=72),
            tr="glitch", td=0.3, tex=DARK)

    wa_cams = [(0, -121.5, 47.6, 0.55), (2.2, -122.07, 48.01, 1.5)]
    WHID, MARY, LSV = (-122.655, 48.35), (-122.1771, 48.0518), (-122.064, 48.015)

    # ============================== INTRO (0 - 42.8): very fast, almost all video
    add(0.0, C("calm", 0, 2.0), [rich("IMAGINA UN PUEBLO…", ("pueblo…",), 0.2, step=0.09, y=0.84, size=72, maxw=0.86)], tex=CLEAN)
    add(w("80", 2.6) - 0.3, C("calm", 1, 3.0), [Counter(0, 80, "{:.0f} AÑOS", "DISCUTIENDO", 0.1, 1.2, (0.5, 0.44), 150)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("fondo", 3.8) - 0.2, C("bubbles", 0, 2.0, "dark"), [big("EN EL FONDO DE SU PROPIO LAGO", 0.0, 0.86, 70)], tex=DARK)
    add(w("60", 5.5) - 0.3, kb("l_34254.jpg", "punch", "doc"), [Counter(0, 60, "{:.0f} TONELADAS", "UNA LOCOMOTORA DE", 0.1, 1.0, (0.5, 0.42), 130),
                                                             Caption("Locomotora Shay (otro lugar)", HS, 0.4)], tex=CLEAN, post=postshake(3))
    add(w("lake", 7.6) - 0.2, mp("ls_wa", wa_cams, [dict(type="pin", at="ls_lake", t0=1.2, label="LAKE STEVENS", side="r", box=True, size=46),
                                                    dict(type="label", at=(-120.9, 47.3), text="WASHINGTON", t0=0.4, size=46, box=True)]),
        tr="zoom", td=0.2, tex=GFX)
    add(w("viejos", 9.8) - 0.2, kb(U("73OJLcahQHg"), "in", "faded"), [big("LOS MÁS VIEJOS JURABAN…", 0.1, 0.86, 70)], tex=ARCH)
    add(w("niños", 11.0) - 0.2, C("pier", 1, 1.0), [big("…QUE DE NIÑOS BAJABAN BUCEANDO", 0.0, 0.86, 66)], tr="whip_r", td=0.15, tex=CLEAN)
    add(w("campana", 13.3) - 0.5, lakew("kid", 3.0, 1.0), [big("A TOCARLE LA CAMPANA", 0.0, 0.14, 70, YELLOW)], tex=GFX)
    add(w("raro", 14.6) - 0.3, cus(G18.cove, cams=((0, -122.075, 48.003, 9.0), (2.2, -122.069, 48.012, 3.2)),
                                   pins=((0.8, COVE, "EL MISMO RINCÓN", "r"),)), [big("Y TODOS SEÑALABAN EL MISMO RINCÓN", 0.2, 0.9, 58, YELLOW)],
        tr="zoom", td=0.2, tex=GFX)
    add(w("bajaron", 18.2) - 0.3, D("dv_1013236_39", 0.0, "cold"), [big("AL FINAL BAJARON LOS BUZOS", 0.0, 0.86, 70)], tr="flash", td=0.15, tex=DARK)
    add(w("equipos", 19.6) - 0.3, D("dv_1011713_0", 2.0, "cold"), [big("VARIOS EQUIPOS PEINARON ESE RINCÓN", 0.0, 0.86, 62), Caption(*NAVY_CAP, 0.3)], tex=CLEAN)
    add(w("otra", 22.5) - 0.3, D("dv_1013236_24", 0.0, "cold"), [big("UNA Y OTRA VEZ", 0.0, 0.86, 76)], tex=CLEAN)
    add(w("manos", 24.4) - 0.5, D("dv_1013236_48", 1.0, "cold"), [big("Y SIEMPRE SUBIERON CON LAS MANOS VACÍAS", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("tornillo", 25.9) - 0.4, kb(U("0x6wy2keS20"), "punch", "dark"), [Stamp("NI UN TORNILLO", 0.1, RED_, (0.5, 0.45), -6, 110)], tr="whip_l", td=0.15,
        tex=DARK, post=postshake(3))
    add(w("muchos", 27.0) - 0.2, C("calm", 0, 6.0, "dark"), [big("PARA MUCHOS, AHÍ ABAJO NUNCA HUBO NADA", 0.0, 0.86, 62)], tex=DARK)
    add(w("abuelos", 30.2) - 0.4, kb(U("cqgnUEOaW00"), "in", "faded"), [big("PERO LOS ABUELOS NO MENTÍAN", 0.0, 0.86, 72, YELLOW)], tr="flash", td=0.15, tex=ARCH)
    add(w("tampoco", 31.6) - 0.6, D("dv_952637_50", 0.0, "cold"), [big("Y LOS BUZOS, TAMPOCO", 0.0, 0.86, 76, YELLOW)], tex=CLEAN)
    q1(w("cómo", 32.6) - 0.15)
    q2(w("por", 37.6) - 0.3)

    # ============================== DOS BANDOS (42.8 - 110.6)
    add(w("esa", 42.4) - 0.2, *portada("LA LOCOMOTORA DE LAKE STEVENS", C("lake", 0, 2.0), "WASHINGTON", "UN TREN EN EL FONDO DEL LAGO"), tr="flash", td=0.2,
        tex=CLEAN)
    add(w("familias", 45.4) - 0.5, kb(U("Q_Moi2xjieU"), "in", "warm"), [big("PARTIÓ FAMILIAS EN DOS", 0.1, 0.86, 76, YELLOW)], tex=CLEAN)
    add(w("abuelo", 47.6) - 0.3, fr(F(33109808400), "Familia a la mesa (archivo, sin restricciones conocidas)", "faded"),
        [big("UN ABUELO QUE JURABA HABERLE TOCADO LA CAMPANA", 0.1, 0.065, 52)], tex=ARCH)
    add(w("hijo", 49.6) - 0.3, cus(G18.two_sides, t0=0.0), tex=GFX)
    add(w("sentabas", 52.9) - 0.3, kb(U("EiL2KnuY0hc"), "down", "warm"), [big("TENÍAS QUE ELEGIR BANDO", 0.2, 0.86, 76, YELLOW)], tex=CLEAN)
    add(w("defendían", 57.0) - 0.3, C("pier", 0, 2.0), [big("LOS QUE LA DEFENDÍAN DABAN DETALLES", 0.0, 0.86, 62)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("inventan", 59.6) - 0.6, kb(U("1EYMue_AwDw"), "in", "cold"), [big("DE ESOS QUE NO SE INVENTAN", 0.0, 0.86, 70, YELLOW)], tex=CLEAN)
    add(w("muelle", 61.5) - 0.5, kb(U("RUKmMqWNe44"), "up", "doc"), [big("¿DESDE QUÉ MUELLE HABÍA QUE TIRARSE?", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("aguantar", 63.5) - 0.4, C("bubbles", 1, 4.0, "cold"), [FnOverlay(_stopwatch, n0=40, rate=6.0, y=0.4),
                                                              big("¿CUÁNTO HABÍA QUE AGUANTAR LA RESPIRACIÓN?", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("sombra", 65.6) - 0.3, V("mk_5375", None, 3.0), [big("UNA SOMBRA LARGA…", 0.0, 0.86, 76, YELLOW)], tex=CLEAN)
    add(w("lancha", 68.4) - 0.6, C("boat", 0, 5.0), [big("…QUE EN DÍAS CLAROS SE VEÍA DESDE UNA LANCHA", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("recién", 70.4) - 0.4, W_("Lake_Stevens_lakefront", kb(U("VdPV-r2hMsk")), "r"),
        [big("ENFRENTE, LOS RECIÉN LLEGADOS", 0.1, 0.86, 70), Caption("Casas junto al lago, Lake Stevens", "Wikimedia Commons · CC0", 0.3)], tr="whip_r", td=0.15,
        tex=CLEAN)
    add(w("semana", 74.6) - 0.6, kb(U("VdPV-r2hMsk"), "in", "doc"), [big("UNA CASA JUNTO AL AGUA PARA LOS FINES DE SEMANA", 0.0, 0.86, 56)], tex=CLEAN)
    add(w("cuento", 77.3) - 0.3, C("calm", 1, 1.0, "dark"), [big("«CUENTOS DE PUEBLO»", 0.0, 0.5, 110, YELLOW, "pop")], tex=DARK)
    add(w("tren", 79.0) - 0.4, kb(U("WyqSZPGxNLo"), "in", "doc"), [big("¿UN TREN EN EL LAGO DONDE SE BAÑAN NUESTROS HIJOS?", 0.0, 0.86, 54)], tex=CLEAN)
    add(w("familia", 82.4) - 0.4, kb(U("PRsIoBaL_aQ"), "l", "doc"), [big("Y NO ERA COSA DE UNA SOLA FAMILIA", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("distintas", 84.2) - 0.4, C("lake", 2, 2.0), [big("ERAN CASAS DISTINTAS…", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("rincón", 86.4) - 0.6, cus(G18.cove, cams=((0, -122.072, 48.008, 4.2), (2.0, -122.069, 48.0125, 2.6)), pins=((0.3, COVE, "EL MISMO RINCÓN", "r"),)),
        [big("…Y TODAS HABLABAN DEL MISMO RINCÓN", 0.1, 0.9, 58, YELLOW)], tex=GFX)
    add(w("dudaban", 87.5) - 0.3, C("boat", 1, 3.0), [big("LOS QUE DUDABAN TENÍAN SU ARGUMENTO", 0.0, 0.86, 62)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("tonto", 89.9) - 0.3, C("calm", 2, 2.0, "dark"), [big("Y NO ERA TONTO", 0.0, 0.5, 120, YELLOW, "pop")], tex=DARK)
    add(w("hierro", 91.6) - 0.6, kb(U("Fc-0gi4YylM"), "punch", "doc"), [big("SI AHÍ ABAJO HABÍA 60 TONELADAS DE HIERRO…", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("pieza", 95.0) - 0.6, C("diver", 1, 1.0, "cold"), [big("¿POR QUÉ NADIE SUBIÓ NUNCA UNA PIEZA?", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("foto", 96.0) - 0.2, kb(U("hCDDcGHMptk"), "in", "faded"), [big("NI UNA FOTO", 0.0, 0.5, 120, RED_, "pop")], tr="flash", td=0.1, tex=ARCH)
    add(w("metal", 97.6) - 0.3, kb(U("Pl40qW0MhgA"), "punch", "doc"), [big("NI UN TROZO DE METAL", 0.0, 0.5, 110, RED_, "pop")], tex=CLEAN)
    add(w("pez", 99.6) - 0.6, kb(U("8vK8BsTxHYw"), "in", "doc"), [big("LA CAMPANA ERA COMO EL PEZ QUE SE ESCAPA", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("grande", 103.4) - 0.8, kb(U("DuBM3dQbadQ"), "punch", "warm"), [big("CADA VEZ QUE LA CONTABAN, MÁS GRANDE", 0.0, 0.86, 62, YELLOW)], tex=CLEAN)
    add(w("quedaba", 104.6) - 0.6, C("calm", 0, 8.0, "dark"), [big("PERO QUEDABA UNA PREGUNTA…", 0.0, 0.86, 70)], tex=DARK)
    add(w("rara", 107.0) - 0.4, C("lake", 0, 8.0), [Darken(0.45)] + question("¿Qué hacía una locomotora en un lago de veraneo?", ("locomotora", "veraneo?"), size=80),
        tr="glitch", td=0.2, tex=CLEAN)

    # ============================== EL ASERRADERO (110.6 - 220.5)
    add(w("hace", 110.4) - 0.2, *portada("EL ASERRADERO", C("forest", 0, 2.0), "1907"), tr="whip_l", td=0.2, tex=CLEAN)
    add(w("fábrica", 114.2) - 0.6, C("forest", 1, 3.0), [big("UNA FÁBRICA QUE SE TRAGABA UN BOSQUE ENTERO", 0.0, 0.86, 58, YELLOW)], tex=CLEAN)
    add(w("1907", 118.9) - 0.4, mp("ls_wa", [(0, -122.13, 48.0, 1.6), (2.6, -122.12, 48.0, 2.2)],
                                    [dict(type="pin", at="ls_everett", t0=0.4, label="EVERETT", side="l", box=True, size=46),
                                     dict(type="pin", at="ls_lake", t0=1.2, label="LAKE STEVENS", side="r", box=True, size=46)]),
        [Badge("1907", 0.1, None)], tr="zoom", td=0.2, tex=GFX)
    add(w("wyatt", 121.0) - 0.3, W_("Everett_waterfront", cus(_card), "in", "archival"),
        [Darken(0.62), big("DOS HERMANOS DE EVERETT", 0.0, 0.34, 56, WHITE), big("WYATT Y BETHEL RUCKER", 0.2, 0.5, 120, YELLOW, "pop"),
         big("LEVANTAN UN ASERRADERO ENORME", 0.9, 0.66, 56, WHITE), Caption("Everett desde Rucker Hill, hacia 1910", "Dominio público", 0.3)], tex=ARCH)
    add(w("orilla", 123.4) - 0.4, cus(G18.cove, cams=((0, -122.075, 48.003, 6.0), (2.4, -122.069, 48.012, 3.0)), mill=0.6), [big("EN LA ORILLA NORTE", 0.1, 0.9, 60)],
        tex=GFX)
    add(w("terreno", 127.4) - 0.6, kb(U("dDKjrFzijbM"), "in", "cold"), [big("Y NO ELIGIERON UN BUEN TERRENO", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("pantano", 130.2) - 0.3, V("mk_5030", None, 2.0, "cold"), [Stamp("UN PANTANO", 0.1, YELLOW, (0.5, 0.4), -5, 110),
                                                                     big("JUSTO POR DONDE EL LAGO SE VACIABA", 0.3, 0.86, 60)], tex=CLEAN)
    add(w("pilotes", 135.2) - 0.8, LC("3b04327", C("forest", 2), "Pilote de 40 metros para un caballete, Cascadas, 1922"),
        [big("PILOTES DE MADERA CLAVADOS EN EL BARRO", 0.1, 0.065, 52)], tex=ARCH)
    add(w("medio", 138.6) - 0.6, W_("Sawmill_at_Monohan", kb(F(52423814725), "in", "archival"), g="archival"),
        [big("MEDIO EN TIERRA, MEDIO SOBRE EL AGUA", 0.1, 0.86, 62), Caption("Aserradero junto al agua (otro lugar)", "Dominio público", 0.3)], tex=ARCH)
    add(w("sanja", 141.7) - 0.6, cus(G18.cove, cams=((0, -122.066, 48.0145, 2.4),), mill=-1, ditch=0.3), [big("UNA ZANJA NUEVA PARA DESAGUAR EL LAGO", 0.1, 0.9, 56)],
        tex=GFX)
    add(w("ramal", 145.8) - 0.4, cus(G18.cove, cams=((0, -122.062, 48.017, 3.4),), mill=-1, ditch=-1, spur=0.2), [big("UN RAMAL DE TREN HACIA LA LÍNEA PRINCIPAL", 0.1, 0.9, 56)],
        tex=GFX)
    add(w("locomotoras", 149.0) - 0.6, kb(F(48871710208), "in", "archival"), [big("Y CON EL RAMAL, LAS LOCOMOTORAS", 0.1, 0.86, 64),
                                                                            Caption("Locomotora maderera (otro lugar)", "Flickr · marca de dominio público", 0.3)], tex=ARCH)
    add(w("volvería", 151.0) - 0.4, C("bubbles", 0, 6.0, "dark"), [big("UNA DE ELLAS NO VOLVERÍA A SALIR DEL AGUA", 0.0, 0.86, 60, YELLOW)], tex=DARK)
    add(w("1910", 153.0) - 0.2, LC("3c17385", C("forest", 0), "Tren maderero (otro lugar)"), [Badge("HACIA 1910", 0.1, None),
                                                                                                     Counter(0, 300, "{:.0f}", "TRABAJADORES", 0.3, 1.2, (0.5, 0.5), 160)],
        tex=ARCH)
    add(w("cuadras", 158.6) - 0.6, W_("Lake_Stevens_main_street", C("lake", 3)), [big("CASI TODOS, A POCAS CUADRAS DEL ASERRADERO", 0.1, 0.86, 56),
                                                                                  Caption("Lake Stevens hoy", "Wikimedia Commons · CC0", 0.3)], tex=CLEAN)
    add(w("grimm", 163.6) - 0.8, cus(_card, lines=[("LA CASA DEL MECÁNICO", 56, GREY_, 0.34, 0.0), ("PAUL GRIMM", 140, YELLOW, 0.5, 0.2),
                                                   ("TODAVÍA SIGUE EN PIE", 56, WHITE, 0.66, 0.8)]), tex=GFX)
    add(w("guárdala", 165.8) - 0.2, C("calm", 2, 1.0, "dark"), [big("GUÁRDALA EN LA MEMORIA: VA A VOLVER", 0.0, 0.5, 74, YELLOW, "pop")], tex=DARK)
    add(w("alimentar", 168.3) - 0.3, kb(U("T_fYMj6H-pE"), "punch", "doc"), [big("HACÍA FALTA UNA MONTAÑA DE TRONCOS", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("flotar", 174.6) - 0.6, V("mk_1218", None, 4.0), [big("LO MÁS FÁCIL: DEJARLOS FLOTAR", 0.0, 0.86, 70, YELLOW)], tex=CLEAN)
    add(w("estanque", 177.4) - 0.6, cus(G18.cove, cams=((0, -122.070, 48.010, 3.6), (2.6, -122.069, 48.012, 2.4)), mill=-1, pond=0.2),
        [big("LA ENSENADA, CONVERTIDA EN UN ESTANQUE DE MADERA", 0.1, 0.9, 54)], tex=GFX)
    add(w("estacionamiento", 180.0) - 0.5, LC("8d38632", kb(U("AEeZ1PtVshE")), "Troncos flotando, Maine, 1943 · OWI"),
        [big("UN ESTACIONAMIENTO DE TRONCOS", 0.1, 0.065, 56, YELLOW)], tex=ARCH)
    add(w("orilla", 182.8) - 0.4, kb(U("22cLDsZEPUY"), "in", "doc"), [big("DE ORILLA A ORILLA", 0.0, 0.86, 76)], tex=CLEAN)
    add(w("bosque", 184.4) - 0.6, fr("w_Railroad_loaded_with_logs_and_men_Snohomish_County_ca.jpg",
                                     "Tren con troncos y leñadores, condado de Snohomish, hacia 1910 · dominio público")
        if has("w_Railroad_loaded_with_logs_and_men_Snohomish_County_ca.jpg") else LC("3a39670", kb("l_34262.jpg"), "Ferrocarril maderero, Washington, 1907"),
        [big("LOS TRONCOS LLEGABAN DEL BOSQUE EN TREN", 0.1, 0.065, 52)], tex=ARCH)
    add(w("puente", 188.0) - 0.4, LC("3a25612", C("pier", 0), "Descarga de troncos en Pysht, Washington, 1919"),
        [big("UN PUENTE DE MADERA QUE SE METÍA EN EL LAGO", 0.1, 0.065, 52)], tex=ARCH)
    add(w("caballete", 192.6) - 0.6, lake("pond", t0=0.0), [big("UN «CABALLETE»", 0.1, 0.12, 70, YELLOW)], tex=GFX)
    add(w("olas", 200.0) - 1.6, lakew("pond", 3.1, 1.0), [big("Y LOS TRONCOS CAÍAN AL AGUA", 0.1, 0.12, 64)], tex=GFX, post=postshake(3))
    add(w("clavos", 203.6) - 0.6, LC("3b03061", kb(U("hruDXkYKNQE")), "Balseros sobre los troncos, cerca de Seattle, 1906"),
        [big("HOMBRES CON BOTAS DE CLAVOS Y PÉRTIGAS", 0.1, 0.065, 54)], tex=ARCH)
    add(w("sierras", 209.0) - 0.6, kb(U("5bjzV3g0ZJc"), "in", "warm"), [big("EMPUJÁNDOLOS HACIA LAS SIERRAS", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("falso", 211.0) - 0.4, C("bubbles", 1, 2.0, "cold"), [big("UN PASO EN FALSO…", 0.0, 0.86, 76, YELLOW)], tr="whip_l", td=0.1, tex=DARK, post=postshake(4))
    add(w("helada", 212.6) - 0.4, LC("8b20936", kb(U("p1Q3FCgVo8U")), "Aserradero con estanque de troncos, 1939 · FSA"),
        [big("AGUA HELADA ENTRE MADEROS DE VARIAS TONELADAS", 0.1, 0.065, 52)], tex=ARCH)
    add(w("barata", 216.0) - 0.4, LC("1s14712_L", kb(U("0Z463Xg64d4")), "Troncos en un aserradero del río Columbia, 1905"),
        [big("BARATO Y RÁPIDO", 0.1, 0.065, 70, YELLOW)], tex=ARCH)
    add(w("perder", 219.0) - 0.4, C("bubbles", 0, 10.0, "dark"), [Stamp("…Y PARA PERDER UNA LOCOMOTORA", 0.1, RED_, (0.5, 0.45), -4, 70)], tex=DARK)

    # ============================== EL ACCIDENTE (220.5 - 344.4)
    add(w("ponte", 220.4) - 0.2, *portada("EL ACCIDENTE", C("train", 0, 4.0), "ENTRE 1911 Y 1917", "PONTE EN LA CABINA"), tr="flash", td=0.2, tex=CLEAN)
    add(w("engranajes", 224.6) - 0.6, kb(F(27126479253), "punch", "doc"), [big("UNA LOCOMOTORA DE ENGRANAJES", 0.1, 0.86, 70, YELLOW),
                                                                         Caption("Engranajes de una locomotora Shay (otro lugar)", "James St. John · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("lenta", 226.4) - 0.3, cus(G18.shay, t0=0.0), tex=GFX)
    add(w("cuestas", 231.2) - 0.6, kb("l_34492.jpg", "l", "doc"), [big("HECHA PARA SUBIR CUESTAS IMPOSIBLES", 0.1, 0.86, 62), Caption("Cass, Virginia Occidental", HS, 0.3)],
        tex=CLEAN)
    add(w("rocker", 232.0) - 0.2, W_("Shay_locomotive_No_5_Mud_Bay", kb("l_34254.jpg", "punch", "doc"), "in", "archival"),
        [Darken(0.3), Counter(0, 60, "≈ {:.0f} TONELADAS", "LAS DE LOS RUCKER PESABAN", 0.1, 1.0, (0.5, 0.2), 110),
         Caption("Locomotora Shay de una maderera de Olympia (Washington), hacia 1920", "Dominio público", 0.4)], tex=ARCH)
    add(w("empujando", 234.4) - 0.4, Custom(lambda t, d: G18.lake(t * 0.4, 60, mode="brakes", fall_t=99, kw={"brake_t": 99})),
        [big("VAS EMPUJANDO LOS VAGONES POR EL CABALLETE", 0.1, 0.9, 58)], tex=GFX)
    add(w("mojada", 240.6) - 0.6, C("calm", 2, 2.0, "cold"), [big("LA MADERA DE LAS VÍAS ESTÁ MOJADA", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("año", 242.6) - 0.6, kb(U("5i8JoOz9l-Y"), "in", "cold"), [big("COMO CASI TODO EL AÑO EN ESA PARTE DE WASHINGTON", 0.0, 0.86, 54)], tex=CLEAN)
    add(w("delante", 245.0) - 0.4, Custom(lambda t, d: G18.lake(1.0 + t * 0.4, 60, mode="brakes", fall_t=99, kw={"brake_t": 99})),
        [big("DELANTE, LA PUNTA. MÁS ALLÁ, SOLO EL LAGO", 0.1, 0.9, 58)], tex=GFX)
    add(w("freno", 249.6) - 0.6, Custom(lambda t, d: G18.lake(2.2 + t * 0.35, 60, mode="brakes", fall_t=99, kw={"brake_t": 2.4})),
        [big("JALAS EL FRENO…", 0.2, 0.9, 70, YELLOW)], tex=GFX)
    add(w("nada", 251.5) - 0.3, C("fire", 1, 2.0), [big("…Y NO PASA NADA", 0.0, 0.86, 80, RED_, "pop")], tr="whip_r", td=0.1, tex=DARK, post=postshake(4))
    add(w("fuerza", 253.4) - 0.6, Custom(lambda t, d: G18.lake(3.4 + t * 0.3, 60, mode="brakes", fall_t=99, kw={"brake_t": 2.4})),
        [big("OTRA VEZ, CON MÁS FUERZA. NADA", 0.0, 0.9, 64, YELLOW)], tex=GFX, post=postshake(2))
    add(w("peso", 257.0) - 0.6, kb("l_34495.jpg", "punch", "doc"), [big("EMPUJADA POR SU PROPIO PESO Y POR LA CARGA", 0.1, 0.86, 58),
                                                                    Caption("Locomotora de engranajes (otro lugar)", HS, 0.3)], tex=CLEAN, post=postshake(2))
    add(w("pies", 259.4) - 0.3, Custom(lambda t, d: G18.lake(4.6 + t * 0.18, 60, mode="brakes", fall_t=99, kw={"brake_t": 2.4})),
        [big("UNOS PIES. UNOS CUANTOS MÁS", 0.0, 0.9, 64)], tex=GFX)
    add(w("vía", 263.0) - 0.6, C("train", 1, 4.0, "dark"), [big("Y SE ACABA LA VÍA", 0.0, 0.5, 100, YELLOW, "pop")], tex=DARK)
    add(w("segundos", 264.6) - 0.6, C("calm", 0, 3.0, "dark"), [FnOverlay(_stopwatch, n0=5, rate=1.6, y=0.42), big("UNOS SEGUNDOS PARA SALTAR", 0.0, 0.86, 70)], tex=DARK)
    add(w("contaban", 267.4) - 0.6, kb(U("7sPg5OLfExc"), "in", "faded"), [big("SEGÚN CONTABAN EN EL PUEBLO…", 0.0, 0.86, 66)], tex=ARCH)
    add(w("frenos", 272.0) - 0.8, lake("brakes", t0=0.0, fall_t=1.6, kw={"brake_t": 0.2}), [big("SE LE FUERON LOS FRENOS… Y CAYÓ AL LAGO", 0.0, 0.12, 58, YELLOW)],
        tex=GFX, post=postshake(5))
    add(w("hombres", 276.6) - 0.4, kb(F(3227290798), "in", "archival"), [big("LOS HOMBRES SOBRE LOS TRONCOS LA VIERON VENIR", 0.1, 0.86, 56),
        Caption("Tren maderero sobre un caballete (otro lugar)", "OSU Special Collections · sin restricciones conocidas", 0.3)], tex=ARCH)
    add(w("inclinarse", 282.6) - 0.6, Custom(lambda t, d: G18.lake(1.6 + t * 0.55, 60, mode="brakes", fall_t=1.6, kw={"brake_t": 0.2})),
        [big("INCLINARSE, QUEDARSE COLGANDO… Y HUNDIRSE", 0.1, 0.12, 60)], tex=GFX)
    add(w("burbujas", 288.4) - 0.4, C("bubbles", 0, 0.5, "dark"), [big("UNAS BURBUJAS", 0.0, 0.86, 80)], tex=DARK)
    add(w("remolino", 289.6) - 0.3, kb(U("22cLDsZEPUY"), "punch", "doc"), [big("UN REMOLINO DE TRONCOS", 0.0, 0.86, 76)], tex=CLEAN)
    add(w("nada", 291.4) - 0.3, C("calm", 0, 9.0, "cold"), [big("Y LUEGO, NADA", 0.0, 0.5, 110, YELLOW, "pop")], tex=CLEAN)
    add(w("quieta", 295.4) - 0.6, kb(U("8mTgxXvpGGI"), "in", "cold"), [big("LA ENSENADA VOLVIÓ A QUEDARSE QUIETA", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("siguiente", 297.0) - 0.6, kb(F(14517201611), "in", "archival"), [big("AL DÍA SIGUIENTE, OTRA LOCOMOTORA… COMO SI NADA", 0.1, 0.86, 56),
        Caption("Tren de troncos, hacia 1910 (otro lugar)", "Steve Shook · CC BY 2.0", 0.3)], tex=ARCH)
    add(w("fecha", 302.0) - 0.6, cus(_card, lines=[("DE AQUEL DÍA NO QUEDA NI LA FECHA", 64, WHITE, 0.3, 0.0), ("¿1911?", 110, YELLOW, 0.46, 1.0),
                                                   ("¿1915?", 110, YELLOW, 0.6, 2.6), ("¿1917?", 110, YELLOW, 0.74, 5.2)]), tex=GFX)
    add(w("perdiendo", 311.0) - 0.6, kb(U("K20vwSFuTKU"), "out", "faded"), [big("LO DEMÁS SE PERDIÓ CON LOS QUE LO VIERON", 0.0, 0.86, 58)], tex=ARCH)
    add(w("sacó", 313.1) - 0.5, lakew("sink", 8.0, 0.1), [Stamp("NADIE LA SACÓ", 0.2, RED_, (0.5, 0.3), -6, 120)], tex=GFX)
    add(w("cables", 316.7) - 0.8, LC("4a25785", kb(U("LkFNUzrpDVw")), "Tren maderero, hacia 1900"), [big("CABLES, HOMBRES DE SOBRA Y UN TREN A POCOS PASOS", 0.1, 0.065, 50)],
        tex=ARCH)
    add(w("barro", 319.6) - 0.4, V("mk_4153", None, 3.0), [big("PERO SACAR DEL BARRO 60 TONELADAS…", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("lento", 322.8) - 0.3, C("works", 0, 6.0), [big("LENTO · CARO · PELIGROSO", 0.0, 0.5, 100, YELLOW, "pop")], tex=CLEAN)
    add(w("grúas", 325.8) - 0.3, lakew("recover", 0.0, 1.0), [big("GRÚAS DE VAPOR SOBRE PLATAFORMAS FLOTANTES", 0.1, 0.12, 56)], tex=GFX)
    add(w("suerte", 329.6) - 0.6, C("works", 1, 2.0), [big("DÍAS DE TRABAJO… Y BASTANTE SUERTE", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("vapor", 332.2) - 0.6, kb(F(52423814725), "in", "archival"), [big("EL ASERRADERO, A TODO VAPOR", 0.1, 0.86, 64),
                                                                     Caption("Aserradero con tren maderero (otro lugar)", "Flickr · dominio público", 0.3)], tex=ARCH)
    add(w("herramienta", 336.6) - 0.6, kb(U("0x6wy2keS20"), "punch", "doc"), [big("PARA LA COMPAÑÍA: UNA HERRAMIENTA ROTA", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("leyenda", 340.0) - 0.6, C("calm", 1, 4.0, "dark"), [big("PARA EL PUEBLO: UNA LEYENDA", 0.0, 0.5, 90, YELLOW, "pop")], tex=DARK)
    add(w("sobrevivir", 342.0) - 0.4, kb(U("yVRn-d6JGzo"), "in", "warm"), [big("IBA A SOBREVIVIR AL ASERRADERO", 0.0, 0.86, 66)], tex=CLEAN)

    # ============================== EL OLVIDO (344.4 - 464.5)
    add(w("fuego", 344.4) - 0.1, *portada("EL OLVIDO", C("fire", 0, 1.0), "1918 · 1925"), tr="flash", td=0.2, tex=CLEAN)
    add(w("extrañara", 347.6) - 0.6, C("fire", 1, 4.0), [big("EL FUEGO LLEGÓ ANTES DE QUE NADIE LA EXTRAÑARA", 0.0, 0.86, 56)], tex=DARK)
    add(w("guerra", 351.0) - 0.8, C("fire", 0, 6.0), [Badge("HACIA 1918", 0.1, None), big("EL ASERRADERO ARDIÓ POR PRIMERA VEZ", 0.2, 0.86, 62, YELLOW)], tex=DARK)
    add(w("medias", 354.6) - 0.6, kb(U("HyjhQRXveOs"), "in", "doc"), [big("LO RECONSTRUYERON A MEDIAS", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("1925", 357.8) - 0.6, C("fire", 2, 2.0), [Flash(0.1, 0.25), Badge("1925", 0.1, None), big("SE VOLVIÓ A INCENDIAR", 0.2, 0.86, 76, RED_, "pop")],
        tex=DARK, post=postshake(4))
    add(w("oportunidad", 361.8) - 0.4, C("fire", 0, 10.0, "dark"), [Stamp("SIN SEGUNDA OPORTUNIDAD", 0.1, RED_, (0.5, 0.45), -5, 90)], tex=DARK)
    add(w("desmontó", 364.6) - 0.6, C("pier", 0, 8.0, "cold"), [big("EL ASERRADERO SE DESMONTÓ", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("industria", 366.4) - 0.4, LC("3b15117", kb(U("O5QHHI6xpwc")), "Cabaña en los bosques de Puget Sound, 1906"),
        [big("EL PUEBLO SE QUEDÓ SIN LA INDUSTRIA QUE LO HIZO NACER", 0.1, 0.065, 48)], tex=ARCH)
    add(w("esperaba", 368.8) - 0.6, W_("Lake_Stevens_High_School", kb(U("hah1pStl7L0"), "in", "faded"), g="archival"),
        [big("TODOS ESPERABAN QUE LO VOLVIERAN A LEVANTAR", 0.1, 0.86, 56)], tex=ARCH)
    add(w("pasó", 372.4) - 0.6, C("calm", 2, 4.0, "dark"), [big("PERO NO PASÓ", 0.0, 0.5, 120, RED_, "pop")], tex=DARK)
    add(w("trabajadores", 374.0) - 0.4, C("train", 1, 1.0), [big("MUCHOS SE FUERON A BUSCAR TRABAJO A OTRO LADO", 0.0, 0.86, 56)], tex=CLEAN)
    add(w("vacío", 381.4) - 1.6, kb(U("O5QHHI6xpwc"), "in", "faded"), [big("UN PUEBLO DE SIERRAS Y VAPOR, CASI VACÍO", 0.0, 0.86, 58)], tex=ARCH)
    add(w("pilotes", 383.4) - 0.4, kb(U("d6-MSPEpYBY"), "in", "doc"), [big("SOLO QUEDARON LOS PILOTES", 0.0, 0.86, 72, YELLOW)], tex=CLEAN)
    add(w("asoman", 384.6) - 0.2, C("pier", 0, 12.0), [big("…QUE TODAVÍA ASOMAN JUNTO A LA ORILLA", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("vida", 386.6) - 0.6, C("lake", 0, 5.0), [big("PERO EL LAGO ENCONTRÓ OTRA VIDA", 0.0, 0.86, 70, YELLOW)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("cabañas", 388.6) - 0.4, fr(F(52704597768), "Postal de un lago de veraneo, hacia 1930 (otro lugar)", "faded"), [big("LLEGARON LAS CABAÑAS DE VERANO", 0.1, 0.065, 56)],
        tex=ARCH)
    add(w("cañas", 391.0) - 0.3, fr(F(16254105218), "Bañistas, principios del siglo XX (otro lugar)", "faded"), [big("CAÑAS, HIELERAS Y TRAJES DE BAÑO", 0.1, 0.065, 56)],
        tex=ARCH)
    add(w("niños", 395.4) - 0.6, Split([LC("8d38632", C("lake", 0), "Troncos flotando, 1943 · OWI"), kb(U("vdprgvmmxmw"), "in", "doc")],
                                       labels=("ANTES: TRONCOS", "AHORA: NIÑOS")), tex=CLEAN)
    add(w("veranos", 398.0) - 0.4, kb(U("DuBM3dQbadQ"), "l", "warm"), [big("Y EN ESOS VERANOS, LOS RECUERDOS DE LA CAMPANA", 0.0, 0.86, 56, YELLOW)], tex=CLEAN)
    add(w("jugaban", 402.0) - 0.6, C("pier", 1, 3.0), [Badge("AÑOS 20 Y 30", 0.1, None), big("JUGABAN EN LA MISMA ENSENADA", 0.2, 0.86, 64)], tex=CLEAN)
    add(w("atrevido", 406.4) - 0.6, lake("kid", t0=0.0), [big("ALGUNO, MÁS ATREVIDO, BAJABA HASTA DONDE LE DABAN LOS PULMONES", 0.0, 0.9, 46)], tex=GFX)
    add(w("gritaban", 409.0) - 0.4, kb(U("feZi2_AzJt0"), "in", "doc"), [big("LOS PADRES LE GRITABAN DESDE EL MUELLE", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("metal", 415.0) - 1.6, lakew("kid", 2.6, 1.0), [big("Y ALGO, ALLÁ ABAJO, SONABA A METAL", 0.0, 0.9, 60, YELLOW)], tex=GFX, post=postshake(3))
    add(w("olvidarías", 419.0) - 0.8, C("bubbles", 1, 8.0, "cold"), [big("UN SONIDO QUE NO OLVIDARÍAS EN TU VIDA", 0.0, 0.86, 62)], tex=DARK)
    add(w("nadie", 421.6) - 0.3, lake("layers", t0=0.3, year0=1915, year1=1985), [big("MIENTRAS TANTO, EN EL FONDO…", 0.1, 0.9, 58)], tex=GFX)
    add(w("décadas", 428.0) - 0.4, C("calm", 1, 6.0, "dark"), [big("PASARON LAS DÉCADAS", 0.0, 0.5, 100, YELLOW, "pop")], tex=DARK)
    add(w("abuelos", 431.6) - 0.6, kb(U("x2qzLL3vdBs"), "in", "warm"), [big("LOS NIÑOS DE LA CAMPANA SE HICIERON ABUELOS", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("época", 433.4) - 0.6, kb(U("K20vwSFuTKU"), "l", "faded"), [big("SU HISTORIA SONABA A OTRA ÉPOCA", 0.0, 0.86, 64)], tex=ARCH)
    add(w("fantasmas", 438.0) - 1.2, kb(U("dD7wg5G28hY"), "in", "cold"), [big("COMO HABLAR DE FANTASMAS", 0.0, 0.5, 96, WHITE, "pop")], tex=CLEAN)
    add(w("cuento", 440.4) - 0.4, kb(U("rvVhr2LngP4"), "in", "faded"), [big("UN CUENTO DE ABUELOS", 0.0, 0.86, 70)], tex=ARCH)
    add(w("80", 444.6) - 0.4, D("dv_1013236_39", 0.5, "cold"), [Badge("PRINCIPIOS DE LOS 80", 0.1, None), big("LOS BUZOS BAJARON A SALIR DE DUDAS", 0.2, 0.86, 62),
                                                               Caption("Buzo en agua turbia · imagen ilustrativa", "DVIDS · dominio público", 0.4)], tr="whip_l",
        td=0.15, tex=DARK)
    add(w("equipos", 447.2) - 0.4, D("dv_1011713_0", 9.0, "cold"), [big("VARIOS EQUIPOS, UNO DETRÁS DE OTRO", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("linternas", 450.4) - 0.6, V("mk_4116", None, 1.0, "dark"), [FnOverlay(G5.flashlight, path=((0.35, 0.5), (0.6, 0.55)), r=420, t0=0.0, amb=0.25),
                                                                     big("CON LINTERNAS Y EL AGUA TURBIA A UN BRAZO", 0.0, 0.86, 58)], tex=DARK)
    add(w("tientas", 454.2) - 0.8, lake("divers", t0=0.0, kw={"reveal_t": 99}), [big("A TIENTAS POR LA ENSENADA DE LOS ABUELOS", 0.1, 0.9, 54)], tex=GFX)
    add(w("caso", 458.4) - 0.2, kb(U("Dz_WKOrSnwE"), "punch", "faded"), [Stamp("CASO CERRADO", 0.1, RED_, (0.5, 0.45), -7, 120)], tr="flash", td=0.1, tex=ARCH)
    add(w("busos", 462.6) - 0.6, C("calm", 0, 2.0, "dark"), [big("SI NI LOS BUZOS LA VEÍAN, NO HABÍA NADA QUE VER", 0.0, 0.86, 56)], tex=DARK)

    # ============================== EL HALLAZGO (464.5 - 646.5)
    add(w("vecino", 465.4) - 0.6, *portada("EL HALLAZGO", D("dv_891025_3", 0.0), "1995"), tr="flash", td=0.2, tex=CLEAN)
    add(w("norden", 468.0) - 0.4, D("dv_1020762_0", 0.0), [Darken(0.35), big("SE LLAMABA", 0.1, 0.36, 56, WHITE), big("DAN NOHRDEN", 0.4, 0.5, 140, YELLOW, "pop"),
                                                          big("SUBOFICIAL DE LA MARINA DE EE. UU.", 0.9, 0.64, 52, WHITE)], tex=CLEAN)
    add(w("vivía", 470.6) - 0.4, W_("Lake_Stevens_northeast_shore", C("lake", 1)), [big("Y VIVÍA EN LAKE STEVENS", 0.1, 0.86, 70),
                                                                                    Caption("Lake Stevens", "Wikimedia Commons · CC0", 0.3)], tex=CLEAN)
    add(w("orilla", 473.6) - 0.6, kb(U("APmF8bUn2NA"), "in", "doc"), [big("CONOCÍA EL LAGO DESDE LA ORILLA", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("tranquilo", 478.6) - 0.6, D("dv_952637_6", 0.0), [big("SU TRABAJO NO TENÍA NADA DE TRANQUILO", 0.0, 0.86, 62), Caption(*NAVY_CAP, 0.3)], tex=CLEAN)
    add(w("desactivación", 481.6) - 0.6, mp("ls_wa", [(0, -122.25, 47.95, 0.75), (2.4, -122.38, 48.0, 0.95)],
                                             [dict(type="pin", at="ls_whidbey", t0=0.4, label="WHIDBEY ISLAND", side="l", box=True, size=44),
                                              dict(type="pin", at="ls_seattle", t0=1.0, label="SEATTLE", side="r", box=True, size=40),
                                              dict(type="pin", at="ls_lake", t0=1.6, label="LAKE STEVENS", side="r", box=True, size=40)]),
        [big("UNIDAD DE DESACTIVACIÓN DE EXPLOSIVOS", 0.1, 0.12, 56)], tr="zoom", td=0.2, tex=GFX)
    add(w("periódico", 486.4) - 0.6, kb(U("ihiEd-_4TNY"), "punch", "faded"), [big("UN PERIÓDICO LO PRESENTÓ COMO UN «SEAL»", 0.0, 0.86, 62)], tex=ARCH)
    add(w("élite", 489.6) - 0.6, D("dv_952637_50", 0.0), [big("LOS COMANDOS DE ÉLITE DE LA MARINA", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("24", 491.6) - 0.4, D("dv_952637_24", 0.0), [Counter(0, 24, "{:.0f} HORAS", "DE GUARDIA", 0.1, 1.0, (0.5, 0.44), 140)], tex=CLEAN)
    add(w("nadie", 496.6) - 0.6, D("dv_953292_51", 0.0, "cold"), [big("BUSCABAN LO QUE NADIE QUIERE ENCONTRARSE", 0.0, 0.86, 60)], tex=DARK)
    add(w("minas", 498.2) - 0.2, C("diver", 0, 4.0, "cold"), [rich("MINAS · BOMBAS · AVIONES CAÍDOS · BARCOS HUNDIDOS", ("minas", "bombas"), 0.0, step=0.4, y=0.84,
                                                                  size=56, maxw=0.9)], tex=DARK)
    add(w("comandante", 503.4) - 0.6, D("dv_614359_0", 2.0), [big("Y NOHRDEN LE PROPUSO ALGO A SU COMANDANTE", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("práctica", 506.4) - 0.6, C("lake", 1, 6.0), [big("UNA PRÁCTICA EN EL LAGO DE SU PUEBLO", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("objetivo", 507.8) - 0.3, cus(_card, lines=[("EL OBJETIVO", 70, GREY_, 0.36, 0.0), ("BUSCAR LA LOCOMOTORA", 120, YELLOW, 0.52, 0.4)]), tr="zoom", td=0.2, tex=GFX)
    add(w("cuentas", 512.2) - 0.8, mp("ls_wa", [(0, -122.36, 48.18, 1.45), (2.6, -122.36, 48.18, 1.6)],
                                      [dict(type="route", path=[WHID, MARY, LSV], t0=0.2, draw=2.0, color=(244, 196, 48), width=6),
                                       dict(type="pin", at="ls_whidbey", t0=0.0, label="LA BASE", side="l", box=True, size=40),
                                       dict(type="pin", at="ls_lake", t0=1.6, label="A UN RATO", side="r", box=True, size=40)]),
        [big("A LA MARINA LE CUADRABAN LAS CUENTAS", 0.1, 0.12, 56)], tex=GFX)
    add(w("barata", 515.6) - 0.4, D("dv_1011713_0", 14.0), [big("LA PRÁCTICA SALÍA BARATA", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("entrenamiento", 518.0) - 0.4, D("dv_891025_3", 7.0), [big("UN ENTRENAMIENTO MÁS, SIN MOLESTAR A LOS VECINOS", 0.0, 0.86, 54)], tex=CLEAN)
    add(w("raro", 521.0) - 0.6, D("dv_614359_28", 0.0), [big("SI ENCONTRABAN ALGO RARO, YA AVISARÍAN", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("respuesta", 524.4) - 0.8, kb(U("C7G9Zo7R9lw"), "in", "warm"), [big("LA RESPUESTA QUE LOS ABUELOS ESPERABAN", 0.0, 0.86, 60, YELLOW)], tex=CLEAN)
    add(w("sábado", 528.4) - 0.4, C("lake", 1, 1.0), [Badge("SÁBADO · JULIO DE 1995", 0.1, None), big("LLEGÓ EL DÍA", 0.3, 0.86, 80, YELLOW, "pop")], tr="whip_l", td=0.15,
        tex=CLEAN)
    add(w("23", 531.6) - 0.3, D("dv_614359_28", 6.0), [Counter(0, 23, "{:.0f} PERSONAS", "SALIERON AL AGUA", 0.1, 1.0, (0.5, 0.44), 130)], tex=CLEAN)
    add(w("detectores", 534.2) - 0.4, kb(U("Ue766MRWnVI"), "in", "doc"), [rich("SONAR · DETECTORES DE METAL · GPS", ("sonar",), 0.0, step=0.35, y=0.84, size=64, maxw=0.9)],
        tex=CLEAN)
    add(w("mina", 539.6) - 0.6, D("dv_953292_45", 0.0), [big("EQUIPO PARA ENCONTRAR UNA MINA EN UN PUERTO", 0.0, 0.86, 58), Caption(*NAVY_CAP, 0.3)], tex=CLEAN)
    add(w("niños", 542.6) - 0.8, kb(U("8BsSojm0IN4"), "in", "doc"), [big("AHORA APUNTABA A UNA ENSENADA DE NIÑOS", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("lanchas", 545.6) - 0.3, cus(G18.sonar, mode="passes", t0=0.2), [big("IBAN Y VENÍAN EN LÍNEAS RECTAS", 0.1, 0.9, 60)], tex=GFX)
    add(w("pasto", 550.4) - 0.8, kb(U("fZaZcQkWvhY"), "in", "doc"), [big("COMO QUIEN CORTA EL PASTO", 0.0, 0.86, 72, YELLOW)], tex=CLEAN)
    add(w("pantalla", 552.0) - 0.4, D("dv_614359_47", 0.0), [big("CADA PASADA, OTRA FRANJA DEL FONDO EN LA PANTALLA", 0.0, 0.86, 54), Caption(*NAVY_CAP, 0.3)],
        tex=CLEAN)
    add(w("interesante", 555.0) - 0.8, Custom(lambda t, d: G18.sonar(2.0 + t * 0.9, 16, mode="passes", t0=0.2, find_t=99)),
        [big("DURANTE UN RATO, NADA INTERESANTE", 0.1, 0.9, 60)], tex=GFX)
    add(w("troncos", 557.4) - 0.2, C("diver", 1, 3.0, "cold"), [rich("TRONCOS HUNDIDOS · BASURA · ALGUNA LATA", ("lata",), 0.0, step=0.3, y=0.84, size=60, maxw=0.9)],
        tex=DARK)
    add(w("sábana", 562.0) - 0.6, Custom(lambda t, d: G18.sonar(6.0 + t * 0.7, 16, mode="passes", t0=0.2, find_t=99)),
        [big("UNA SÁBANA GRIS, LISA, CON ALGUNA MANCHA", 0.1, 0.9, 60)], tex=GFX)
    add(w("pasadas", 566.0) - 0.4, Custom(lambda t, d: G18.sonar(9.6 + t * 0.8, 16, mode="passes", t0=0.2, find_t=11.6)), tex=GFX)
    add(w("orilla", 572.0) - 1.4, D("dv_891025_3", 3.0), [big("LANCHAS DE LA MARINA DANDO VUELTAS", 0.0, 0.86, 62), Caption(*NAVY_CAP, 0.3)], tex=CLEAN)
    add(w("muelles", 576.0) - 0.6, kb(U("M4RVCkMpbII"), "in", "doc"), [big("ALGUNOS VECINOS SALIERON A LOS MUELLES", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("estaba", 578.4) - 0.2, kb(U("ffmoMwIczfk"), "in", "doc"), [Darken(0.35), big("EN UNO DE ESOS MUELLES", 0.1, 0.34, 56, WHITE),
                                                                    big("GAYLE WHITSELL", 0.4, 0.5, 140, YELLOW, "pop"),
                                                                    big("PRESIDENTE DE LA SOCIEDAD HISTÓRICA", 0.9, 0.64, 52, WHITE)], tex=CLEAN)
    add(w("grababa", 582.0) - 0.2, C("camera", 0, 2.0), [big("GRABABA TODO CON UNA CÁMARA DE VIDEO", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("seña", 586.6) - 0.6, D("dv_1009850_0", 1.0), [big("DESDE UNA LANCHA, ALGUIEN LE HIZO UNA SEÑA", 0.0, 0.86, 58),
                                                         Caption("Tripulación en una lancha · imagen ilustrativa", "DVIDS · dominio público", 0.3)], tex=CLEAN)
    add(w("encontrado", 589.0) - 0.6, cus(G18.sonar, mode="screen", t0=-0.6, bus=False), [Flash(0.0, 0.3), big("¡LA HABÍAN ENCONTRADO!", 0.1, 0.12, 80, YELLOW, "pop")],
        tex=GFX, post=postshake(4))
    add(w("40", 590.6) - 0.3, kb(U("266PhnjZmKo"), "in", "warm"), [Counter(0, 40, "{:.0f} MINUTOS", "HABÍAN PASADO UNOS", 0.1, 1.2, (0.5, 0.42), 140)], tex=CLEAN)
    add(w("80", 592.4) - 0.3, cus(_card, lines=[("80 AÑOS DE DISCUSIÓN", 96, WHITE, 0.38, 0.0), ("RESUELTOS EN LO QUE DURA UN CAFÉ", 70, YELLOW, 0.56, 0.9)]),
        tr="zoom", td=0.2, tex=GFX)
    add(w("terminárselo", 598.8) - 1.6, kb(U("4eWwSxaDhe4"), "in", "warm"), [big("MÁS DE UNO NI ALCANZÓ A TERMINÁRSELO", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("silueta", 601.2) - 0.4, cus(G18.sonar, mode="screen", t0=0.0, bus=False), [big("UNA LOCOMOTORA TUMBADA DE LADO", 0.1, 0.12, 70, YELLOW)], tex=GFX)
    add(w("autobús", 608.2) - 1.6, Custom(lambda t, d: G18.sonar(1.4 + t, d + 1.4, mode="screen", t0=0.0, bus=True)), tex=GFX)
    add(w("grande", 612.0) - 0.6, W_("Lake_Stevens_city_hall", C("lake", 2)), [big("LO MÁS GRANDE EN LAKE STEVENS EN 60 AÑOS", 0.1, 0.86, 58),
                                                                               Caption("Lake Stevens", "Wikimedia Commons · CC0", 0.3)], tex=CLEAN)
    add(w("anne", 616.0) - 0.2, kb(U("hah1pStl7L0"), "in", "faded"), [Darken(0.4), big("ANNE WHITSELL, VICEPRESIDENTA", 0.1, 0.3, 56, WHITE),
                                                                    rich("«LA GENTE LLEVABA AÑOS INSISTIENDO EN QUE ESTABA AHÍ»", ("ahí»",), 0.5, step=0.08, y=0.52,
                                                                         size=64, maxw=0.82), big("PARÁFRASIS", 1.4, 0.9, 34, GREY_)], tex=ARCH)
    add(w("razón", 622.8) - 0.4, C("lake", 3, 2.0), [Stamp("POR FIN", 0.0, YELLOW, (0.5, 0.45), -5, 140)], tex=CLEAN)
    add(w("viejos", 624.8) - 0.4, lakew("kid", 3.0, 1.0), [big("«DE NIÑOS LE TOCÁBAMOS LA CAMPANA»", 0.0, 0.9, 56, YELLOW)], tex=GFX)
    add(w("rió", 630.2) - 0.4, C("calm", 1, 3.0, "dark"), [big("ESTA VEZ, NADIE SE RIÓ", 0.0, 0.5, 100, YELLOW, "pop")], tex=DARK)
    add(w("periódicos", 633.8) - 0.6, kb(U("5d8S0VTGvDo"), "punch", "faded"), [big("EN LOS PERIÓDICOS DE TODO EL ESTADO", 0.0, 0.86, 62)], tex=ARCH)
    add(w("prensa", 638.6) - 0.6, kb(U("rvVhr2LngP4"), "l", "faded"), [big("UN PUEBLO DE CABAÑAS, EN LA PRENSA POR UN TREN", 0.0, 0.86, 54)], tex=ARCH)
    add(w("cuadraba", 641.0) - 0.6, C("bubbles", 1, 6.0, "dark"), [big("PERO HABÍA ALGO QUE NO CUADRABA", 0.0, 0.86, 64, YELLOW)], tex=DARK)
    add(w("ojos", 643.9) - 1.2, D("dv_1013236_39", 3.0, "cold"), [big("NINGÚN BUZO LA HABÍA VISTO CON SUS OJOS", 0.0, 0.86, 60)], tex=DARK)

    # ============================== LA RESPUESTA (646.5 - 771.2)
    add(w("respuesta", 646.8) - 0.4, *portada("LA RESPUESTA", C("diver", 1, 2.0, "cold")), tr="flash", td=0.2, tex=CLEAN)
    q1(w("cómo", 649.4) - 0.15, "LA PRIMERA PREGUNTA", base=C("calm", 2, 1.0, "dark"))
    add(w("ojos", 655.0) - 0.8, D("dv_1013236_39", 4.0, "cold"), [big("LOS BUZOS LA BUSCABAN CON LOS OJOS", 0.0, 0.86, 62)], tex=DARK)
    add(w("encontrar", 656.8) + 0.4, cus(G18.sonar, mode="screen", t0=-1.0, bus=False), [big("Y SOLO SE PODÍA ENCONTRAR CON UN SONAR", 0.0, 0.12, 62, YELLOW)], tex=GFX)
    add(w("35", 659.4) - 0.3, lake("depth", t0=0.3, kw={"mud_dt": 99}), tex=GFX)
    add(w("debajo", 665.4) - 0.2, Custom(lambda t, d: G18.lake(t + 2.0, d + 2.0, mode="depth", t0=0.0, kw={"mud_dt": 2.3})),
        [big("Y DEBAJO, TODAVÍA 14 PIES DE LODO", 0.0, 0.12, 64, YELLOW)], tex=GFX)
    add(w("enterrada", 674.6) - 2.6, lake("divers", t0=-3.0, kw={"reveal_t": 0.6}), [big("NO DESCANSABA SOBRE EL FONDO: ESTABA DENTRO", 0.1, 0.12, 54, YELLOW)],
        tex=GFX)
    add(w("buzos", 677.3) - 0.6, V("mk_4116", None, 3.0, "dark"), [big("ESO LES PASÓ A LOS BUZOS DE LOS 80", 0.0, 0.86, 62)], tex=DARK)
    add(w("mirar", 680.0) - 0.4, kb(F(35670800513), "in", "cold"), [Darken(0.3), big("HICIERON LO DE CUALQUIER BUZO: MIRAR", 0.0, 0.86, 62, YELLOW),
                                                                 Caption("Buzo de la Marina de EE. UU. · imagen ilustrativa", "U.S. Navy · dominio público", 0.3)], tex=CLEAN)
    add(w("encima", 682.4) - 0.6, lake("divers", t0=0.0, kw={"reveal_t": 99}), [big("NADARON JUSTO POR ENCIMA", 0.1, 0.9, 60)], tex=GFX)
    add(w("vacío", 687.6) - 0.5, kb(U("Jo2keEVcwJw"), "in", "cold"), [big("EL SUELO ESTABA VACÍO", 0.0, 0.5, 96, WHITE, "pop")], tex=DARK)
    add(w("abajo", 689.8) - 0.4, lake("divers", t0=-3.0, kw={"reveal_t": 0.3}), [big("COMO UNA FRUTA EN GELATINA", 1.6, 0.12, 64, YELLOW)], tex=GFX)
    add(w("explicó", 694.4) - 0.6, D("dv_1020762_0", 8.0), [big("NOHRDEN LO EXPLICÓ SIN VUELTAS", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("lodo", 696.4) - 0.2, kb(U("2NCdHAaYho0"), "in", "cold"), [rich("«ALLÁ ABAJO SOLO HABÍA LODO… Y LA MÁQUINA, 14 PIES METIDA EN ÉL»", ("14", "pies"), 0.2, step=0.07,
                                                                         y=0.5, size=60, maxw=0.82), big("PARÁFRASIS", 1.4, 0.9, 34, GREY_)], tex=DARK)
    add(w("ver", 702.6) - 1.0, V("mk_4116", None, 6.0, "dark"), [big("NO TENÍAN CON QUÉ VER AHÍ DENTRO", 0.0, 0.86, 64)], tex=DARK)
    add(w("marina", 704.4) - 0.4, D("dv_953292_51", 0.0, "cold"), [Stamp("LA MARINA TAMPOCO LA VIO", 0.1, YELLOW, (0.5, 0.45), -5, 90)], tex=DARK)
    add(w("dibujó", 706.0) - 0.4, cus(G18.sonar, mode="screen", t0=-0.4, bus=False), [big("EL SONAR DIBUJÓ LA SILUETA", 0.0, 0.12, 64)], tex=GFX)
    add(w("sondas", 708.7) - 0.8, lake("probe", t0=0.2, kw={"hit_t": 2.0}), tex=GFX, post=postshake(2))
    add(w("varilla", 712.4) - 0.8, D("dv_1001706_226", 0.0), [big("UNA VARILLA EN UN CHARCO DE BARRO, A CIEGAS", 0.0, 0.86, 58),
                                                              Caption("Cribado de barro · imagen ilustrativa", "DVIDS · dominio público", 0.3)], tex=CLEAN)
    add(w("golpe", 715.0) - 0.4, lakew("probe", 2.0, 1.0, kw={"hit_t": 2.0}), [Flash(0.0, 0.2), big("UN GOLPE SECO", 0.0, 0.9, 80, YELLOW, "pop")], tex=GFX,
        post=postshake(6))
    add(w("ahí", 716.4) - 0.1, kb(F(51293469138), "punch", "archival"), [Darken(0.3), big("AHÍ ESTABA", 0.0, 0.5, 150, YELLOW, "zoom")], tex=ARCH)
    add(w("campana", 718.6) - 0.6, kb(U("DuBM3dQbadQ"), "in", "warm"), [big("ESO EXPLICA TAMBIÉN LO DE LA CAMPANA", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("troncos", 722.6) - 0.6, LC("8b20936", kb(U("p1Q3FCgVo8U")), "Estanque de troncos, 1939 · FSA"),
        [rich("CORTEZA · ASTILLAS · ASERRÍN", ("aserrín",), 0.2, step=0.4, y=0.12, size=64, maxw=0.9)], tex=ARCH)
    add(w("capa", 728.4) - 0.6, lake("layers", t0=0.0, year0=1915, year1=1985), [big("CAPA A CAPA, CON EL BARRO DE CADA INVIERNO", 0.1, 0.9, 54)], tex=GFX)
    add(w("tragado", 735.9) - 2.2, lakew("kid", 2.4, 1.0), [big("EN LOS AÑOS 20, TODAVÍA SE PODÍA TOCAR", 0.0, 0.9, 58, YELLOW)], tex=GFX)
    add(w("vista", 738.4) - 1.0, Custom(lambda t, d: G18.lake(6.0 + t * 0.5, 9.0, mode="layers", t0=0.0, year0=1915, year1=1985)),
        [big("PARA LOS 80, NADA A LA VISTA", 0.1, 0.9, 60)], tex=GFX)
    add(w("mentían", 741.2) - 0.6, kb(U("QJVk5Wzl6s8"), "in", "warm"), [Stamp("LOS ABUELOS NO MENTÍAN", 0.1, YELLOW, (0.5, 0.4), -5, 80)], tex=CLEAN)
    add(w("tampoco", 742.4) - 0.2, D("dv_1013236_39", 1.0, "cold"), [Stamp("LOS BUZOS, TAMPOCO", 0.1, YELLOW, (0.5, 0.4), 5, 80)], tex=DARK)
    add(w("distinto", 744.6) - 0.2, Split([lakew("kid", 4.0, 0.0), lakew("divers", 2.0, 0.6, kw={"reveal_t": 99})], labels=("AÑOS 20", "AÑOS 80")),
        [big("CADA UNO BAJÓ A UN LAGO DISTINTO", 2.0, 0.9, 60, YELLOW)], tex=GFX)
    add(w("abierta", 750.8) - 1.6, kb(U("ihiEd-_4TNY"), "in", "faded"), [big("MÁS DE UNO SE QUEDÓ CON LA BOCA ABIERTA", 0.0, 0.86, 60)], tex=ARCH)
    add(w("diferencia", 754.4) - 0.2, cus(G18.sonar, mode="screen", t0=-3.0, bus=False), [Darken(0.5), FnOverlay(G2.subscribe),
                                                                                          big("A ESTE CANAL NO HACE FALTA BUSCARLO CON SONAR", 0.2, 0.14, 54)], tex=DARK)
    add(w("suscríbete", 758.9) - 0.2, C("calm", 1, 3.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("EL BOTÓN ESTÁ JUSTO DEBAJO DEL VIDEO", 0.2, 0.14, 56)],
        tex=DARK)
    add(w("fácil", 763.5) - 0.4, C("lake", 0, 9.0), [big("ENCONTRARLA FUE LO FÁCIL", 0.0, 0.86, 72)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("treinta", 765.0) - 0.2, lake("today", t0=0.0), [Badge("30 AÑOS DESPUÉS", 0.1, None), big("SIGUE EXACTAMENTE DONDE CAYÓ", 0.2, 0.12, 64, YELLOW)], tex=GFX)
    add(w("sepa", 769.4) - 1.0, cus(G18.cove, cams=((0, -122.069, 48.0125, 2.6),), pins=((0.0, COVE, "AQUÍ", "r"),)), [big("Y NO PORQUE NADIE SEPA DÓNDE ESTÁ", 0.0, 0.9, 58)],
        tex=GFX)

    # ============================== POR QUÉ SIGUE AHÍ (771.2 - 979.3)
    add(w("toda", 771.2) - 0.1, *portada("POR QUÉ SIGUE AHÍ", C("lake", 2, 3.0)), tr="flash", td=0.2, tex=CLEAN)
    add(w("dedo", 776.1) - 0.6, kb(U("x2qzLL3vdBs"), "out", "warm"), [Stamp("NADIE MOVIÓ UN DEDO", 0.1, RED_, (0.5, 0.42), -6, 90)], tex=CLEAN)
    add(w("puerta", 777.6) - 0.2, cus(G18.doors, t0=0.4, upto=1), tex=GFX)
    add(w("unidad", 780.6) - 0.4, D("dv_952637_6", 9.0), [big("SU UNIDAD LA SACARÍA SI SE LO ORDENABAN", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("militar", 786.9) - 2.4, C("navyboat", 1, 3.0), [rich("«AQUELLO NO ERA UN VEHÍCULO MILITAR»", ("militar»",), 0.2, step=0.1, y=0.5, size=74, maxw=0.82)],
        tex=CLEAN)
    add(w("minas", 788.6) - 0.2, kb(U("C57lmA3a5zY"), "in", "doc"), [big("LO SUYO: MINAS Y BARCOS DE GUERRA", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("sociedad", 791.2) - 0.2, W_("Lake_Stevens_city_hall", C("lake", 1)), [big("LA SOCIEDAD HISTÓRICA SÍ QUERÍA SACARLA", 0.1, 0.86, 60),
                                                                                 Caption("Lake Stevens", "Wikimedia Commons · CC0", 0.3)], tex=CLEAN)
    add(w("grúas", 794.6) - 0.6, kb(U("PyKBNe976cE"), "in", "doc"), [big("PERO ANTES DE PENSAR EN GRÚAS…", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("quién", 798.4) - 0.3, cus(G18.whose, t0=0.2), tex=GFX)
    add(w("rocker", 801.9) - 0.2, W_("Logging_crew_posing_on_logs_ready", LC("3a19064", C("forest", 1), "Tala cerca de Tacoma, 1910"), g="archival"),
        [big("LOS RUCKER HABÍAN MUERTO HACÍA DÉCADAS", 0.1, 0.86, 58)], tex=ARCH)
    add(w("existía", 804.6) - 0.6, Custom(lambda t, d: G18.whose(t + 2.6, d + 2.6, t0=0.2)), tex=GFX)
    add(w("permiso", 807.8) - 0.6, C("office", 0, 2.0), [big("SIN DUEÑO, NO PUEDES NI PEDIR PERMISO", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("lago", 810.6) - 0.6, cus(G18.doors, t0=-0.4, upto=3), tex=GFX)
    add(w("remover", 812.4) - 0.2, Custom(lambda t, d: G18.lake(t + 2.0, d + 2.0, mode="depth", t0=0.0, kw={"mud_dt": 0.0})),
        [big("REMOVER 14 PIES DE LODO", 0.1, 0.12, 70, YELLOW)], tex=GFX)
    add(w("baña", 817.5) - 0.2, kb(U("WyqSZPGxNLo"), "punch", "doc"), [big("DONDE LA GENTE SE BAÑA…", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("pesca", 818.9) - 0.3, kb(U("kw-w2t2lYUg"), "in", "doc"), [big("…PESCA Y TIENE SU CASA EN LA ORILLA", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("barro", 822.0) - 0.4, D("dv_1001706_96", 0.0), [big("MOVER TODO ESE BARRO ENTURBIA EL AGUA", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("enterrado", 825.2) - 0.6, kb(U("iBY2XCgPwDA"), "in", "cold"), [big("Y LEVANTA LO QUE HAYA QUEDADO ENTERRADO", 0.0, 0.86, 58)], tex=DARK)
    add(w("ambientales", 829.6) - 1.0, C("calm", 2, 4.0), [big("ANTES: ¿QUÉ PROBLEMAS AMBIENTALES CAUSARÍA?", 0.0, 0.86, 56)], tex=CLEAN)
    add(w("difícil", 832.5) - 0.2, cus(G18.doors, t0=-1.2, upto=4), tex=GFX)
    add(w("oregon", 834.6) - 0.2, cus(G18.oregon, t0=0.3), tex=GFX)
    add(w("mano", 842.0) - 0.4, D("dv_1001706_226", 3.0), [big("A MANO, PALPANDO EL BARRO", 0.0, 0.86, 66),
                                                           Caption("Cribado de barro · imagen ilustrativa", "DVIDS · dominio público", 0.3)], tex=CLEAN)
    add(w("entera", 847.2) - 0.6, Custom(lambda t, d: G18.oregon(t + 3.0, d + 3.0, t0=0.3)), tex=GFX)
    add(w("barcaza", 852.6) - 0.4, lake("recover", t0=0.2), [big("UNA BARCAZA CON GRÚA", 0.0, 0.12, 64)], tex=GFX)
    add(w("cavar", 854.4) - 0.2, D("dv_1001706_190", 0.0, "cold"), [big("CAVAR BAJO EL AGUA Y PASAR CABLES SIN VER NADA", 0.0, 0.86, 54)], tex=CLEAN)
    add(w("ventosa", 860.6) - 2.0, lakew("recover", 2.0, 1.0), [big("REZANDO PARA QUE NO SE PARTA", 1.2, 0.12, 60, YELLOW)], tex=GFX, post=postshake(2))
    add(w("permisos", 865.9) - 0.6, C("office", 1, 1.0), [rich("PERMISOS · ESTUDIOS DEL AGUA · SEGUROS", ("seguros",), 0.0, step=0.5, y=0.84, size=62, maxw=0.9)],
        tex=CLEAN)
    add(w("familias", 869.8) - 0.6, cus(G18.doors, t0=-2.0, upto=5), tex=GFX)
    add(w("detalle", 872.2) - 0.4, D("dv_1020762_0", 12.0), [big("NOHRDEN AÑADIÓ UN DETALLE QUE LO CAMBIA TODO", 0.0, 0.86, 56)], tex=CLEAN)
    add(w("lodo", 874.6) - 0.2, lake("oxygen", t0=0.3), [big("ESE LODO DEBERÍA HABERLA CONSERVADO MUY BIEN", 0.0, 0.9, 54, YELLOW)], tex=GFX)
    add(w("oxígeno", 879.9) - 1.0, C("bubbles", 0, 3.0, "dark"), [big("ALLÁ ABAJO CASI NO LLEGA EL OXÍGENO", 0.0, 0.86, 62)], tex=DARK)
    add(w("hierro", 881.7) - 0.4, Custom(lambda t, d: G18.lake(t + 2.0, d + 2.0, mode="oxygen", t0=0.3)), tex=GFX)
    add(w("razones", 884.4) - 0.6, cus(G18.doors, t0=-3.0, title="LAS RAZONES DE TODO EL MUNDO"), tex=GFX)
    add(w("décadas", 887.8) - 0.6, C("calm", 1, 8.0, "dark"), [big("Y NINGUNA EXPLICA DEL TODO POR QUÉ SIGUE AHÍ", 0.0, 0.86, 56, YELLOW)], tex=DARK)
    add(w("acostumbró", 892.0) - 0.4, W_("Lake_Stevens_Frontier", C("lake", 3)), [big("EL PUEBLO SE ACOSTUMBRÓ A VIVIR CON ELLA", 0.1, 0.86, 60),
                                                                                  Caption("Lake Stevens", "Wikimedia Commons · CC0", 0.3)], tex=CLEAN)
    add(w("2003", 894.7) - 0.2, W_("Lake_Stevens_city_hall", C("lake", 1), "l"), [Badge("2003", 0.1, None), big("EL PEQUEÑO MUSEO, PEGADO A LA BIBLIOTECA", 0.2, 0.86, 58),
                                                                                  Caption("Ayuntamiento y biblioteca de Lake Stevens", "Wikimedia Commons · CC0", 0.4)],
        tex=CLEAN)
    add(w("vitrinas", 898.6) - 0.2, kb(U("cCFb5QAgFLs"), "in", "warm"), [big("VITRINAS DEDICADAS A LA LOCOMOTORA", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("completa", 903.6) - 1.0, kb(U("73OJLcahQHg"), "l", "faded"), [big("UNA COLECCIÓN SORPRENDENTEMENTE COMPLETA", 0.0, 0.86, 58)], tex=ARCH)
    add(w("seattle", 906.4) - 0.6, kb(U("5d8S0VTGvDo"), "in", "faded"), [rich("«AHÍ NO LA IBAS A ENCONTRAR, PERO SÍ IBAS A SABERLO TODO DE ELLA»", ("todo",), 0.2, step=0.07,
                                                                         y=0.5, size=60, maxw=0.82), big("UN PERIÓDICO DE SEATTLE", 0.1, 0.16, 46, GREY_)], tex=ARCH)
    add(w("proyecto", 912.4) - 0.6, C("office", 2, 2.0), [big("SACARLA: UN PROYECTO PARA ALGÚN DÍA", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("cinco", 917.6) - 0.6, C("lake", 3, 1.0), [Counter(1, 5, "× {:.0f}", "LAKE STEVENS SE MULTIPLICÓ", 0.1, 1.2, (0.5, 0.44), 170)], tex=CLEAN)
    add(w("homenajes", 920.9) - 0.6, C("works", 4, 2.0), [big("CON EL DINERO, LOS HOMENAJES", 0.0, 0.86, 66, YELLOW)], tex=CLEAN)
    add(w("presupuestó", 923.4) - 0.2, cus(G18.money, t0=0.2, items=(("CALLE DE FESTIVALES", 2.5),)),
        [big("CON BARRERAS DE TREN DE IMITACIÓN", 2.4, 0.86, 56, YELLOW)], tex=GFX)
    add(w("2021", 930.7) - 0.2, C("works", 2, 2.0), [Badge("2021", 0.1, None), big("DERRIBÓ EL MUSEO VIEJO PARA LEVANTAR UNO NUEVO", 0.2, 0.86, 54)], tex=CLEAN)
    add(w("ruedas", 934.2) - 0.2, cus(_card, lines=[("MOVIÓ SOBRE RUEDAS", 60, GREY_, 0.34, 0.0), ("LA CASA DE PAUL GRIMM", 110, YELLOW, 0.5, 0.3),
                                                    ("EL MECÁNICO DEL ASERRADERO", 56, WHITE, 0.66, 1.4)]), tex=GFX)
    add(w("1903", 941.6) - 0.6, cus(_card, lines=[("UNA CASA ENTERA DE 1903", 90, WHITE, 0.4, 0.0), ("ARRASTRADA POR LA CALLE DOS VECES", 64, YELLOW, 0.56, 1.0)]),
        tex=GFX)
    add(w("viajado", 946.0) - 0.4, C("lake", 0, 12.0), [big("HASTA LA CASA HA VIAJADO MÁS QUE EL TREN", 0.0, 0.86, 62, YELLOW)], tex=CLEAN)
    add(w("enero", 949.4) - 0.2, kb(U("B-JJxUzeX3M"), "in", "doc"), [Badge("27 DE ENERO DE 2026", 0.1, None), big("LA PRIMERA PIEDRA DEL MUSEO NUEVO", 0.2, 0.86, 62)],
        tex=CLEAN)
    add(w("cuatro", 953.6) - 0.2, kb(U("cj7Uuqu_OXE"), "in", "doc"), [Counter(0, 4, "≈ {:.0f} MILLONES", "DE DÓLARES", 0.1, 1.0, (0.5, 0.44), 130)], tex=CLEAN)
    add(w("pisos", 957.6) - 0.6, C("works", 5, 2.0), [big("TRES PISOS EN UNA CALLE LLAMADA «MILL SPUR»", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("ramal", 960.4) - 0.4, cus(G18.cove, cams=((0, -122.062, 48.017, 3.4),), mill=-1, spur=-1.0), [big("COMO EL RAMAL DEL ASERRADERO", 0.1, 0.9, 58, YELLOW)], tex=GFX)
    add(w("donaciones", 964.6) - 0.4, C("office", 3, 2.0), [big("Y OTRA VEZ, A PEDIR DONACIONES", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("millones", 968.4) - 0.6, cus(G18.money, t0=0.0), tex=GFX)
    add(w("lago", 970.6) - 0.2, lake("today", t0=0.0), [big("A UNOS PASOS, UN TREN DE VERDAD", 0.0, 0.12, 62, YELLOW)], tex=GFX)
    add(w("razón", 974.6) - 0.2, C("calm", 1, 2.0, "dark"), [big("HAY UNA RAZÓN QUE PESA MÁS QUE EL DINERO", 0.0, 0.86, 60, YELLOW)], tex=DARK)

    # ============================== LA LEYENDA (979.3 - 1065.87)
    add(w("queda", 979.3) - 0.1, *portada("LA LEYENDA", C("lake", 4, 2.0)), tr="flash", td=0.2, tex=CLEAN)
    q2(w("por", 981.9) - 0.3, "LA GRAN PREGUNTA")
    add(w("abajo", 988.5) - 0.6, lake("today", t0=0.0), [Darken(0.2), big("ABAJO VALE MÁS QUE ARRIBA", 0.0, 0.5, 110, YELLOW, "pop")], tex=GFX)
    add(w("misterio", 992.0) - 0.6, C("calm", 1, 1.0, "dark"), [big("ESCONDIDA, ES EL MISTERIO DEL PUEBLO", 0.0, 0.86, 62)], tex=DARK)
    add(w("abuelos", 994.8) - 0.4, kb(U("x2qzLL3vdBs"), "in", "warm"), [big("LA HISTORIA QUE LOS ABUELOS CUENTAN", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("arriba", 998.4) - 0.2, kb(U("1132M1HK0IY"), "in", "doc"), [big("ARRIBA: 60 TONELADAS DE HIERRO VIEJO", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("restauración", 1003.0) - 0.4, kb(U("m4qXRqi-EZI"), "punch", "doc"), [big("UNA RESTAURACIÓN QUE NADIE SABE CÓMO PAGAR", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("cuesta", 1005.6) - 0.2, lake("oxygen", t0=-2.0), [Stamp("EL LODO LA CONSERVA GRATIS", 1.8, YELLOW, (0.5, 0.42), -5, 80)], tex=GFX)
    add(w("castillo", 1010.0) - 0.4, kb(U("HOkOUQX9_vc"), "in", "cold"), [big("HAY PUEBLOS CON UN CASTILLO O UN FANTASMA", 0.0, 0.86, 60)], tex=CLEAN)
    add(w("lake", 1012.8) - 0.2, kb("l_34262.jpg", "out", "doc"), [big("LAKE STEVENS TIENE UNA LOCOMOTORA", 0.0, 0.86, 64, YELLOW),
                                                                  big("QUE NINGÚN VECINO VIVO HA VISTO", 1.4, 0.12, 60)], tex=CLEAN)
    add(w("leyenda", 1020.5) - 2.6, W_("Lake_Stevens_northeast", C("lake", 1)), [big("COMO SI HUBIERA ELEGIDO QUEDARSE CON LA LEYENDA", 0.1, 0.86, 54, YELLOW)], tex=CLEAN)
    add(w("museos", 1021.9) - 0.2, W_("Lake_Stevens_main_street", C("works", 3), "r"), [big("MUSEOS, CALLES Y EDIFICIOS ALREDEDOR", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("original", 1025.0) - 0.2, lake("today", t0=-1.0), [big("Y LA PIEZA ORIGINAL, DONDE MEJOR ESTÁ GUARDADA", 0.0, 0.12, 56, YELLOW)], tex=GFX)
    add(w("siglo", 1029.2) - 0.2, C("calm", 0, 2.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("UN SIGLO ESPERANDO A QUE ALGUIEN LA SAQUE", 0.2, 0.14, 54)], tex=DARK)
    add(w("suscríbete", 1034.1) - 0.2, C("calm", 1, 2.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("SIN BUZOS NI GRÚAS", 0.2, 0.14, 62, YELLOW)], tex=DARK)
    add(w("imagen", 1038.5) - 0.2, C("boat", 0, 2.0), [big("UNA IMAGEN LO RESUME TODO", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("verano", 1040.3) - 0.2, C("boat", 2, 1.0), [big("CADA VERANO, LAS LANCHAS CRUZAN LA ENSENADA NORTE", 0.0, 0.86, 54)], tex=CLEAN)
    add(w("niños", 1044.4) - 0.2, kb(U("WyqSZPGxNLo"), "in", "doc"), [big("LOS NIÑOS SE TIRAN DESDE LOS MUELLES", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("100", 1046.1) - 0.6, C("pier", 1, 6.0), [big("COMO HACE 100 AÑOS", 0.0, 0.86, 76, YELLOW)], tex=CLEAN)
    add(w("cerca", 1048.2) - 0.2, lake("today", t0=0.0), [big("Y MUY CERCA, BAJO EL AGUA Y BAJO EL LODO…", 0.0, 0.12, 56)], tex=GFX)
    add(w("tocar", 1053.4) - 1.2, lakew("kid", 4.2, 0.2), [big("…UNA CAMPANA QUE NADIE HA VUELTO A TOCAR", 0.0, 0.12, 56, YELLOW)], tex=GFX)
    add(w("toca", 1055.5) - 0.3, C("calm", 0, 2.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿TÚ LA SACARÍAS?",
                                                                                     line2="¿AUNQUE COSTARA MILLONES… O LA DEJARÍAS GUARDADA POR EL LAGO?",
                                                                                     cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)
    return _declutter(S)

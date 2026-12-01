"""The edit: every shot of the Hoosac Tunnel video, synced to the voice-over (times in seconds)."""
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
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1099.78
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
# ------------------------------------------------------------------ Hoosac Tunnel specifics
U = lambda i: f"u_{i}.jpg"
F = lambda i: f"f_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
CAP_LOC = "Library of Congress"
ST = "estereografía · NYPL · dominio público"
NPSV = ("Imagen ilustrativa · Servicio de Parques Nacionales", "NPS · obra del gobierno de EE. UU.")
OTRO = "otro lugar"
WPORT, EPORT, SHAFT = (-73.0912, 42.6755), (-73.0010, 42.6753), (-73.0465, 42.6755)


def Wst(name):
    """NYPL stereograph of the Hoosac works, left half (w_<name>_L.jpg)."""
    return f"w_{name}_L.jpg"


POOL = {
    "fire": ["mk_52304", "mk_52312", "mk_1242", "mk_3457", "mk_3431", "np_fire1", "mk_2205", "np_fire2", "mk_3442", "np_fire3"],
    "smoke": ["mk_1964", "mk_1968", "mk_1962", "mk_50956"],
    "embers": ["mk_3463", "mk_3465"],
    "candle": ["mk_3458", "mk_3461"],
    "snow": ["mk_3369", "mk_4138", "mk_3410", "mk_3392", "mk_3306", "mk_3413", "mk_3350", "mk_3325"],
    "mine": ["np_adit3", "np_adit5b", "np_adit1", "np_adit6", "np_adit5a", "np_adit2", "np_hole1", "np_hole2", "np_grate", "np_rock"],
    "hoist": ["np_hoist1", "np_hoist2", "np_shafthouse2", "np_stairs", "np_shafthouse1", "np_minecar"],
    "steam": ["np_steam1", "np_steam2", "np_steam3", "np_steam4", "np_steam5", "np_steam6", "np_roundhouse"],
    "rope": ["mk_34582", "mk_34584"],
    "water": ["mk_3900", "mk_568", "mk_51664", "mk_18312"],
    "storm": ["mk_4422"],
    "train": ["wv_freight1", "wv_tunnel2", "wv_freight2", "mk_3024", "wv_tunnel1"],
    "house": ["wv_fire1", "wv_fire2", "wv_fire3", "mk_1242", "mk_3457"],
}


def _avail(n):
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0):
    L_ = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L_:
        MISSING.append(theme)
        return Solid("dark_grid")
    return V(L_[k % len(L_)], None, start, g, z0, z1, speed)


def N(name, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0):
    return V("np_" + name, None, start, g, z0, z1, speed)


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


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def P(t, img, txt, cap=None, sub=None, m="in", g="doc", col=WHITE, size=62, y=0.86, extra=()):
        ov = [big(txt, 0.1, y, size, col)] if txt else []
        if cap:
            ov.append(Caption(cap, sub, 0.3))
        add(t, kb(img, m, g), ov + list(extra), tex=ARCH if g in ("archival", "faded") else CLEAN)

    def PF(t, img, txt, cap, col=WHITE, size=54, g="archival", extra=(), box=(0.78, 0.74)):
        add(t, Framed(res(img), cap, grade=g, box=box), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra), tex=ARCH)

    def PL(t, lid, txt, cap, col=WHITE, size=54, fb=None, extra=()):
        add(t, LC(lid, fb or C("smoke", 0), cap), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra), tex=ARCH)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        lights = [o for o in extra if isinstance(o, FnOverlay)]
        rest = [o for o in extra if not isinstance(o, FnOverlay)]
        add(t, base, lights + ([big(txt, 0.0, y, size, col)] if txt else []) + rest, tr=tr, td=0.15 if tr else 0.0, tex=tex, post=post)

    def G(t, fn, tr=None, **kw):
        add(t, cus(fn, **kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def q1(t0, base=None, badge="PREGUNTA 1"):
        add(t0, base or C("mine", 0, 0.5, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Por qué nadie sacó a esos hombres de ahí en todo un año?", ("nadie", "año?"), size=74), tr="glitch", td=0.3, tex=DARK)

    def q2(t0, base=None, badge="PREGUNTA 2"):
        add(t0, base or C("water", 1, 2.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Y qué escondía de verdad el fondo de ese pozo?", ("escondía", "fondo"), size=74), tr="glitch", td=0.3, tex=DARK)

    # ============================== INTRO (0 - 42.7): fast, mostly video
    Vt(0.0, N("hole1", 0.0, "dark"), "", extra=[rich("IMAGINA ESTAR A CASI 600 PIES BAJO TIERRA…", ("600", "pies"), 0.2, step=0.08, y=0.84, size=70, maxw=0.86)],
       tex=DARK)
    Vt(w("fondo", 2.9) - 0.3, N("adit3", 0.0, "dark"), "EN EL FONDO DE UN POZO", tex=DARK)
    Vt(w("edificio", 4.6) - 0.2, C("house", 0, 2.0), "Y QUE EL EDIFICIO DE ARRIBA SE TE VENGA ABAJO", size=58, tr="whip_l")
    Vt(w("ardiendo", 7.0) - 0.4, C("fire", 0, 1.0), "ARDIENDO", col=YELLOW, size=96)
    add(w("Massachusetts", 8.6) - 0.5, mp("ht_ma", [(0, -72.2, 42.25, 1.15), (2.5, -72.6, 42.35, 1.5)],
                                         [dict(type="state", name="Massachusetts", t0=0.0, color=YELLOW, width=3),
                                          dict(type="label", at=(-71.9, 42.33), text="MASSACHUSETTS", t0=0.2, size=46, box=True)]),
        [Badge("OCTUBRE DE 1867", 0.3, None)], tr="zoom", td=0.2, tex=GFX)
    Vt(w("13", 11.4) - 0.3, N("adit5b", 0.0, "dark"), "", extra=[Darken(0.45), Counter(0, 13, "{:.0f}", "HOMBRES ABAJO", 0.1, 0.9, (0.5, 0.44), 150)],
       tex=DARK)
    PL(w("familias", 14.3) - 0.5, "03010", "ARRIBA, SUS FAMILIAS", "Esperando en la boca de otro pozo (Marianna, Pensilvania, 1908) · Bain")
    Vt(w("boca", 16.3) - 0.3, C("fire", 5, 1.0), "", extra=[big("ARDÍA LA BOCA DEL POZO", 0.05, 0.86, 60, YELLOW)])
    P(w("marinero", 18.7) - 0.6, U("Dz_WKOrSnwE"), "UN MARINERO HIZO TESTAMENTO", m="r", g="warm")
    Vt(w("cuerda", 21.5) - 1.2, C("rope", 1, 1.0, "cold"), "Y PIDIÓ QUE LO BAJARAN ATADO A UNA CUERDA", size=54, tex=DARK,
       extra=[Caption("Imagen ilustrativa", None, 0.3)])
    Vt(w("gritos", 23.4) - 0.6, N("adit3", 1.5, "dark"), "LOS LLAMÓ A GRITOS", tex=DARK, extra=[FnOverlay(G5.flashlight, path=((0.3, 0.55), (0.6, 0.5)), r=420, t0=0.0, amb=0.14)])
    Vt(w("Nadie", 24.2) - 0.2, C("water", 2, 3.0, "dark"), "NADIE CONTESTÓ", col=RED_, size=88, tex=DARK)
    G(w("subieron", 25.6) - 0.4, G20.shaft, mode="rope", t0=-2.0)
    Vt(w("esperanza", 29.8) - 1.2, C("smoke", 0, 1.0, "dark"), "", extra=[big("«NO HAY ESPERANZA»", 0.1, 0.5, 96, WHITE)], tex=DARK)
    Vt(w("año", 31.8) - 0.8, C("snow", 6, 1.0, "cold"), "TARDARÍAN CASI UN AÑO EN SABER SI TENÍA RAZÓN", size=54)
    add(w("túnel", 34.9) - 1.0, V("wv_tunnel1", None, 0.0, "doc"),
        [Darken(0.35, 0.0, 0.2), BigText("EL TÚNEL HOOSAC", "serif", 120, WHITE, (0.5, 0.5), 0.1, None, "up"),
         FnOverlay(_underline, y=0.6, t0=0.3), Caption("Imagen ilustrativa · locomotora de vapor en otro túnel", "cozephyr · CC BY 3.0", 0.4)],
        tr="flash", td=0.2, tex=CLEAN)
    q1(w("Por", 36.2) - 0.1, base=N("adit6", 0.0, "dark"))
    q2(w("escondía", 40.1) - 0.8, base=N("hole2", 0.0, "dark"))

    # ============================== EL POZO (42.7 - 186.8)
    add(w("Cada", 42.8) - 0.1, *portada("EL POZO", C("train", 0, 2.0), None, "FLORIDA, MASSACHUSETTS · HOY"), tr="flash", td=0.2, tex=CLEAN)
    P(w("trenes", 45.6) - 0.6, U("fLxqds113pY"), "≈ 5 TRENES DE CARGA AL DÍA", "Imagen ilustrativa", "Unsplash", m="l", size=62)
    Vt(w("25", 47.2) - 0.2, C("train", 0, 6.0), "", extra=[Darken(0.4), Counter(0, 25, "{:.0f} MPH", "DESPACIO, BAJO LA MONTAÑA", 0.0, 0.7, (0.5, 0.44), 140)])
    add(w("montaña", 48.9) - 0.6, mp("ht_ma", [(0, -72.6, 42.3, 1.4), (2.0, -73.05, 42.67, 4.5)],
                                    [dict(type="state", name="Massachusetts", t0=0.0, color=YELLOW, width=3),
                                     dict(type="pin", at="ht_shaft", t0=0.6, label="MONTE HOOSAC", side="r", box=True, size=40)]),
        [], tr="zoom", td=0.2, tex=GFX)
    Vt(w("cabina", 51.3) - 0.8, C("steam", 5, 0.5), "SI VAS EN LA CABINA, NI TE ENTERAS", size=58,
       extra=[Caption(*NPSV, 0.3)])
    G(w("mil", 53.2) - 0.8, G20.profile, mode="today")
    P(w("Florida", 57.2) - 0.3, U("laVPLiAi-oU"), "UNA CASITA CON UN VENTILADOR", "Imagen ilustrativa", "Unsplash", m="punch")
    Vt(w("humo", 61.9) - 0.4, C("smoke", 2, 0.0), "QUE SACA EL HUMO DE TUS MOTORES", size=58)
    PF(w("sigue", 64.2) - 0.4, Wst("shaft583"), "ESE POZO SIGUE AHÍ", "El pozo central, h. 1870 · " + ST)
    G(w("cavando", 66.3) - 0.6, G20.profile, mode="meet", t0=0.2)
    PF(w("Dos", 70.8) - 0.1, Wst("drill_carriage"), "SE JUNTARON BAJO LA ROCA", "Perforadora en el túnel, h. 1870 · " + ST,
)
    Vt(w("desviaban", 75.0) - 0.6, N("rock", 0.0, "dark"), "", extra=[Stamp("DESVÍO: POCO MÁS DE MEDIA PULGADA", 0.2, YELLOW, (0.5, 0.5), -8, 72)], tex=DARK)
    Vt(w("ascensor", 78.6) - 1.0, N("hoist1", 0.0), "EN ASCENSOR: UN MINUTO Y CUARTO", size=58, extra=[Caption(*NPSV, 0.3)])
    Vt(w("principio", 81.8) - 0.4, N("stairs", 0.0), "", extra=[big("AL PRINCIPIO…", 0.0, 0.84, 64)])
    PF(w("balde", 83.6) - 0.6, Wst("wshaft_miners"), "…EN UN BALDE COLGADO DE UN CABLE", "Mineros bajando por el pozo oeste · " + ST, col=YELLOW)
    P(w("servicio", 86.8) - 0.6, F(26695541286), "LA VÍA SIGUE EN SERVICIO", "Autovía de pasajeros saliendo del túnel Hoosac", "Roger Puta, col. Marty Bernard · marca de dominio público",
      extra=[Badge("2024: UN ESTUDIO DEL ESTADO", 1.2, None)])
    Vt(w("pasajeros", 90.6) - 1.4, C("train", 3, 1.0), "PARA VOLVER A PASAR TRENES DE PASAJEROS", size=54, extra=[Caption("Imagen ilustrativa", None, 0.3)])
    P(w("1958", 93.8) - 0.9, F(25796440393), "SIN TRENES DE PASAJEROS DESDE 1958", "Autovía de pasajeros del Boston & Maine", "Roger Puta, col. Marty Bernard · marca de dominio público",
      col=YELLOW, size=56)
    Vt(w("agujero", 96.4) - 0.6, N("hole2", 0.5, "dark"), "ES EL MISMO AGUJERO", tex=DARK, extra=[Badge("1867", 0.2, None)])
    Vt(w("tragó", 98.6) - 0.4, C("mine", 4, 0.0, "dark"), "QUE SE TRAGÓ A 13 HOMBRES", col=RED_, size=70, tex=DARK)
    P(w("granito", 102.6) - 0.8, U("WfmxF0VfnJY"), "UNA PIEDRA DE GRANITO", "Imagen ilustrativa", "Unsplash", m="l")
    Vt(w("rocas", 104.4) - 0.6, N("rock", 2.0), "RODEADA DE ROCAS SACADAS DEL PROPIO POZO", size=52, extra=[Caption(*NPSV, 0.3)])
    G(w("nombres", 106.4) - 0.6, G20.stone, mode="unknown", hl_t=99.0)
    Vt(w("junto", 109.6) - 0.3, C("candle", 0, 2.0), "Y JUNTO A UNO DE ELLOS, DOS PALABRAS…", size=56)
    G(w("desconocido", 111.6) - 0.5, G20.stone, mode="unknown", t0=-0.3, hl_t=0.2)
    G(w("periódicos", 114.4) - 1.0, G20.paper, head="LA PRENSA DE 1867", date="OCTUBRE DE 1867", lines=("«UN VISITANTE,", "NOMBRE DESCONOCIDO»"))
    P(w("hombre", 120.6) - 0.6, U("KbrIt7dkimk"), "DE ESE HOMBRE…", m="r", g="archival", size=60)
    Vt(w("supo", 122.6) - 0.6, C("snow", 5, 2.0, "cold"), "…NADIE SUPO NADA MÁS", size=60)
    P(w("2013", 126.0) - 1.4, U("z4hWPFMW1TE"), "", "Imagen ilustrativa", "Unsplash",
      extra=[Darken(0.45), Counter(0, 146, "{:.0f} AÑOS", "DESPUÉS DEL INCENDIO", 0.1, 1.0, (0.5, 0.44), 140), Badge("OCTUBRE DE 2013", 0.2, None)])
    P(w("pueblo", 130.3) - 0.6, U("EtoOgQ7r55E"), "LA PAGÓ EL PUEBLO, DE SU CUENTA DE CEMENTERIOS", "Imagen ilustrativa", "Unsplash", size=52)
    Vt(w("único", 133.0) - 0.4, C("snow", 2, 1.0, "cold"), "LO ÚNICO QUE LO RECUERDA ALLÍ ARRIBA", size=54)
    Vt(w("tumba", 136.9) - 1.6, N("hole1", 1.0, "dark"), "DURANTE UN AÑO, ESE AGUJERO FUE UNA TUMBA", size=56, tex=DARK)
    PF(w("hacían", 139.2) - 0.6, Wst("mountain_st"), "¿QUÉ HACÍAN 13 HOMBRES EN MITAD DE UNA MONTAÑA?", "El monte Hoosac, h. 1870 · " + ST, size=50)
    PF(w("ganarle", 143.6) - 0.5, Wst("construction"), "GANARLE TIEMPO A LA MONTAÑA", "Obras del túnel, h. 1870 · " + ST, col=YELLOW)
    add(w("1851", 146.2) - 0.8, mp("ht_ma", [(0, -72.5, 41.75, 1.0), (4.0, -72.4, 41.8, 1.08)],
                                  [dict(type="pin", at="ht_boston", t0=0.2, label="BOSTON", side="r", box=True, size=40),
                                   dict(type="pin", at="ht_newyork", t0=2.6, label="NUEVA YORK", side="r", box=True, size=40),
                                   dict(type="route", ll=[(-71.06, 42.36), (-71.80, 42.58), (-72.60, 42.59), (-72.74, 42.60), (-73.00, 42.675),
                                                          (-73.09, 42.676), (-73.11, 42.70), (-73.69, 42.73), (-74.6, 42.8)], t0=0.6, draw=2.2, color=YELLOW, width=7),
                                   dict(type="pin", at="ht_shaft", t0=1.8, label="TÚNEL HOOSAC", side="l", box=True, size=38)]),
        [Badge("DESDE 1851", 0.2, None), big("HACIA EL OESTE, PARA NO QUEDARSE ATRÁS", 3.0, 0.1, 54)], tr="zoom", td=0.2, tex=GFX)
    G(w("cinco", 155.4) - 0.8, G20.profile, mode="length")
    P(w("arruinó", 162.6) - 1.4, F(51278921622), "ARRUINÓ A LA COMPAÑÍA… Y EL ESTADO SE LA QUEDÓ", "Cartel de la ruta del túnel Hoosac, h. 1877",
      "Jim Griffin · CC0", m="up", g="archival", size=50)
    G(w("bocas", 167.9) - 0.4, G20.profile, mode="dig0")
    G(w("atajo", 173.6) - 0.3, G20.profile, mode="dig")
    PF(w("precio", 182.0) - 0.8, Wst("hoosac_house"), "ESE ATAJO TENÍA UN PRECIO", "Casas junto a la obra, h. 1870 · " + ST, col=YELLOW)

    # ============================== EL PUEBLO DEL POZO (186.8 - 327.1)
    add(w("Alrededor", 186.9) - 0.1, *portada("EL PUEBLO DEL POZO", C("snow", 7, 1.0), "1851 · 1867"), tr="flash", td=0.2, tex=CLEAN)
    PL(w("irlandeses", 192.3) - 1.2, "3g12931_c", "CASI TODOS, IRLANDESES RECIÉN LLEGADOS", "Mañana irlandesa en la boca de otro túnel, 1872")
    PF(w("Inglaterra", 196.4) - 1.2, Wst("wshaft_miners"), "Y ALGUNO DE CORNUALLES, QUE YA SABÍA TRABAJAR BAJO TIERRA", "Mineros del túnel Hoosac · " + ST, size=46)
    PL(w("mujeres", 200.6) - 0.6, "8a39116", "CON SUS MUJERES Y SUS HIJOS, JUNTO AL TRABAJO", "Cabañas de mineros (otro lugar, 1938) · FSA", size=48)
    P(w("explosiones", 205.4) - 1.4, U("e7hIWARgvAA"), "DESDE LA PUERTA, LAS EXPLOSIONES", m="punch", extra=[Flash(0.3, 0.2)])
    P(w("ropa", 208.6) - 0.8, U("m_W7vycDWtM"), "ROPA TENDIDA, CON EL POLVO DE LA ROCA ENCIMA", g="archival", size=52)
    PL(w("niños", 210.9) - 0.4, "8a39298", "NIÑOS JUGANDO ENTRE CARRETILLAS", "Cabañas de mineros (otro lugar, 1938) · FSA")
    PL(w("turno", 214.8) - 0.6, "1s13482_L", "EN CADA CAMBIO DE TURNO, CONTANDO CABEZAS", "Mineros ante otro pozo, 1906 · estereografía", size=50)
    Vt(w("fuertes", 219.8) - 1.2, C("fire", 0, 0.5), "LAS EXPLOSIONES ERAN DE LAS FUERTES", size=58, post=postshake(6))
    PF(w("nitroglicerina", 223.6) - 1.0, Wst("nitro_works"), "NITROGLICERINA", "Fábrica de nitroglicerina del pozo oeste · " + ST, col=YELLOW, size=70)
    Vt(w("pólvora", 226.4) - 0.6, C("embers", 0, 0.0), "MUCHO MÁS POTENTE QUE LA PÓLVORA NEGRA", size=58)
    P(w("nueva", 229.0) - 0.4, U("woPmQeB-xfY"), "TAN NUEVA QUE CASI NADIE SABÍA MANEJARLA", g="archival", size=54)
    Vt(w("cien", 234.4) - 2.6, C("mine", 1, 0.0, "dark"), "", extra=[Darken(0.45), Counter(0, 100, "+ {:.0f}", "MUERTOS EN LA OBRA DEL TÚNEL", 0.1, 1.0, (0.5, 0.44), 150)],
       tex=DARK)
    PL(w("otros", 236.6) - 0.6, "4a27856", "OTROS TANTOS NO VOLVIERON A TRABAJAR", "Mineros bajo tierra, h. 1910 (otro lugar) · Detroit Publishing", size=50)
    add(w("presupuesto", 239.6) - 0.6, cus(G19.bars, items=(("PRESUPUESTO INICIAL", 2, GOLD), ("AL FINAL: ×10", 20, RED_)), unit="MILLONES DE DÓLARES",
                                            maxv=22, note="CIFRAS APROXIMADAS"), [], tex=GFX)
    PF(w("central", 246.4) - 0.8, Wst("shaft583"), "PERO LO QUE IBA A PASAR NO TENDRÍA NADA QUE VER CON LA ROCA", "El pozo central · " + ST, size=44)
    G(w("óvalo", 250.0) - 0.6, G20.oval)
    Vt(w("fin", 256.6) - 1.2, N("hole1", 0.5, "dark"), "SOLO QUE HACIA ABAJO NO TENÍA FIN", col=YELLOW, size=58, tex=DARK)
    G(w("otoño", 258.2) - 0.6, G20.profile, mode="1867")
    G(w("40", 263.4) - 1.0, G20.shaft, mode="depth")
    PF(w("tapando", 267.6) - 0.8, Wst("cshaft_entr"), "ARRIBA, LA CASA DE MÁQUINAS", "Edificio del pozo central, h. 1870 · " + ST, col=YELLOW)
    G(w("cable", 271.6) - 0.6, G20.shaft, mode="anatomy")
    Vt(w("herrería", 276.2) - 0.8, N("hoist2", 0.0), "LA HERRERÍA, LA SERRERÍA Y LAS BOMBAS", size=54, extra=[Caption(*NPSV, 0.3)])
    G(w("seco", 278.8) - 0.4, G20.shaft, mode="anatomy", t0=-3.0)
    P(w("escalera", 282.4) - 0.8, U("5EoKAdyStik"), "UNA ESCALERA DE MADERA, POR SI ACASO", "Imagen ilustrativa", "Unsplash", m="up")
    P(w("buzo", 286.4) - 1.0, U("qINZ8zEYErY"), "COMO EL TUBO DE UN BUZO", m="in", g="cold")
    Vt(w("aire", 289.4) - 1.0, N("adit3", 2.0, "dark"), "SI ALGO PASABA ARRIBA, ABAJO SE ACABABA EL AIRE", size=54, tex=DARK)
    add(w("Mallory", 293.4) - 1.2, C("water", 3, 4.0, "dark"), [Darken(0.5), big("THOMAS MALLORY", 0.1, 0.46, 110, YELLOW), big("UNO DE LOS QUE BAJABAN CADA DÍA", 0.6, 0.6, 46)],
        tr="flash", td=0.15, tex=DARK)
    Vt(w("marinero", 295.9) - 0.6, C("storm", 0, 2.0), "HABÍA SIDO MARINERO", size=64)
    Vt(w("famoso", 299.7) - 0.8, C("mine", 2, 0.0, "dark"), "SEMANAS ANTES, YA SE HABÍA HECHO FAMOSO", size=56, tex=DARK)
    G(w("viga", 304.3) - 1.4, G20.beam, fall_t=99.0, two_labels=False)
    Vt(w("siguiente", 310.0) - 0.6, N("rock", 0.0, "dark"), "Y ESE, AL SIGUIENTE", size=60, tex=DARK)
    G(w("colgando", 312.0) - 0.6, G20.beam, t0=-1.0, fall_t=5.6)
    P(w("alumbrar", 323.0) - 2.4, U("dkrvID1UC2s"), "UNA IDEA PARA ALUMBRAR MEJOR EL POZO", m="in", g="warm")
    Vt(w("viernes", 326.0) - 0.6, C("candle", 0, 0.0), "Y LA ESTRENARON UN VIERNES", size=60)

    # ============================== LA LÁMPARA (327.1 - 461.0)
    add(w("lámpara", 328.6) - 1.4, *portada("LA LÁMPARA", C("candle", 1, 1.0), "OCTUBRE DE 1867"), tr="flash", td=0.2, tex=CLEAN)
    P(w("nafta", 333.2) - 2.6, U("B5PGhF55FgU"), "UNA LLAMA DE GAS, DE UN DEPÓSITO DE NAFTA", m="in", g="warm", size=54)
    P(w("gasolina", 335.6) - 1.0, U("WtazTqOb-KU"), "UN LÍQUIDO MUY PARECIDO A LA GASOLINA", m="l", g="warm", size=54)
    P(w("precauciones", 338.8) - 1.8, U("rvVhr2LngP4"), "«TODAS LAS PRECAUCIONES»", m="r", g="archival")
    G(w("vapor", 341.0) - 0.8, G20.lamp, boom_t=999.0)
    Vt(w("viernes", 346.0) - 0.4, C("candle", 1, 3.0), "", extra=[big("VIERNES 18 DE OCTUBRE DE 1867", 0.1, 0.5, 80, YELLOW), big("LA PRUEBAN POR PRIMERA VEZ", 0.6, 0.62, 48)])
    P(w("sábado", 350.6) - 0.2, U("kpaBHvDE7aQ"), "", m="in", g="warm",
      extra=[big("SÁBADO 19, PRIMERA HORA DE LA TARDE", 0.1, 0.84, 58, YELLOW)])
    Vt(w("encendida", 353.6) - 0.6, C("candle", 1, 6.0), "ENCENDIDA MENOS DE UN DÍA", size=60)
    Vt(w("vela", 358.0) - 1.4, C("candle", 0, 1.0), "UNA VELA, A UNOS 20 PIES DEL DEPÓSITO", size=58)
    Vt(w("13", 363.0) - 1.0, C("mine", 4, 1.0, "dark"), "ABAJO, LOS 13, CADA UNO EN LO SUYO", size=58, tex=DARK)
    PF(w("perforando", 366.0) - 0.4, Wst("interior1"), "PERFORANDO LA ROCA A GOLPE DE MARTILLO", "Perforando en el túnel Hoosac · " + ST, size=50)
    PF(w("llenando", 368.6) - 0.5, Wst("workers_mouth"), "LLENANDO EL BALDE DE PIEDRAS", "Obreros en la boca del túnel · " + ST)
    P(w("tobillos", 371.6) - 1.2, U("o1radglopDA"), "CON EL AGUA POR LOS TOBILLOS", m="in", g="cold")
    P(w("óvalo", 375.0) - 1.6, U("uORlNi8oS4U"), "ARRIBA, UN ÓVALO DE LUZ", "Imagen ilustrativa", "Unsplash", m="punch", size=60)
    P(w("600", 377.6) - 0.6, U("Kfkul6kU2MI"), "", m="up", g="cold",
      extra=[Darken(0.4), Counter(0, 600, "{:.0f} PIES", "HASTA LA LUZ DEL DÍA", 0.0, 0.8, (0.5, 0.44), 130)])
    G(w("bastaron", 379.8) - 0.7, G20.lamp, boom_t=2.2)
    Vt(w("segundos", 383.0) - 0.7, C("house", 0, 4.0), "EN SEGUNDOS, TODO EL EDIFICIO EN LLAMAS", size=58,
       extra=[Caption("Imagen ilustrativa · incendio de práctica de bomberos", "Vandross01 · CC BY 3.0", 0.3)])
    Vt(w("cuatro", 386.0) - 0.8, C("fire", 1, 0.0), "ARRIBA, 4 HOMBRES. LOS 4 SALIERON", size=60)
    Vt(w("Randall", 390.3) - 1.8, C("fire", 4, 1.0), "", extra=[big("EL MAQUINISTA JAMES RANDALL", 0.1, 0.46, 74, YELLOW), big("SALIÓ CON LA CAMISA ARDIENDO", 0.7, 0.58, 50)])
    Vt(w("otros", 394.6) - 1.1, N("adit5a", 0.0, "dark"), "ABAJO, OTROS 13. Y NO HABÍA FORMA DE SUBIRLOS", size=52, tex=DARK)
    add(w("quemó", 398.6) - 0.5, warp(G20.shaft, -0.6, 0.6, mode="fire", t0=0.0), [], tex=GFX)
    Vt(w("andamio", 402.6) - 0.6, C("fire", 3, 1.0), "DETRÁS, EL ANDAMIO CON LAS HERRAMIENTAS", size=54)
    P(w("Brocas", 405.4) - 0.1, U("ZukaTddnyzI"), "BROCAS, MARTILLOS, PIEZAS DE HIERRO", m="in", g="cold", size=56)
    Vt(w("bájate", 408.6) - 0.4, N("adit6", 0.0, "dark"), "AHORA BÁJATE TÚ AL FONDO: A 580 PIES DE LA LUZ", size=52, tex=DARK,
       extra=[FnOverlay(G5.flashlight, path=((0.35, 0.6), (0.55, 0.45)), r=400, t0=0.0, amb=0.12)])
    add(w("llover", 414.0) - 0.8, warp(G20.shaft, 2.0, 0.378, mode="fire", t0=0.3), [BigText("LLUEVEN HIERROS…", "bebas", 64, YELLOW, (0.2, 0.42), 0.2, None, "up", tracking=4), BigText("…Y MADEROS ARDIENDO", "bebas", 64, YELLOW, (0.2, 0.52), 1.4, None, "up", tracking=4)], tex=GFX)
    add(w("entera", 418.6) - 0.9, warp(G20.shaft, 3.7, 0.35, mode="fire", t0=0.3), [BigText("LA CASA DE MÁQUINAS,", "bebas", 60, WHITE, (0.2, 0.42), 0.2, None, "up", tracking=4), BigText("DENTRO DEL POZO", "bebas", 72, RED_, (0.2, 0.52), 0.6, None, "up", tracking=4)], tex=GFX,
        post=postshake(5))
    Vt(w("bombas", 422.4) - 0.7, N("hoist2", 0.0), "", extra=[Stamp("SIN BOMBAS", 0.3, RED_, (0.5, 0.45), -10, 120), big("NI AGUA FUERA, NI AIRE DENTRO", 0.8, 0.84, 54)])
    Vt(w("subir", 427.0) - 1.1, C("water", 4, 6.0, "dark"), "EN EL FONDO, EL AGUA EMPEZÓ A SUBIR", size=56, tex=DARK)
    G(w("humo", 431.0) - 2.6, G20.shaft, mode="smoke")
    Vt(w("escombros", 432.0) - 0.6, C("smoke", 3, 0.0, "dark"), "SOLO HUMO, ENTRE LOS ESCOMBROS", size=56, tex=DARK)
    PL(w("pueblo", 435.6) - 2.3, "04371", "EN HORAS, TODO EL PUEBLO ALREDEDOR DEL POZO", "Multitud en la boca de otro pozo (Cherry, Illinois, 1909) · Bain", size=48)
    PL(w("mujeres", 437.4) - 0.3, "2a14366", "LAS MUJERES, LOS COMPAÑEROS, LOS VECINOS", "Grabado de un accidente minero, 1887", size=50)
    Vt(w("vecinos", 441.0) - 0.3, C("smoke", 1, 2.0, "dark"), "", extra=[big("LOS QUE HABÍAN OÍDO LA EXPLOSIÓN", 0.0, 0.84, 56)], tex=DARK)
    PL(w("curiosos", 444.6) - 1.4, "1s13309_L", "AL DÍA SIGUIENTE, CURIOSOS POR MILES", "El edificio del compresor y la escombrera del túnel Hoosac, h. 1870", col=YELLOW, size=52)
    PF(w("carretas", 449.0) - 1.0, Wst("rr_river"), "EN CARRETAS, A CABALLO, A PIE", "El valle del Deerfield, h. 1870 · " + ST)
    Vt(w("humeante", 451.4) - 0.8, C("smoke", 2, 4.0), "UN AGUJERO HUMEANTE EN LO ALTO DE UNA MONTAÑA", size=52)
    Vt(w("borde", 455.0) - 1.3, C("smoke", 3, 1.0, "dark"), "Y LAS MUJERES, QUE NO SE MOVÍAN DE SU BORDE", size=52, tex=DARK)
    add(w("misma", 456.9) - 0.8, N("hole1", 2.0, "dark"), [Darken(0.55)] + question("¿Cuánto tiempo puede aguantar alguien ahí abajo?", ("cuánto", "abajo?"), size=74),
        tr="glitch", td=0.3, tex=DARK)

    # ============================== EL MARINERO (461.0 - 553.2)
    add(w("Durante", 461.0) - 0.1, *portada("EL MARINERO", C("smoke", 0, 3.0), "20 DE OCTUBRE DE 1867", "NADIE PUEDE BAJAR"), tr="flash", td=0.2, tex=CLEAN)
    P(w("restos", 464.6) - 1.1, U("4dPHQviRbWo"), "LA BOCA, TAPADA POR LOS RESTOS DEL EDIFICIO", m="in", g="archival", size=52)
    Vt(w("humeando", 467.2) - 0.5, C("fire", 6, 0.0), "TODAVÍA HUMEANDO", size=64)
    P(w("madrugada", 468.6) - 0.4, U("APK9PYmrPL0"), "HACIA LAS 4: UN HUECO ENTRE LOS ESCOMBROS", m="punch", g="cold", size=52, extra=[Badge("DE MADRUGADA", 0.2, None)])
    P(w("bajaba", 475.6) - 3.2, U("pRQk1Llu2so"), "", m="in", g="warm", extra=[big("THOMAS MALLORY:", 0.1, 0.42, 60, WHITE), big("«YO BAJO»", 0.5, 0.56, 120, YELLOW)])
    Vt(w("Antes", 477.0) - 0.1, C("fire", 3, 4.0), "ANTES, HIZO ALGO QUE DICE MUCHO", size=56)
    P(w("testamento", 481.0) - 0.4, U("Dz_WKOrSnwE"), "", m="l", g="warm", extra=[Stamp("TESTAMENTO", 0.2, RED_, (0.5, 0.45), -10, 130),
                                                                             big("POR SI NO VOLVÍA", 0.7, 0.84, 56)])
    Vt(w("tormentas", 485.6) - 1.0, C("storm", 0, 6.0), "UN MARINERO QUE HA VISTO TORMENTAS EN ALTA MAR", size=52)
    P(w("Dictando", 489.2) - 1.0, U("OshG1lLSNa4"), "DICTANDO A QUIÉN DEJA SUS COSAS", m="in", g="archival", size=56)
    Vt(w("descolgaron", 493.6) - 1.8, C("rope", 0, 1.0, "cold"), "CON LA CUERDA ATADA AL CUERPO", size=58, tex=DARK, extra=[Caption("Imagen ilustrativa", None, 0.3)])
    G(w("Seiscientos", 495.0) - 0.1, G20.shaft, mode="rope")
    PL(w("decenas", 501.4) - 1.6, "03010", "ARRIBA, DECENAS DE PERSONAS ESPERANDO", "Esperando en la boca de otro pozo (Marianna, 1908) · Bain", size=50)
    Vt(w("mujeres", 505.4) - 1.0, N("hole2", 1.0, "dark"), "ENTRE ELLAS, LAS MUJERES DE ALGUNOS DE LOS DE ABAJO", size=48, tex=DARK)
    Vt(w("goteando", 510.4) - 2.6, C("water", 5, 9.0, "dark"), "SOLO EL AGUA GOTEANDO… Y SU RESPIRACIÓN", size=54, tex=DARK)
    P(w("media", 514.0) - 1.0, U("n8F9eHOjOt0"), "MÁS DE MEDIA HORA ABAJO", m="in", g="warm", size=64)
    P(w("inundado", 515.0) - 0.4, U("AB-ono4CKog"), "EL FONDO, INUNDADO", m="l", g="cold", size=64,
      extra=[big("10–15 PIES DE AGUA Y MADEROS QUEMADOS", 0.6, 0.94, 40, YELLOW)])
    P(w("rastro", 520.2) - 0.5, U("UAFXj9dRpwo"), "NI RASTRO DEL BALDE. NI DE LOS HOMBRES", m="in", g="cold", size=56)
    Vt(w("Gritó", 522.5) - 0.1, N("adit5b", 1.0, "dark"), "GRITÓ UNA Y OTRA VEZ", size=60, tex=DARK,
       extra=[FnOverlay(G5.flashlight, path=((0.45, 0.55), (0.55, 0.5)), r=360, t0=0.0, amb=0.1)])
    Vt(w("contestó", 525.4) - 0.5, C("mine", 3, 1.0, "dark"), "NADIE LE CONTESTÓ", col=RED_, size=84, tex=DARK)
    Vt(w("subieron", 527.0) - 0.7, C("smoke", 1, 4.0, "dark"), "LO SUBIERON CASI SIN RESPIRAR", size=58, tex=DARK)
    add(w("esperanza", 530.3) - 1.6, C("smoke", 0, 6.0, "dark"), [Darken(0.5), big("«NO HAY NINGUNA ESPERANZA.", 0.1, 0.44, 76), big("ESTÁN TODOS PERDIDOS»", 0.5, 0.56, 76, YELLOW),
                                                                  big("Y SE DESMAYÓ", 2.6, 0.86, 54)], tex=DARK)
    PL(w("Ponte", 535.0) - 0.1, "04371", "PONTE EN LA BOCA DEL POZO, ENTRE ESA GENTE", "Multitud en la boca de otro pozo (Cherry, 1909) · Bain", size=48)
    Vt(w("valiente", 539.0) - 1.0, N("hole2", 2.0, "dark"), "EL MÁS VALIENTE DE LA MONTAÑA, DESMAYADO", size=54, tex=DARK)
    add(w("contraria", 545.4) - 2.0, N("adit1", 0.0, "dark"), [Darken(0.55)] + question("Nadie más ha visto el fondo. ¿Le llevas la contraria?", ("nadie", "contraria?"), size=70),
        tr="glitch", td=0.3, tex=DARK)
    Vt(w("creyeron", 548.2) - 1.0, C("smoke", 2, 2.0), "PRÁCTICAMENTE TODOS LE CREYERON", size=58)
    Vt(w("propio", 551.6) - 2.0, C("rope", 0, 5.0, "cold"), "EL PRIMERO EN VOLVER A BAJAR: EL PROPIO MALLORY", size=52, tex=DARK)

    # ============================== DADOS POR MUERTOS (553.2 - 745.5)
    add(w("Esa", 553.2) - 0.1, *portada("DADOS POR MUERTOS", C("mine", 6, 1.0), "OCTUBRE DE 1867"), tr="flash", td=0.2, tex=CLEAN)
    G(w("setenta", 556.6) - 0.4, G20.shaft, mode="rope2", t0=-0.6)
    Vt(w("pedía", 562.8) - 0.7, N("shafthouse2", 2.0), "NADIE SE LO PEDÍA. LO HACÍA ÉL", size=58, extra=[Caption(*NPSV, 0.3)])
    Vt(w("cuatro", 566.0) - 1.4, N("adit2", 0.0, "dark"), "", extra=[Darken(0.4), Counter(0, 4, "{:.0f}", "VECES BAJÓ, AL MENOS", 0.0, 0.6, (0.5, 0.44), 160)], tex=DARK)
    Vt(w("inconsciente", 568.9) - 1.2, C("mine", 7, 0.0, "dark"), "", extra=[Darken(0.4), Counter(0, 3, "{:.0f}", "LO SUBIERON INCONSCIENTE", 0.0, 0.6, (0.5, 0.44), 160)],
       tex=DARK)
    PL(w("curiosos", 571.5) - 1.2, "2a14366", "CADA VEZ QUE LO VEÍAS SUBIR DESMAYADO…", "Grabado de un accidente minero, 1887", size=50)
    Vt(w("pensado", 574.6) - 1.6, C("smoke", 2, 6.0, "dark"), "…HABRÍAS PENSADO LO MISMO", size=58, tex=DARK)
    Vt(w("nada", 576.4) - 0.4, C("smoke", 3, 2.0, "dark"), "«YA NO HAY NADA QUE HACER»", size=72, tex=DARK)
    P(w("recompensa", 578.6) - 0.8, U("5d8S0VTGvDo"), "LE OFRECIERON UNA RECOMPENSA", m="in", g="archival",
      extra=[Stamp("LA RECHAZÓ", 2.4, RED_, (0.5, 0.45), -10, 120)])
    P(w("estéreo", 583.0) - 1.2, U("DsbUbTezjgQ"), "ALGUIEN LE HIZO UNA FOTO EN ESTÉREO", "Visor estereoscópico", "Unsplash", m="in")
    P(w("visor", 584.6) - 0.8, U("mXs6xcINpmY"), "SE MIRABAN CON UN VISOR DE DOS LENTES", m="l", g="warm", size=56)
    add(w("conserva", 586.6) - 0.8, Framed(res("w_shaft583_card.jpg"), "Otra estereografía del pozo central, h. 1870 · NYPL · dominio público", grade="archival", box=(0.86, 0.74)),
        [big("Y TODAVÍA SE CONSERVA. AL DORSO:", 0.1, 0.065, 50), Darken(0.55, 1.9, 0.3),
         big("«MALLORY HACIENDO SU TERCER DESCENSO PELIGROSO»", 2.2, 0.5, 58, YELLOW)], tex=ARCH)
    P(w("bomba", 595.6) - 1.4, F(14147177153), "LA BOMBA DE INCENDIOS DE NORTH ADAMS", "North Adams hoy", "David Wilson · CC BY 2.0", m="r", size=56)
    PF(w("aire", 599.8) - 1.4, Wst("compressor"), "PARA METER AIRE EN EL POZO", "Compresores de aire del túnel Hoosac · " + ST, col=YELLOW)
    P(w("bote", 601.8) - 1.2, U("eNh90f0cSQ4"), "SE HABLÓ DE BAJAR UN BOTE", m="in", g="cold", size=60)
    Vt(w("limpio", 605.0) - 1.9, C("mine", 8, 0.0, "dark"), "CON EL AIRE UN POCO MÁS LIMPIO, MIDIÓ EL AGUA", size=52, tex=DARK)
    G(w("48", 608.4) - 0.2, G20.shaft, mode="flood", t0=0.0)
    Vt(w("paraba", 614.6) - 0.6, C("water", 6, 12.0, "dark"), "PORQUE EL AGUA NO PARABA. SIN BOMBAS…", size=54, tex=DARK)
    P(w("16", 617.0) - 0.4, U("BT6AXIbfIYo"), "", m="in", g="cold",
      extra=[Darken(0.4), Counter(0, 16, "+ {:.0f} PIES", "AL DÍA · UN PISO Y MEDIO", 0.0, 0.8, (0.5, 0.44), 140)])
    Vt(w("horas", 619.6) - 0.8, C("water", 0, 8.0, "dark"), "CADA 24 HORAS, UN PISO Y MEDIO", size=58, tex=DARK)
    G(w("primera", 623.4) - 0.4, G20.shaft, mode="flood", t0=-2.0)
    G(w("Troy", 631.4) - 2.6, G20.paper, head="PERIÓDICO DE TROY", date="OCTUBRE DE 1867", lines=("PÉRDIDAS: ≈ 100.000 DÓLARES", "A CUENTA DE LOS CONTRATISTAS", "(UNA EMPRESA DE CHICAGO)"))
    Vt(w("Chicago", 638.6) - 0.4, N("shafthouse1", 0.0), "UNA EMPRESA DE CHICAGO", size=60, extra=[Caption(*NPSV, 0.3)])
    PF(w("despidieron", 642.6) - 2.6, Wst("miners_in"), "", "Mineros en el túnel Hoosac · " + ST,
       extra=[Stamp("DESPEDIDOS", 1.6, RED_, (0.5, 0.45), -10, 130), big("A TODOS LOS DEL POZO CENTRAL", 0.1, 0.065, 52)])
    PL(w("mineros", 643.8) - 0.4, "01125", "SIN TRABAJO… Y SIN COMPAÑEROS", "Mineros de otra mina, 1911 · Lewis Hine", size=56)
    G(w("Springfield", 649.6) - 0.6, G20.paper, head="PERIÓDICO DE SPRINGFIELD", date="OCTUBRE DE 1867", lines=("«NO SE PUEDE SEÑALAR", "NINGUNA CAUSA»", "NADIE TIENE LA CULPA"))
    PL(w("29", 656.6) - 0.1, "4a18316", "", "El río Deerfield y la boca este del túnel, h. 1900 · Detroit Publishing",
       extra=[Badge("29 DE OCTUBRE DE 1867", 0.1, None), big("10 DÍAS DESPUÉS", 0.4, 0.065, 56)])
    P(w("peores", 660.8) - 0.6, U("4dPHQviRbWo"), "«UNO DE LOS PEORES ACCIDENTES DEL ESTADO»", m="in", g="archival", size=52)
    PF(w("fiesta", 663.2) - 0.8, Wst("rr_river"), "HUBO FIESTA EN EL VALLE DEL DEERFIELD", "El valle del Deerfield, h. 1870 · " + ST, col=YELLOW)
    add(w("ferrocarril", 665.2) - 0.5, mp("ht_ma", [(0, -72.3, 42.55, 2.8), (5.0, -72.35, 42.58, 3.0)],
                                         [dict(type="pin", at="ht_fitchburg", t0=0.3, label="FITCHBURG", side="r", box=True, size=38),
                                          dict(type="route", ll=[(-71.80, 42.58), (-72.2, 42.58), (-72.60, 42.59), (-72.74, 42.60)], t0=1.0, draw=3.0, color=YELLOW, width=8),
                                          dict(type="pin", at="ht_shelburne", t0=3.6, label="SHELBURNE FALLS", side="l", box=True, size=38)]),
        [big("LAS PRIMERAS MILLAS DE VÍA", 0.2, 0.88, 54)], tr="zoom", td=0.2, tex=GFX)
    Vt(w("especial", 672.6) - 0.5, C("steam", 0, 1.0), "UN TREN ESPECIAL DE 13 VAGONES", size=58, extra=[Caption(*NPSV, 0.3)])
    Vt(w("Galanada", 674.6) - 0.5, C("steam", 1, 0.0), "CON LA LOCOMOTORA ENGALANADA", size=58)
    Vt(w("gobernador", 676.3) - 0.2, C("steam", 2, 0.0), "EL GOBERNADOR, SU CONSEJO Y LOS LEGISLADORES", size=50)
    Vt(w("cántaros", 680.8) - 0.5, C("storm", 0, 9.0), "LLOVIÓ A CÁNTAROS", size=70)
    P(w("oradores", 682.4) - 0.8, U("ZxZQk7777R4"), "UN ORADOR: AQUEL TIEMPO RETRATABA LA HISTORIA DE LA LÍNEA", m="in", g="cold", size=46)
    Vt(w("Obstáculos", 686.4) - 0.3, C("storm", 0, 2.0), "", extra=[Darken(0.3), rich("OBSTÁCULOS… DESÁNIMOS… Y HASTA DESASTRES", ("desastres",), 0.1, step=0.35, y=0.5, size=72)])
    Vt(w("seguían", 689.8) - 0.5, N("hole1", 3.0, "dark"), "LOS 13 SEGUÍAN EN EL FONDO DEL POZO", col=YELLOW, size=58, tex=DARK)
    q1(w("respuesta", 692.6) - 0.6, base=N("adit3", 0.5, "dark"), badge="LA RESPUESTA")
    Vt(w("muertos", 701.6) - 2.8, C("smoke", 0, 8.0, "dark"), "DESDE LA PRIMERA NOCHE, LOS DIERON POR MUERTOS", size=52, tex=DARK)
    Vt(w("insinuó", 703.6) - 0.8, C("smoke", 1, 3.0, "dark"), "QUIEN DIJO LO CONTRARIO, NO ENCONTRÓ QUIÉN LO ESCUCHARA", size=46, tex=DARK)
    Vt(w("agua", 706.9) - 0.1, C("water", 1, 14.0, "dark"), "Y EL AGUA SUBÍA MÁS RÁPIDO DE LO QUE PODÍAN SACARLA", size=48, tex=DARK)
    PF(w("urgencia", 715.4) - 2.4, Wst("steam_shovel"), "SACARLOS DEJÓ DE SER UNA URGENCIA", "Pala de vapor en la obra · " + ST, size=52)
    PF(w("cara", 718.6) - 1.8, Wst("machine_shop"), "UNA OBRA MÁS, CARA Y LENTA", "Taller de la boca este · " + ST, col=YELLOW)
    PF(w("contratado", 723.0) - 1.2, Wst("cshaft_entr"), "", "Edificio del pozo central · " + ST, extra=[Stamp("NI UN MINERO", 0.3, RED_, (0.5, 0.45), -10, 120)])
    P(w("contrato", 728.8) - 4.0, U("rvVhr2LngP4"), "Y ARRIBA, DISCUTIENDO QUIÉN SE QUEDABA EL CONTRATO", m="r", g="archival", size=46)
    add(w("cierto", 730.4) - 0.1, C("rope", 0, 2.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("NADIE TIENE QUE BAJAR ATADO A UNA CUERDA", 0.2, 0.14, 52)], tex=DARK)
    add(w("botón", 734.6) - 0.2, C("candle", 1, 4.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("EL BOTÓN ESTÁ JUSTO DEBAJO DEL VIDEO", 0.2, 0.14, 52)], tex=DARK)
    Vt(w("perdido", 740.2) - 1.2, N("adit6", 1.0, "dark"), "ARRIBA, SE DIO TODO POR PERDIDO", size=58, tex=DARK)
    Vt(w("abajo", 744.0) - 1.0, N("hole2", 2.0, "dark"), "", extra=[Darken(0.5), rich("¿Y SI ABAJO NO PENSABAN LO MISMO?", ("abajo",), 0.1, step=0.12, y=0.5, size=76)], tex=DARK)

    # ============================== LA TUMBA (745.5 - 895.7)
    add(w("Eso", 745.5) - 0.1, *portada("LA TUMBA DE TRECE HOMBRES", C("snow", 6, 0.5), "INVIERNO DE 1867 A 1868"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("invierno", 748.0) - 0.2, C("snow", 0, 1.0), "LLEGÓ EL INVIERNO", size=70)
    Vt(w("largos", 750.6) - 0.6, C("snow", 1, 1.0), "Y ALLÍ ARRIBA, LOS INVIERNOS SON LARGOS", size=56)
    G(w("nieve", 752.4) - 0.5, G20.shaft, mode="winter")
    Vt(w("cabañas", 759.4) - 0.8, C("snow", 7, 2.0), "EN LAS CABAÑAS SE QUEDARON LAS FAMILIAS", size=54)
    P(w("casados", 763.4) - 1.8, U("775dUryB1HA"), "", m="in", g="cold", extra=[Darken(0.4), Counter(0, 3, "{:.0f} DE 13", "ESTABAN CASADOS", 0.0, 0.6, (0.5, 0.44), 140)])
    P(w("siete", 765.4) - 1.1, U("ibPkGkYa358"), "", m="in", g="cold", extra=[Darken(0.35), Counter(0, 7, "{:.0f} HIJOS", "UNA VIUDA · EL MAYOR, DE 11 AÑOS", 0.0, 0.6, (0.5, 0.44), 140)])
    Vt(w("Imagina", 768.6) - 0.1, C("snow", 2, 1.0), "PASAR EL INVIERNO A UNOS PASOS DEL AGUJERO", size=54)
    P(w("puerta", 774.6) - 2.1, U("CfAAkQTOjTY"), "CADA MAÑANA, AL ABRIR LA PUERTA, LA BOCA DEL POZO", m="in", g="archival", size=48)
    Vt(w("enterrarlo", 777.2) - 1.1, C("snow", 4, 2.0, "cold"), "Y NI SIQUIERA PUEDES ENTERRARLO", col=YELLOW, size=60)
    P(w("familias", 778.6) - 0.7, U("_xD01P064Po"), "ALGUNAS FAMILIAS SE FUERON", m="r", g="cold", size=58)
    Vt(w("quedaron", 780.2) - 0.6, C("snow", 3, 1.0, "cold"), "OTRAS SE QUEDARON", size=60, extra=[big("NO TENÍAN ADÓNDE IR… O NO QUERÍAN IRSE SIN ÉL", 1.0, 0.94, 40, YELLOW)])
    Vt(w("leyenda", 786.0) - 1.1, C("snow", 1, 6.0, "cold"), "CON LOS AÑOS NACIÓ UNA LEYENDA", size=62)
    P(w("niebla", 787.6) - 0.9, U("KEehlg4_3Pk"), "ENTRE LA NIEBLA Y LA NIEVE DE LA CUMBRE…", m="in", g="cold", size=54)
    P(w("picos", 792.4) - 1.6, U("Gc45chkzT2o"), "…LOS MINEROS PERDIDOS, CON SUS PICOS", m="l", g="cold", size=54, extra=[big("SIN DEJAR HUELLAS", 2.6, 0.94, 44, YELLOW)])
    P(w("rastro", 796.6) - 1.3, U("5d8S0VTGvDo"), "EN LA PRENSA DE LA ÉPOCA, NI RASTRO", m="in", g="archival", extra=[Stamp("LEYENDA", 0.8, RED_, (0.5, 0.45), -10, 120)])
    P(w("fantasmas", 802.6) - 2.6, F(31781500508), "UNO DE LOS TÚNELES CON MÁS HISTORIAS DE FANTASMAS", "El túnel Hoosac hoy", "Sam LaRussa · CC BY 2.0", m="in", size=48)
    Vt(w("entiende", 805.2) - 0.6, C("snow", 4, 4.0, "cold"), "Y SE ENTIENDE QUE NACIERA AHÍ", size=58)
    PF(w("enterrar", 808.8) - 2.4, Wst("mountain_st"), "", "El monte Hoosac · " + ST,
       extra=[Darken(0.3), Counter(0, 13, "{:.0f} MUERTOS", "SIN ENTERRAR, DURANTE UN AÑO", 0.0, 0.7, (0.5, 0.46), 140)])
    PF(w("tapar", 811.2) - 1.0, Wst("cshaft_entr"), "A NADIE SE LE OCURRIÓ TAPAR EL POZO", "Edificio del pozo central · " + ST)
    Vt(w("dentro", 814.4) - 1.2, C("hoist", 0, 0.0), "LA OBRA LO NECESITABA PARA SEGUIR CAVANDO", size=54, extra=[Caption(*NPSV, 0.3)])
    P(w("meses", 815.8) - 0.4, U("qINZ8zEYErY"), "Y DURANTE MESES, NADIE SACÓ EL AGUA", m="in", g="cold", size=56)
    Vt(w("agosto", 820.0) - 1.0, N("hole2", 1.0, "dark"), "AGOSTO DE 1868: TAL COMO LO DEJÓ EL INCENDIO", size=52, tex=DARK)
    G(w("extraña", 826.6) - 1.0, G20.paper, head="PERIÓDICO DE SPRINGFIELD", date="AGOSTO DE 1868", lines=("«LA EXTRAÑA TUMBA", "DE TRECE HOMBRES»"))
    PF(w("paisaje", 831.4) - 2.0, Wst("hoosac_house"), "PARTE DEL PAISAJE", "Casas junto a la obra · " + ST, size=60)
    P(w("negra", 833.4) - 1.2, U("2ZwXwfXAH1M"), "AGUA NEGRA, CON 13 HOMBRES DENTRO, AL LADO DEL CAMINO", m="in", g="cold", size=46)
    PF(w("bocas", 838.0) - 1.0, Wst("eportal_st"), "EN LAS DOS BOCAS, LA OBRA SEGUÍA COMO SI NADA", "La boca este · " + ST, size=48)
    PF(w("perforaban", 842.6) - 1.2, Wst("drill_carriage"), "OTROS HOMBRES PERFORABAN LA MISMA MONTAÑA", "Perforadora en el túnel · " + ST, size=48)
    G(w("septiembre", 846.6) - 1.4, G20.shaft, mode="pumpout")
    G(w("Gales", 856.6) - 5.0, G20.paper, head="PERIÓDICO DE SPRINGFIELD", date="SEPTIEMBRE DE 1868", lines=("UN VISITANTE INGLÉS:", "EN GALES, CUERPOS ENTEROS", "30 AÑOS DESPUÉS…"))
    PL(w("deshecho", 860.4) - 1.5, "1s12187_L", "…QUE SE DESHICIERON AL TOCAR EL AIRE", "Mineros bajo tierra, h. 1903 (otro lugar) · estereografía", size=50)
    Vt(w("preguntaba", 864.2) - 0.8, N("hole2", 0.0, "dark"), "¿QUÉ IBAN A ENCONTRAR ABAJO?", size=60, tex=DARK)
    Vt(w("vez", 869.6) - 1.4, N("adit1", 2.0, "dark"), "", extra=[Darken(0.5), rich("¿HABÍAN MUERTO TODOS A LA VEZ?", ("todos",), 0.1, step=0.12, y=0.5, size=80)], tex=DARK)
    P(w("alivio", 873.8) - 2.0, U("o1radglopDA"), "CADA PIE QUE BAJABA EL AGUA: ALIVIO Y MIEDO", m="in", g="cold", size=50)
    Vt(w("recuperar", 876.6) - 0.5, C("snow", 6, 4.0, "cold"), "QUERÍAN RECUPERAR A LOS SUYOS", size=58)
    P(w("duda", 882.4) - 2.6, U("UAFXj9dRpwo"), "PERO ASÍ SE ACABABA LA ÚLTIMA DUDA", m="in", g="cold", size=54)
    Vt(w("imaginar", 885.4) - 1.2, C("water", 2, 3.0, "dark"), "MIENTRAS ESTUVIERA LLENO, TODO ERA POSIBLE", size=52, tex=DARK)
    q2(w("escondía", 893.4) - 1.4, base=N("adit6", 2.0, "dark"))

    # ============================== EL FONDO (895.7 - 1012.4)
    add(w("mediados", 896.2) - 0.5, *portada("EL FONDO", N("adit3", 1.0), "OCTUBRE DE 1868"), tr="flash", td=0.2, tex=CLEAN)
    P(w("semana", 901.4) - 1.4, U("OshG1lLSNa4"), "CASI UN AÑO DESPUÉS DEL INCENDIO", m="in", g="archival", size=56)
    P(w("27", 904.6) - 0.6, U("AB-ono4CKog"), "TODAVÍA QUEDABAN 27 PIES", m="l", g="cold", size=62)
    Vt(w("escombros", 908.6) - 2.0, N("rock", 1.0, "dark"), "PERO YA SE LLEGABA A LOS PRIMEROS ESCOMBROS", size=52, tex=DARK)
    PF(w("balde", 911.2) - 1.4, Wst("wshaft_miners"), "BAJARON EN UN BALDE NUEVO, CON FAROLES", "Mineros en un pozo del túnel · " + ST, size=52)
    Vt(w("paredes", 913.6) - 0.6, C("hoist", 1, 0.0), "POR LAS MISMAS PAREDES POR LAS QUE CAYÓ EL VIEJO", size=50, extra=[Caption(*NPSV, 0.3)])
    Vt(w("oscuridad", 918.8) - 2.4, N("adit5b", 0.0, "dark"), "UN AÑO ENTERO DE OSCURIDAD", size=62, tex=DARK,
       extra=[FnOverlay(G5.flashlight, path=((0.3, 0.6), (0.65, 0.45)), r=420, t0=0.0, amb=0.1)])
    P(w("Maderos", 920.2) - 0.1, U("-hjwFu6DZqY"), "MADEROS NEGROS", m="in", g="cold", size=64)
    P(w("hierros", 921.6) - 0.3, U("ZukaTddnyzI"), "HIERROS RETORCIDOS", m="r", g="cold", size=64)
    Vt(w("olor", 923.4) - 0.6, C("water", 3, 1.0, "dark"), "12 MESES CERRADO BAJO EL AGUA", size=58, tex=DARK)
    add(w("martes", 926.4) - 0.5, N("hole1", 0.0, "dark"), [Darken(0.5), Badge("MARTES 13 DE OCTUBRE DE 1868", 0.1, None), big("APARECEN LOS PRIMEROS CUERPOS", 0.4, 0.5, 70)],
        tex=DARK)
    Vt(w("seis", 930.8) - 0.4, C("mine", 9, 0.0, "dark"), "", extra=[Darken(0.4), Counter(0, 6, "{:.0f}", "ERAN SEIS. ESTABAN JUNTOS", 0.0, 0.6, (0.5, 0.44), 170)], tex=DARK)
    P(w("siete", 933.6) - 1.0, U("HFRdT2570_U"), "LOS OTROS SIETE, DE DEBAJO DE LOS MADEROS Y LOS HIERROS", m="in", g="cold", size=46)
    Vt(w("días", 935.6) - 0.6, N("rock", 3.0, "dark"), "EN LOS DÍAS SIGUIENTES", size=58, tex=DARK)
    Vt(w("huesos", 940.0) - 0.8, C("smoke", 3, 2.0, "dark"), "HUESOS ROTOS. ALGUNO, EL CRÁNEO FRACTURADO", size=50, tex=DARK)
    add(w("caída", 944.6) - 1.2, warp(G20.shaft, 3.3, 0.5, mode="fire", t0=0.3), [BigText("A ESOS LOS MATÓ", "bebas", 60, WHITE, (0.2, 0.42), 0.2, None, "up", tracking=4), BigText("LA CAÍDA DE LA CASA DE MÁQUINAS", "bebas", 46, YELLOW, (0.2, 0.52), 0.5, None, "up", tracking=3)], tex=GFX)
    PL(w("tocarlos", 947.8) - 1.2, "3a25654", "BAJARON LOS ATAÚDES HASTA LA PLATAFORMA MÁS BAJA", "Equipo de rescate buscando cuerpos en otra mina (Argonaut, 1922) · Bain", size=46)
    Vt(w("plataforma", 950.6) - 0.6, C("candle", 1, 3.0, "dark"), "ALLÍ MISMO, EN LA PLATAFORMA MÁS BAJA", size=54, tex=DARK)
    PF(w("North", 954.6) - 1.8, Wst("mtn_northadams"), "UNO A UNO, HASTA NORTH ADAMS", "North Adams desde el monte Hoosac, h. 1870 · " + ST, col=YELLOW)
    P(w("llorar", 960.4) - 3.6, U("KbrIt7dkimk"), "POR FIN, UN ATAÚD DELANTE DEL QUE LLORAR", m="in", g="archival", size=52)
    P(w("acuerdo", 964.0) - 1.8, U("Gy4nokYkkok"), "LOS PERIÓDICOS NI SE PUSIERON DE ACUERDO", m="l", g="archival", size=52)
    Vt(w("sorprendente", 967.4) - 1.6, C("smoke", 1, 6.0, "dark"), "UNO: «UN ESTADO SORPRENDENTE»", col=YELLOW, size=58, tex=DARK)
    Vt(w("contrario", 970.6) - 0.8, C("water", 4, 2.0, "dark"), "OTRO: TODO LO CONTRARIO", col=RED_, size=58, tex=DARK)
    Vt(w("reconocidos", 973.8) - 2.0, C("candle", 0, 8.0), "CASI TODOS FUERON RECONOCIDOS POR LOS SUYOS", size=50)
    G(w("menos", 976.6) - 0.6, G20.stone, mode="unknown", t0=-0.6)
    G(w("Troy", 981.6) - 2.2, G20.paper, head="PERIÓDICO DE TROY", date="POCOS DÍAS DESPUÉS DEL INCENDIO", lines=("LA ESCALERA", "NO LLEGABA AL FONDO"))
    G(w("escalera", 989.4) - 1.0, G20.shaft, mode="ladder")
    P(w("agarrarse", 999.4) - 3.0, U("5EoKAdyStik"), "ENTRE EL FONDO Y LA PLATAFORMA, NADA A LO QUE AGARRARSE", m="down", g="cold", size=44)
    G(w("completa", 1002.0) - 1.2, G20.paper, head="PERIÓDICO DE TROY", date="1867", lines=("«CON LA ESCALERA COMPLETA,", "LOS QUE NO ESTABAN HERIDOS", "QUIZÁ HABRÍAN ESCAPADO»"))
    Vt(w("vivo", 1009.4) - 2.4, N("adit5a", 1.0, "dark"), "", extra=[Darken(0.5), rich("SOLO SI ALGUIEN SIGUIÓ VIVO DESPUÉS DEL DERRUMBE", ("vivo",), 0.1, step=0.1, y=0.5, size=66)],
       tex=DARK)

    # ============================== LA BALSA (1012.4 - end)
    add(w("Queda", 1012.4) - 0.1, *portada("LA BALSA", C("water", 5, 6.0), None, "LA RESPUESTA"), tr="flash", td=0.2, tex=CLEAN)
    q2(w("escondía", 1015.4) - 0.9, base=N("hole1", 1.0, "dark"), badge="LA RESPUESTA")
    G(w("balsa", 1017.6) - 0.1, G20.shaft, mode="raft", t0=0.6)
    Vt(w("capataz", 1024.4) - 0.8, C("water", 6, 4.0, "dark"), "SEGÚN EL CAPATAZ: SOBREVIVIERON AL DERRUMBE", size=50, tex=DARK)
    G(w("hecho", 1028.6) - 0.8, G20.shaft, mode="raft", t0=-2.0)
    P(w("horas", 1035.0) - 2.0, U("n8F9eHOjOt0"), "ALGUNOS VIVIERON VARIAS HORAS", m="in", g="warm", size=62)
    Vt(w("desvestir", 1037.0) - 1.3, C("candle", 0, 4.0, "dark"), "UNO, A MEDIO DESVESTIR. OTRO SE TAPABA LA CARA", size=50, tex=DARK)
    P(w("aire", 1041.6) - 1.3, U("BT6AXIbfIYo"), "", m="in", g="cold", extra=[big("¿EL AIRE…", 0.1, 0.42, 96), big("…O EL AGUA?", 0.8, 0.58, 96, YELLOW)])
    G(w("Ponte", 1043.3) - 0.1, G20.shaft, mode="raft", t0=-4.0)
    P(w("escalera", 1047.6) - 0.6, U("5EoKAdyStik"), "UNA ESCALERA QUE SE CORTA 75 PIES POR ENCIMA", m="up", g="cold", size=50)
    P(w("último", 1051.6) - 0.4, U("pRQk1Llu2so"), "LA VES CON EL ÚLTIMO FAROL… Y NO LA ALCANZAS", m="in", g="warm", size=52)
    PF(w("Mallory", 1057.0) - 2.6, Wst("mountain_st"), "", "El monte Hoosac · " + ST,
       extra=[big("UN AÑO CREYENDO A MALLORY:", 0.1, 0.065, 52), Darken(0.5, 0.4, 0.3), big("«NO HAY ESPERANZA»", 0.6, 0.5, 96, YELLOW)])
    Vt(w("15", 1061.6) - 1.4, N("adit2", 0.5, "dark"), "", extra=[Darken(0.4), Counter(0, 15, "≈ {:.0f} HORAS", "CUANDO ÉL BAJÓ, YA ERA TARDE", 0.0, 0.7, (0.5, 0.44), 140)],
       tex=DARK)
    Vt(w("hubo", 1066.8) - 2.0, C("candle", 0, 1.0), "", extra=[rich("PERO ALLÍ ABAJO, AL MENOS UN RATO, SÍ LA HUBO", ("sí", "hubo"), 0.1, step=0.12, y=0.5, size=68)])
    Vt(w("prueba", 1069.8) - 0.5, C("water", 0, 6.0, "dark"), "Y LA PRUEBA ESTUVO UN AÑO EN EL FONDO", size=58, tex=DARK)
    add(w("historias", 1073.2) - 0.8, C("candle", 1, 6.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("AQUÍ LAS HISTORIAS NO TARDAN UN AÑO EN SALIR", 0.2, 0.14, 50)],
        tex=DARK)
    G(w("chimenea", 1080.0) - 2.3, G20.profile, mode="today", t0=0.0)
    G(w("granito", 1085.4) - 1.0, G20.stone, mode="named")
    add(w("hubieras", 1092.4) - 0.7, C("smoke", 0, 4.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿TÚ HABRÍAS BAJADO?",
                                                                                      line2="¿DESPUÉS DE VER SUBIR A MALLORY DESMAYADO?",
                                                                                      cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _declutter(S)

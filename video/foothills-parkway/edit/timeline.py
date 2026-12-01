"""The edit: every shot of the Foothills Parkway video, synced to the voice-over (times in seconds)."""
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
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1129.98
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


# ------------------------------------------------------------------ Foothills Parkway specifics
U = lambda i: f"u_{i}.jpg"
F = lambda i: f"f_{i}.jpg"
RED_ = (232, 64, 56)
GREEN_ = (90, 210, 120)
GOLD = (236, 190, 70)
CAP_LOC = "Library of Congress"
NPSF = "Great Smoky Mountains NP · dominio público"
NPSV = ("Foothills Parkway · video del Servicio de Parques", "NPS · obra del gobierno de EE. UU.")
HS = "Carol M. Highsmith · " + CAP_LOC
WV, WAL, GAT, COS, CHI, LR = (-83.644, 35.728), (-83.821, 35.718), (-83.5102, 35.7143), (-83.231, 35.79), (-84.008, 35.561), (-83.941, 35.634)
ML = G19.MISSING_LINK


def ll(name):
    return G19.parkway(name)


POOL = {
    "aerial": ["np_aerial4", "np_aerial5", "np_aerial2", "np_aerial3", "np_aerial1"],
    "fall": ["np_fall_view", "np_fall_mtn", "np_fall_road", "np_fall_road2", "np_fall_forest", "np_fall_cove", "np_fall_color", "np_fall_meadow"],
    "water": ["np_fall_stream", "np_fall_cascade", "np_fall_stream2", "np_fall_water", "np_fall_creek", "np_fall_cascade2", "np_fall_falls", "np_stream3"],
    "fog": ["mk_100409", "np_fogwalk", "np_mtn2", "np_fogfall", "np_fall_view", "np_fall_color", "np_fall_cove"],
    "works": ["np_cut516", "np_cut528", "np_slide", "np_qa", "np_work468", "np_crane564", "np_crew576"],
    "build": ["np_seg1", "np_seg2", "np_seg3", "np_seg4", "np_seg5", "np_seg6", "np_gantry", "np_cast1", "np_cast2"],
    "drive": ["mk_4633", "mk_2392", "mk_100341", "np_road1", "np_fall_road"],
    "traffic": ["mk_3304", "np_park_cars", "np_park_road", "np_bj_cars"],
    "rain": ["mk_22729", "mk_2716", "mk_18310", "mk_2206", "mk_4422"],
    "office": ["mk_39856", "mk_4835", "mk_1439", "mk_39838"],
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


def _card(t, dur, lines=()):
    from gfx import background
    img = background("dark_grid", t)
    for tx, sz, col, y, t0 in lines:
        G2.label(img, tx, 960, 1080 * y, ease_out(prog(t, t0, 0.4)), sz, col)
    return img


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


def park_layer(t0=0.0, alpha=0.32):
    return dict(type="polys", polys=G19.park_polys(), t0=t0, fill=(70, 140, 80), color=(120, 200, 120), alpha=alpha)


def built(t0=0.2, draw=1.6, names=("west1", "west2", "spur", "east"), color=GREEN_, width=7):
    return [dict(type="route", ll=ll(n), t0=t0 + 0.2 * i, draw=draw, color=color, width=width, smooth=False) for i, n in enumerate(names)]


def gap(t0=0.6, draw=1.6, color=RED_):
    return dict(type="route", ll=G19.GAP, t0=t0, draw=draw, color=color, width=6, dash=18, smooth=True)


SM = [(0, -83.62, 35.70, 0.95)]


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def P(t, img, txt, cap=None, sub=None, m="in", g="doc", col=WHITE, size=62, y=0.86, extra=()):
        ov = [big(txt, 0.1, y, size, col)] if txt else []
        if cap:
            ov.append(Caption(cap, sub, 0.3))
        add(t, kb(img, m, g), ov + list(extra), tex=ARCH if g in ("archival", "faded") else CLEAN)

    def PL(t, lid, txt, cap, col=WHITE, size=54, fb=None, extra=()):
        add(t, LC(lid, fb or C("fall", 0), cap), [big(txt, 0.1, 0.065, size, col)] + list(extra), tex=ARCH)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        add(t, base, ([big(txt, 0.0, y, size, col)] if txt else []) + list(extra), tr=tr, td=0.15 if tr else 0.0, tex=tex, post=post)

    def q1(t0, badge="PREGUNTA 1", base=None):
        add(t0, base or N("snowbr2", 1.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Qué tenía ese trocito para frenarlo todo casi treinta años?", ("trocito", "treinta"), size=74),
            tr="glitch", td=0.3, tex=DARK)

    def q2(t0, badge="PREGUNTA 2", base=None):
        add(t0, base or C("fog", 0, 2.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Y por qué, en el centro, todavía no han puesto ni una piedra?", ("centro,", "piedra?"), size=74),
            tr="glitch", td=0.3, tex=DARK)

    # ============================== INTRO (0 - 44.8): very fast, almost all video
    Vt(0.0, N("aerial4", 0.5), "", extra=[rich("IMAGINA UNA CARRETERA…", ("carretera…",), 0.2, step=0.09, y=0.84, size=74, maxw=0.86)])
    Vt(w("cientos", 1.4) - 0.2, N("park_road", 0.5), "", extra=[Darken(0.45), Counter(0, 500000, "{:,.0f}", "PERSONAS AL AÑO, MÁS O MENOS", 0.1, 1.2, (0.5, 0.44), 120)],
       tr="whip_l")
    P(w("llegan", 5.2) - 0.3, U("vIZEh7sROGQ"), "LLEGAN AL FINAL… Y DAN LA VUELTA", col=YELLOW)
    PL(w("1944", 8.6) - 0.6, "47244", "EL CONGRESO LA APROBÓ EN 1944", "Roosevelt firma leyes, 1936 (otra ocasión) · Harris & Ewing", YELLOW,
       extra=[Badge("1944", 0.1, None)])
    add(w("asfalto", 11.6) - 0.3, cus(G19.pieces, t0=0.0, mode="none"), [big("ASFALTO… BOSQUE… ASFALTO", 0.4, 0.14, 64)], tr="zoom", td=0.2, tex=GFX)
    Vt(w("bosque", 16.1) - 0.4, C("fall", 0, 1.0), "", extra=[Darken(0.45), Counter(0, 30, "MÁS DE {:.0f} MILLAS", "DE BOSQUE · ≈ 50 KM", 0.1, 1.0, (0.5, 0.44), 120)])
    add(w("comprado", 18.1) - 0.3, cus(G19.corridor, t0=0.0), [big("UN BOSQUE COMPRADO PARA UNA CARRETERA", 0.2, 0.86, 62, YELLOW)], tex=GFX)
    P(w("170", 21.2) - 0.4, U("8lnbXtxFGZw"), "", extra=[Darken(0.45), Counter(0, 170, "+ {:.0f} MILLONES", "DE DÓLARES GASTADOS", 0.1, 1.0, (0.5, 0.44), 140)])
    PL(w("familias", 22.6) - 0.3, "8c35793", "Y A ALGUNAS FAMILIAS LES QUITARON SU TIERRA", "Granja cerca de las Smokies, 1939 · FSA", RED_)
    Vt(w("trocito", 26.4) - 0.4, N("snowbr2", 0.5, "cold"), "", extra=[big("MENOS DE 2 MILLAS · ≈ 3 KM", 0.0, 0.14, 64, YELLOW),
                                                                       big("CASI 30 AÑOS FRENÁNDOLO TODO", 0.6, 0.86, 64)], tr="flash")
    P(w("foothills", 30.4) - 0.6, F(44153891810), "", "Entrada de la Foothills Parkway", NPSF,
      extra=[BigText("FOOTHILLS PARKWAY", "bebas", 140, YELLOW, (0.5, 0.18), 0.2, None, "zoom", tracking=6)])
    add(w("mapa", 33.2) - 0.4, mp("fp_sm", SM, [park_layer(0.0)] + built(0.2, 1.2, color=YELLOW) + [gap(0.6, 1.0, YELLOW)]),
        [big("EN EL MAPA, YA ESTÁ TERMINADA", 0.2, 0.9, 62, YELLOW)], tr="zoom", td=0.2, tex=GFX)
    add(w("real", 35.2) - 0.4, mp("fp_sm", SM, [park_layer(0.0)] + built(-2.0, 0.2) + [gap(-2.0, 0.2)]), [Stamp("EN LA VIDA REAL, NO", 0.1, RED_, (0.5, 0.2), -5, 90)],
        tex=GFX, post=postshake(3))
    q1(w("tenía", 37.5) - 0.3)
    q2(w("centro", 42.1) - 1.4)

    # ============================== DÓNDE SE ACABA (44.8 - 139.2)
    add(w("escondido", 46.2) - 1.0, *portada("DÓNDE SE ACABA", N("aerial5", 0.5), None, "LA FOOTHILLS PARKWAY"), tr="flash", td=0.2, tex=CLEAN)
    add(w("oficial", 48.2) - 0.4, mp("fp_sm", SM, [park_layer(0.0)] + built(0.0, 0.4) + [gap(0.3, 1.6, GREEN_)]),
        [big("DIBUJADA DE PUNTA A PUNTA", 0.2, 0.9, 62, YELLOW)], tex=GFX)
    Vt(w("auto", 52.4) - 0.4, N("road1", 0.0), "PERO SI VAS EN AUTO…", extra=[Caption(*NPSV, 0.3)])
    P(w("golpe", 55.0) - 0.3, U("3Nxy3XozgIM"), "SE ACABA DE GOLPE EN WEARS VALLEY", col=YELLOW, extra=[Stamp("FIN", 0.3, RED_, (0.5, 0.3), -6, 120)])
    add(w("hueco", 57.4) - 0.3, cus(G19.pieces, t0=-1.2, mode="none"), [big("UN HUECO TAN LARGO COMO LO QUE YA ESTÁ HECHO", 0.6, 0.14, 54)], tex=GFX)
    Vt(w("bajas", 63.6) - 0.3, N("road1", 5.0), "SI TE BAJAS AHÍ Y MIRAS HACIA ADELANTE…")
    Vt(w("cerca", 66.4) - 0.3, N("forest540", 0.5), "NI UNA CERCA, NI UN CARTEL DE OBRA")
    P(w("árboles", 68.6) - 0.2, U("UxakjtPzlT0"), "SOLO ÁRBOLES", col=GREEN_, size=90, y=0.5)
    add(w("pasillo", 70.6) - 0.3, cus(G19.corridor, t0=0.0), tex=GFX)
    Vt(w("visitado", 76.0) - 0.8, C("fall", 1, 1.0), "", extra=[Badge("EL PARQUE NACIONAL MÁS VISITADO DEL PAÍS", 0.1, None),
                                                               big("PEGADO A LAS SMOKIES", 0.3, 0.86, 70, YELLOW)])
    P(w("paga", 78.4) - 0.3, U("QOMqVVzJbzs"), "", extra=[Darken(0.35), rich("¿QUIÉN PAGA UN PASILLO ASÍ PARA LLENARLO DE ÁRBOLES?", ("árboles?",), 0.1, step=0.07,
                                                                                    y=0.5, size=70, maxw=0.8)])
    P(w("vacío", 83.0) - 0.8, F(45921021582), "LO QUE SÍ ESTÁ HECHO NO SE QUEDA VACÍO", "Mirador de la Foothills Parkway, 2018", NPSF)
    add(w("exacto", 85.0) - 0.4, mp("fp_sm", [(0, -83.62, 35.70, 0.95), (2.2, -83.65, 35.73, 0.42)],
                                     [park_layer(0.0)] + built(-1.0, 0.2) + [dict(type="pin", at=WV, t0=1.2, label="WEARS VALLEY: AQUÍ SE ACABA", side="r", box=True, size=40)]),
        tex=GFX)
    P(w("GPS", 90.6) - 0.4, U("pvcfz7VCc3I"), "EL GPS TE BAJA AL VALLE")
    P(w("outlets", 94.0) - 0.4, F(257831734), "OUTLETS, HOTELES Y SEMÁFOROS", "Pigeon Forge", "Flickr · CC BY 2.0")
    P(w("Pigeon", 95.8) - 0.2, U("MLRonmR0XBk"), "PIGEON FORGE", col=YELLOW, size=90)
    Vt(w("evitar", 98.8) - 0.8, C("traffic", 0, 2.0), "JUSTO EL TRÁFICO QUE ESTA CARRETERA IBA A EVITAR", size=56)
    Vt(w("mejora", 101.6) - 0.6, N("aerial2", 6.0), "Y AL OTRO LADO DEL HUECO…")
    add(w("sueltos", 104.4) - 0.6, cus(G19.pieces, t0=0.0, mode="three"), tex=GFX)
    Vt(w("puente", 110.4) - 0.5, N("under600", 3.0), "UN PUENTE QUE GANÓ PREMIOS DE INGENIERÍA", extra=[Caption(*NPSV, 0.3)])
    Vt(w("sirvió", 114.0) - 0.6, N("snowwork", 4.0, "cold"), "…Y QUE DURANTE AÑOS NO LE SIRVIÓ A NADIE", col=YELLOW, size=58)
    Vt(w("llegaremos", 115.9) - 0.1, N("aerial4", 4.0), "YA LLEGAREMOS A ÉL")
    Vt(w("antigua", 120.4) - 1.8, N("aerial2", 1.5), "LA OBRA SIN TERMINAR MÁS ANTIGUA DE TENNESSEE", size=56)
    PL(w("parkways", 122.4) - 0.4, "43374", "LAS PARKWAYS QUE MANDÓ CONSTRUIR EL CONGRESO", "Blue Ridge Parkway · " + HS)
    Vt(w("única", 126.0) - 0.4, N("aerial3", 2.0), "", extra=[Stamp("LA ÚNICA A MEDIAS", 0.1, YELLOW, (0.5, 0.4), -5, 100)])
    P(w("ésta", 128.8) - 0.2, U("UP-OPmjzeP0"), "LAS DEMÁS SE ACABARON. ESTA, NO", col=YELLOW)
    Vt(w("dueño", 131.0) - 0.4, N("fall_forest", 1.0), "ESE BOSQUE TIENE DUEÑO… Y UN PAPEL FIRMADO", size=58)
    Vt(w("ganada", 135.0) - 0.8, C("fog", 0, 1.0), "NO EMPIEZA CON UNA CARRETERA GANADA")
    PL(w("perdió", 137.2) - 0.6, "12424", "SINO CON UNA QUE TENNESSEE PERDIÓ", "Blue Ridge Parkway, Carolina del Norte · " + HS, YELLOW)

    # ============================== LA CARRETERA QUE TENNESSEE PERDIÓ (139.2 - 271.6)
    add(w("1934", 139.9) - 0.6, *portada("LA CARRETERA PERDIDA", C("fog", 1, 2.0), "1934"), tr="flash", td=0.2, tex=CLEAN)
    add(w("quitaron", 142.2) - 0.6, mp("fp_tn", [(0, -82.4, 36.1, 0.8), (2.6, -82.4, 36.0, 0.9)],
                                       [dict(type="state", name="Tennessee", t0=0.2, color=YELLOW, width=3),
                                        dict(type="state", name="North Carolina", t0=0.4, color=(140, 180, 220), width=3),
                                        dict(type="polys", polys=G19.blue_ridge(), t0=0.8, fill=(110, 170, 220), color=(140, 200, 240), alpha=0.6),
                                        dict(type="label", at=(-84.6, 35.95), text="TENNESSEE", t0=0.4, size=40, box=True),
                                        dict(type="label", at=(-80.2, 35.55), text="CAROLINA DEL NORTE", t0=0.6, size=40, box=True)]),
        tr="zoom", td=0.2, tex=GFX)
    P(w("expertos", 146.0) - 0.6, U("XWW746i6WoM"), "WASHINGTON IGNORÓ A SUS PROPIOS EXPERTOS")
    P(w("estrenar", 149.0) - 0.4, F(31031376977), "LAS SMOKIES ESTRENABAN PARQUE NACIONAL", "Great Smoky Mountains", NPSF)
    P(w("panorámica", 152.6) - 0.6, F(29808153013), "UNA GRAN CARRETERA PANORÁMICA", "Blue Ridge Parkway", "Flickr · CC BY 2.0")
    P(w("Blue", 154.4) - 0.1, U("aLMpxpG1wL0"), "LA BLUE RIDGE PARKWAY", col=YELLOW, size=90, y=0.5)
    PL(w("cumbres", 157.0) - 0.4, "43378", "POR LAS CUMBRES DE LOS APALACHES", "Montañas Blue Ridge · " + HS)
    add(w("pelearon", 159.6) - 0.4, mp("fp_tn", [(0, -82.6, 35.85, 1.1)],
                                       [dict(type="state", name="Tennessee", t0=0.0, color=YELLOW, width=3),
                                        dict(type="state", name="North Carolina", t0=0.0, color=(140, 180, 220), width=3),
                                        dict(type="polys", polys=G19.park_polys(), t0=0.0, fill=(70, 140, 80), color=(120, 200, 120), alpha=0.5),
                                        dict(type="route", path=[(-81.9, 36.15), (-82.6, 36.05), (-83.2, 35.92), (-83.55, 35.76)], t0=0.3, draw=1.4, color=YELLOW, width=6, dash=16),
                                        dict(type="route", path=[(-81.9, 36.15), (-82.4, 35.7), (-82.9, 35.55), (-83.3, 35.52)], t0=0.9, draw=1.4, color=(140, 200, 240), width=6),
                                        dict(type="label", at=(-82.7, 36.25), text="RUTA DE TENNESSEE", t0=0.6, size=34, box=True, color=YELLOW),
                                        dict(type="label", at=(-82.5, 35.35), text="RUTA DE CAROLINA DEL NORTE", t0=1.2, size=34, box=True)]),
        [big("¿POR DÓNDE LLEGA A LAS SMOKIES?", 0.1, 0.1, 60)], tex=GFX)
    add(w("ganó", 164.6) - 0.2, mp("fp_tn", [(0, -82.6, 35.85, 1.1)],
                                   [dict(type="state", name="North Carolina", t0=0.0, color=(140, 180, 220), width=3),
                                    dict(type="polys", polys=G19.park_polys(), t0=0.0, fill=(70, 140, 80), color=(120, 200, 120), alpha=0.5),
                                    dict(type="route", path=[(-81.9, 36.15), (-82.4, 35.7), (-82.9, 35.55), (-83.3, 35.52)], t0=-1.0, draw=0.2, color=(140, 200, 240), width=8)]),
        [Stamp("GANÓ CAROLINA DEL NORTE", 0.1, YELLOW, (0.5, 0.18), -5, 80)], tex=GFX)
    P(w("comisión", 166.6) - 0.3, U("AFB6S2kibuk"), "UNA COMISIÓN HABÍA RECOMENDADO LA RUTA DE TENNESSEE", g="faded", size=54)
    PL(w("secretario", 170.0) - 0.4, "26208", "", "Harold L. Ickes, 1939 · Harris & Ewing",
       extra=[LowerThird("HAROLD ICKES", "SECRETARIO DEL INTERIOR", 0.3)])
    add(w("noviembre", 173.6) - 0.6, cus(_card, lines=[("LA DECISIÓN SE FIRMÓ EL", 56, GREY_, 0.36, 0.0), ("10 DE NOVIEMBRE DE 1934", 120, YELLOW, 0.52, 0.2),
                                                        ("GUÁRDATE ESA FECHA", 60, WHITE, 0.7, 1.6)]), tex=GFX)
    PL(w("mal", 178.8) - 0.6, "8c10842", "EN TENNESSEE, AQUELLO CAYÓ MUY MAL", "Granja cerca de las Smokies, 1939 · FSA")
    PL(w("turistas", 181.0) - 0.4, "1a13552", "TURISTAS, GASOLINERAS Y RESTAURANTES", "Hotel de Gatlinburg, postal de 1945", YELLOW)
    Vt(w("frontera", 185.0) - 0.6, C("fog", 2, 1.0), "…AL OTRO LADO DE LA FRONTERA")
    Vt(w("Knoxville", 186.9) - 0.4, N("fall_mtn", 1.0), "UN GRUPO DE KNOXVILLE SACÓ OTRA IDEA", col=YELLOW)
    add(w("propia", 191.0) - 0.4, mp("fp_sm", SM, [park_layer(0.0), dict(type="route", ll=ll("west1") + ll("west2") + G19.GAP[1:] + ll("east"), t0=0.3, draw=2.6,
                                                                       color=YELLOW, width=7, smooth=False),
                                                   dict(type="label", at=(-83.75, 35.86), text="POR LAS FALDAS, DEL LADO DE TENNESSEE", t0=1.0, size=36, box=True)]),
        [big("UNA PARKWAY PROPIA", 0.1, 0.1, 70, YELLOW)], tex=GFX)
    Vt(w("camiones", 197.6) - 0.4, N("fall_road2", 0.5), "", extra=[Stamp("SIN CAMIONES DE REPARTO", 0.1, YELLOW, (0.5, 0.3), -4, 70),
                                                                   Stamp("SIN CARTELES DE ANUNCIOS", 1.0, YELLOW, (0.5, 0.55), 3, 70)])
    PL(w("febrero", 203.0) - 1.0, "47244", "LA LEY: 22 DE FEBRERO DE 1944", "Roosevelt firma leyes, 1936 (otra ocasión) · Harris & Ewing", YELLOW)
    P(w("guerra", 208.6) - 0.6, U("mU_xG4wNkKw"), "CON MEDIO PAÍS PENDIENTE DE LA GUERRA", g="faded")
    Vt(w("consolación", 212.0) - 0.8, N("fall_meadow", 1.0), "UN PREMIO DE CONSOLACIÓN", col=YELLOW, size=80, y=0.5)
    add(w("corredor", 214.4) - 0.6, mp("fp_sm", SM, [park_layer(0.0), dict(type="route", ll=ll("west1") + ll("west2") + G19.GAP[1:] + ll("east"), t0=0.2, draw=2.4,
                                                                         color=YELLOW, width=7, smooth=False),
                                                     dict(type="label", at=(-83.62, 35.86), text="72 MILLAS · ≈ 116 KM", t0=1.6, size=52, box=True, color=YELLOW),
                                                     dict(type="label", at=(-83.4, 35.6), text="PARQUE NACIONAL", t0=0.4, size=36, box=True)]),
        [big("PEGADO AL BORDE NORTE DEL PARQUE", 0.1, 0.1, 58)], tex=GFX)
    P(w("2026", 219.8) - 0.6, U("YzBXAWOtp-w"), "HOY, EN 2026, TODAVÍA NO SE PUEDEN MANEJAR SEGUIDAS", size=52)
    add(w("trato", 223.8) - 0.6, cus(G19.two_sides, t0=0.3, left=("TENNESSEE", "PONÍA LA TIERRA"), right=("WASHINGTON", "CONSTRUÍA Y MANTENÍA")), tex=GFX)
    PL(w("expropiando", 232.4) - 0.8, "8c10841", "COMPRANDO… O EXPROPIANDO", "Granja cerca de las Smokies, 1939 · FSA", RED_)
    PL(w("acres", 235.4) - 0.6, "8c10799", "", "Paisaje cerca de las Smokies, 1939 · FSA",
       extra=[Darken(0.45), Counter(0, 8800, "≈ {:,.0f} ACRES", "EN TRES CONDADOS · ≈ 3.560 HA", 0.1, 1.0, (0.5, 0.5), 110)])
    add(w("gusto", 238.6) - 0.6, LC("3b04085", C("fall", 2), "Familia de las montañas del este de Tennessee, 1910"),
        [big("HUBO QUIEN VENDIÓ CON GUSTO… Y QUIEN NO", 0.1, 0.065, 54)], tex=ARCH)
    P(w("juicio", 245.2) - 0.8, U("AFB6S2kibuk"), "1955: A JUICIO PARA EXPROPIAR", g="faded", extra=[Badge("CONDADO DE SEVIER", 0.1, None)])
    PL(w("acres", 248.3) - 0.2, "153672p", "", "Casa de campo en Townsend, condado de Blount · HABS",
       extra=[BigText("7 ACRES", "bebas", 180, YELLOW, (0.5, 0.45), 0.1, None, "pop", tracking=6)])
    P(w("rayita", 251.0) - 0.4, U("q5NugQind8M"), "PARA EL ESTADO: UNA RAYITA EN UN PLANO", g="faded", size=56)
    PL(w("huerto", 254.3) - 0.6, "153669p", "EL HUERTO…", "Cabaña de John Oliver, Townsend · HABS")
    PL(w("corral", 255.2) - 0.1, "153644p", "EL CORRAL…", "Granero de Witt Shields, Townsend · HABS")
    PL(w("abuelos", 256.6) - 0.4, "153667p", "Y LA CASA DE LOS ABUELOS", "Casa de Becky Cable, Townsend · HABS", YELLOW)
    P(w("lugar", 258.4) - 0.3, U("vc2kDGrPqUY"), "PONTE EN SU LUGAR")
    P(w("obligan", 259.4) - 0.2, U("RNRAyFTo3Tw"), "TE OBLIGAN A DEJAR TU TIERRA", g="faded")
    Vt(w("mínimo", 263.0) - 0.3, N("aerial1", 1.5), "LO MÍNIMO QUE ESPERAS ES VERLA ALGÚN DÍA", size=58)
    add(w("cumplió", 266.0) - 0.4, cus(G19.checklist, t0=0.2, items=("LA TIERRA: 8.800 ACRES",), title="TENNESSEE CUMPLIÓ ENSEGUIDA"), tex=GFX)
    Vt(w("mitad", 268.6) - 0.2, C("fog", 2, 1.0), "LA OTRA MITAD IBA A TARDAR BASTANTE MÁS", col=YELLOW, size=58)

    # ============================== LAS DOS PUNTAS (271.6 - 418.4)
    add(w("empezó", 272.6) - 0.8, *portada("LAS DOS PUNTAS", N("aerial3", 1.0), "1950 · 1989"), tr="flash", td=0.2, tex=CLEAN)
    add(w("Spur", 277.2) - 1.2, mp("fp_sm", [(0, -83.55, 35.74, 0.5)], [park_layer(0.0), dict(type="route", ll=ll("spur"), t0=0.3, draw=1.2, color=YELLOW, width=8, smooth=False),
                                                                       dict(type="pin", at=GAT, t0=1.0, label="GATLINBURG", side="r", box=True, size=40),
                                                                       dict(type="label", at=(-83.47, 35.78), text="EL SPUR", t0=0.6, size=44, box=True, color=YELLOW)]),
        [big("PRIMERO, EL TROZO MÁS FÁCIL", 0.1, 0.1, 58)], tex=GFX)
    PL(w("1960", 281.8) - 0.6, "8a01313", "EL RESTO NO SE MOVIÓ HASTA 1960", "Granja en los Apalaches, 1936 · FSA")
    PL(w("tortuga", 284.6) - 0.6, "8a31618", "Y DESPUÉS, A PASO DE TORTUGA", "Obras de una parkway, 1939 (otro lugar) · FSA")
    add(w("1968", 287.2) - 0.6, mp("fp_sm", SM, [park_layer(0.0)] + built(0.2, 1.2, names=("west1", "east")) +
                                  [dict(type="label", at=(-84.05, 35.66), text="OESTE", t0=0.6, size=44, box=True, color=GREEN_),
                                   dict(type="label", at=(-83.2, 35.86), text="ESTE", t0=0.8, size=44, box=True, color=GREEN_)]),
        [Badge("HACIA 1968", 0.1, None), big("DOS PUNTAS QUE NO SE TOCAN", 0.3, 0.9, 62)], tex=GFX)
    add(w("Walland", 295.6) - 0.6, mp("fp_sm", [(0, -83.62, 35.70, 0.95), (1.6, -83.75, 35.70, 0.55)],
                                       [park_layer(0.0)] + built(-1.0, 0.2, names=("west1", "east")) +
                                       [dict(type="pin", at=WAL, t0=0.8, label="WALLAND", side="t", box=True, size=40),
                                        dict(type="route", ll=ll("west2"), t0=2.2, draw=2.4, color=YELLOW, width=6, dash=14, smooth=False),
                                        dict(type="pin", at=WV, t0=4.2, label="WEARS VALLEY", side="r", box=True, size=40),
                                        dict(type="label", at=(-83.73, 35.78), text="16 MILLAS MÁS · ≈ 26 KM", t0=3.6, size=40, box=True, color=YELLOW)]),
        [big("EL TRAMO SIGUIENTE: POR ENCIMA DE LAS MONTAÑAS", 2.4, 0.9, 54)], tex=GFX)
    Vt(w("1965", 307.4) - 1.2, N("road1", 1.0), "", extra=[Badge("1965", 0.1, None), big("LA GENTE TENÍA GANAS", 0.3, 0.86, 70, YELLOW), Caption(*NPSV, 0.3)])
    P(w("primer", 311.0) - 0.2, F(45970372541), "DE WALLAND A UN MIRADOR: LOOK ROCK", "Vista desde la Foothills Parkway", NPSF)
    add(w("septiembre", 315.6) - 0.8, cus(_card, lines=[("SE ESTRENÓ UN", 56, GREY_, 0.36, 0.0), ("3 DE SEPTIEMBRE", 120, YELLOW, 0.52, 0.2),
                                                         ("A LAS 8:00 DE LA MAÑANA", 70, WHITE, 0.68, 0.8)]), tex=GFX)
    Vt(w("fila", 318.8) - 0.2, C("traffic", 1, 1.0), "Y YA HABÍA UNA FILA DE AUTOS ESPERANDO", size=58)
    P(w("torre", 322.0) - 0.4, U("aijvv_wONZQ"), "UNA TORRE MIRADOR, TERMINADA EN 1967", "Torre mirador en las Smokies (otro lugar)", "Unsplash", extra=[Badge("1967", 0.1, None)])
    Vt(w("montañas", 327.0) - 0.4, N("aerial2", 7.0), "MONTAÑAS A UN LADO, EL VALLE AL OTRO", extra=[Caption(*NPSV, 0.3)])
    Vt(w("este", 331.0) - 0.4, N("aerial3", 6.0), "SI MIRABAS AL ESTE, SABÍAS QUE TENÍA QUE SEGUIR", size=54)
    Vt(w("lejos", 335.6) - 0.6, N("road1", 3.0), "PERO EN AUTO NO LLEGABAS LEJOS")
    P(w("barrera", 339.4) - 0.6, F(41271164984), "UNA BARRERA: CARRETERA CERRADA", "Carretera cerrada (otro lugar)", "Flickr · CC BY 2.0", col=RED_)
    Vt(w("espera", 342.0) - 0.4, C("fog", 3, 1.0), "AHÍ EMPEZÓ UNA ESPERA QUE NADIE SE IMAGINABA", size=56)
    Vt(w("camiones", 347.0) - 0.4, N("slide", 1.0), "AÑO TRAS AÑO, CAMIONES POR LA LADERA", extra=[Caption(*NPSV, 0.3)])
    P(w("siempre", 349.4) - 0.2, U("om3fAZyTuT8"), "", g="faded", extra=[BigText("«EL AÑO QUE VIENE»", "bebas", 130, YELLOW, (0.5, 0.45), 0.4, None, "pop", tracking=4)])
    P(w("niños", 352.2) - 0.4, U("f26_WPRgwMo"), "NIÑOS QUE CRECIERON OYENDO ESA FRASE", g="faded")
    P(w("casaron", 354.0) - 0.1, U("l2H_iyT9pTE"), "SE CASARON, TUVIERON HIJOS… Y LA SIGUIERON OYENDO", g="faded", size=54)
    P(w("comparaba", 360.6) - 2.2, U("jytQkqS94EE"), "«VA A TARDAR MÁS QUE LA PARKWAY»", g="faded", col=YELLOW)
    Vt(w("terminaban", 364.0) - 1.4, N("slope1", 0.0), "¿POR QUÉ NO LA TERMINABAN?")
    P(w("manda", 367.6) - 0.4, U("6xafY_AElLM"), "«WASHINGTON NO MANDA EL DINERO»", col=YELLOW)
    P(w("cuentagotas", 372.4) - 0.6, U("wTO6MWpMrJk"), "EL DINERO LLEGABA A CUENTAGOTAS")
    Vt(w("repartido", 374.3) - 0.2, N("crane564", 0.0), "REPARTIDO ENTRE MUCHAS OBRAS A LA VEZ")
    Vt(w("ochenta", 379.8) - 0.6, N("aerial1", 2.0), "", extra=[Badge("FINALES DE LOS 80", 0.1, None), big("CASI TODO EL TRAMO, HECHO", 0.3, 0.86, 70)])
    Vt(w("curvas", 382.9) - 0.1, N("slide", 5.0), "LAS CURVAS TRAZADAS, LOS RELLENOS EN SU SITIO", size=56, extra=[Caption(*NPSV, 0.3)])
    add(w("faltaba", 387.4) - 0.2, mp("fp_sm", [(0, -83.73, 35.72, 0.6), (2.2, -83.72, 35.716, 0.3)],
                                       [park_layer(0.0), dict(type="route", ll=ll("west2"), t0=-1.0, draw=0.2, color=GREEN_, width=7, smooth=False),
                                        dict(type="pin", at=ML, t0=0.8, label="FALTABA UN TROCITO", side="t", box=True, size=44)]),
        [big("MENOS DE 2 MILLAS · ≈ 3 KM", 0.8, 0.9, 64, YELLOW)], tex=GFX)
    Vt(w("empinada", 393.0) - 1.0, N("cut516", 4.0), "EN LA LADERA MÁS EMPINADA DE TODO EL RECORRIDO", size=54)
    Vt(w("bautizaron", 396.0) - 0.4, N("view480", 4.0), "", extra=[BigText("«EL ESLABÓN PERDIDO»", "bebas", 130, YELLOW, (0.5, 0.45), 0.2, None, "zoom", tracking=4)])
    add(w("casa", 398.6) - 0.4, cus(G19.house, t0=0.3), tex=GFX)
    Vt(w("quedó", 405.4) - 0.2, N("forest540", 4.0), "ASÍ SE QUEDÓ LA CARRETERA")
    P(w("lógico", 407.4) - 0.2, U("7aWvQdR36Y0"), "¿ESPERABA, COMO TODO, A QUE LLEGARA EL DINERO?", size=54)
    Vt(w("máquinas", 412.6) - 0.4, N("qa", 0.0), "PERO LAS MÁQUINAS SE PARARON POR OTRA RAZÓN", size=56, extra=[Caption(*NPSV, 0.3)])
    P(w("montaña", 415.4) - 0.4, U("fsj6Ly_lqOs"), "LA MONTAÑA EMPEZÓ A ECHAR LA OBRA ABAJO", col=YELLOW, extra=[Flash(0.1, 0.25)])

    # ============================== EL PROBLEMA (418.4 - 580.2)
    add(w("ladera", 419.4) - 0.8, *portada("EL PROBLEMA", N("slope1", 3.0), None, "EL ORO DE LOS TONTOS"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("tallarla", 422.8) - 0.6, N("cut516", 7.0), "HABÍA QUE TALLARLA EN LA ROCA")
    add(w("técnica", 424.6) - 0.4, cus(G19.slope, mode="cut", t0=0.3), [big("CORTAR POR UN LADO, RELLENAR POR OTRO", 0.0, 0.1, 58)], tex=GFX)
    P(w("problema", 437.0) - 0.6, F(36640507290), "EL PROBLEMA: DE QUÉ ESTABA HECHA ESA ROCA", "Roca de la carretera de Newfound Gap", "Flickr · CC BY 2.0")
    add(w("baterías", 440.4) - 1.0, cus(G19.recipe, t0=1.0), tex=GFX)
    P(w("pirita", 447.8) - 0.4, F(43248095764), "PIRITA", "Cristal de pirita", "Flickr · CC BY 2.0", col=GOLD, size=100, y=0.5)
    P(w("azufre", 450.0) - 0.6, F(9272833452), "HIERRO CON AZUFRE", "Pirita", "Flickr · CC BY 2.0")
    P(w("tontos", 453.4) - 1.8, U("u7ozHa2Ju2k"), "", extra=[BigText("«EL ORO DE LOS TONTOS»", "bebas", 120, GOLD, (0.5, 0.45), 0.4, None, "zoom", tracking=4)])
    add(w("millones", 455.4) - 0.4, cus(G19.slope, mode="seal", t0=0.0), tex=GFX)
    Vt(w("ingredientes", 459.6) - 0.6, C("rain", 0, 1.0), "SOLO LE FALTABAN DOS COSAS: AIRE Y LLUVIA", size=56)
    add(w("gratis", 463.2) - 0.4, Custom(lambda t, d: G19.recipe(t + 2.0, d + 2.0, t0=1.0)), [big("Y LA OBRA SE LOS DIO GRATIS", 0.2, 0.92, 54, YELLOW)], tex=GFX)
    Vt(w("herida", 465.6) - 0.6, N("cut528", 2.0), "CADA CORTE, UNA HERIDA QUE NO SE CERRABA", size=56)
    add(w("tormenta", 467.9) - 0.4, cus(G19.slope, mode="acid", t0=0.0), tex=GFX)
    P(w("truchas", 474.2) - 0.6, F(6302495471), "TRUCHAS NATIVAS", "Trucha de arroyo", "U.S. Fish and Wildlife Service · dominio público", col=YELLOW)
    P(w("colonos", 476.8) - 0.6, F(50086152273), "AQUÍ DESDE ANTES QUE LOS PRIMEROS COLONOS", "Trucha de arroyo (Salvelinus fontinalis)", "USFWS · dominio público", size=54)
    P(w("soportan", 480.0) - 1.0, U("L581hl6Gbok"), "EL AGUA ÁCIDA: LO QUE PEOR SOPORTAN", "Arroyo teñido por agua ácida (otro lugar)", "Unsplash", col=WHITE)
    Vt(w("presumir", 482.6) - 0.6, C("water", 0, 1.0), "UNA CARRETERA PARA PRESUMIR DE NATURALEZA", size=56)
    P(w("dañando", 486.0) - 0.8, F(53666704054), "…QUE DAÑABA LA NATURALEZA QUE TENÍA DEBAJO", "Escorrentía ácida (otro lugar)", "Flickr · CC BY 2.0", size=54)
    PL(w("sabía", 489.8) - 0.4, "571787c", "EL PARQUE YA SABÍA LO QUE PODÍA PASAR", "Carretera de Newfound Gap · HAER")
    P(w("Newfound", 494.4) - 0.6, F(52444138837), "1963: NEWFOUND GAP", "Carretera de Newfound Gap", "Flickr · CC BY 2.0", col=YELLOW, extra=[Badge("1963", 0.1, None)])
    P(w("pirita", 498.4) - 0.8, F(36660110120), "OTRA ROCA CARGADA DE PIRITA, AL AIRE", "Roca junto a Newfound Gap", "Flickr · CC BY 2.0", size=54)
    Vt(w("desapareció", 502.2) - 0.6, N("stream3", 0.0, "dark"), "EN EL ARROYO, LA VIDA CASI DESAPARECIÓ", size=56)
    P(w("salamandras", 504.0) - 0.4, F(42329451184), "MURIERON HASTA LAS SALAMANDRAS", "Salamandra de las Smokies", NPSF, col=WHITE)
    P(w("cientos", 507.6) - 0.4, F(8482740404), "", "Roca que suelta ácido (otro lugar)", "Flickr · CC BY 2.0",
      extra=[Darken(0.45), Counter(0, 100, "CIENTOS DE AÑOS", "SOLTANDO ÁCIDO", 0.1, 0.6, (0.5, 0.42), 110)])
    P(w("óxido", 513.6) - 1.4, F(37037126475), "PAREDES TEÑIDAS DE COLOR ÓXIDO", "Roca junto a la carretera de Newfound Gap", "Flickr · CC BY 2.0", col=YELLOW)
    P(w("deshacía", 518.0) - 0.4, U("wmOC13Bx5to"), "LA ROCA TAMBIÉN SE DESHACÍA")
    add(w("muros", 519.6) - 0.4, cus(G19.slope, mode="walls", t0=0.0), tex=GFX, post=postshake(2))
    Vt(w("reforzaron", 526.0) - 0.4, N("bridge588", 0.0), "REFORZARON, APUNTALARON, PROBARON OTRA VEZ", size=56)
    P(w("moviéndose", 530.2) - 0.6, U("13dudPW47eQ"), "Y LA MONTAÑA SIGUIÓ MOVIÉNDOSE", col=YELLOW)
    Vt(w("forma", 532.6) - 0.4, N("slide", 0.0), "NADIE ENCONTRABA LA FORMA DE QUE SE QUEDARA QUIETA", size=52)
    Vt(w("1989", 535.0) - 0.6, N("cut528", 6.0), "", extra=[Stamp("1989 · OBRA PARADA", 0.6, RED_, (0.5, 0.42), -6, 100)])
    q1(w("respuesta", 541.2) - 1.0, "LA PRIMERA PREGUNTA", base=N("cut516", 2.0, "dark"))
    add(w("clavado", 548.2) - 0.6, Custom(lambda t, d: G19.slope(t + 2.4, d + 2.4, mode="acid", t0=0.0)), [big("SOLTABA ÁCIDO Y SE LES VENÍA ENCIMA", 0.2, 0.9, 58, YELLOW)],
        tex=GFX)
    Vt(w("atrevió", 556.0) - 1.0, N("forest540", 2.0), "NADIE SE ATREVIÓ A SEGUIR CON LO DEMÁS", size=56)
    P(w("1994", 557.4) - 0.2, U("AFB6S2kibuk"), "", g="faded", extra=[Badge("1994", 0.1, None), Stamp("PLANIFICACIÓN CONGELADA", 0.3, (140, 190, 240), (0.5, 0.45), -5, 80)])
    add(w("botella", 566.6) - 1.4, mp("fp_sm", SM, [park_layer(0.0)] + built(-1.0, 0.2) + [gap(-1.0, 0.2),
                                                                                         dict(type="pin", at=ML, t0=0.2, label="EL CUELLO DE BOTELLA", side="t", box=True, size=40)]),
        tex=GFX)
    add(w("hablamos", 569.4) - 0.4, C("fog", 4, 2.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("ALGO QUE NO SE CAE NI SUELTA ÁCIDO", 0.2, 0.14, 58, YELLOW)],
        tex=DARK)
    add(w("debajo", 576.6) - 0.4, C("fog", 5, 2.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("EL BOTÓN ESTÁ JUSTO DEBAJO DEL VIDEO", 0.2, 0.14, 58)], tex=DARK)

    # ============================== LOS PUENTES (580.2 - 754.6)
    add(w("saber", 580.4) - 0.2, *portada("LOS PUENTES", N("under600", 1.0), "1997 · 2017"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("tocarla", 584.6) - 1.2, N("aerial5", 3.0), "CRUZAR LA MONTAÑA SIN VOLVER A TOCARLA", size=58)
    Vt(w("nueve", 586.0) - 0.2, N("cut528", 0.0), "", extra=[Darken(0.45), Counter(0, 9, "{:.0f} BARRANCOS", "POR SALVAR", 0.1, 0.8, (0.5, 0.44), 140)])
    add(w("pregunta", 589.2) - 0.4, C("fog", 1, 1.0, "dark"), [Darken(0.55)] + question("¿Volvían a abrir la montaña… o pasaban por encima?", ("abrir", "encima?"),
                                                                                          size=78), tr="glitch", td=0.2, tex=DARK)
    Vt(w("encima", 596.0) - 0.4, N("bridge588", 4.0), "ELIGIERON PASAR POR ENCIMA", col=YELLOW, size=72)
    Vt(w("90", 597.8) - 0.4, N("snowbr", 0.5, "cold"), "", extra=[Badge("FINALES DE LOS 90", 0.1, None), big("LA OBRA VOLVIÓ", 0.3, 0.86, 72), Caption(*NPSV, 0.3)])
    add(w("cadena", 600.4) - 0.2, cus(G19.slope, mode="bridges", t0=0.0), [big("UNA CADENA DE PUENTES SOBRE PILARES", 0.0, 0.1, 58, YELLOW)], tex=GFX)
    P(w("primeros", 616.6) - 0.6, F(8092357791), "NO ERAN LOS PRIMEROS", "Viaducto de Linn Cove, Blue Ridge Parkway", "Flickr · CC BY 2.0")
    PL(w("1987", 621.6) - 1.0, "46787", "LA BLUE RIDGE PARKWAY SE TERMINÓ EN 1987", "Viaducto de Linn Cove · " + HS, extra=[Badge("1987", 0.1, None)])
    PL(w("viaducto", 625.8) - 0.4, "43377", "UN VIADUCTO QUE RODEA GRANDFATHER MOUNTAIN", "Viaducto de Linn Cove · " + HS)
    P(w("tocarla", 628.6) - 0.6, F(46626483545), "CASI SIN TOCARLA", "Bajo el viaducto de Linn Cove", "Flickr · CC BY 2.0", col=YELLOW)
    P(w("perdió", 631.0) - 0.6, F(15377978040), "LA CARRETERA QUE TENNESSEE PERDIÓ LE ENSEÑABA A TERMINAR LA SUYA", "Viaducto de Linn Cove", "Flickr · CC BY 2.0", size=50)
    Vt(w("ritmo", 636.4) - 0.4, N("snowbr2", 2.0, "cold"), "LA IDEA, BUENA. EL RITMO, NO TANTO")
    Vt(w("partes", 639.0) - 0.6, N("cast1", 0.0), "POR PARTES, SEGÚN LLEGABA EL DINERO", extra=[Caption(*NPSV, 0.3)])
    Vt(w("planos", 642.6) - 0.6, C("office", 2, 1.0), "MÁS PLANOS QUE CONCRETO", col=YELLOW, size=72)
    Vt(w("8", 645.8) - 0.4, N("bridge588", 4.5), "", extra=[Badge("PUENTE 8", 0.1, None), big("CORTO, EN CUESTA Y CON DOBLE CURVA", 0.3, 0.86, 58)])
    Vt(w("primer", 651.6) - 0.4, N("snowwork", 5.0, "cold"), "TERMINADO MUCHO ANTES DEL PRIMER AUTO", size=58)
    PL(w("vendieron", 655.8) - 0.6, "153669p", "ALGUNOS DE LOS QUE VENDIERON YA NO VIVÍAN PARA VERLA", "Cabaña en Townsend, condado de Blount · HABS", size=48)
    P(w("estímulo", 661.0) - 0.8, U("4hlTbLU70Cc"), "EL EMPUJÓN: EL ESTÍMULO DEL CONGRESO", extra=[Badge("2009", 0.1, None)])
    P(w("25", 666.0) - 0.2, U("XG88BYDSDZA"), "", extra=[Darken(0.45), Counter(0, 25, "≈ {:.0f} MILLONES", "PARA ESA LADERA", 0.1, 1.0, (0.5, 0.44), 140)])
    Vt(w("difícil", 671.4) - 0.6, N("gantry", 0.0), "EL PUENTE MÁS DIFÍCIL DE TODOS", extra=[Caption(*NPSV, 0.3)])
    Vt(w("2", 673.3) - 0.2, N("seg3", 0.0), "", extra=[BigText("PUENTE 2", "bebas", 160, YELLOW, (0.5, 0.42), 0.1, None, "zoom", tracking=6)])
    add(w("800", 674.6) - 0.1, cus(G19.s_curve, t0=0.2), tex=GFX)
    Vt(w("92", 681.0) - 0.2, N("seg4", 0.0), "", extra=[Darken(0.45), Counter(0, 92, "{:.0f} PIEZAS", "DE CONCRETO", 0.1, 1.0, (0.5, 0.44), 140)])
    Vt(w("elefantes", 684.0) - 0.6, N("seg2", 0.0), "CADA UNA, DEL PESO DE VARIOS ELEFANTES", size=58)
    Vt(w("igual", 686.6) - 0.6, N("seg5", 0.0), "NINGUNA IGUAL A OTRA", col=YELLOW, size=72)
    Vt(w("curioso", 688.4) - 0.3, N("seg1", 0.0), "LO MÁS CURIOSO: CÓMO LO MONTARON")
    add(w("provisional", 691.4) - 1.2, cus(G19.cantilever, t0=0.2), tex=GFX)
    Vt(w("paras", 705.0) - 0.4, N("under600", 5.0), "DEBAJO, UN BOSQUE QUE POCA GENTE HA PISADO", size=56)
    P(w("color", 710.0) - 0.6, F(45970374851), "TIÑERON EL CONCRETO PARA CONFUNDIRSE CON LA MONTAÑA", "Puente de la Foothills Parkway", NPSF, size=50)
    Vt(w("75", 715.0) - 0.4, N("aerial4", 5.0), "", extra=[Darken(0.45), Counter(0, 100, "75 – {:.0f} AÑOS", "CALCULADO PARA DURAR", 0.1, 1.0, (0.5, 0.44), 130)])
    Vt(w("vacío", 720.6) - 0.6, N("snowwork", 5.5, "cold"), "LO QUE NADIE CALCULÓ: CUÁNTO IBA A ESTAR VACÍO", size=54)
    Vt(w("hablé", 723.0) - 0.4, N("seg6", 0.0), "ESE ES EL PUENTE DEL PRINCIPIO")
    Vt(w("cinta", 725.6) - 0.6, N("bridge588", 0.3), "LE CORTARON LA CINTA", extra=[Badge("24 DE JUNIO DE 2013", 0.1, None)])
    Vt(w("quieto", 730.0) - 0.4, N("snowbr2", 4.0, "cold"), "", extra=[Darken(0.45), Counter(0, 5, "+ {:.0f} AÑOS", "SIN QUE PASARA UN SOLO AUTO", 0.1, 1.0, (0.5, 0.44), 130)])
    Vt(w("premios", 735.6) - 0.4, N("snowbr", 2.0, "cold"), "", extra=[Stamp("PREMIOS DE INGENIERÍA", 0.0, YELLOW, (0.5, 0.36), -4, 80),
                                                                       Stamp("A NINGUNA PARTE", 0.9, RED_, (0.5, 0.6), 4, 90)])
    Vt(w("equipos", 740.0) - 0.2, N("crane564", 0.0), "OTROS EQUIPOS LEVANTABAN EL RESTO", extra=[Caption(*NPSV, 0.3)])
    Vt(w("siete", 742.6) - 0.2, N("crew576", 3.0), "", extra=[Darken(0.45), Counter(0, 250, "+ {:.0f} TRABAJADORES", "7 AÑOS DE OBRA", 0.1, 1.0, (0.5, 0.42), 120)])
    Vt(w("2017", 746.6) - 0.2, N("aerial1", 4.0), "", extra=[Badge("2017", 0.1, None), big("POR FIN, DE PUNTA A PUNTA…", 0.3, 0.86, 70)])
    Vt(w("asfalto", 752.6) - 0.6, N("cut516", 6.0), "…CUANDO ALGUIEN PAGARA EL ASFALTO", col=YELLOW)

    # ============================== LA APERTURA (754.6 - 880.4)
    add(w("asfalto", 755.4) - 0.6, *portada("LA APERTURA", V("np_pave2", None, 4.6, "doc", 1.15, 1.2, cy=0.64), "2018"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("30", 758.4) - 0.6, N("pave3", 3.4), "", extra=[Darken(0.45), Counter(0, 30, "+ {:.0f} MILLONES", "TENNESSEE Y WASHINGTON, A MEDIAS", 0.1, 1.0, (0.5, 0.42), 120)])
    P(w("otoño", 761.4) - 0.6, F(45921017442), "OTOÑO DE 2018: LISTA", "Foothills Parkway, noviembre de 2018", NPSF, col=YELLOW)
    P(w("noviembre", 764.6) - 0.4, F(45235252734), "ANTES QUE LOS AUTOS…", "Día de la comunidad, 8 de noviembre de 2018", NPSF, extra=[Badge("8 DE NOVIEMBRE", 0.1, None)])
    P(w("pie", 769.6) - 0.3, F(31020536147), "LA ABRIÓ A PIE", "Día de la comunidad, 2018", NPSF, col=YELLOW, size=90, y=0.5)
    P(w("caminar", 771.6) - 0.3, F(45959614431), "EL ASFALTO NUEVO Y LOS PUENTES", "Día de la comunidad, 2018", NPSF)
    P(w("balcón", 775.6) - 0.6, F(31031375477), "UN BALCÓN QUE HASTA ESE DÍA NO EXISTÍA", "Foothills Parkway, 2018", NPSF)
    P(w("niño", 780.4) - 0.6, F(45047426115), "GENTE QUE VIO EMPEZAR LA OBRA DE NIÑO", "Fotos de la obra, día de la comunidad", NPSF, size=56)
    P(w("nietos", 782.2) - 0.2, F(45235244134), "…Y LA VEÍA TERMINAR CON SUS NIETOS", "Día de la comunidad, 2018", NPSF, col=YELLOW)
    P(w("ceremonia", 785.0) - 0.4, F(45921044762), "", "Ceremonia de inauguración, 9 de noviembre de 2018", NPSF,
      extra=[big("LA CEREMONIA OFICIAL", 0.1, 0.86, 64)])
    Vt(w("Cash", 788.4) - 0.8, C("fog", 4, 1.0, "dark"), "",
      extra=[Darken(0.5), big("EL SUPERINTENDENTE DEL PARQUE", 0.1, 0.34, 52, WHITE), big("CASSIUS CASH", 0.3, 0.48, 120, YELLOW, "pop")])
    P(w("sinceros", 792.0) - 0.4, F(31031271217), "", "Ceremonia de inauguración, 2018", NPSF,
      extra=[Darken(0.5), rich("«SEAN SINCEROS: ¿CUÁNTOS DE USTEDES PENSABAN QUE NO ÍBAMOS A LOGRARLO?»", ("lograrlo?»",), 0.1, step=0.06, y=0.48, size=62, maxw=0.82)])
    P(w("tráfico", 798.4) - 0.4, F(44153861100), "10 DE NOVIEMBRE DE 2018: ABIERTA AL TRÁFICO", "Corte de cinta, 2018", NPSF, col=YELLOW, size=54)
    add(w("84", 802.2) - 0.6, cus(_card, lines=[("10 DE NOVIEMBRE DE 1934", 80, GREY_, 0.36, 0.0), ("10 DE NOVIEMBRE DE 2018", 100, YELLOW, 0.52, 0.6),
                                                 ("84 AÑOS JUSTOS", 70, WHITE, 0.7, 1.4)]), tex=GFX)
    add(w("16", 806.0) - 0.2, cus(G19.timeline, t0=-1.0, mark="2018"), [big("16 MILLAS · 52 AÑOS", 0.3, 0.9, 70, YELLOW)], tex=GFX)
    P(w("178", 810.0) - 0.4, U("wt8LQV7kpgg"), "", extra=[Darken(0.45), Counter(0, 178, "≈ {:.0f} MILLONES", "≈ 11 MILLONES POR MILLA", 0.1, 1.2, (0.5, 0.44), 130)])
    add(w("luna", 815.4) - 0.8, cus(G19.moon_phone, t0=0.2), tex=GFX)
    add(w("Roosevelt", 822.8) - 0.4, cus(G19.presidents, t0=0.3), tex=GFX)
    Vt(w("sube", 830.2) - 0.4, N("road1", 2.0), "AHORA SUBE TÚ", col=YELLOW, size=80, tr="whip_l")
    Vt(w("trepa", 832.4) - 0.4, C("drive", 0, 2.0), "LA CARRETERA TREPA POR LA CRESTA")
    P(w("puente", 834.6) - 0.6, F(45245827704), "Y DE PRONTO, EL PUENTE 2", "Foothills Parkway", NPSF, col=YELLOW)
    Vt(w("Smokies", 839.6) - 0.6, C("fog", 3, 1.0), "A UN LADO, LAS SMOKIES AZULES")
    P(w("valles", 842.0) - 0.4, F(31031374397), "AL OTRO, LOS VALLES DE TENNESSEE", "Vista desde la Foothills Parkway", NPSF)
    Vt(w("debajo", 843.4) - 0.4, N("under600", 3.0), "Y DEBAJO, LA LADERA QUE CASI ENTIERRA LA OBRA", size=54)
    P(w("enorme", 848.6) - 0.6, F(45959616801), "LA RESPUESTA FUE ENORME", "Foothills Parkway, noviembre de 2018", NPSF)
    P(w("200", 851.6) - 0.6, F(45921021582), "", "Mirador de la Foothills Parkway", NPSF,
      extra=[Darken(0.45), Counter(0, 200000, "≈ {:,.0f}", "VISITANTES EN DOS MESES", 0.1, 1.2, (0.5, 0.42), 120)])
    Vt(w("récord", 855.0) - 0.4, C("traffic", 0, 6.0), "", extra=[Darken(0.45), Counter(0, 11400000, "{:,.0f}", "VISITANTES: RÉCORD DEL PARQUE EN 2018", 0.1, 1.2, (0.5, 0.42), 120)])
    P(w("subida", 860.0) - 0.6, F(45245824344), "PARTE DE LA SUBIDA, GRACIAS A LA CARRETERA", "Foothills Parkway al atardecer", NPSF, size=54)
    P(w("revancha", 865.6) - 1.6, F(51575418842), "TODA UNA REVANCHA", "Foothills Parkway", "Flickr · CC0", col=YELLOW, size=90, y=0.5)
    Vt(w("feliz", 867.4) - 0.4, C("fog", 6, 1.0), "", extra=[big("¿EL FINAL FELIZ?", 0.0, 0.42, 100, WHITE), Stamp("NO LO ERA", 0.8, RED_, (0.5, 0.62), -6, 90)])
    Vt(w("bosque", 870.6) - 0.6, C("fall", 4, 1.0), "EL CENTRO SEGUÍA SIENDO BOSQUE", col=GREEN_)
    Vt(w("frenando", 873.2) - 1.0, N("forest540", 1.0, "dark"), "ALGO, O ALGUIEN, LO FRENABA", size=64, tex=DARK)
    P(w("romperse", 878.6) - 1.2, U("13dudPW47eQ"), "Y LA PUNTA VIEJA EMPEZABA A ROMPERSE", col=YELLOW)

    # ============================== EL CIERRE DE 2022 (880.4 - 980.2)
    add(w("punta", 880.8) - 0.4, *portada("EL CIERRE", N("pave3", 3.0), "2022"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("heladas", 885.6) - 0.8, C("rain", 1, 1.0), "DÉCADAS DE LLUVIA, HELADAS Y TRÁFICO", size=58)
    Vt(w("abierta", 888.6) - 0.6, C("drive", 2, 1.0), "Y DESDE 2018, MUCHOS MÁS AUTOS", size=60)
    Vt(w("desgaste", 895.0) - 0.8, N("park_road", 0.0), "MÁS USO, MÁS DESGASTE")
    add(w("febrero", 896.8) - 0.4, cus(G19.checklist, t0=0.6, title="FEBRERO DE 2022: A ARREGLARLA"), tex=GFX)
    P(w("31", 905.0) - 0.4, U("XU93D-JThyE"), "", extra=[Darken(0.45), Counter(0, 31, "{:.0f} MILLONES", "DE UNA LEY FEDERAL", 0.1, 1.0, (0.5, 0.44), 130)])
    P(w("aplazando", 911.0) - 2.4, U("6mxkt0llgQQ"), "REPARACIONES QUE LOS PARQUES LLEVABAN AÑOS APLAZANDO", size=50)
    P(w("cerrarla", 915.4) - 0.4, U("YzBXAWOtp-w"), "", extra=[Stamp("CERRADA", 0.1, RED_, (0.5, 0.4), -6, 140), big("PRIMAVERA Y VERANO DE 2022", 0.3, 0.86, 62)])
    P(w("mitades", 919.2) - 0.2, U("RPyNGmULSdM"), "POR MITADES… Y CORTES DE CARRIL HASTA 2023", size=56)
    add(w("cinta", 923.6) - 0.6, Split([kb(F(44153861100), "in", "doc"), kb(U("UP-OPmjzeP0"), "in", "doc")], labels=("2018: UNA CINTA PARA ABRIR", "2022: BARRERAS PARA CERRAR")),
        tex=CLEAN)
    P(w("Walland", 929.6) - 0.2, U("vnKQAtJWt3A"), "SI VIVÍAS EN WALLAND…")
    Vt(w("vuelta", 934.0) - 0.4, C("traffic", 0, 4.0), "…OTRA VEZ A DAR LA VUELTA POR EL VALLE", size=58)
    add(w("Spur", 940.4) - 0.6, mp("fp_sm", [(0, -83.55, 35.74, 0.5)], [park_layer(0.0), dict(type="route", ll=ll("spur"), t0=-1.0, draw=0.2, color=YELLOW, width=8, smooth=False),
                                                                       dict(type="pin", at=GAT, t0=0.2, label="GATLINBURG", side="r", box=True, size=40)]),
        [Badge("2026", 0.1, None), big("OBRAS DE SEGURIDAD EN EL SPUR", 0.3, 0.9, 60)], tex=GFX)
    Vt(w("verano", 945.0) - 0.6, C("traffic", 1, 2.0), "", extra=[Darken(0.45), Counter(0, 40000, "≈ {:,.0f}", "VEHÍCULOS AL DÍA EN VERANO", 0.1, 1.2, (0.5, 0.42), 120)])
    P(w("fases", 949.4) - 0.4, U("wTO6MWpMrJk"), "«LAS SIGUIENTES FASES, SEGÚN HAYA DINERO»", col=YELLOW, size=56)
    Vt(w("paradoja", 952.0) - 0.2, C("fog", 7, 1.0), "FÍJATE EN LA PARADOJA", size=72)
    add(w("arreglos", 956.6) - 1.0, Split([N("pave3", 1.0), kb(U("UP-OPmjzeP0"), "in", "doc")], labels=("SIN TERMINAR", "YA PIDE ARREGLOS")), tex=CLEAN)
    P(w("pedazo", 959.0) - 0.4, U("Vs6ip7fsId8"), "CADA PEDAZO PIDE DINERO DESDE EL PRIMER DÍA", size=56)
    Vt(w("seguir", 963.4) - 1.0, N("fall_forest", 3.0), "", extra=[Darken(0.3), big("¿PARA QUÉ SEGUIR?", 0.0, 0.48, 110, YELLOW, "pop")])
    Vt(w("ecologistas", 966.8) - 1.2, C("water", 4, 1.0), "VECINOS Y GRUPOS ECOLOGISTAS", size=62)
    P(w("bosque", 968.8) - 0.6, U("RJdt6wGw4wk"), "QUE EL BOSQUE DEL CENTRO SE QUEDE COMO ESTÁ", col=GREEN_, size=56)
    Vt(w("existe", 972.0) - 0.4, N("aerial5", 6.0), "TODO ESO, CON LA CARRETERA QUE YA EXISTE", size=56)
    P(w("piedra", 976.4) - 1.6, U("xHQpgQljG7s"), "EN EL CENTRO, NADIE HA MOVIDO NI UNA PIEDRA", col=YELLOW, size=56)
    PL(w("vigente", 978.6) - 0.6, "47244", "", "Roosevelt firma leyes, 1936 (otra ocasión) · Harris & Ewing", extra=[Stamp("LA LEY SIGUE VIGENTE", 0.1, YELLOW, (0.5, 0.42), -5, 90)])

    # ============================== EL CENTRO (980.2 - TOTAL)
    add(w("cerca", 980.6) - 0.4, *portada("EL CENTRO", N("fall_view", 1.0), None, "33 MILLAS DE BOSQUE"), tr="flash", td=0.2, tex=CLEAN)
    add(w("9", 982.6) - 0.4, mp("fp_sm", [(0, -83.58, 35.74, 0.5)],
                                [park_layer(0.0)] + built(-1.0, 0.2, names=("west2", "spur")) +
                                [dict(type="route", path=[WV, (-83.60, 35.737), (-83.56, 35.748), (-83.524, 35.758)], t0=0.6, draw=1.6, color=YELLOW, width=7, dash=16),
                                 dict(type="pin", at=WV, t0=0.2, label="WEARS VALLEY", side="b", box=True, size=36),
                                 dict(type="label", at=(-83.585, 35.765), text="9 MILLAS · ≈ 14 KM", t0=1.6, size=44, box=True, color=YELLOW)]),
        [big("DE WEARS VALLEY AL SPUR", 0.2, 0.1, 60)], tex=GFX)
    P(w("turismo", 990.0) - 0.4, U("Yx-q3Tm85OY"), "OTRA VÍA, LEJOS DEL TRÁFICO DE PIGEON FORGE", size=54)
    P(w("1994", 995.6) - 0.6, U("mU_xG4wNkKw"), "UN PRIMER BORRADOR DE ESTUDIO AMBIENTAL", g="faded", extra=[Badge("1994", 0.1, None)])
    Vt(w("cajón", 1001.6) - 1.0, C("office", 0, 1.0), "Y EL EXPEDIENTE, A UN CAJÓN", size=64)
    Vt(w("salió", 1008.0) - 0.4, C("office", 1, 1.0), "CON LA CARRETERA DE 2018 ABIERTA, SALIÓ DEL CAJÓN", size=52)
    Vt(w("julio", 1010.0) - 0.2, C("water", 5, 0.5), "", extra=[Badge("JULIO DE 2024", 0.1, None), big("LA EVALUACIÓN AMBIENTAL DE LAS 9 MILLAS", 0.3, 0.86, 56)])
    Vt(w("opinara", 1016.6) - 0.6, C("office", 2, 3.0), "UN MES PARA QUE LA GENTE OPINARA", size=60)
    Vt(w("máquinas", 1020.6) - 0.4, N("qa", 3.0), "PARECÍA QUE IBAN A ENTRAR LAS MÁQUINAS", size=58)
    add(w("alegró", 1023.6) - 1.0, cus(G19.two_sides, t0=0.3), tex=GFX)
    q2(w("gran", 1034.2) - 0.4, "LA GRAN PREGUNTA")
    Vt(w("frena", 1040.8) - 0.6, N("seg3", 0.5), "EL PRIMERO QUE FRENA ES EL QUE TIENE QUE CONSTRUIRLA", size=50)
    P(w("servicio", 1044.0) - 0.4, F(45245872524), "EL SERVICIO DE PARQUES", "Cartel de la Foothills Parkway", NPSF, col=YELLOW, size=80, m="punch")
    P(w("diciembre", 1045.6) - 0.2, U("AFB6S2kibuk"), "MÁS ESTUDIOS · REPETIR EL PROCESO", g="faded", extra=[Badge("DICIEMBRE DE 2024", 0.1, None)])
    Vt(w("calendario", 1052.0) - 0.4, C("office", 1, 2.0), "", extra=[Stamp("SIN CALENDARIO", 0.0, RED_, (0.5, 0.45), -6, 110)])
    P(w("Congreso", 1053.8) - 0.4, U("_8AxypZI0d4"), "DETRÁS, EL CONGRESO: EL QUE PONE EL DINERO", size=56)
    add(w("doble", 1057.6) - 0.6, cus(G19.bars, t0=0.4, items=(("TRAMO DE 2018 · 16 MILLAS", 178, GREEN_), ("EL CENTRO · ≈ 33 MILLAS", 360, YELLOW))),
        [big("COMO POCO: ≈ 360 MILLONES", 1.8, 0.88, 64, YELLOW)], tex=GFX)
    add(w("barato", 1065.4) - 0.6, cus(G19.bars, t0=0.4, items=(("A ESE PRECIO", 360, YELLOW), ("LAMAR ALEXANDER, 2016", 1000, RED_)), maxv=1000,
                                       note="ENTRE 500 Y 1.000 MILLONES"), tex=GFX)
    Vt(w("parque", 1073.0) - 0.6, C("fall", 3, 1.0), "", extra=[Darken(0.45), Counter(0, 20, "≈ {:.0f} MILLONES AL AÑO", "LO QUE GASTA EL PARQUE ENTERO", 0.1, 1.0, (0.5, 0.42), 110)])
    P(w("cuenta", 1076.8) - 0.4, U("Vs6ip7fsId8"), "", extra=[Darken(0.45), Counter(0, 18, "≈ {:.0f} AÑOS", "DE PARQUE SIN GASTAR UN DÓLAR EN NADA MÁS", 0.1, 1.2, (0.5, 0.44), 140)])
    Vt(w("vecinos", 1082.4) - 1.0, N("fall_meadow", 3.0), "AL CENTRO NO LO FRENAN LOS VECINOS", size=60)
    add(w("gobierno", 1084.6) - 0.6, cus(G19.brakes_card, t0=0.4), tex=GFX)
    add(w("faltan", 1097.0) - 0.4, C("fog", 0, 3.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("A LA PARKWAY LE FALTAN CIENTOS DE MILLONES", 0.2, 0.14, 54)], tex=DARK)
    add(w("clic", 1101.0) - 0.4, C("fog", 1, 3.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("A TI, UN CLIC. SIN ESTUDIO DE IMPACTO AMBIENTAL", 0.2, 0.14, 50, YELLOW)],
        tex=DARK)
    P(w("irónico", 1104.4) - 0.3, F(43248095764), "SE PARECE A LA ROCA QUE LA PARÓ", "Cristal de pirita", "Flickr · CC BY 2.0", size=58)
    add(w("brilla", 1109.2) - 0.4, mp("fp_sm", SM, [park_layer(0.0)] + built(-1.0, 0.2, color=GOLD) + [gap(-1.0, 0.2, GOLD)]),
        [big("EN EL MAPA, BRILLA", 0.1, 0.1, 70, GOLD)], tex=GFX)
    P(w("carísima", 1111.8) - 0.6, U("wmOC13Bx5to"), "SALE CARÍSIMA… O SE VIENE ABAJO", col=YELLOW)
    P(w("tontos", 1113.6) - 0.3, U("u7ozHa2Ju2k"), "", extra=[BigText("ORO DE LOS TONTOS", "bebas", 130, GOLD, (0.5, 0.45), 0.1, None, "zoom", tracking=4)])
    PL(w("familia", 1118.8) - 2.0, "8c10827", "TIERRA QUE SE COMPRÓ… O SE LE QUITÓ A UNA FAMILIA", "Granja cerca de las Smokies, 1939 · FSA", size=48)
    Vt(w("70", 1120.6) - 0.4, N("fall_forest", 4.0), "", extra=[Darken(0.45), Counter(0, 70, "{:.0f} AÑOS", "PARA CRECER", 0.1, 1.2, (0.5, 0.44), 150)])
    add(w("harías", 1123.0) - 0.3, C("fog", 2, 2.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿TÚ QUÉ HARÍAS?",
                                                                                         line2="¿CIENTOS DE MILLONES PARA TERMINARLA… O DEJARLA COMO BOSQUE?",
                                                                                         cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)
    # ------------------------------------------------------------ video inserts that split long diagrams and speed up the opening
    Vt(w("otro", 13.0) - 0.1, N("road1", 4.0), "ASFALTO A UN LADO, ASFALTO AL OTRO", size=58)
    Vt(w("33", 61.4) - 0.4, C("fall", 0, 3.0), "", extra=[Darken(0.45), Counter(0, 33, "≈ {:.0f} MILLAS", "≈ 53 KM DE HUECO", 0.1, 0.8, (0.5, 0.44), 130)])
    Vt(w("asfalto", 74.0) - 0.4, N("pave3", 3.2), "PAGADO PARA PONER ASFALTO", col=YELLOW)
    Vt(w("quedan", 88.3) - 0.3, N("road1", 6.0), "AQUÍ SE QUEDAN SIN CARRETERA", size=60)
    Vt(w("valle", 92.4) - 0.4, N("aerial2", 8.0), "…AL VALLE", size=72)
    Vt(w("construía", 226.6) - 0.6, N("work468", 0.0), "WASHINGTON: CONSTRUIRLA Y MANTENERLA", size=58)
    Vt(w("extremo", 291.2) - 0.6, N("aerial3", 4.0), "UNA EN CADA EXTREMO DEL PARQUE", size=58)
    Vt(w("encima", 302.0) - 0.2, N("aerial4", 6.0), "POR ENCIMA DE LAS MONTAÑAS", size=64)
    Vt(w("escalón", 429.4) - 0.6, N("cut528", 3.0), "UN ESCALÓN EN EL COSTADO DE LA MONTAÑA", size=56)
    add(w("rellenos", 434.4) - 0.6, Custom(lambda t, d: G19.slope(t + 2.4, d + 2.4, mode="cut", t0=0.3)), [big("Y CON ESA ROCA, RELLENOS", 0.0, 0.1, 58)], tex=GFX)
    Vt(w("receta", 445.0) - 0.6, N("slope1", 3.0), "LA MONTAÑA GUARDABA LA RECETA", size=58)
    Vt(w("cerrar", 562.4) - 0.4, N("snowbr2", 3.0, "cold"), "HASTA CERRAR EL ESLABÓN PERDIDO", size=58)
    Vt(w("agua", 607.4) - 0.3, C("water", 1, 1.0), "POR DEBAJO SEGUIRÍAN PASANDO EL AGUA… Y LOS ANIMALES", size=52)
    Vt(w("pirita", 611.0) - 0.6, N("under600", 2.0), "LA PIRITA, ENTERRADA Y TRANQUILA", col=GOLD, size=62)
    Vt(w("caminaba", 697.2) - 0.8, N("gantry", 3.0), "UNA MÁQUINA QUE CAMINABA SOBRE EL PROPIO PUENTE", size=52)
    add(w("lado", 701.2) - 0.4, Custom(lambda t, d: G19.cantilever(t + 6.0, d + 6.0, t0=0.2)), tex=GFX)
    Vt(w("barandas", 902.2) - 0.2, N("cast2", 1.0), "ASFALTO NUEVO, BARANDAS, PUENTES Y DESAGÜES", size=52)
    Vt(w("otros", 1029.8) - 0.2, C("fall", 4, 2.0), "OTROS: QUE EL BOSQUE DE DETRÁS DE CASA SIGA SIENDO BOSQUE", col=GREEN_, size=50)
    Vt(w("dos", 1091.9) - 0.4, N("forest540", 6.0, "dark"), "", extra=[BigText("«EL AÑO QUE VIENE»", "bebas", 130, YELLOW, (0.5, 0.45), 0.3, None, "zoom", tracking=4)],
       tex=DARK)
    return _declutter(S)

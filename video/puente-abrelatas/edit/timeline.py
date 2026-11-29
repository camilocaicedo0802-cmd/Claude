"""The edit: every shot of the Puente abrelatas video (Gregson Street, Durham), synced to the voice-over (times in seconds)."""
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
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1109.29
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


def V(vid, fallback=None, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0, m="in"):
    """vid = 'mk_1606' (Mixkit) or 'fp_6357298' (Freepik) or a bare Mixkit id. Falls back to a still or a dark card."""
    name = vid if isinstance(vid, str) and vid[:3] in ("mk_", "fp_") else f"mk_{vid}"
    f = name + ".mp4"
    if os.path.exists(os.path.join(VIDDIR, f)):
        USED_VID.add(name)
        return Clip(f, start, speed, g, z0, z1)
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










# ------------------------------------------------------------------ Puente abrelatas specifics
F = lambda i: f"f_{i}.jpg"
RED_ = (232, 64, 56)
BLUE_ = (110, 170, 220)
GREEN_ = (90, 210, 120)
GOLD = (236, 190, 70)
NIGHT = dict(grain=8, vignette=1.1)
CAP_LOC = "Library of Congress"
BR = G17.BRIDGE_LL
DK = G17.DUKE_LL
NCRR = [(-78.6382, 35.7796), (-78.7811, 35.7915), (-78.9064, 35.9967), (-79.0558, 36.0726), (-79.4378, 36.0957), (-79.7920, 36.0726),
        (-80.0053, 35.9557), (-80.2534, 35.8240), (-80.4742, 35.6710), (-80.6217, 35.4874), (-80.8431, 35.2271)]

# clip pools: the first clip of a pool that exists on disk is used (Mixkit only with the free licence, Freepik free, no AI)
POOL = {
    "truck": ["mk_52447", "mk_52018", "mk_44621", "mk_100226", "mk_52022", "fp_6357298", "mk_2741", "mk_44284", "mk_52013", "mk_1919", "mk_100338", "mk_100340", "mk_26005", "mk_41389", "mk_52450", "mk_506", "mk_23011"],
    "box": ["mk_23011", "mk_31346", "mk_31267", "mk_23852", "mk_23174", "mk_52013", "fp_6357298"],
    "cab": ["mk_41560", "mk_41559", "fp_6357328", "mk_41584", "mk_49681", "mk_17228", "mk_41582", "mk_13976", "mk_2722"],
    "pov": ["mk_1920", "mk_42364", "mk_52454", "mk_42368", "mk_42367", "mk_41558", "fp_6357328"],
    "moving": ["mk_42119", "mk_42125", "mk_3110", "mk_15182", "mk_15149", "mk_2302", "mk_42127", "mk_15886", "mk_2293"],
    "city": ["mk_4", "mk_2032", "mk_4000", "mk_4243", "mk_58", "mk_3428", "mk_13", "mk_1615", "fp_5225", "fp_28254", "mk_56", "mk_1755", "mk_59", "mk_60", "mk_57", "mk_4343", "mk_2486", "mk_4272"],
    "night": ["mk_4338", "mk_41161", "mk_2013", "mk_1652", "fp_5225"],
    "light": ["mk_127", "mk_4272", "mk_39825", "fp_28254"],
    "jam": ["mk_3304", "fp_5225", "mk_4343"],
    "train": ["mk_4462", "mk_40659", "mk_3024", "mk_3473", "mk_40791", "mk_4461", "mk_28181", "mk_6778", "mk_27768", "mk_1600", "mk_1606"],
    "freight": ["mk_4462", "mk_40789", "mk_52447", "mk_4461", "mk_48912", "mk_48871", "mk_49204", "mk_47939", "mk_49205", "mk_47940"],
    "rail": ["mk_1594", "mk_40789", "mk_40791", "mk_25132", "mk_49205", "mk_40668", "mk_47940", "mk_6778"],
    "gravel": ["mk_4068", "mk_49207", "mk_4069", "mk_49192"],
    "works": ["mk_1459", "mk_1436", "mk_1457", "mk_4125", "mk_2088", "mk_4010", "mk_14729", "mk_1439", "mk_49192", "mk_23170", "mk_4069"],
    "cam": ["mk_2378", "mk_34408", "fp_3310263", "fp_3310292", "fp_59225", "mk_48922", "mk_2374", "mk_48529", "mk_1512"],
    "phone": ["mk_21605", "mk_4801", "mk_21622", "mk_556", "mk_2722", "mk_22149", "mk_14981", "mk_15741", "mk_36173"],
    "highway": ["fp_4403", "mk_41540", "mk_52010", "mk_52028", "mk_17420", "mk_27104"],
    "ambulance": ["fp_2811011"],
    "boxing": ["fp_3318367", "mk_40969", "mk_40967"],
    "bridge": ["mk_100223", "mk_100215", "mk_100218", "mk_4067", "mk_13", "mk_1606", "mk_42367", "mk_52028", "mk_100340"],
    "station": ["mk_4180"],
    "office": ["mk_39839", "mk_39838", "mk_39856", "mk_4835"],
    "rec": ["fp_3293865", "mk_31372"],
    "crowd": ["mk_4401", "mk_4269", "mk_4180", "mk_17630"],
}


def _avail(n):
    return os.path.exists(os.path.join(VIDDIR, n + ".mp4"))


def C(theme, k=0, start=0.0, g="doc", z0=1.0, z1=1.08, speed=1.0):
    L = [n for n in POOL.get(theme, []) if _avail(n)]
    if not L:
        MISSING.append(theme)
        return Solid("dark_grid")
    return V(L[k % len(L)], None, start, g, z0, z1, speed)


def _card(t, dur, lines=()):
    from gfx import background
    img = background("dark_grid", t)
    for tx, sz, col, y, t0 in lines:
        G2.label(img, tx, 960, 1080 * y, ease_out(prog(t, t0, 0.4)), sz, col)
    return img


def _amber(img, t, dur):
    """Two amber flashers blinking over a clip."""
    on = int(t * 2.4) % 2 == 0
    for x in (760, 1160):
        col = (255, 176, 40) if on else (70, 50, 20)
        cv2.circle(img, (x, 300), 46, (20, 20, 20), -1, cv2.LINE_AA)
        cv2.circle(img, (x, 300), 36, col, -1, cv2.LINE_AA)
    G2.label(img, "PUENTE BAJO", 960, 400, 1.0, 54, (255, 176, 40), box=(18, 18, 20))


def _gps(img, t, dur, txt="SIGA RECTO", dist="400 M"):
    G17.gps_phone(img, t, dur, 0.2, txt, dist)


def _stopwatch(img, t, dur, n0=50, rate=6.0, y=0.5):
    left = max(0, n0 - int(t * rate))
    G2.label(img, f"{left} S", 960, 1080 * y, 1.0, 220, RED_ if left < 15 else YELLOW)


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


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def q1(t0, badge="PREGUNTA 1", base=None):
        add(t0, base or C("night", 0, 2.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Por qué, después de tanto esperar, solo lo subieron ocho pulgadas?", ("ocho", "pulgadas?"), size=70),
            tr="glitch", td=0.3, tex=DARK)

    def q2(t0, badge="PREGUNTA 2", base=None):
        add(t0, base or C("truck", 3, 1.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Y por qué, ahora que es más alto, los camiones se siguen estrellando contra él?", ("más", "alto,", "estrellando"), size=66),
            tr="glitch", td=0.3, tex=DARK)

    def crash(t0, **kw):
        kw.setdefault("hit", 1.0)
        return cus(G17.gregson, mode="crash", **kw)

    # ============================== INTRO (0 - 40.96): very fast, almost all video
    add(0.0, C("truck", 0, 2.0), [rich("IMAGINA GASTAR MEDIO MILLÓN DE DÓLARES", ("medio", "millón"), 0.2, step=0.09, y=0.84, size=64, maxw=0.86)], tex=CLEAN)
    add(w("subir", 2.4) - 0.1, cus(G17.gregson, mode="static", raise_in=8, raise_t=0.0, sign="12' 4\"", dims=False, tag="RECREACIÓN · ESQUEMA"),
        [big("+8 PULGADAS", 0.1, 0.12, 110, YELLOW, "pop")], tr="whip_l", td=0.2, tex=GFX)
    add(w("destrozar", 4.9) - 0.3, crash(0, hit=0.5), [big("PARA QUE DEJE DE DESTROZAR CAMIONES", 0.0, 0.12, 64)], tex=GFX, post=postshake(6))
    add(w("tres", 6.4) - 0.2, kb(F(53220223315), "punch", "doc"), [Stamp("3 SEMANAS DESPUÉS", 0.2, RED_, (0.5, 0.2), -6, 90),
                                                                Caption("Camión con el techo abierto (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.4)],
        tex=CLEAN, post=postshake(3))
    add(w("durham", 8.5) - 0.1, mp("cr_us", [(0, -96.0, 38.0, 1.0), (2.2, -79.5, 35.9, 2.6)],
                                  [dict(type="pin", at="pa_durham", t0=0.6, label="DURHAM", side="r", box=True, size=44),
                                   dict(type="label", at=(-79.4, 35.2), text="CAROLINA DEL NORTE", t0=1.2, size=40, box=True)]),
        tr="zoom", td=0.25, tex=GFX)
    add(w("cartel", 12.3) - 0.2, C("pov", 0, 3.0), [Stamp("11' 8\"", 0.1, YELLOW, (0.3, 0.3), -4, 80), Stamp("11' 8\"", 0.5, YELLOW, (0.7, 0.35), 5, 80),
                                                     Stamp("11' 8\"", 0.9, YELLOW, (0.5, 0.62), -2, 90)], tex=CLEAN)
    add(w("altura", 14.6) - 0.3, kb(F(54175560409), "punch", "doc"), [big("AVISANDO DE LA ALTURA", 0.0, 0.86, 70),
                                                                    Caption("Cartel de gálibo dañado (otro lugar)", "webriprob · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("siguen", 16.0) - 0.4, V("mk_52013", None, 1.0), [big("Y AUN ASÍ, SIGUEN ENTRANDO", 0.1, 0.86, 72, YELLOW)], tr="whip_r", td=0.15, tex=CLEAN)
    add(w("abre", 18.6) - 0.3, crash(0, hit=0.3, hb=13.0), [big("Y EL PUENTE LES ABRE EL TECHO…", 0.0, 0.12, 64),
                                                           big("…COMO UNA LATA DE ATÚN", w("lata", 20.4) - 18.3, 0.86, 76, YELLOW, "pop")], tex=GFX,
        post=postshake(6))
    add(w("hombre", 20.0) - 0.2, C("cam", 0, 1.0), [big("UN HOMBRE QUE TRABAJA JUSTO ENFRENTE", 0.1, 0.86, 62)], tr="flash", td=0.15, tex=CLEAN)
    add(w("graba", 22.2) - 0.2, C("rec", 0, 0.5), [Badge("DESDE 2008", 0.2, None), big("GRABA CADA GOLPE", 0.2, 0.86, 80, YELLOW, "pop")], tex=CLEAN)
    add(w("lleva", 24.6) - 0.2, cus(G17.tally, t0=0.0, n1=190, since="DESDE 2008 · CASI 190"), tr="zoom", td=0.2, tex=GFX)
    add(w("raro", 27.0) - 0.2, C("train", 0, 4.0), [rich("TODOS SABEN QUÉ LE FALTA AL PUENTE", ("falta",), 0.1, step=0.08, y=0.84, size=64, maxw=0.86)], tex=CLEAN)
    add(w("nadie", 28.6) - 0.1, cus(G17.gregson, mode="static", t0=-1.0), [big("Y NADIE SE LO PUEDE DAR", 0.0, 0.12, 74, YELLOW, "pop")], tr="whip_l", td=0.15,
        tex=GFX)
    add(w("llaman", 30.0) - 0.1, crash(0, hit=0.2, hb=12.8), [Darken(0.25), BigText("EL ABRELATAS", "bebas", 140, YELLOW, (0.26, 0.15), 0.3, None, "zoom", tracking=4)], tr="flash", td=0.2, tex=GFX,
        post=postshake(8))
    q1(w("por", 31.6) - 0.1)
    q2(w("y", 36.9) - 0.1)
    add(40.9, *portada("PUENTE ABRELATAS", V("mk_100338", None, 2.0), "GREGSON STREET · DURHAM", "CAROLINA DEL NORTE"), tr="flash", td=0.2, tex=CLEAN)

    # ============================== EL CAMIÓN DE MUDANZA (43 - 152)
    add(w("rápido", 43.2) - 0.6, C("pov", 1, 2.0), [big("CASI NUNCA ES POR IR RÁPIDO", 0.0, 0.86, 70)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("camionero", 44.9) - 0.6, C("cab", 0, 2.0), [big("NI LO MANEJA UN CAMIONERO DE OFICIO", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("choque", 46.4) - 0.2, C("moving", 0, 1.0), [rich("EL CHOQUE TÍPICO EN GREGSON STREET…", ("gregson", "street…"), 0.1, step=0.09, y=0.84,
                                                             size=62, maxw=0.88)], tex=CLEAN)
    add(w("bajando", 50.5) - 0.3, V("fp_6357298", None, 6.0), [big("BAJA TRANQUILO CON SU CAMIÓN DE MUDANZA", 0.1, 0.86, 62)], tex=CLEAN)
    add(w("velocidad", 53.6) - 0.3, C("pov", 2, 4.0), [Badge("25 MPH · 40 KM/H", 0.1, None), big("A LA VELOCIDAD DE LA CALLE", 0.1, 0.86, 68)], tex=CLEAN)
    add(w("idea", 55.6) - 0.6, V("mk_41584", None, 3.0), [big("SIN LA MENOR IDEA DE LO QUE LE ESPERA", 0.1, 0.86, 62, YELLOW)], tex=CLEAN)
    add(w("estruendo", 57.6) - 0.2, crash(0, hit=0.15, hb=12.5), [Flash(0.15, 0.25), BigText("¡CRAC!", "bebas", 180, RED_, (0.22, 0.2), 0.2, None, "pop", tracking=4)], tex=GFX, post=postshake(10))
    add(w("cuadras", 60.0) - 0.4, kb(F(53220223315), "in", "doc"), [big("SE OYE A VARIAS CUADRAS", 0.1, 0.86, 72),
                                                                  Caption("Camión con el techo abierto (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("cuánto", 61.8) - 0.1, C("box", 3, 3.0), [Darken(0.3), big("¿CUÁNTO LE FALTA PARA PASAR?", 0.1, 0.5, 90, YELLOW, "pop")], tr="glitch", td=0.2, tex=CLEAN)
    add(w("poco", 64.0) - 0.1, kb(F(2676371974), "in", "doc"), [big("POCO… Y A LA VEZ DEMASIADO", 0.1, 0.86, 70, YELLOW), Caption("Camión de mudanza", "Jarrod Lombardo · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("muchos", 66.4) - 0.1, cus(G17.truck_heights, t0=0.2, step=1.2), tr="fade", td=0.15, tex=GFX)
    add(w("cartel", 71.2) - 0.2, cus(G17.gregson, mode="static", clr=11 + 8 / 12, t0=-1.0), [big("EL CARTEL: 11 PIES Y 8 PULGADAS", 0.1, 0.12, 64)], tr="whip_r",
        td=0.15, tex=GFX)
    add(w("diferencia", 76.6) - 1.0, cus(G17.truck_heights, t0=-5, bars=(("PUENTE", 11 + 8 / 12, YELLOW), ("GRANDES", 13.0, WHITE)),
                                          gap_from=(11 + 8 / 12, 13.0, "MÁS DE UN PIE · 40 CM"), title="HAY HASTA MÁS DE UN PIE DE DIFERENCIA"), tex=GFX)
    add(w("verlo", 77.9) - 0.4, V("fp_6357328", None, 6.0), [big("MUY POCO PARA VERLO VENIR DESDE LA CABINA", 0.1, 0.86, 60)], tex=CLEAN)
    add(w("sobra", 79.6) - 0.3, crash(0, hit=0.3, hb=13.0), [big("Y DE SOBRA PARA ARRANCARTE EL TECHO", 0.0, 0.12, 62, YELLOW)], tex=GFX, post=postshake(6))
    add(w("cuenta", 81.6) - 0.3, C("cab", 5, 1.0), [big("ESA CUENTA LA CONOCE DE MEMORIA…", 0.1, 0.86, 64)], tex=CLEAN)
    add(w("enfrente", 84.0) - 0.6, kb(F(49140504602), "in", "doc"), [Darken(0.35), big("TRABAJA JUSTO ENFRENTE", 0.1, 0.36, 56, WHITE), big("JÜRGEN HENN", 0.5, 0.52, 150, YELLOW, "pop"),
                                                               Caption("Gregson Street, Durham", "Warren LeMay · CC0", 0.6)], tr="fade", td=0.15, tex=CLEAN)
    add(w("abril", 86.2) - 0.2, C("cam", 1, 0.5), [Badge("ABRIL DE 2008", 0.1, None), big("UNA CÁMARA EN LA VENTANA DE SU OFICINA", 0.2, 0.86, 60)], tex=CLEAN)
    add(w("apagado", 89.4) - 0.5, C("rec", 0, 3.0), [big("Y NO LA HA APAGADO NUNCA", 0.0, 0.86, 76, YELLOW)], tex=CLEAN)
    add(w("techo", 90.6) - 0.2, crash(0, hit=0.3, hb=12.3), [big("CADA TECHO ABIERTO ACABA EN SU WEB", 0.0, 0.12, 60)], tex=GFX, post=postshake(5))
    add(w("nombre", 93.4) - 0.3, cus(_card, lines=[("SU WEB SE LLAMA", 60, GREY_, 0.34, 0.0), ("11FOOT8", 200, YELLOW, 0.5, 0.3), ("«ONCE PIES OCHO»", 64, WHITE, 0.68, 1.2)]),
        tr="zoom", td=0.2, tex=GFX)
    add(w("millones", 97.4) - 0.2, V("mk_4801", None, 1.0), [Counter(0, 70, "{:.0f} MILLONES", "DE REPRODUCCIONES", 0.2, 2.0, (0.5, 0.42), 120)], tex=CLEAN)
    add(w("oficinas", 99.4) - 0.6, L("43740", C("city", 0, 3.0), "Capitolio de Carolina del Norte, Raleigh · Carol M. Highsmith · " + CAP_LOC),
        [big("PERO EN LAS OFICINAS DEL ESTADO…", 0.1, 0.065, 56)], tex=CLEAN)
    add(w("existía", 101.6) - 0.6, cus(G17.gregson, mode="static", t0=-1.0, dims=False), [Darken(0.35), big("…EL PUENTE CASI NO EXISTÍA", 0.0, 0.5, 90, YELLOW, "pop")],
        tex=GFX)
    add(w("informes", 103.0) - 0.3, C("ambulance", 0, 0.5), [big("LOS INFORMES SE FIJABAN EN LOS HERIDOS", 0.1, 0.86, 62)], tex=CLEAN)
    add(w("gregson", 105.4) - 0.6, crash(0, hit=0.2, hb=12.4), [big("Y EN GREGSON CASI NUNCA HABÍA HERIDOS", 0.0, 0.12, 60, YELLOW)], tex=GFX)
    add(w("metal", 107.4) - 0.5, kb(F(53220098949), "in", "doc"), [big("METAL DOBLADO", 0.1, 0.86, 80, YELLOW, "pop"),
                                                                 Caption("Camión encajado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("cajas", 108.9) - 0.2, C("moving", 1, 2.0), [big("CAJAS ABIERTAS", 0.0, 0.86, 80, YELLOW, "pop")], tex=CLEAN)
    add(w("vergüenza", 110.2) - 0.5, C("cab", 3, 2.0), [big("Y MUCHA VERGÜENZA", 0.0, 0.86, 80, YELLOW, "pop")], tex=CLEAN)
    add(w("ambulancia", 112.4) - 0.6, C("ambulance", 0, 4.0), [big("PERO RARA VEZ UNA AMBULANCIA", 0.0, 0.86, 70), Stamp("NO", 0.4, RED_, (0.5, 0.4), -8, 200)],
        tex=CLEAN)
    add(w("2016", 113.4) - 0.2, cus(_card, lines=[("2016", 180, YELLOW, 0.4, 0.0), ("UN RESPONSABLE DEL DEPARTAMENTO DE TRANSPORTE", 54, WHITE, 0.58, 0.4),
                                                  ("LO EXPLICÓ EN LA TELEVISIÓN LOCAL", 54, GREY_, 0.68, 0.8)]), tr="fade", td=0.15, tex=GFX)
    add(w("lastimado", 119.4) - 0.8, C("night", 1, 2.0, "dark"), [Darken(0.45), rich("«COMO NADIE SALÍA LASTIMADO, REHACER EL PUENTE NO ERA UNA PRIORIDAD»",
                                                                                        ("prioridad»",), 0.1, step=0.08, y=0.5, size=66, maxw=0.8),
                                                                   big("PARÁFRASIS", 0.6, 0.9, 34, GREY_)], tex=DARK)
    add(w("quedó", 123.4) - 0.4, cus(G17.gregson, mode="static", t0=-1.0, scrapes=0.6), [big("EL PUENTE SE QUEDÓ COMO ESTABA", 0.0, 0.12, 62)], tex=GFX)
    add(w("cámara", 124.9) - 0.4, V("fp_3310263", None, 1.0), [big("Y LA CÁMARA DE HENN, ENCENDIDA", 0.0, 0.86, 66, YELLOW)], tex=CLEAN)
    add(w("ponte", 126.6) - 0.2, C("cab", 0, 6.0), [big("PONTE EN UNA DE ESAS CABINAS", 0.1, 0.86, 70, YELLOW)], tr="whip_l", td=0.15, tex=CLEAN)
    add(w("alquilaste", 128.9) - 0.2, C("box", 4, 1.0), [Badge("SÁBADO · 9:00", 0.1, None), big("ALQUILASTE UN CAMIÓN DE MUDANZA", 0.2, 0.86, 64)], tex=CLEAN)
    add(w("nunca", 132.6) - 0.2, C("cab", 4, 1.0), [big("NUNCA HABÍAS MANEJADO NADA TAN ALTO", 0.1, 0.86, 64)], tex=CLEAN)
    add(w("gps", 135.0) - 0.4, C("pov", 3, 2.0), [FnOverlay(_gps), big("EL GPS EN EL CELULAR", 0.1, 0.12, 64)], tex=CLEAN)
    add(w("sofá", 136.8) - 0.3, C("moving", 2, 1.0), [big("EL SOFÁ ATRÁS", 0.0, 0.86, 76)], tex=CLEAN)
    add(w("cabeza", 137.9) - 0.3, C("moving", 3, 2.0), [big("Y LA CABEZA EN LA CASA NUEVA", 0.0, 0.86, 70, YELLOW)], tex=CLEAN)
    add(w("cientos", 140.6) - 0.8, V("mk_42367", None, 2.0), [big("CIENTOS DE PUENTES SIN MIRAR ARRIBA", 0.1, 0.86, 64)], tex=CLEAN)
    add(w("nada", 144.2) - 0.5, C("city", 1, 1.0), [big("Y NUNCA PASÓ NADA", 0.0, 0.86, 76)], tex=CLEAN)
    add(w("hasta", 145.0) - 0.1, cus(G17.durham, cams=((0, -78.905, 35.998, 3.2), (2.4, -78.9101, 35.9993, 1.3)), hl=("S Gregson St", "N Gregson St"),
                                     pins=((1.4, BR, "GREGSON STREET", "l", GOLD),)), [big("HASTA QUE LLEGAS A GREGSON STREET", 0.2, 0.9, 58, YELLOW)],
        tr="zoom", td=0.2, tex=GFX)
    add(w("problema", 148.0) - 0.2, kb(F(5415537575), "in", "doc"), [big("ESE PUENTE SE HIZO PENSANDO EN EL TREN", 0.1, 0.86, 64),
                                                               Caption("Locomotoras de Norfolk Southern", "Ildar Sagdejev · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("mucho", 150.4) - 0.2, L("8a33841", C("box", 5), "Durham, Carolina del Norte, 1940 · Jack Delano · FSA · " + CAP_LOC),
        [big("MUCHO ANTES DE QUE NADIE ALQUILARA UN CAMIÓN", 0.1, 0.065, 52)], tex=ARCH)

    # ============================== EL PUENTE DEL TREN (152.4 - 251.6)
    add(w("durham", 153.0) - 0.6, *portada("EL PUENTE DEL TREN", C("freight", 1, 3.0), "1940"), tr="whip_l", td=0.2, tex=CLEAN)
    add(w("tuvo", 155.4) - 0.3, kb(F(22679825897), "in", "archival"), [big("EL TREN SIEMPRE TUVO LA ÚLTIMA PALABRA", 0.1, 0.86, 60),
                                                                     Caption("Union Station, Durham (postal)", "UNC Libraries Commons · dominio público", 0.3)], tex=ARCH)
    add(w("construyó", 158.0) - 0.4, L("8a18399", C("bridge", 1), "Paso bajo la vía en Ohio, 1938 · Arthur Rothstein · " + CAP_LOC),
        [Badge("1940", 0.1, None), big("SE CONSTRUYE EL PUENTE DE GREGSON STREET", 0.2, 0.065, 52)], tex=ARCH)
    add(w("nadie", 160.0) - 0.3, L("8b28336", C("truck", 1), "Almacenes de tabaco con camiones, Durham, 1936 · FSA · " + CAP_LOC),
        [big("NADIE PENSABA EN CAMIONES DE MUDANZA", 0.1, 0.065, 52)], tex=ARCH)
    add(w("debajo", 162.6) - 0.3, cus(G17.gregson, mode="static", clr=11 + 8 / 12, t0=-0.3), [big("DEBAJO DEJABA 11 PIES Y 8 PULGADAS", 0.1, 0.12, 60)], tex=GFX)
    add(w("época", 166.4) - 0.6, L("8b19352", C("city", 2), "Durham, Carolina del Norte, 1940 · FSA/OWI · " + CAP_LOC),
        [big("PARA LA ÉPOCA, UNA ALTURA NORMAL", 0.1, 0.065, 56)], tex=ARCH)
    add(w("bajos", 169.6) - 1.6, cus(G17.gregson, mode="fit", hb=9.5, clr=11 + 8 / 12, hit=1.6, v=420, tag="RECREACIÓN · ESQUEMA"),
        [big("LOS CAMIONES DE ENTONCES ERAN MÁS BAJOS", 0.2, 0.12, 60)], tex=GFX)
    add(w("crecieron", 174.0) - 0.6, V("mk_44284", None, 1.0), [big("LOS CAMIONES CRECIERON…", 0.0, 0.12, 70), big("…Y EL PUENTE NO", w("puente", 175.0) - 173.4, 0.86, 80, YELLOW, "pop")],
        tex=CLEAN)
    add(w("diciembre", 176.0) - 0.3, L("8b28338", C("city", 2), "Almacén de tabaco, Durham, 1936 · FSA · " + CAP_LOC), [Badge("DICIEMBRE DE 1956", 0.1, None),
        big("EL PERIÓDICO LOCAL: UN CAMIÓN ATORADO DEBAJO", 0.3, 0.065, 50)], tex=ARCH)
    add(w("encima", 182.8) - 0.3, fr(F(2464206962), "Camión atorado bajo un puente bajo (otro lugar) · wonderferret · CC BY 2.0", "doc"),
        [big("ENCIMA, LAS VÍAS", 0.1, 0.065, 64)], tex=CLEAN)
    add(w("alrededor", 184.4) - 0.3, L("8b14966", C("works", 0), "Obras de un paso inferior, Maryland, 1936 · FSA · " + CAP_LOC),
        [big("ALREDEDOR, HOMBRES MIRANDO SIN SABER CÓMO SACARLO", 0.1, 0.065, 46)], tex=ARCH)
    add(w("hoy", 187.6) - 0.3, kb(F(49140233636), "in", "doc"), [big("SI HOY PASAS POR GREGSON…", 0.1, 0.86, 66), Caption("Gregson Street, Durham", "Warren LeMay · CC0", 0.3)],
        tex=CLEAN)
    add(w("mismo", 192.0) - 1.2, cus(G17.gregson, mode="static", t0=-1, train_t=0.4), [big("…EL PUENTE ES EL MISMO DE 1940", 0.0, 0.12, 64, YELLOW)], tex=GFX)
    add(w("1973", 193.4) - 0.2, cus(G17.timeline, t0=0.1, mark="1973"), [big("LLEGA LA NORMA QUE LO DEJA EN EVIDENCIA", 0.4, 0.12, 54)], tr="zoom", td=0.2, tex=GFX)
    add(w("desde", 198.0) - 0.1, cus(G17.truck_heights, t0=0.3, bars=(("PUENTE", 11 + 8 / 12, YELLOW),), line=(14.0, "NORMA DE 1973: 14 PIES · 4,27 M", RED_),
                                       title="UN PUENTE NUEVO SOBRE UNA CALLE: AL MENOS 14 PIES"), tex=GFX)
    add(w("faltaban", 204.4) - 0.8, cus(G17.truck_heights, t0=-0.6, bars=(("PUENTE", 11 + 8 / 12, YELLOW),), line=(14.0, "NORMA DE 1973: 14 PIES · 4,27 M", RED_),
                                       title="AL DE GREGSON LE FALTABAN…", gap_from=(11 + 8 / 12, 14.0, "2' 4\" · 71 CM")), tex=GFX)
    add(w("nuevos", 207.0) - 0.8, kb(F(17561328442), "in", "doc"), [big("PERO LA NORMA ERA SOLO PARA LOS PUENTES NUEVOS", 0.1, 0.86, 56),
                                                               Caption("Obras en la vía, Carolina del Norte", "NCDOT Communications · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("viejos", 208.8) - 0.3, kb(F(5179865063), "in", "doc"), [big("LOS VIEJOS PODÍAN QUEDARSE COMO ESTABAN", 0.1, 0.86, 58),
                                                                 Caption("Paso bajo la vía en Carolina del Norte (otro lugar)", "Donald Lee Pardue · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("hoy", 212.6) - 0.2, cus(G17.gregson, mode="static", t0=-1), [Stamp("HOY NO SE PODRÍA CONSTRUIR", 0.2, RED_, (0.27, 0.45), -5, 66)], tex=GFX)
    add(w("obligado", 216.0) - 0.8, kb(F(37166183233), "in", "doc"), [big("PERO NADIE ESTABA OBLIGADO A TOCARLO", 0.0, 0.86, 62),
                                                                Caption("Puente ferroviario sobre una calle (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("complica", 218.4) - 0.8, C("night", 2, 3.0, "dark"), [Darken(0.3), big("HAY ALGO MÁS QUE LO COMPLICA TODO", 0.1, 0.5, 78, YELLOW, "pop")], tex=DARK)
    add(w("ferrocarril", 221.4) - 0.2, cus(G17.owner, t0=0.3), tr="whip_r", td=0.15, tex=GFX)
    add(w("carteles", 231.4) - 0.6, kb(F(51284215910), "in", "doc"), [rich("DURHAM PUEDE PONER TODOS LOS CARTELES QUE QUIERA", ("carteles",), 0.1, step=0.08, y=0.84,
                                                                            size=56, maxw=0.88),
                                                                       Caption("Durham", "Discover Durham · CC BY 2.0", 0.4)], tex=CLEAN)
    add(w("tocar", 233.6) - 0.2, cus(G17.gregson, mode="static", t0=-1), [Stamp("TOCAR EL PUENTE, NO", 0.1, RED_, (0.27, 0.45), -5, 80)], tex=GFX)
    add(w("encima", 235.6) - 0.3, kb(F(28270928430), "in", "doc"), [big("LO QUE LLEVA ENCIMA IMPORTA, Y MUCHO", 0.1, 0.86, 64),
                                                              Caption("Estación de Amtrak en Durham", "Ed · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("pasajeros", 239.4) - 0.8, mp("pa_nc", [(0, -79.7, 35.6, 1.0), (3.0, -79.6, 35.6, 1.2)],
                                         [dict(type="route", path=NCRR, t0=0.3, draw=2.0, color=GOLD, width=7),
                                          dict(type="pin", at="pa_raleigh", t0=0.4, label="RALEIGH", side="r", box=True, size=40),
                                          dict(type="pin", at="pa_durham", t0=0.8, label="DURHAM", side="t", box=True, size=40),
                                          dict(type="pin", at="pa_charlotte", t0=1.8, label="CHARLOTTE", side="l", box=True, size=40)]),
        [big("TRENES DE PASAJEROS RALEIGH – CHARLOTTE", 0.4, 0.9, 54)], tr="zoom", td=0.2, tex=GFX)
    add(w("dobla", 243.6) - 0.8, kb(F(28555428251), "in", "doc"), [big("SI UN CAMIÓN LO DOBLA DE VERDAD…", 0.1, 0.12, 60),
                                                                 big("…MEDIO ESTADO SE QUEDA SIN TREN", w("medio", 245.6) - 242.8, 0.86, 70, YELLOW, "pop"),
                                                                 Caption("Tren Piedmont de Amtrak/NCDOT", "NCDOT Communications · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("choca", 248.0) - 0.4, crash(0, hit=0.3, hb=12.6), [big("CUANDO ALGO CHOCA ABAJO…", 0.0, 0.12, 64)], tex=GFX, post=postshake(5))
    add(w("pie", 250.6) - 1.2, cus(G17.gregson, mode="static", t0=-1, train_t=0.2), [big("…QUE EL PUENTE SIGA EN PIE PARA EL PRÓXIMO TREN", 0.0, 0.94, 50, YELLOW)],
        tex=GFX)

    # ============================== LA VIGA (251.6 - 380.7)
    add(w("viga", 252.6) - 0.5, *portada("LA VIGA", C("freight", 3, 1.0), "EL ESCUDO DEL PUENTE"), tr="whip_l", td=0.2, tex=CLEAN)
    add(w("delante", 254.4) - 0.2, cus(G17.gregson, mode="static", t0=-1, show_sign=False),
        [Callout(0.485, 0.31, 0.25, 0.5, "VIGA DE ACERO", 0.3), big("CUELGA DE LADO A LADO DE LA CALLE", 0.2, 0.12, 60)], tex=GFX)
    add(w("delante", 261.2) - 0.2, cus(G17.gregson, mode="static", t0=-1, show_sign=False),
        [Callout(0.485, 0.31, 0.22, 0.5, "UN POCO POR DELANTE", 0.1), Callout(0.6, 0.335, 0.8, 0.55, "Y MÁS BAJA QUE EL PUENTE", 0.9)], tex=GFX)
    add(w("cualquier", 265.4) - 0.2, crash(0, hit=0.8, hb=12.5, train_t=1.6), [big("SE LA ENCUENTRA PRIMERO…", 0.0, 0.12, 64),
                                                                               big("…Y EL PUENTE NI SE ENTERA", w("entera", 269.0) - 265.2, 0.86, 70, YELLOW, "pop")],
        tex=GFX, post=postshake(4))
    add(w("sufrir", 270.6) - 0.6, kb(F(1861408276), "punch", "doc"), [big("A LA VIGA LE TOCA SUFRIR", 0.1, 0.86, 70),
                                                                    Caption("Metal golpeado", "Rebecca Murphey · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("reemplazar", 273.0) - 1.0, kb(F(37182742253), "r", "doc"), [big("YA LA HAN TENIDO QUE REEMPLAZAR", 0.0, 0.86, 64),
                                                                  Caption("Viga nueva de un puente ferroviario (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("miras", 275.6) - 0.6, cus(G17.gregson, mode="static", t0=-1, scrapes=1.0, dims=False), [big("RAYONES Y PINTURA DE TODOS LOS COLORES", 0.2, 0.12, 58)], tex=GFX)
    add(w("cada", 280.6) - 0.1, C("truck", 3, 1.0), [big("CADA MANCHA ES UN CAMIÓN QUE NO CUPO", 0.0, 0.86, 64, YELLOW)], tex=CLEAN)
    add(w("fíjate", 283.0) - 0.6, C("cab", 5, 1.0), [Darken(0.3), big("¿A QUIÉN LE SALE CARO CADA GOLPE?", 0.1, 0.5, 76, YELLOW, "pop")], tex=CLEAN)
    add(w("ferrocarril", 286.4) - 0.4, Split([V("mk_4461", None, 2.0), kb(F(53220223315), "in", "doc")], labels=("FERROCARRIL: CASI NADA", "EL QUE CHOCA: TODO")),
        tex=CLEAN)
    add(w("seguros", 291.6) - 0.6, cus(G17.invoice, t0=0.2, stamp_t=2.4), tr="fade", td=0.15, tex=GFX)
    add(w("sofá", 295.6) - 0.6, kb(F(53220223315), "out", "doc"), [big("EL SOFÁ A LA VISTA", 0.1, 0.86, 76),
                                                                Caption("Camión con el techo abierto (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("grúa", 297.4) - 0.3, kb(F(53220160158), "in", "doc"), [big("UNA GRÚA EN LA ESQUINA", 0.1, 0.86, 76),
                                                                Caption("Grúa retirando un camión encajado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("factura", 299.0) - 0.4, cus(G17.invoice, t0=-3, stamp_t=0.3), tex=GFX)
    add(w("pagado", 302.4) - 0.6, C("moving", 4, 1.0), [rich("HAY QUIEN PAGÓ MÁS POR EL TECHO QUE POR TODA LA MUDANZA", ("techo",), 0.1, step=0.07, y=0.84, size=56,
                                                                maxw=0.9)], tex=CLEAN)
    add(w("oficio", 305.4) - 0.8, V("fp_6357328", None, 15.0), [big("A UN CAMIONERO PUEDE COSTARLE EL TRABAJO", 0.1, 0.86, 62, YELLOW)], tex=CLEAN)
    add(w("ejército", 307.6) - 0.6, L("8d15692", C("truck", 4), "Camión del Ejército, Detroit, 1943 · OWI · " + CAP_LOC),
        [big("NI EL EJÉRCITO SE LIBRÓ", 0.1, 0.065, 66)], tex=ARCH)
    add(w("militar", 310.8) - 0.4, crash(0, hit=0.6, hb=13.5, tag="RECREACIÓN · ESQUEMA"), [Counter(0, 200000, "$ {:,.0f}", "EN EQUIPO DESTROZADO", 0.8, 1.6, (0.24, 0.16), 96)],
        tex=GFX, post=postshake(6))
    add(w("suerte", 314.8) - 0.4, C("ambulance", 0, 7.0), [big("POR SUERTE, CON TANTO METAL VOLANDO…", 0.1, 0.12, 60)], tex=CLEAN)
    add(w("muerto", 320.8) - 1.0, cus(_card, lines=[("0", 260, YELLOW, 0.42, 0.0), ("MUERTOS REGISTRADOS", 70, WHITE, 0.62, 0.3),
                                                   ("Y APENAS ALGÚN HERIDO", 54, GREY_, 0.72, 0.9)]), tr="zoom", td=0.2, tex=GFX)
    add(w("algo", 324.0) - 0.2, crash(0, hit=0.2, hb=12.8), [Darken(0.2), big("POR ALGO LO LLAMAN ABRELATAS", 0.3, 0.16, 80, YELLOW, "pop")], tex=GFX, post=postshake(7))
    add(w("encajados", 329.0) - 1.0, kb(F(53220098949), "punch", "doc"), [big("A VECES SE QUEDAN ENCAJADOS", 0.1, 0.86, 70),
                                                                        Caption("Camión encajado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("cajón", 332.0) - 0.4, cus(G17.gregson, mode="stuck", t0=-0.8, hb=12.4), [big("COMO UN CAJÓN QUE NO CIERRA", 0.0, 0.9, 56)], tex=GFX)
    add(w("chiste", 336.4) - 0.8, cus(G17.gregson, mode="stuck", t0=-0.2, hb=12.4), tex=GFX)
    add(w("calle", 341.4) - 0.6, C("jam", 0, 2.0), [big("Y LA CALLE ENTERA SE QUEDA ESPERANDO", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("detalle", 345.4) - 0.6, cus(_card, lines=[("UN DETALLE", 120, YELLOW, 0.44, 0.0), ("QUE POCOS CONOCEN", 70, WHITE, 0.58, 0.3)]), tr="fade", td=0.15, tex=GFX)
    add(w("durante", 348.8) - 0.1, cus(G17.gregson, mode="static", clr=11.92, t0=-1), [big("LA VIGA ESTABA MÁS ALTA QUE SU CARTEL", 0.1, 0.12, 60)], tex=GFX)
    add(w("letrero", 353.2) - 0.2, cus(G17.truck_heights, t0=0.2, bars=(("CARTEL", 11 + 8 / 12, YELLOW), ("PUENTE REAL", 11.92, WHITE)),
                                       title="EL LETRERO: 11' 8\" · DEBAJO: CASI 12 PIES"), tex=GFX)
    add(w("normas", 356.8) - 0.4, kb(F(33499291850), "in", "doc"), [rich("LAS NORMAS PERMITEN QUE EL CARTEL MARQUE UNAS PULGADAS MENOS", ("pulgadas", "menos"), 0.1, step=0.07,
                                                             y=0.84, size=54, maxw=0.9), Caption("Calle bajo una vía elevada (otro lugar)", "Steven Vance · CC BY 2.0", 0.4)], tex=CLEAN)
    add(w("colchón", 363.6) - 0.6, cus(G17.truck_heights, t0=-5, bars=(("CARTEL", 11 + 8 / 12, YELLOW), ("PUENTE REAL", 11.92, WHITE)),
                                       gap_from=(11 + 8 / 12, 11.92, "EL COLCHÓN"), title="UN COLCHÓN DE SEGURIDAD"), tex=GFX)
    add(w("mentía", 366.2) - 0.6, cus(G17.gregson, mode="static", t0=-1, dims=False), [Stamp("EL CARTEL MENTÍA… A TU FAVOR", 0.1, YELLOW, (0.27, 0.45), -4, 60)], tex=GFX)
    add(w("así", 368.6) - 0.2, crash(0, hit=1.0, hb=13.0, clr=11.92), [big("CONTRA UN CAMIÓN DE 12 O 13 PIES, NO SIRVE DE NADA", 0.0, 0.12, 54)], tex=GFX,
        post=postshake(5))
    add(w("frenar", 374.6) - 0.6, V("mk_52013", None, 3.0), [big("HABÍA QUE FRENAR AL CAMIÓN ANTES DE LA VIGA", 0.1, 0.86, 60)], tex=CLEAN)
    add(w("intentado", 379.0) - 1.2, C("light", 0, 1.0), [big("Y SE INTENTÓ CASI DE TODAS LAS FORMAS", 0.0, 0.86, 62, YELLOW)], tex=CLEAN)

    # ============================== LOS AVISOS (380.7 - 543.6)
    add(w("carteles", 381.2) - 0.5, *portada("LOS AVISOS", C("light", 1, 1.0), "CARTELES · LUCES · LÁSER"), tr="whip_l", td=0.2, tex=CLEAN)
    add(w("uno", 383.4) - 0.3, cus(G17.plan, mode="signs", t0=0.2), [big("UN CARTEL EN CADA UNA DE LAS TRES CUADRAS", 0.3, 0.06, 54)], tr="zoom", td=0.2, tex=GFX)
    add(w("velocidad", 387.4) - 0.4, kb(F(49140268326), "l", "doc"), [Badge("25 MPH · 40 KM/H", 0.1, None), big("LA VELOCIDAD BAJA A 25 MILLAS POR HORA", 0.1, 0.86, 58)], tex=CLEAN)
    add(w("luces", 391.0) - 0.4, C("night", 3, 1.0, "dark"), [Darken(0.25), FnOverlay(_amber), big("LUCES AMARILLAS QUE PARPADEABAN", 0.1, 0.86, 64)], tex=DARK)
    add(w("bastaba", 394.6) - 0.8, kb(F(2464206962), "punch", "doc"), [big("CON ESO NO BASTABA", 0.0, 0.86, 80, YELLOW, "pop"),
                                                                     Caption("Camión atorado (otro lugar)", "wonderferret · CC BY 2.0", 0.3)], tex=CLEAN, post=postshake(3))
    add(w("2016", 396.0) - 0.2, cus(_card, lines=[("2016", 200, YELLOW, 0.42, 0.0), ("LA IDEA MÁS INGENIOSA", 80, WHITE, 0.6, 0.4)]), tr="zoom", td=0.2, tex=GFX)
    add(w("media", 399.0) - 0.2, cus(G17.plan, mode="laser", t0=0.1, cross_t=4.6), [big("UN LÁSER CRUZA LA CALLE A LA ALTURA JUSTA", 0.2, 0.06, 54)], tex=GFX)
    add(w("semáforo", 406.0) - 0.8, C("light", 2, 1.0), [big("EL SEMÁFORO DE PEABODY SE PONE EN ROJO", 0.1, 0.86, 60, RED_)], tex=CLEAN)
    add(w("mismo", 409.0) - 0.3, cus(G17.led_sign, on_t=1.2, count=False, sub=None), [big("UN CARTEL LUMINOSO CON TRES PALABRAS", 0.0, 0.06, 56)], tex=GFX)
    add(w("demasiado", 414.6) - 0.3, cus(G17.led_sign, on_t=-5, count=False, sub="DEMASIADO ALTO, GIRE"), tex=GFX)
    add(w("apagado", 417.4) - 0.8, cus(G17.led_sign, on_t=3.0, count=False, sub=None), [big("APAGADO, NEGRO, HASTA QUE EL LÁSER DETECTA ALGO", 0.1, 0.94, 50, YELLOW)],
        tex=GFX)
    add(w("rojo", 422.4) - 0.3, C("light", 3, 1.0), [FnOverlay(_stopwatch, n0=50, rate=8.0, y=0.45), big("EL ROJO DURA UNOS 50 SEGUNDOS", 0.1, 0.86, 64)], tex=CLEAN)
    add(w("tiempo", 424.6) - 0.3, C("cab", 7, 1.0), [rich("LEER EL AVISO · ENTENDERLO · DOBLAR", ("leer", "entenderlo", "doblar"), 0.1, step=0.3, y=0.84, size=66,
                                                          maxw=0.9)], tex=CLEAN)
    add(w("ponte", 427.6) - 0.2, C("pov", 5, 4.0), [big("PONTE OTRA VEZ EN LA CABINA", 0.0, 0.86, 70, YELLOW)], tr="whip_r", td=0.15, tex=CLEAN)
    add(w("negro", 432.6) - 0.6, cus(G17.led_sign, on_t=0.3, count=False, sub=None), tex=GFX, post=postshake(3))
    add(w("semáforo", 433.8) - 0.4, C("light", 0, 6.0), [big("EL SEMÁFORO, EN ROJO", 0.0, 0.86, 70, RED_)], tex=CLEAN)
    add(w("claxon", 436.8) - 0.6, C("jam", 1, 1.0), [big("¡PIIII!", 0.0, 0.3, 160, YELLOW, "pop"), big("ALGUIEN TE TOCA EL CLAXON", 0.2, 0.86, 64)], tex=CLEAN,
        post=postshake(2))
    add(w("minuto", 438.4) - 0.6, C("cab", 0, 9.0), [FnOverlay(_stopwatch, n0=50, rate=6.0, y=0.4), rich("¿EL AVISO ES PARA TI… O PARA EL DE AL LADO?", ("ti…",), 0.4,
                                                                                                         step=0.08, y=0.84, size=60, maxw=0.9)], tex=CLEAN)
    add(w("muchos", 443.0) - 0.4, cus(G17.plan, mode="turn", t0=-1, cross_t=0.4), [big("Y MUCHOS LO ENTIENDEN", 0.1, 0.06, 60, GREEN_)], tex=GFX)
    add(w("frenan", 446.4) - 1.0, V("mk_52010", None, 2.0), [big("SALTA EL AVISO · FRENAN · DOBLAN", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("salen", 449.4) - 0.6, C("truck", 5, 2.0), [big("ESOS NO SALEN EN NINGÚN VIDEO", 0.0, 0.12, 64), big("PERO SON LA MAYORÍA", 1.2, 0.86, 76, GREEN_, "pop")],
        tex=CLEAN)
    add(w("problema", 453.4) - 0.1, cus(G17.plan, mode="run", t0=-1, cross_t=0.6), [big("EL PROBLEMA SON LOS QUE NO DOBLAN", 0.1, 0.06, 58, RED_)], tex=GFX)
    add(w("algunos", 455.6) - 0.2, V("mk_41560", None, 2.0), [big("ALGUNOS NI MIRAN EL CARTEL", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("otros", 457.0) - 0.2, cus(G17.led_sign, on_t=-5, count=False, sub=None), [big("OTROS LO MIRAN… Y NO LO ENTIENDEN", 0.1, 0.94, 56, YELLOW)], tex=GFX)
    add(w("gps", 459.6) - 0.6, C("pov", 0, 8.0), [FnOverlay(_gps), big("Y OTROS LE HACEN CASO AL GPS", 0.4, 0.12, 64, YELLOW)], tex=CLEAN)
    add(w("piensa", 463.4) - 0.2, cus(G17.led_sign, on_t=-5, count=False, sub=None), [Darken(0.35), big("¿Y SI NO LEES BIEN EL INGLÉS?", 0.1, 0.9, 64, YELLOW, "pop")],
        tex=GFX)
    add(w("muda", 466.6) - 0.6, C("moving", 5, 1.0), [big("TRES PALABRAS EN LUCES ROJAS QUE NO TE DICEN NADA", 0.1, 0.86, 54)], tex=CLEAN)
    add(w("volando", 470.8) - 1.0, C("light", 1, 6.0), [FnOverlay(_stopwatch, n0=50, rate=12.0, y=0.42), big("50 SEGUNDOS SE VAN VOLANDO", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("trampa", 475.0) - 0.8, cus(G17.plan, mode="gps", t0=0.2), [big("OTRA TRAMPA", 0.0, 0.06, 64, YELLOW)], tex=GFX)
    add(w("calle", 480.6) - 1.4, cus(G17.durham, cams=((0, -78.9104, 36.0035, 1.6), (3.0, -78.9102, 35.9995, 1.3)), hl=("S Gregson St", "N Gregson St"),
                                     route=(0.2, [(-78.9100, 36.0080), (-78.9101, 36.0040), (-78.9100, 35.9990), (-78.9101, 35.9960)], (70, 150, 255)),
                                     pins=((1.4, BR, "EL PUENTE", "r", GOLD),)), [big("LA RUTA MÁS CORTA PASA JUSTO POR DEBAJO", 0.3, 0.9, 54, YELLOW)], tex=GFX)
    add(w("camioneros", 486.4) - 0.2, V("fp_6357328", None, 12.0), [big("LOS CAMIONEROS DE OFICIO USAN MAPAS CON LOS PUENTES BAJOS", 0.1, 0.86, 52)], tex=CLEAN)
    add(w("supermercado", 493.2) - 1.8, V("mk_21605", None, 4.0), [big("EL DE LA MUDANZA, EL MAPA DEL SUPERMERCADO", 0.1, 0.86, 58, YELLOW)], tex=CLEAN)
    add(w("siquiera", 495.0) - 0.8, cus(_card, lines=[("Y NI SIQUIERA ESE", 70, WHITE, 0.4, 0.0), ("ES EL PROBLEMA MÁS GRANDE", 100, YELLOW, 0.56, 0.4)]), tr="fade", td=0.15,
        tex=GFX)
    add(w("barra", 497.4) - 0.8, cus(G17.plan, mode="bar", t0=0.2), [big("¿Y UNA BARRA ANTES, QUE AVISE SIN ROMPER NADA?", 0.2, 0.06, 52)], tex=GFX)
    add(w("lugares", 503.4) - 0.6, kb(F(37166183233), "r", "doc"), [big("UNA BARRA CON CADENAS QUE SUENA AL ROZAR EL TECHO", 0.1, 0.86, 54)], tex=CLEAN)
    add(w("gregson", 507.6) - 0.4, kb(F(49140430272), "in", "doc"), [big("EN GREGSON NO SE PUEDE", 0.1, 0.86, 76, YELLOW, "pop"),
                                                                   Caption("Gregson Street, Durham", "Warren LeMay · CC0", 0.3)], tex=CLEAN)
    add(w("restaurantes", 510.6) - 0.6, kb(F(31029514084), "in", "doc"), [big("EN ESA ESQUINA HAY RESTAURANTES", 0.1, 0.86, 66),
                                                                        Caption("Centro de Durham", "Paul Sableman · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("reparto", 512.2) - 0.4, C("box", 1, 3.0), [big("Y LOS CAMIONES DE REPARTO SON ALTOS", 0.1, 0.86, 64)], tex=CLEAN)
    add(w("peabody", 515.8) - 0.8, cus(G17.plan, mode="bar", t0=-1.4), [big("TIENEN QUE LLEGAR HASTA PEABODY PARA DESCARGAR", 0.0, 0.06, 52)], tex=GFX)
    add(w("láser", 520.8) - 0.4, cus(G17.plan, mode="laser", t0=-1, cross_t=0.4), [big("EL LÁSER AYUDÓ, PERO NO CERRÓ EL ASUNTO", 0.0, 0.06, 56)], tex=GFX)
    add(w("estrellándose", 524.6) - 1.4, crash(0, hit=0.7, hb=12.6), [Badge("2016 – 2019", 0.1, None), big("TRES AÑOS MÁS DE CHOQUES", 0.2, 0.12, 64)], tex=GFX,
        post=postshake(5))
    add(w("febrero", 527.4) - 0.2, cus(_card, lines=[("FEBRERO DE 2019", 110, YELLOW, 0.4, 0.0), ("DOS CHOQUES EN UNA MISMA SEMANA", 70, WHITE, 0.56, 0.4)]), tr="zoom",
        td=0.2, tex=GFX)
    add(w("acera", 533.4) - 0.8, kb(F(31753615781), "in", "doc"), [big("GENTE EN LA ACERA ESQUIVANDO PEDAZOS DE TECHO", 0.1, 0.86, 56),
                                                                 Caption("Centro de Durham", "Paul Sableman · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("cansó", 537.0) - 0.6, L("43740", C("train", 4), "Capitolio de Carolina del Norte, Raleigh · Carol M. Highsmith · " + CAP_LOC),
        [big("EL DUEÑO DEL PUENTE SE CANSÓ DE ESPERAR", 0.1, 0.065, 52)], tex=CLEAN)
    add(w("2019", 540.0) - 0.4, cus(G17.gregson, mode="static", raise_in=8, raise_t=1.2, t0=0.2, sign="11' 8\""),
        [big("LO QUE NADIE HIZO EN 79 AÑOS", 0.0, 0.12, 60), big("MOVER EL PUENTE", w("mover", 542.6) - 539.6, 0.86, 90, YELLOW, "pop")], tex=GFX)

    # ============================== LA OBRA (543.6 - 691.8)
    add(w("23", 544.2) - 0.5, *portada("LA OBRA", C("works", 0, 2.0), "OCTUBRE DE 2019"), tr="whip_l", td=0.2, tex=CLEAN)
    add(w("cerraron", 547.6) - 0.6, cus(G17.durham, cams=((0, -78.9101, 35.9995, 1.6), (3.0, -78.9101, 35.9992, 1.1)), hl=("S Gregson St", "N Gregson St"),
                                         pins=((0.6, BR, "CALLE CERRADA", "r", RED_),)), [Badge("23 DE OCTUBRE DE 2019", 0.1, None)], tex=GFX)
    add(w("cinco", 550.6) - 0.4, kb(F(37182738243), "in", "doc"), [Badge("5 DÍAS", 0.1, None), big("CAMBIARON LA VIGA DE CHOQUE", 0.2, 0.86, 66),
                                                              Caption("Obras en un puente ferroviario sobre una calle (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.4)],
        tex=CLEAN)
    add(w("piedra", 555.0) - 1.0, C("gravel", 0, 1.0), [big("Y AMONTONARON PIEDRA", 0.0, 0.86, 74)], tex=CLEAN)
    add(w("mucha", 557.0) - 0.1, C("gravel", 1, 3.0), [big("MUCHA PIEDRA", 0.0, 0.5, 120, YELLOW, "pop")], tex=CLEAN)
    add(w("necesitar", 558.0) - 0.4, kb(F(37629082980), "in", "doc"), [big("LA IBAN A NECESITAR", 0.0, 0.86, 70), Caption("Balasto nuevo junto a la vía (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("29", 559.6) - 0.4, C("freight", 4, 1.0), [Badge("29 DE OCTUBRE · MAÑANA", 0.1, None), Stamp("TRENES PARADOS", 0.6, RED_, (0.5, 0.3), -5, 90)], tex=CLEAN)
    add(w("curiosos", 563.0) - 0.4, V("mk_556", None, 1.0), [big("CURIOSOS CON EL CELULAR EN ALTO", 0.1, 0.86, 66)], tex=CLEAN)
    add(w("80", 567.4) - 0.6, cus(G17.jacks, mode="lift", t0=-0.4), [big("UN PUENTE DE 80 AÑOS SUBIENDO COMO UN ASCENSOR", 0.0, 0.94, 52, YELLOW)], tex=GFX)
    add(w("margen", 572.0) - 0.6, C("train", 5, 1.0, "dark"), [Darken(0.3), big("Y AHÍ NO HABÍA MARGEN", 0.1, 0.5, 90, YELLOW, "pop")], tex=DARK)
    add(w("anochecer", 573.2) - 0.4, C("freight", 5, 1.0, "dark"), [rich("SI AL ANOCHECER LA VÍA NO ESTABA LISTA, AMTRAK Y LOS TRENES DE CARGA ESPERABAN",
                                                                         ("anochecer,", "esperaban"), 0.1, step=0.06, y=0.84, size=52, maxw=0.9)], tex=CLEAN)
    add(w("debajo", 579.6) - 0.2, cus(G17.jacks, mode="lift", t0=-0.2), tr="zoom", td=0.2, tex=GFX)
    add(w("subir", 585.6) - 0.6, cus(G17.jacks, mode="lift", t0=-1.2), [big("MUY DESPACIO… HASTA GANAR 8 PULGADAS", 0.2, 0.94, 52, YELLOW)], tex=GFX)
    add(w("lápiz", 591.0) - 1.0, cus(G17.pencil, t0=0.1), tr="fade", td=0.15, tex=GFX)
    add(w("imagina", 594.8) - 0.4, cus(G17.jacks, mode="step", t0=0), [big("AHORA IMAGINA LO QUE QUEDABA ARRIBA", 0.1, 0.94, 52)], tex=GFX)
    add(w("escalón", 604.0) - 0.2, kb(F(37182734703), "in", "doc"), [big("UN ESCALÓN ASÍ SACA A UN TREN DE LOS RIELES", 0.0, 0.86, 60, RED_),
                                                               Caption("Vía sobre un puente en obras (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("piedra", 605.8) - 0.6, C("gravel", 0, 6.0), [big("POR ESO LA PIEDRA", 0.0, 0.86, 80, YELLOW, "pop")], tex=CLEAN)
    add(w("máquinas", 608.8) - 0.6, cus(G17.jacks, mode="ballast", t0=0.2), tex=GFX)
    add(w("noche", 614.6) - 0.6, C("night", 4, 1.0, "dark"), [big("ESA MISMA NOCHE YA PASABAN TRENES", 0.1, 0.86, 64)], tex=DARK)
    add(w("trenes", 617.0) - 0.6, Split([C("train", 0, 6.0), C("jam", 2, 1.0)], labels=("TRENES: UNAS HORAS", "LA CALLE: CASI 2 SEMANAS")), tex=CLEAN)
    add(w("noviembre", 621.4) - 0.6, kb(F(49140430272), "r", "doc"), [Badge("5 DE NOVIEMBRE · 10:00", 0.1, None), big("GREGSON STREET VUELVE A ABRIRSE", 0.2, 0.86, 64),
                                                                 Caption("Gregson Street, Durham", "Warren LeMay · CC0", 0.4)], tex=CLEAN)
    add(w("cartel", 627.6) - 0.4, cus(G17.gregson, mode="static", clr=12 + 4 / 12, sign="12' 4\"", t0=-0.6, new_beam=True),
        [big("CARTEL NUEVO: 12 PIES Y 4 PULGADAS", 0.1, 0.12, 60, YELLOW)], tex=GFX)
    add(w("midió", 632.2) - 0.6, cus(G17.gregson, mode="static", clr=12 + 8 / 12, sign="12' 4\"", t0=-0.2, new_beam=True),
        [big("HENN LO MIDIÓ: 12 PIES Y 8 PULGADAS", 0.1, 0.12, 60)], tex=GFX)
    add(w("llamarlo", 638.0) - 0.6, cus(_card, lines=[("HENN LO RENOMBRA", 56, GREY_, 0.34, 0.0), ("11FOOT8 + 8", 190, YELLOW, 0.52, 0.3)]), tr="zoom", td=0.2, tex=GFX)
    add(w("cámaras", 642.8) - 1.0, C("cam", 3, 1.0), [big("Y, POR SI ACASO, NO APAGÓ LAS CÁMARAS", 0.1, 0.86, 60)], tex=CLEAN)
    add(w("internet", 644.6) - 0.4, V("mk_4801", None, 4.0), [big("EN INTERNET, A MÁS DE UNO LE DIO PENA", 0.1, 0.86, 60)], tex=CLEAN)
    add(w("revista", 647.0) - 0.4, cus(_card, lines=[("UNA REVISTA DE AUTOS", 64, GREY_, 0.36, 0.0), ("«UNA COBARDÍA»", 150, YELLOW, 0.52, 0.4),
                                                     ("MEDIO EN BROMA", 50, WHITE, 0.66, 1.2)]), tr="fade", td=0.15, tex=GFX)
    add(w("fans", 652.0) - 0.6, C("crowd", 0, 1.0), [big("EL ABRELATAS TENÍA FANS…", 0.0, 0.12, 64), big("…Y QUERÍAN MÁS LATAS", 1.2, 0.86, 76, YELLOW, "pop")],
        tex=CLEAN)
    add(w("tienda", 655.8) - 0.6, cus(_card, lines=[("UNA TIENDA Y UNA CAMPAÑA", 64, WHITE, 0.32, 0.0), ("«DALE DE COMER", 120, YELLOW, 0.48, 0.5),
                                                    ("AL ABRELATAS»", 120, YELLOW, 0.62, 0.9)]), tr="zoom", td=0.2, tex=GFX)
    add(w("recuerdo", 663.6) - 0.6, kb(F(53219715841), "in", "doc"), [big("Y VENDE PEDAZOS DEL METAL QUE EL PUENTE ARRANCA", 0.1, 0.86, 54),
                                                                    Caption("Metal cortado de un camión encajado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0",
                                                                            0.3)], tex=CLEAN)
    add(w("años", 666.0) - 0.4, C("rec", 0, 6.0), [Counter(0, 70, "MÁS DE {:.0f} MILLONES", "DE REPRODUCCIONES", 0.1, 2.0, (0.5, 0.45), 110)], tex=CLEAN)
    add(w("insiste", 670.6) - 0.6, C("cam", 4, 1.0), [rich("GRABA PARA QUE EL SIGUIENTE SEPA QUE ESE PUENTE EXISTE", ("existe",), 0.4, step=0.07, y=0.84, size=56,
                                                            maxw=0.9)], tex=CLEAN)
    add(w("diferencia", 679.0) - 1.2, cus(G17.gregson, mode="fit", hb=12.3, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True, hit=3.0, v=450),
        [big("PARA MUCHOS: LA DIFERENCIA ENTRE PASAR Y NO PASAR", 0.1, 0.12, 54, GREEN_)], tex=GFX)
    add(w("cerca", 683.0) - 0.6, crash(0, hit=0.4, hb=13.5, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [big("PARA OTROS, NI DE CERCA", 0.0, 0.12, 70, RED_)],
        tex=GFX, post=postshake(6))
    add(w("escondió", 684.8) - 0.6, C("truck", 6, 1.0), [big("LOS CAMIONES MÁS ALTOS IBAN A SEGUIR SIN CABER", 0.1, 0.86, 56)], tex=CLEAN)
    add(w("pregunta", 689.4) - 1.6, kb(F(31047519753), "in", "doc"), [big("LA MISMA PREGUNTA QUE TE HICISTE TÚ AL PRINCIPIO", 0.1, 0.86, 54, YELLOW),
                                                                    Caption("Centro de Durham", "Paul Sableman · CC BY 2.0", 0.3)], tex=CLEAN)

    # ============================== LA RESPUESTA (691.8 - 809.5)
    add(w("aquí", 692.2) - 0.4, *portada("LA RESPUESTA", C("rail", 1, 1.0), "A LA PRIMERA PREGUNTA"), tr="whip_l", td=0.2, tex=CLEAN)
    q1(w("por", 696.6) - 0.1, badge="LA PRIMERA PREGUNTA")
    add(w("porque", 701.2) - 0.1, cus(G17.durham, cams=((0, -78.9095, 35.9988, 1.2), (4.0, -78.9095, 35.9988, 0.9)), hl=("S Gregson St", "N Gregson St", "S Duke St",
                                                                                                                         "N Duke St"),
                                      pins=((0.3, BR, "EL PUENTE", "l", GOLD), (2.4, DK, "UN CRUCE A POCOS PASOS", "r", RED_))),
        [big("LA ALTURA NO LA DECIDÍA EL PUENTE", 0.2, 0.9, 58, YELLOW)], tex=GFX)
    add(w("rampa", 707.8) - 0.6, cus(G17.grade, mode="ramp", t0=0.2), tr="fade", td=0.15, tex=GFX)
    add(w("aquí", 714.4) - 0.2, cus(G17.grade, mode="ok", t0=-3), [big("AQUÍ LA RAMPA ES LA VÍA", 0.0, 0.94, 60, YELLOW)], tex=GFX)
    add(w("duke", 717.6) - 1.0, cus(G17.plan, mode="duke", t0=0.1), [big("DUKE STREET: LA VÍA CRUZA A NIVEL DE LA CALLE", 0.3, 0.06, 52)], tex=GFX)
    add(w("asfalto", 722.6) - 0.8, kb(F(17563546491), "in", "doc"), [big("CON LOS RIELES PEGADOS AL ASFALTO", 0.1, 0.86, 62),
                                                                Caption("Cruce a nivel en Carolina del Norte (otro lugar)", "NCDOT Communications · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("bajar", 724.8) - 0.6, cus(G17.grade, mode="ok", t0=0.0), [big("LA VÍA BAJA DEL PUENTE AL CRUCE", 0.1, 0.94, 56)], tex=GFX)
    add(w("carga", 727.0) - 0.4, C("freight", 6, 1.0), [big("Y UN TREN DE CARGA NO BAJA RAMPAS EMPINADAS", 0.1, 0.86, 58)], tex=CLEAN)
    add(w("joroba", 731.6) - 1.4, C("pov", 1, 8.0), [big("¿HAS PASADO POR UN CRUCE DE TREN CON JOROBA?", 0.1, 0.86, 56), Stamp("¡PUM!", 1.8, YELLOW, (0.5, 0.35), -6, 120)],
        tex=CLEAN, post=postshake(2))
    add(w("máximo", 736.6) - 0.6, cus(G17.grade, mode="ok", t0=-3), [big("8 PULGADAS: LO MÁXIMO QUE AGUANTABA LA PENDIENTE", 0.0, 0.94, 50, YELLOW)], tex=GFX)
    add(w("más", 741.0) - 0.2, cus(G17.grade, mode="hump", t0=0.0), tex=GFX)
    add(w("tráiler", 749.4) - 0.6, cus(G17.truck_heights, t0=0.2, bars=(("PUENTE 2019", 12 + 8 / 12, YELLOW), ("TRÁILER", 13.5, WHITE)),
                                       gap_from=(12 + 8 / 12, 13.5, "UNAS 14 PULGADAS MÁS"), title="PARA UN TRÁILER DE 13 PIES Y MEDIO"), tex=GFX)
    add(w("piedra", 754.6) - 0.8, C("gravel", 1, 7.0), [big("ESO YA NO SE ARREGLA ECHANDO MÁS PIEDRA", 0.1, 0.86, 58)], tex=CLEAN)
    add(w("rehacer", 756.4) - 0.4, cus(G17.durham, cams=((0, -78.905, 35.997, 1.4), (3.4, -78.900, 35.994, 3.4)), hl=(),
                                       labels=((0.4, (-78.8975, 35.9935), "VARIAS MILLAS DE VÍA", 46, GOLD),)), [big("REHACER LA VÍA Y OTROS PUENTES DE DURHAM", 0.2, 0.9, 54)],
        tex=GFX)
    add(w("meses", 760.4) - 0.4, kb(F(16941000424), "in", "doc"), [big("Y CORTAR DURANTE MESES UNA LÍNEA CON TRENES TODOS LOS DÍAS", 0.1, 0.86, 52),
                                                              Caption("Obras en la vía Salisbury–Kannapolis", "NCDOT Communications · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("bajar", 766.4) - 0.6, cus(G17.sewer, t0=0.2), tex=GFX)
    add(w("caro", 771.8) - 0.8, C("works", 2, 4.0), [big("MOVERLO HABRÍA SALIDO MÁS CARO QUE SUBIR EL PUENTE", 0.1, 0.86, 54)], tex=CLEAN)
    add(w("parecía", 775.2) - 0.6, kb(F(2090319512), "in", "doc"), [big("PARECÍA QUE LO HABÍAN SUBIDO POR LOS CAMIONES…", 0.1, 0.86, 56),
                                                               Caption("Mudanza", "Joe Hardy · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("recibieron", 778.8) - 0.8, C("train", 1, 8.0), [rich("…PERO LOS CAMIONES SOLO RECIBIERON LO QUE LA VÍA PODÍA DARLES", ("vía",), 0.1, step=0.07, y=0.84,
                                                                 size=54, maxw=0.9)], tex=CLEAN)
    add(w("8", 782.1) - 0.3, cus(_card, lines=[("8 PULGADAS", 200, YELLOW, 0.45, 0.0), ("NI UNA MÁS", 90, WHITE, 0.62, 0.5)]), tr="zoom", td=0.2, tex=GFX)
    add(w("alturas", 785.6) - 0.6, C("city", 4, 1.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("ESTE CANAL NO TIENE VIGA: AQUÍ CABE CUALQUIERA", 0.2, 0.14, 52,
                                                                                                              YELLOW)], tex=DARK)
    add(w("suscríbete", 789.0) - 0.2, C("night", 0, 5.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("EL BOTÓN ESTÁ JUSTO DEBAJO DEL VIDEO", 0.2, 0.14, 56)],
        tex=DARK)
    add(w("vuelve", 796.4) - 0.4, cus(G17.durham, cams=((0, -78.9101, 35.9993, 1.4), (3.0, -78.9101, 35.9993, 1.0)), hl=("S Gregson St", "N Gregson St"),
                                      pins=((0.2, BR, "GREGSON STREET", "r", GOLD),)), [Badge("NOVIEMBRE DE 2019", 0.2, None)], tex=GFX)
    add(w("puente", 799.2) - 0.2, cus(G17.checklist, t0=0.2), tex=GFX)
    add(w("papel", 804.0) - 0.4, cus(G17.gregson, mode="static", clr=12 + 8 / 12, sign="12' 4\"", t0=-1, new_beam=True, dims=False),
        [big("SOBRE EL PAPEL, NI UNA LATA MÁS", 0.1, 0.12, 64)], tex=GFX)
    add(w("aún", 806.4) - 0.4, crash(0, hit=1.4, hb=13.0, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [big("Y AUN ASÍ…", 0.0, 0.12, 70),
                                                                                                          big("EL ABRELATAS NO HABÍA TERMINADO DE COMER", 1.2, 0.86, 58, YELLOW)],
        tex=GFX, post=postshake(6))

    # ============================== DESPUÉS (809.5 - 1021.2)
    add(w("paz", 810.0) - 0.5, *portada("DESPUÉS", C("truck", 7, 1.0), "2019 – 2026"), tr="whip_l", td=0.2, tex=CLEAN)
    add(w("semanas", 812.4) - 0.6, cus(_card, lines=[("LA PAZ DURÓ", 70, WHITE, 0.38, 0.0), ("3 SEMANAS", 190, YELLOW, 0.54, 0.3)]), tr="fade", td=0.15, tex=GFX)
    add(w("26", 814.4) - 0.4, C("night", 1, 6.0, "doc"), [Badge("26 DE NOVIEMBRE DE 2019", 0.1, None), big("LA VÍSPERA DE ACCIÓN DE GRACIAS", 0.3, 0.86, 64)], tex=DARK)
    add(w("estampó", 818.6) - 0.6, crash(0, hit=0.7, hb=12.8, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [big("CONTRA LA VIGA NUEVA", 0.0, 0.12, 70, YELLOW)],
        tex=GFX, post=postshake(7))
    add(w("ensuciarse", 821.8) - 0.6, C("rec", 0, 9.0), [big("EL CARTEL NUEVO NI ALCANZÓ A ENSUCIARSE", 0.0, 0.12, 58), big("HENN, CLARO, LO TENÍA GRABADO", 1.4, 0.86, 62,
                                                                                                                          YELLOW)], tex=CLEAN)
    add(w("último", 826.8) - 0.6, C("box", 3, 6.0), [big("ESE CAMIÓN NO FUE EL ÚLTIMO", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("enero", 828.0) - 0.4, kb(F(53220223315), "punch", "doc"), [Badge("3 DE ENERO DE 2020", 0.1, None), big("OTRO CAMIÓN DE MUDANZA, OTRO TECHO", 0.3, 0.86, 62),
                                                                    Caption("Camión con el techo abierto (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("bajarse", 833.6) - 0.6, C("cab", 3, 6.0), [big("EL QUE MANEJABA SE BAJA, MIRA EL TECHO…", 0.1, 0.86, 60)], tex=CLEAN)
    add(w("celular", 837.2) - 0.6, V("mk_21605", None, 1.0), [big("…Y SACA EL CELULAR", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("foto", 839.6) - 0.6, C("cam", 5, 1.0), [big("PARA TOMARLE UNA FOTO", 0.0, 0.86, 76, YELLOW, "pop")], tex=CLEAN)
    add(w("racha", 841.0) - 0.6, kb(F(49140255591), "in", "doc"), [big("MESES SIN UN SOLO GOLPE", 0.1, 0.86, 70), Caption("Brightleaf, Durham", "Warren LeMay · CC0", 0.3)],
        tex=CLEAN)
    add(w("dieta", 848.6) - 1.4, cus(G17.gregson, mode="static", clr=12 + 8 / 12, sign="12' 4\"", t0=-1, new_beam=True, dims=False),
        [Stamp("A DIETA", 0.2, YELLOW, (0.27, 0.45), -6, 120), big("ALGUNOS YA LO DABAN POR JUBILADO", 1.4, 0.94, 54)], tex=GFX)
    add(w("septiembre", 850.4) - 0.4, crash(0, hit=0.6, hb=13.4, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [big("EN SEPTIEMBRE VOLVIÓ EL APETITO", 0.0, 0.12, 64, YELLOW)],
        tex=GFX, post=postshake(6))
    add(w("refrigerado", 853.6) - 0.4, cus(G17.tally, t0=0.0, n0=140, n1=157, since="DESDE 2008 · SEPTIEMBRE DE 2020"), tex=GFX)
    add(w("rodante", 858.6) - 0.6, C("truck", 8, 1.0), [big("HASTA UNA CASA RODANTE PERDIÓ SU AIRE ACONDICIONADO", 0.1, 0.86, 54)], tex=CLEAN)
    add(w("febrero", 862.6) - 0.6, cus(_card, lines=[("FEBRERO DE 2023", 120, YELLOW, 0.42, 0.0), ("DE LOS QUE MÁS CUESTA VER", 70, WHITE, 0.58, 0.4)]), tr="zoom", td=0.2,
        tex=GFX)
    add(w("alquiler", 866.8) - 0.4, cus(G17.plan, mode="run", t0=-0.6, cross_t=2.2), [big("SALTA EL LÁSER · CARTEL · SEMÁFORO EN ROJO", 0.6, 0.06, 52)], tex=GFX)
    add(w("frena", 872.0) - 0.6, C("pov", 2, 1.0), [big("EL CAMIÓN NO FRENA", 0.0, 0.86, 80, RED_, "pop")], tex=CLEAN)
    add(w("cruza", 872.8) - 0.2, crash(0, hit=2.6, hb=13.0, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True, through=True, v=620),
        [big("CRUZA CON EL ROJO Y ENTRA SIN BAJAR LA VELOCIDAD", 0.0, 0.12, 54)], tex=GFX, post=postshake(8))
    add(w("despedido", 881.0) - 0.6, crash(0, hit=-0.8, hb=13.0, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True, through=True, v=620),
        [big("EL TECHO SALE DESPEDIDO…", 0.0, 0.12, 64), big("…Y EL CAMIÓN SIGUE COMO SI NADA", 1.6, 0.86, 64, YELLOW)], tex=GFX, post=postshake(4))
    add(w("metal", 886.4) - 0.6, kb(F(53219715841), "in", "doc"), [big("LA CALLE, SEMBRADA DE METAL", 0.1, 0.86, 66),
                                                                 Caption("Metal cortado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("decenas", 888.6) - 0.6, C("cam", 6, 1.0), [big("ESCENAS ASÍ, POR DECENAS", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("sistema", 892.6) - 0.6, cus(G17.checklist, t0=0.1, items=("LÁSER", "CARTEL LUMINOSO", "SEMÁFORO EN ROJO"), title="TODO FUNCIONÓ COMO ESTABA PENSADO",
                                       foot="SOLO FALTABA QUE ALGUIEN LO MIRARA"), tex=GFX)
    add(w("misterio", 898.4) - 0.8, C("night", 2, 7.0, "dark"), [Darken(0.5), big("SI TODO FUNCIONA…", 0.1, 0.4, 90, WHITE), big("¿POR QUÉ SIGUEN ENTRANDO?", 1.2, 0.56, 100,
                                                                                                                                   YELLOW, "pop")], tr="glitch", td=0.2,
        tex=DARK)
    add(w("vergüenza", 904.4) - 1.0, C("jam", 0, 6.0), [big("A VECES TRAE ALGO MÁS QUE VERGÜENZA", 0.1, 0.86, 60)], tex=CLEAN)
    add(w("pico", 908.6) - 0.6, kb(F(4655736933), "in", "doc"), [Badge("HORA PICO", 0.1, None), big("MEDIA CALLE CORTADA", 0.3, 0.86, 70),
                                                            Caption("Centro de Durham", "John Buie · CC BY 2.0", 0.4)], tex=CLEAN)
    add(w("claxon", 911.6) - 0.6, C("jam", 1, 6.0), [big("UNA FILA DE CARROS TOCANDO EL CLAXON", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("grúa", 913.4) - 0.6, kb(F(53220160158), "in", "doc"), [big("MIENTRAS LLEGA LA GRÚA", 0.0, 0.86, 70, YELLOW),
                                                                Caption("Grúa (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("mayo", 914.8) - 0.4, V("fp_6357298", None, 12.0), [Badge("MAYO DE 2024", 0.1, None), big("UN CAMIÓN DE ALQUILER, DE LOS QUE SE ALQUILAN POR DÍAS", 0.3, 0.86, 56)],
        tex=CLEAN)
    add(w("siempre", 919.6) - 0.6, C("box", 5, 3.0), [big("Y NO SIEMPRE SON MUDANZAS", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("reparto", 921.8) - 0.6, V("mk_31346", None, 1.0), [big("CAMIONES DE REPARTO CON PRISA", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("rodantes", 923.0) - 0.4, C("truck", 9, 1.0), [big("CASAS RODANTES DE JUBILADOS DE VACACIONES", 0.0, 0.86, 58)], tex=CLEAN)
    add(w("distingue", 926.0) - 1.0, crash(0, hit=0.4, hb=12.9, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [big("EL PUENTE NO DISTINGUE", 0.0, 0.12, 76, YELLOW)],
        tex=GFX, post=postshake(6))
    add(w("según", 929.0) - 0.2, cus(G17.bars2, t0=0.2), tex=GFX)
    add(w("explicación", 933.6) - 0.8, V("fp_3310263", None, 3.0), [big("HENN TIENE OTRA EXPLICACIÓN", 0.1, 0.86, 66, YELLOW)], tex=CLEAN)
    add(w("cuatro", 938.5) - 0.4, cus(G17.fewer, t0=-0.6), tr="fade", td=0.15, tex=GFX)
    add(w("menos", 941.8) - 0.2, C("moving", 0, 8.0), [big("MENOS MUDANZAS PASANDO, MENOS TECHOS ABIERTOS", 0.1, 0.86, 56)], tex=CLEAN)
    add(w("mejorado", 946.4) - 0.6, Split([cus(G17.gregson, mode="static", clr=12 + 8 / 12, sign="12' 4\"", t0=-1, new_beam=True, dims=False), C("city", 2, 6.0)],
                                          labels=("EL PUENTE: UN POCO", "LA CALLE: MUCHO MÁS")), tex=CLEAN)
    add(w("junio", 948.6) - 0.4, cus(G17.tally, t0=0.0, n0=157, n1=183, since="JUNIO DE 2024 · UNO AL MES DESDE 2008"), tex=GFX)
    add(w("agosto", 955.4) - 0.4, kb(F(53220098949), "punch", "doc"), [Badge("AGOSTO DE 2024", 0.1, None), big("UN CAMIÓN REFRIGERADO, ENCAJADO", 0.3, 0.86, 66),
                                                                     Caption("Camión encajado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", 0.3)],
        tex=CLEAN)
    add(w("chirrido", 959.6) - 0.6, kb(F(53219715841), "punch", "doc"), [big("EL CHIRRIDO SE OYÓ EN TODA LA CUADRA", 0.1, 0.86, 62)], tex=CLEAN, post=postshake(2))
    add(w("boxeo", 964.4) - 0.8, C("boxing", 0, 1.0), [big("UN TITULAR DE BOXEO", 0.0, 0.12, 66)], tex=CLEAN)
    add(w("invicto", 967.4) - 0.6, C("boxing", 1, 1.0), [big("EL ABRELATAS CERRÓ 2025 INVICTO", 0.0, 0.86, 76, YELLOW, "pop")], tex=CLEAN)
    add(w("mayo", 970.0) - 0.4, crash(0, hit=0.7, hb=12.7, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [Badge("MAYO DE 2026", 0.1, None)], tex=GFX, post=postshake(6))
    add(w("ronda", 973.6) - 0.6, cus(G17.tally, t0=0.0, n0=183, n1=190, since="HOY: CASI 190"), tex=GFX)
    add(w("trabajas", 977.8) - 0.3, kb(F(49161417406), "in", "doc"), [big("EN LAS OFICINAS DE ENFRENTE YA NI LEVANTAN LA VISTA", 0.1, 0.86, 54),
                                                                Caption("Oficinas en un antiguo edificio de tabaco, Durham", "Warren LeMay · CC0", 0.3)], tex=CLEAN)
    add(w("extraño", 982.2) - 0.6, kb(F(24504390946), "in", "doc"), [big("LO EXTRAÑO SERÍA QUE DEJARA DE SONAR", 0.0, 0.86, 64, YELLOW),
                                                                Caption("Durham de noche", "Jed Record · CC BY 2.0", 0.3)], tex=DARK)
    add(w("cámaras", 986.4) - 0.8, C("cam", 0, 6.0), [big("HENN YA HA CAMBIADO DE CÁMARAS", 0.0, 0.86, 66)], tex=CLEAN)
    add(w("mismo", 989.6) - 1.0, kb(F(5415537575), "in", "doc"), [big("EL PUENTE SIGUE SIENDO EL MISMO", 0.1, 0.86, 70, YELLOW),
                                                                Caption("Locomotora de Norfolk Southern", "Ildar Sagdejev · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("peor", 991.6) - 0.6, C("highway", 0, 1.0), [big("Y DURHAM NI SIQUIERA ES EL PEOR CASO", 0.0, 0.86, 62)], tex=CLEAN)
    add(w("houston", 994.6) - 0.2, mp("cr_us", [(0, -88.0, 33.0, 1.6), (2.4, -95.4, 29.9, 2.4)], [dict(type="pin", at="pa_houston", t0=0.4, label="HOUSTON", side="r",
                                                                                                      box=True, size=44),
                                                                                                 dict(type="pin", at="pa_durham", t0=0.1, label="DURHAM", side="r", box=True,
                                                                                                      size=34)]),
        [Badge("INTERESTATAL 10", 0.6, None)], tr="zoom", td=0.2, tex=GFX)
    add(w("pies", 997.8) - 0.8, cus(G17.houston, t0=0.2), tex=GFX)
    add(w("72", 1004.8) - 1.0, L("27997", C("highway", 1), "Autopistas de Houston, 2014 · Carol M. Highsmith · " + CAP_LOC),
        [Counter(0, 72, "{:.0f} GOLPES", "SOLO EN 2025", 0.2, 1.4, (0.5, 0.42), 120)], tex=CLEAN)
    add(w("previsto", 1008.2) - 0.6, C("works", 0, 6.0), [big("YA ESTÁ PREVISTO DEMOLERLO", 0.0, 0.86, 70)], tex=CLEAN)
    add(w("muchísimos", 1009.6) - 0.6, C("highway", 2, 1.0), [big("POR AHÍ PASAN MUCHÍSIMOS MÁS CAMIONES", 0.1, 0.86, 62)], tex=CLEAN)
    add(w("cargas", 1012.6) - 0.4, C("truck", 0, 8.0), [big("Y MUCHOS YA SE PASAN DE LA ALTURA PERMITIDA", 0.1, 0.86, 58)], tex=CLEAN)
    add(w("durham", 1013.6) - 0.1, kb(F(54175560409), "in", "doc"), [big("EN DURHAM, LA RAZÓN ES OTRA", 0.1, 0.86, 70, YELLOW),
                                                                   Caption("Cartel de gálibo (otro lugar)", "webriprob · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("vista", 1017.6) - 0.6, C("pov", 3, 6.0), [big("Y LLEVA AÑOS A LA VISTA DE CUALQUIERA", 0.1, 0.86, 62)], tex=CLEAN)

    # ============================== CONCLUSIÓN (1021.2 - end)
    q2(w("queda", 1021.4) - 0.2, badge="LA GRAN PREGUNTA")
    add(w("porque", 1029.2) - 0.1, cus(G17.gap, t0=0.4), tr="fade", td=0.15, tex=GFX)
    add(w("cartel", 1038.6) - 0.4, crash(0, hit=2.4, hb=14.0, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True),
        [Stamp("100 % LEGAL", 0.3, GREEN_, (0.3, 0.3), -6, 80), big("POR ESE HUECO ENTRA CUALQUIERA", 1.8, 0.12, 60, YELLOW)], tex=GFX, post=postshake(6))
    add(w("letra", 1048.0) - 0.8, C("works", 1, 6.0), [big("LA MISMA LEY TIENE SU LETRA CHICA", 0.1, 0.86, 64)], tex=CLEAN)
    add(w("tuya", 1053.8) - 2.6, cus(_card, lines=[("SI TU CAMIÓN PASA DE 12' 6\"", 74, WHITE, 0.36, 0.0), ("Y SE LLEVA UN PUENTE…", 74, WHITE, 0.48, 0.5),
                                                   ("LA CULPA ES TUYA", 140, RED_, 0.64, 1.4)]), tr="fade", td=0.15, tex=GFX)
    add(w("deja", 1055.0) - 0.4, C("truck", 1, 8.0), [big("TE DEJA SALIR A LA CARRETERA…", 0.0, 0.12, 64), big("…PERO EL RIESGO LO PAGAS TÚ", 1.6, 0.86, 70, YELLOW)],
        tex=CLEAN)
    add(w("cabeza", 1060.0) - 0.6, C("cab", 4, 6.0), [big("Y TU CABEZA NO TE AVISA", 0.0, 0.86, 76)], tex=CLEAN)
    add(w("alquila", 1062.4) - 0.6, C("moving", 1, 8.0), [big("UNA COSTUMBRE DE TODA LA VIDA", 0.6, 0.86, 64)], tex=CLEAN)
    add(w("cartel", 1067.8) - 0.4, cus(G17.led_sign, on_t=-5, count=True, sub="UN CARTEL EN INGLÉS · 50 SEGUNDOS"), tex=GFX)
    add(w("estrellándose", 1071.6) - 0.4, C("pov", 4, 8.0), [rich("LOS QUE SIGUEN ESTRELLÁNDOSE NUNCA TUVIERON QUE FIJARSE EN LA ALTURA", ("altura",), 0.1, step=0.06,
                                                                y=0.84, size=54, maxw=0.9)], tex=CLEAN)
    add(w("letra", 1075.8) - 0.6, C("night", 4, 6.0, "dark"), [Darken(0.5), FnOverlay(G2.subscribe), big("AQUÍ NO HAY LETRA CHICA", 0.1, 0.14, 62, YELLOW),
                                                                big("NADIE TE VA A COBRAR EL TECHO", w("nadie", 1078.4) - 1075.2, 0.26, 56, WHITE, "pop")], tex=DARK)
    add(w("1849", 1080.4) - 1.0, kb(F(22679825897), "out", "archival"), [Badge("1849", 0.1, None), big("DURHAM NACIÓ ALREDEDOR DE UNA PARADA DE TREN", 0.2, 0.86, 56),
                                                                        Caption("Union Station, Durham (postal)", "UNC Libraries Commons · dominio público", 0.4)], tex=ARCH)
    add(w("siglos", 1084.6) - 0.4, kb(F(28555428251), "in", "doc"), [big("EL TREN SIGUE TENIENDO LA ÚLTIMA PALABRA", 0.1, 0.86, 62, YELLOW),
                                                               Caption("Tren Piedmont en Carolina del Norte", "NCDOT Communications · CC BY 2.0", 0.3)], tex=CLEAN)
    add(w("arriba", 1088.0) - 0.2, cus(G17.gregson, mode="static", clr=12 + 8 / 12, sign="12' 4\"", t0=-1, new_beam=True, dims=False, train_t=0.6),
        [big("ARRIBA, LOS TRENES NI SE ENTERAN", 0.1, 0.12, 64)], tex=GFX)
    add(w("abajo", 1092.8) - 0.2, crash(0, hit=0.8, hb=13.0, clr=12 + 8 / 12, sign="12' 4\"", new_beam=True), [big("ABAJO, EL ABRELATAS SIGUE COMIENDO", 0.0, 0.12, 62,
                                                                                                                  YELLOW)], tex=GFX, post=postshake(7))
    add(w("toca", 1095.6) - 0.6, C("night", 0, 1.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿DE QUIÉN ES LA CULPA?",
                                                                                      line2="¿DEL QUE NO LEYÓ EL CARTEL… O DEL ESTADO QUE DEJA AHÍ EL PUENTE?",
                                                                                      cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)
    # ------------------------------------------------------------ photos that split the longer diagrams (photo/video balance)
    def P(t, img, txt, cap, sub, m="in", g="doc", col=WHITE, size=62):
        add(t, kb(img, m, g), [big(txt, 0.1, 0.86, size, col), Caption(cap, sub, 0.3)], tex=ARCH if g == "archival" else CLEAN)

    def PL(t, lid, txt, cap, col=WHITE, size=54):
        add(t, L(lid, C("city", 0), cap + " · " + CAP_LOC), [big(txt, 0.1, 0.065, size, col)], tex=ARCH)

    P(w("metros", 74.0) - 0.4, F(5179865063), "UNOS 3,5 METROS", "Puente bajo de ferrocarril en Carolina del Norte (otro lugar)", "Donald Lee Pardue · CC BY 2.0", "l")
    P(w("televisión", 118.0) - 0.4, F(31018065664), "LO EXPLICÓ EN LA TELEVISIÓN LOCAL", "Centro de Durham", "Paul Sableman · CC BY 2.0")
    PL(w("escudo", 259.6) - 0.6, "4a55039", "UNA VIGA QUE HACE DE ESCUDO", "Paso bajo la vía, hacia 1895")
    P(w("rayones", 278.4) - 0.4, F(4133589069), "CADA RAYÓN, UN CAMIÓN QUE NO CUPO", "Un camión que pasó justo (otro lugar)", "VIUDeepBay · CC BY 2.0", "r")
    PL(w("equipo", 312.8) - 0.4, "8d15632", "UN EQUIPO DE MÁS DE 200.000 DÓLARES", "Camión del Ejército, Detroit, 1943 · OWI")
    P(w("arrastrándose", 340.6) - 0.8, F(53218839687), "Y SALE ARRASTRÁNDOSE POR DONDE ENTRÓ", "Rescate de un camión encajado (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0")
    PL(w("colchón", 371.6) - 0.6, "8c32308", "ESE COLCHÓN NO SERVÍA DE NADA", "Paso bajo la vía, Klamath Falls, 1942 · FSA")
    P(w("centro", 484.4) - 0.4, F(49140504602), "UNA CALLE MÁS DEL CENTRO", "Gregson Street, Durham", "Warren LeMay · CC0", "r")
    P(w("videos", 532.6) - 0.6, F(31860798625), "LOS DOS CHOQUES QUEDARON EN VIDEO", "Centro de Durham", "Paul Sableman · CC BY 2.0")
    PL(w("toneladas", 583.4) - 1.0, "8b14966", "12 GATOS · 55 TONELADAS CADA UNO", "Obras de un paso bajo la vía, Maryland, 1936 · FSA", YELLOW)
    P(w("baja", 600.0) - 0.4, F(28555428251), "Y A CADA LADO, UNA VÍA MÁS BAJA", "Tren Piedmont en Carolina del Norte", "NCDOT Communications · CC BY 2.0")
    P(w("centro", 634.6) - 0.4, F(49140504602), "12' 8\" EN EL CENTRO DE LA CALLE", "Gregson Street, Durham", "Warren LeMay · CC0", "l", col=YELLOW)
    P(w("broma", 649.6) - 0.3, F(4133589069), "«UNA COBARDÍA», MEDIO EN BROMA", "Un camión que pasa justo (otro lugar)", "VIUDeepBay · CC BY 2.0", "l")
    P(w("nombre", 660.4) - 0.4, F(49160927798), "«DALE DE COMER AL ABRELATAS»", "Durham", "Warren LeMay · CC0", "in", col=YELLOW)
    P(w("joroba", 744.2) - 0.4, F(31753615781), "LOS CARROS BAJOS ROZARÍAN AL PASAR", "Centro de Durham", "Paul Sableman · CC BY 2.0", "r")
    P(w("siglo", 770.8) - 0.6, F(22477126513), "UN COLECTOR DE HACE CASI UN SIGLO", "Durham, postal antigua", "UNC Libraries Commons · dominio público", "in", "archival")
    P(w("pandemia", 935.0) - 0.4, F(31029514084), "LA PANDEMIA", "Centro de Durham", "Paul Sableman · CC BY 2.0")
    PL(w("autopista", 936.6) - 0.3, "12857", "Y UNA AUTOPISTA NUEVA", "Katy Freeway, Houston · Carol M. Highsmith")
    P(w("mes", 953.0) - 0.6, F(51284215910), "MÁS O MENOS UNO AL MES DESDE 2008", "Durham", "Discover Durham · CC BY 2.0")
    PL(w("2025", 1003.4) - 0.2, "28063", "SOLO EN 2025: 72 GOLPES", "Houston, 2014 · Carol M. Highsmith", YELLOW)
    add(w("permiso", 1037.4) - 1.0, V("mk_2741", None, 0.5), [big("HASTA 14 PIES SIN PEDIR PERMISO", 0.1, 0.86, 66, YELLOW)], tex=CLEAN)
    P(w("hueco", 1043.4) - 0.6, F(2676371974), "UN CAMIÓN PERFECTAMENTE LEGAL", "Camión de mudanza", "Jarrod Lombardo · CC BY 2.0", "r", col=YELLOW)
    P(w("1849", 1080.4) + 2.0, F(23084822272), "UNA PARADA DE TREN", "Union Station, Durham (postal)", "UNC Libraries Commons · dominio público", "in", "archival")
    P(w("supermercado", 493.0) - 3.0, F(31047519753), "EL MISMO MAPA QUE PARA IR AL SUPERMERCADO", "Centro de Durham", "Paul Sableman · CC BY 2.0")
    P(w("tierra", 227.4) - 0.4, F(22679825897), "LA VÍA Y HASTA LA TIERRA QUE PISAN", "Union Station, Durham (postal)", "UNC Libraries Commons · dominio público", "r", "archival")
    PL(w("mayoría", 451.2) - 0.4, "8c28547", "PERO SON LA MAYORÍA", "Autos ante un semáforo, Detroit, 1942 · FSA/OWI", GREEN_)
    P(w("justo", 549.4) - 0.2, F(17375363208), "CERRADA JUSTO DEBAJO DEL PUENTE", "Calle en obras (otro lugar)", "NCDOT Communications · CC BY 2.0")
    P(w("balasto", 612.0) - 0.4, F(17537290606), "BALASTO NUEVO HASTA EMPAREJAR LA VÍA", "Máquina de vía en Carolina del Norte", "NCDOT Communications · CC BY 2.0", "r", col=YELLOW)
    P(w("viga", 801.6) - 0.3, F(37182742253), "Y UNA VIGA RECIÉN PUESTA", "Viga nueva (otro lugar)", "Metropolitan Transportation Authority · CC BY 2.0", "l")
    add(w("acostumbre", 420.0) - 0.6, C("night", 5, 2.0, "dark"), [big("PARA QUE NADIE SE ACOSTUMBRE A VERLO ENCENDIDO", 0.0, 0.86, 56)], tex=DARK)
    add(w("piso", 710.4) - 0.2, C("bridge", 2, 1.0), [big("SI SUBES EL PISO DE ARRIBA…", 0.0, 0.86, 64)], tex=CLEAN)
    add(w("empezar", 712.6) - 0.3, cus(G17.grade, mode="ramp", t0=-0.6), tex=GFX)
    P(w("abrirse", 625.0) + 1.2, F(5005870699), "LA CALLE, ABIERTA OTRA VEZ", "Centro de Durham", "angelo Yap · CC BY 2.0")
    P(w("ingenioso", 397.4) + 0.2, F(17563546491), "", "Cruce con señales (otro lugar)", "NCDOT Communications · CC BY 2.0") if False else None
    P(w("siguiente", 674.6) - 0.6, F(5885083255), "PARA QUE EL SIGUIENTE SEPA QUE ESE PUENTE EXISTE", "Durham, postal antigua", "Steve Shook · CC BY 2.0", "in", "archival", YELLOW, 54)
    PL(w("rojas", 469.4) - 0.6, "8b37439", "TRES PALABRAS EN LUCES ROJAS", "Noche de lluvia en Washington, 1942 · FSA/OWI")
    add(w("2019", 11.0) - 0.3, C("city", 3, 1.0), [Badge("2019", 0.1, None), big("EN 2019", 0.1, 0.86, 90, YELLOW, "pop")], tex=CLEAN)
    add(w("cambiando", 49.2) - 0.4, C("moving", 6, 1.0), [big("ALGUIEN QUE SE ESTÁ CAMBIANDO DE CASA", 0.0, 0.86, 66, YELLOW)], tex=CLEAN)
    add(w("responsable", 114.8) - 0.2, V("fp_3310292", None, 4.0), [big("UN RESPONSABLE DEL DEPARTAMENTO DE TRANSPORTE", 0.1, 0.86, 56)], tex=CLEAN)
    return _declutter(S)

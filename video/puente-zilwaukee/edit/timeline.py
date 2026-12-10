"""The edit: every shot of the Zilwaukee Bridge video, synced to the voice-over (times in seconds)."""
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
import maps as M
from engine import RED, ROOT, WHITE, YELLOW, ease_out, prog
from gfx import (Badge, BigText, Callout, Caption, Counter, Custom, Darken, Flash, FnOverlay, Framed, LowerThird, Rich,
                 Solid, Split, Stamp, Still, Video)
from render import Shot
import words

TOTAL = 1056.73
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
# ------------------------------------------------------------------ Zilwaukee Bridge specifics
import json

F = lambda i: f"f_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
CAP_LOC = "Library of Congress"
OTRO = "otro lugar"
ILU = "Imagen ilustrativa"
SF = "Saginaw Future Inc. · CC BY 2.0"
DANE = "Dane · CC BY 2.0"
CHAN = "Chris Chan · CC BY 2.0"
ASH = "Ashtabula Archive · marca de dominio público"
NPSV = ("Imagen ilustrativa · Servicio de Parques Nacionales", "NPS · obra del gobierno de EE. UU.")
HS = "Carol M. Highsmith · " + CAP_LOC
FSA = "Farm Security Administration, 1941 · " + CAP_LOC
HAER = "HAER · " + CAP_LOC

_MAPZ = os.path.join(ROOT, "assets", "map", "zw")


def _ll(name):
    with open(os.path.join(_MAPZ, name)) as f:
        return [tuple(p) for p in json.load(f)]


I75US, RIVER, I75SAG, I675 = _ll("i75_us.json"), _ll("river.json"), _ll("i75_sag.json"), _ll("i675_sag.json")
RIVER_UP = RIVER[::-1]  # from the bay up to Saginaw

_WMREG = {}


def WMC(name):
    """On-screen credit line for a Wikimedia picture (author · licence) from the download registry."""
    if not _WMREG:
        try:
            with open(os.path.join(ROOT, "work", "wm_reg.json")) as f:
                _WMREG.update(json.load(f))
        except OSError:
            pass
    r = _WMREG.get(f"w_{name}.jpg")
    if not r:
        return WM
    lic = r.get("license", "")
    if lic.lower() in ("public domain", "pd", "pdm", "public domain mark"):
        lic = "dominio público"
    art = re.sub(r"<[^>]+>", "", r.get("artist", ""))
    art = re.sub(r"\s*\(.*?\)", "", art).strip()
    art = art if art and len(art) < 40 and "unknown" not in art.lower() else "Wikimedia Commons"
    return f"{art} · {lic}"


def Wp(name, fb):
    """Wikimedia picture w_<name>.jpg if downloaded, else the fallback file name."""
    return f"w_{name}.jpg" if has(f"w_{name}.jpg") else fb


POOL = {
    "ship": ["dv_tug3", "dv_tug2", "dv_aer2", "dv_tug4", "dv_aer3", "dv_tug1", "dv_aer6", "dv_tug5", "dv_aer4"],
    "bridge": ["mk_100335", "mk_100339", "mk_100338", "mk_100340", "mk_100226", "mk_100215", "mk_100223", "mk_100217", "mk_100221",
               "mk_1948", "mk_49859"],
    "hwy": ["mk_611", "mk_49853", "mk_49820", "mk_506", "mk_49819", "mk_49818", "mk_42364", "mk_52006", "mk_49857", "mk_100631"],
    "night": ["mk_43293", "mk_42045", "np_stars", "dv_nightwork1", "np_nightlake", "np_dusk", "np_moon", "dv_nightwork2"],
    "jam": ["mk_3304", "mk_611", "mk_49820"],
    "bascule": ["dv_bas_up", "dv_bas_open1", "dv_bas_open2", "dv_bas_low", "dv_bas_pass"],
    "build": ["dv_con1", "dv_con6", "dv_con2", "mk_2010", "dv_con3", "dv_crane1", "dv_con5", "dv_maf1"],
    "crane": ["mk_2010", "dv_con1", "dv_crane2", "dv_con6", "dv_crane1", "dv_crane3"],
    "cranenight": ["dv_nightwork1", "dv_nightwork2", "mk_42045"],
    "concrete": ["dv_con2", "dv_con4", "dv_con5", "dv_con3", "mk_39943"],
    "work": ["mk_4125", "dv_con2", "dv_crane2", "dv_con3", "mk_39943", "dv_maf2"],
    "drill": ["mk_2248", "dv_con4", "mk_4125"],
    "docs": ["mk_1439", "u_snNHKZ-mGfE", "u_3CLPBgNuX40", "u_fteR0e2BzKo", "u_81ikZZG7_AA", "u_tQQ4BwN_UFs", "u_-FPFq_trr2Y",
             "u_8DEDp6S93Po", "mk_49859"],
    "money": ["u_WFvvQj48KeA", "u_8lnbXtxFGZw", "u_XG88BYDSDZA"],
    "police": ["u_ffH_GkINfyY", "u_b8RvR4kAG1c", "mk_43293"],
    "industry": ["mk_4320", "dv_maf1", "dv_maf3"],
    "field": ["mk_41397", "mk_41549", "mk_2797"],
    "ice": ["np_ice_lake", "np_ice_shelf", "np_ice_wave", "dv_wriver1"],
    "river": ["np_dusk_river", "dv_riv1", "mk_49859", "dv_wriver2", "dv_riv2", "dv_aer7", "dv_barge_far"],
    "snow": ["np_snow_road1", "dv_plow2", "np_snow_road2", "np_w_farm", "np_snow_barn", "dv_plow1", "np_snow_curve", "mk_3310",
             "np_w_forest", "mk_3397", "dv_snowsun", "mk_3325", "np_w_pine"],
    "north": ["np_kayak1", "np_pw2", "np_smi_dune", "np_dune_sun1", "np_pw3", "np_smi_forest", "np_pof_coast", 
              "np_dune_ridge", "np_pw5", "np_kayak2", "np_smi_shore", "np_pw4", "np_dune_sun2", "np_smi_a3", "np_dune_sun3", "np_pw6",
              "np_dune_edge", "np_smi_a4", "np_pw1", "np_pw7", "np_w_dune"],
}
# clips that need an on-screen note (other place / other time); first matching prefix wins
NOTE = [("dv_bas", "Imagen ilustrativa · otro puente · NASA"), ("dv_", "Imagen ilustrativa · NASA"), ("np_", NPSV[0])]
_KBM = ("in", "l", "out", "r", "up", "punch", "down")


def _avail(n):
    if n.startswith("u_"):
        return os.path.exists(os.path.join(IMG, n + ".jpg"))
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


def _notes(S):
    """Clips from other bridges or parks get a small 'imagen ilustrativa' line unless the shot already has one."""
    from gfx import Caption
    for sh in S:
        b = sh.base
        p = os.path.basename(getattr(b, "path", "") or "")
        if not isinstance(b, Clip) or any(isinstance(o, Caption) for o in sh.ov):
            continue
        # question cards, CTA cards and plain night sky: no note (nothing recognisable on screen)
        if p.startswith("np_stars") or any(type(o).__name__ in ("Rich", "FnOverlay") for o in sh.ov):
            continue
        for pre, txt in NOTE:
            if p.startswith(pre):
                sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                break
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

    def q1(t0, base=None, badge="PREGUNTA 1"):
        add(t0, base or C("night", 0, 0.5, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Qué hizo torcerse a ese puente en plena noche?", ("torcerse", "noche?"), size=76), tr="glitch", td=0.3, tex=DARK)

    def q2(t0, base=None, badge="PREGUNTA 2"):
        add(t0, base or C("docs", 4, 1.0, "dark"), [Darken(0.6), Badge(badge, 0.2, None)] +
            question("¿Y quién tenía que haberlo visto venir?", ("quién", "venir?"), size=80), tr="glitch", td=0.3, tex=DARK)

    def paper(t, head, date, lines, src="RECREACIÓN"):
        G(t, G20.paper, head=head, date=date, lines=lines, src=src)

    GAO = "OFICINA DE AUDITORÍA DEL CONGRESO"

    # ============================== INTRO (0 - 56): a cut every 1.5-3 s, mostly video
    Vt(0.0, C("bridge", 0, 0.0), "", extra=[rich("IMAGINA UN PUENTE QUE SE DOBLA…", ("dobla…",), 0.15, step=0.08, y=0.84, size=74, maxw=0.86)])
    Vt(w("antes", 2.2) - 0.2, C("hwy", 0, 1.0), "ANTES DE LLEVAR UN SOLO AUTO", size=66, tr="whip_l")
    add(w("Michigan", 3.84) - 0.3, mp("zw_us", [(0, -90.0, 37.0, 0.66), (3.4, -84.6, 43.4, 1.15)],
                                       [dict(type="state", name="Michigan", t0=0.3, color=YELLOW, width=3),
                                        dict(type="route", ll=I75US, t0=0.6, draw=2.4, color=YELLOW, width=6),
                                        dict(type="pin", at="zw_bridge", t0=2.2, label="I-75 · MICHIGAN", side="r", box=True, size=40)]),
        [Badge("CAMINO DEL NORTE", 0.5, None)], tr="zoom", td=0.2, tex=GFX)
    P(w("carretera", 7.48) - 0.2, "w_zw_pano1.jpg", "LA CARRETERA SE LEVANTA DE GOLPE", m="l", size=64)
    G(w("125", 8.92) + 0.4, G21.profile, mode="height")
    Vt(w("planas", 13.0) - 0.9, C("field", 0, 0.0), "EN UNA DE LAS ZONAS MÁS PLANAS DEL ESTADO", size=58)
    Vt(w("cargueros", 14.96) - 0.7, C("ship", 0, 0.0), "ABAJO PASAN CARGUEROS", size=70)
    Vt(w("noche", 16.6) - 0.5, C("cranenight", 0, 0.0, "dark"), "UNA NOCHE DE AGOSTO DE 1982", col=YELLOW, size=70, tex=DARK)
    Vt(w("medias", 18.9) - 1.0, C("build", 0, 2.0), "CON LA OBRA A MEDIAS", size=70)
    G(w("300", 19.4) - 0.5, G21.span, mode="tilt", t0=-0.3)
    Vt(w("extremo", 24.3) - 0.3, C("night", 0, 0.0, "dark"), "UN EXTREMO CAYÓ MÁS DE 5 PIES", col=RED_, size=72, tex=DARK)
    Vt(w("otro", 25.8) - 0.1, C("crane", 0, 0.0), "EL OTRO SE LEVANTÓ EN EL AIRE", size=70, tr="whip_l")
    P(w("caerse", 28.2) - 0.6, F(4330383567), "NO LLEGÓ A CAERSE", "El puente Zilwaukee, hoy", SF, m="punch", size=76)
    Vt(w("cuatro", 30.2) - 0.4, C("hwy", 1, 0.0), "", extra=[Darken(0.4), Counter(0, 4, "{:.0f} AÑOS", "DE RETRASO", 0.0, 0.7, (0.5, 0.44), 150)])
    Vt(w("Costó", 32.3) - 0.1, C("money", 0, 0.0), "", extra=[Darken(0.4), Counter(0, 40, "+{:.0f} M$", "CASI 40 MILLONES DE MÁS", 0.0, 0.8, (0.5, 0.44), 150)])
    Vt(w("estado", 34.4) - 0.2, C("docs", 0, 0.0), "EL ESTADO PAGÓ PARA QUITARSE DE ENCIMA AL CONSTRUCTOR", size=50)
    Vt(w("raro", 38.6) - 0.5, C("docs", 1, 0.0, "dark"), "LO MÁS RARO NO SALIÓ EN LOS PERIÓDICOS…", size=56, tex=DARK)
    Vt(w("informe", 40.6) - 0.4, C("docs", 2, 0.0), "", extra=[rich("…SINO EN UN INFORME QUE CASI NADIE LEYÓ", ("informe", "nadie"), 0.05, step=0.08, y=0.84, size=62)])
    add(w("llaman", 42.8) - 0.2, kb("w_zw_pano2.jpg", "l", "doc"),
        [Darken(0.35, 0.0, 0.2), BigText("EL PUENTE ZILWAUKEE", "serif", 118, WHITE, (0.5, 0.5), 0.1, None, "up"),
         FnOverlay(_underline, y=0.6, t0=0.3), Caption("Chris Rycroft · CC BY 2.0", None, 0.4)], tr="flash", td=0.2, tex=CLEAN)
    Vt(w("Todo", 44.5) - 0.1, C("crane", 1, 0.0), "TODO LO QUE SE SUBÍA SE PESABA…", size=64)
    Vt(w("aprobaba", 46.9) - 0.4, C("docs", 3, 0.0), "", extra=[Stamp("APROBADO", 0.2, (80, 200, 110), (0.5, 0.48), -10, 130)])
    G(w("torció", 49.2) - 0.7, G21.span, mode="tilt", t0=-1.2)
    q1(w("Qué", 50.6) - 0.1, base=C("night", 2, 0.5, "dark"))
    q2(w("quién", 53.2) - 0.5, base=C("docs", 4, 0.0, "dark"))

    # ============================== EL RÍO MANDA (56 - 143)
    add(w("Nadie", 56.0) - 0.05, *portada("EL RÍO MANDA", C("bridge", 1, 0.0), None, "NADIE SUBE UN PUENTE TAN ALTO POR GUSTO"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("capricho", 60.0) - 0.7, C("field", 1, 0.0), "EN MITAD DE UN LLANO. Y NO POR CAPRICHO", size=56)
    P(w("manda", 62.0) - 0.8, Wp("sag_river", F(4331119130)), "AQUÍ, EL QUE MANDA ES EL RÍO", "El río Saginaw",
      WMC("sag_river") if has("w_sag_river.jpg") else SF, m="r")
    add(w("Saginaw", 63.3) - 0.1, mp("zw_sag", [(0, -83.90, 43.535, 0.78), (4.6, -83.91, 43.53, 0.84)],
                                    [dict(type="route", ll=RIVER_UP, t0=0.3, draw=3.0, color=(90, 190, 255), width=7),
                                     dict(type="label", at=(-83.80, 43.655), text="BAHÍA DE SAGINAW · LAGO HURON", t0=0.2, size=36, box=True, dy=30),
                                     dict(type="pin", at="zw_saginaw", t0=3.0, label="SAGINAW", side="r", box=True, size=38),
                                     dict(type="pin", at="zw_bridge", t0=1.8, label="ZILWAUKEE", side="l", box=True, size=38)]),
        [Badge("RÍO SAGINAW", 0.3, None)], tr="zoom", td=0.2, tex=GFX)
    P(w("barcos", 68.6) - 0.6, F(4330382781), "Y POR ÉL ENTRAN BARCOS DE CARGA ENORMES", "Carguero en el río Saginaw", SF, m="l", size=58)
    Vt(w("pasar", 71.3) - 0.4, C("ship", 1, 0.0), "PARA PASAR BAJO UNA AUTOPISTA…", size=64)
    P(w("Mucho", 74.6) - 0.8, F(27760284877), "…NECESITAN ESPACIO. MUCHO ESPACIO", "Bajo el puente Zilwaukee", DANE, m="up", size=62)
    add(w("frontera", 77.8) - 1.4, mp("zw_mi", [(0, -84.6, 44.2, 0.8), (3.0, -84.2, 43.9, 1.0)],
                                      [dict(type="state", name="Michigan", t0=0.0, color=(120, 140, 160), width=2),
                                       dict(type="route", ll=[(-86.6, 43.482), (-82.4, 43.482)], t0=0.3, draw=1.2, color=YELLOW, width=5, dash=16),
                                       dict(type="pin", at="zw_bridge", t0=0.6, label="PUENTE ZILWAUKEE", side="r", box=True, size=38),
                                       dict(type="label", at=(-84.7, 44.45), text="«UP NORTH»", t0=1.3, size=64, box=True)]),
        [big("PARA MEDIO MICHIGAN, UNA FRONTERA", 0.3, 0.1, 56)], tr="zoom", td=0.2, tex=GFX)
    G(w("norte", 80.6) - 0.8, G21.profile, mode="north")
    Vt(w("Lagos", 84.0) - 0.1, N("kayak1", 2.0), "LAGOS", size=88)
    Vt(w("cabañas", 85.0) - 0.1, C("north", 11, 0.0), "CABAÑAS", size=88)
    Vt(w("bosques", 85.8) - 0.1, N("smi_forest", 3.0), "BOSQUES", size=88)
    Vt(w("fines", 86.5) - 0.1, N("dune_sun1", 2.0), "FINES DE SEMANA LARGOS", size=76)
    Vt(w("millones", 88.4) - 0.4, C("hwy", 2, 0.0), "", extra=[Darken(0.35), big("MILLONES DE AUTOS AL AÑO", 0.0, 0.5, 96)])
    Vt(w("ninguno", 90.6) - 0.3, C("hwy", 3, 2.0), "Y CASI NINGUNO SABE…", size=70)
    Vt(w("28", 92.0) - 0.4, C("bascule", 0, 0.0), "…QUE DURANTE 28 AÑOS LA INTERESTATAL SE DETENÍA", size=54)
    P(w("barcos", 94.9) - 0.6, F(4330368651), "PARA DEJAR PASAR A LOS BARCOS", "Río Saginaw", SF, m="r")
    G(w("Antes", 96.7) - 0.1, G21.profile, mode="compare")
    Vt(w("levadizo", 100.3) - 0.6, C("bascule", 1, 0.0), "UN PUENTE LEVADIZO", size=80)
    PL(w("mitad", 102.0) - 0.4, "4a10699", "SE PARTE POR LA MITAD Y LEVANTA LAS DOS HOJAS", "Puente levadizo en Chicago (otro lugar)", size=50)
    G(w("1960", 105.6) - 1.0, G21.bascule, mode="open")
    add(w("único", 108.7) - 0.4, mp("zw_us", [(0, -82.5, 31.0, 0.66), (4.6, -84.0, 41.5, 0.66)],
                                     [dict(type="route", ll=I75US, t0=0.2, draw=2.6, color=YELLOW, width=6),
                                      dict(type="pin", at="zw_miami", t0=0.4, label="FLORIDA", side="r", box=True, size=38),
                                      dict(type="pin", at="zw_sault", t0=2.6, label="CANADÁ", side="r", box=True, size=38),
                                      dict(type="pin", at="zw_bridge", t0=3.1, label="EL ÚNICO LEVADIZO DE LA I-75", side="l", box=True, size=38)]),
        [Badge("I-75", 0.2, None)], tr="zoom", td=0.2, tex=GFX)
    P(w("asomaba", 113.8) - 0.5, F(7860555194), "CADA VEZ QUE ASOMABA UN CARGUERO…", "Carguero en el río Detroit (otro lugar)", "jodelli · CC BY 2.0", m="l", size=58)
    G(w("barreras", 115.6) - 0.5, G21.bascule, mode="queue")
    Vt(w("importante", 117.2) - 0.7, C("jam", 1, 2.0), "LA AUTOPISTA MÁS IMPORTANTE DEL ESTADO, QUIETA", size=56)
    Vt(w("pesadilla", 121.0) - 1.2, C("jam", 0, 0.0), "CON LOS AÑOS, UNA PESADILLA", size=70)
    PL(w("tráfico", 122.9) - 0.2, "4a19781", "EL TRÁFICO DE BARCOS SE MULTIPLICÓ POR CUATRO", "Cargueros en el lago St. Clair (otro lugar), h. 1900", size=50)
    PL(w("filas", 128.6) - 0.6, "54680", "FILAS DE AUTOS DE DECENAS DE MILLAS", "Atasco en otra autopista · " + HS, size=54, fb=C("jam", 1))
    Vt(w("choques", 132.4) - 0.6, C("police", 0, 0.0), "CHOQUES DE AUTOS QUE FRENABAN DE GOLPE", size=58)
    Vt(w("paciencia", 136.6) - 1.0, C("jam", 1, 0.0), "Y LA GENTE PERDÍA LA PACIENCIA…", size=62)
    PL(w("raro", 139.3) - 0.6, "60322", "LO MÁS RARO PASÓ ANTES DE QUE LO CRUZARA NADIE", "Puente levadizo abierto en Detroit (otro lugar) · " + HS, size=48)

    # ============================== ATORADO ABIERTO (143 - 295)
    add(w("siquiera", 143.4) - 0.4, *portada("ATORADO ABIERTO", C("bascule", 2, 0.0), "1960"), tr="flash", td=0.2, tex=CLEAN)
    G(w("abrirse", 146.6) - 0.4, G21.bascule, mode="stuck")
    PL(w("atoradas", 149.6) - 0.8, "60327", "SUS DOS HOJAS SE QUEDARON ATORADAS ARRIBA", "Puente levadizo abierto en Detroit (otro lugar) · " + HS, size=50)
    P(w("curva", 152.9) - 1.0, F(51245346026), "UN CARGUERO ALEMÁN POR LA CURVA DEL RÍO", "Imagen ilustrativa · otro carguero", ASH, m="l", g="archival", size=54)
    Vt(w("chatarra", 156.3) - 1.4, C("ship", 3, 0.0), "", extra=[Darken(0.4), Counter(0, 4300, "{:,.0f} T", "DE CHATARRA", 0.0, 0.7, (0.5, 0.44), 150)])
    G(w("frenar", 159.0) - 2.2, G21.bascule, mode="stuck")
    Vt(w("remolcadores", 162.0) - 0.4, C("ship", 4, 0.0), "LOS REMOLCADORES TARDARON HORAS EN SACARLO", size=56, extra=[Caption(ILU, None, 0.3)])
    Vt(w("resolver", 166.6) - 1.0, C("bascule", 3, 2.0), "", extra=[Stamp("DAÑADO ANTES DE LLEVAR UN SOLO AUTO", 0.3, RED_, (0.5, 0.5), -8, 64)])
    Vt(w("Guárdate", 170.3) - 0.1, C("river", 0, 0.0), "GUÁRDATE ESO", col=YELLOW, size=80)
    P(w("Siete", 174.5) - 0.1, F(4330384043), "1967: UN BARCO CON PIEDRA CALIZA", "Muelles de áridos junto al puente, hoy", SF, m="l")
    G(w("curva", 179.3) - 0.3, G21.bascule, mode="lime")
    Vt(w("desviada", 185.4) - 0.8, C("hwy", 3, 0.0), "LA AUTOPISTA, DESVIADA VARIOS DÍAS", size=62)
    Vt(w("esperaban", 187.8) - 1.0, C("jam", 0, 4.0), "LUEGO ESTABAN LOS QUE ESPERABAN", size=64)
    Vt(w("policía", 190.4) - 0.6, C("police", 1, 0.0), "LA POLICÍA MANDÓ LEVANTAR EL PUENTE…", size=62)
    Vt(w("fugitivo", 194.6) - 1.4, C("bascule", 4, 0.0), "…PARA CORTARLE EL PASO A UN FUGITIVO", size=60)
    Vt(w("cazador", 197.2) - 0.6, C("snow", 0, 0.0), "UN CAZADOR DE VENADOS, HARTO DE ESPERAR", size=60)
    PL(w("balazo", 201.4) - 1.0, "037064p", "UN BALAZO A LA VENTANA DEL OPERADOR", "Caseta de otro puente levadizo (Chicago) · " + HAER, col=YELLOW, size=54)
    add(w("ponte", 204.6) - 0.5, mp("zw_us", [(0, -96.0, 30.5, 0.66), (5.2, -89.0, 38.5, 0.66)],
                                     [dict(type="pin", at="zw_mcallen", t0=0.2, label="TEXAS", side="r", box=True, size=40),
                                      dict(type="route", path=["zw_mcallen", "zw_sanantonio", "zw_dallas", "zw_stlouis", "zw_chicago", "zw_lansing", "zw_bridge"],
                                           t0=0.6, draw=3.8, color=YELLOW, width=6),
                                      dict(type="pin", at="zw_bridge", t0=4.2, label="BAHÍA DE SAGINAW", side="r", box=True, size=40)]),
        [Badge("CADA PRIMAVERA", 0.3, None)], tr="zoom", td=0.2, tex=GFX)
    PL(w("Betabel", 210.6) - 1.6, "8c20323", "LOS CAMPOS DE BETABEL DE LA BAHÍA", "Casa en la zona del betabel, condado de Saginaw · " + FSA, size=54)
    PL(w("mexicanas", 215.0) - 1.0, "8c20145", "FAMILIAS MEXICANAS, DESDE LOS AÑOS 20", "Viviendas de trabajadores del betabel, Saginaw · " + FSA, size=54)
    Vt(w("días", 218.0) - 0.4, C("hwy", 4, 0.0), "DOS DÍAS DE CARRETERA. YA CASI LLEGAS", size=60)
    Vt(w("pronto", 220.8) - 0.3, C("bascule", 0, 3.0), "DE PRONTO, EL PUENTE SE PARTE EN DOS", size=62)
    GT(w("fila", 225.2) - 0.5, G21.bascule, "¿DIEZ MINUTOS O DOS HORAS?", col=YELLOW, size=70, y=0.9, mode="queue")
    PL(w("70", 231.6) - 0.7, "63393", "AÑOS 70: AQUELLO TENÍA QUE ACABAR", "Autopistas I-75 e I-94 en Detroit · " + HS, size=56)
    add(w("túnel", 236.0) - 1.3, mp("zw_sag", [(0, -83.93, 43.45, 1.0), (4.2, -83.93, 43.46, 1.15)],
                                     [dict(type="route", ll=I75SAG, t0=0.1, draw=1.6, color=(150, 150, 150), width=6),
                                      dict(type="label", at=(-83.905, 43.49), text="¿UN TÚNEL?", t0=0.6, size=44, box=True, dx=60),
                                      dict(type="route", ll=I675, t0=1.8, draw=1.6, color=YELLOW, width=7, dash=14),
                                      dict(type="pin", at="zw_saginaw", t0=2.4, label="¿POR EL CENTRO?", side="l", box=True, size=40)]),
        [Badge("SE ESTUDIÓ…", 0.2, None)], tr="zoom", td=0.2, tex=GFX)
    GT(w("ambicioso", 240.8) - 1.6, G21.profile, "LO MÁS AMBICIOSO", col=YELLOW, size=60, y=0.1, mode="height")
    Vt(w("cupiera", 243.28) - 0.5, C("ship", 2, 0.0), "QUE UN CARGUERO CUPIERA POR DEBAJO…", size=64)
    Vt(w("ningún", 244.88) - 0.5, C("hwy", 4, 3.0), "…SIN QUE NINGÚN AUTO TUVIERA QUE FRENAR", size=60)
    P(w("técnica", 248.0) - 0.8, "w_zw_july2022.jpg", "UNA TÉCNICA QUE EN MICHIGAN CASI NADIE HABÍA USADO",
      "El puente Zilwaukee, hoy", WMC("zw_july2022"), m="l", size=48)
    G(w("piezas", 252.6) - 0.6, G21.span, mode="build")
    Vt(w("fabricados", 256.6) - 0.4, C("concrete", 0, 0.0), "FABRICADOS AHÍ MISMO, JUNTO AL RÍO", size=62)
    P(w("colgando", 261.8) - 1.0, F(41743632725), "DESDE CADA PILAR, UNA PIEZA A CADA LADO",
      "El puente Zilwaukee, hoy", DANE, m="r", size=56)
    G(w("equilibrista", 263.9) - 0.6, G21.span, mode="balance")
    Vt(w("octubre", 272.4) - 1.0, C("build", 0, 0.0), "", extra=[Badge("OCTUBRE DE 1979", 0.1, None), big("EMPIEZA LA OBRA", 0.1, 0.86, 70)])
    Vt(w("90", 275.4) - 0.6, C("money", 1, 0.0), "", extra=[Darken(0.4), Counter(0, 90, "{:.0f} %", "LO PAGABA WASHINGTON", 0.0, 0.6, (0.5, 0.44), 160)])
    P(w("vigilar", 277.8) - 1.0, "u_fteR0e2BzKo.jpg", "ALGUIEN TENÍA QUE VIGILAR CADA PIEZA NUEVA", m="in", size=56)
    Vt(w("madrugada", 282.9) - 1.0, C("cranenight", 0, 4.0, "dark"), "ANTES DE ESA MADRUGADA, UNA COSA", size=60, tex=DARK)
    Vt(w("Quédate", 284.7) - 0.1, C("docs", 5, 0.0, "dark"), "", extra=[rich("QUÉDATE HASTA EL FINAL: UNOS AUDITORES ENCONTRARON ALGO", ("final:", "auditores"), 0.1, step=0.08, y=0.84, size=56)],
       tex=DARK)
    add(w("suscríbete", 289.6) - 0.2, C("bascule", 1, 3.0), [Darken(0.45), FnOverlay(G2.subscribe), big("AQUÍ NO HAY BARRERAS", 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    # ============================== PASADA LA MEDIANOCHE (295 - 417)
    add(w("Ahora", 295.14) - 0.05, *portada("PASADA LA MEDIANOCHE", C("cranenight", 0, 8.0, "dark")), tr="flash", td=0.2, tex=DARK)
    G(w("sábado", 298.3) - 0.2, G21.span, mode="night")
    Vt(w("Imagina", 303.7) - 0.1, C("night", 4, 0.0, "dark"), "IMAGINA QUE ESTÁS AHÍ ARRIBA", size=66, tex=DARK)
    Vt(w("encima", 307.6) - 1.2, C("river", 1, 0.0, "dark"), "MUY POR ENCIMA DEL RÍO", size=70, tex=DARK)
    G(w("grúa", 310.0) - 0.8, G21.span, mode="gantry")
    Vt(w("157", 316.6) - 0.8, C("crane", 2, 0.0, "dark"), "", extra=[Darken(0.35), Counter(0, 157, "{:.0f} T", "OTRA PIEZA, DESDE UN CAMIÓN", 0.0, 0.7, (0.5, 0.44), 150)],
       tex=DARK)
    Vt(w("Abajo", 319.4) - 0.1, C("river", 0, 2.0, "dark"), "ABAJO, EL RÍO ES UNA MANCHA NEGRA", size=62, tex=DARK)
    Vt(w("focos", 322.4) - 0.6, C("cranenight", 1, 0.0, "dark"), "ARRIBA: FOCOS, MOTORES, OLOR A DIÉSEL", size=60, tex=DARK)
    Vt(w("suelo", 327.6) - 1.0, C("work", 0, 0.0, "dark"), "EL SUELO SE MUEVE BAJO TUS BOTAS", col=YELLOW, size=64, tex=DARK, post=postshake(9))
    Vt(w("reconstruirán", 331.6) - 1.4, C("docs", 6, 0.0, "dark"), "LO RECONSTRUIRÁN DESPUÉS DECENAS DE INGENIEROS", size=54, tex=DARK)
    G(w("pilar", 335.6) - 0.8, G21.span, mode="blocks")
    Vt(w("hielo", 342.2) - 0.6, C("ice", 0, 0.0), "COMO EL HIELO DE UN LAGO AL PARTIRSE", size=62)
    G(w("rígida", 346.0) - 1.2, G21.span, mode="blocks", t0=-2.5)
    G(w("ceder", 348.2) - 0.4, G21.span, mode="tilt")
    Vt(w("cuadrilla", 356.8) - 0.3, C("night", 1, 0.0, "dark"), "LA CUADRILLA SALE CORRIENDO A OSCURAS", size=62, tex=DARK)
    Vt(w("pisa", 359.9) - 0.6, C("night", 1, 3.0, "dark"), "SIN SABER SI LO QUE PISA SEGUIRÁ AHÍ", size=60, tex=DARK)
    Vt(w("herido", 364.0) - 0.8, C("night", 4, 1.0, "dark"), "NADIE RESULTA HERIDO", col=YELLOW, size=80, tex=DARK)
    Vt(w("milagro", 367.0) - 1.0, C("cranenight", 1, 2.0, "dark"), "CASI UN MILAGRO", size=72, tex=DARK)
    Vt(w("pocas", 368.5) - 0.4, C("work", 2, 0.0), "A LAS POCAS HORAS, VUELVEN A SUBIR", size=62)
    Vt(w("asegurar", 372.0) - 0.6, C("crane", 3, 0.0), "¿CUÁNTO VA A AGUANTAR ESE TRAMO?", size=62)
    P(w("luz", 376.0) - 0.4, "w_zw_pano2.jpg", "CON LA LUZ DEL DÍA, EL DAÑO SE VE DESDE LA ORILLA", "El puente Zilwaukee, hoy",
      "Chris Rycroft · CC BY 2.0", m="r", size=50)
    P(w("pilar", 379.6) - 0.4, "w_zw_july2022.jpg", "UN PILAR SE HACE PARA AGUANTAR QUIETO 100 AÑOS", "El puente Zilwaukee, hoy",
      WMC("zw_july2022"), m="up", size=52)
    G(w("desplazó", 383.0) - 0.6, G21.span, mode="pier")
    Vt(w("goma", 389.0) - 1.2, C("work", 3, 4.0, "dark"), "APOYOS DE ACERO Y GOMA, DESTROZADOS", size=60, tex=DARK)
    Vt(w("pie", 392.8) - 0.6, C("bridge", 2, 0.0), "SEGUÍA EN PIE. PERO TORCIDO", size=72)
    Vt(w("tres", 395.6) - 0.8, C("build", 1, 0.0), "", extra=[Darken(0.35), Counter(0, 3, "≈{:.0f} AÑOS DE OBRA", "Y NI SIQUIERA IBA POR LA MITAD", 0.0, 0.6, (0.5, 0.44), 120)])
    P(w("vecinos", 399.6) - 0.9, F(42642825231), "LOS VECINOS SE ACERCABAN A MIRARLO", "El puente desde la orilla, hoy", DANE, m="l", size=60)
    G(w("regla", 403.2) - 0.8, G21.span, mode="ruler")
    Vt(w("segunda", 409.4) - 0.7, C("river", 1, 1.0), "POR SEGUNDA VEZ, UN PUENTE ROTO SIN ESTRENAR", size=58)
    Vt(w("arreglo", 415.6) - 2.3, C("night", 5, 0.0, "dark"), "", extra=[Darken(0.4), big("¿TENÍA ARREGLO?", 0.1, 0.5, 120, YELLOW)], tex=DARK)

    # ============================== LO QUE NADIE VIO (417 - 571)
    add(w("obra", 417.5) - 0.4, *portada("LO QUE NADIE VIO", kb("u_3CLPBgNuX40.jpg", "in")), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("peritos", 419.6) - 0.3, C("docs", 7, 0.0), "PERITOS, DEMANDAS, INFORMES TÉCNICOS", size=62)
    Vt(w("versión", 422.8) - 0.8, C("docs", 8, 0.0), "CADA UNO CON SU VERSIÓN", size=66)
    P(w("meses", 426.0) - 0.6, F(41743632725), "DURANTE MESES, AQUEL TRAMO TORCIDO", "El puente desde un muelle, hoy", DANE, m="r", size=58)
    GT(w("quieto", 430.5) - 0.1, G21.span, "COMO UNA PREGUNTA QUE NADIE CONTESTABA", col=YELLOW, size=54, y=0.93, mode="ruler", t0=-3.0)
    Vt(w("federal", 435.6) - 0.9, C("money", 2, 0.0), "EL DINERO ERA CASI TODO FEDERAL", size=64)
    Vt(w("senador", 437.0) - 0.3, C("docs", 0, 3.0), "UN SENADOR DE MICHIGAN, DONALD RIEGLE…", size=60)
    paper(w("Auditoría", 440.6) - 0.6, GAO, "LA INVESTIGACIÓN", ("¿QUÉ PASÓ EN", "EL PUENTE ZILWAUKEE?"))
    Vt(w("Interestatal", 443.6) - 0.6, C("hwy", 5, 0.0), "UN PUENTE DE LA INTERESTATAL, TORCIDO SOBRE UN RÍO", size=54)
    PL(w("país", 446.0) - 0.3, "21694", "PAGADO CON DINERO DE TODO EL PAÍS", "Tráfico en otra interestatal · " + HS, size=56, fb=C("hwy", 6))
    paper(w("primer", 450.3) - 0.3, GAO, "1983 · PRIMER INFORME", ("EL ESTADO PODÍA HABER", "REVISADO MEJOR EL PROYECTO"))
    Vt(w("principio", 455.6) - 0.8, C("docs", 0, 8.0), "REVISARLO MEJOR DESDE EL PRINCIPIO", size=62)
    Vt(w("segundo", 457.6) - 0.4, C("docs", 1, 4.0), "EL SEGUNDO IBA A IR MUCHO MÁS LEJOS", size=60)
    Vt(w("cálculos", 460.4) - 0.6, C("docs", 2, 2.0), "CÁLCULOS · BITÁCORAS · DECLARACIONES", size=64)
    paper(w("junio", 465.0) - 0.7, GAO, "JUNIO DE 1984 · SEGUNDO INFORME", ("LO QUE PASÓ", "AQUELLA MADRUGADA"))
    Vt(w("detalle", 469.0) - 0.6, C("docs", 3, 2.0, "dark"), "UN DETALLE QUE MUY POCA GENTE LLEGÓ A LEER", size=56, tex=DARK)
    Vt(w("bitácoras", 472.6) - 0.6, C("docs", 4, 2.0), "LEYERON LAS BITÁCORAS DE CADA TURNO", size=60)
    Vt(w("verdad", 476.6) - 0.9, C("concrete", 3, 2.0), "LO QUE HABÍA DE VERDAD SOBRE EL PUENTE", size=60)
    Vt(w("villano", 481.0) - 0.8, C("police", 0, 3.0, "dark"), "NO BUSCARON UN VILLANO DE PELÍCULA", size=60, tex=DARK)
    Vt(w("sumando", 483.0) - 0.5, C("money", 3, 0.0), "SUMARON LOS PESOS, UNO A UNO", size=62)
    Vt(w("recibo", 485.6) - 0.6, C("docs", 5, 2.0), "COMO QUIEN REPASA UN RECIBO", size=64)
    q1(w("respuesta", 488.3) - 0.6, base=C("night", 4, 2.0, "dark"), badge="LA RESPUESTA")
    Vt(w("montón", 494.4) - 0.3, C("docs", 6, 2.0, "dark"), "", extra=[Darken(0.4), big("UN MONTÓN DE OLVIDOS PEQUEÑOS", 0.0, 0.5, 92, YELLOW)], tex=DARK)
    G(w("cargaba", 497.0) - 0.9, G21.receipt, mode="total")
    G(w("peso", 501.6) - 0.5, G21.receipt, mode="items")
    Vt(w("moldes", 505.8) - 0.5, C("work", 3, 2.0), "1 · MOLDES DE MADERA QUE NADIE DESCONTÓ", size=58)
    Vt(w("plataforma", 510.0) - 0.7, C("build", 2, 0.0), "2 · UNA PLATAFORMA QUE NADIE RETIRÓ", size=58)
    Vt(w("maleta", 513.6) - 1.0, C("hwy", 7, 0.0), "COMO UNA MALETA OLVIDADA EN LA CAJUELA", size=58)
    Vt(w("pata", 516.4) - 0.6, C("crane", 5, 0.0), "3 · UNA PATA DE LA GRÚA, 4 PIES FUERA DE SITIO", size=54)
    Vt(w("orden", 520.4) - 0.5, C("concrete", 1, 0.0), "4 · UN ORDEN EQUIVOCADO AL TENSAR LOS CABLES", size=54)
    Vt(w("suposición", 522.8) - 0.5, C("crane", 6, 0.0), "5 · UNA SUPOSICIÓN FALSA SOBRE LA GRÚA", size=58)
    G(w("Ninguno", 525.3) - 0.1, G21.receipt, mode="items", t0=-5.0)
    Vt(w("Juntos", 528.5) - 0.1, C("hwy", 8, 0.0), "JUNTOS, SÍ", col=YELLOW, size=96)
    Vt(w("bolsa", 531.0) - 0.8, C("hwy", 9, 0.0), "UNA BOLSA DE MÁS CADA VEZ…", size=64)
    Vt(w("ejes", 533.8) - 0.8, C("jam", 1, 2.0), "…HASTA QUE LOS EJES DICEN BASTA", size=64)
    G(w("cambio", 537.2) - 1.4, G21.cables)
    Vt(w("Menos", 543.8) - 0.3, C("concrete", 0, 3.0), "MENOS CABLES SUJETANDO, MÁS PESO ENCIMA", size=58)
    Vt(w("faltaba", 547.4) - 0.8, C("night", 0, 4.0, "dark"), "Y ESA NOCHE FALTABA ALGUIEN", size=70, tex=DARK)
    Vt(w("vacaciones", 550.6) - 1.8, N("dune_sun2", 1.0), "EL INGENIERO DE VIGILANCIA: DE VACACIONES", size=56)
    Vt(w("sustituto", 552.2) - 0.3, C("docs", 7, 2.0), "SU SUSTITUTO LEYÓ MAL UN PASO DEL MANUAL", size=56)
    Vt(w("culpable", 556.2) - 0.8, C("police", 1, 3.0, "dark"), "", extra=[Stamp("¿EL CULPABLE?", 0.2, RED_, (0.5, 0.5), -10, 120)], tex=DARK)
    paper(w("cómoda", 561.0) - 0.8, "LA EXPLICACIÓN CÓMODA", "LA QUE CABÍA EN UN TITULAR", ("UN SUSTITUTO Y UN", "MANUAL MAL LEÍDO"))
    Vt(w("auditores", 564.2) - 0.8, C("docs", 8, 4.0), "PERO LOS AUDITORES NO SE QUEDARON AHÍ", size=58)
    Vt(w("venir", 569.8) - 3.0, C("night", 1, 3.0, "dark"), "",
       extra=[Darken(0.4), rich("¿QUIÉN TENÍA QUE HABERLO VISTO VENIR?", ("quién", "venir?"), 0.1, step=0.1, y=0.5, size=74)], tex=DARK)

    # ============================== LE PAGARON POR IRSE (571 - 708.6)
    add(w("buscar", 571.6) - 0.6, *portada("LE PAGARON POR IRSE", C("money", 4, 0.0)), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("holandesa", 577.0) - 1.4, C("docs", 0, 6.0), "", extra=[Darken(0.45), big("STEVIN (HOLANDA)", 0.1, 0.42, 92),
                                                          big("+ WALTER TOEBE (MICHIGAN)", 1.2, 0.56, 80, YELLOW)])
    Vt(w("acuerdo", 582.6) - 1.0, C("docs", 1, 6.0), "SIN ACUERDO PARA SEGUIR", size=70)
    Vt(w("juicio", 584.8) - 0.4, C("police", 0, 6.0), "IR A JUICIO PODÍA SALIR CARÍSIMO", size=64)
    G(w("160", 590.0) - 1.4, G21.money, mode="trial")
    G(w("julio", 593.2) - 0.6, G21.money, mode="settle")
    Vt(w("cinco", 600.3) - 0.3, C("money", 0, 3.0), "≈5 MILLONES: CERRAR RECLAMACIONES", size=62)
    Vt(w("maquinaria", 605.4) - 1.6, C("industry", 0, 0.0), "8 MILLONES: MAQUINARIA…", size=64)
    Vt(w("planta", 606.6) - 0.4, C("industry", 1, 2.0), "…Y LA PLANTA DONDE SE FABRICABAN LAS PIEZAS", size=56)
    G(w("fábrica", 610.6) - 1.4, G21.money, mode="settle", t0=-6.0)
    Vt(w("licitó", 614.8) - 1.0, C("docs", 2, 6.0), "LA REPARACIÓN SE LICITÓ", size=70)
    Vt(w("barata", 617.2) - 1.0, C("money", 1, 3.0), "", extra=[Stamp("LA OFERTA MÁS BARATA", 0.2, YELLOW, (0.5, 0.5), -8, 92)])
    Vt(w("Walter", 618.6) - 0.1, C("docs", 3, 6.0, "dark"), "", extra=[Darken(0.45), big("WALTER TOEBE", 0.0, 0.42, 110, YELLOW), big("UNO DE LOS DOS SOCIOS DE ANTES", 0.6, 0.58, 60)],
       tex=DARK)
    Vt(w("despedir", 623.6) - 1.0, C("money", 2, 4.0), "", extra=[rich("PAGÓ POR DESPEDIR A UNA SOCIEDAD… Y CONTRATÓ A LA MITAD", ("mitad",), 0.1, step=0.09, y=0.84, size=56)])
    G(w("invierno", 628.6) - 1.0, G21.span, mode="winter")
    Vt(w("ciencia", 635.0) - 1.0, C("ice", 1, 0.0), "UN TRUCO DE CIENCIA FICCIÓN", size=72)
    G(w("Congelaron", 637.0) - 0.1, G21.freeze, mode="freeze")
    Vt(w("cabezas", 645.6) - 2.4, C("work", 0, 6.0), "CON EL TRAMO TORCIDO SOBRE SUS CABEZAS", size=60)
    G(w("nueva", 650.2) - 1.4, G21.freeze, mode="footing")
    Vt(w("tiempo", 655.0) - 0.8, C("build", 3, 2.0), "LA REPARACIÓN TAMPOCO LLEGÓ A TIEMPO", size=60)
    P(w("marzo", 657.6) - 0.8, F(4330383567), "TERMINÓ EN MARZO DE 1984", "El puente Zilwaukee, hoy", SF, m="up", size=64)
    P(w("fuerte", 662.4) - 1.6, Wp("zw_sept", "w_zw_july2022.jpg"), "SEGÚN EL ESTADO, EL PILAR MÁS FUERTE DEL PUENTE", "El puente Zilwaukee, hoy",
      WMC("zw_sept") if has("w_zw_sept.jpg") else WMC("zw_july2022"), m="l", size=52)
    Vt(w("cuenta", 665.2) - 0.8, C("money", 3, 3.0), "LA CUENTA YA ERA OTRA", size=72)
    G(w("81", 667.6) - 0.8, G21.money, mode="cost")
    G(w("Washington", 673.6) - 0.8, G21.money, mode="federal")
    Vt(w("bolsillo", 677.6) - 0.5, C("money", 4, 6.0), "DEL BOLSILLO DE CONTRIBUYENTES DE TODO EL PAÍS", size=56)
    Vt(w("advertencia", 681.8) - 1.2, C("docs", 4, 6.0, "dark"), "LOS AUDITORES AÑADIERON UNA ADVERTENCIA", size=58, tex=DARK)
    G(w("peligro", 683.6) - 0.8, G21.girder, mode="tendons")
    G(w("cables", 689.6) - 1.2, G21.girder, mode="rust")
    Vt(w("nevados", 695.4) - 1.6, C("snow", 1, 0.0), "UNO DE LOS ESTADOS MÁS NEVADOS DEL PAÍS", size=60)
    G(w("sal", 697.6) - 1.4, G21.girder, mode="salt")
    Vt(w("arreglo", 703.6) - 0.8, C("bridge", 3, 0.0), "EL PUENTE TENÍA ARREGLO", size=72)
    Vt(w("respuesta", 705.4) - 0.6, C("night", 2, 6.0, "dark"), "", extra=[Darken(0.4), rich("¿QUIÉN TENÍA QUE HABER VISTO VENIR AQUELLA MADRUGADA?", ("quién", "madrugada?"),
                                                                                         0.1, step=0.08, y=0.5, size=64)], tex=DARK)

    # ============================== LA ÚLTIMA PIEZA (708.6 - 810.6)
    add(w("volvió", 709.2) - 0.6, *portada("LA ÚLTIMA PIEZA", C("build", 6, 0.0)), tr="flash", td=0.2, tex=CLEAN)
    P(w("ingenieros", 712.0) - 0.6, "u_-FPFq_trr2Y.jpg", "OTRA EMPRESA DE INGENIEROS, VIGILANDO", m="l", size=60)
    Vt(w("sospecha", 715.2) - 1.0, C("docs", 5, 6.0, "dark"), "NI ASÍ SE LIBRÓ DE LA SOSPECHA", size=62, tex=DARK)
    Vt(w("grietas", 717.6) - 0.8, C("concrete", 1, 3.0), "GRIETAS EN EL CONCRETO", col=RED_, size=78)
    Vt(w("congresista", 720.8) - 0.6, C("docs", 6, 6.0), "UN CONGRESISTA DE LA ZONA PIDIÓ OTRA REVISIÓN", size=56)
    paper(w("marzo", 725.4) - 0.6, GAO, "MARZO DE 1988 · TERCER INFORME", ("EL CONCRETO", "SUPERABA LO EXIGIDO"))
    Vt(w("exigido", 730.0) - 0.4, C("concrete", 0, 6.0), "MÁS RESISTENTE DE LO EXIGIDO", size=66)
    P(w("abierto", 732.0) - 0.8, "w_zw_july2022.jpg", "PARA ENTONCES, YA ESTABA ABIERTO", "El puente Zilwaukee, hoy", WMC("zw_july2022"), m="in")
    G(w("gemelos", 734.6) - 1.4, G21.plan, mode="twins")
    G(w("ocho", 740.4) - 1.0, G21.profile, mode="twelve")
    Vt(w("última", 745.0) - 0.4, C("crane", 7, 0.0), "LA ÚLTIMA PIEZA", size=84, extra=[Badge("SEPTIEMBRE DE 1987", 0.1, None)])
    Vt(w("diciembre", 749.0) - 0.4, C("snow", 2, 0.0), "DICIEMBRE, EN PLENAS FIESTAS", size=66)
    G(w("norte", 751.0) - 0.6, G21.plan, mode="open87")
    Vt(w("propósito", 757.6) - 1.0, C("hwy", 10, 0.0), "MÁS DE UNO SUBIÓ SOLO PARA CRUZARLO", size=62)
    P(w("mirar", 759.8) - 0.4, F(4331119130), "Y MIRAR EL RÍO DESDE ARRIBA", "Río Saginaw", SF, m="r")
    Vt(w("sur", 763.6) - 1.2, C("jam", 0, 8.0), "HACIA EL SUR, TODAVÍA EL LEVADIZO DE SIEMPRE", size=56)
    P(w("sentido", 769.8) - 0.5, "w_zw_pano1.jpg", "EL OTRO SENTIDO ABRIÓ AL AÑO SIGUIENTE", "El puente Zilwaukee, hoy", "Chris Rycroft · CC BY 2.0",
      m="r", extra=[Badge("SEPTIEMBRE DE 1988", 0.2, None)])
    G(w("viejo", 773.0) - 0.4, G21.bascule, mode="last")
    Vt(w("desmontaron", 777.2) - 0.8, C("bascule", 3, 0.0), "LO DESMONTARON, SIN CEREMONIA", size=66)
    Vt(w("esperas", 779.6) - 0.6, C("bascule", 4, 3.0, "dark"), "", extra=[Darken(0.4), rich("28 AÑOS DE ESPERAS, CHOQUES Y BALAZOS", ("28", "balazos"), 0.1, step=0.1, y=0.5, size=74)],
       tex=DARK)
    G(w("120", 785.4) - 1.2, G21.money, mode="final")
    P(w("décadas", 788.8) - 1.0, "w_zw_pano2.jpg", "DOS DÉCADAS SIN DAR NI UNA NOTICIA", "El puente Zilwaukee, hoy", "Chris Rycroft · CC BY 2.0", m="in")
    Vt(w("verano", 794.0) - 0.8, N("kayak2", 1.0), "CADA VERANO, AL NORTE", size=70)
    Vt(w("vacaciones", 796.0) - 1.0, N("dune_ridge", 2.0), "LA SEÑAL DE QUE EMPIEZAN LAS VACACIONES", size=60)
    PL(w("chimeneas", 799.4) - 1.0, "4a22442", "LAS CHIMENEAS DE SAGINAW A LO LEJOS", "Saginaw, h. 1905 · Detroit Publishing Co.", size=56)
    Vt(w("peor", 802.2) - 0.6, C("north", 5, 0.0), "Y LO PEOR DEL VIAJE, YA ATRÁS", size=64)
    Vt(w("barreras", 806.6) - 1.6, C("hwy", 11, 0.0), "POCOS SABEN QUE AQUÍ HUBO BARRERAS", size=62)
    GT(w("medias", 809.4) - 1.6, G21.profile, "NI QUE ESTUVO A PUNTO DE QUEDARSE A MEDIAS", col=YELLOW, size=50, y=0.93, mode="compare", t0=-1.0)

    # ============================== TALADRAR A CIEGAS (810.6 - 970.3)
    add(w("siguiente", 810.8) - 0.2, *portada("TALADRAR A CIEGAS", C("drill", 0, 0.0), "2008"), tr="flash", td=0.2, tex=CLEAN)
    Vt(w("perforando", 816.6) - 1.6, C("drill", 1, 0.0), "PERFORABAN UNO DE LOS PILARES…", size=64)
    Vt(w("broca", 819.0) - 0.3, C("drill", 0, 3.0, "dark"), "…Y LA BROCA CHOCÓ CON ALGO", col=YELLOW, size=70, tex=DARK)
    G(w("barras", 822.2) - 0.4, G21.girder, mode="drill")
    Vt(w("paró", 829.0) - 0.4, C("drill", 0, 4.0, "dark"), "ALGUIEN PARÓ LA MÁQUINA", col=YELLOW, size=72, tex=DARK)
    Vt(w("broca", 830.6) - 0.3, C("work", 2, 4.0), "COMO QUIEN RETIRA LA MANO DE UN CABLE PELADO", size=54)
    Vt(w("llamadas", 835.0) - 0.7, C("docs", 7, 6.0), "Y EMPEZARON LAS LLAMADAS", size=68)
    P(w("rutina", 836.6) - 0.5, F(2460412146), "ESTABAN AHÍ PARA UN TRABAJO DE RUTINA", "Desvío de la I-75 por las obras del puente, 2008", CHAN, m="l", size=58)
    P(w("apoyos", 838.8) - 0.4, F(27760284877), "CAMBIAR LOS APOYOS SOBRE LOS QUE DESCANSA EL PUENTE", "Bajo el puente Zilwaukee", DANE, m="up", size=50)
    Vt(w("gastan", 842.6) - 1.0, C("work", 0, 8.0), "CON LOS AÑOS, SE GASTAN", size=66)
    Vt(w("tres", 844.0) - 0.4, C("money", 4, 3.0), "", extra=[Darken(0.4), Counter(0, 3, "≈{:.0f} M$", "UNA OBRA DE RUTINA", 0.0, 0.5, (0.5, 0.44), 150)])
    P(w("meses", 848.6) - 1.0, F(2460410184), "SE ALARGÓ DURANTE MESES", "Señales de la I-75 cerrada por el puente, 2008", CHAN, m="r", size=62)
    Vt(w("acero", 851.4) - 1.0, C("industry", 1, 0.0), "REFUERZOS DE ACERO POR FUERA", size=66)
    Vt(w("otoño", 854.6) - 1.4, C("hwy", 12, 0.0), "LA AUTOPISTA, ASÍ HASTA EL OTOÑO", size=62)
    Vt(w("absurdo", 857.2) - 0.8, C("work", 3, 6.0), "", extra=[Stamp("NI UN SOLO APOYO CAMBIADO", 0.3, RED_, (0.5, 0.5), -8, 80)])
    Vt(w("encajaban", 862.6) - 2.2, C("industry", 0, 6.0), "LOS NUEVOS (≈2 M$) NO ENCAJABAN", size=64)
    paper(w("independiente", 866.4) - 1.0, "INFORME INDEPENDIENTE", "2010", ("¿POR QUÉ LA BROCA", "TOPÓ CON EL ACERO?"))
    G(w("papel", 869.6) - 1.0, G21.girder, mode="plans")
    Vt(w("anotaron", 876.4) - 1.6, C("docs", 2, 8.0), "CAMBIOS QUE NUNCA SE ANOTARON", size=66)
    Vt(w("escondido", 878.6) - 1.2, C("concrete", 0, 6.0), "EL ACERO, ESCONDIDO DENTRO DEL CONCRETO", size=60)
    Vt(w("curiosa", 884.0) - 1.6, C("docs", 8, 8.0), "UNA CONCLUSIÓN CURIOSA", size=70)
    Vt(w("culpables", 886.6) - 1.0, C("drill", 1, 4.0, "dark"), "", extra=[Stamp("SIN CULPABLES", 0.2, (80, 200, 110), (0.5, 0.5), -8, 110)], tex=DARK)
    Vt(w("perforado", 889.0) - 0.6, C("drill", 0, 8.0), "PERFORARON DONDE EL PAPEL DECÍA QUE SE PODÍA", size=56)
    Vt(w("equivocaba", 892.6) - 0.6, C("docs", 0, 8.0, "dark"), "", extra=[Darken(0.4), big("OTRA VEZ, SE EQUIVOCABA EL PAPEL", 0.0, 0.5, 86, YELLOW)], tex=DARK)
    Vt(w("comprobar", 896.6) - 1.2, C("docs", 1, 8.0), "NADIE PODÍA COMPROBARLO DESDE FUERA", size=62)
    Vt(w("pista", 900.2) - 0.4, C("river", 0, 1.0, "dark"), "LA PISTA QUE LLEVA A LA GRAN PREGUNTA", size=60, tex=DARK)
    Vt(w("70", 903.6) - 1.2, C("concrete", 4, 0.0), "", extra=[Darken(0.4), Counter(0, 70, "≈{:.0f} M$", "OTRA OBRA, MUCHO MAYOR", 0.0, 0.7, (0.5, 0.44), 150)])
    G(w("gatos", 909.6) - 1.4, G21.girder, mode="jack")
    G(w("Dos", 913.6) - 0.1, G21.plan, mode="swap")
    Vt(w("tres", 920.0) - 0.6, C("hwy", 0, 6.0), "SIEMPRE TRES CARRILES HACIA DONDE IBA LA MAYORÍA", size=54)
    Vt(w("2025", 924.0) - 0.4, C("hwy", 1, 6.0), "CERRADO OTRA VEZ POR MANTENIMIENTO", size=62, extra=[Badge("2025", 0.1, None)])
    add(w("desviarse", 930.6) - 0.8, mp("zw_sag", [(0, -83.94, 43.46, 1.0), (4.6, -83.94, 43.45, 1.12)],
                                         [dict(type="route", ll=I75SAG, t0=0.1, draw=1.2, color=(120, 120, 120), width=6),
                                          dict(type="xmark", at="zw_bridge", t0=0.8, size=40),
                                          dict(type="route", ll=I675, t0=1.2, draw=1.8, color=YELLOW, width=7, traffic=8, speed=120),
                                          dict(type="pin", at="zw_saginaw", t0=2.2, label="POR EL CENTRO DE SAGINAW", side="l", box=True, size=38)]),
        [Badge("DESVÍO", 0.2, None)], tr="zoom", td=0.2, tex=GFX)
    Vt(w("reabrieron", 935.6) - 0.8, C("hwy", 2, 6.0), "ESTA VEZ, REABIERTO ANTES DE LO PREVISTO", size=60)
    Vt(w("tiempo", 940.8) - 1.4, C("bridge", 4, 0.0), "POR UNA VEZ, ALGO LLEGÓ ANTES DE TIEMPO", size=60)
    P(w("40", 943.4) - 0.6, "w_zw_pano1.jpg", "MÁS DE 40 AÑOS DESPUÉS", "El puente Zilwaukee, hoy", "Chris Rycroft · CC BY 2.0", m="l", size=70)
    Vt(w("Pilar", 946.6) - 0.6, C("bridge", 5, 0.0), "SIN PENSAR EN EL PILAR 11", size=70)
    Vt(w("kayaks", 950.6) - 1.4, N("kayak1", 6.0), "KAYAKS EN EL TECHO, HIELERAS EN LA CAJUELA", size=56)
    Vt(w("Lagos", 954.6) - 0.6, N("dune_sun3", 1.0), "CAMINO DE LOS LAGOS", size=72)
    GT(w("pocos", 956.4) - 0.1, G21.span, "UNA NOCHE DE AGOSTO DE 1982", col=YELLOW, size=56, y=0.2, mode="tilt", t0=-2.0)
    G(w("debajo", 962.4) - 0.5, G21.freeze, mode="footing", t0=-1.0)
    Vt(w("incómoda", 967.6) - 1.0, C("night", 4, 6.0, "dark"), "", extra=[Darken(0.4), big("LA PREGUNTA MÁS INCÓMODA SIGUE ESPERANDO", 0.1, 0.5, 74, YELLOW)], tex=DARK)

    # ============================== EL QUE REVISABA (970.3 - end)
    Vt(w("Antes", 970.3) - 0.05, C("bridge", 7, 0.0), "ANTES DE LA RESPUESTA, UNA COSA", size=66)
    Vt(w("Llegaste", 972.6) - 0.3, C("bascule", 0, 6.0), "", extra=[rich("LLEGASTE HASTA AQUÍ SIN QUEDARTE ATORADO ANTE NINGÚN LEVADIZO", ("atorado",), 0.1, step=0.07, y=0.84, size=54)])
    Vt(w("familias", 977.4) - 0.8, C("jam", 0, 4.0), "MÁS DE LO QUE PUDIERON DECIR MILES DE FAMILIAS", size=56)
    add(w("Suscríbete", 980.2) - 0.1, C("bridge", 6, 0.0), [Darken(0.45), FnOverlay(G2.subscribe)], tex=CLEAN)
    add(w("Queda", 985.88) - 0.05, *portada("EL QUE REVISABA", C("night", 0, 8.0, "dark"), None, "LA RESPUESTA"), tr="flash", td=0.2, tex=DARK)
    q2(w("quién", 988.0) - 0.4, base=C("docs", 2, 8.0, "dark"), badge="PREGUNTA 2")
    Vt(w("papel", 990.8) - 0.4, C("docs", 3, 8.0), "SOBRE EL PAPEL, ALGUIEN SÍ", col=YELLOW, size=72)
    add(w("Indianápolis", 994.0) - 1.2, mp("zw_us", [(0, -86.0, 41.0, 0.9), (4.0, -85.4, 41.6, 1.1)],
                                            [dict(type="pin", at="zw_indianapolis", t0=0.2, label="INDIANÁPOLIS", side="r", box=True, size=38),
                                             dict(type="route", path=["zw_indianapolis", "zw_lansing", "zw_bridge"], t0=0.8, draw=1.6, color=YELLOW, width=5, dash=14),
                                             dict(type="pin", at="zw_bridge", t0=2.0, label="ZILWAUKEE", side="r", box=True, size=38)]),
        [big("UNA EMPRESA DE INGENIEROS PARA VIGILAR AL CONSTRUCTOR", 0.3, 0.1, 50)], tr="zoom", td=0.2, tex=GFX)
    G(w("vigilar", 998.4) - 0.2, G21.who, mode="paper")
    Vt(w("descubrieron", 1004.6) - 0.6, C("docs", 4, 8.0, "dark"), "PERO LOS AUDITORES DESCUBRIERON ALGO MÁS", size=58, tex=DARK)
    G(w("aconsejaba", 1007.8) - 0.7, G21.who, mode="loop")
    Vt(w("sello", 1013.4) - 1.6, C("docs", 5, 8.0), "", extra=[Stamp("APROBADO", 0.3, (80, 200, 110), (0.5, 0.46), -10, 130),
                                                       big("CON EL SELLO DEL ESTADO, DABA POR BUENO SU PROPIO PESO", 0.1, 0.86, 48)])
    paper(w("escrito", 1018.4) - 0.9, GAO, "JUNIO DE 1984", ("NO HABÍA NINGUNA", "COMPROBACIÓN INDEPENDIENTE"))
    G(w("mismo", 1024.4) - 2.1, G21.who, mode="loop", t0=-6.0)
    Vt(w("silencio", 1026.6) - 0.8, C("night", 1, 8.0, "dark"), "EL SILENCIO DE AQUELLA NOCHE", size=70, tex=DARK)
    Vt(w("alarma", 1029.0) - 0.8, C("docs", 6, 8.0, "dark"), "TENDRÍA QUE HABER SEÑALADO SUS PROPIOS NÚMEROS", size=56, tex=DARK)
    P(w("sostiene", 1032.8) - 0.6, F(27760284877), "CONCRETO Y ACERO", "Bajo el puente Zilwaukee", DANE, m="up", size=84)
    G(w("eso", 1036.0) - 0.3, G21.who, mode="nobody")
    P(w("próxima", 1042.6) - 0.4, "w_zw_pano2.jpg", "JUSTO POR ENCIMA DEL PILAR 11", "El puente Zilwaukee, hoy", "Chris Rycroft · CC BY 2.0", m="r", size=66)
    add(w("Quién", 1047.74) - 0.1, C("night", 2, 8.0, "dark"), [Darken(0.5), FnOverlay(G4.comments, line1="¿QUIÉN TUVO MÁS CULPA AQUELLA NOCHE?",
                                                                                        line2="¿EL SUSTITUTO O LA EMPRESA QUE SE REVISABA A SÍ MISMA?",
                                                                                        cta="TE LEO EN LOS COMENTARIOS")], tex=DARK)

    S.sort(key=lambda s: s.start)
    return _declutter(_notes(S))

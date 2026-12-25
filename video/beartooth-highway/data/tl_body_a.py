# ------------------------------------------------------------------ Beartooth Highway (US 212, Montana - Wyoming) specifics
import json

F = lambda i: f"f_{i}.jpg"
U = lambda i: f"u_{i}.jpg"
RED_ = (232, 64, 56)
GOLD = (236, 190, 70)
GREEN_ = (90, 200, 120)
CYAN_ = (120, 200, 240)
ORANGE_ = (240, 150, 60)
GREYC = (170, 170, 170)
CAP_LOC = "Library of Congress"
ILU = "Imagen ilustrativa"
REC = "RECREACIÓN"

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
with open(os.path.join(ROOT, "work", "bt_lines.json")) as _f:
    _LN = json.load(_f)
US212 = [tuple(p) for p in _LN["us212"]]            # Red Lodge -> north-east entrance of Yellowstone
NORTH = [tuple(p) for p in _LN["north"]]             # Red Lodge -> Laurel (I-90)
I90 = [tuple(p) for p in _LN["i90"]]                 # Laurel -> Sturgis
_C = M.COORDS


def _near(line, at):
    return min(range(len(line)), key=lambda i: (line[i][0] - at[0]) ** 2 + (line[i][1] - at[1]) ** 2)


_ip, _is = _near(US212, _C["bt_pass"]), _near(US212, _C["bt_store"])
UP = US212[:_ip + 1]                                 # Red Lodge -> the summit
TO_STORE = US212[:_is + 1]                           # Red Lodge -> the Top of the World store
STATE = [(-110.6 + 0.05 * i, 45.0) for i in range(40)]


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


def _dense(pts, n=40):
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


_KEYS = {}


def _ukey(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("l", "i").replace("1", "i").replace("o", "0"))


OBJ_K = set()
# Flickr photos that are not the Beartooth Highway or its towns
ILU_F = {"14590078943", "14711498635", "14731361813", "15913773564", "17217780198", "18096384978", "21860257355", "24178424432",
         "25192696968", "26436053338", "26553713323", "26834912717", "2883041676", "29441030142", "29624126335", "31976041554",
         "3153050377", "32005893", "32006264", "3316373539", "36419879443", "38761826980", "40092163102", "4198416142", "44101848741",
         "466124799", "4843352870", "51264326654", "52103294408", "52396992644", "52407184530", "52639738314", "53069042146",
         "53242929666", "53684151808", "54197437312", "55087338946", "6941859165", "7850827378", "8384529622", "8936230762",
         "9685746013", "13257482163", "1347968781", "13784599493", "23634116766", "12649290573"}
NOTE = [("np_", ILU), ("mk_", ILU), ("dv_", ILU)]


def _notes(S):
    """Stock clips and stock stills of places get a small 'imagen ilustrativa' line unless the shot already has a caption."""
    from gfx import Caption
    for sh in S:
        b = sh.base
        p = os.path.basename(getattr(b, "path", "") or "")
        if any(isinstance(o, Caption) for o in sh.ov):
            continue
        if any(type(o).__name__ in ("FnOverlay", "LowerThird") for o in sh.ov):
            continue
        if isinstance(b, Clip):
            for pre, txt in NOTE:
                if p.startswith(pre):
                    sh.ov = list(sh.ov) + [Caption(txt, None, 0.3)]
                    break
        elif p.startswith("u_") and _ukey(p[2:-4]) not in OBJ_K:
            sh.ov = list(sh.ov) + [Caption(ILU, None, 0.3)]
        elif p.startswith("f_") and p[2:-4] in ILU_F:
            sh.ov = list(sh.ov) + [Caption(ILU, FC(p[2:-4]), 0.3)]
    return S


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


def _topshade(img, t, dur):
    """Soft dark band behind a title at the top of a bright photo (snow, white skies)."""
    import numpy as np
    h = int(img.shape[0] * 0.27)
    strip = img[:h]
    lum = float(strip[::8, ::8].mean())
    k = min(0.62, max(0.0, (lum - 60) / 130.0) * 0.62)
    if k > 0.02:
        g = (1.0 - k * np.clip(1.25 - np.linspace(0, 1.25, h), 0, 1) ** 0.8).astype(np.float32)[:, None, None]
        img[:h] = (strip * g).astype(img.dtype)


def _shade(S):
    from gfx import BigText
    for sh in S:
        if type(sh.base).__name__ in ("Still", "Clip") and any(isinstance(o, BigText) and o.pos[1] < 0.2 for o in sh.ov) \
                and not any(type(o).__name__ == "Darken" for o in sh.ov):
            sh.ov = [FnOverlay(_topshade)] + list(sh.ov)
    return S


def _room(S):
    """Framed pictures with a title on top get a smaller frame, so the title sits above it."""
    from gfx import BigText, Framed
    for sh in S:
        if isinstance(sh.base, Framed) and any(isinstance(o, BigText) and o.pos[1] < 0.12 for o in sh.ov):
            sh.base.box = (0.76, 0.68)
            sh.base.cyf = 0.51
    return S


def LC(lid, cap, g="archival"):
    return L(lid, Solid("dark_grid"), cap if CAP_LOC in cap else cap + " · " + CAP_LOC, g)


def build():
    S = []

    def add(t, base, ov=(), tr=None, td=0.0, tex=None, post=None, name=""):
        S.append(Shot(t, base, ov, tr, td, tex or {}, post, name))

    def P(t, img, txt, cap=None, sub=None, m="in", g="doc", col=WHITE, size=62, y=0.86, extra=(), tr=None, tex=None):
        ov = [big(txt, 0.1, y, size, col)] if txt else []
        if cap:
            ov.append(Caption(cap, sub, 0.3))
        add(t, kb(img, m, g), ov + list(extra), tr=tr, td=0.15 if tr else 0.0,
            tex=tex or (ARCH if g in ("archival", "faded") else CLEAN))

    def Pu(t, i, txt, m="in", **kw):
        P(t, U(i), txt, m=m, **kw)

    def PF(t, i, txt, cap, m="in", **kw):
        """Flickr photo with its caption and licence credit."""
        P(t, F(i), txt, cap, FC(i), m=m, **kw)

    def PL(t, lid, txt, cap, col=WHITE, size=56, extra=(), g="archival"):
        add(t, LC(lid, cap, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + list(extra),
            tex=ARCH if g == "archival" else CLEAN)

    def PLK(t, lid, txt, cap, m="in", col=WHITE, size=62, g="archival", extra=()):
        """Library of Congress picture full screen (Ken Burns) with its caption."""
        P(t, f"l_{lid}.jpg", txt, cap if CAP_LOC in cap else cap + " · " + CAP_LOC, None, m=m, g=g, col=col, size=size,
          extra=extra)

    def Vt(t, base, txt, col=WHITE, size=64, y=0.86, extra=(), tr=None, tex=CLEAN, post=None):
        lights = [o for o in extra if isinstance(o, FnOverlay)]
        rest = [o for o in extra if not isinstance(o, FnOverlay)]
        add(t, base, lights + ([big(txt, 0.0, y, size, col)] if txt else []) + rest, tr=tr, td=0.15 if tr else 0.0, tex=tex,
            post=post)

    def NP(t, name, txt, start=0.0, col=WHITE, size=64, extra=(), speed=1.0):
        Vt(t, V("np_" + name, None, start, "doc", speed=speed), txt, col, size, extra=extra)

    def B(t, i, txt, m="in", cap="Beartooth Highway", **kw):
        """Photo of the real highway or its mountains."""
        PF(t, i, txt, cap, m, **kw)

    def I(t, i, txt, m="in", **kw):
        """Stand-in photo: 'imagen ilustrativa' and credit."""
        PF(t, i, txt, ILU, m, **kw)

    def H4(t, lid, txt, m="in", cap="Beartooth Highway, 2004", **kw):
        """HAER photo of the highway (2004, black and white), full screen."""
        PLK(t, f"{lid}p", txt, cap, m, **kw)

    def FRM(t, i, txt, cap, g="faded", col=WHITE, size=62):
        """Portrait photo or postcard, framed."""
        add(t, fr(F(i), None, g), ([big(txt, 0.1, 0.065, size, col)] if txt else []) + [Caption(cap, FC(i), 0.3)],
            tex=ARCH if g in ("faded", "archival") else CLEAN)

    def D(t, name, txt, start=0.0, col=WHITE, size=64, extra=(), speed=1.0, **kw):
        """Clip by its full name (dv_, mk_ or np_)."""
        Vt(t, V(name, None, start, "doc", speed=speed), txt, col, size, extra=extra, **kw)

    def NAME(t, img, name, role, txt=None, m="in"):
        """Name card over a picture without that person's face (no portrait of them is used)."""
        add(t, kb(img, m, "doc"), ([big(txt, 0.1, 0.1, 60)] if txt else []) + [LowerThird(name, role, 0.3)], tex=CLEAN)

    def G(t, fn, tr=None, **kw):
        add(t, cus(fn, **kw), [], tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CARD(t, lines, tr=None):
        add(t, *card(lines), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def QUOTE(t, base, text, hl=(), who=None, size=62):
        ov = [Darken(0.62), rich(text, hl, 0.15, step=0.1, y=0.46, size=size, maxw=0.78)]
        if who:
            ov.append(big(who, 1.0, 0.78, 44, YELLOW))
        add(t, base, ov, tex=DARK)

    def Q(t0, text, hl, base, badge):
        add(t0, base, [Darken(0.6), Badge(badge, 0.2, None)] + question(text, hl, size=74), tr="glitch", td=0.3, tex=DARK)

    def MAP(t, name, cams, layers, ov=(), tr="zoom"):
        add(t, mp(name, cams, layers), list(ov), tr=tr, td=0.2 if tr else 0.0, tex=GFX)

    def CNT(t, base, a, b, fmt, sub, size=170, y=0.44, extra=(), tex=CLEAN):
        add(t, base, [Darken(0.45), Counter(a, b, fmt, sub, 0.0, 0.8, (0.5, y), size)] + list(extra), tex=tex)

    def SUBS(t, base, line="VÍAS OLVIDADAS"):
        add(t, base, [Darken(0.45), FnOverlay(G2.subscribe), big(line, 0.2, 0.14, 62, YELLOW)], tex=CLEAN)

    def STAMP(t, base, word, txt=None, tex=CLEAN, size=130):
        add(t, base, [Darken(0.35), Stamp(word, 0.25, RED, (0.5, 0.46), -10, size)] + ([big(txt, 0.1, 0.86, 58)] if txt else []),
            tex=tex)

    def PORT(t, title, base, years=None, sub=None):
        add(t, *portada(title, base, years, sub), tr="flash", td=0.2, tex=CLEAN)

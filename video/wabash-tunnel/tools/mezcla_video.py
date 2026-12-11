"""Reparto de tiempo en pantalla entre fotos, clips de video y gráficos (mapas, diagramas, tarjetas).

Desde diciembre 2026 no hay cuota de video: manda que la imagen corresponda con la voz, y el reparto es solo un
dato. Lo que sí se comprueba es el ritmo: la intro (primeros 30 s) con un corte cada 2,5 s o menos, y el resto
con una media de 2,5–5 s por plano.

uso (desde la carpeta edit/ del proyecto):  python3 ../tools/mezcla_video.py DURACIÓN_LOCUCIÓN
"""
import sys
sys.path.insert(0, '.')
import render

PHOTO = {"Still", "Framed"}
VIDEO = {"Video", "Clip"}


def kind(base):
    """'video', 'foto' o 'grafico'. Seq/Split cuentan como video si algún hijo es un clip, si no como foto si
    alguno es foto."""
    n = type(base).__name__
    if n in VIDEO or getattr(base, "is_clip", False):
        return "video"
    if n in PHOTO:
        return "foto"
    kids = []
    for attr in ("items", "bases", "parts", "children", "seq"):
        v = getattr(base, attr, None)
        if isinstance(v, (list, tuple)):
            kids += [x[1] if isinstance(x, tuple) else x for x in v]
    inner = getattr(base, "base", None)
    if inner is not None:
        kids.append(inner)
    ks = [kind(k) for k in kids if hasattr(k, "__class__")]
    if "video" in ks:
        return "video"
    if "foto" in ks:
        return "foto"
    return "grafico"


INTRO = 30.0


def main():
    total = float(sys.argv[1])
    shots = render.build(total)
    tot = {"video": 0.0, "foto": 0.0, "grafico": 0.0}
    intro_cuts, rest = 0, []
    for s in shots:
        d = s.end - s.start
        tot[kind(s.base)] += d
        if s.start < INTRO:
            intro_cuts += 1
        else:
            rest.append(d)
    fv = tot["video"] + tot["foto"]
    pv = 100 * tot["video"] / fv if fv else 0
    print(f"planos {len(shots)}  ·  video {tot['video']:.0f} s  ·  foto {tot['foto']:.0f} s  ·  gráficos {tot['grafico']:.0f} s")
    print(f"video / (foto + video) = {pv:.1f} %   (dato; la regla es que la imagen corresponda con la voz)")
    intro_rate = INTRO / max(intro_cuts, 1)
    avg = sum(rest) / max(len(rest), 1)
    long_ = sorted(rest, reverse=True)[:5]
    print(f"intro (primeros {INTRO:.0f} s): {intro_cuts} planos, uno cada {intro_rate:.1f} s")
    print(f"resto: {len(rest)} planos, media {avg:.1f} s, los más largos {', '.join(f'{x:.1f}' for x in long_)} s")
    ok = intro_rate <= 2.5 and 2.5 <= avg <= 5.0
    print("OK" if ok else "REVISAR: la intro va lenta o el resto se sale de 2,5–5 s de media")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

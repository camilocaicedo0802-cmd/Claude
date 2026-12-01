"""Reparto de tiempo en pantalla entre fotos, clips de video y gráficos (mapas, diagramas, tarjetas).

Ali pidió (noviembre 2026) 50 % fotos y 50 % video. Este script suma los segundos de cada plano según su base
y avisa si el video queda por debajo del 45 % del tiempo de foto + video. También mide los dos primeros minutos
(ritmo de corte y proporción de video).

uso (desde la carpeta edit/ del proyecto):  python3 ../tools/mezcla_video.py DURACIÓN_LOCUCIÓN
"""
import sys
sys.path.insert(0, '.')
import render

PHOTO = {"Still", "Framed"}
VIDEO = {"Video"}


def kind(base):
    """'video', 'foto' o 'grafico'. Seq/Split cuentan como video si algún hijo es un clip, si no como foto si
    alguno es foto."""
    n = type(base).__name__
    if n in VIDEO or any(c.__name__ == "Video" for c in type(base).__mro__):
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


def main():
    total = float(sys.argv[1])
    shots = render.build(total)
    tot = {"video": 0.0, "foto": 0.0, "grafico": 0.0}
    early = {"video": 0.0, "foto": 0.0, "grafico": 0.0}
    early_cuts, longest_early = 0, 0.0
    for s in shots:
        d = s.end - s.start
        k = kind(s.base)
        tot[k] += d
        if s.start < 120:
            e = min(s.end, 120) - s.start
            early[k] += e
            early_cuts += 1
            longest_early = max(longest_early, d)
    fv = tot["video"] + tot["foto"]
    pv = 100 * tot["video"] / fv if fv else 0
    print(f"planos {len(shots)}  ·  video {tot['video']:.0f} s  ·  foto {tot['foto']:.0f} s  ·  gráficos {tot['grafico']:.0f} s")
    print(f"video / (foto + video) = {pv:.1f} %   (objetivo 50 %, mínimo 45 %)")
    ev = early["video"] + early["foto"]
    pe = 100 * early["video"] / ev if ev else 0
    print(f"primeros 2 min: {early_cuts} planos (uno cada {120 / max(early_cuts, 1):.1f} s), plano más largo {longest_early:.1f} s, "
          f"video {pe:.0f} % del tiempo de foto + video")
    ok = pv >= 45 and 120 / max(early_cuts, 1) <= 3.0
    print("OK" if ok else "REVISAR: falta video o el inicio va lento")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

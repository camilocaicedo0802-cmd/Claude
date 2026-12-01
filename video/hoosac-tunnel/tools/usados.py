"""Lista las imágenes y películas que usa la edición (work/used.json) e imprime los tiempos de los capítulos.

usage (desde la carpeta edit/): python usados.py"""
import json, os, sys
sys.path.insert(0, ".")
import timeline
from gfx import BigText

shots = sorted(timeline.build(), key=lambda s: s.start)
imgs, vids = set(), set()


def walk(b):
    if hasattr(b, "path") and isinstance(getattr(b, "path"), str):
        (vids if any(c.__name__ == "Video" for c in type(b).__mro__) else imgs).add(os.path.basename(b.path))
    for k in ("bases", "parts"):
        for x in getattr(b, k, []) or []:
            walk(x[1] if isinstance(x, tuple) else x)


for s in shots:
    walk(s.base)
    for o in s.ov:
        if isinstance(o, BigText) and (o.text.startswith("CAPÍTULO") or (o.fname == "serif" and o.size >= 100)):
            m, sec = divmod(int(s.start), 60)
            print("SECCIÓN", f"{m}:{sec:02d}", o.text)
json.dump({"imgs": sorted(imgs), "vids": sorted(vids)}, open("../work/used.json", "w"))
print(len(imgs), "imágenes,", len(vids), "películas")

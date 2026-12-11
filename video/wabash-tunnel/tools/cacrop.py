"""Recorte rápido: IDX:BLOQUE[:arriba] -> columna desde el titular, alto = 1,5 × ancho.
uso: python3 tools/cacrop.py work/ca_search.json NOMBRE IDX BLOQUE [ARRIBA_PX] [ALTO_FACTOR]"""
import json, sys
sys.path.insert(0, "tools")
import ca
res = json.load(open(sys.argv[1]))
name, idx, j = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
up = int(sys.argv[5]) if len(sys.argv) > 5 else 250
fac = float(sys.argv[6]) if len(sys.argv) > 6 else 1.5
bl, inf = ca.blocks(res[idx]["service"])
x0, y0, x1, y1 = bl[j]["box"]
x1 = min(x1, inf["width"])
box = [max(0, x0 - 25), max(0, y0 - up), min(inf["width"], x1 + 25), min(inf["height"], y0 + int(fac * (x1 - x0)))]
ca.crop(res, idx, box, name, 1400)

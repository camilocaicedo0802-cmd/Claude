"""Trazado aproximado del tramo cerrado de la SH 87: la línea de costa (relieve Mapzen z12) desplazada tierra adentro.
Escribe assets/map/h8/closed.json con [[lon, lat], ...] de este a oeste."""
import json, math, os
import numpy as np
from PIL import Image
Z = 12
def deg2px(lon, lat, z=Z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
def px2deg(x, y, z=Z):
    n = 256 * 2 ** z
    lon = x / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    return lon, lat
def elev(x, y):
    tx, ty = int(x // 256), int(y // 256)
    a = np.asarray(Image.open(f"assets/map/tiles/{Z}_{tx}_{ty}.png").convert("RGB")).astype(np.float32)
    px, py = int(x % 256), int(y % 256)
    r, g, b = a[py, px]
    return r * 256 + g + b / 256 - 32768
E, Wl = (-94.079, 29.666), (-94.388, 29.550)
res = 156543.03 * math.cos(math.radians(29.6)) / 2 ** Z  # m per px
pts = []
for i in range(0, 61):
    lon = E[0] + (Wl[0] - E[0]) * i / 60
    lat_guess = E[1] + (Wl[1] - E[1]) * i / 60
    x, y = deg2px(lon, lat_guess)
    # walk south from 1.5 km inland until the sea (elev <= 0.3 for 4 px)
    yy = y - 1500 / res
    run = 0
    while yy < y + 3000 / res:
        if elev(x, yy) <= 0.3:
            run += 1
            if run >= 4:
                break
        else:
            run = 0
        yy += 1
    shore = yy - 4
    pts.append(px2deg(x, shore - 110 / res))
json.dump([[round(a, 5), round(b, 5)] for a, b in pts], open("assets/map/h8/closed.json", "w"))
print(pts[0], pts[30], pts[-1])

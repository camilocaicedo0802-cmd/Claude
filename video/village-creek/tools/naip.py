"""Aerial base maps from USDA NAIP (public domain) through the USGS The National Map image service.

usage: python3 tools/naip.py NAME Z lon0,lat0,lon1,lat1
Writes assets/map/vc/naip_NAME.jpg aligned to the web-mercator tile grid of zoom Z (same pixel space as
maps.BaseMap(NAME, Z, bbox)), fetched in pieces of at most 2048 px."""
import io, math, sys, time, urllib.request
from PIL import Image

URL = ("https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/exportImage?"
       "bbox={},{},{},{}&bboxSR=3857&imageSR=3857&size={},{}&format=jpg&f=image")
R = 6378137.0


def deg2px(lon, lat, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n


def px2m(x, y, z):
    n = 256 * 2 ** z
    return x / n * 2 * math.pi * R - math.pi * R, math.pi * R - y / n * 2 * math.pi * R


name, z = sys.argv[1], int(sys.argv[2])
lon0, lat0, lon1, lat1 = map(float, sys.argv[3].split(","))
x0, y0 = deg2px(lon0, lat1, z)
x1, y1 = deg2px(lon1, lat0, z)
tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
W, H = (tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256
out = Image.new("RGB", (W, H))
step = 2048
for py in range(0, H, step):
    for px in range(0, W, step):
        w, h = min(step, W - px), min(step, H - py)
        ax, ay = tx0 * 256 + px, ty0 * 256 + py
        mx0, my1 = px2m(ax, ay, z)
        mx1, my0 = px2m(ax + w, ay + h, z)
        for i in range(4):
            try:
                d = urllib.request.urlopen(URL.format(mx0, my0, mx1, my1, w, h), timeout=120).read()
                out.paste(Image.open(io.BytesIO(d)).convert("RGB"), (px, py))
                break
            except Exception as e:  # noqa: BLE001
                print("retry", e); time.sleep(5 * (i + 1))
        time.sleep(1)
out.save(f"assets/map/vc/naip_{name}.jpg", quality=92)
print(name, z, W, H, (tx0, ty0, tx1, ty1))

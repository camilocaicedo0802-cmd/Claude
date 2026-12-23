"""Periódicos de Chronicling America (Library of Congress): buscar, localizar la noticia con el OCR y recortarla.

Los periódicos de antes de 1929 están en dominio público. Se citan como «Chronicling America, Library of
Congress» con el título y la fecha del periódico.

uso:
  python3 tools/ca.py search work/ca_search.json "consulta" DESDE HASTA [N]     # fechas AAAA-MM-DD
  python3 tools/ca.py find work/ca_search.json IDX palabra1 palabra2 ...         # bloques del OCR con esas palabras
  python3 tools/ca.py crop work/ca_search.json IDX x0 y0 x1 y1 NOMBRE [ANCHO]    # recorte (píxeles de la página)
       → assets/img/ca_NOMBRE.jpg y registro en work/ca.json (para los créditos)
  python3 tools/ca.py auto work/ca_search.json IDX NOMBRE palabra1 palabra2 ...  # recorta el mejor bloque + titular
"""
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from PIL import Image

UA = {"User-Agent": "DocResearch/1.0"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def service_of(r):
    u = r["image_url"][0]
    m = re.search(r"/iiif/(service:[^/]+)/", u)
    return m.group(1)


def search(out, q, d0, d1, n=25):
    url = ("https://www.loc.gov/collections/chronicling-america/?" +
           urllib.parse.urlencode({"q": q, "dates": f"{d0}/{d1}", "fo": "json", "c": n}))
    d = json.loads(get(url))
    try:
        res = json.load(open(out))
    except FileNotFoundError:
        res = []
    seen = {r["id"] for r in res}
    for r in d.get("results", []):
        if r["id"] in seen or not r.get("image_url"):
            continue
        res.append({"id": r["id"], "date": r.get("date"), "title": r.get("title"), "q": q,
                    "service": service_of(r)})
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    for i, r in enumerate(res):
        if r["q"] == q:
            print(i, r["date"], r["title"][:90])


def alto(service):
    path = service.replace("service:", "").replace(":", "/")
    return get(f"https://tile.loc.gov/storage-services/service/{path}.xml")


def info(service):
    return json.loads(get(f"https://tile.loc.gov/image-services/iiif/{service}/info.json"))


def blocks(service):
    x = alto(service)
    root = ET.fromstring(x)
    ns = {"a": root.tag.split("}")[0].strip("{")}
    page = root.find(".//a:Page", ns)
    inf = info(service)
    sx = inf["width"] / float(page.get("WIDTH"))
    sy = inf["height"] / float(page.get("HEIGHT"))
    out = []
    for tb in root.iter(f"{{{ns['a']}}}TextBlock"):
        words = [s.get("CONTENT") for s in tb.iter(f"{{{ns['a']}}}String")]
        hp, vp = float(tb.get("HPOS")), float(tb.get("VPOS"))
        w, h = float(tb.get("WIDTH")), float(tb.get("HEIGHT"))
        out.append({"box": [int(hp * sx), int(vp * sy), int((hp + w) * sx), int((vp + h) * sy)],
                    "text": " ".join(words)})
    return out, inf


def score(text, kws):
    t = text.lower()
    return sum(t.count(k.lower()) for k in kws)


def find(res, idx, kws):
    r = res[idx]
    bl, inf = blocks(r["service"])
    print(r["date"], r["title"][:80], f"{inf['width']}x{inf['height']}")
    ranked = sorted(((score(b["text"], kws), i) for i, b in enumerate(bl)), reverse=True)
    for s, i in ranked[:8]:
        if s == 0:
            break
        b = bl[i]
        print(f"  [{i}] hits={s} box={b['box']}  {b['text'][:160]}")
    return bl, inf


def crop(res, idx, box, name, width=2200):
    r = res[idx]
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    url = f"https://tile.loc.gov/image-services/iiif/{r['service']}/{x0},{y0},{w},{h}/full/0/default.jpg"
    im = Image.open(io.BytesIO(get(url))).convert("L")
    if im.width > width:
        im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    path = f"assets/img/ca_{name}.jpg"
    im.save(path, quality=92)
    try:
        reg = json.load(open("work/ca.json"))
    except FileNotFoundError:
        reg = {}
    reg[f"ca_{name}"] = {"title": r["title"], "date": r["date"], "url": r["id"], "box": box}
    json.dump(reg, open("work/ca.json", "w"), indent=1, ensure_ascii=False)
    print("saved", path, im.size)


def auto(res, idx, name, kws):
    bl, inf = find(res, idx, kws)
    best = max(range(len(bl)), key=lambda i: score(bl[i]["text"], kws))
    x0, y0, x1, y1 = bl[best]["box"]
    # el titular suele ser el bloque (o bloques) justo encima en la misma columna
    for b in sorted(bl, key=lambda b: -b["box"][3]):
        bx0, by0, bx1, by1 = b["box"]
        overlap = min(x1, bx1) - max(x0, bx0)
        if by1 <= y0 + 5 and y0 - by1 < 400 and overlap > 0.5 * (x1 - x0):
            y0 = min(y0, by0)
            x0, x1 = min(x0, bx0), max(x1, bx1)
            if y0 - by0 > 0 and b["text"].isupper():
                break
    y1 = min(y1, y0 + int(1.6 * (x1 - x0)) + 400)
    pad = 30
    box = [max(0, x0 - pad), max(0, y0 - pad), min(inf["width"], x1 + pad), min(inf["height"], y1 + pad)]
    crop(res, idx, box, name)


def main():
    cmd, path = sys.argv[1], sys.argv[2]
    a = sys.argv[3:]
    if cmd == "search":
        search(path, a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 25)
        return
    res = json.load(open(path))
    if cmd == "find":
        find(res, int(a[0]), a[1:])
    elif cmd == "crop":
        crop(res, int(a[0]), [int(v) for v in a[1:5]], a[5], int(a[6]) if len(a) > 6 else 2200)
    elif cmd == "auto":
        auto(res, int(a[0]), a[1], a[2:])


if __name__ == "__main__":
    main()

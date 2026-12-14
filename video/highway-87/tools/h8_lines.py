"""Ordered lon/lat polylines of named roads from the TIGER extract (chains the segments end to end)."""
import json, math, sys

g = json.load(open("assets/map/h8/roads_tiger.geojson"))


def segs(name, box=None):
    out = []
    for f in g["features"]:
        if f["properties"].get("name") != name:
            continue
        geo = f["geometry"]
        parts = geo["coordinates"] if geo["type"] == "MultiLineString" else [geo["coordinates"]]
        for p in parts:
            if box and not all(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in p):
                continue
            out.append([tuple(c) for c in p])
    return out


def chain(parts):
    parts = [p for p in parts if len(p) > 1]
    if not parts:
        return []
    # start from the easternmost end
    best = max(range(len(parts)), key=lambda i: max(parts[i][0][0], parts[i][-1][0]))
    cur = parts.pop(best)
    if cur[0][0] < cur[-1][0]:
        cur = cur[::-1]
    line = list(cur)
    while parts:
        end = line[-1]
        d = [(min(math.dist(end, p[0]), math.dist(end, p[-1])), i) for i, p in enumerate(parts)]
        dd, i = min(d)
        if dd > 0.02:
            break
        p = parts.pop(i)
        if math.dist(end, p[-1]) < math.dist(end, p[0]):
            p = p[::-1]
        line += p[1:]
    return line


def thin(line, step=0.004):
    out = [line[0]]
    for p in line[1:]:
        if math.dist(p, out[-1]) >= step:
            out.append(p)
    if out[-1] != line[-1]:
        out.append(line[-1])
    return [(round(x, 5), round(y, 5)) for x, y in out]


res = {}
res["sh87_east"] = thin(chain(segs("State Hwy 87", (-94.09, 29.6, -93.85, 29.93))))
res["sh87_west"] = thin(chain(segs("State Hwy 87", (-94.86, 29.25, -94.38, 29.6))))
for nm in ("State Hwy 73", "State Hwy 124", "State Hwy 82"):
    res[nm] = thin(chain(segs(nm)))
for k, v in res.items():
    print(k, len(v), v[:2], v[-2:])
json.dump(res, open("assets/map/h8/lines.json", "w"))

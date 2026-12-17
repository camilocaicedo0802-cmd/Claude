"""Polilíneas ordenadas de las carreteras del episodio a partir de TIGER/Line (camino más corto sobre los tramos)."""
import heapq, json, math
from collections import defaultdict

g = json.load(open("assets/map/h7/roads_tiger.geojson"))
K = math.cos(math.radians(37.1))


def dist(a, b):
    return math.hypot((a[0] - b[0]) * K, a[1] - b[1])


def graph(names, box=None, bridge=0.0004):
    adj = defaultdict(list)
    nodes = set()
    for f in g["features"]:
        if f["properties"]["name"] not in names:
            continue
        pts = [tuple(p) for p in f["geometry"]["coordinates"]]
        if box and not any(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in pts):
            continue
        for a, b in zip(pts, pts[1:]):
            d = dist(a, b)
            adj[a].append((b, d)); adj[b].append((a, d)); nodes.update((a, b))
    # bridge small gaps between tramos (spatial hash)
    cell = defaultdict(list)
    for n in nodes:
        cell[(int(n[0] / bridge), int(n[1] / bridge))].append(n)
    for n in nodes:
        cx, cy = int(n[0] / bridge), int(n[1] / bridge)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for m in cell[(cx + dx, cy + dy)]:
                    if m != n and dist(n, m) < bridge:
                        adj[n].append((m, dist(n, m) * 3))
    return adj, nodes


def path(names, start, end, box=None, bridge=0.0004):
    adj, nodes = graph(names, box, bridge)
    s = min(nodes, key=lambda n: dist(n, start)); e = min(nodes, key=lambda n: dist(n, end))
    best = {s: 0.0}; prev = {}; q = [(0.0, s)]
    while q:
        d, n = heapq.heappop(q)
        if n == e:
            break
        if d > best.get(n, 1e9):
            continue
        for m, w in adj[n]:
            nd = d + w
            if nd < best.get(m, 1e9):
                best[m] = nd; prev[m] = n; heapq.heappush(q, (nd, m))
    out = [e]
    while out[-1] != s:
        out.append(prev[out[-1]])
    return out[::-1]


def thin(line, step=0.0006):
    out = [line[0]]
    for p in line[1:]:
        if dist(p, out[-1]) >= step:
            out.append(p)
    if out[-1] != line[-1]:
        out.append(line[-1])
    return [(round(x, 5), round(y, 5)) for x, y in out]


def length_mi(line):
    return sum(dist(a, b) for a, b in zip(line, line[1:])) * 111.2 / 1.609


res = {}
res["sr17"] = path({"State Rte 17", "Hwy 17"}, (-122.0234, 36.9851), (-121.9300, 37.3227))
res["sr9"] = path({"State Rte 9", "Hwy 9", "Big Basin Way", "Congress Springs Rd", "River St"},
                  (-122.0258, 36.9850), (-122.0230, 37.2565), box=(-122.20, 36.95, -121.95, 37.30), bridge=0.012)
res["old"] = path({"Old Santa Cruz Hwy", "Santa Cruz Hwy"}, (-121.9758, 37.1277), (-121.9870, 37.2050))
for k, v in res.items():
    print(k, len(v), "%.1f mi" % length_mi(v), v[0], v[-1])
json.dump({k: thin(v) for k, v in res.items()}, open("assets/map/h7/lines.json", "w"))

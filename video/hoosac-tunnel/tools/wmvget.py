"""Download Wikimedia Commons videos (a transcoded derivative up to 1080p, or the original if smaller), politely.
usage: python -I wmvget.py DB.json OUTDIR "substring of title" ...   -> OUTDIR/wv_<n>.webm and DB entry 'file'"""
import json, os, re, subprocess, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wm
dbp, out = sys.argv[1], sys.argv[2]
db = json.load(open(dbp))
os.makedirs(out, exist_ok=True)
for sub in sys.argv[3:]:
    ks = [k for k in db if sub.lower() in k.lower()]
    if not ks:
        print("NOT IN DB", sub, flush=True); continue
    k = ks[0]; e = db[k]
    if e.get("file") and os.path.exists(e["file"]):
        print("have", e["file"], flush=True); continue
    d = wm.api({"action": "query", "titles": k, "prop": "videoinfo", "viprop": "derivatives|url|size"})
    pg = next(iter(d["query"]["pages"].values()))
    vi = (pg.get("videoinfo") or [{}])[0]
    best = None
    for dv in vi.get("derivatives", []):
        h = int(dv.get("height") or 0); w = int(dv.get("width") or 0)
        if "video/webm" not in dv.get("type", "") or max(w, h) > 1920:
            continue
        if best is None or w * h > int(best.get("width") or 0) * int(best.get("height") or 0):
            best = dv
    src = best["src"] if best and int(best.get("width") or 0) * int(best.get("height") or 0) < (e["w"] or 0) * (e["h"] or 0) else e["url"]
    ext = os.path.splitext(urllib.parse.urlparse(src).path)[1] or ".webm"
    n = re.sub(r"[^A-Za-z0-9]+", "_", k[5:45]).strip("_")
    fn = os.path.join(out, f"wv_{n}{ext}")
    for i in range(6):
        p = subprocess.run(["curl", "-sS", "-L", "-m", "900", "-A", wm.UA, "-o", fn + ".part", "-w", "%{http_code}", src],
                           capture_output=True, text=True)
        if p.stdout.strip() == "200":
            os.replace(fn + ".part", fn); break
        print("retry", p.stdout.strip(), k, flush=True); time.sleep(30 * (i + 1))
    else:
        print("FAIL", k, flush=True); continue
    e["file"], e["src"] = fn, src
    json.dump(db, open(dbp, "w"), indent=1)
    print("got", fn, os.path.getsize(fn) // 1000000, "MB", flush=True)
    time.sleep(3)

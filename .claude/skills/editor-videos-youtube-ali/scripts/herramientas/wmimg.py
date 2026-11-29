"""Download chosen Commons images from work/wm_img.json by title substring (one at a time, long backoff on 429).
usage: python -I wmimg.py PICKS.txt   -> assets/img/w_<slug>.jpg, records 'file' in work/wm_img.json"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wm
db = json.load(open("work/wm_img.json"))
for sub in [l.strip() for l in open(sys.argv[1]) if l.strip()]:
    ks = [k for k in db if sub.lower() in k.lower() and not k.lower().endswith((".tif", ".svg", ".djvu", ".pdf"))]
    if not ks:
        print("NOT FOUND", sub, flush=True); continue
    k = ks[0]; e = db[k]
    slug = re.sub(r"[^A-Za-z0-9]+", "_", k[5:60]).strip("_")
    fn = f"assets/img/w_{slug}.jpg"
    if os.path.exists(fn):
        e["file"] = fn; continue
    src = e["thumb"] if (e.get("w") or 0) > 1920 and e.get("thumb") else e["url"]
    p = subprocess.run(["curl", "-sS", "-L", "-m", "300", "-A", wm.UA, "-o", fn + ".part", "-w", "%{http_code}", src],
                       capture_output=True, text=True)
    if p.stdout.strip() != "200":
        print("later", p.stdout.strip(), sub, flush=True)
        if os.path.exists(fn + ".part"):
            os.remove(fn + ".part")
        time.sleep(90); continue
    tmp = fn + ".part"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-q:v", "2", fn])
    os.remove(tmp)
    if not os.path.exists(fn):
        print("CONVERT FAIL", sub, flush=True); continue
    e["file"] = fn
    json.dump(db, open("work/wm_img.json", "w"), indent=1)
    print("got", fn, flush=True)
    time.sleep(6)
json.dump(db, open("work/wm_img.json", "w"), indent=1)

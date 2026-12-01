"""DVIDS (US Department of Defense) videos: fetch the video page, keep it only if it says PUBLIC DOMAIN, download
the 1920x1080 mp4 (or the largest one up to 1080p).
usage: python dvget.py DB.json OUTDIR id1 id2 ...   -> OUTDIR/dv_<id>.mp4, DB[id] = {title, page, src, file}"""
import json, os, re, subprocess, sys, time
UA = "Mozilla/5.0 (X11; Linux x86_64) DPDoc/1.0"
dbp, out = sys.argv[1], sys.argv[2]
db = json.load(open(dbp)) if os.path.exists(dbp) else {}
os.makedirs(out, exist_ok=True)


def curl(url, dest=None):
    a = ["curl", "-sS", "-L", "-m", "600", "-A", UA, "-w", "\n%{http_code} %{url_effective}", url]
    if dest:
        a[1:1] = ["-o", dest]
    p = subprocess.run(a, capture_output=True)
    body, _, tail = p.stdout.rpartition(b"\n")
    code, _, eff = tail.decode().partition(" ")
    return code, eff, body.decode("utf-8", "ignore")


for vid in sys.argv[3:]:
    fn = os.path.join(out, f"dv_{vid}.mp4")
    if os.path.exists(fn):
        print("have", vid, flush=True); continue
    code, page, h = curl(f"https://www.dvidshub.net/video/{vid}")
    if code != "200":
        print("FAIL page", vid, code, flush=True); time.sleep(5); continue
    if "PUBLIC DOMAIN" not in h:
        print("SKIP not public domain", vid, flush=True); continue
    srcs = re.findall(r'https://[^"\s]*?-(\d+)x(\d+)-\d+k\.mp4', h)
    urls = re.findall(r'https://[^"\s]*?-\d+x\d+-\d+k\.mp4', h)
    best = None
    for u, (w, hh) in zip(urls, srcs):
        w, hh = int(w), int(hh)
        if max(w, hh) <= 1920 and (best is None or w * hh > best[1]):
            best = (u, w * hh)
    if not best:
        plain = re.findall(r'https://d34w7g4gy10iej\.cloudfront\.net/video/[^"\s]*?\.mp4', h)
        if plain:
            best = (plain[0], 0)
    if not best:
        print("NO MP4", vid, flush=True); continue
    t = re.search(r"<title>([^<]+)</title>", h)
    code, _, _ = curl(best[0], fn + ".part")
    if code != "200":
        print("FAIL dl", vid, code, flush=True); continue
    os.replace(fn + ".part", fn)
    db[vid] = {"id": vid, "title": (t.group(1).split("|")[0].strip() if t else ""), "page": page, "src": best[0],
               "file": fn, "license": "Public domain (US DoD, DVIDS)"}
    json.dump(db, open(dbp, "w"), indent=1)
    print("got", vid, os.path.getsize(fn) // 1000000, "MB", db[vid]["title"][:70], flush=True)
    time.sleep(4)

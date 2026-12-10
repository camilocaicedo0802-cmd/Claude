import json, os, sys, time
sys.path.insert(0, "/home/user/zw/tools")
import wm
out = sys.argv[1]
L = json.load(open(out)) if os.path.exists(out) else {}
for q in sys.argv[2:]:
    try:
        L[q] = wm.search(q, limit=50)
    except Exception as e:
        print("ERR", q, e); continue
    json.dump(L, open(out, "w"))
    ok = [r for r in L[q] if ("SA" not in r["license"] and "NC" not in r["license"] and "ND" not in r["license"])]
    print("##", q, len(L[q]), "ok", len(ok), flush=True)
    for r in ok:
        print(f"  {r['w']}x{r['h']} [{r['license']}] {r['title'][5:110]}")
    time.sleep(2)

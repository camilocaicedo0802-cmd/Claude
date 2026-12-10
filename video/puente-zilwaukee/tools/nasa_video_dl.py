import json, subprocess, os
a = json.load(open("assets.json"))
want = {"KSC-20250222": ("bridgedemo", "orig"), "MAF_071724": ("pegasus_aerial", "large"), "KSC-20190927-MH-GEB02": ("barge_arrive", "orig"),
        "KSC-20190927-MH-GEB01": ("barge_approach", "orig"), "KSC-20210318": ("crane_oc", "orig"), "KSC-20191001": ("lh2_construction", "orig"),
        "GSFC_20120703": ("snow_montage", "orig"), "GSFC_20170213": ("snowex", "orig"), "SIDRM": ("ice_timelapse", "orig"),
        "MSFC_LVSA": ("pegasus_broll", "orig"), "MAF_2025": ("maf_production", "large"), "Marshall Night": ("night_stars", "orig")}
for nid, hs in a.items():
    for pre, (name, q) in want.items():
        if nid.startswith(pre):
            h = next((x for x in hs if x.endswith(f"~{q}.mp4")), None)
            if not h: continue
            out = f"{name}.mp4"
            if os.path.exists(out): continue
            r = subprocess.run(["curl", "-sS", "-L", "-m", "1200", "-A", "Mozilla/5.0 DocResearch/1.0", "-o", out + ".part", "-w", "%{http_code}",
                                h.replace(" ", "%20").replace("http://", "https://")], capture_output=True, text=True)
            if r.stdout.strip() == "200":
                os.replace(out + ".part", out); print("ok", name, os.path.getsize(out) // 1000000, flush=True)
            else:
                print("fail", name, r.stdout, r.stderr[:100], flush=True)

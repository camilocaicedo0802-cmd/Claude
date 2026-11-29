"""Search Wikimedia Commons for video files (webm/ogv) with free licenses.
usage: python -I wmvid.py OUT.json "query" ...   (appends; keeps PD, CC0, CC BY; drops SA/NC/ND)"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wm
out = sys.argv[1]
db = json.load(open(out)) if os.path.exists(out) else {}
for q in sys.argv[2:]:
    d = wm.api({"action": "query", "generator": "search", "gsrsearch": q + " filetype:video", "gsrnamespace": 6,
                "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime",
                "iiextmetadatafilter": "LicenseShortName|Artist|DateTimeOriginal|ImageDescription|Credit"})
    n = 0
    for p in d.get("query", {}).get("pages", {}).values():
        ii = p["imageinfo"][0]
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "")
        if any(x in lic for x in ("SA", "NC", "ND")) or not lic:
            continue
        db[p["title"]] = {"title": p["title"], "q": q, "license": lic, "url": ii["url"], "w": ii.get("width"),
                          "h": ii.get("height"), "dur": ii.get("duration"), "size": ii.get("size"),
                          "artist": wm.clean(em.get("Artist", {}).get("value", "")),
                          "desc": wm.clean(em.get("ImageDescription", {}).get("value", ""))[:300],
                          "page": ii.get("descriptionurl")}
        n += 1
    print(q, n, flush=True)
    json.dump(db, open(out, "w"), indent=1)
    time.sleep(2)

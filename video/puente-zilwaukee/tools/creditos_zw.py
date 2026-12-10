"""Créditos completos del Puente Zilwaukee -> entrega/creditos_completos.txt (desde la carpeta del proyecto)."""
import collections, json, os

used = json.load(open("work/used.json"))
load = lambda p: json.load(open(p)) if os.path.exists(p) else {}
F, L, WM, MK, U = load("work/flickr.json"), load("work/loc.json"), load("work/wm_reg.json"), load("work/mixkit.json"), load("work/unsplash.json")
imgs, vids = used["imgs"], used["vids"]
uid = lambda f: f[2:-4]
out = ["CRÉDITOS COMPLETOS — EL PUENTE ZILWAUKEE", "=" * 40, "",
       "MÚSICA — Banda sonora original compuesta y sintetizada para este video."]

by = collections.defaultdict(list)
for f in imgs:
    if f.startswith("f_") and uid(f) in F:
        r = F[uid(f)]
        by[(r["author"], r["alias"], r["license"])].append(r)
if by:
    out += ["", "FOTOGRAFÍAS DE FLICKR"]
    for (a, alias, lic), rs in sorted(by.items(), key=lambda x: -len(x[1])):
        out.append(f"  · {a} — {lic}:")
        for r in rs:
            out.append(f"      https://www.flickr.com/photos/{alias}/{r['id']}/")

wim = [f for f in imgs if f in WM]
if wim:
    out += ["", "WIKIMEDIA COMMONS"]
    for f in wim:
        r = WM[f]
        out.append(f"  · «{r['title'][5:].rsplit('.', 1)[0]}» — {r['artist'].split(' (')[0]} — {r['license']} — {r['page']}")

loc = [f for f in imgs if f.startswith("l_")]
if loc:
    out += ["", "LIBRARY OF CONGRESS — Prints & Photographs Division (dominio público / sin restricciones conocidas)"]
    for f in loc:
        r = L.get(uid(f))
        if not r:
            continue
        d = f" ({str(r.get('date'))[:4]})" if r.get("date") else ""
        svc = r.get("svc", "")
        tag = (" — Carol M. Highsmith Archive" if ":highsm:" in svc else " — HABS/HAER" if "habshaer" in svc else
               " — Farm Security Administration / Office of War Information" if ":fsa" in svc else "")
        t = r["title"] if len(r["title"]) <= 60 else r["title"][:57].rstrip() + "…"
        out.append(f"  · «{t}»{d}{tag} — {r['url']}")

NPS = {"kayak": ("Kayaking - Aerial", "EFBB718B-0849-4D9E-9544-6365FAA5B3BA"),
       "smi": ("SMI Aerial", "A750DA52-12C6-4F76-99A8-D2A4E180E174"),
       "snow": ("PO Winter Aerial", "37FDAC16-D4CB-4800-B70C-BAAB74EE703D"),
       "dune": ("Dune Plateau from Lake Michigan Overlook - sunset", "C3802084-8F13-4B9D-8DEA-BEEDFD107F93"),
       "pof": ("DJI_0003.MOV POF b-roll", "D7721F5B-6B33-4BDF-B337-4CDBC8369F0F"),
       "night": ("The Night Sky at Sleeping Bear Dunes", "5B5370C3-D358-4093-83FA-E5805F0FFAC7"),
       "winter": ("Winter at Sleeping Bear Dunes", "5F728A28-AAEA-427A-B28A-2455543368E6"),
       "pw": ("Pierce Stocking Scenic Drive Lake Michigan Overlook in winter", "F0ACCA4E-1037-425A-A173-709E53961E53")}
NPS_OF = [("kayak", "kayak"), ("smi_", "smi"), ("snow_", "snow"), ("dune_", "dune"), ("pof_", "pof"), ("dusk", "night"),
          ("moon", "night"), ("stars", "night"), ("nightlake", "night"), ("w_", "winter"), ("ice_", "winter"), ("pw", "pw")]
keys = []
for v in vids:
    if v.startswith("np_"):
        n = v[3:-4]
        k = next((s for p, s in NPS_OF if n.startswith(p)), None)
        if k and k not in keys:
            keys.append(k)
if keys:
    out += ["", "VIDEO DEL SERVICIO DE PARQUES NACIONALES DE EE. UU. (NPS, obra del gobierno federal: dominio público; "
                "imágenes ilustrativas de Sleeping Bear Dunes, Pictured Rocks y otros parques de Michigan)"]
    for k in keys:
        t, i = NPS[k]
        out.append(f"  · «{t}» — https://www.nps.gov/media/video/view.htm?id={i}")

NASA = {"bas": "KSC-20190927-MH-GEB01_0001-SLS_Core_Stage_Pathfinder_Barge_Approaches_KSC-3231479",
        "barge": "KSC-20190927-MH-GEB01_0001-SLS_Core_Stage_Pathfinder_Barge_Approaches_KSC-3231479",
        "tug": "KSC-20190927-MH-GEB02_0001-SLS_Core_Stage_Pathfinder_Barge_Arrives_at_KSC-3231479",
        "aer": "MAF_071724_Pegasus Aerials_BH",
        "con": "KSC-20191001-MH-CMS01_0001-LH2_Footage_Capture_at_Pad_39B_Tank_Construction-3231858",
        "crane": "KSC-20210318-MH-KLS01-0001-Crane_Replacement_O&C-3270540",
        "maf": "MAF_2025_CS3_CS4_Production",
        "plow": "GSFC_20120703_GPM_m11067_Snow_montage", "wriver": "GSFC_20120703_GPM_m11067_Snow_montage",
        "snowsun": "GSFC_20120703_GPM_m11067_Snow_montage", "snowleaf": "GSFC_20120703_GPM_m11067_Snow_montage",
        "snowforest": "GSFC_20170213_SnowEx_m12490_GroundMesa2", "snowrock": "GSFC_20170213_SnowEx_m12490_GroundMesa2",
        "mtriver": "GSFC_20170213_SnowEx_m12490_GroundMesa2", "snowlake": "GSFC_20170213_SnowEx_m12490_GroundMesa2",
        "riv": "MSFC_LVSA II & III Pegasus B-Roll PKG", "nightwork": "MSFC_LVSA II & III Pegasus B-Roll PKG"}
nas = []
for v in vids:
    if v.startswith("dv_"):
        n = v[3:-4]
        k = next((p for p in sorted(NASA, key=len, reverse=True) if n.startswith(p)), None)
        if k and NASA[k] not in nas:
            nas.append(NASA[k])
if nas:
    out += ["", "VIDEO DE LA NASA (dominio público; imágenes ilustrativas: barcazas y remolcadores, un puente levadizo de Florida, "
                "obras, grúas y nieve de otros lugares)"]
    for i in nas:
        out.append(f"  · «{i}» — https://images.nasa.gov/details/{i.replace(' ', '%20')}")

clips = [v for v in vids if v.startswith("mk_")]
if clips:
    out += ["", "CLIPS DE VIDEO — Mixkit (Mixkit Stock Video Free License: https://mixkit.co/license/#videoFree)"]
    out.append("  · " + "; ".join((MK.get(v[3:-4], {}).get("title") or "").replace(" - Free Stock Video", "").strip() + f" (#{v[3:-4]})"
                                 for v in clips) + ".")
names = sorted({U[uid(f)] for f in imgs if f.startswith("u_") and uid(f) in U}, key=str.lower)
if names:
    out += ["", "FOTOGRAFÍAS DE UNSPLASH (licencia Unsplash: https://unsplash.com/license)", "  " + ", ".join(names) + "."]
out += ["", "MAPAS Y DATOS",
        "  · Relieve: Mapzen / Tilezen Terrain Tiles (Amazon Open Data) — datos SRTM, USGS y otros",
        "  · Ríos, lagos, costas, límites y carreteras generales: Natural Earth (dominio público)",
        "  · Río Saginaw, I-75 e I-675: USGS The National Map — National Hydrography Dataset y National Transportation Dataset "
        "(a partir de TIGER, Census Bureau; dominio público)",
        "", "GRÁFICOS, ANIMACIONES Y EFECTOS DE SONIDO: creación propia.",
        "Los diagramas del puente, del levadizo, de las cargas y de los cables son recreaciones ilustrativas (escala exagerada donde se indica).",
        "Las imágenes de otros puentes, autopistas, barcos, obras y paisajes se rotulan en pantalla como «Imagen ilustrativa»."]
txt = "\n".join(out) + "\n"
os.makedirs("entrega", exist_ok=True)
open("entrega/creditos_completos.txt", "w").write(txt)
print(len(txt), "caracteres")

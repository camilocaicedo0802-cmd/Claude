"""Créditos completos de la Beartooth Highway -> entrega/creditos_completos.txt (desde la carpeta del proyecto)."""
import collections, json, os

used = json.load(open("work/used.json"))
load = lambda p: json.load(open(p)) if os.path.exists(p) else {}
F, L, WM, MK, U = load("work/flickr.json"), load("work/loc.json"), load("work/wm_reg.json"), load("work/mixkit.json"), load("work/unsplash.json")
if isinstance(U, list):
    U = {r["id"]: r["author"] for r in U}
imgs, vids = used["imgs"], used["vids"]
uid = lambda f: f[2:-4]
out = ["CRÉDITOS COMPLETOS — BEARTOOTH HIGHWAY", "=" * 40, "",
       "MÚSICA — Banda sonora original compuesta y sintetizada para este video."]

by = collections.defaultdict(list)
for f in imgs:
    if f.startswith("f_") and uid(f) in F:
        r = F[uid(f)]
        by[(r["author"], r["alias"], r["license"])].append(r)
if by:
    out += ["", "FOTOGRAFÍAS DE FLICKR (cada foto está en https://www.flickr.com/photos/AUTOR/NÚMERO/)"]
    for (a, alias, lic), rs in sorted(by.items(), key=lambda x: -len(x[1])):
        ids = ", ".join(str(r["id"]) for r in rs)
        out.append(f"  · {a} — {lic} — https://www.flickr.com/photos/{alias}/ (fotos {ids})")

wim = [f for f in imgs if f in WM]
if wim:
    out += ["", "WIKIMEDIA COMMONS"]
    for f in wim:
        r = WM[f]
        out.append(f"  · «{r['title'][5:].rsplit('.', 1)[0]}» — {r['artist'].split(' (')[0]} — {r['license']} — {r['page']}")

loc = [f for f in imgs if f.startswith("l_")]
haer = [f for f in loc if f.startswith("l_364")]
if loc:
    out += ["", "LIBRARY OF CONGRESS — Prints & Photographs Division (dominio público / sin restricciones conocidas)"]
    if haer:
        out.append(f"  · «Beartooth Highway, Red Lodge, Montana to Cooke City, Montana» — HAER WY-92, fotos de David Killam (2004), {len(haer)} fotos "
                   "(recortadas y viradas) — https://www.loc.gov/item/wy0518/")
    for f in loc:
        r = L.get(uid(f))
        if not r or f in haer:
            continue
        d = f" ({str(r.get('date'))[:4]})" if r.get("date") else ""
        svc = r.get("svc", "")
        tag = " — HABS/HAER" if "habshaer" in svc else " — Farm Security Administration / Office of War Information" if ":fsa" in svc else ""
        t = r["title"] if len(r["title"]) <= 60 else r["title"][:57].rstrip() + "…"
        out.append(f"  · «{t}»{d}{tag} — {r['url']}")

USGS = {"0067": "C. E. Meyer", "0068": "C. E. Meyer", "0069": "C. E. Meyer", "0070": "C. E. Meyer", "0071": "R. A. Haugerud",
        "0072": "J. C. Tinsley", "0075": "C. E. Meyer", "0046": "J. K. Nakata", "0049": "J. K. Nakata", "0056": "J. K. Nakata",
        "0079": "J. K. Nakata"}
gs = sorted(f for f in imgs if f.startswith("g_usgs"))
if gs:
    out += ["", "TERREMOTO DE LOMA PRIETA, 1989 — U.S. Geological Survey, Digital Data Series DDS-29 (dominio público): https://pubs.usgs.gov/dds/dds-29/"]
    by_g = collections.defaultdict(list)
    for f in gs:
        n = f[6:10]
        by_g[USGS.get(n, "USGS")].append(str(int(n)))
    for who, ns in by_g.items():
        out.append(f"  · Fotos de {who} (imágenes {', '.join(ns)})")

CA = load("work/ca.json")
pap = [f for f in imgs if f.startswith("ca_") and f[:-4] in CA]
if pap:
    out += ["", "PERIÓDICOS HISTÓRICOS — Chronicling America, Library of Congress (dominio público)"]
    for f in pap:
        r = CA[f[:-4]]
        t = r["title"].split(" of ", 1)[-1]
        out.append(f"  · {t} — {r['url']}")

NA = load("work/nasa.json")
nas = [f for f in imgs if f.startswith("n_")]
if nas:
    out += ["", "NASA (dominio público; https://images.nasa.gov)"]
    for f in nas:
        r = NA.get(uid(f), {})
        t = (r.get("title") or uid(f)).replace("<br />", " · ")
        t = t if len(t) <= 70 else t[:67].rstrip() + "…"
        out.append(f"  · «{t}» ({uid(f)}) — https://images.nasa.gov/details/{uid(f)}")

CUT = {}
for line in open("work/cuts_nps.txt"):
    p = line.split()
    if len(p) > 2:
        CUT["np_" + p[2]] = p[1]
NPS = {r["id"][:8]: r for r in load("work/nps_pick.json")}
nv = [v[:-4] for v in vids if v.startswith("np_")]
if nv:
    out += ["", "CLIPS DE VIDEO — National Park Service (obras del gobierno de EE. UU., dominio público; https://www.nps.gov/media/)"]
    for k in dict.fromkeys(CUT[v] for v in nv):
        r = NPS[k]
        out.append(f"  · «{r['title']}» — {r['park']}" + (f" — {r['credit']}" if r["credit"] else ""))
DV = load("work/dvids.json")
dv = dict.fromkeys(v.split("_")[1] for v in vids if v.startswith("dv_"))
if dv:
    out += ["", "CLIPS DE VIDEO — DVIDS, Departamento de Defensa de EE. UU. (dominio público; su aparición no implica respaldo)"]
    for k in dv:
        out.append(f"  · «{DV[k]['title'].replace('DVIDS - Video - ', '')}» — https://www.dvidshub.net/video/{k}")
MP = load("work/mk_pick.json")
mk = [v[3:-4] for v in vids if v.startswith("mk_")]
if mk:
    out += ["", "CLIPS DE VIDEO — Mixkit (licencia Mixkit gratuita: https://mixkit.co/license/#videoFree)", "  Clips " + ", ".join(mk) + "."]
names = sorted({U[uid(f)] for f in imgs if f.startswith("u_") and uid(f) in U}, key=str.lower)
if names:
    out += ["", "FOTOGRAFÍAS DE UNSPLASH (licencia Unsplash: https://unsplash.com/license)", "  " + ", ".join(names) + "."]
out += ["", "MAPAS Y DATOS",
        "  · Relieve: Mapzen / Tilezen Terrain Tiles (Amazon Open Data) — datos SRTM, USGS y otros",
        "  · Límites de estados, ríos y lagos generales: Natural Earth (dominio público)",
        "  · US 212, I-90 y carreteras de la zona: U.S. Census Bureau, TIGER/Line (dominio público)",
        "", "GRÁFICOS, ANIMACIONES Y EFECTOS DE SONIDO: creación propia.",
        "Las curvas vistas desde arriba, los frenazos, el perfil de la subida, la sensación térmica, la casa, el cuerpo, las manos, "
        "la prueba de los 2 segundos, el folleto de los años 30, la barrera, los letreros y la línea de tiempo del 30 de julio "
        "son recreaciones o esquemas ilustrativos. La causa de aquel choque no se conoce.",
        "Las fotos y los clips de otros lugares y de otros motociclistas se rotulan en pantalla como «Imagen ilustrativa». "
        "En una foto se difuminaron las placas."]
txt = "\n".join(out) + "\n"
os.makedirs("entrega", exist_ok=True)
open("entrega/creditos_completos.txt", "w").write(txt)
print(len(txt), "caracteres")

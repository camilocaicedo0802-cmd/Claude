"""Créditos completos de la Highway 87 -> entrega/creditos_completos.txt (desde la carpeta del proyecto)."""
import collections, json, os

used = json.load(open("work/used.json"))
load = lambda p: json.load(open(p)) if os.path.exists(p) else {}
F, L, WM, MK, U = load("work/flickr.json"), load("work/loc.json"), load("work/wm_reg.json"), load("work/mixkit.json"), load("work/unsplash.json")
if isinstance(U, list):
    U = {r["id"]: r["author"] for r in U}
imgs, vids = used["imgs"], used["vids"]
uid = lambda f: f[2:-4]
out = ["CRÉDITOS COMPLETOS — LA HIGHWAY 87 DE TEXAS", "=" * 40, "",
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
        "  · Costas, lagos, límites y carreteras generales: Natural Earth (dominio público)",
        "  · Trazado real de la SH 87, la SH 73, la SH 124 y las calles de la zona: U.S. Census Bureau, TIGER/Line (dominio público)",
        "  · Trayectorias de los huracanes Carla, Allen, Chantal, Jerry, Rita e Ike: NOAA National Hurricane Center, HURDAT2 (dominio público)",
        "", "GRÁFICOS, ANIMACIONES Y EFECTOS DE SONIDO: creación propia.",
        "El corte del terreno, el ciclo de reparaciones, la marejada, los permisos, los documentos del estado y del condado, "
        "la placa histórica, el dique y las cuentas son recreaciones ilustrativas (cifras aproximadas donde se indica).",
        "El antiguo trazado junto a la planta de gas, el área del refugio y los trazados alternativos son esquemas aproximados.",
        "Las imágenes de otras playas, carreteras, tormentas, inundaciones, refinerías y animales se rotulan en pantalla como «Imagen ilustrativa»."]
txt = "\n".join(out) + "\n"
os.makedirs("entrega", exist_ok=True)
open("entrega/creditos_completos.txt", "w").write(txt)
print(len(txt), "caracteres")

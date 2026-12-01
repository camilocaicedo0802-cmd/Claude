"""Línea de tiempo del Recap 305 (30 fps, 1080x1920) -> src/recap/recap.json.

Base: la voz de IMG_7945 cortada en piezas (analysis/recap/voice_cuts.json, cortes con la voz).
Encima: cortinillas de b-roll del rodaje, composiciones tipográficas al estilo de la referencia
(estilo_recap.md), subtítulos palabra a palabra, gráficos, SFX (solo carpeta del cliente) y música.
Todos los tiempos se calculan desde las palabras alineadas: nada a ojo.
"""
import json
import math
import os
import subprocess

ROOT = "/home/user/Claude/video-editor"
FPS = 30
cuts = json.load(open(f"{ROOT}/analysis/recap/voice_cuts.json"))

# ---------------------------------------------------------------- voz (piezas)
pieces, words = [], []
for i, c in enumerate(cuts):
    f0 = round(c["tl_in"] * FPS)
    f1 = round((c["tl_in"] + c["src_out"] - c["src_in"]) * FPS)
    pieces.append(dict(i=i, from_=f0, dur=f1 - f0, srcIn=c["src_in"], srcOut=c["src_out"]))
    for w in c["words"]:
        words.append(dict(text=w["text"], f0=f0 + (w["start"] - c["src_in"]) * FPS, f1=f0 + (w["end"] - c["src_in"]) * FPS, piece=i))
for i, w in enumerate(words):
    w["i"] = i
VOICE_END = pieces[-1]["from_"] + pieces[-1]["dur"]
TOTAL = VOICE_END + 34  # sostener "excelencia." y salir


def norm(t):
    return t.lower().strip("¿?¡!.,")


def W(text, after=0):
    """Fotograma (entero) en que empieza la primera palabra `text` a partir de `after`."""
    for w in words:
        if w["f0"] >= after - 0.5 and norm(w["text"]) == norm(text):
            return math.floor(w["f0"])
    raise KeyError(text)


def WE(text, after=0):
    for w in words:
        if w["f0"] >= after - 0.5 and norm(w["text"]) == norm(text):
            return math.ceil(w["f1"])
    raise KeyError(text)


# zoom por pieza: alterna 1,00 / 1,12 en cada salto de corte (disimula el jump cut) + deriva lenta
zoom_seq = [1.0, 1.12]
for k, p in enumerate(pieces):
    p["zoom"] = zoom_seq[k % 2]

# ---------------------------------------------------------------- b-roll (vídeo del rodaje bajo la voz)
# clip, segundo de inicio en el clip, desde (fotograma), hasta
B = []


def broll(clip, ss, f_from, f_to, push=1.06, label=None):
    B.append(dict(file=f"recap/clips/{clip}.mp4", trim=round(ss * FPS), from_=f_from, dur=f_to - f_from, push=push))


broll("IMG_7932", 9.2, W("trabajando"), W("es", W("marketing")))               # equipo rodeando el Tesla rojo
broll("IMG_7951", 4.4, W("que", W("imagen")), W("salir") + 12)                    # el cliente frente a cámara
broll("IMG_7940", 0.1, W("al", W("imagen")), W("cámaras"))                        # cámara sobre el poste
broll("IMG_7932", 13.4, W("cámaras"), WE("todo") + 4)                             # cámara grabando al cliente
broll("IMG_7943", 2.2, W("una", W("presenciando")), W("si", W("persona")))         # el cliente entre los Tesla
broll("IMG_7940", 3.6, W("si", W("persona")), W("sino"))                       # el cliente caminando, bandera
broll("IMG_7951", 5.6, W("con", W("disposición")), WE("hacerlo") + 3)              # el cliente diciendo su texto
broll("IMG_7932", 24.2, W("con", W("amor", 900)), WE("hacer", 990) + 3)            # cliente en la puerta del coche
broll("IMG_7932", 1.2, W("como", 1100), WE("equipo", 1100) + 3)                    # el equipo caminando al coche
broll("IMG_7944", 0.2, W("no", 1150), WE("mal", 1150) + 3)                         # el equipo revisando el guion
broll("IMG_7932", 20.3, W("lo", 1240), W("porque", 1290))                          # cámara encuadrando
broll("IMG_7932", 9.6, VOICE_END + 2, TOTAL, push=1.10)                            # cierre: el Tesla rojo con el equipo
BROLL_RANGES = [(b["from_"], b["from_"] + b["dur"]) for b in B]


def on_broll(f):
    return any(a <= f < b for a, b in BROLL_RANGES)


# ---------------------------------------------------------------- tipografía (composiciones)
E = []  # elementos de texto


def T(text, font, size, x, y, f_from, f_to, fill="white", align="center", enter="blur", exit="blur", behind=False,
      opacity=1.0, tremble=False, shine=False, glow=None, strike=None, letters=False, tilt=0, drift=0.03, track=0.0,
      covers=None, sfx=None):
    """Un texto en pantalla. covers = (f_a, f_b): palabras habladas que no llevan subtítulo."""
    E.append(dict(text=text, font=font, size=size, x=x, y=y, from_=f_from, to=f_to, fill=fill, align=align, enter=enter,
                  exit=exit, behind=behind and not on_broll(f_from), opacity=opacity, tremble=tremble, shine=shine,
                  glow=glow, strike=strike, letters=letters, tilt=tilt, drift=drift, track=track,
                  covers=list(covers) if covers else None, sfx=sfx))


# 1) Gancho
T("Oigan,", "black", 250, 540, 1240, W("oigan"), W("una"), fill="lilac", enter="rise", tilt=-18, covers=(0, W("una")), sfx="big")
T("una de las cosas", "thin", 70, 120, 1080, W("una"), W("y", 60), align="left", enter="tilt", covers=(W("una"), W("que")), sfx="type")
T("que más me ha llamado la", "thin", 62, 960, 1180, W("que"), W("y", 60), align="right", enter="tilt", covers=(W("que"), W("atención")), sfx="type")
T("atención", "serifI", 300, 540, 560, W("atención"), W("que", 90), fill="ocean", enter="zoomBlur", behind=True, opacity=1.0, covers=(W("atención"), W("atención") + 3), sfx="big")
# 1b) que me llena mucho
T("que me", "thin", 70, 280, 1090, W("que", 90), W("de", 140), align="left", enter="tilt", covers=(W("y", 60), W("llena")), sfx="type")
T("llena", "serifI", 260, 540, 1270, W("llena"), W("de", 140), fill="lilac", enter="zoomBlur", covers=(W("llena"), W("mucho")), sfx="big")
T("MUCHO", "black", 150, 760, 1430, W("mucho"), W("de", 140), fill="white", enter="rise", tilt=-12, covers=(W("mucho"), W("mucho") + 3), sfx="big")
# 2) ternura / gratitud
T("de", "thin", 70, 250, 1110, W("de", 140), W("y", 170), align="left", enter="tilt", covers=(W("de", 140), W("de", 140) + 2), sfx="type")
T("ternura", "serifI", 280, 540, 1300, W("ternura"), W("y", 170), fill="rose", enter="letters", letters=True, covers=(W("ternura"), W("ternura") + 3), sfx="big")
T("y de", "thin", 70, 200, 1110, W("y", 170), W("trabajando"), align="left", enter="tilt", covers=(W("y", 170), W("gratitud")), sfx="type")
T("gratitud.", "serifI", 270, 540, 1300, W("gratitud"), W("trabajando"), fill="gold", enter="letters", letters=True, shine=True, covers=(W("gratitud"), W("gratitud") + 3), sfx="big")
# 3) marketing (sobre b-roll del equipo)
T("trabajando con", "medium", 70, 110, 1130, W("trabajando"), W("es", W("marketing")), align="left", enter="slideL", covers=(W("trabajando"), W("marketing")), sfx="type")
T("MARKETING", "black", 190, 540, 1310, W("marketing"), W("es", W("marketing")), fill="teal", enter="slideL", track=-0.01, covers=(W("marketing"), W("marketing") + 3), sfx="big")
# 3b) es que muchas personas obviamente
T("es que muchas", "thin", 70, 540, 1080, W("es", 250), W("tenemos"), enter="tilt", covers=(W("es", 250), W("personas")), sfx="type")
T("personas", "serifI", 260, 540, 1270, W("personas"), W("tenemos"), fill="pearl", enter="letters", letters=True, covers=(W("personas"), W("obviamente")), sfx="big")
T("obviamente", "medium", 76, 760, 1430, W("obviamente"), W("tenemos"), enter="slideR", covers=(W("obviamente"), W("tenemos")), sfx="type")
# 4) temor a la imagen
T("tenemos", "thin", 66, 540, 175, W("tenemos"), W("que", W("imagen")), enter="tilt", covers=(W("tenemos"), W("temor")), sfx="type")
T("temor", "serif", 360, 540, 520, W("temor"), W("que", W("imagen")), fill="ink", enter="zoomBlur", behind=True, tremble=True, opacity=1.0, covers=(W("temor"), W("temor") + 3), sfx="big")
T("a la imagen", "medium", 72, 540, 1150, W("a", W("temor")), W("que", W("imagen")), enter="rise", covers=(W("a", W("temor")), W("que", W("imagen"))), sfx="type")
# 5) píldoras de cristal sobre el b-roll del cliente
PILLS = [dict(text="que nos vean", x=330, y=1040, from_=W("que", W("imagen")), to=WE("salir") + 12),
         dict(text="cómo vamos a salir", x=650, y=1210, from_=W("cómo"), to=WE("salir") + 12)]
E_COVERS = [(W("que", W("imagen")), WE("salir") + 1)]
# 6) presentar nuestra imagen
T("nos cuesta", "medium", 72, 540, 1150, W("nos", 430), W("presentar"), enter="rise", covers=(W("y", 430), W("presentar")), sfx="type")
T("presentar nuestra", "thin", 68, 540, 1080, W("presentar"), W("al", W("imagen")), enter="tilt", covers=(W("presentar"), W("imagen", 480)), sfx="type")
T("imagen", "serifI", 310, 540, 1320, W("imagen", 480), W("al", W("imagen")), fill="ocean", enter="zoomBlur", shine=True, covers=(W("imagen", 480), W("imagen", 480) + 3), sfx="big")
# 7) visor de cámara: al mundo, a las cámaras y a todo
VIEWFINDER = dict(from_=W("al", W("imagen")), to=WE("todo") + 4)
T("al mundo,", "medium", 84, 150, 1000, W("al", W("imagen")), WE("todo") + 4, align="left", enter="slideL", covers=(W("al", W("imagen")), W("a", W("mundo"))), sfx="type")
T("a las cámaras", "black", 150, 540, 1180, W("las", W("mundo")), WE("todo") + 4, fill="white", enter="rise", covers=(W("a", W("mundo")), W("y", W("cámaras"))), sfx="big")
T("y a todo.", "thin", 72, 930, 1330, W("y", W("cámaras")), WE("todo") + 4, align="right", enter="tilt", covers=(W("y", W("cámaras")), WE("todo")), sfx="type")
# 8) presenciando
T("por lo menos hoy estoy", "thin", 64, 540, 1080, W("por"), W("una", W("presenciando")), enter="tilt", covers=(W("por"), W("presenciando")), sfx="type")
T("presenciando", "serifI", 190, 540, 1250, W("presenciando"), W("una", W("presenciando")), fill="pearl", enter="letters", letters=True, covers=(W("presenciando"), W("presenciando") + 3), sfx="big")
# 9) una persona / bien o mal (sobre b-roll del cliente)
T("UNA PERSONA", "black", 160, 540, 1200, W("una", W("presenciando")), W("que", W("persona")), fill="goldDeep", enter="slideR", shine=True, covers=(W("una", W("presenciando")), W("que", W("persona"))), sfx="big")
T("que no importa si lo haces", "medium", 70, 540, 1010, W("que", W("persona")), W("sino") + 2, enter="tilt", covers=(W("que", W("persona")), W("bien")), sfx="type")
T("bien", "serifI", 230, 330, 1180, W("bien"), W("sino") + 2, fill="ink", enter="zoomBlur", covers=(W("bien"), W("o", W("bien"))), sfx="big")
T("o", "medium", 96, 560, 1300, W("o", W("bien")), W("sino") + 2, enter="tilt", covers=(W("o", W("bien")), W("mal")))
T("mal", "serifI", 230, 770, 1420, W("mal"), W("sino") + 2, fill="ink", enter="zoomBlur", strike=W("mal") + 4, covers=(W("mal"), W("mal") + 3), sfx="big")
# 10) AMOR (primer golpe de la música) y disposición
T("sino el", "thin", 72, 540, 165, W("sino"), W("con", W("disposición")), enter="tilt", covers=(W("sino"), W("amor")), sfx="type")
T("AMOR", "black", 330, 540, 520, W("amor"), W("con", W("disposición")), fill="neon", glow="pink", enter="rise", behind=True, covers=(W("amor"), W("amor") + 3), sfx="drop")
T("y la", "thin", 68, 200, 1090, W("y", W("amor")), W("con", W("disposición")), align="left", enter="tilt", covers=(W("y", W("amor")), W("disposición")), sfx="type")
T("disposición", "serifI", 200, 540, 1260, W("disposición"), W("con", W("disposición")), fill="pearl", enter="letters", letters=True, shine=True, covers=(W("disposición"), W("disposición") + 3), sfx="big")
T("con la que quieres", "medium", 66, 540, 1060, W("con", W("disposición")), WE("hacerlo") + 3, enter="tilt", covers=(W("con", W("disposición")), W("hacerlo")), sfx="type")
T("hacerlo", "black", 170, 540, 1240, W("hacerlo"), WE("hacerlo") + 3, fill="white", enter="slideL", covers=(W("hacerlo"), W("hacerlo") + 3), sfx="big")
# 11) tu trabajo / te gusta
T("te importa", "thin", 68, 540, 1070, W("te", 820), W("te", W("trabajo")), enter="tilt", covers=(W("te", 820), W("tu", 820)), sfx="type")
T("tu trabajo,", "serifI", 210, 540, 1250, W("tu", 820), W("te", W("trabajo")), fill="pearl", enter="zoomBlur", covers=(W("tu", 820), W("te", W("trabajo"))), sfx="big")
T("te gusta", "black", 170, 540, 1250, W("te", W("trabajo")), W("hay"), fill="lilac", enter="rise", tilt=-14, covers=(W("te", W("trabajo")), W("hay")), sfx="big")
# 12) penas y miedo (bajada emocional: la imagen pierde color)
T("hay", "thin", 70, 280, 1080, W("hay"), W("pero"), align="left", enter="tilt", covers=(W("hay"), W("penas")), sfx="type")
T("penas,", "serifI", 240, 540, 1250, W("penas"), W("pero"), fill="ash", enter="zoomBlur", tremble=True, opacity=0.85, covers=(W("penas"), W("miedo")), sfx="big")
T("miedo", "serif", 300, 540, 520, W("miedo"), W("pero"), fill="ink", enter="zoomBlur", tremble=True, behind=True, opacity=0.8, covers=(W("miedo"), W("pero")), sfx="big")
GRAY = dict(from_=W("hay"), to=W("el", W("pero")))
# 13) pero el AMOR (segundo golpe)
T("pero el", "thin", 72, 540, 165, W("pero"), W("con", W("amor", 960)), enter="tilt", covers=(W("pero"), W("amor", 960)), sfx="type")
T("AMOR", "black", 400, 540, 520, W("amor", 960), W("con", W("amor", 960)), fill="neon", glow="pink", enter="rise", behind=True, covers=(W("amor", 960), W("amor", 960) + 3), sfx="drop")
T("con lo que lo quiere hacer", "medium", 66, 540, 1180, W("con", W("amor", 960)), WE("hacer", 990) + 3, enter="rise", covers=(W("con", W("amor", 960)), WE("hacer", 990)), sfx="type")
T("es muy", "thin", 70, 330, 1100, W("es", 1035), W("está"), align="left", enter="tilt", covers=(W("es", 1035), W("lindo")), sfx="type")
T("lindo", "serifI", 300, 540, 1300, W("lindo"), W("está"), fill="rose", enter="letters", letters=True, shine=True, covers=(W("lindo"), W("lindo") + 3), sfx="big")
# 14) confiando en nosotros / su equipo (logo 305: la empresa)
T("está", "thin", 70, 540, 170, W("está"), W("como", 1100), enter="tilt", covers=(W("está"), W("confiando")), sfx="type")
T("confiando", "serifI", 250, 540, 520, W("confiando"), W("como", 1100), fill="ocean", enter="letters", letters=True, behind=True, opacity=1.0, covers=(W("confiando"), W("en", W("confiando"))), sfx="big")
T("en nosotros", "black", 140, 540, 1230, W("en", W("confiando")), W("como", 1100), fill="red305", enter="rise", covers=(W("en", W("confiando")), W("como", 1100)), sfx="big")
LOGO = dict(file="logo/305_media_club_h.png", from_=W("como", 1100), to=WE("equipo", 1100) + 3, width=820, y=880, aspect=4101 / 1008)
T("como su equipo", "medium", 70, 540, 1210, W("como", 1100), WE("equipo", 1100) + 3, enter="rise", covers=(W("como", 1100), WE("equipo", 1100)), sfx="type")
# 15) no lo vamos a dejar en mal / perfecto
T("no lo vamos a dejar en mal", "medium", 66, 540, 1180, W("no", 1150), WE("mal", 1150) + 3, enter="rise", covers=(W("no", 1150), WE("mal", 1150)), sfx="type")
T("vamos a tratar de que", "thin", 66, 540, 1080, W("vamos", 1200), W("lo", 1240), enter="tilt", covers=(W("vamos", 1200), W("le", 1200)), sfx="type")
T("le salga", "black", 150, 540, 1240, W("le", 1200), W("lo", 1240), fill="white", enter="rise", tilt=-12, covers=(W("le", 1200), W("lo", 1240)), sfx="big")
T("lo más", "thin", 72, 250, 1090, W("lo", 1240), W("porque", 1290), align="left", enter="tilt", covers=(W("lo", 1240), W("perfecto")), sfx="type")
T("PERFECTO", "black", 190, 540, 1270, W("perfecto"), W("porque", 1290), fill="goldDeep", enter="slideL", shine=True, covers=(W("perfecto"), W("posible")), sfx="big")
T("posible", "serifI", 150, 840, 1420, W("posible"), W("porque", 1290), align="right", fill="ink", enter="zoomBlur", covers=(W("posible"), W("porque", 1290)), sfx="type")
# 16) cierre: excelencia
T("porque queremos hacer las cosas", "thin", 62, 540, 1080, W("porque", 1290), W("excelencia") + 10, enter="tilt", covers=(W("porque", 1290), W("con", 1330)), sfx="type")
T("con", "thin", 70, 200, 1190, W("con", 1330), W("excelencia") + 10, align="left", enter="tilt", covers=(W("con", 1330), W("excelencia")))
T("excelencia.", "serifI", 250, 540, 520, W("excelencia"), TOTAL, fill="goldDeep", enter="letters", letters=True, shine=True, behind=True, covers=(W("excelencia"), W("excelencia") + 3), sfx="drop")

# tramos con la persona recortada delante de los textos "behind" (solo sobre su toma, nunca sobre b-roll)
FG = []
for e in E:
    if not e["behind"]:
        continue
    a, b = e["from_"], e["to"]
    for (x0, x1) in BROLL_RANGES:
        if x0 <= b and x0 > a:
            b = min(b, x0)
    FG.append(dict(from_=a, dur=b - a, file=f"recap/clips/fg_{len(FG)}.webm"))

covered = set()
for e in E:
    if e["covers"]:
        a, b = e["covers"]
        covered |= {w["i"] for w in words if a - 0.5 <= w["f0"] < b}
for a, b in E_COVERS:
    covered |= {w["i"] for w in words if a - 0.5 <= w["f0"] < b}
uncovered = [w["text"] for w in words if w["i"] not in covered]

# subtítulos: solo palabras que no dice ninguna composición (bloques de 1-3)
SUBS = []
cur = []
for w in words:
    if w["i"] in covered:
        if cur:
            SUBS.append(cur); cur = []
        continue
    if cur and (len(cur) >= 3 or w["f0"] - cur[-1]["f1"] > 9 or w["piece"] != cur[-1]["piece"]):
        SUBS.append(cur); cur = []
    cur.append(w)
if cur:
    SUBS.append(cur)
subs = []
for k, g in enumerate(SUBS):
    end = math.ceil(g[-1]["f1"]) + 8
    if k + 1 < len(SUBS):
        end = min(end, math.floor(SUBS[k + 1][0]["f0"]))
    subs.append(dict(words=[dict(text=norm(w["text"]) if w["text"] not in ("Oigan,",) else w["text"], f=math.floor(w["f0"])) for w in g],
                     from_=math.floor(g[0]["f0"]), to=end))

# ---------------------------------------------------------------- transiciones
TRANS = []
for b in B:
    TRANS.append(dict(at=b["from_"], kind="zoomblur"))
    TRANS.append(dict(at=b["from_"] + b["dur"], kind="zoomblur"))
TRANS.append(dict(at=W("amor"), kind="flash"))
TRANS.append(dict(at=W("amor", 960), kind="flash"))
TRANS.append(dict(at=W("excelencia"), kind="flash"))

# ---------------------------------------------------------------- SFX (solo carpeta del cliente)
SFX_PEAK = {"whoosh_swhoosh": 12, "whoosh_2": 33, "whoosh_4": 21, "whoosh_5": 14, "whoosh_short3": 17, "whoosh_short4": 16,
            "bass_drop10": 1, "bass_deep1": 8, "bass_sub": 1, "pop": 5, "swoosh_03": 2, "swoosh_05": 2, "tecla": 2,
            "key_click1": 1, "key_click2": 1, "riser_sharp": 52, "boom2": 3, "shutter": 7, "subrayado": 3, "chasquido": 14}
sfx = []


def S(name, at, db, dur=None):
    sfx.append(dict(file=f"sfx/{name}.wav", from_=max(0, at - SFX_PEAK.get(name, 0)), db=db, dur=dur))


big_cycle = ["whoosh_swhoosh", "whoosh_5", "whoosh_short3", "whoosh_4"]
nb = 0
for e in E:
    if e["sfx"] == "type":
        keys = ["tecla", "key_click1", "key_click2"]
        n = 0
        for j, ch in enumerate(e["text"]):
            if ch.strip() and j % 2 == 0:  # una pulsación cada 2 caracteres (el texto entra rápido)
                S(keys[n % 3], e["from_"] + j // 2, -22 + (6 if keys[n % 3] != "tecla" else 0))
                n += 1
    elif e["sfx"] == "big":
        S(big_cycle[nb % 4], e["from_"], -15); nb += 1
    elif e["sfx"] == "drop":
        S("bass_deep1", e["from_"], -14)
        S("whoosh_2", e["from_"], -16)
for b in B:
    S("swoosh_03", b["from_"], -20)
for p in PILLS:
    S("pop", p["from_"] + 1, -16)
S("shutter", VIEWFINDER["from_"] + 2, -14)
S("riser_sharp", W("amor") - 1, -16)
S("subrayado", E[[e["text"] for e in E].index("mal")]["strike"], -16, dur=12)
S("chasquido", LOGO["from_"] + 1, -14)

# ---------------------------------------------------------------- música
SONG = "assets_in/musica/PACK MÚSICA V2/Danny Shields - Tethered to the Sky.wav"
SONG_START = 1.55  # golpes del tema en 18,42 / 26,17 / 33,86 s -> "imagen", "AMOR", "AMOR"
music_file = "recap/music_tethered.wav"
mp = f"{ROOT}/public/{music_file}"
if not os.path.exists(mp):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(SONG_START), "-t", f"{TOTAL / FPS + 1:.2f}", "-i", f"{ROOT}/{SONG}",
                    "-ac", "2", "-ar", "48000", mp], check=True)
MUSIC = dict(file=music_file, keys=[dict(f=0, db=-21), dict(f=W("amor") - 2, db=-21), dict(f=W("amor"), db=-17),
                                    dict(f=W("hay") - 4, db=-19), dict(f=W("hay"), db=-24), dict(f=W("amor", 960) - 2, db=-24),
                                    dict(f=W("amor", 960), db=-17), dict(f=VOICE_END, db=-17), dict(f=VOICE_END + 6, db=-11),
                                    dict(f=TOTAL - 12, db=-11), dict(f=TOTAL, db=-40)])

out = dict(fps=FPS, total=TOTAL, voice=dict(file="recap/clips/IMG_7945.mp4", wav="recap/clips/IMG_7945.wav",
                                              fg="recap/clips/IMG_7945_fg.webm", pieces=pieces),
           broll=B, fg=FG, texts=E, pills=PILLS, viewfinder=VIEWFINDER, gray=GRAY, logo=LOGO, subs=subs, transitions=TRANS,
           sfx=sorted(sfx, key=lambda s: s["from_"]), music=MUSIC)
os.makedirs(f"{ROOT}/src/recap", exist_ok=True)
json.dump(out, open(f"{ROOT}/src/recap/recap.json", "w"), ensure_ascii=False, indent=1)
print(f"total {TOTAL} fotogramas = {TOTAL / FPS:.2f} s | piezas {len(pieces)} | b-roll {len(B)} | textos {len(E)} | subtítulos {len(subs)} | sfx {len(sfx)}")
print("palabras sin texto en pantalla:", uncovered)
for s in subs:
    print(f"  sub {s['from_']}-{s['to']}: " + " ".join(w["text"] for w in s["words"]))

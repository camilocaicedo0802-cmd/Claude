"""Lista final de cortes de la voz principal (IMG_7945), revisada a mano con la energía a 20 ms.
Cada pieza: (src_in, src_out). Palabras: alineación MMS + correcciones manuales de la zona 'hay penas'."""
import json
ROOT = "/home/user/Claude/video-editor"
PIECES = [(0.64, 5.36), (5.91, 6.93), (7.60, 10.70), (11.11, 16.58), (17.84, 18.79), (19.20, 20.27),
          (20.58, 21.25), (21.95, 23.52), (26.50, 27.94), (28.30, 32.04), (32.67, 36.33), (38.14, 39.70),
          (45.94, 46.36), (46.92, 48.70), (48.97, 49.57), (49.97, 50.37), (51.67, 52.53), (52.94, 54.49),
          (54.95, 56.00), (59.07, 61.19), (61.36, 62.36), (63.90, 65.38), (65.98, 67.42), (68.23, 71.88)]
A = [w for it in json.load(open(f"{ROOT}/analysis/recap/segments_aligned.json")) for w in it["words"]]
MANUAL = [("hay", 45.98, 46.32), ("penas,", 46.96, 47.50), ("sí,", 47.66, 48.00), ("hay", 48.10, 48.66),
          ("miedo,", 49.02, 49.52)]
FIX = {w["text"] + str(w["start"]): w for it in json.load(open(f"{ROOT}/analysis/recap/seg_fix2_out.json")) if it["id"] in ("c1", "c2") for w in it["words"]}
A = [w for w in A if not (45.9 <= w["start"] < 49.6) and not (26.4 <= w["start"] < 27.9) and not (7.5 <= w["start"] < 10.7)
     and not (62.0 <= w["start"] < 62.1)]
A += [dict(text=t, start=a, end=b) for t, a, b in MANUAL] + list(FIX.values())
A.sort(key=lambda w: w["start"])
out, t = [], 0.0
for a, b in PIECES:
    ws = [dict(text=w["text"], start=w["start"], end=min(w["end"], b)) for w in A if a - 0.02 <= w["start"] < b - 0.03]
    out.append(dict(src_in=a, src_out=b, tl_in=round(t, 3), words=ws))
    t += b - a
json.dump(out, open(f"{ROOT}/analysis/recap/voice_cuts.json", "w"), ensure_ascii=False, indent=1)
for o in out:
    print(f"{o['tl_in']:6.2f}s  {o['src_in']:6.2f}-{o['src_out']:6.2f}  «{' '.join(w['text'] for w in o['words'])}»")
print(f"total voz: {t:.2f}s")

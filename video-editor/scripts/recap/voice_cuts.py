"""Cortes de la voz principal (IMG_7945): piezas definidas por palabras alineadas, con los
bordes ajustados al mínimo de energía cercano y las pausas internas de silencio real partidas.
Escribe analysis/recap/voice_cuts.json. Regla: entrar al hablar, salir al terminar."""
import json, subprocess
import numpy as np
ROOT = "/home/user/Claude/video-editor"
SR = 16000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ROOT}/analysis/recap/IMG_7945_16k.wav", "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
HOP = int(0.01 * SR)
env = np.array([20 * np.log10(np.sqrt((x[i:i + 2 * HOP] ** 2).mean()) + 1e-9) for i in range(0, len(x) - 2 * HOP, HOP)])
E = lambda t: env[min(len(env) - 1, max(0, int(t * 100)))]
A = {it["id"]: it["words"] for it in json.load(open(f"{ROOT}/analysis/recap/segments_aligned.json"))}
PIECES = [("a1", 0, 11, "a2", 4), ("a2", 5, 6), ("a2", 7, 12), ("a3", 0, 1), ("a3", 2, 18), ("a4", 0, 2), ("a4", 3, 4),
          ("a4", 5, 5), ("a4", 6, 13), ("a5", 0, 2), ("a5", 3, 13), ("a5", 14, 24), ("a6", 1, 6), ("a7", 0, 4), ("a7", 5, 5),
          ("a7", 6, 7), ("a8", 0, 5), ("a8", 6, 8), ("a9", 1, 5), ("a10", 0, 2), ("a12", 0, 6), ("a13", 0, 6), ("a13", 7, 17)]


def snap(t, lo, hi):
    """Instante de menor energía en [t+lo, t+hi]."""
    ts = np.arange(t + lo, t + hi, 0.01)
    return float(ts[np.argmin([E(v) for v in ts])])


pieces = []
for p in PIECES:
    words = A[p[0]][p[1]:p[2] + 1] + (A[p[3]][:p[4] + 1] if len(p) > 3 else [])
    # partir en silencios internos reales
    groups, cur = [], [words[0]]
    for w0, w1 in zip(words, words[1:]):
        gap = w1["start"] - w0["end"]
        quiet = gap > 0.40 and np.median([E(v) for v in np.arange(w0["end"] + 0.05, w1["start"] - 0.05, 0.01)] or [0]) < -42
        if quiet:
            groups.append(cur); cur = [w1]
        else:
            cur.append(w1)
    groups.append(cur)
    for g in groups:
        a = snap(g[0]["start"], -0.14, -0.02)
        b = snap(g[-1]["end"], 0.03, 0.16)
        pieces.append(dict(src_in=round(a, 3), src_out=round(b, 3), words=g))
out, t = [], 0.0
for pc in pieces:
    d = pc["src_out"] - pc["src_in"]
    out.append(dict(src_in=pc["src_in"], src_out=pc["src_out"], tl_in=round(t, 3),
                    words=[dict(text=w["text"], start=w["start"], end=w["end"]) for w in pc["words"]]))
    t += d
json.dump(out, open(f"{ROOT}/analysis/recap/voice_cuts.json", "w"), ensure_ascii=False, indent=1)
for o in out:
    print(f"{o['tl_in']:6.2f}s  src {o['src_in']:6.2f}-{o['src_out']:6.2f} ({o['src_out'] - o['src_in']:.2f}s)  edge dB {E(o['src_in']):5.1f}/{E(o['src_out']):5.1f}  «{' '.join(w['text'] for w in o['words'])}»")
print(f"total voz: {t:.2f}s")

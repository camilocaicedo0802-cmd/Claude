"""Recorte BiRefNet de la presentadora para los tramos 'fg' del recap. Cada tramo es un webm
VP9 con alfa en fotogramas de LÍNEA DE TIEMPO (ya cortados según las piezas de voz)."""
import json, subprocess, sys, time
import numpy as np
sys.path.insert(0, "/home/user/Claude/video-editor/scripts")
import matte_lib as M  # noqa: E402
ROOT = "/home/user/Claude/video-editor"
d = json.load(open(f"{ROOT}/src/recap/recap.json"))
pieces = d["voice"]["pieces"]
SRC = f"{ROOT}/public/{d['voice']['file']}"
OW, OH = 1080, 1920


def src_frame(f):
    for p in pieces:
        if p["from_"] <= f < p["from_"] + p["dur"]:
            return round(p["srcIn"] * 30) + (f - p["from_"])
    p = pieces[-1]
    return round(p["srcIn"] * 30) + (f - p["from_"])  # sostén tras la última pieza


only = {int(a) for a in sys.argv[1:]}
for k, r in enumerate(d["fg"]):
    if only and k not in only:
        continue
    t0 = time.time()
    frames = [src_frame(f) for f in range(r["from_"], r["from_"] + r["dur"])]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{OW}x{OH}", "-r", "30",
                            "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "14", "-deadline", "good",
                            "-cpu-used", "2", "-row-mt", "1", "-auto-alt-ref", "0", f"{ROOT}/public/{r['file']}"], stdin=subprocess.PIPE)
    # agrupa fotogramas de origen contiguos y los lee de una vez (búsqueda rápida con -ss)
    runs, cur = [], [frames[0]]
    for sf in frames[1:]:
        if sf == cur[-1] + 1:
            cur.append(sf)
        else:
            runs.append(cur); cur = [sf]
    runs.append(cur)
    prev, prev_f = None, None
    for run in runs:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{run[0] / 30:.4f}", "-i", SRC, "-frames:v", str(len(run)),
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        arr = np.frombuffer(raw, np.uint8).reshape(-1, OH, OW, 3)
        for j, sf in enumerate(run):
            fr = arr[min(j, len(arr) - 1)]
            a = M.birefnet(fr.astype(np.float32) / 255, "birefnet/lite.onnx")
            if prev is not None and prev_f == sf - 1:
                a = 0.7 * a + 0.3 * prev
            prev, prev_f = a, sf
            enc.stdin.write(np.dstack([fr, (np.clip(a, 0, 1) * 255).astype(np.uint8)]).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"ok fg_{k}: {len(frames)} fotogramas en {time.time() - t0:.0f}s", flush=True)

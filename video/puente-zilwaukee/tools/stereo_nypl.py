"""Left half of NYPL stereo cards (w_*.jpg): drops the dark scan background, the yellow/orange mount and the arched top.
usage: python stereo_nypl.py IMG_DIR name1 name2 ...   -> IMG_DIR/w_<name>_L.jpg"""
import os, sys
import numpy as np
from PIL import Image


def run(mask):
    best, s = (0, 0, 0), None
    for i, v in enumerate(list(mask) + [False]):
        if v and s is None:
            s = i
        if not v and s is not None:
            if i - s > best[0]:
                best = (i - s, s, i)
            s = None
    return best[1], best[2]


d = sys.argv[1]
for n in sys.argv[2:]:
    p = os.path.join(d, f"w_{n}.jpg")
    im = Image.open(p).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    H, W, _ = a.shape
    half = a[:, : int(W * 0.5)]
    mx, mn = half.max(2), half.min(2)
    sat = (mx - mn) / (mx + 1)
    photo = (sat < 0.38) & (mx > 70)
    x0, x1 = run(np.mean(photo[int(H * 0.45):int(H * 0.85)], 0) > 0.6)
    y0, y1 = run(np.mean(photo[:, x0:x1], 1) > 0.6)
    if x1 - x0 < W * 0.2 or y1 - y0 < H * 0.3:
        print("fallback", n)
        x0, x1, y0, y1 = int(W * 0.14), int(W * 0.47), int(H * 0.3), int(H * 0.9)
    y0 = int(y0 + 0.12 * (y1 - y0))
    px, py = int(0.03 * (x1 - x0)), int(0.03 * (y1 - y0))
    crop = im.crop((x0 + px, y0 + py, x1 - px, y1 - py))
    q = os.path.join(d, f"w_{n}_L.jpg")
    crop.save(q, quality=93)
    print(os.path.basename(q), crop.size)

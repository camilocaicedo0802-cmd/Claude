"""Two thumbnails for Village Creek (1280x720): python thumbs_vc.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import gfx25 as G25
from engine import H, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite

OUT = sys.argv[1]
RED_ = (232, 64, 56)


def vignette(img, k=0.75):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = np.clip(1 - k * (r - 0.4).clip(0) ** 1.5, 0.15, 1)
    return (img * m[..., None]).astype(np.uint8)


def boxed(img, txt, x, y, size, fg, bg, fname="bebas"):
    sp = text_sprite(txt, fname, size, fg, False, tracking=2)
    bx = rounded_rect_sprite(sp.w - 20, sp.h - 30, bg, 8, 255)
    over(img, bx, x + 10, y + 15)
    over(img, sp, x, y)
    return sp


def save(img, name):
    Image.fromarray(img).resize((1280, 720), Image.LANCZOS).save(f"{OUT}/{name}", quality=92)


# 1: a locomotive of the period (Library of Congress), the engine pushed to the right
img = kb_frame(load_image("l_98822.jpg", "archival"), 0.5, 0.55, 1.22)
img = (img.astype(np.float32) * 0.6).astype(np.uint8)
img = vignette(img, 0.5)
boxed(img, "TEXAS · 1885", 50, 24, 90, (15, 15, 15), YELLOW)
sp = text_sprite("140 AÑOS", "bebas", 230, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 50, 130)
sp = text_sprite("BAJO EL LODO", "bebas", 170, WHITE, True, stroke=8, tracking=5)
over(img, sp, 56, 360)
boxed(img, "Y NADIE LA SACA", 50, H - 190, 96, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: own cross-section: the 1929 bridge, a train on top and the buried engine underneath
import cv2
img = G25.section(3.0, 6.0, mode="today", t0=0.0, kw={"ghost_t": 0.0, "train": True, "title": " ", "labels": True})
z = 1.45
cw, ch = int(W / z), int(H / z)
x0, y0 = int(W * 0.5 - cw / 2) + 40, H - ch - 40
img = np.ascontiguousarray(cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC))
img = vignette(img, 0.3)
img[H - 70:, W - 330:] = img[H - 70:, W - 330:] * 0 + img[H - 140:H - 70, W - 330:]  # cover the cropped tag
tag = text_sprite("RECREACIÓN", "bebas", 40, (200, 200, 200), True, tracking=3)
over(img, tag, W - tag.w - 30, H - tag.h - 20)
sp = text_sprite("SIGUE AHÍ ABAJO", "bebas", 200, YELLOW, True, stroke=8, tracking=4)
over(img, sp, (W - sp.w) // 2, 30)
sp = text_sprite("¿POR QUÉ NADIE LA SACA?", "bebas", 92, WHITE, False, tracking=2)
boxed(img, "¿POR QUÉ NADIE LA SACA?", (W - sp.w) // 2, H - 180, 92, WHITE, RED_)
save(img, "miniatura_2.jpg")
print("ok")

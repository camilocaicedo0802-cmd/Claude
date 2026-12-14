"""Two thumbnails for the Wabash Tunnel (1280x720): python thumbs_zw.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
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


# 1: one of the two stone piers in the river, the bridge long gone
img = kb_frame(load_image("f_23610656683.jpg", "doc"), 0.42, 0.5, 1.05)
img = (img.astype(np.float32) * 0.62).astype(np.uint8)
img = vignette(img, 0.55)
sp = text_sprite("PITTSBURGH", "bebas", 90, (15, 15, 15), False, tracking=2)
boxed(img, "PITTSBURGH", W - sp.w - 50, 24, 90, (15, 15, 15), YELLOW)
sp = text_sprite("UN TÚNEL", "bebas", 210, YELLOW, True, stroke=8, tracking=5)
over(img, sp, W - sp.w - 50, 140)
sp = text_sprite("SIN PUENTE", "bebas", 210, WHITE, True, stroke=8, tracking=5)
over(img, sp, W - sp.w - 50, 350)
sp = text_sprite("¿POR QUÉ NO LO CERRABAN?", "bebas", 92, WHITE, False, tracking=2)
boxed(img, "¿POR QUÉ NO LO CERRABAN?", W - sp.w - 50, H - 190, 92, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: the real portal of the Wabash Tunnel + the closure
img = kb_frame(load_image("f_2060141943.jpg", "doc"), 0.45, 0.3, 1.0)
img = (img.astype(np.float32) * 0.66).astype(np.uint8)
img = vignette(img, 0.5)
sp = text_sprite("22 AÑOS", "bebas", 230, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 50, 10)
sp2 = text_sprite("CASI VACÍO", "bebas", 150, WHITE, True, stroke=7, tracking=4)
over(img, sp2, 56, 250)
boxed(img, "CERRADO EN 2026", 50, H - 200, 104, WHITE, RED_)
save(img, "miniatura_2.jpg")
print("ok")

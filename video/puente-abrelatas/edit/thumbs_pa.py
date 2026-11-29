"""Two thumbnails for Puente abrelatas (1280x720): python thumbs_pa.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import cv2
import numpy as np
from PIL import Image
from timeline import res
from engine import H, RED, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite
OUT = sys.argv[1]
GOLD = (236, 190, 70)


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


import gfx17 as G17

# 1: the recreated crash (roof peeling off) + the claim
img = G17.gregson(2.15, 4.0, mode="crash", hit=1.0, hb=13.0, tag="RECREACIÓN", dims=False)
img = kb_frame(img, 0.5, 0.47, 1.06)
img = vignette(img, 0.45)
boxed(img, "¿POR QUÉ SIGUEN ENTRANDO?", 50, 20, 100, (15, 15, 15), YELLOW)
sp = text_sprite("EL ABRELATAS", "bebas", 230, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 40, H - sp.h - 20)
boxed(img, "CASI 190 CHOQUES", W - 640, H - 330, 84, WHITE, (232, 64, 56))
save(img, "miniatura_1.jpg")

# 2: torn truck roof + the 8 inches that did not fix it
img = kb_frame(load_image(res("f_53220223315.jpg"), "doc"), 0.55, 0.5, 1.1)
img = (img.astype(np.float32) * 0.7).astype(np.uint8)
img = vignette(img, 0.65)
sp = text_sprite("+8 PULGADAS", "bebas", 220, YELLOW, True, stroke=7, tracking=6)
over(img, sp, 60, 30)
sp2 = text_sprite("$500.000", "bebas", 150, WHITE, True, stroke=6, tracking=4)
over(img, sp2, 70, 300)
boxed(img, "Y LOS CAMIONES SIGUEN CHOCANDO", 70, 780, 96, (15, 15, 15), (232, 64, 56))
save(img, "miniatura_2.jpg")
print("ok")

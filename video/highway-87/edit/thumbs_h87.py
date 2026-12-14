"""Two thumbnails for Highway 87 (1280x720): python thumbs_h87.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from engine import H, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite

OUT = sys.argv[1]
RED_ = (232, 64, 56)
GREEN_ = (90, 200, 120)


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


# 1: aerial of Highway 87 along the beach, broken by the sea (NOAA, after Ike)
img = kb_frame(load_image("f_9630442296.jpg", "doc"), 0.5, 0.5, 1.08)
img = (img.astype(np.float32) * 0.7).astype(np.uint8)
img = vignette(img, 0.5)
boxed(img, "TEXAS · HIGHWAY 87", 50, 24, 90, (15, 15, 15), YELLOW)
sp = text_sprite("37 AÑOS", "bebas", 230, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 50, 130)
sp = text_sprite("CERRADA", "bebas", 190, WHITE, True, stroke=8, tracking=5)
over(img, sp, 56, 360)
boxed(img, "¿POR QUÉ NADIE LA ARREGLA?", 50, H - 190, 92, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: broken asphalt swallowed by sand
img = kb_frame(load_image("u_fClNK-MIz_E.jpg", "doc"), 0.5, 0.55, 1.05)
img = (img.astype(np.float32) * 0.66).astype(np.uint8)
img = vignette(img, 0.5)
sp = text_sprite("LA PLAYA VOLVIÓ", "bebas", 170, GREEN_, True, stroke=8, tracking=4)
over(img, sp, W - sp.w - 50, 60)
sp = text_sprite("LA CARRETERA, NO", "bebas", 170, WHITE, True, stroke=8, tracking=4)
over(img, sp, W - sp.w - 50, 260)
sp = text_sprite("ABANDONADA DESDE 1989", "bebas", 96, WHITE, False, tracking=2)
boxed(img, "ABANDONADA DESDE 1989", W - sp.w - 50, H - 190, 96, WHITE, RED_)
save(img, "miniatura_2.jpg")
print("ok")

"""Two thumbnails for the Hoosac Tunnel (1280x720): python thumbs_ht.py OUT_DIR"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from engine import H, W, WHITE, YELLOW, kb_frame, load_image, over, rounded_rect_sprite, text_sprite
import gfx20 as G20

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


# 1: the shaft in section, the raft and the ladder that stops 75 ft above it (recreation)
img = G20.shaft(4.6, 5.0, mode="raft", t0=0.0)
img = kb_frame(img, 0.5, 0.74, 1.55)
img = vignette(img, 0.35)
boxed(img, "580 PIES BAJO TIERRA", 40, 24, 96, (15, 15, 15), YELLOW)
sp = text_sprite("13 ATRAPADOS", "bebas", 170, WHITE, True, stroke=8, tracking=4)
over(img, sp, 40, 170)
sp = text_sprite("UN AÑO", "bebas", 190, RED_, True, stroke=8, tracking=4)
over(img, sp, W - sp.w - 40, 170)
boxed(img, "¿QUÉ HABÍA EN EL FONDO?", 40, H - 190, 92, WHITE, RED_)
save(img, "miniatura_1.jpg")

# 2: the central shaft of the Hoosac Tunnel (stereograph, c. 1870) + the hook
img = kb_frame(load_image("w_shaft583_L.jpg", "archival"), 0.5, 0.55, 1.05)
img = (img.astype(np.float32) * 0.62).astype(np.uint8)
img = vignette(img, 0.6)
sp = text_sprite("EL POZO", "bebas", 230, YELLOW, True, stroke=8, tracking=6)
over(img, sp, 60, 10)
sp2 = text_sprite("QUE SE TRAGÓ A 13 HOMBRES", "bebas", 120, WHITE, True, stroke=6, tracking=3)
over(img, sp2, 64, 260)
boxed(img, "NADIE LOS SACÓ EN TODO UN AÑO", 60, H - 200, 88, (15, 15, 15), YELLOW)
save(img, "miniatura_2.jpg")
print("ok")
